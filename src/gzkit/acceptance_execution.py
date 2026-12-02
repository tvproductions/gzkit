"""Execute acceptance proof against canonical obligations and exact inputs (GHI #985).

The conservative input roster deliberately invalidates proof on any source, test,
fixture, rule or configuration change. Evidence/history prose is not a dependency.
These executions establish observations; independent review still judges whether
an oracle and its negative control express the requirement.
"""

import hashlib
import json
import os
import re
import subprocess
import tempfile
import uuid
from pathlib import Path
from typing import Any

import yaml
from gz_mutation_witness import Mutation, run_mutation_sweep

from gzkit.acceptance import Obligation, Proof
from gzkit.acceptance_package import STORE_PATH, PackageContract, binds_by_mutation
from gzkit.config import GzkitConfig
from gzkit.executables import resolve_argv
from gzkit.frontmatter import read_frontmatter
from gzkit.governance.req_coverage import discover_covers
from gzkit.red_witness import refuse_nested_witness, witnessing
from gzkit.req_kind_fence import resolve_fence_proof
from gzkit.req_kind_support import ScopeDispatcher, resolve_support_proof
from gzkit.triangle import extract_reqs_from_brief
from gzkit.unit_run_provenance import read_test_observations


class AcceptanceInputEscapeError(ValueError):
    """An acceptance input path resolves outside the project root."""

    def __init__(self, path: Path) -> None:
        """Build the refusal message from ``path``."""
        self.path = path
        super().__init__(f"Acceptance input escapes project: {path}")


class UnreadableBriefFrontmatterError(ValueError):
    """A brief's frontmatter cannot be read."""

    def __init__(self, brief: Path) -> None:
        """Build the refusal message from ``brief``."""
        self.brief = brief
        super().__init__(f"Brief frontmatter is not readable: {brief}")


class UnidentifiedBriefError(ValueError):
    """A brief's frontmatter names no ID or no parent ADR."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Acceptance requires an identified brief and parent ADR")


class NonUniqueRequirementsError(ValueError):
    """A brief parses to no requirements or to repeated requirement IDs."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Acceptance requires unique parsed requirements")


class RequirementRosterMismatchError(ValueError):
    """A brief's `reqs:` roster disagrees with its parsed acceptance criteria."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Brief requirement roster disagrees with parsed acceptance criteria")


class UndeclaredProofKindError(ValueError):
    """An acceptance obligation declares no proof kind."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Every acceptance obligation must declare its proof kind")


class ParentAdrResolutionError(ValueError):
    """A brief's parent ADR resolves to no file or to more than one."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Acceptance requires exactly one canonical parent ADR")


class DependencySymlinkError(ValueError):
    """An audited acceptance dependency is a symlink."""

    def __init__(self, member: Path) -> None:
        """Build the refusal message from ``member``."""
        self.member = member
        super().__init__(f"Acceptance dependency symlinks are unsupported: {member}")


class MutationSourceError(ValueError):
    """A semantic mutation targets a file outside the project's production source."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Semantic mutations must target a project production source file")


class BehaviorProofInputsError(ValueError):
    """A BEHAVIOR proof lacks a source, mutations or unique test selectors."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("BEHAVIOR proof requires source, mutations and unique full test selectors")


class UncoveringSelectorError(ValueError):
    """A test selector does not cover the nominated requirement."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Every full test selector must cover the nominated requirement")


class MutationTestNominationError(ValueError):
    """A mutation nominates no tests, or tests outside the selected covering set."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Each mutation must nominate full selected covering test IDs")


class NonCanonicalObligationError(ValueError):
    """A proof is requested for a requirement that is not a canonical obligation."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Requirement is not a canonical acceptance obligation")


class ExecutionConditionKeyError(ValueError):
    """An execution condition key is empty or is not an environment variable name."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Execution condition keys must be nonempty environment names")


class NonBehaviorControlError(ValueError):
    """A non-BEHAVIOR obligation is given mutation controls or test selectors."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Non-BEHAVIOR obligations use their canonical proof resolver")


#: What acceptance reads a contract from: a brief, or a work package (RO-14 act 5).
AcceptanceSource = Path | PackageContract

