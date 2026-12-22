"""AST-driven CLI documentation coverage scanner."""

import ast
import importlib
from collections.abc import Mapping
from functools import lru_cache
from pathlib import Path
from types import MappingProxyType
from typing import NamedTuple

from gzkit.commands.common import get_project_root
from gzkit.config import GzkitConfig
from gzkit.doc_coverage.manifest import MANPAGE_DIR
from gzkit.doc_coverage.models import CommandCoverage, CoverageReport, OrphanedDoc, SurfaceResult
from gzkit.governance.deprecations import find_deprecated_verb

_SURFACE_NAMES = (
    "manpage",
    "index_entry",
    "operator_runbook",
    "governance_runbook",
    "docstring",
)


class DiscoveredCommand(NamedTuple):
    """A CLI command discovered by AST scanning of _build_parser."""

    name: str
    handler_name: str | None
    line: int


def _extract_string_arg(call: ast.Call, index: int = 0) -> str | None:
    """Return the string value of a positional argument at *index* in *call*."""
    if len(call.args) <= index:
        return None
    arg = call.args[index]
    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
        return arg.value
    return None


def _extract_handler_name(set_defaults_call: ast.Call) -> str | None:
    """Extract function name from set_defaults(func=lambda a: HANDLER(...)).

    Also supports lazy-resolver forms like ``lambda a: _lazy("HANDLER")(...)``
    and ``lambda a: _arb("HANDLER")(...)`` used by parser modules that defer
    handler imports until first invocation. Any single-underscore-prefixed
    identifier with a single string argument is treated as a lazy resolver.

    Returns:
        The handler name from the first ``func`` keyword whose shape is recognized; None when there
        is none.

    """
    for kw in set_defaults_call.keywords:
        if kw.arg != "func":
            continue
        if isinstance(kw.value, ast.Name):
            return kw.value.id
        if not isinstance(kw.value, ast.Lambda):
            continue
        body = kw.value.body
        if not isinstance(body, ast.Call):
            continue
        func = body.func
        if isinstance(func, ast.Name):
            return func.id
        if isinstance(func, ast.Attribute):
            return func.attr
        if (
            isinstance(func, ast.Call)
            and isinstance(func.func, ast.Name)
            and func.func.id.startswith("_")
            and len(func.args) == 1
            and isinstance(func.args[0], ast.Constant)
            and isinstance(func.args[0].value, str)
        ):
            return func.args[0].value
    return None


def _find_build_parser_body(tree: ast.Module) -> list[ast.stmt] | None:
    """Return the combined statement list of parser registration functions.

    Collects bodies from ``_build_parser()``, ``register_governance_parsers()``,
    and ``register_maintenance_parsers()`` to support split parser modules.

    Returns:
        The concatenated bodies of every parser-registration function; None when there are none.

    """
    combined: list[ast.stmt] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and (
            node.name == "_build_parser"
            or node.name.startswith("register_")
            or node.name.startswith("_register_")
        ):
            combined.extend(node.body)
    return combined or None


def _find_root_parser_name(body: list[ast.stmt]) -> str | None:
    """Identify the root StableArgumentParser variable name in _build_parser."""
    for stmt in body:
        if not isinstance(stmt, ast.Assign):
            continue
        if len(stmt.targets) != 1 or not isinstance(stmt.targets[0], ast.Name):
            continue
        rhs = stmt.value
        if not isinstance(rhs, ast.Call):
            continue
        func = rhs.func
        is_stable = (isinstance(func, ast.Name) and func.id == "StableArgumentParser") or (
            isinstance(func, ast.Attribute) and func.attr == "StableArgumentParser"
        )
        if is_stable:
            return stmt.targets[0].id
    return None


class _ParserState:
    """Mutable accumulator for the two-pass AST discovery algorithm."""

    def __init__(self, root_parser_name: str | None) -> None:
        self.root_parser_name = root_parser_name
        self.parser_vars: dict[str, str] = {}
        self.subparser_vars: dict[str, str] = {}
        self.group_vars: set[str] = set()
        self.leaf_commands: list[DiscoveredCommand] = []

    def get_prefix(self, var_name: str) -> str | None:
        """Return the command prefix for a subparser group variable."""
        return self.subparser_vars.get(var_name)


