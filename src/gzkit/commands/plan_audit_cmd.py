"""Plan-audit CLI: structural prerequisite checks for OBPI plan alignment."""

import json
import posixpath
import re
import sys
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

from gzkit.commands.common import console
from gzkit.core.id_resolver import IdentityContext, ancestor_id
from gzkit.core.models import ADR_SHORT_ID_BODY, IdKind, adr_short_id
from gzkit.governance.brief_path_validity import (
    allowed_path_resolves as _allowed_path_resolves,  # noqa: F401  (test import)
)
from gzkit.governance.brief_path_validity import (
    check_brief_path_validity as _check_brief_path_validity,
)
from gzkit.governance.brief_path_validity import (
    extract_allowed_paths as _extract_allowed_paths,
)
from gzkit.governance.brief_path_validity import (
    extract_brief_creates_paths as _extract_brief_creates_paths,
)
from gzkit.governance.brief_path_validity import (
    extract_plan_creates_paths as _extract_plan_creates_paths,
)
from gzkit.governance.brief_path_validity import (
    vendor_mirror_canonical as _vendor_mirror_canonical,  # noqa: F401  (test import)
)
from gzkit.obpi_dispatch_channel import project_identity_context


def _canonicalize_obpi_id(project_root: Path, obpi_id: str) -> str:
    """Expand a short-form OBPI ID to its full slug via the ledger graph.

    GHI #187 — the plan-audit writer previously persisted the raw input
    verbatim (e.g. ``OBPI-0.0.16-05``) while ``gz obpi pipeline`` wrote the
    full slug (``OBPI-0.0.16-05-status-vocab-mapping``) into the pipeline
    marker. ``pipeline-gate.py`` compares the two literals and blocks on
    mismatch. Canonicalizing at the writer closes the mismatch class for
    this layer — same fix shape as GHI #114's ``resolve_obpi`` repair.

    Returns the input unchanged when the ID cannot be resolved through the
    graph (missing brief, uninitialized ledger, etc.) so the surrounding
    gap-check still surfaces a clear "brief not found" message instead of
    an opaque resolver error.

    GHI #666 — an ``ObpiAmbiguityError`` is NOT swallowed. Returning the
    un-expanded id on ambiguity writes a short-form receipt that can never match
    the full-slug pipeline marker, and the failure resurfaces three layers away
    as ``pipeline-gate``'s misleading "Pipeline not invoked". Fail loud here,
    where the cause is known.

    Returns:
        The canonical OBPI id, or ``obpi_id`` unchanged when it cannot be resolved.

    """
    from gzkit.commands.common import GzCliError, ObpiAmbiguityError, resolve_obpi
    from gzkit.config import load_config
    from gzkit.ledger import Ledger

    try:
        config = load_config()
        ledger = Ledger(project_root / config.paths.ledger)
        canonical, _ = resolve_obpi(project_root, config, ledger, obpi_id)
    except ObpiAmbiguityError:
        raise
    except GzCliError, OSError, ValueError:
        return obpi_id
    return canonical


def plan_audit_cmd(obpi_id: str, as_json: bool) -> None:
    """Run structural prerequisite checks for plan-audit and write receipt."""
    from gzkit.commands.common import ensure_initialized, get_project_root

    ensure_initialized()
    project_root = get_project_root()

    # GHI #187: canonicalize short-form input to the full slug before any
    # downstream lookup or receipt write. This keeps the plan-audit receipt
    # in lockstep with the pipeline marker's obpi_id.
    obpi_id = _canonicalize_obpi_id(project_root, obpi_id)

    gaps: list[str] = []

    # 1. Resolve OBPI -> ADR, stored fields first (RP-0002 task 4)
    adr_id = _derive_adr_id(obpi_id, project_identity_context(project_root))
    if adr_id in {None, ""}:
        gaps.append(f"Cannot derive ADR ID from {obpi_id}")

    # 2. Find ADR package directory
    adr_dir = _find_adr_dir(project_root, adr_id) if adr_id not in {None, ""} else None
    if adr_id not in {None, ""} and not adr_dir:
        gaps.append(f"ADR directory not found for {adr_id}")

    # 3. Find OBPI brief
    brief_path = _find_brief(adr_dir, obpi_id) if adr_dir else None
    if adr_dir and not brief_path:
        gaps.append(f"OBPI brief not found for {obpi_id}")

    # 4. Find plan file (dual-scan project-local + ~/.claude/plans/, see #128)
    from gzkit.pipeline_markers import find_plan_for_obpi, pipeline_plans_dir

    plans_dir = pipeline_plans_dir(project_root)
    plan_file = find_plan_for_obpi(project_root, obpi_id)
    if not plan_file:
        gaps.append(f"No plan file found for {obpi_id} in .claude/plans/ or ~/.claude/plans/")

    # 5+6. Path overlap (GHI #152) + allowed-path validity (GHI #393)
    target_allowed: list[str] | None = None
    if brief_path:
        brief_gaps, target_allowed = _gather_brief_path_gaps(project_root, brief_path, plan_file)
        gaps.extend(brief_gaps)

    # 7. Sibling-ADR scope-collision scan (GHI #152 — advisory, not gap-producing).
    collisions: list[dict[str, str | list[str]]] = []
    if brief_path and adr_id not in {None, ""} and target_allowed not in (None, []):
        collisions = _scan_sibling_adr_collisions(
            project_root=project_root,
            target_adr_id=adr_short_id(adr_id) or adr_id,
            target_obpi_id=obpi_id,
            target_allowed=target_allowed,
        )

    # Write receipt and emit output
    _emit_result(obpi_id, gaps, plans_dir, plan_file, as_json, collisions=collisions)


