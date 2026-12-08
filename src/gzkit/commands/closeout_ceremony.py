"""Deterministic closeout ceremony with CLI-driven step sequencing.

GHI #59: The agent batched ceremony steps into a single message twice.
This module makes the CLI the step driver — each ``--next`` call returns
exactly one step's content.  The agent cannot skip because it never sees
future steps.

GHI #110: Step-by-step redesign from walkthrough analysis.
"""

from pathlib import Path
from typing import Any

from gzkit.commands.ceremony_data import discover_demo_commands
from gzkit.commands.ceremony_state import (
    CeremonyState,
    CeremonyStep,
    CeremonyStepRecord,
    _classify_attestation_verdict,
    _cleanup_hook_files,
    _has_more_demos,
    _next_step,
    _now_iso,
    _output,
    ceremony_state_path,  # noqa: F401  re-export for closeout.py
    load_ceremony_state,
    save_ceremony_state,
)
from gzkit.commands.ceremony_steps import (
    render_step_1_readiness,
    render_step_2_summary,
    render_step_3_docs_check,
    render_step_4_walkthrough,
    render_step_5_execute,
    render_step_6_attestation,
    render_step_7_closeout,
    render_step_8_issues,
    render_step_9_release_notes,
    render_step_10_release,
    render_step_11_complete,
)
from gzkit.commands.closeout_ceremony_errors import (
    AttestationBoundaryError,
    AttestationOutsideStepError,
    CeremonyAlreadyCompletedError,
    CeremonyBlockedError,
    CeremonyFlagConflictError,
    CeremonyNotInProgressError,
)
from gzkit.commands.common import (
    GzCliError,
    console,
    ensure_initialized,
    get_project_root,
    load_manifest,
    resolve_adr_file,
    resolve_adr_ledger_id,
)
from gzkit.commands.status import (
    _adr_closeout_readiness,
    _collect_obpi_files_for_adr,
)
from gzkit.commands.validate_cmd import dispatch_validator_scope
from gzkit.core.models import is_foundation_adr, normalize_adr_input
from gzkit.ledger import Ledger, resolve_adr_lane
from gzkit.ledger_corrections import parse_ledger_ts
from gzkit.tasks import in_scope_task_id

# ---------------------------------------------------------------------------
# Ceremony context (shared across renderers)
# ---------------------------------------------------------------------------