def _handle_assignment(stmt: ast.Assign, state: _ParserState) -> None:
    """Process an assignment statement for add_subparsers or add_parser calls."""
    if len(stmt.targets) != 1 or not isinstance(stmt.targets[0], ast.Name):
        return
    if not isinstance(stmt.value, ast.Call) or not isinstance(stmt.value.func, ast.Attribute):
        return

    target_name = stmt.targets[0].id
    call = stmt.value
    attr = call.func.attr  # ty: ignore[missing-attribute]
    obj = call.func.value  # ty: ignore[missing-attribute]
    if not isinstance(obj, ast.Name):
        return
    obj_name = obj.id

    if attr == "add_subparsers":
        if obj_name == state.root_parser_name:
            state.subparser_vars[target_name] = ""
            state.group_vars.add(obj_name)
        elif obj_name in state.parser_vars:
            state.subparser_vars[target_name] = state.parser_vars[obj_name]
            state.group_vars.add(obj_name)
    elif attr == "add_parser":
        cmd_name = _extract_string_arg(call, 0)
        if cmd_name is None:
            return
        prefix = state.get_prefix(obj_name)
        if prefix is None:
            return
        state.parser_vars[target_name] = f"{prefix} {cmd_name}".strip()


def _handle_set_defaults(stmt: ast.Expr, state: _ParserState) -> None:
    """Process a standalone p_foo.set_defaults(func=...) expression."""
    call = stmt.value
    if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute):
        return
    if call.func.attr != "set_defaults" or not isinstance(call.func.value, ast.Name):
        return
    obj_name = call.func.value.id
    if obj_name in state.parser_vars and obj_name not in state.group_vars:
        handler = _extract_handler_name(call)
        state.leaf_commands.append(
            DiscoveredCommand(state.parser_vars[obj_name], handler, stmt.lineno)
        )


def _handle_chained_add_parser(stmt: ast.Expr, state: _ParserState) -> None:
    """Process an inline bar.add_parser(...).set_defaults(func=...) chain."""
    call = stmt.value
    if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute):
        return
    if call.func.attr != "set_defaults":
        return
    inner = call.func.value
    if not isinstance(inner, ast.Call) or not isinstance(inner.func, ast.Attribute):
        return
    if inner.func.attr != "add_parser" or not isinstance(inner.func.value, ast.Name):
        return
    obj_name = inner.func.value.id
    cmd_name = _extract_string_arg(inner, 0)
    if cmd_name is None:
        return
    prefix = state.get_prefix(obj_name)
    if prefix is None:
        return
    full_path = f"{prefix} {cmd_name}".strip()
    handler = _extract_handler_name(call)
    state.leaf_commands.append(DiscoveredCommand(full_path, handler, stmt.lineno))


def _seed_registrar_parameters(tree: ast.Module, body: list[ast.stmt], state: _ParserState) -> None:
    """Give each registrar function's parameters the prefix of the group bound to them.

    A parameter of a ``register_*`` or ``_register_*`` function is a subparser variable.
    A registrar helper in its own module (parser_adr_decision.py's ``adr_commands``) can
    sort before the module that binds its group, so one pass in file order read its verbs
    at the root (``new`` for ``adr new``). Each parameter's prefix is resolved in a throwaway
    pass first; only the parameters take it, so a name reused across modules (``p_req``, a
    group in one and a leaf in another) is read in source order as before.
    """
    params = [
        arg.arg
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef)
        and (node.name.startswith("register_") or node.name.startswith("_register_"))
        for arg in node.args.args
    ]
    resolved = _ParserState(state.root_parser_name)
    resolved.subparser_vars = dict.fromkeys(params, "")
    for stmt in body:
        if isinstance(stmt, ast.Assign):
            _handle_assignment(stmt, resolved)
    for name in params:
        state.subparser_vars[name] = resolved.subparser_vars.get(name, "")


def discover_commands(source: str) -> list[DiscoveredCommand]:
    """Discover all CLI leaf commands by AST-scanning parser source.

    Parses the argparse tree from cli/main.py and parser modules without
    importing. Returns a list of DiscoveredCommand named tuples.

    Returns:
        The discovered leaf commands; empty when the source has no parser-registration function.

    """
    tree = ast.parse(source)
    body = _find_build_parser_body(tree)
    if body is None:
        return []

    state = _ParserState(_find_root_parser_name(body))

    _seed_registrar_parameters(tree, body, state)

    for stmt in body:
        if isinstance(stmt, ast.Assign):
            _handle_assignment(stmt, state)
        elif isinstance(stmt, ast.Expr):
            # Try standalone set_defaults first (more specific match)
            if (
                isinstance(stmt.value, ast.Call)
                and isinstance(stmt.value.func, ast.Attribute)
                and stmt.value.func.attr == "set_defaults"
                and isinstance(stmt.value.func.value, ast.Name)
            ):
                _handle_set_defaults(stmt, state)
            else:
                _handle_chained_add_parser(stmt, state)

    return state.leaf_commands