def _emit_result(
    obpi_id: str,
    gaps: list[str],
    plans_dir: Path,
    plan_file: Path | None,
    as_json: bool,
    *,
    collisions: list[dict[str, str | list[str]]] | None = None,
) -> None:
    """Write receipt file and emit human or JSON output."""
    from gzkit.pipeline_markers import pipeline_receipt_path

    verdict = "PASS" if not gaps else "FAIL"
    receipt: dict[str, object] = {
        "obpi_id": obpi_id,
        "timestamp": datetime.now(UTC).isoformat(),
        "verdict": verdict,
        "plan_file": plan_file.name if plan_file else None,
        "gaps_found": len(gaps),
    }
    if gaps:
        receipt["gaps"] = gaps
    if collisions not in (None, []):
        receipt["scope_collisions"] = collisions

    receipt_path = pipeline_receipt_path(plans_dir, obpi_id)
    plans_dir.mkdir(parents=True, exist_ok=True)
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")

    if as_json:
        print(json.dumps(receipt, indent=2))
    else:
        if verdict == "PASS":
            console.print(f"[green]PASS:[/green] {obpi_id} -- all structural prerequisites met")
        else:
            console.print(f"[red]FAIL:[/red] {obpi_id} -- {len(gaps)} gap(s) found:")
            for gap in gaps:
                console.print(f"  - {gap}")
        if collisions not in (None, []):
            console.print(
                f"[yellow]DRIFTED -- scope-collision:[/yellow] "
                f"{len(collisions)} sibling-ADR overlap(s) detected (advisory):"
            )
            for c in collisions:
                contested = c["contested_paths"]
                paths = ", ".join(contested) if isinstance(contested, list) else ""
                console.print(f"  - {c['sibling_adr']} / {c['sibling_obpi']} -- contested: {paths}")
        console.print(f"  Receipt: {receipt_path}")

    if verdict == "FAIL":
        sys.exit(1)


def _derive_adr_id(obpi_id: str, context: IdentityContext) -> str | None:
    """Read an OBPI's ADR through the identity seam, its stored parent first.

    The short form and the full slug name the same OBPI, so both reach the same ADR
    (GHI #187); the ADR is the one the ledger or the brief records, and the id's
    spelling only where neither does (RP-0002 task 4, finding 2).

    Returns:
        The ADR's canonical id, or None when the OBPI names none.

    """
    return ancestor_id(obpi_id, IdKind.ADR, context)


def _find_adr_dir(project_root: Path, adr_id: str) -> Path | None:
    """Find the ADR package directory by scanning standard locations."""
    adr_base = project_root / "docs" / "design" / "adr"
    if not adr_base.exists():
        return None
    for series_dir in adr_base.iterdir():
        if not series_dir.is_dir():
            continue
        for pkg_dir in series_dir.iterdir():
            if pkg_dir.is_dir() and pkg_dir.name.startswith(adr_id):
                return pkg_dir
    return None


def _find_brief(adr_dir: Path, obpi_id: str) -> Path | None:
    """Find the OBPI brief file within an ADR package."""
    obpis_dir = adr_dir / "obpis"
    if not obpis_dir.exists():
        return None
    for brief in obpis_dir.glob("*.md"):
        if obpi_id in brief.name:
            return brief
    return None


