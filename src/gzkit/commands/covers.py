"""Coverage reporting CLI command (gz covers).

Exposes requirement coverage reporting at three granularity levels:
all (`gz covers`), by ADR (`gz covers ADR-X.Y.Z`), or by OBPI
(`gz covers OBPI-X.Y.Z-NN`).  Supports human-readable, JSON, and
plain output modes.

@covers ADR-0.21.0-tests-for-spec
@covers OBPI-0.21.0-03-gz-covers-cli
"""

import json
import sys
from itertools import starmap
from pathlib import Path
from typing import TYPE_CHECKING

from gzkit.commands.common import GzCliError, console, get_project_root
from gzkit.commands.validate_cmd import dispatch_validator_scope
from gzkit.core.models import adr_semver, obpi_short_id, req_prefix
from gzkit.obpi_dispatch_channel import project_identity_context
from gzkit.traceability import (
    CoverageReport,
    compute_coverage,
    req_rollup_keys,
    scan_feature_tree,
    scan_test_tree,
)
from gzkit.triangle import scan_briefs

if TYPE_CHECKING:
    from gzkit.core.id_resolver import IdentityContext
    from gzkit.traceability import CoverageEntry


def _filter_report(
    report: CoverageReport, target: str, context: IdentityContext | None = None
) -> CoverageReport:
    """Return a new CoverageReport filtered to a single ADR or OBPI scope.

    A REQ belongs to an OBPI, and rolls up under an OBPI and an ADR, by its stored
    owner, read through the identity seam (RP-0002 task 4).

    Returns:
        The report holding only the scope's REQs, its rollups recomputed.

    """
    target_upper = target.upper()

    if target_upper.startswith("OBPI-"):
        # Filter entries whose REQ belongs to this OBPI
        # OBPI-X.Y.Z-NN → match REQ-X.Y.Z-NN-*
        filtered = [
            e for e in report.entries if _req_belongs_to_obpi(e.req_id, target_upper, context)
        ]
    elif target_upper.startswith("ADR-"):
        # Filter entries whose REQ belongs to this ADR
        # ADR-X.Y.Z → match REQ-X.Y.Z-*
        target_semver = adr_semver(target_upper)
        filtered = (
            [e for e in report.entries if e.req_id.startswith(req_prefix(target_semver))]
            if target_semver not in {None, ""}
            else []
        )
    else:
        # Try as bare semver → ADR
        filtered = [e for e in report.entries if e.req_id.startswith(req_prefix(target))]

    if not filtered:
        return CoverageReport(
            by_adr=[],
            by_obpi=[],
            entries=[],
            summary=report.summary.model_copy(
                update={
                    "identifier": target,
                    "total_reqs": 0,
                    "covered_reqs": 0,
                    "uncovered_reqs": 0,
                    "coverage_percent": 0.0,
                }
            ),
        )

    # Recompute rollups from filtered entries
    from gzkit.traceability import _obpi_sort_key, _rollup, adr_sort_key

    obpi_groups: dict[str, list[CoverageEntry]] = {}
    adr_groups: dict[str, list[CoverageEntry]] = {}
    for entry in filtered:
        obpi_key, adr_key = req_rollup_keys(entry.req_id, context)
        obpi_groups.setdefault(obpi_key, []).append(entry)
        adr_groups.setdefault(adr_key, []).append(entry)

    obpi_items = sorted(obpi_groups.items(), key=lambda kv: _obpi_sort_key(kv[0]))
    adr_items = sorted(adr_groups.items(), key=lambda kv: adr_sort_key(kv[0]))
    by_obpi = list(starmap(_rollup, obpi_items))
    by_adr = list(starmap(_rollup, adr_items))
    summary = _rollup(target, filtered)

    return CoverageReport(by_adr=by_adr, by_obpi=by_obpi, entries=filtered, summary=summary)


def _req_belongs_to_obpi(req_id: str, obpi_id: str, context: IdentityContext | None = None) -> bool:
    """Check if a REQ's stored owner is the OBPI X.Y.Z-NN[-slug] names (RP-0002 task 4)."""
    owner = obpi_short_id(obpi_id)
    return owner is not None and req_rollup_keys(req_id, context)[0] == owner