@lru_cache(maxsize=64)
def _build_import_map(source: str) -> Mapping[str, str]:
    """Return function_name -> module_path mapping.

    Collects bindings from two shapes:
    1. Top-level ``from X import Y`` statements.
    2. ``_LAZY_HANDLERS: dict[str, str] = {"Y": "X", ...}`` dict literals
       used by parser modules that defer handler imports.

    Memoized on the source text, which is what the function is a pure function of.
    ``_resolve_handler_docstring`` calls this once per CLI command against the same
    handful of parser sources; without the cache the AST is re-parsed and re-walked
    per command (measured: 281 ``ast.parse`` calls and 3.4M ``ast.walk`` iterations
    for one ``build_gap_report``). Returns a read-only mapping so a caller cannot
    mutate the shared cached value.

    Returns:
        A read-only mapping of handler name to the module it is imported from or lazily resolved
        through.

    """
    tree = ast.parse(source)
    import_map: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module is not None:
            for alias in node.names:
                func_name = alias.asname or alias.name
                import_map[func_name] = node.module
        elif isinstance(node, ast.AnnAssign | ast.Assign):
            targets = [node.target] if isinstance(node, ast.AnnAssign) else node.targets
            is_lazy_handlers = any(
                isinstance(t, ast.Name) and t.id == "_LAZY_HANDLERS" for t in targets
            )
            if not is_lazy_handlers or not isinstance(node.value, ast.Dict):
                continue
            for key, value in zip(node.value.keys, node.value.values, strict=False):
                if (
                    isinstance(key, ast.Constant)
                    and isinstance(key.value, str)
                    and isinstance(value, ast.Constant)
                    and isinstance(value.value, str)
                ):
                    import_map[key.value] = value.value
    return MappingProxyType(import_map)


@lru_cache(maxsize=64)
def _extract_local_docstrings(source: str) -> Mapping[str, str]:
    """Extract docstrings from function definitions in source (any nesting depth).

    Memoized on the source text for the same reason as ``_build_import_map``.

    Returns:
        A read-only mapping of function name to its docstring, for every function that has one.

    """
    tree = ast.parse(source)
    result: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and ast.get_docstring(node) not in {None, ""}:
            result[node.name] = ast.get_docstring(node) or ""
    return MappingProxyType(result)


def _resolve_handler_docstring(handler_name: str, main_source: str) -> str | None:
    """Resolve the docstring for a handler function by importing its module.

    First checks locally-defined functions in the parser source, then falls
    back to import-based resolution for handlers defined in command modules.

    Returns:
        The handler's docstring from the parser source or its imported module; None when the handler
        cannot be located or imported, or has no docstring.

    """
    local_docs = _extract_local_docstrings(main_source)
    if handler_name in local_docs:
        return local_docs[handler_name]

    import_map = _build_import_map(main_source)
    module_path = import_map.get(handler_name)
    if module_path is None:
        return None
    try:
        mod = importlib.import_module(module_path)
        fn = getattr(mod, handler_name, None)
    except ImportError, AttributeError:
        return None
    else:
        if fn is None:
            return None
        return fn.__doc__


def _check_runbook(path: Path, command_name: str) -> tuple[bool, str]:
    """Return (passed, detail) for a runbook reference to *command_name*."""
    if not path.exists():
        return False, f"Runbook not found: {path}"
    content = path.read_text(encoding="utf-8")
    search_str = f"gz {command_name}"
    if search_str in content:
        return True, f"Found '{search_str}' in {path.name}"
    return False, f"'{search_str}' not found in {path.name}"


