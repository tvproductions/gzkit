"""Quality commands (lint, format, test, typecheck, check).

@covers ADR-0.20.0-spec-triangle-sync
@covers OBPI-0.20.0-05-advisory-gate-integration
"""

import importlib.resources
import json
import os
import pathlib
import subprocess
import time
from collections.abc import Callable, Sequence
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from typing import TYPE_CHECKING, Any

from rich.markup import escape

from gzkit import ruff_baseline
from gzkit.commands.common import console, get_project_root
from gzkit.commands.quality_errors import MalformedObpiIdError
from gzkit.core.models import obpi_short_id
from gzkit.executables import resolve_executable
from gzkit.obpi_dispatch_channel import project_identity_context
from gzkit.quality import (
    DriftAdvisoryResult,
    QualityResult,
    run_behave,
    run_format,
    run_lint,
    run_ruff_against_baseline,
    run_tests,
    run_typecheck,
)
from gzkit.traceability import req_rollup_keys

if TYPE_CHECKING:
    from gzkit.validate import ValidationError

CheckStepRunner = Callable[[pathlib.Path], Any]

# Guard metadata for the MX checkpoint seam (ADR-0.0.74 item 20, OBPI-0.0.74-20).
# Maps each step's display name to (guard_name, emitted_level).  One central
# dict — not per-runner decoration — so the seam in check() is the single
# firing point (REQ-0.0.74-20-01, REQUIREMENT: ONE seam only).
#
# Most steps emit ERROR (grounding band): they block on a real violation and
# demote to advisory under an active marker.  The "Enforcement floor" step is
# the exception — it is the §5 enforcement-claim meta-validator (the floor's
# own teeth), so it emits CRITICAL to pin it: a FACADE must ground in or out of
# the hangar (ADR-0.0.74 BI#3, "never relaxes either engine"; GHI #651).  It is
# pinned by emitted level, not GATE5_INVARIANTS membership — that frozenset is a
# fixed five-member integrity-class set (REQ-0.0.74-03-01) the meta-validator
# runner is not itself a member of.
#
# Fallback: if a step name is absent (future step not yet registered), check()
# derives a kebab-case guard_name from the display name and uses ERROR level.
# THE FALLBACK DOES NOT MAKE AN ENTRY OPTIONAL (GHI #787).  The validator
# reachability ratchet regexes THIS DICT to decide whether a scope is gated, and
# it cannot see a derived name, so a step missing here is filed as reachable from
# nothing while it runs on every commit.  Every step belongs in this dict; see
# _build_check_steps' family-A item 7 and tests/governance/
# test_check_registry_coherence.py, which fails closed on the disagreement.
from gzkit.mx import levels as _mx_levels  # noqa: E402 — after type alias

_STEP_GUARD_META: dict[str, tuple[str, int]] = {
    # Fast static checks never demote, even in safe mode (operator 2026-10-27).
    "Lint": ("lint", _mx_levels.CRITICAL),
    "Format": ("format", _mx_levels.ERROR),
    "Typecheck": ("typecheck", _mx_levels.ERROR),
    # The four entries below are the names `_seam`'s fallback already derived;
    # they were missing, which item 7 of `_build_check_steps` names a defect.
    "Module size": ("module-size", _mx_levels.ERROR),
    "Tautological debt": ("tautological-debt", _mx_levels.ERROR),
    "Test": ("test", _mx_levels.ERROR),
    "Behave": ("behave", _mx_levels.ERROR),
    "Guard canary sweep": ("guard-canary-sweep", _mx_levels.ERROR),
    "Supply chain audit": ("supply-chain-audit", _mx_levels.ERROR),
    "Docs build": ("docs-build", _mx_levels.ERROR),
    "Validate default scopes": ("validate-default-scopes", _mx_levels.ERROR),
    "Skill audit": ("skill-audit", _mx_levels.ERROR),
    "Parity check": ("parity-check", _mx_levels.ERROR),
    "Readiness audit": ("readiness-audit", _mx_levels.ERROR),
    "CLI audit": ("cli-audit", _mx_levels.ERROR),
    "Unscoped rules": ("unscoped-rules", _mx_levels.ERROR),
    "ADR status freshness": ("adr-status-fresh", _mx_levels.ERROR),
    "Advisory scorecard coverage": ("advisory-scorecard", _mx_levels.ERROR),
    "Adversarial validation": ("adversarial-validation", _mx_levels.ERROR),
    "RED parity": ("red-parity", _mx_levels.ERROR),
    "Producer field parity": ("producer-fields", _mx_levels.ERROR),
    "Rendition freshness": ("rendition-freshness", _mx_levels.ERROR),
    "Rendition floor coherence": ("rendition-floor-coherence", _mx_levels.ERROR),
    "Rendition lineage": ("rendition-lineage", _mx_levels.ERROR),
    "Invariant coherence": ("invariant-coherence", _mx_levels.ERROR),
    "Corpus retirement witness": ("corpus-retirement-witness", _mx_levels.ERROR),
    "Wheel path literals": ("wheel-path-literals", _mx_levels.ERROR),
    "Model class only": ("model-class-only", _mx_levels.ERROR),
    "Size limit citations": ("size-limit-citations", _mx_levels.ERROR),
    "Canon relative links": ("canon-relative-links", _mx_levels.ERROR),
    # CRITICAL: a kit control is on out of service too (RP-12 rulings 28 and 275).
    "Mode Contract accepted": ("mode-contract-accepted", _mx_levels.CRITICAL),
    "Related skill citations": ("related-skill-citations", _mx_levels.ERROR),
    "Harness session single source": ("harness-session-single-source", _mx_levels.ERROR),
    "Campaign credit citations": ("campaign-credit-citations", _mx_levels.ERROR),
    "AGENTS.md numbering citations": ("agents-md-numbering-citations", _mx_levels.ERROR),
    "Moved fact citations": ("moved-fact-citations", _mx_levels.ERROR),
    "Tidy verdict citations": ("tidy-verdict-citations", _mx_levels.ERROR),
    "Dependency currency citations": ("dependency-currency-citations", _mx_levels.ERROR),
    "Doc code citations": ("doc-code-citations", _mx_levels.ERROR),
    "Brief structure": ("brief-structure", _mx_levels.ERROR),
    "Brief size": ("brief-size", _mx_levels.ERROR),
    "Requirements catalog": ("requirements-catalog", _mx_levels.ERROR),
    "MX hardening": ("mx-hardening", _mx_levels.ERROR),
    "Identity seam": ("id-seam", _mx_levels.ERROR),
    "Identifier kinds": ("identifier-kinds", _mx_levels.ERROR),
    "One-home terms": ("one-home-terms", _mx_levels.ERROR),
    "Astral discipline": ("astral-discipline", _mx_levels.ERROR),
    "Complexity ceiling": ("complexity-ceiling", _mx_levels.CRITICAL),
    "OBPI lifecycle coherence": ("obpi-lifecycle-coherence", _mx_levels.ERROR),
    # CRITICAL: demoted, it let a clone with no hook files pass `gz check --full`
    # green while a commit landed unhooked; the witness that the hooks exist stays
    # on in safe mode (operator ruling 2026-11-19, GHI #1330).
    "Session green gate": ("session-green-gate", _mx_levels.CRITICAL),
    "Closeout proof": ("closeout-proof", _mx_levels.ERROR),
    "Kind invariance": ("kind-invariance", _mx_levels.ERROR),
    "Persona witness": ("persona-witness", _mx_levels.ERROR),
    "Interview transcripts": ("interviews", _mx_levels.ERROR),
    "Pool interview schema": ("pool-interview", _mx_levels.ERROR),
    "Receipt shape": ("receipt-shape", _mx_levels.ERROR),
    "Orientation freshness": ("orientation-freshness", _mx_levels.ERROR),
    "Insights shape": ("insights-shape", _mx_levels.ERROR),
    "Instructions files budget": ("instructions-files-budget", _mx_levels.ERROR),
    "AGENTS.md map conformance": ("agents-md-map-conformance", _mx_levels.ERROR),
    "Complexity-doctrine links": ("complexity-doctrine-links", _mx_levels.ERROR),
    "Complexity-thresholds": ("complexity-thresholds", _mx_levels.ERROR),
    "REQ kind discipline": ("req-kind-discipline", _mx_levels.ERROR),
    "Status writer coverage": ("status-writer-coverage", _mx_levels.ERROR),
    "Transcribed ADR counts": ("transcribed-adr-counts", _mx_levels.ERROR),
    "tautological test audit": ("tautological-test-audit", _mx_levels.ERROR),
    "Task envelope coherence": ("task-envelope-coherence", _mx_levels.ERROR),
    "Lock-exchange coupling": ("lock-exchange-coupling", _mx_levels.ERROR),
    "QC binding": ("qc-binding", _mx_levels.ERROR),
    "Fidelity presence": ("fidelity-presence", _mx_levels.ERROR),
    "Waiver ratchet": ("waiver-ratchet", _mx_levels.ERROR),
    "Config registry": ("config-registry", _mx_levels.ERROR),
    "Gate callers": ("gate-callers", _mx_levels.ERROR),
    # Guard names match the ones each chore script passes to the MX checkpoint
    # itself, so a hangar demotion reads the same at commit time and in the gate.
    # NOT `ledger`: that GATE5_INVARIANTS member means ledger integrity (GHI #1063).
    "Validator reachability": ("validator-reachability", _mx_levels.ERROR),
    "Ledger vocabulary inertness": ("ledger-vocabulary-inertness", _mx_levels.ERROR),
    "Exemption controls": ("exemption-controls", _mx_levels.ERROR),
    "Gate enrollment": ("gate-enrollment", _mx_levels.ERROR),
    "Population controls": ("population-controls", _mx_levels.ERROR),
    "Handoff documents": ("handoff-documents", _mx_levels.ERROR),
    # CRITICAL: a hangar handoff is written only while the hangar is open, so a demoted
    # replay would never block the omission it exists to refuse (RP-12 ruling 295).
    "Handoff turnover replay": ("handoff-turnover-replay", _mx_levels.CRITICAL),
    "Preflight": ("preflight", _mx_levels.ERROR),
    "Surface fidelity": ("surface-fidelity", _mx_levels.ERROR),
    "Line endings": ("line-endings", _mx_levels.ERROR),
    # CRITICAL, not ERROR: enforces `operator-pii` (a GATE5_INVARIANTS member)
    # under a non-floor name, so the floor's string match never sees it. Pinned
    # by LEVEL for the same reason as the validate scope — an email-suffix check
    # is a narrower proxy for the operator-PII prohibition and may not be bound
    # to the floor member (ADR-0.0.74 § Consequences/Negative #7). GHI #852.
    "Authorship policy": ("authorship", _mx_levels.CRITICAL),
    "Smoke tier": ("smoke-tier", _mx_levels.ERROR),
    "Dispatch absorption marker": ("dispatch-absorption-marker", _mx_levels.ERROR),
    # §5 enforcement-claim meta-validator — pinned CRITICAL so a FACADE never
    # demotes to advisory inside the hangar (ADR-0.0.74 BI#3 / §5; GHI #651).
    "Enforcement floor": ("enforcement-floor", _mx_levels.CRITICAL),
    "ADR taxonomy": ("taxonomy", _mx_levels.ERROR),
}