def _find_plan_file(plans_dir: Path, obpi_id: str) -> Path | None:
    """Legacy single-directory plan finder retained for backwards compat.

    Prefer :func:`gzkit.pipeline_markers.find_plan_for_obpi`, which scans both
    the project-local and global plan directories (see #128).

    Returns:
        The most recently modified plan mentioning ``obpi_id``, or None when the directory is absent
        or nothing matches.

    """
    if not plans_dir.exists():
        return None
    candidates = []
    for f in plans_dir.glob("*.md"):
        if f.name.startswith("."):
            continue
        try:
            content = f.read_text(encoding="utf-8")
            if obpi_id in content:
                candidates.append(f)
        except OSError:
            continue
    if not candidates:
        return None
    return max(candidates, key=lambda p: p.stat().st_mtime)


def _paths_overlap(a: str, b: str) -> bool:
    """Return True when two declared paths share a directory-prefix relationship.

    Separator-aware: ``src/gzkit/a`` does not overlap ``src/gzkit/arb``.

    Returns:
        True when the paths are equal or one is a directory prefix of the other; False otherwise,
        including when either is empty.

    """
    a = a.rstrip("/")
    b = b.rstrip("/")
    if not a or not b:
        return False
    if a == b:
        return True
    return b.startswith(a + "/") or a.startswith(b + "/")


def _is_specific_path(path: str) -> bool:
    """Return True when the path is specific enough to yield useful collision signal.

    Root-level globs like ``src/``, ``tests/``, ``docs/``, or two-component
    paths like ``src/gzkit/`` are too broad -- every brief targets one of
    them. We only flag overlaps whose contested path descends at least three
    components deep.

    Returns:
        True when the path has at least three components, otherwise False.

    """
    parts = [p for p in path.rstrip("/").split("/") if p]
    return len(parts) >= 3


_ADR_ID_RE = re.compile(rf"^({ADR_SHORT_ID_BODY})")


def _adr_id_from_dir(name: str) -> str | None:
    """Recover the canonical ``ADR-X.Y.Z`` id from a package directory name."""
    match = _ADR_ID_RE.match(name)
    return match.group(1) if match else None


def _obpi_id_from_brief_name(name: str) -> str:
    """Strip the ``.md`` extension to recover the OBPI slug."""
    if name.endswith(".md"):
        return name[:-3]
    return name


def _contested_paths_between(target_allowed: list[str], sibling_allowed: list[str]) -> list[str]:
    """Return specific (non-root-glob) paths contested between two allowed-path sets.

    A sibling whose declared path is a broad glob (e.g. ``tests/``,
    ``src/gzkit/``) has not made a specific claim on the target's path; the
    overlap is a contract-style allowance, not a scope collision. Require the
    SIBLING's declared path to be specific (>= 3 components) before reporting.

    Returns:
        The specific contested paths, de-duplicated in discovery order; empty when none overlap.

    """
    contested: list[str] = []
    for tp in target_allowed:
        for sp in sibling_allowed:
            if not _paths_overlap(tp, sp):
                continue
            if not _is_specific_path(sp):
                continue
            specific = sp if len(sp) >= len(tp) else tp
            if specific not in contested:
                contested.append(specific)
    return [p for p in contested if _is_specific_path(p)]


def _sibling_obpi_collisions(
    pkg_dir: Path,
    sibling_adr: str,
    target_obpi_id: str,
    target_allowed: list[str],
) -> list[dict[str, str | list[str]]]:
    """Report allowed-path collisions against every sibling OBPI brief under ``pkg_dir``."""
    obpis_dir = pkg_dir / "obpis"
    if not obpis_dir.exists():
        return []
    collisions: list[dict[str, str | list[str]]] = []
    for brief in obpis_dir.glob("*.md"):
        sibling_obpi = _obpi_id_from_brief_name(brief.name)
        if sibling_obpi == target_obpi_id:
            continue
        sibling_allowed = _extract_allowed_paths(brief)
        if sibling_allowed in (None, []):
            continue
        specific_contested = _contested_paths_between(target_allowed, sibling_allowed)
        if specific_contested:
            collisions.append(
                {
                    "sibling_adr": sibling_adr,
                    "sibling_obpi": sibling_obpi,
                    "contested_paths": specific_contested,
                }
            )
    return collisions