def check_surfaces(
    project_root: Path,
    commands: list[DiscoveredCommand],
    main_source: str,
) -> list[CommandCoverage]:
    """Check all five documentation surfaces for each discovered command.

    Returns a list of CommandCoverage objects, one per command.

    Returns:
        One coverage record per command, carrying its five surface results.

    """
    commands_dir = project_root / MANPAGE_DIR
    index_path = commands_dir / "index.md"
    operator_runbook = project_root / "docs" / "user" / "runbook.md"
    governance_runbook = project_root / "docs" / "governance" / "governance_runbook.md"

    index_content = index_path.read_text(encoding="utf-8") if index_path.exists() else ""

    results: list[CommandCoverage] = []
    for cmd in commands:
        slug = cmd.name.replace(" ", "-")
        surfaces: list[SurfaceResult] = []

        # 1. Manpage
        manpage_path = commands_dir / f"{slug}.md"
        if manpage_path.exists():
            surfaces.append(
                SurfaceResult(surface="manpage", passed=True, detail=f"Found {manpage_path.name}")
            )
        else:
            surfaces.append(
                SurfaceResult(
                    surface="manpage", passed=False, detail=f"Missing {manpage_path.name}"
                )
            )

        # 2. Index entry
        if f"{slug}.md" in index_content:
            surfaces.append(
                SurfaceResult(
                    surface="index_entry", passed=True, detail=f"'{slug}.md' found in index"
                )
            )
        else:
            surfaces.append(
                SurfaceResult(
                    surface="index_entry", passed=False, detail=f"'{slug}.md' not in index"
                )
            )

        # 3-4. Runbooks. A deprecated verb INVERTS this contract: the runbooks
        # must not prescribe it (`gz validate --deprecated-verb-prescription`,
        # GHI #705), so absence is the passing state. Without this inversion the
        # two checks contradict — cross-coverage would demand the very reference
        # the prescription scope fails closed on.
        deprecated = find_deprecated_verb(cmd.name)
        for surface_name, runbook_path in (
            ("operator_runbook", operator_runbook),
            ("governance_runbook", governance_runbook),
        ):
            passed, detail = _check_runbook(runbook_path, cmd.name)
            if deprecated is not None:
                present = passed
                passed = not present
                detail = (
                    f"deprecated verb correctly absent (successor: `{deprecated.successor}`)"
                    if passed
                    else (
                        f"deprecated verb still prescribed here; repoint to "
                        f"`{deprecated.successor}` (GHI {deprecated.ghi})"
                    )
                )
            surfaces.append(SurfaceResult(surface=surface_name, passed=passed, detail=detail))

        # 5. Docstring
        if cmd.handler_name not in {None, ""}:
            doc = _resolve_handler_docstring(cmd.handler_name, main_source)
            if doc is not None and doc.strip():
                surfaces.append(
                    SurfaceResult(
                        surface="docstring",
                        passed=True,
                        detail=f"{cmd.handler_name}() has docstring",
                    )
                )
            else:
                surfaces.append(
                    SurfaceResult(
                        surface="docstring",
                        passed=False,
                        detail=f"{cmd.handler_name}() has no docstring",
                    )
                )
        else:
            surfaces.append(
                SurfaceResult(surface="docstring", passed=False, detail="No handler name resolved")
            )

        results.append(
            CommandCoverage(
                command=cmd.name,
                surfaces=surfaces,
                all_passed=all(s.passed for s in surfaces),
            )
        )

    return results


def find_orphaned_docs(
    project_root: Path,
    discovered_names: set[str],
) -> list[OrphanedDoc]:
    """Find documentation referencing commands that no longer exist.

    Checks manpage files in docs/user/manpages/ against discovered commands.

    Returns:
        One orphan record per manpage whose slug maps to no discovered command or parent verb; empty
        when there are none.

    """
    orphans: list[OrphanedDoc] = []

    # Check manpage files whose slug doesn't map to a discovered command.
    # Build a slug set from discovered names so hyphenated commands like
    # "adr audit-check" match their manpage slug "adr-audit-check".
    discovered_slugs = {name.replace(" ", "-") for name in discovered_names}
    # Parent-verb landing pages (e.g. arb.md, plan.md) are not leaf commands
    # but document the subcommand group. A slug that matches the first word
    # of any discovered "<parent> <sub>" command is a parent-verb page, not
    # an orphan.
    parent_verbs = {name.split(" ", 1)[0] for name in discovered_names if " " in name}
    commands_dir = project_root / MANPAGE_DIR
    if commands_dir.exists():
        for md_file in sorted(commands_dir.glob("*.md")):
            if md_file.name == "index.md":
                continue
            slug = md_file.stem  # filename without .md
            if slug in discovered_slugs or slug in parent_verbs:
                continue
            orphans.append(
                OrphanedDoc(
                    surface="manpage",
                    reference=md_file.relative_to(project_root).as_posix(),
                    detail=f"Manpage '{md_file.name}' has no matching discovered command",
                )
            )

    return orphans