def _build_obpi_context(
    project_root: Path,
    config: Any,
    ledger: Ledger,
    adr_id: str,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Build OBPI rows and readiness for Step 1."""
    from gzkit.commands.status import _adr_obpi_status_rows

    obpi_rows = _adr_obpi_status_rows(project_root, config, ledger, adr_id)
    readiness = _adr_closeout_readiness(obpi_rows)
    return obpi_rows, readiness


# ---------------------------------------------------------------------------
# Ceremony orchestration
# ---------------------------------------------------------------------------


def _resolve_adr_context(
    adr: str,
) -> tuple[Path, str, Path, str, dict[str, Any], list[Path]]:
    """Resolve ADR file, ID, lane, manifest, and OBPI files as a list."""
    config = ensure_initialized()
    project_root = get_project_root()
    manifest = load_manifest(project_root)
    ledger = Ledger(project_root / config.paths.ledger)
    adr_input = normalize_adr_input(adr)
    canonical_adr = ledger.canonicalize_id(adr_input)
    adr_file, adr_id = resolve_adr_file(project_root, config, canonical_adr)
    adr_id = resolve_adr_ledger_id(adr_file, adr_id, ledger)
    graph = ledger.get_artifact_graph()
    adr_info = graph.get(adr_id, {})
    lane = resolve_adr_lane(adr_info, config.mode)
    obpi_map, _ = _collect_obpi_files_for_adr(project_root, config, ledger, adr_id)
    return project_root, adr_id, adr_file, lane, manifest, list(obpi_map.values())


def _present_step(
    state: CeremonyState,
    project_root: Path,
    adr_file: Path,
    lane: str,
    manifest: dict[str, Any],
    *,
    obpi_files: list[Path],
    obpi_rows: list[dict[str, Any]] | None = None,
    readiness: dict[str, Any] | None = None,
) -> str:
    """Route to the renderer for the current step."""
    step = state.current_step
    adr_id = state.adr_id
    if step == CeremonyStep.INITIALIZE:
        return render_step_1_readiness(
            adr_id,
            obpi_rows or [],
            readiness or {"ready": True, "blockers": []},
        )
    if step == CeremonyStep.SUMMARY:
        return render_step_2_summary(adr_id, adr_file, obpi_files, lane, project_root)
    if step == CeremonyStep.DOCS_CHECK:
        return render_step_3_docs_check(adr_id, project_root, obpi_files)
    if step == CeremonyStep.WALKTHROUGH:
        return render_step_4_walkthrough(adr_id, state.walkthrough_commands, obpi_files)
    if step == CeremonyStep.EXECUTE:
        return render_step_5_execute(
            adr_id,
            state.walkthrough_commands,
            state.walkthrough_index,
        )
    if step == CeremonyStep.ATTESTATION:
        return render_step_6_attestation(adr_id)
    if step == CeremonyStep.CLOSEOUT:
        return render_step_7_closeout(adr_id)
    if step == CeremonyStep.ISSUES:
        return render_step_8_issues(adr_id)
    if step == CeremonyStep.RELEASE_NOTES:
        return render_step_9_release_notes(adr_id, state.is_foundation)
    if step == CeremonyStep.RELEASE:
        return render_step_10_release(adr_id, state.is_foundation)
    if step == CeremonyStep.COMPLETE:
        return render_step_11_complete(state)
    msg = f"Unknown ceremony step: {step}"
    raise GzCliError(msg)


def _initialize_ceremony(
    project_root: Path,
    adr_id: str,
    adr_file: Path,
    lane: str,
    manifest: dict[str, Any],
    *,
    obpi_files: list[Path],
    as_json: bool,
    restart: bool,
) -> None:
    """Initialize or resume a ceremony."""
    existing = load_ceremony_state(project_root, adr_id)

    if existing and existing.completed_at not in {None, ""} and not restart:
        # Offer restart vs resume
        console.print(
            f"Ceremony for {adr_id} completed at {existing.completed_at} "
            f"(attempt {existing.attempt}).\n"
            f"To restart: gz closeout {adr_id} --ceremony --restart\n"
            f"To view:    gz closeout {adr_id} --ceremony --ceremony-status"
        )
        return

    if existing and existing.completed_at in {None, ""} and not restart:
        # Resume from current step
        output = _present_step(
            existing, project_root, adr_file, lane, manifest, obpi_files=obpi_files
        )
        _output(as_json, existing, output)
        return

    # Compute attempt number
    attempt = (existing.attempt + 1) if existing else 1

    # Build readiness data for Step 1
    config = ensure_initialized()
    ledger = Ledger(get_project_root() / config.paths.ledger)
    obpi_rows, readiness = _build_obpi_context(project_root, config, ledger, adr_id)
    blockers = readiness.get("blockers", [])
    if blockers:
        raise CeremonyBlockedError(blockers)

    now = _now_iso()
    commands = discover_demo_commands(project_root, adr_id, obpi_files, adr_file)
    state = CeremonyState(
        adr_id=adr_id,
        current_step=CeremonyStep.INITIALIZE,
        is_foundation=is_foundation_adr(adr_id),
        started_at=now,
        updated_at=now,
        step_history=[
            CeremonyStepRecord(step=CeremonyStep.INITIALIZE, presented_at=now),
        ],
        walkthrough_commands=commands,
        attempt=attempt,
    )
    save_ceremony_state(project_root, state)
    output = _present_step(
        state,
        project_root,
        adr_file,
        lane,
        manifest,
        obpi_files=obpi_files,
        obpi_rows=obpi_rows,
        readiness=readiness,
    )
    _output(as_json, state, output)


def _advance_demo_index(
    project_root: Path,
    state: CeremonyState,
    adr_file: Path,
    lane: str,
    manifest: dict[str, Any],
    *,
    obpi_files: list[Path],
    as_json: bool,
    now: str,
) -> None:
    """Advance the walkthrough_index within Step 5 without changing step."""
    new_state = state.model_copy(
        update={
            "walkthrough_index": state.walkthrough_index + 1,
            "updated_at": now,
        }
    )
    save_ceremony_state(project_root, new_state)
    output = _present_step(new_state, project_root, adr_file, lane, manifest, obpi_files=obpi_files)
    _output(as_json, new_state, output)


def _has_fresh_attestation_receipt(project_root: Path, state: CeremonyState) -> bool:
    """Return ``True`` iff an ``attested`` event for this ADR is from this run.

    The event must have been emitted during the current ceremony run (event
    ``ts`` >= the run's ``started_at``).

    An event emitted during this run necessarily postdates the run's start, so a
    prior closeout's or a prior ``--restart`` attempt's attestation is correctly
    ignored. Timestamps are parsed and compared as ``datetime`` objects — string
    comparison is wrong because ``started_at`` is second-resolution Zulu
    (``...SSZ``) while event ``ts`` carries fractional seconds and a ``+00:00``
    offset (``.`` sorts before ``Z`` in ASCII).

    Returns:
        True when any ``attested`` event for the ADR has a timestamp at or after the run's start,
        otherwise False.

    Raises:
        ValueError: The run's ``started_at`` is not ISO-8601.

    """
    config = ensure_initialized()
    ledger = Ledger(project_root / config.paths.ledger)
    run_start = parse_ledger_ts(state.started_at)
    if run_start is None:
        msg = f"run started_at is not ISO-8601: {state.started_at!r}"
        raise ValueError(msg)
    events = ledger.query(event_type="attested", artifact_id=state.adr_id)
    return any(
        (attested_at := parse_ledger_ts(event.ts)) is not None and attested_at >= run_start
        for event in events
    )


def _gate_closeout_proof(project_root: Path, state: CeremonyState) -> None:
    """Fail-close EXECUTE -> ATTESTATION via derived closeout-proof view (OBPI-0.0.69-03).

    Only fires at the EXECUTE -> ATTESTATION transition edge. Replaces
    ``_gate_proof_binding`` (OBPI-0.0.63-06) on the same edge with the same
    fail-close shape. ADR-0.0.68's session-green gate is left untouched.
    """
    if state.current_step != CeremonyStep.EXECUTE:
        return
    from gzkit.governance.trust_audits.closeout_proof import validate_closeout_proof

    errors = validate_closeout_proof(
        project_root, adr_id=state.adr_id, dispatch_scope=dispatch_validator_scope
    )
    if errors:
        from gzkit.core.exceptions import PolicyBreachError

        unbound = [e.message for e in errors[:5]]
        raise PolicyBreachError(
            "EXECUTE -> ATTESTATION transition blocked: closeout proof incomplete.\n"
            + "\n".join(f"  {m}" for m in unbound)
            + (f"\n  ... and {len(errors) - 5} more" if len(errors) > 5 else "")
        )

    # Fidelity gate (ADR-0.0.73, OBPI-0.0.73-04): the bound replacement for the
    # prose 'Demonstrate Value' step. Run the ADR's ## Fidelity Assertions block
    # against the committed tree (a detached worktree at HEAD, GHI #1156) before
    # advancing to attestation; a failed
    # assertion blocks the transition (raises PolicyBreachError), a missing block
    # warns gracefully (operator-ratified absence policy, OBPI-04). If the ADR
    # file cannot be resolved there is nothing to gate, so the gate is skipped.
    from gzkit.commands.common import GzCliError, resolve_adr_file
    from gzkit.fidelity import assert_fidelity_for_ceremony

    config = ensure_initialized()
    try:
        adr_file, _ = resolve_adr_file(project_root, config, state.adr_id)
    except GzCliError, FileNotFoundError:
        return
    assert_fidelity_for_ceremony(adr_file, state.adr_id, project_root)


def _gate_closeout_readiness(project_root: Path, state: CeremonyState) -> None:
    """Fail-close EXECUTE -> ATTESTATION when ADR closeout readiness is BLOCKED (GHI #596).

    Closeout readiness (``gz adr report``'s ``Closeout Readiness: BLOCKED``) checks
    whether every linked OBPI has ledger proof of completion — orthogonal to
    ``_gate_closeout_proof``'s per-REQ proof-binding scan, which only inspects REQs
    inside brief files it can find. A ``pending``/``draft`` OBPI with no brief file
    yet (or no REQs filled in) contributes zero REQ checks, so proof-binding passes
    vacuously while readiness correctly reports BLOCKED. An ADR that cannot
    legitimately attest must not be able to occupy the attestation boundary.
    """
    if state.current_step != CeremonyStep.EXECUTE:
        return
    config = ensure_initialized()
    ledger = Ledger(get_project_root() / config.paths.ledger)
    _obpi_rows, readiness = _build_obpi_context(project_root, config, ledger, state.adr_id)
    blockers = readiness.get("blockers", [])
    if blockers:
        from gzkit.core.exceptions import PolicyBreachError

        raise PolicyBreachError(
            "EXECUTE -> ATTESTATION transition blocked: closeout readiness is BLOCKED.\n"
            + "\n".join(f"  {b}" for b in blockers)
        )


def _gate_attestation_boundary(project_root: Path, state: CeremonyState) -> None:
    """Fail-close the Step 6 -> Step 7 edge without a fresh ledger receipt (BI-3).

    The ATTESTATION -> CLOSEOUT transition is the human-attestation boundary — the
    one edge the agent must not self-advance with ``--next``. Every other
    transition is a no-op here.

    Raises:
        AttestationBoundaryError: When the run stands at ATTESTATION with no fresh
            ``attested`` receipt.

    """
    if state.current_step != CeremonyStep.ATTESTATION:
        return
    if _has_fresh_attestation_receipt(project_root, state):
        return
    raise AttestationBoundaryError(state.adr_id)


def _commit_advance(
    project_root: Path,
    state: CeremonyState,
    adr_file: Path,
    lane: str,
    manifest: dict[str, Any],
    *,
    obpi_files: list[Path],
    as_json: bool,
    now: str,
    extra_update: dict[str, Any] | None = None,
) -> None:
    """Acknowledge the current step and advance to the next valid step.

    The single shared advance path for both ``--next`` and ``--attest`` (BI-3):
    the Step 6 -> 7 edge is ledger-gated here, so neither path can walk past the
    human-attestation boundary without a fresh ``attested`` receipt.

    The EXECUTE -> ATTESTATION edge is additionally gated on closeout readiness
    (GHI #596: a BLOCKED ADR cannot occupy the attestation boundary) and on
    proof-binding (OBPI-0.0.63-06): an unbound closeout cannot advance to
    attestation.
    """
    _gate_closeout_readiness(project_root, state)
    _gate_closeout_proof(project_root, state)
    _gate_attestation_boundary(project_root, state)

    history = list(state.step_history)
    if history and history[-1].acknowledged_at is None:
        history[-1] = history[-1].model_copy(update={"acknowledged_at": now})

    next_s = _next_step(state.current_step, state.is_foundation)
    if next_s == -1:
        new_state = state.model_copy(
            update={"step_history": history, "completed_at": now, "updated_at": now}
        )
        save_ceremony_state(project_root, new_state)
        _cleanup_hook_files(project_root, state.adr_id)
        _output(as_json, new_state, "Ceremony already at final step.")
        return

    history.append(CeremonyStepRecord(step=next_s, presented_at=now))
    completed_at = now if next_s == CeremonyStep.COMPLETE else None
    update: dict[str, Any] = {
        "current_step": next_s,
        "step_history": history,
        "updated_at": now,
        "completed_at": completed_at,
    }
    if extra_update not in (None, {}):
        update.update(extra_update)
    new_state = state.model_copy(update=update)
    save_ceremony_state(project_root, new_state)
    output = _present_step(new_state, project_root, adr_file, lane, manifest, obpi_files=obpi_files)
    if completed_at not in {None, ""}:
        _cleanup_hook_files(project_root, state.adr_id)
    _output(as_json, new_state, output)


def _advance_ceremony(
    project_root: Path,
    adr_id: str,
    adr_file: Path,
    lane: str,
    manifest: dict[str, Any],
    *,
    obpi_files: list[Path],
    as_json: bool,
) -> None:
    """Acknowledge current step and advance to the next.

    At Step 5 EXECUTE (GHI #260), ``--next`` advances one demo command at a
    time via ``walkthrough_index``; the ceremony only moves to Step 6
    ATTESTATION after every command has been presented. The Step 6 -> 7
    transition is ledger-gated by ``_commit_advance`` (BI-3): ``--next`` cannot
    self-advance past the human-attestation boundary.

    Raises:
        CeremonyNotInProgressError: When no ceremony state exists for ``adr_id``.
        CeremonyAlreadyCompletedError: When the ceremony has already completed.

    """
    state = load_ceremony_state(project_root, adr_id)
    if state is None:
        raise CeremonyNotInProgressError(adr_id, " Run --ceremony first.")
    if state.completed_at not in {None, ""}:
        raise CeremonyAlreadyCompletedError(adr_id)

    now = _now_iso()

    if state.current_step == CeremonyStep.EXECUTE and _has_more_demos(state):
        _advance_demo_index(
            project_root,
            state,
            adr_file,
            lane,
            manifest,
            obpi_files=obpi_files,
            as_json=as_json,
            now=now,
        )
        return

    _commit_advance(
        project_root,
        state,
        adr_file,
        lane,
        manifest,
        obpi_files=obpi_files,
        as_json=as_json,
        now=now,
    )


def _record_attestation(
    project_root: Path,
    adr_id: str,
    adr_file: Path,
    lane: str,
    manifest: dict[str, Any],
    *,
    obpi_files: list[Path],
    attestation: str,
    as_json: bool,
) -> None:
    """Record attestation at step 6 and advance to step 7.

    Emits the ``attested`` ledger receipt that is the BI-3 expected receipt for
    the attestation step, then advances through the shared ledger-gated
    ``_commit_advance`` — so ``--attest`` exercises the gate's fresh-receipt
    pass-path while bare ``--next`` (no receipt) fail-closes. Reuses the existing
    ``attested`` surface (BI-2: ``--attest`` is not a parallel emitter); the
    transitional double-emit with the Step-7 closeout (``closeout.py``) is
    collapsed by OBPI-0.0.63-05.

    Raises:
        CeremonyNotInProgressError: When no ceremony state exists for ``adr_id``.
        AttestationOutsideStepError: When the ceremony is not at the ATTESTATION step.

    """
    from gzkit.commands.common import get_git_user
    from gzkit.ledger import attested_event

    state = load_ceremony_state(project_root, adr_id)
    if state is None:
        raise CeremonyNotInProgressError(adr_id)
    if state.current_step != CeremonyStep.ATTESTATION:
        raise AttestationOutsideStepError(state.current_step)

    config = ensure_initialized()
    ledger = Ledger(project_root / config.paths.ledger)
    status, reason = _classify_attestation_verdict(attestation)
    ledger.append(
        attested_event(
            adr_id,
            status,
            get_git_user(),
            reason,
            task_id=in_scope_task_id(ledger.path, adr_id),
        )
    )

    _commit_advance(
        project_root,
        state,
        adr_file,
        lane,
        manifest,
        obpi_files=obpi_files,
        as_json=as_json,
        now=_now_iso(),
        extra_update={"attestation": attestation},
    )


def _pause_ceremony(
    project_root: Path,
    adr_id: str,
    as_json: bool,
) -> None:
    """Pause ceremony for revise-and-resubmit."""
    state = load_ceremony_state(project_root, adr_id)
    if state is None:
        raise CeremonyNotInProgressError(adr_id)
    if state.completed_at not in {None, ""}:
        raise CeremonyAlreadyCompletedError(adr_id)

    now = _now_iso()
    new_state = state.model_copy(update={"paused_at": now, "updated_at": now})
    save_ceremony_state(project_root, new_state)
    _cleanup_hook_files(project_root, adr_id)

    output = "\n".join(
        [
            f"Ceremony for {adr_id} paused at Step {state.current_step} (attempt {state.attempt}).",
            "",
            "Fix the identified issues, then restart:",
            f"  gz closeout {adr_id} --ceremony --restart",
            "",
            "Or resume from current step:",
            f"  gz closeout {adr_id} --ceremony",
        ]
    )
    _output(as_json, new_state, output)


def _show_status(project_root: Path, adr_id: str, as_json: bool) -> None:
    """Show current ceremony step."""
    state = load_ceremony_state(project_root, adr_id)
    if state is None:
        console.print(f"No ceremony in progress for {adr_id}.")
        return
    if as_json:
        print(state.model_dump_json(indent=2))
    else:
        step_name = CeremonyStep(state.current_step).name
        completed = state.completed_at not in {None, ""}
        status = "COMPLETED" if completed else "IN PROGRESS"
        if state.paused_at not in {None, ""}:
            status = "PAUSED"
        console.print(
            f"Ceremony {adr_id}: Step {state.current_step} ({step_name}) "
            f"- {status} (attempt {state.attempt})"
        )
        if state.attestation not in {None, ""}:
            console.print(f"  Attestation: {state.attestation}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def ceremony_cmd(
    adr: str,
    as_json: bool,
    ceremony_next: bool,
    ceremony_status: bool,
    ceremony_attest: str | None,
    *,
    ceremony_pause: bool = False,
    ceremony_restart: bool = False,
) -> None:
    """Dispatch ceremony sub-commands."""
    # Validate flag combinations
    flags = [ceremony_next, bool(ceremony_attest), ceremony_pause]
    if sum(flags) > 1:
        raise CeremonyFlagConflictError

    project_root, adr_id, adr_file, lane, manifest, obpi_files = _resolve_adr_context(adr)

    if ceremony_status:
        _show_status(project_root, adr_id, as_json)
        return

    if ceremony_pause:
        _pause_ceremony(project_root, adr_id, as_json)
        return

    if ceremony_attest not in {None, ""}:
        _record_attestation(
            project_root,
            adr_id,
            adr_file,
            lane,
            manifest,
            obpi_files=obpi_files,
            attestation=ceremony_attest,
            as_json=as_json,
        )
        return

    if ceremony_next:
        _advance_ceremony(
            project_root,
            adr_id,
            adr_file,
            lane,
            manifest,
            obpi_files=obpi_files,
            as_json=as_json,
        )
        return

    # Bare --ceremony: initialize or resume
    _initialize_ceremony(
        project_root,
        adr_id,
        adr_file,
        lane,
        manifest,
        obpi_files=obpi_files,
        as_json=as_json,
        restart=ceremony_restart,
    )