def _guard_demoted_in_subprocess(
    result: QualityResult, demote_notice: Callable[[str], str]
) -> str | None:
    """Return the guard a step's own subprocess demoted, read from the notice it printed.

    The notice's wording has one authority, ``checkpoint.demote_notice``; its text
    before the guard name is the prefix searched for here.

    Returns:
        The demoted guard name from the first matching notice line, or None when no notice is
        present.

    """
    prefix = demote_notice("\0").split("\0", 1)[0]
    tails = (
        line[start + len(prefix) :].partition("'")
        for line in f"{result.stdout}\n{result.stderr}".splitlines()
        if (start := line.find(prefix)) != -1
    )
    return next((name for name, quote, _ in tails if quote and name), None)


def _apply_mx_seam(
    result: QualityResult,
    guard_name: str,
    emitted_level: int,
    project_root: pathlib.Path,
) -> QualityResult:
    """Apply the MX checkpoint to one step result — the ONE seam for all steps.

    If the step returned returncode=3 (policy breach) and the checkpoint resolves
    its route to advisory (non-grounding), demote: return a passing result so the
    aggregator does not block.  gate5_invariants members always resolve to a
    grounding route regardless of marker state (checkpoint.resolve pins them to
    CRITICAL), so they are never demoted.

    Steps that passed (returncode != 3) pass through unchanged, except one that a
    `gz validate` subprocess already demoted: it exits 0 with the demotion notice
    in its output, and is marked with the guard that notice names. A demoted
    result keeps its output and names its guard, so the report announces it
    (GHI #843).

    Returns:
        The result unchanged (marked with ``demoted_guard`` when a subprocess demoted it), or a
        passing result naming ``guard_name`` when a policy breach is demoted to advisory.

    """
    from gzkit.mx import checkpoint, disposition  # noqa: PLC0415 — lazy: avoids circular risk

    if getattr(result, "returncode", 0) != 3:
        guard = _guard_demoted_in_subprocess(result, checkpoint.demote_notice)
        return result if guard is None else result.model_copy(update={"demoted_guard": guard})

    route = checkpoint.resolve(guard_name, emitted_level, project_root)
    if disposition.grounds(route):
        return result
    return QualityResult(
        success=True,
        command=result.command,
        stdout=result.stdout,
        stderr=result.stderr,
        returncode=0,
        demoted_guard=guard_name,
    )


def lint(paths: list[str] | None = None, *, fix: bool = False, ratchet: bool = False) -> None:
    """Run code linting: Ruff against its baseline, then the two path lints.

    Named *paths* lint those files alone with Ruff (the pre-commit and hook
    route); ``--ratchet`` lowers the baseline to the tree's findings instead.

    Raises:
        SystemExit: A check failed (its exit status), or the ratchet could not run (2).

    """
    project_root = get_project_root()

    if ratchet:
        try:
            removed = ruff_baseline.ratchet_baseline(project_root)
        except (ruff_baseline.RuffRunError, ruff_baseline.BaselineError) as exc:
            console.print(f"{escape(str(exc))}. Repair it, then re-run `uv run gz lint --ratchet`.")
            raise SystemExit(2) from exc
        console.print(
            f"Lowered {ruff_baseline.BASELINE_RELPATH}; removed {removed} row(s).", markup=False
        )
        return

    console.print("Running linters...")
    if paths not in (None, []):
        result = run_ruff_against_baseline(project_root, paths, fix=fix)
    elif fix:
        result = run_ruff_against_baseline(project_root, fix=True)
    else:
        result = run_lint(project_root)

    # soft_wrap keeps each finding on one line, so `path:line:col RULE` stays greppable.
    if result.stdout:
        console.print(result.stdout, markup=False, soft_wrap=True)
    if result.stderr:
        console.print(result.stderr, markup=False, soft_wrap=True)

    if result.success:
        console.print("[green]Lint passed.[/green]")
    else:
        console.print("[red]Lint failed.[/red]")
        raise SystemExit(result.returncode)


def format_cmd() -> None:
    """Auto-format code with ruff."""
    project_root = get_project_root()

    console.print("Formatting code...")
    result = run_format(project_root)

    if result.stdout:
        console.print(result.stdout, markup=False)
    if result.stderr:
        console.print(result.stderr, markup=False)

    if result.success:
        console.print("[green]Format complete.[/green]")
    else:
        console.print("[red]Format failed.[/red]")
        raise SystemExit(result.returncode)


def _resolve_obpi_req_ids(project_root, obpi: str) -> set[str]:
    """Return the set of REQ IDs belonging to the given OBPI."""
    from gzkit.triangle import scan_briefs  # noqa: PLC0415

    owner = obpi_short_id(obpi.upper())
    if owner is None:
        raise MalformedObpiIdError(obpi)
    # A REQ belongs to the OBPI by its stored owner, read through the seam (RP-0002 task 4).
    context = project_identity_context(project_root)
    briefs = scan_briefs(project_root / "docs" / "design" / "adr")
    return {req for b in briefs if req_rollup_keys(req := str(b.entity.id), context)[0] == owner}


def _test_name_from_record(record, project_root: pathlib.Path) -> str | None:
    """Return a unittest-runnable name for a ``@covers`` linkage record.

    Decorator-form records carry a qualified function name in
    ``source.identifier`` (e.g. ``TestFoo.test_bar``); we return
    ``<module>.<qualname>``. Comment- and docstring-form records carry the
    file path itself as ``source.identifier`` (no function context is
    available from a free-floating ``@covers`` reference), so we return the
    dotted module path alone — unittest will run every test in the module.

    Returns ``None`` when the record has no source location to anchor a
    test name against.

    Returns:
        ``<module>.<qualname>`` for decorator-form records, the module path alone for
        comment/docstring forms, or None when the record has no location.

    """
    location = record.source.location
    if location is None:
        return None
    rel_path = pathlib.Path(location).relative_to(project_root)
    module = ".".join(rel_path.with_suffix("").parts)
    if record.source.identifier == location:
        return module
    return f"{module}.{record.source.identifier}"


def _resolve_obpi_test_names(project_root, obpi: str) -> list[str]:
    """Return unittest-runnable names for tests covering this OBPI's REQs.

    Uses the canonical traceability API (``@covers`` scanner + brief REQ
    extraction) to identify which tests cover REQs belonging to the target
    OBPI. Returns unittest-addressable identifiers like
    ``tests.commands.test_validate_frontmatter.TestClass.test_method``.

    Returns:
        Sorted unittest names covering the OBPI's REQs; empty when the OBPI has no REQs or no
        test covers them.

    """
    from gzkit.traceability import EdgeType, scan_test_tree  # noqa: PLC0415
    from gzkit.triangle import ReqId  # noqa: PLC0415

    req_ids = _resolve_obpi_req_ids(project_root, obpi)
    if not req_ids:
        return []

    records = scan_test_tree(project_root / "tests")

    names: set[str] = set()
    for rec in records:
        if rec.edge_type != EdgeType.COVERS:
            continue
        try:
            target_req = ReqId.parse(rec.target.identifier)
        except ValueError:
            continue
        if str(target_req) not in req_ids:
            continue
        name = _test_name_from_record(rec, project_root)
        if name is not None:
            names.add(name)

    return sorted(names)