def _read_cli_sources(project_root: Path) -> str:
    """Read gzkit parser and registrar sources beneath the configured source root."""
    config = GzkitConfig.load(project_root / ".gzkit.json")
    package_dir = project_root / config.paths.source_root / "gzkit"
    cli_dir = package_dir / "cli"
    main_source = (cli_dir / "main.py").read_text(encoding="utf-8")
    parts = [main_source]
    for parser_file in sorted(cli_dir.glob("parser_*.py")):
        parts.append(parser_file.read_text(encoding="utf-8"))
    # Some command groups register parsers from their package __init__.py
    # (e.g. commands/content/__init__.py owns register_content_parsers) or
    # from a flat module (commands/insights.py owns register_insights_parsers).
    # Include both so the AST scanner discovers their leaf subcommands.
    commands_dir = package_dir / "commands"
    registrars = [*commands_dir.glob("*/__init__.py"), *commands_dir.glob("*.py")]
    for cmd_init in sorted(registrars):
        text = cmd_init.read_text(encoding="utf-8")
        if "register_" in text and "add_parser" in text:
            parts.append(text)
    return "\n".join(parts)


def scan_cli_commands(project_root: Path | None = None) -> list[DiscoveredCommand]:
    """Discover all CLI commands by AST-scanning cli/main.py and parser modules.

    Returns a list of DiscoveredCommand named tuples, one per leaf subcommand.

    Returns:
        One discovered command per leaf subcommand.

    """
    if project_root is None:
        project_root = get_project_root()
    source = _read_cli_sources(project_root)
    return discover_commands(source)


def _apply_manifest_exemptions(
    project_root: Path,
    coverage_list: list[CommandCoverage],
) -> list[CommandCoverage]:
    """Override surface results with manifest exemptions.

    When the doc-coverage manifest sets a surface to ``false`` for a command,
    that surface is exempt from checks.  Replace failing results with a
    synthetic pass so they do not block the audit.

    Returns:
        The coverage list with failing results on manifest-exempt surfaces replaced by synthetic
        passes; the list unchanged when the manifest cannot be loaded.

    """
    from gzkit.doc_coverage.manifest import load_manifest  # noqa: PLC0415

    try:
        manifest = load_manifest(project_root)
    except FileNotFoundError, ValueError:
        return coverage_list

    patched: list[CommandCoverage] = []
    for cmd_cov in coverage_list:
        entry = manifest.commands.get(cmd_cov.command)
        if entry is None:
            patched.append(cmd_cov)
            continue

        required = entry.surfaces.model_dump()
        new_surfaces: list[SurfaceResult] = []
        for sr in cmd_cov.surfaces:
            if not sr.passed and not required.get(sr.surface, True):
                new_surfaces.append(
                    SurfaceResult(
                        surface=sr.surface,
                        passed=True,
                        detail=f"exempt (manifest {sr.surface}=false)",
                    )
                )
            else:
                new_surfaces.append(sr)
        patched.append(
            CommandCoverage(
                command=cmd_cov.command,
                surfaces=new_surfaces,
                all_passed=all(s.passed for s in new_surfaces),
            )
        )
    return patched


def check_surfaces_report(project_root: Path | None = None) -> CoverageReport:
    """Run a full documentation coverage scan and return a CoverageReport.

    Discovers commands via AST, checks all five surfaces per command, and
    identifies any orphaned documentation referencing removed commands.

    Returns:
        The report with discovery and coverage counts, per-command coverage, orphans, and ``passed``
        true only when there are no gaps and no orphans.

    """
    if project_root is None:
        project_root = get_project_root()
    source = _read_cli_sources(project_root)
    commands = discover_commands(source)
    coverage_list = check_surfaces(project_root, commands, source)
    coverage_list = _apply_manifest_exemptions(project_root, coverage_list)
    discovered_names = {c.name for c in commands}
    orphaned = find_orphaned_docs(project_root, discovered_names)

    fully_covered = sum(1 for c in coverage_list if c.all_passed)
    with_gaps = len(coverage_list) - fully_covered

    return CoverageReport(
        commands_discovered=len(commands),
        commands_fully_covered=fully_covered,
        commands_with_gaps=with_gaps,
        coverage=coverage_list,
        orphaned=orphaned,
        passed=with_gaps == 0 and len(orphaned) == 0,
    )