def _format_human(report: CoverageReport) -> str:
    """Format coverage report as human-readable table."""
    lines: list[str] = []

    if report.summary.total_reqs == 0:
        lines.append("No requirements found.")
        return "\n".join(lines)

    # ADR-level rollup
    if report.by_adr:
        lines.append("Coverage by ADR")
        lines.append(f"{'ADR':<20} {'Covered':>8} {'Total':>8} {'%':>8}")
        lines.append("-" * 48)
        for rollup in report.by_adr:
            lines.append(
                f"{rollup.identifier:<20} {rollup.covered_reqs:>8} "
                f"{rollup.total_reqs:>8} {rollup.coverage_percent:>7.1f}%"
            )
        lines.append("")

    # OBPI-level rollup
    if report.by_obpi:
        lines.append("Coverage by OBPI")
        lines.append(f"{'OBPI':<20} {'Covered':>8} {'Total':>8} {'%':>8}")
        lines.append("-" * 48)
        for rollup in report.by_obpi:
            lines.append(
                f"{rollup.identifier:<20} {rollup.covered_reqs:>8} "
                f"{rollup.total_reqs:>8} {rollup.coverage_percent:>7.1f}%"
            )
        lines.append("")

    # Summary
    s = report.summary
    lines.append(
        f"Summary: {s.covered_reqs}/{s.total_reqs} REQs covered ({s.coverage_percent:.1f}%)"
    )

    return "\n".join(lines)


def _format_plain(report: CoverageReport) -> str:
    """Format coverage report as one record per line."""
    lines: list[str] = []
    for entry in report.entries:
        status = "covered" if entry.covered else "uncovered"
        tests = ",".join(entry.covering_tests) if entry.covering_tests else "-"
        lines.append(f"{entry.req_id}\t{status}\t{tests}")
    return "\n".join(lines)


def _emit_bypass_ledger_event(project_root: Path, reason: str) -> None:
    """Append a bypass_used ledger event for --bypass-req-kind-discipline-once."""
    import datetime

    from gzkit.config import load_config

    config = load_config()
    ledger_path = project_root / config.paths.ledger
    event = {
        "event": "bypass_used",
        "timestamp": datetime.datetime.now(datetime.UTC).isoformat(),
        "scope": "gz-covers-req-kind-discipline",
        "reason": reason,
    }
    with ledger_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")


def covers_cmd(
    target: str | None = None,
    as_json: bool = False,
    plain: bool = False,
    adr_dir: str | None = None,
    test_dir: str | None = None,
    *,
    features_dir: str | None = None,
    include_doc: bool = False,
    bypass_req_kind_discipline_once: bool = False,
    bypass_reason: str | None = None,
) -> None:
    """Report requirement coverage from @covers annotations and @REQ scenario tags.

    Scans test files for ``@covers`` decorators and behave feature files
    for ``@REQ-X.Y.Z-NN-MM`` scenario tags (GHI #185), cross-references
    against known REQs from OBPI briefs, and reports coverage at ADR,
    OBPI, and REQ granularity. Exit code is always 0 (informational).

    ``include_doc=True`` surfaces doc-kind REQs in the report (governance
    graph completeness rather than test coverage). The default excludes
    them because tests are for code.

    ``bypass_req_kind_discipline_once=True`` skips the three-channel
    parity fail-close gate for this run and emits a ``bypass_used`` ledger
    event.  ``bypass_reason`` is required when bypassing.
    """
    if bypass_req_kind_discipline_once and bypass_reason in {None, ""}:
        console.print("[red]--bypass-req-kind-discipline-once requires --bypass-reason[/red]")
        sys.exit(1)

    project_root = get_project_root()
    briefs_dir = (
        Path(adr_dir) if adr_dir not in {None, ""} else project_root / "docs" / "design" / "adr"
    )
    tests_dir = Path(test_dir) if test_dir not in {None, ""} else project_root / "tests"
    feat_dir = Path(features_dir) if features_dir not in {None, ""} else project_root / "features"

    discovered = scan_briefs(briefs_dir)
    linkage_records = scan_test_tree(tests_dir) + scan_feature_tree(feat_dir)
    context = project_identity_context(project_root)
    report = compute_coverage(discovered, linkage_records, include_doc=include_doc, context=context)

    if target not in {None, ""}:
        report = _filter_report(report, target, context)

    # Three-channel enrichment for OBPI-scoped targets
    if target not in {None, ""} and target.upper().startswith("OBPI-"):
        from pydantic import ValidationError

        from gzkit.req_kind import (
            compute_three_channel_coverage,
            load_req_kind_grandfathering_cache,
        )

        try:
            cache = load_req_kind_grandfathering_cache(project_root)
            report = compute_three_channel_coverage(
                report,
                discovered,
                grandfathering_cache=cache,
                project_root=project_root,
                dispatch_scope=dispatch_validator_scope,
                context=context,
            )
        except ValidationError as exc:
            msg = f"data/*_grandfather*.json: invalid grandfathering cache ({exc})"
            raise GzCliError(msg) from exc

    if bypass_req_kind_discipline_once and bypass_reason not in {None, ""}:
        _emit_bypass_ledger_event(project_root, bypass_reason)

    if as_json:
        sys.stdout.write(report.model_dump_json(indent=2) + "\n")
    elif plain:
        output = _format_plain(report)
        if output:
            sys.stdout.write(output + "\n")
    else:
        console.print(_format_human(report))