def resolve_obpi_behave_tags(project_root, obpi: str) -> list[str]:
    """Return behave scenario tags (``@REQ-...``) covering this OBPI's REQs.

    Delegates feature-file parsing to ``scan_feature_tree`` — the canonical
    scanner used by ``gz covers`` (GHI #185) — so the tag list this
    function emits is always consistent with the coverage graph.

    Public surface (GHI #420): consumed by ``obpi_stages._run_pipeline_verify_stage``
    to scope the Stage 3 behave invocation to this OBPI's REQ tags so
    cross-OBPI rot in unrelated feature files cannot block new OBPIs.

    Returns:
        Sorted ``@REQ-...`` tags covering the OBPI's REQs; empty when the OBPI has no REQs or no
        scenario covers them.

    """
    from gzkit.traceability import EdgeType, scan_feature_tree  # noqa: PLC0415
    from gzkit.triangle import ReqId  # noqa: PLC0415

    req_ids = _resolve_obpi_req_ids(project_root, obpi)
    if not req_ids:
        return []

    records = scan_feature_tree(project_root / "features")
    tags: set[str] = set()
    for rec in records:
        if rec.edge_type != EdgeType.COVERS:
            continue
        try:
            target_req = ReqId.parse(rec.target.identifier)
        except ValueError:
            continue
        if str(target_req) not in req_ids:
            continue
        tags.add(f"@{target_req}")
    return sorted(tags)


def _run_obpi_scoped_unit(project_root, obpi: str) -> None:
    """Run unit tests covering this OBPI's REQs (exit on failure)."""
    names = _resolve_obpi_test_names(project_root, obpi)
    if not names:
        console.print(f"[yellow]No @covers unit tests found for {obpi}.[/yellow]")
        return
    console.print(f"Running {len(names)} unit test(s) scoped to {obpi}...")
    result = subprocess.run(  # noqa: S603 — unittest over named test modules; executable resolved
        [resolve_executable("uv"), "run", "-m", "unittest", "-v", *names],
        cwd=project_root,
        check=False,
        encoding="utf-8",
    )
    if result.returncode != 0:
        console.print("[red]OBPI-scoped unit tests failed.[/red]")
        raise SystemExit(result.returncode)
    console.print(f"[green]OBPI-scoped unit tests passed ({len(names)} tests).[/green]")


def _run_obpi_scoped_behave(project_root, obpi: str) -> None:
    """Run behave scenarios tagged with this OBPI's REQs (exit on failure)."""
    tags = resolve_obpi_behave_tags(project_root, obpi)
    if not tags:
        console.print(
            f"[yellow]No @REQ-tagged behave scenarios found for {obpi}. "
            "Tag scenarios with @REQ-X.Y.Z-NN-MM to opt in (GHI #185).[/yellow]"
        )
        return
    console.print(f"Running behave scenarios for {len(tags)} REQ tag(s) of {obpi}...")
    behave_result = run_behave(project_root, tags=tags)
    if behave_result.stdout:
        console.print(behave_result.stdout, markup=False)
    if behave_result.stderr:
        console.print(behave_result.stderr, markup=False)
    if not behave_result.success:
        console.print("[red]OBPI-scoped behave scenarios failed.[/red]")
        raise SystemExit(behave_result.returncode)
    console.print("[green]OBPI-scoped behave scenarios passed.[/green]")


def test(bdd: bool = False, obpi: str | None = None) -> None:
    """Run the test suite; optionally scoped to one OBPI and/or with BDD.

    Scope selection:

    * ``--obpi OBPI-X.Y.Z-NN`` — run unit tests decorated with ``@covers``
      for REQs belonging to that OBPI (~1s typical). Combine with ``--bdd``
      to additionally run behave scenarios tagged with those REQs.
      OBPI pipeline Stage 3 uses this.
    * ``--bdd`` (no ``--obpi``) — full unittest suite + full behave run
      (ADR closeout / Heavy-lane ceremony).
    * default — full unittest suite only (ad-hoc; ``gz check --full`` runs the
      same suite in CI).

    See ``.gzkit/rules/tests.md`` and GHI #185 for the scenario-tag convention.
    """
    project_root = get_project_root()

    if obpi not in {None, ""}:
        _run_obpi_scoped_unit(project_root, obpi)
        if bdd:
            _run_obpi_scoped_behave(project_root, obpi)
        return

    console.print("Running unit tests...")
    unit = run_tests(project_root)
    if unit.stdout:
        console.print(unit.stdout, markup=False)
    if unit.stderr:
        console.print(unit.stderr, markup=False)
    if not unit.success:
        console.print("[red]Unit tests failed.[/red]")
        raise SystemExit(unit.returncode)
    console.print("[green]Unit tests passed.[/green]")

    if not bdd:
        return

    console.print("Running behave scenarios...")
    behave_result = run_behave(project_root)
    if behave_result.stdout:
        console.print(behave_result.stdout, markup=False)
    if behave_result.stderr:
        console.print(behave_result.stderr, markup=False)
    if behave_result.success:
        console.print("[green]Behave scenarios passed.[/green]")
    else:
        console.print("[red]Behave scenarios failed.[/red]")
        raise SystemExit(behave_result.returncode)


def typecheck() -> None:
    """Run type checking with ty."""
    project_root = get_project_root()

    console.print("Running type checker...")
    result = run_typecheck(project_root)

    if result.stdout:
        console.print(result.stdout, markup=False)
    if result.stderr:
        console.print(result.stderr, markup=False)

    if result.success:
        console.print("[green]Type check passed.[/green]")
    else:
        console.print("[red]Type check failed.[/red]")
        raise SystemExit(result.returncode)