def _scan_sibling_adr_collisions(
    project_root: Path,
    target_adr_id: str,
    target_obpi_id: str,
    target_allowed: list[str],
) -> list[dict[str, str | list[str]]]:
    """Scan sibling ADR packages for OBPI briefs whose allowed-paths overlap.

    GHI #152 -- plan-audit previously verified ADR<->OBPI<->Plan alignment but
    did not cross-reference sibling ADRs. OBPI-0.25.0-33 and 9 OBPI-0.27.0
    briefs claimed overlapping source files; both receipts passed. This scan
    surfaces the overlap advisorily so the agent can record a resolution
    narrative before attestation.

    Same-ADR siblings are excluded (intra-ADR scope conflicts are governed
    by the existing brief-authoring discipline). Overlaps whose contested
    paths are all root-level globs are excluded as noise.

    Returns:
        Collision records for overlapping OBPI briefs in other ADR packages; empty when the ADR tree
        is absent or none overlap.

    """
    adr_base = project_root / "docs" / "design" / "adr"
    if not adr_base.exists():
        return []

    collisions: list[dict[str, str | list[str]]] = []
    for series_dir in adr_base.iterdir():
        if not series_dir.is_dir():
            continue
        for pkg_dir in series_dir.iterdir():
            if not pkg_dir.is_dir() or not pkg_dir.name.startswith("ADR-"):
                continue
            sibling_adr = _adr_id_from_dir(pkg_dir.name)
            if sibling_adr is None or sibling_adr == target_adr_id:
                continue
            collisions.extend(
                _sibling_obpi_collisions(pkg_dir, sibling_adr, target_obpi_id, target_allowed)
            )
    return collisions


def _extract_plan_paths(plan_file: Path) -> list[str]:
    """Read explicit code-token paths plus legacy unquoted src/tests/docs paths."""
    content = plan_file.read_text(encoding="utf-8")
    code_token = r"`([^`\n]+)`"
    tokens = re.findall(code_token, content)
    for word in re.sub(code_token, "", content).split():
        token = word.strip("`*,)").rstrip(".")
        if token.removeprefix("./").startswith(("src/", "tests/", "docs/")):
            tokens.append(token)
    paths: set[str] = set()
    for token in tokens:
        if any(char.isspace() for char in token) or "://" in token:
            continue
        token = re.sub(r":\d+(?::\d+|-\d+)?$", "", token)
        if "/" in token or re.fullmatch(r"[.\w-]+\.[A-Za-z][\w-]*", token):
            paths.add(posixpath.normpath(token))
    return sorted(paths)


def _path_within_allowed(path: str, allowed: list[str]) -> bool:
    """Match project-relative paths against literal subtrees or declared globs."""
    candidate = PurePosixPath(posixpath.normpath(path))
    if candidate.is_absolute() or ".." in candidate.parts:
        return False
    for allowed_path in allowed:
        allowed_clean = posixpath.normpath(allowed_path)
        if candidate.full_match(allowed_clean, case_sensitive=True):
            return True
        if candidate.is_relative_to(PurePosixPath(allowed_clean)):
            return True
    return False


def _gather_brief_path_gaps(
    project_root: Path,
    brief_path: Path,
    plan_file: Path | None,
) -> tuple[list[str], list[str] | None]:
    """Plan-overlap (#152) and allowed-path validity (#393) gaps for one brief.

    Returns the gap list and the cached ``target_allowed`` value so the
    caller can reuse it for the sibling-ADR scope-collision scan without
    re-parsing the brief.

    Returns:
        Tuple of (gap messages, the brief's allowed paths or None when it declares none).

    """
    target_allowed = _extract_allowed_paths(brief_path)
    # The brief's own **CREATE** markers are authoritative (GHI #419 built
    # extract_brief_creates_paths for exactly this); union them with any
    # plan-level creates (GHI #403). A net-new path declared by the brief is
    # exempt from the non-existence gap even when the plan does not re-declare
    # it — otherwise every first-implementation OBPI false-positives on its own
    # CREATE files (GHI #626).
    creates_paths = _extract_brief_creates_paths(brief_path)
    if plan_file is not None:
        creates_paths = creates_paths | _extract_plan_creates_paths(plan_file)
    gaps: list[str] = []
    if target_allowed is not None and plan_file is not None:
        for p in _extract_plan_paths(plan_file):
            if not _path_within_allowed(p, target_allowed):
                gaps.append(f"Plan references path outside brief scope: {p}")
    gaps.extend(_check_brief_path_validity(project_root, target_allowed or [], creates_paths))
    return gaps, target_allowed