# These sections carry workflow history, not the contract being accepted. All
# other sections are conservatively included, including unknown new headings.
_NARRATIVE = (
    "evidence",
    "human attestation",
    "attestation block",
    "completion checklist",
    "tracked defects",
    "review history",
    "historical",
    "step 4",
    "stage 4",
)
_IGNORED_PARTS = {"__pycache__", ".pytest_cache", ".ruff_cache", ".git", ".venv"}
# CI definitions are part of the conservative input audit population, not a
# configured resource being loaded. Keep this declaration local (GHI #938).
_AUDIT_SUBJECT_LITERALS: tuple[str, ...] = (".github/workflows",)
_CONFIG_FILES = (
    ".gzkit.json",
    ".gzkit/manifest.json",
    "pyproject.toml",
    "uv.lock",
    "setup.cfg",
    "setup.py",
    "tox.ini",
    "ruff.toml",
    ".ruff.toml",
    "mypy.ini",
    "Makefile",
    "requirements.txt",
    ".python-version",
)


def _json(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def proof_claim_digest(root: Path, payload: dict[str, Any]) -> str:
    """Fingerprint specification and results, excluding only occurrence noise.

    Keep control outcomes, actual assertion output, selectors and invocation.
    Unittest elapsed time and isolated cache paths do not change the claim.
    Versioned fingerprints are produced afresh, never inferred for legacy rows.

    Returns:
        "v1:" followed by the SHA-256 of the canonical JSON of the payload with elapsed times, the
        project path and `pycache_prefix` keys normalised away.

    """

    def stable(value: object) -> object:
        if isinstance(value, dict):
            return {key: stable(item) for key, item in value.items() if key != "pycache_prefix"}
        if isinstance(value, list):
            return [stable(item) for item in value]
        if isinstance(value, str):
            return re.sub(r"(Ran \d+ tests? in )\d+(?:\.\d+)?s", r"\1<elapsed>s", value).replace(
                str(root.resolve()), "<project>"
            )
        return value

    return "v1:" + _sha(_json(stable(payload)).encode())


def execution_conditions_digest(keys: tuple[str, ...]) -> str:
    """Hash only explicitly declared environment dependencies, without exposing values."""
    return _sha(_json({key: os.environ.get(key) for key in keys}).encode())


def _inside(root: Path, path: Path) -> Path:
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise AcceptanceInputEscapeError(path)
    return resolved


def _normative_body(content: str) -> str:
    """Retain normative sections while excluding explicit evidence/history sections."""
    lines: list[str] = []
    excluded = False
    fence: str | None = None
    for line in content.splitlines():
        stripped = line.strip()
        marker = re.match(r"^(`{3,}|~{3,})(.*)$", stripped)
        if marker:
            delimiter, suffix = marker.groups()
            if fence is None:
                fence = delimiter
            elif delimiter[0] == fence[0] and len(delimiter) >= len(fence) and not suffix.strip():
                fence = None
        if fence is None and line.startswith("## "):
            title = line[3:].strip().casefold()
            excluded = title in _NARRATIVE
        if not excluded:
            # Completion checkbox state is accounting, not changed intent.
            lines.append(re.sub(r"^(-\s+)\[[xX ]\]", r"\1[ ]", line))
    return "\n".join(lines).strip()


def _frontmatter_parts(content: str) -> tuple[str, str]:
    lines = content.replace("\ufeff", "").splitlines()
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    return "\n".join(lines[1:end]), "\n".join(lines[end + 1 :])


def _brief_contract(root: Path, brief_path: AcceptanceSource) -> dict[str, Any]:
    if isinstance(brief_path, PackageContract):
        return brief_path.contract
    brief = _inside(root, brief_path)
    content = brief.read_text(encoding="utf-8")
    frontmatter = read_frontmatter(content)
    if not frontmatter.is_readable:
        raise UnreadableBriefFrontmatterError(brief)
    raw, body = _frontmatter_parts(content)
    metadata = yaml.safe_load(raw)
    if not isinstance(metadata, dict) or not metadata.get("id") or not metadata.get("parent"):
        raise UnidentifiedBriefError
    reqs = extract_reqs_from_brief(content, parent_obpi=metadata["id"])
    ids = [str(req.id) for req in reqs]
    roster = metadata.get("reqs")
    if not reqs or len(ids) != len(set(ids)):
        raise NonUniqueRequirementsError
    if not isinstance(roster, list) or len(roster) != len(ids) or set(roster) != set(ids):
        raise RequirementRosterMismatchError
    if any(req.taxonomy_kind is None for req in reqs):
        raise UndeclaredProofKindError
    config = GzkitConfig.load(root / ".gzkit.json")
    adr_root = _inside(root, Path(config.paths.adrs))
    candidates = list(adr_root.rglob(f"{metadata['parent']}.md"))
    if len(candidates) != 1:
        raise ParentAdrResolutionError
    parent = _inside(root, candidates[0])
    parent_content = parent.read_text(encoding="utf-8")
    if read_frontmatter(parent_content).is_readable:
        parent_content = _frontmatter_parts(parent_content)[1]
    return {
        "brief": brief.relative_to(root.resolve()).as_posix(),
        "id": metadata["id"],
        "parent": metadata["parent"],
        "brief_contract": _normative_body(body),
        "metadata": {
            key: metadata[key]
            for key in (
                "lane",
                "kind",
                "sensitivity",
                "allowed_paths",
                "denied_paths",
                "verification",
            )
            if key in metadata
        },
        "parent_path": parent.relative_to(root.resolve()).as_posix(),
        "parent_contract": _normative_body(parent_content),
        "requirements": [
            {"id": str(r.id), "kind": r.taxonomy_kind, "statement": r.description} for r in reqs
        ],
    }


def canonical_obligations(root: Path, brief_path: AcceptanceSource) -> list[Obligation]:
    """Read obligations through the existing REQ parser and validate its complete roster."""
    root = root.resolve()
    contract = _brief_contract(root, brief_path)
    digest = _sha(_json(contract).encode())
    authority = contract.get("authority", f"{contract['brief']}#acceptance-criteria")
    return [
        Obligation.model_validate(
            {
                "id": req["id"],
                "kind": req["kind"],
                "statement": req["statement"],
                "authority": authority,
                "contract_digest": digest,
            }
        )
        for req in contract["requirements"]
    ]


def _input_paths(root: Path) -> tuple[set[Path], Path, Path]:
    config = GzkitConfig.load(root / ".gzkit.json")
    source = _inside(root, Path(config.paths.source_root))
    tests = _inside(root, Path(config.paths.tests_root))
    paths = {source, tests}
    paths.update(
        _inside(root, Path(name))
        for name in (
            "features",
            "data",
            "scripts",
            config.paths.canonical_rules,
            config.paths.canonical_schemas,
            ".github/workflows",
            *_CONFIG_FILES,
        )
    )
    return paths, source, tests


def _is_audited(relative: Path) -> bool:
    """Say whether a roster member counts; a package's evidence is appended to the store.

    Returns:
        True for a member the digest reads.

    """
    ignored = any(part in _IGNORED_PARTS for part in relative.parts)
    return not ignored and relative.as_posix() != STORE_PATH


def _file_roster(root: Path) -> dict[str, str]:
    """Hash every file in the audited input population, by content.

    Added and deleted files change the roster because absent members are
    recorded as ``missing`` and present ones by content digest -- git is never
    consulted.

    Returns:
        Mapping of each POSIX relative path to its content digest, with each input root itself
        marked "directory" or "missing".

    Raises:
        DependencySymlinkError: when an audited member is a symlink.

    """
    paths, _, _ = _input_paths(root)
    roster: dict[str, str] = {}
    for path in sorted(paths):
        members = sorted(path.rglob("*")) if path.is_dir() else [path]
        roster[path.relative_to(root).as_posix()] = "directory" if path.is_dir() else "missing"
        for member in members:
            if not _is_audited(member.relative_to(root)):
                continue
            if member.is_symlink():
                raise DependencySymlinkError(member)
            if member.is_file():
                _inside(root, member)
                roster[member.relative_to(root).as_posix()] = _sha(member.read_bytes())
    return roster


def digest_components(root: Path, brief_path: AcceptanceSource) -> dict[str, str]:
    """Return the two terms :func:`input_digest` composes, separately digested.

    Callers refusing a stale record use this to name WHICH term moved. The
    previous single opaque digest forced every refusal to say "stale file
    contents", which sent a reader looking for a file change that need not
    exist (GHI #989).

    Returns:
        Mapping with a "files" digest of the audited file roster and a "contract" digest of the
        brief contract.

    """
    root = root.resolve()
    contract = _brief_contract(root, brief_path)
    return {
        "files": _sha(_json(_file_roster(root)).encode()),
        "contract": _sha(_json(contract).encode()),
    }


def input_digest(root: Path, brief_path: AcceptanceSource) -> str:
    """Hash the reviewed INPUTS: the audited file population and the contract.

    Ledger/receipts are excluded because proof execution appends to them. SUPPORT
    resolvers must be re-run when readiness is evaluated.

    The executing process's environment is deliberately NOT hashed (GHI #989).
    This digest answers "were these the reviewed inputs", and a reviewer's own
    ``os.environ``, interpreter build, and platform string are provenance of its
    execution, never identity of what it read. Hashing them made an
    independently-executed review structurally unimportable: the mandated tier-1
    cross-vendor adversary, a CI runner, and a second terminal each recompute a
    different digest from a byte-identical tree, so the record they produce is
    refused for a reason unrelated to whether anything changed. Execution
    context stays recorded in each proof's own evidence payload, where it is
    provenance rather than a gate.

    Returns:
        SHA-256 hex digest of the canonical JSON of both digest components.

    """
    return _sha(_json(digest_components(root, brief_path)).encode())


def _covering_selectors(root: Path, req_id: str, tests: Path) -> set[str]:
    result: set[str] = set()
    for ref in discover_covers(req_id, tests):
        path = _inside(root, Path(ref.file_path))
        module = ".".join(path.relative_to(root).with_suffix("").parts)
        result.add(f"{module}.{ref.qualified_name}")
    return result


def _restored_run(root: Path, command: list[str], selectors: list[str]) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as cache:
        env = dict(os.environ, PYTHONPYCACHEPREFIX=cache)
        run = subprocess.run(  # noqa: S603 — the unittest argv this module builds; executable resolved
            resolve_argv(command),
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
            errors="replace",
            check=False,
            timeout=600,
        )
    output = (run.stdout or "") + (run.stderr or "")
    executed, failures, count = read_test_observations(output)
    return {
        "exit_status": run.returncode,
        "output": output,
        "executed_tests": sorted(executed),
        "tests_run": count,
        "green": run.returncode == 0
        and count > 0
        and not failures
        and set(selectors).issubset(executed),
    }


def _production_control_source(root: Path, source: Path, production: Path, tests: Path) -> Path:
    """Refuse controls that would mutate tests, canon, or files outside production."""
    source = _inside(root, source)
    if (
        not source.is_file()
        or not source.is_relative_to(production)
        or source.is_relative_to(tests)
        or source.suffix != ".py"
        or any(
            part in {".gzkit", "features", "data", "docs", ".github"}
            for part in source.relative_to(root).parts
        )
    ):
        raise MutationSourceError
    return source


def _validate_behavior_inputs(
    root: Path, req_id: str, source: Path | None, mutations: list[Mutation], selectors: list[str]
) -> Path:
    """Bind each requested control to a full covering test before executing it."""
    _, production, tests = _input_paths(root)
    if not source or not mutations or not selectors or len(set(selectors)) != len(selectors):
        raise BehaviorProofInputsError
    source = _production_control_source(root, source, production, tests)
    # A catalog REQ has no `@covers` scan; its selectors bind by killing mutants.
    if not binds_by_mutation(req_id):
        covering = _covering_selectors(root, req_id, tests)
        if not set(selectors).issubset(covering):
            raise UncoveringSelectorError
    for mutation in mutations:
        if not mutation.expected_tests or not set(mutation.expected_tests).issubset(selectors):
            raise MutationTestNominationError
    return source


def _behavior_evidence(
    root: Path, req_id: str, source: Path | None, mutations: list[Mutation], selectors: list[str]
) -> tuple[dict[str, Any], bool]:
    """Execute validated controls, repeat the restored baseline, and retain observations.

    The sweep mutates and tests *root* itself, so it is a witness of *root*: refused when
    a witness above this run already witnesses that repository or tree, and marked for the
    test runs it starts (GHI #1422).

    Returns:
        The evidence payload (command, source, mutations, sweep, restored run) and whether
        the controls prove the REQ.

    """
    source = _validate_behavior_inputs(root, req_id, source, mutations, selectors)
    command = ["uv", "run", "-m", "unittest", *selectors, "-v"]
    refuse_nested_witness(root)
    with witnessing(root):
        sweep = run_mutation_sweep(
            source=source, mutations=mutations, command=command, project_root=root
        )
        restored = _restored_run(root, command, selectors)
    valid = (
        sweep.baseline_green
        and sweep.is_conclusive
        and sweep.killed == len(mutations)
        and sweep.source_sha256 == sweep.restored_source_sha256
        and set(selectors).issubset(sweep.baseline_executed_tests)
        and restored["green"]
    )
    return {
        "command": command,
        "source": source.relative_to(root).as_posix(),
        "mutations": [mutation.model_dump(mode="json") for mutation in mutations],
        "sweep": sweep.model_dump(mode="json"),
        "restored": restored,
    }, bool(valid)


def prove(
    root: Path,
    brief_path: AcceptanceSource,
    req_id: str,
    *,
    source: Path | None = None,
    mutations: list[Mutation] | None = None,
    selectors: list[str] | None = None,
    environment_keys: tuple[str, ...] = (),
    dispatch_scope: ScopeDispatcher,
) -> Proof:
    """Execute the required proof channel, returning observed valid or invalid evidence.

    A SUPPORT obligation's cited validator scope runs through *dispatch_scope*, which
    the command layer supplies (GHI #1267, item (c)).

    Returns:
        The proof record: valid only when the channel passed and neither the input nor
        the declared execution conditions changed while it ran.

    Raises:
        NonCanonicalObligationError: *req_id* is not one of the brief's obligations.
        ExecutionConditionKeyError: an environment key is empty or holds ``=``.
        NonBehaviorControlError: controls were given for a non-BEHAVIOR obligation.

    """
    root = root.resolve()
    obligations = {item.id: item for item in canonical_obligations(root, brief_path)}
    if req_id not in obligations:
        raise NonCanonicalObligationError
    obligation = obligations[req_id]
    if any(not key.strip() or "=" in key for key in environment_keys):
        raise ExecutionConditionKeyError
    environment_keys = tuple(sorted(set(environment_keys)))
    conditions = execution_conditions_digest(environment_keys)
    before = input_digest(root, brief_path)
    selectors = selectors or []
    mutations = mutations or []
    payload: dict[str, object]
    if obligation.kind == "BEHAVIOR":
        payload, valid = _behavior_evidence(root, req_id, source, mutations, selectors)
    else:
        if source or mutations or selectors:
            raise NonBehaviorControlError
        if obligation.kind == "SUPPORT":
            result = resolve_support_proof(
                obligation.statement, root, dispatch_scope=dispatch_scope, req_id=req_id
            )
            resolver = "gzkit.req_kind_support.resolve_support_proof"
        else:
            result = resolve_fence_proof(req_id, root, obligation.statement)
            resolver = "gzkit.req_kind_fence.resolve_fence_proof"
        payload = {"resolver": resolver, "result": result}
        valid = result == "pass"
    after = input_digest(root, brief_path)
    valid = (
        valid and before == after and conditions == execution_conditions_digest(environment_keys)
    )
    payload.update(
        {
            "input_before": before,
            "input_after": after,
            "environment_keys": environment_keys,
            "conditions_digest": conditions,
        }
    )
    return Proof(
        id=f"proof-{uuid.uuid4().hex}",
        obligation_id=req_id,
        contract_digest=obligation.contract_digest,
        input_digest=before,
        selectors=tuple(selectors),
        evidence=_json(payload),
        valid=valid and before == after,
        claim_digest=proof_claim_digest(root, payload) if valid and before == after else None,
        environment_keys=environment_keys,
        conditions_digest=conditions,
    )