def _build_check_steps() -> list[tuple[str, CheckStepRunner]]:
    """Build the canonical `gz check` steps list.

    Module-scope-importable so tests and external callers can introspect the
    aggregator without invoking the full check pipeline (REQ-0.0.27-07-06).

    ADDING A STEP HERE IS NOT ONE EDIT. The obligations fall in TWO families, and
    conflating them is what let the earlier version of this list read as complete
    while naming only the first (GHI #787).

    A. STEP obligations — a new entry in the returned list. This list is the
       derived source for the ADR-0.0.73 QC registry, so a new entry obliges:

       1. ``_STEP_CLASSIFICATION`` in ``gzkit.qc_binding`` — ``build_qc_registry()``
          raises ``KeyError`` on an unclassified step and every QC test fails at
          once. That is the design working: no step ships unaccounted.
       2. If classified ``bound``, an ``@enforces`` negative control — there is no
          debt escape (ADR-0.0.74 Boundary Invariants #6/#8).
       3. An ``_ep_<claim>`` entrypoint in ``_qc_nc_entrypoints``.
       4. A ``_build_<claim>`` fixture in ``_qc_negative_controls``, which must fail
          for the claim's OWN reason — a fixture that trips a neighbouring check
          proves nothing about this one.

       5. ``QC_CLAIM_EXEMPTS`` in ``_qc_claim_exemptions`` — an ``@enforces``
          control registers with ``exempts=None`` (UNDECLARED) until the claim is
          declared here, and ``gz validate --exemption-controls`` discloses it.
          Declare ``EXEMPTS_NONE`` when the gate carries no project-controllable
          admit path; NEVER silence it via ``exemption_control_grandfather.json``,
          the laundering ADR-0.0.74 Boundary Invariant #8 forbids.
       6. ``data/check_step_concurrency.json`` — every step declares ``read_only``
          or ``writes``; ``tests/governance/test_check_step_concurrency.py`` fails
          closed on an undeclared step. MEASURE it (run the step alone, see what
          it wrote) — never guess, and never default to ``read_only``.
       7. ``_STEP_GUARD_META`` above. REQUIRED, and this list called it optional
          until GHI #787 was reopened — the correction, not a restatement. The
          reachability ratchet
          (``.gzkit/chores/control-surface-validator-reachability``) decides
          whether a scope is gated by regexing THIS DICT out of this module, so a
          step absent from it is filed as reachable from nothing however loudly it
          runs. ``_seam``'s kebab-case fallback keeps the MX seam correct and is
          invisible to that regex, which is exactly why the dict read as a
          refinement. Measured when the correction landed: ``OBPI lifecycle
          coherence`` had run as a step while ``--obpi-lifecycle-coherence`` sat in
          the ungated grandfather as protecting nothing.

    B. SCOPE obligations — when the step wraps a NEW ``gz validate`` scope, which
       is the overwhelmingly common case and the reason family A alone reads as
       the whole duty. Registering the scope additionally obliges:

       8. ``data/check_scope_membership.json`` — add the stem to ``in_check`` AND
          bump ``_counts.registry_scopes`` / ``_counts.in_check``
          (``tests/governance/test_check_scope_parity.py``).
       9. The post-snapshot admission list in
          ``tests/cli/test_validate_registry_parity.py``, WHICH ONE DEPENDS ON THE
          SCOPE'S TIER — this is the only genuinely tier-dependent obligation in
          either family, and having no branch here is what let GHI #787's own fix
          read as complete for default-tier work. DEFAULT tier goes in
          ``_POST_SNAPSHOT_DEFAULT_ADDITIONS``, a TUPLE whose order must match
          registry order; EXPLICIT tier goes in
          ``_POST_SNAPSHOT_EXPLICIT_ADDITIONS``, a frozenset. Add
          ``_POST_SNAPSHOT_OTHER_SCOPES_EXCLUDED`` if the scope owns a solo
          early-return lifecycle. The goldens beside them are measured evidence of
          the pre-collapse truth; a new scope is DECLARED alongside, never appended
          to them.
      10. ``SOLO_ONLY_KWARGS`` and ``_DISPATCH_DEFAULTS`` in
          ``tests/cli/test_validate_solo_scope_refusal.py``, for a solo scope —
          ``_dispatch_early_return_scopes`` takes keyword-only args, so a new one
          breaks every case in that suite until declared.
      11. A per-flag section in ``docs/user/manpages/validate.md``
          (``uv run gz cli audit``, exit 1).

    Promoting a scope to DEFAULT tier also changes its INPUT contract: the QC
    negative controls exercise default scopes against synthetic project roots that
    ship no wheel, so an audit that hard-exits on a missing repository artifact is
    wrong there. Absence is "nothing delivered"; only an UNPARSEABLE artifact stays
    fatal.

    THIS LIST IS A MAP, NOT THE ENFORCEMENT — with one measured exception, below.
    Every surface above carries its own fail-closed witness, and they work: landing
    the ``Gate callers`` step (GHI #785) against the four-item version produced 14
    loud test failures plus a ``cli audit`` refusal, each naming its own remedy.
    The cost of an incomplete map is normally a wasted round-trip, never a false
    green. Nothing grades this docstring for the same reason it has never been
    graded: asserting prose mentions each consumer would grep content rather than
    exercise behavior, the shape ``gz validate --tautological-test-audit`` rejects
    and ``.claude/rules/guardrail-feedback-prose.md`` § Enforcement posture refuses
    on the stated ground that an inferential prose-grader is weaker than a real
    enforcement consumer.

    THE EXCEPTION IS ITEM 7, and it is why that refusal does not settle this whole
    surface. Its witness fires only at pre-commit, i.e. AFTER ``gz check`` has
    returned 0 and the work is believed finished, so for that one item the map was
    load-bearing and it was wrong. ``tests/governance/test_check_registry_coherence.py``
    now asserts that the ratchet's derived gated-set and the live step list agree,
    in both directions. That is NOT prose-grading — both sides are produced by
    executing real code — which is why it is built where the docstring grader was
    refused. Keep the rest of the map accurate by hand; that territory is guarded.

    Enumerated in GHI #744's close ("worth recording for the next person") and
    restated here because that record lived only in a closed issue: wiring the
    module-size step (GHI-less, ``59931cb07``) re-derived the whole list by
    breaking 23 tests. Family B was added under GHI #787, after the next person
    re-derived it again by breaking 14. That fix was itself incomplete and the
    issue reopened 19 days later, when landing one scope (GHI #900, ``22ad1659``)
    cost 8 full ``gz check`` runs at roughly one further registration each; items
    5-7 and the tier branch in item 9 are that correction, and 5-8 renumbered to
    8-11 to seat them. The recurrence at the next count up — 4, then 8, then 11 —
    is the finding, not the specific items. Point of use is the only placement
    that binds.

    Returns:
        Ordered ``(step name, runner)`` pairs, including the project-local ratchets only when they
        are installed.

    """
    from gzkit.quality import (
        project_local_ratchets_installed,
        run_adr_status_fresh_audit,
        run_adversarial_validation_audit,
        run_advisory_scorecard_audit,
        run_agents_md_map_conformance_audit,
        run_agents_md_numbering_citations_audit,
        run_astral_discipline_audit,
        run_authorship_audit,
        run_brief_size_audit,
        run_brief_structure_audit,
        run_campaign_credit_citations_audit,
        run_canon_relative_links_audit,
        run_catalog_audit,
        run_cli_audit,
        run_closeout_proof_audit,
        run_complexity_ceiling_audit,
        run_complexity_doctrine_links_audit,
        run_complexity_thresholds_audit,
        run_config_registry_audit,
        run_corpus_retirement_witness_audit,
        run_dependency_currency_citations_audit,
        run_dispatch_absorption_marker_audit,
        run_doc_code_citations_audit,
        run_enforcement_floor_audit,
        run_exemption_controls_audit,
        run_fidelity_presence_audit,
        run_format_check,
        run_gate_callers_audit,
        run_gate_enrollment_audit,
        run_guard_canary_sweep_audit,
        run_handoff_document_audit,
        run_handoff_turnover_replay,
        run_harness_session_single_source_audit,
        run_id_seam_audit,
        run_identifier_kinds_audit,
        run_insights_shape_audit,
        run_instructions_files_budget_audit,
        run_interviews_audit,
        run_invariant_coherence_audit,
        run_kind_invariance_audit,
        run_ledger_inertness_audit,
        run_line_endings_audit,
        run_lock_exchange_coupling_audit,
        run_mkdocs,
        run_mode_contract_accepted_audit,
        run_model_class_only_audit,
        run_module_size_audit,
        run_moved_fact_citations_audit,
        run_mx_hardening_audit,
        run_obpi_lifecycle_coherence_audit,
        run_one_home_terms_audit,
        run_orientation_freshness_audit,
        run_parity_check,
        run_persona_witness_audit,
        run_pool_interview_audit,
        run_population_controls_audit,
        run_preflight,
        run_producer_fields_audit,
        run_qc_binding_audit,
        run_readiness_audit,
        run_receipt_shape_audit,
        run_red_parity_audit,
        run_related_skill_citations_audit,
        run_rendition_floor_coherence_audit,
        run_rendition_freshness_audit,
        run_rendition_lineage_audit,
        run_req_kind_discipline_audit,
        run_session_green_gate_audit,
        run_size_limit_citations_audit,
        run_skill_audit,
        run_smoke_tier,
        run_status_writer_coverage_audit,
        run_supply_chain_audit,
        run_surface_fidelity_audit,
        run_task_envelope_coherence_audit,
        run_tautological_debt_audit,
        run_tautological_test_audit,
        run_taxonomy_audit,
        run_tidy_verdict_citations_audit,
        run_transcribed_adr_counts_audit,
        run_unscoped_rules_audit,
        run_validate_default_scopes,
        run_validator_reachability_audit,
        run_waiver_ratchet_audit,
        run_wheel_path_literals_audit,
    )

    return [
        ("Lint", run_lint),
        ("Format", run_format_check),
        ("Typecheck", run_typecheck),
        ("Module size", run_module_size_audit),
        ("Tautological debt", run_tautological_debt_audit),
        ("Test", run_tests),
        ("Behave", run_behave),
        # Full tier only (GHI #1191): `check_step_scopes.json` drops it per change.
        ("Guard canary sweep", run_guard_canary_sweep_audit),
        # Full tier only (RO-9 tranche 5): it needs the network, and its verdict
        # moves with the advisory databases, not with the change.
        ("Supply chain audit", run_supply_chain_audit),
        ("Docs build", run_mkdocs),
        ("Validate default scopes", run_validate_default_scopes),
        ("Skill audit", run_skill_audit),
        ("Parity check", run_parity_check),
        ("Readiness audit", run_readiness_audit),
        ("CLI audit", run_cli_audit),
        ("Unscoped rules", run_unscoped_rules_audit),
        ("ADR status freshness", run_adr_status_fresh_audit),
        ("Advisory scorecard coverage", run_advisory_scorecard_audit),
        ("OBPI lifecycle coherence", run_obpi_lifecycle_coherence_audit),
        ("Adversarial validation", run_adversarial_validation_audit),
        ("RED parity", run_red_parity_audit),
        ("Producer field parity", run_producer_fields_audit),
        ("Rendition freshness", run_rendition_freshness_audit),
        ("Rendition floor coherence", run_rendition_floor_coherence_audit),
        ("Rendition lineage", run_rendition_lineage_audit),
        ("Invariant coherence", run_invariant_coherence_audit),
        ("Corpus retirement witness", run_corpus_retirement_witness_audit),
        ("Wheel path literals", run_wheel_path_literals_audit),
        ("Model class only", run_model_class_only_audit),
        ("Size limit citations", run_size_limit_citations_audit),
        ("Canon relative links", run_canon_relative_links_audit),
        ("Mode Contract accepted", run_mode_contract_accepted_audit),
        ("Related skill citations", run_related_skill_citations_audit),
        ("Harness session single source", run_harness_session_single_source_audit),
        ("Campaign credit citations", run_campaign_credit_citations_audit),
        ("AGENTS.md numbering citations", run_agents_md_numbering_citations_audit),
        ("Moved fact citations", run_moved_fact_citations_audit),
        ("Tidy verdict citations", run_tidy_verdict_citations_audit),
        ("Dependency currency citations", run_dependency_currency_citations_audit),
        ("Doc code citations", run_doc_code_citations_audit),
        ("Brief structure", run_brief_structure_audit),
        ("Brief size", run_brief_size_audit),
        ("Requirements catalog", run_catalog_audit),
        ("MX hardening", run_mx_hardening_audit),
        ("Identity seam", run_id_seam_audit),
        ("Identifier kinds", run_identifier_kinds_audit),
        ("One-home terms", run_one_home_terms_audit),
        ("Astral discipline", run_astral_discipline_audit),
        ("Complexity ceiling", run_complexity_ceiling_audit),
        ("Session green gate", run_session_green_gate_audit),
        ("Closeout proof", run_closeout_proof_audit),
        ("Kind invariance", run_kind_invariance_audit),
        ("Persona witness", run_persona_witness_audit),
        ("Interview transcripts", run_interviews_audit),
        ("Pool interview schema", run_pool_interview_audit),
        ("Receipt shape", run_receipt_shape_audit),
        ("Orientation freshness", run_orientation_freshness_audit),
        ("Insights shape", run_insights_shape_audit),
        ("Instructions files budget", run_instructions_files_budget_audit),
        ("AGENTS.md map conformance", run_agents_md_map_conformance_audit),
        ("Complexity-doctrine links", run_complexity_doctrine_links_audit),
        ("Complexity-thresholds", run_complexity_thresholds_audit),
        ("REQ kind discipline", run_req_kind_discipline_audit),
        ("Status writer coverage", run_status_writer_coverage_audit),
        ("Transcribed ADR counts", run_transcribed_adr_counts_audit),
        ("tautological test audit", run_tautological_test_audit),
        ("Task envelope coherence", run_task_envelope_coherence_audit),
        ("Lock-exchange coupling", run_lock_exchange_coupling_audit),
        ("QC binding", run_qc_binding_audit),
        ("Fidelity presence", run_fidelity_presence_audit),
        ("Waiver ratchet", run_waiver_ratchet_audit),
        ("Config registry", run_config_registry_audit),
        ("Gate callers", run_gate_callers_audit),
        # projectLocal ratchets (GHI #1063): listed only where the install carries
        # them, so the QC registry and the enforcement floor agree with the steps.
        *(
            [
                ("Validator reachability", run_validator_reachability_audit),
                ("Ledger vocabulary inertness", run_ledger_inertness_audit),
            ]
            if project_local_ratchets_installed()
            else []
        ),
        ("Exemption controls", run_exemption_controls_audit),
        ("Gate enrollment", run_gate_enrollment_audit),
        ("Population controls", run_population_controls_audit),
        ("Handoff documents", run_handoff_document_audit),
        ("Handoff turnover replay", run_handoff_turnover_replay),
        ("Preflight", run_preflight),
        ("Surface fidelity", run_surface_fidelity_audit),
        ("Line endings", run_line_endings_audit),
        ("Authorship policy", run_authorship_audit),
        ("Smoke tier", run_smoke_tier),
        ("Dispatch absorption marker", run_dispatch_absorption_marker_audit),
        ("Enforcement floor", run_enforcement_floor_audit),
        # Foundation Sunset closure gate — LAST by design (ADR-0.34.0 OBPI-05):
        # wiring equals a terminal tree, so it lands green on first run.
        ("ADR taxonomy", run_taxonomy_audit),
    ]


#: The per-scope step policy ships INSIDE the package, never in the invoking
#: project's `data/` (GHI #1192, operator ruling 2026-10-11, verbatim: "adopters
#: get the light gate too"): a project that installs gzkit has no `data/` of
#: gzkit's, and must get the same per-change gate this repository runs.
CHECK_STEP_SCOPES_FILE = "check_step_scopes.json"


def _check_step_scopes_file() -> pathlib.Path:
    """Return the scope declaration shipped with the installed gzkit package."""
    return pathlib.Path(str(importlib.resources.files("gzkit").joinpath(CHECK_STEP_SCOPES_FILE)))


def _load_check_step_scopes() -> dict[str, dict[str, Any]]:
    """Return the per-scope step policy from the packaged ``check_step_scopes.json``.

    Read from the package, as ``quality_command_timeout.json`` is, so the gate
    has one shape in every project (GHI #1192). A missing or unreadable file
    returns ``{}``, and every consumer below treats that as "no skips" — the
    conservative direction.

    Returns:
        The ``scopes`` mapping, or an empty dict when the file is missing, unreadable, or malformed.

    """
    path = _check_step_scopes_file()
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError, json.JSONDecodeError:
        return {}
    scopes = data.get("scopes")
    return scopes if isinstance(scopes, dict) else {}


def _scope_skips(scope: str) -> frozenset[str]:
    """Return the step names *scope* drops, empty for an undeclared scope.

    Polarity is deliberate: a scope names what it DROPS, so a newly registered
    step runs everywhere until someone excludes it, and an unknown scope name
    (a typo, a missing file) drops nothing rather than silently emptying the
    gate.

    Returns:
        Frozenset of step names the scope skips; empty when undeclared or malformed.

    """
    entry = _load_check_step_scopes().get(scope) or {}
    skips = entry.get("skips")
    return frozenset(skips) if isinstance(skips, list) else frozenset()


def _scope_records_verified(scope: str) -> bool:
    """Whether *scope* may record the fingerprint the pre-push gate reuses.

    The full sweep may, and so may any scope that drops nothing the per-change
    gate runs — declared as ``records_verified`` beside the skip list it depends
    on (GHI #1088). A narrower scope is a PARTIAL verification, and a partial
    verification that can satisfy a gate is the presence-check failure
    ``AGENTS.md`` names; ``record_verified`` refuses any scope outside
    ``RECORDABLE_SCOPES`` as a second line.

    Returns:
        True for ``full``, an undeclared scope, or one declaring ``records_verified: true``; False
        otherwise.

    """
    if scope == "full":
        return True
    entry = _load_check_step_scopes().get(scope)
    if entry is None:
        # Undeclared, or the declaration could not be read: it drops nothing, so
        # it ran the full sweep.
        return True
    return entry.get("records_verified") is True


def _select_check_steps(scope: str) -> list[tuple[str, CheckStepRunner]]:
    """Return the step list for *scope*.

    A scope that drops ``Test`` runs ``Test (changed)`` in its place: the tests
    the change touches (GHI #1191). A scope with no declaration drops nothing, so
    it keeps the whole unit tier.

    Returns:
        The ``(name, runner)`` steps the scope keeps, with ``Test (changed)`` appended when ``Test``
        is skipped.

    """
    steps = _build_check_steps()
    if scope == "full":
        return steps
    skipped = _scope_skips(scope)
    kept = [(name, runner) for name, runner in steps if name not in skipped]
    if "Test" in skipped:
        kept.append(("Test (changed)", _run_changed_tests))
    return kept


# Concurrency ceiling for the read-only phase.  Deliberately below the core
# count: the "Test" step internally runs `unittest-parallel` across every core
# (GHI #512), so an unbounded pool would have one step saturating the machine
# while fifty others queue behind it for the same cores.
_MAX_CONCURRENT_STEPS = 8


def _step_concurrency_classes() -> dict[str, str]:
    """Return {step name: "read_only" | "writes"} from the measured declaration.

    Returns ``{}`` when the declaration is absent, which makes every step serial
    — today's behaviour exactly.  That is the case in ADOPTER projects: the
    declaration describes gzkit's own step set and is project-local here, on the
    same footing as ``data/module_size_grandfather.json``, whose reader also
    returns empty when the file is missing.  So this speedup is gzkit's own and
    adopters are unaffected rather than broken; shipping it to them would mean
    inventing a package-data surface, which is scope this fix does not carry.

    Deliberately NOT cached.  Caching this against ``get_project_root()`` is the
    import-time-capture shape that makes a value outlive the cwd it was resolved
    under (GHI #857); the file is small and read once per ``check()`` run, so the
    cache would buy nothing and reintroduce a defect this repo is already
    tracking.

    Returns:
        Mapping of step name to its declared concurrency class; empty when the declaration file is
        absent.

    """
    path = get_project_root() / "data" / "check_step_concurrency.json"
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {name: entry["class"] for name, entry in data["steps"].items()}


def _steps_overlapping_writers() -> set[str]:
    """Return the read-only steps MEASURED not to read anything a writer produces.

    These may run while the serial writer phase is still going. Everything else
    waits for it, which is what the runner did for every reader until GHI #904.

    **Opt-in, never inferred.** A step overlaps only by carrying
    ``overlaps_writers: true`` in the declaration; absence means "wait", so the
    conservative behaviour is what you get by saying nothing. That is the same
    polarity :func:`_partition_steps_by_concurrency` already uses for ``class``,
    and it is load-bearing rather than stylistic: inverting it would make an
    unmeasured step overlap by default, which is precisely the flaky gate GHI
    #835 refused -- *"A parallel runner over steps with an undeclared dependency
    is a flaky gate, which is strictly worse than a slow one."*

    The bar for the flag is a measurement on BOTH sides, not an absence of known
    conflict. For ``Test``, measured 2026-08-28 with the same marker protocol
    that produced ``class``: ``Behave`` writes exactly one path
    (``dist/py_gzkit-*.whl``) and ``Docs build`` writes only under ``site/``,
    while ``Test`` is declared ``read_only`` (it writes nothing) and every
    reference to ``dist/`` or ``site/`` under ``tests/`` is an EXCLUSION -- those
    trees are named there as "not live state".

    Returns:
        Names of read-only steps flagged ``overlaps_writers``; empty when the declaration file is
        absent.

    """
    path = get_project_root() / "data" / "check_step_concurrency.json"
    if not path.is_file():
        return set()
    data = json.loads(path.read_text(encoding="utf-8"))
    return {
        name
        for name, entry in data["steps"].items()
        if entry.get("overlaps_writers") is True and entry.get("class") == "read_only"
    }


def _partition_steps_by_concurrency(
    steps: Sequence[tuple[str, CheckStepRunner]],
) -> tuple[list[tuple[str, CheckStepRunner]], list[tuple[str, CheckStepRunner]]]:
    """Split steps into (serial writers, concurrent read-only), preserving order.

    Writers keep their relative list order as a CONSERVATIVE DEFAULT, not to
    preserve a named edge.  Until 2026-08-28 this paragraph read that one
    measured producer→consumer edge depended on it — ``Behave`` builds
    ``dist/*.whl`` and ``gz validate --distribution`` reads that wheel.  Nothing
    in the gate reads it (GHI #905): ``--distribution`` is the static T0 audit
    and walks the SOURCE tree, and T0's wheel-reading arm is
    ``tests/test_packaging.py``, which builds its own wheel hermetically.  List
    order is kept because keeping it is free and reordering is unmeasured.

    An UNDECLARED step runs SERIALLY.  Serial is the conservative class — always
    correct, merely slower — so defaulting there can never introduce the race
    GHI #835 warns about ("A parallel runner over steps with an undeclared
    dependency is a flaky gate, which is strictly worse than a slow one"), while
    defaulting to read-only could.  The "no step ships unaccounted" guarantee is
    not weakened by this, it is relocated to where it can fail closed without
    making the runtime brittle for callers that compose their own step lists:
    ``tests/governance/test_check_step_concurrency.py`` fails the commit when a
    real step is missing from the declaration.

    Returns:
        Tuple of (serial steps, concurrent read-only steps), each in input order.

    """
    classes = _step_concurrency_classes()
    serial: list[tuple[str, CheckStepRunner]] = []
    concurrent: list[tuple[str, CheckStepRunner]] = []
    for name, runner in steps:
        target = concurrent if classes.get(name) == "read_only" else serial
        target.append((name, runner))
    return serial, concurrent


def _seam(name: str, result: QualityResult, project_root: pathlib.Path) -> QualityResult:
    """Apply the ONE MX checkpoint seam to a step result."""
    guard_name, emitted_level = _STEP_GUARD_META.get(
        name, (name.lower().replace(" ", "-"), _mx_levels.ERROR)
    )
    return _apply_mx_seam(result, guard_name, emitted_level, project_root)


def _run_check_steps(
    steps: list[tuple[str, CheckStepRunner]],
    project_root: pathlib.Path,
    progress: Any,
    durations: dict[str, float] | None = None,
) -> list[tuple[str, QualityResult]]:
    """Run every step and return results in the declared list order.

    Two phases, per the declaration's stated protocol: writers serially first,
    then every read-only step concurrently. A gated reader starts the moment the
    writer lane finishes, not when the overlapping readers do (GHI #1255): until
    then the lane and ``Test`` shared one pool that the gated readers waited to
    drain, which held the guard-canary sweep behind the whole unit tier.

    The boundary is a conservative default against UNDECLARED dependencies — no
    measured edge crosses it (GHI #905) — so it holds without needing a general
    dependency graph.

    **One reader is allowed to overlap the writer phase (GHI #904.)** The phase
    boundary charges every reader for a dependency none of them turned out to
    have. ``Test`` is the extreme
    case: 31.99s of work idle behind 33.01s of writers it has no edge to, on the
    command a session runs most. A step joins the overlap lane only by carrying
    ``overlaps_writers`` in the declaration — see
    :func:`_steps_overlapping_writers` for the measurement that admits ``Test``
    and for why the flag is opt-in rather than inferred.

    Writers still run SERIALLY AMONG THEMSELVES, in list order, because no
    WRITER-side safety argument has been made — ``overlaps_writers`` is a
    reader-side measurement and does not carry one. They are submitted as ONE
    task for exactly that reason: a lane, not a fan-out.

    Threads (not processes) are correct because every runner shells out through
    ``run_command``: the work happens in subprocesses, so the GIL is not in the
    path.  The MX seam and the progress tick both stay on this thread, which
    keeps the single-firing-point requirement (REQ-0.0.74-20-01) intact — every
    ``_seam`` call below happens after a ``.result()``, never inside a worker.

    Returns:
        ``(step name, result)`` pairs in the order of ``steps``.

    """
    serial, concurrent = _partition_steps_by_concurrency(steps)
    # No writers means no lane to overlap, so every reader belongs in ONE pool.
    # Splitting them anyway would halve the pool and reorder progress to buy
    # nothing -- caught by `tests/unit/test_progress_indication.py`, whose step
    # list is two readers and no writer.
    overlapping = _steps_overlapping_writers() if serial else set()
    early = [(n, r) for n, r in concurrent if n in overlapping]
    gated = [(n, r) for n, r in concurrent if n not in overlapping]
    collected: dict[str, QualityResult] = {}
    sink = durations if durations is not None else {}

    def _run_one(name: str, runner: CheckStepRunner) -> QualityResult:
        """Run one step, recording its IN-GATE wall time (GHI #1077).

        Timed around the call AS THE GATE RUNS IT, never around the step alone.
        A standalone figure overstates the available gain by more than half --
        ``Behave`` measures 29.33s alone and 47-49s inside the gate (GHI #906) --
        because the reader pool and ``unittest-parallel`` contend for the same
        cores. The declaration says the same thing in its own protocol note:
        "Adding step wall-times treats cores as free, and they are not."

        ``finally`` so a raising step is still accounted; an unmeasured step is
        the gap this closes.

        Returns:
            The step's :class:`QualityResult`.

        """
        start = time.monotonic()
        try:
            return runner(project_root)
        finally:
            sink[name] = time.monotonic() - start

    def _run_writer_lane() -> list[tuple[str, QualityResult]]:
        """Run every writer in list order. One task, so the order is preserved."""
        return [(name, _run_one(name, runner)) for name, runner in serial]

    def _record(name: str, result: QualityResult) -> None:
        progress.advance(name)
        collected[name] = _seam(name, result, project_root)

    # The writer lane holds one reader slot while it runs; the gated readers are
    # submitted only when it finishes, so they never use more than `reader_slots`
    # threads together. Each overlapping reader carries its own thread.
    reader_slots = min(_MAX_CONCURRENT_STEPS, max(len(gated), 1), (os.cpu_count() or 4))
    with ThreadPoolExecutor(max_workers=len(early) + reader_slots) as pool:
        pending: dict[Future[Any], str | None] = {
            pool.submit(_run_one, name, runner): name for name, runner in early
        }
        # Gated readers wait for the WRITER LANE, never for an overlapping reader
        # (GHI #1255): `None` marks the lane's future.
        if serial:
            pending[pool.submit(_run_writer_lane)] = None
        else:
            pending.update({pool.submit(_run_one, name, runner): name for name, runner in gated})
        while pending:
            done, _ = wait(pending, return_when=FIRST_COMPLETED)
            for future in done:
                name = pending.pop(future)
                if name is not None:
                    _record(name, future.result())
                    continue
                for lane_name, result in future.result():
                    _record(lane_name, result)
                pending.update(
                    {
                        pool.submit(_run_one, gated_name, runner): gated_name
                        for gated_name, runner in gated
                    }
                )

    return [(name, collected[name]) for name, _ in steps]


def _format_elapsed(seconds: float | None) -> str:
    """Render a step's measured cost, or empty when it was never measured.

    Empty rather than ``0.00s``: an unmeasured step and a free one are different
    claims, and rendering the first as the second is the presence-check failure
    ``AGENTS.md`` names, one surface over.

    Returns:
        The duration formatted as ``"<seconds>s"`` to two decimals, or an empty string when
        unmeasured.

    """
    return "" if seconds is None else f"{seconds:.2f}s"


def _render_step_results(
    results: list[tuple[str, QualityResult]],
    durations: dict[str, float],
    wall: float,
) -> None:
    """Print one line per step with its in-gate cost, then the run's totals.

    Extracted from :func:`check` rather than inlined there (GHI #1077): adding
    the cost column pushed that function to xenon rank D, and the fix that
    removes the cause is to stop growing an already-large caller.

    ``wall`` and the sum of ``durations`` are both printed because they answer
    different questions -- wall is what the operator waited, the sum is the work
    done, and the gap between them is what the concurrency bought.
    """
    for name, result in results:
        symbol = "[green]✓[/green]" if result.success else "[red]❌[/red]"
        elapsed = _format_elapsed(durations.get(name))
        suffix = f" [dim]{elapsed}[/dim]" if elapsed else ""
        console.print(f"  {symbol} [bold]{name}[/bold]{suffix}")
    if not durations:
        return
    console.print(
        f"  [dim]{len(durations)} steps, {_format_elapsed(wall)} wall "
        f"(sum {_format_elapsed(sum(durations.values()))})[/dim]"
    )


def _render_step_failures(results: list[tuple[str, QualityResult]]) -> None:
    """Print each failing step's captured output.

    Without this the aggregator swallows *why* a step failed — a gate that hides
    its own failure reason is undiagnosable from a CI log (the cause of 28
    consecutive unreadable red CI runs).
    """
    for name, result in results:
        if result.success:
            continue
        console.print(f"\n[red]─── {name} output ───[/red]")
        if result.stdout:
            console.print(result.stdout.rstrip("\n"), markup=False)
        if result.stderr:
            console.print(result.stderr.rstrip("\n"), markup=False)


def _record_pass(project_root: pathlib.Path, scope: str) -> None:
    """Record that a gate of *scope* passed over this tree's content (GHI #835).

    Recorded only when nothing is unstaged or untracked. The fingerprint names the
    INDEX tree — the object that survives ``pre-commit``'s stash and that a commit
    will carry — while the gate ran against the WORKING tree, and those are the
    same object only when the tree is fully staged. Recording otherwise would
    attest a tree that was never the one tested.
    """
    from gzkit.check_fingerprint import (  # noqa: PLC0415
        record_verified,
        staged_fingerprint,
        tree_is_fully_staged,
    )

    if not tree_is_fully_staged(project_root):
        console.print(
            "[dim]  (not recorded as verified: the tree has unstaged or untracked "
            "changes, so the gate ran against content no commit will carry. "
            "`git add -A` before `gz check` to let the pre-push gate reuse it.)[/dim]"
        )
        return
    record_verified(project_root, staged_fingerprint(project_root), scope=scope)


def _unfingerprinted_findings(project_root: pathlib.Path) -> list[ValidationError]:
    """Return findings from gate steps whose input the tree fingerprint does not hash.

    The trailer checks read the commits a push publishes, and the task-envelope
    step reads every commit's trailers as one of its discovery channels. Committing
    leaves the staged tree unchanged, so a matching fingerprint says nothing about
    them, and a trailer-less commit made after the verifying run reached the skip
    unread (GHI #1017).

    Returns:
        The combined findings of the commit-trailer, eval-feedback-trailer, and task-envelope
        validators; empty when there are none.

    """
    from gzkit.commands.validate_commit_trailers import (  # noqa: PLC0415
        _validate_commit_trailers,
        _validate_eval_feedback_trailer,
    )
    from gzkit.commands.validate_task_envelope import (  # noqa: PLC0415
        _validate_task_envelope_coherence,
    )

    return (
        _validate_commit_trailers(project_root)
        + _validate_eval_feedback_trailer(project_root)
        + _validate_task_envelope_coherence(project_root)
    )


def _report_reuse_skip(project_root: pathlib.Path, *, scope: str, as_json: bool) -> bool:
    """Announce and return True when this exact tree already passed a gate covering *scope*.

    Only a ``change`` request accepts a ``change`` pass. Every broader scope accepts
    only a full pass: a ``change`` pass never ran ``Behave`` (GHI #1088) or the
    whole unit tier (GHI #1253). A matching tree is also refused when a step whose
    input the fingerprint does not hash has findings, so the gate runs and reports
    them (GHI #1017).

    Returns:
        True when the tree was already verified and the skip was announced; False when it was not
        verified or an unfingerprinted step has findings.

    """
    import json  # noqa: PLC0415
    import sys  # noqa: PLC0415

    from gzkit.check_fingerprint import RECORDABLE_SCOPES, already_verified  # noqa: PLC0415

    accept = RECORDABLE_SCOPES if scope == "change" else frozenset({"full"})
    verified = already_verified(project_root, accept=accept)
    if verified is None or _unfingerprinted_findings(project_root):
        return False
    if as_json:
        sys.stdout.write(
            json.dumps({"success": True, "skipped": "already-verified"}, indent=2) + "\n"
        )
    else:
        console.print(
            f"[green]✓[/green] gz check: skipped — this exact tree ({verified[:12]}) "
            "already passed this check. Content-addressed: any edit re-runs it."
        )
    return True


def _demoted_names(results: list[tuple[str, QualityResult]]) -> list[str]:
    """Return the names of the steps the hangar demoted.

    Returns:
        Each step name whose result carries a ``demoted_guard``.

    """
    return [name for name, result in results if result.demoted_guard not in {None, ""}]


def _demoted_suffix(demoted: list[str]) -> str:
    """Name the demoted guards on the pass line itself (operator ruling 2026-11-07, "A").

    The demoted section above the pass line is easy to miss for a reader of the
    last line or a grep for the pass, which is how a demoted gate-enrollment
    breach reached main unread (f1c759096).

    Returns:
        An empty string when nothing was demoted, else a markup suffix naming each.

    """
    if not demoted:
        return ""
    noun = "guard" if len(demoted) == 1 else "guards"
    return (
        f" [yellow]— {len(demoted)} {noun} demoted by the MX hangar: "
        f"{', '.join(sorted(demoted))}[/yellow]"
    )


def _record_and_announce_pass(
    project_root: pathlib.Path, *, scope: str, demoted: list[str] | None = None
) -> None:
    """Announce a passing run, recording the fingerprint only for a recordable scope.

    A ``change`` pass is recorded (GHI #1088): it drops only steps the per-change
    gate never runs, so the pre-push gate reusing it cannot reach a different
    verdict. A scope declared ``records_verified: false`` is never recorded:
    letting a partial verification satisfy the gate is the presence-check failure
    ``AGENTS.md`` names. Every pass line names the steps the hangar demoted.
    """
    suffix = _demoted_suffix(demoted or [])
    if not _scope_records_verified(scope):
        console.print(
            "\n[green]✓ Scoped checks passed.[/green] "
            f"[yellow](scoped — {', '.join(sorted(_scope_skips(scope)))} not run; "
            f"this does NOT satisfy the pre-push gate)[/yellow]{suffix}"
        )
        return
    _record_pass(project_root, scope)
    if scope == "full":
        console.print(f"\n[green]✓ All checks passed (full sweep).[/green]{suffix}")
        return
    console.print(
        f"\n[green]✓ All per-change checks passed.[/green]{suffix} "
        f"[dim]({', '.join(sorted(_scope_skips(scope)))} are full-tier scope: "
        "run `gz check --full` in CI and before a release)[/dim]"
    )


#: Set in the child environment of a changed-test run, so a selected test that
#: runs the gate cannot start a second one (GHI #1191).
_IN_CHANGED_TESTS_ENV = "GZKIT_IN_CHANGED_TESTS"


def _changed_paths(project_root: pathlib.Path) -> list[str]:
    """Return repo-relative paths the change touches.

    Three arms: the working tree against HEAD, untracked files, and the working
    tree against the upstream branch. The third is what makes the selection hold
    at push time, when the change is already committed and the first two are
    empty (GHI #1191). Without an upstream that arm contributes nothing.

    Returns:
        Sorted, de-duplicated repo-relative paths from the three git arms; arms that fail contribute
        nothing.

    """
    paths: set[str] = set()
    for args in (
        ["diff", "--name-only", "HEAD"],
        ["ls-files", "--others", "--exclude-standard"],
        ["diff", "--name-only", "@{upstream}"],
    ):
        try:
            out = subprocess.run(  # noqa: S603 — git argv this module builds, never user text; executable resolved
                [resolve_executable("git"), *args],
                cwd=project_root,
                capture_output=True,
                text=True,
                check=False,
                encoding="utf-8",
                errors="replace",
                timeout=60,
            )
        except OSError, subprocess.SubprocessError:
            continue
        if out.returncode == 0:
            paths.update(line.strip() for line in out.stdout.splitlines() if line.strip())
    return sorted(paths)


def _select_changed_tests(project_root: pathlib.Path, changed: list[str]) -> list[str]:
    """Return unittest-addressable module names for the tests a change touches.

    Two arms, and the second is a HEURISTIC stated as one: a changed test module
    is selected exactly, and a changed production module selects test modules whose
    filename contains its stem. Name matching is not a dependency graph — it will
    miss a test that exercises a module it is not named after. The whole unit
    tier is what proves the tree: it runs under ``gz check --full``, in CI on
    every code push, at OBPI completion and at release. A deleted test module is
    a changed path with nothing to run, so it is not selected.

    Returns:
        Sorted dotted test-module names selected by the change; empty when none match.

    """
    selected: set[str] = set()
    stems: set[str] = set()
    for rel in changed:
        posix = rel.replace("\\", "/")
        if not posix.endswith(".py"):
            continue
        if posix.startswith("tests/"):
            if (project_root / posix).is_file():
                selected.add(posix[: -len(".py")].replace("/", "."))
        elif posix.startswith("src/"):
            stem = pathlib.Path(posix).stem
            if stem not in ("__init__", "__main__"):
                stems.add(stem)
    if stems:
        for test_file in (project_root / "tests").rglob("test_*.py"):
            if any(stem in test_file.stem for stem in stems):
                rel_test = test_file.relative_to(project_root).as_posix()
                selected.add(rel_test[: -len(".py")].replace("/", "."))
    return sorted(selected)


def _run_changed_tests(project_root: pathlib.Path) -> QualityResult:
    """Run only the test modules the change touches (the per-change gate).

    The selection goes to the canonical unit-tier runner as ``-k`` patterns, one
    per module with a trailing dot so a module never selects a longer-named
    sibling. Measured 2026-10-11 (a dated record): eleven selected modules took
    113s through the serial stdlib runner and 31s through the parallel one.

    Returns:
        The unit-tier run's result for the selected modules, or a passing selection-only result when
        nested or when no module matched.

    """
    from gzkit.canonical_steps import CANONICAL_STEP_COMMANDS  # noqa: PLC0415
    from gzkit.quality import run_command  # noqa: PLC0415

    if os.environ.get(_IN_CHANGED_TESTS_ENV) not in {None, ""}:
        # A selected test that itself runs the gate would start this run again,
        # selecting the same test, without end. The outer run already covers it.
        return QualityResult(
            success=True,
            command="(nested changed-test run not started)",
            stdout="Already inside a changed-test run; the outer run covers the selection.",
            stderr="",
            returncode=0,
        )

    modules = _select_changed_tests(project_root, _changed_paths(project_root))
    if not modules:
        return QualityResult(
            success=True,
            command="(no changed tests selected)",
            stdout=(
                "No test module matched the change. This is a SELECTION result, never "
                "a pass: run `uv run gz test` for the whole unit tier."
            ),
            stderr="",
            returncode=0,
        )
    patterns = [arg for module in modules for arg in ("-k", f"{module}.")]
    return run_command(
        [*CANONICAL_STEP_COMMANDS["unittest"], *patterns],
        cwd=project_root,
        env_overrides={_IN_CHANGED_TESTS_ENV: "1"},
    )


def check(
    as_json: bool = False,
    reuse_verified: bool = False,
    full: bool = False,
    cross_platform: bool = False,
) -> None:
    """Run the quality checks for the selected scope (lint, format, typecheck, test, audits).

    The default is the ``change`` scope, the per-change gate (GHI #1088, #1191):
    lint, format, typecheck, every validator, the smoke tier and the tests the
    change touches. It drops the whole unit tier, ``Behave``, the docs build,
    ``Preflight`` and the guard-canary sweep (``check_step_scopes.json``).
    ``full`` is the explicit full sweep: CI runs it on every code push, and it
    belongs at release and in the ``quality-check`` chore. ``cross_platform`` is the
    full sweep minus the steps no platform can change, for the second CI platform
    (GHI #1253). Measured 2026-10-11 (a
    dated record) on a 10-core host: the unit tier 117s in-gate, the remaining
    steps 16s together.

    ``reuse_verified`` skips the run when this exact tree CONTENT already passed a
    check covering the requested scope (GHI #835). A fix used to pay the gate
    twice: once when the agent verified, then again at ``git push`` over a tree
    that had not changed. The second run cannot reach a different verdict on a
    step that reads only the tree; the trailer steps read the pushed commits, so
    their findings refuse the skip (GHI #1017). The pre-push hook passes it, and
    runs the default scope when nothing is reusable.
    """
    import json
    import sys

    from gzkit.cli.formatters import OutputFormatter
    from gzkit.quality import run_drift_advisory

    project_root = get_project_root()
    fmt = OutputFormatter()
    scope = "full" if full else "cross-platform" if cross_platform else "change"

    if reuse_verified and _report_reuse_skip(project_root, scope=scope, as_json=as_json):
        return

    steps = _select_check_steps(scope)

    durations: dict[str, float] = {}
    started = time.monotonic()
    with fmt.progress_context(len(steps), "Running quality checks") as progress:
        results = _run_check_steps(steps, project_root, progress, durations=durations)
    wall = time.monotonic() - started

    drift: DriftAdvisoryResult = run_drift_advisory(project_root)

    # Flag health (advisory — warnings only, does not block)
    from gzkit.flags.diagnostics import FlagHealthSummary, get_flag_health
    from gzkit.flags.registry import load_registry

    flag_health: FlagHealthSummary | None = None
    try:
        registry = load_registry()
        flag_health = get_flag_health(registry)
    except Exception:  # noqa: BLE001 — flag health is advisory
        pass

    if as_json:
        payload: dict[str, object] = {
            "success": all(r.success for _, r in results),
            "scope": scope,
            "checks": {name: r.success for name, r in results},
            "demoted": {
                name: r.demoted_guard for name, r in results if r.demoted_guard not in {None, ""}
            },
            "drift": drift.to_dict(),
        }
        # Only a scope that drops nothing the per-change gate runs may mint the
        # reuse fingerprint (GHI #950, #1088).
        if all(r.success for _, r in results) and _scope_records_verified(scope):
            _record_pass(project_root, scope)
        if flag_health is not None:
            payload["flag_health"] = flag_health.model_dump()
        sys.stdout.write(json.dumps(payload, indent=2) + "\n")
        if not all(r.success for _, r in results):
            raise SystemExit(1)
        return

    _render_step_results(results, durations, wall)

    _render_step_advisories(results)
    _render_demoted_steps(results)

    all_passed = all(r.success for _, r in results)
    if all_passed:
        _record_and_announce_pass(
            project_root,
            scope=scope,
            demoted=_demoted_names(results),
        )
    else:
        console.print("\n[red]❌ Some checks failed.[/red]")
        _render_step_failures(results)

    _render_drift_advisory(drift)
    _render_flag_health(flag_health)

    if not all_passed:
        raise SystemExit(1)


def _bears_advisories(result: QualityResult) -> bool:
    """Whether a step's captured output can carry findings about THIS project.

    An advisory is a claim a validator makes about the repository. The test step
    also emits advisory-marked lines — its fixtures exercise the very audits that
    emit them — but those are claims about temp directories, so surfacing them
    would misattribute simulated findings to the real tree. The discriminator is
    the command the step actually ran, recorded on the result, rather than a
    hand-kept list of step names that would drift as steps are added.

    Returns:
        True when the step's command ran ``gz validate``, otherwise False.

    """
    return "gz validate" in result.command


def _render_step_advisories(results: list[tuple[str, QualityResult]]) -> None:
    """Surface advisory lines emitted by validator steps that PASSED (GHI #713).

    The failure branch already dumps a failing step's whole output, so drawing
    from passing steps only both closes the hole and avoids double-printing.
    Without this, a finding that must not change the exit code — the vendor
    delivery-cap distance, a staged-warn rendition check, an orphan bullet — is
    reachable only by running its scope directly, which is not the surface
    operators run.
    """
    from gzkit.advisory import ADVISORY_MARKER, advisory_lines  # noqa: PLC0415 — import cycle

    found = [
        (name, line.removeprefix(ADVISORY_MARKER).strip())
        for name, result in results
        if result.success and _bears_advisories(result)
        for line in advisory_lines(result.stdout, result.stderr)
    ]
    if not found:
        return
    console.print("\n[yellow]⚠ Advisory (does not affect exit code):[/yellow]")
    for name, prose in found:
        # escape=True: advisory prose is audit-authored text, not markup. The
        # marker itself looks like a Rich tag, and so can arbitrary quoted
        # content inside a finding — rendering it as markup would drop or
        # corrupt the prose the operator is meant to read.
        console.print(f"  [dim]{name}[/dim] {escape(prose)}")


def _render_demoted_steps(results: list[tuple[str, QualityResult]]) -> None:
    """Announce each step the hangar demoted, with the findings it reported (GHI #843).

    A demoted breach passes the gate but is not waived: `checkpoint.demote_notice`
    rules that demotion is "announced, never silent", and `gz validate` honours it.
    """
    from gzkit.mx.checkpoint import demote_notice  # noqa: PLC0415 — lazy: avoids circular risk

    demoted = [(name, result) for name, result in results if result.demoted_guard not in {None, ""}]
    if not demoted:
        return
    console.print("\n[yellow]⚠ Demoted by the open MX hangar (does not affect exit code):[/yellow]")
    for name, result in demoted:
        console.print(f"  [dim]{name}[/dim] {escape(demote_notice(result.demoted_guard or name))}")
        for line in f"{result.stdout}\n{result.stderr}".splitlines():
            if line.strip():
                console.print(f"    {escape(line)}")


def _render_drift_advisory(drift: DriftAdvisoryResult) -> None:
    """Render an advisory drift *summary* after blocking checks.

    Emits per-category counts only — never the full per-finding list, which
    routinely exceeds 1,000 lines and buries the exit-code-relevant gate
    results under advisory bulk (the recovery-plan triage principle: blockers
    before advisory bulk). The full per-finding listing is available via
    ``gz drift`` (and ``gz drift --json`` / ``--plain``).
    """
    if not drift.has_drift:
        return

    console.print("\n[yellow]⚠ Advisory: spec-test-code drift detected[/yellow]")

    categories = (
        ("Unlinked specs (REQs with no test)", len(drift.unlinked_specs)),
        ("Orphan tests (covering absent REQs)", len(drift.orphan_tests)),
        ("Unjustified code changes", len(drift.unjustified_code_changes)),
    )
    for label, count in categories:
        if count:
            console.print(f"  [yellow]advisory[/yellow]  {label}: {count}")

    console.print(
        f"  Total: {drift.total_drift_count} finding(s) "
        f"[dim](advisory — does not affect exit code)[/dim]"
    )
    console.print("  [dim]Run `gz drift` for the full per-finding list.[/dim]")


def _render_flag_health(health: object | None) -> None:
    """Render flag health warnings after quality checks."""
    from gzkit.flags.diagnostics import FlagHealthSummary

    if not isinstance(health, FlagHealthSummary):
        return
    if health.stale_count == 0 and health.approaching_count == 0:
        return

    console.print("\n[yellow]⚠ Flag health warnings[/yellow]")

    if health.stale_keys:
        console.print("  Stale flags (past deadline):")
        for key in health.stale_keys:
            console.print(f"    [red]stale[/red]  {key}")

    if health.approaching_keys:
        console.print("  Approaching deadline (within 14 days):")
        for key in health.approaching_keys:
            console.print(f"    [yellow]warning[/yellow]  {key}")

    console.print(
        f"  Total: {health.stale_count} stale, "
        f"{health.approaching_count} approaching "
        f"[dim](advisory — does not affect exit code)[/dim]"
    )
