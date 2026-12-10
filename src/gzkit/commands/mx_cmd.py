"""gz mx command group — Maintenance Hangar (MX) mode operations.

ADR-0.0.74 Decision item #4: gz mx enter. The operator opens the door
(reason + attestor); the tool sets the marker, writes mx_session_opened,
and captures the inspection scope. The agent never opens the hangar on its own.

ADR-0.0.74 Decision item #5: gz mx exit. The hard gate: re-run every guard
at full strength (re-emit levels) against the full inspection scope captured
at enter — green-or-grounded, hard refuse on any red (no --force; you cannot
narrow your way out).
"""

import os
import subprocess
import sys
import uuid
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import NoReturn

from rich.markup import escape

from gzkit import lock_manager

# The mx door CONSUMES the SHARED airlock primitive extracted by OBPI-02/03 — it
# imports the functions DIRECTLY from the enter/exit submodules and CALLS them,
# never forking a private variant (ADR-0.33.0 § Decision; BI-3; Negative #3).
from gzkit.airlock.enter import airlock_enter, build_refusal
from gzkit.airlock.exit import airlock_exit
from gzkit.airlock.model import Decision
from gzkit.attestor import OperatorActRefusal, operator_mark
from gzkit.commands.common import console, get_project_root
from gzkit.executables import resolve_executable
from gzkit.ledger import Ledger, LedgerEvent
from gzkit.lock_manager import LockData
from gzkit.models.catalog import CheckSpecification, ContractSpecification, load_catalog
from gzkit.mx import hardening, lease, log, marker
from gzkit.mx.contract import contract_pin_for
from gzkit.mx.entries import EntryError
from gzkit.mx.git_commits import CommitsUnreadableError
from gzkit.mx.marker import Marker
from gzkit.mx.rts import closed_rts_ids, rts_session, session_rts


def _release_session_lock(project_root: Path) -> bool:
    """Delete the MX session lock. Returns True when one was present (GHI #848).

    The marker has a symmetric pair — written on enter, unlinked on exit. The
    lock had only the acquire half, so a cleanly-closed hangar left a lock that
    :func:`gzkit.lock_manager.write_lock` (exclusive-creation, TTL-blind)
    refused forever. Idempotent: exit must not fail because the lock is already
    gone.

    Returns:
        True when a lock was present and deleted, otherwise False.

    """
    return lock_manager.delete_lock(project_root, marker.SESSION_LOCK_KEY)


def _clear_expired_session_lock(project_root: Path) -> bool:
    """Clear an EXPIRED MX session lock before claiming. Returns True if cleared.

    The crash path, which releasing on exit cannot reach: if the process dies
    between enter and exit, no exit runs and the orphan blocks every future
    entry regardless of age. A live lock is never cleared — that exclusion is
    the property the lock exists to provide.

    Returns:
        True when an expired lock was deleted; False when no lock exists or it is still live.

    """
    existing = lock_manager.read_lock(project_root, marker.SESSION_LOCK_KEY)
    if existing is None or not existing.is_expired:
        return False
    return lock_manager.delete_lock(project_root, marker.SESSION_LOCK_KEY)


def _entry_refusal_message(existing: LockData | None) -> str:
    """Render why entry was refused, distinguishing a live claim from an orphan.

    The prior message said "another session is opening" unconditionally, which
    is false when the previous session closed cleanly and left an orphan — and
    it sent the reader hunting a concurrency problem that did not exist.

    Returns:
        The refusal message for an unreadable lock, an expired orphan, or a live claim.

    """
    if existing is None:
        return (
            "an mx-session lock exists but could not be read. Inspect "
            "`.gzkit/locks/obpi/mx-session.lock.json`."
        )
    if existing.is_expired:
        return (
            f"the mx-session lock is EXPIRED (held by {existing.agent}, claimed "
            f"{existing.claimed_at}). No session is running; this is an orphan. "
            f"Release it with `uv run gz obpi lock release {marker.SESSION_LOCK_KEY} --force "
            f'--abandon reaping:"<why>"` and retry. Both flags are required: the '
            "lock is held by a different agent id, and token-block discipline "
            "fail-closes any release without an exchange record."
        )
    return (
        f"another session holds the mx-session lock (agent {existing.agent}, "
        f"claimed {existing.claimed_at}). Wait for it to exit."
    )


# Session-lock TTL tracks the canonical OBPI lock TTL via the shared constant (the
# marker is the real session truth, not the lock; the lock serializes concurrent
# entry only). Sharing the constant keeps the two from drifting apart (GHI #604).
_DEFAULT_TTL_MINUTES = lock_manager.DEFAULT_LOCK_TTL_MINUTES

# Ledger path relative to project root (parallel to marker.py's _LEDGER_RELPATH).
_LEDGER_RELPATH = (".gzkit", "ledger.jsonl")

# ADR/OBPI artifact tree, relative to project root — the mx airlock reads a
# DECLARED artifact for its seam-map bodies (§ Allowed Paths). Brief-less DECLARE
# (no resolvable scope) is the attested deferred calibration frontier (ADR-0.33.0).
_ADR_RELPATH = ("docs", "design", "adr")


def _resolve_mx_airlock_brief(
    inspection_scope: list[str], project_root: Path
) -> tuple[str, Path] | None:
    """Resolve the first inspection-scope id naming an on-disk ADR/OBPI artifact.

    The mx session has no OBPI brief of its own; the airlock reads its seam-map
    bodies from a DECLARED artifact. When a ``--scope`` id names a brief-bearing
    artifact on disk, that artifact is the airlock's DECLARE input (mirroring the
    pipeline door, which hands the primitive the real OBPI brief). When no scope
    resolves — the brief-less DECLARE case — this returns ``None`` and the mx
    airlock diagnostic is skipped: brief-less DECLARE is the attested deferred
    calibration frontier (parent ADR § Consequences), not this increment.

    Returns:
        ``(scope_id, brief_path)`` for the first scope id with a matching artifact, or None when the
        ADR root is absent or nothing matches.

    """
    adr_root = project_root.joinpath(*_ADR_RELPATH)
    if not adr_root.is_dir():
        return None
    for scope in inspection_scope:
        token = scope.strip()
        if not token:
            continue
        matches = sorted(adr_root.glob(f"**/{token}*.md"))
        if matches:
            return token, matches[0]
    return None


def _run_mx_airlock_in_diagnostic(
    inspection_scope: list[str],
    project_root: Path,
    *,
    reach_fn: Callable[[str], list[str] | None] | None = None,
) -> None:
    """Reach airlock-IN at the mx-enter seam (ADR-0.33.0, DIAGNOSTIC-ONLY).

    Mirrors the pipeline door's Stage-1 diagnostic but CALLS the SHARED primitive
    (``gzkit.airlock.enter.airlock_enter``) directly — ``pipeline_runtime`` is out
    of scope for the mx door. Books the ``airlock_in`` L2 encounter; a NO-GO is
    surfaced as a diagnostic refusal rather than a block — a STAGED posture per
    parent ADR § Calibration frontier, not the declared end state (§ BI-4 blocks
    on an un-accounted seam). § Negative #5 governs refusal legibility, not
    whether a refusal blocks.
    Real-entry reach is the deferred calibration frontier, so production passes an
    empty reach (the wiring is proven, the meaningful seam-map deferred); tests
    inject a reach to exercise the NO-GO path.
    """
    resolved = _resolve_mx_airlock_brief(inspection_scope, project_root)
    if resolved is None:
        console.print(
            "[yellow]airlock-IN (diagnostic):[/yellow] deferred — no brief-bearing "
            "scope to account (brief-less DECLARE frontier)."
        )
        return
    target, brief_path = resolved
    reach = reach_fn if reach_fn is not None else (lambda _node: [])
    ledger = Ledger(project_root.joinpath(*_LEDGER_RELPATH))
    preflight = airlock_enter(target, brief_path, reach_fn=reach, ledger=ledger)
    if preflight.decision is not Decision.PROCEED:
        console.print(
            f"[yellow]airlock-IN (diagnostic):[/yellow] {build_refusal(preflight.seam_map, target)}"
        )


def _run_mx_airlock_out_diagnostic(
    inspection_scope: list[str],
    project_root: Path,
    *,
    reach_fn: Callable[[str], list[str] | None] | None = None,
) -> None:
    """Reach airlock-OUT at the mx-exit seam (ADR-0.33.0, DIAGNOSTIC-ONLY, co-equal).

    ADDITIVE to ``mx exit``'s hard guard-gate (never a replacement): the caller
    fires this only after the guards pass, before ``mx_session_closed``. Books the
    ``airlock_out`` L2 encounter and surfaces drift findings as warnings; never
    blocks the close. Real-entry reach is the deferred frontier (empty in production).
    """
    resolved = _resolve_mx_airlock_brief(inspection_scope, project_root)
    if resolved is None:
        console.print(
            "[yellow]airlock-OUT (diagnostic):[/yellow] deferred — no brief-bearing "
            "scope to account (brief-less DECLARE frontier)."
        )
        return
    target, brief_path = resolved
    reach = reach_fn if reach_fn is not None else (lambda _node: [])
    ledger = Ledger(project_root.joinpath(*_LEDGER_RELPATH))
    report = airlock_exit(target, brief_path, reach_fn=reach, ledger=ledger)
    for finding in report.findings:
        console.print(
            f"[yellow]airlock-OUT (diagnostic):[/yellow] {finding.kind.value}: "
            f"{finding.edge.target} -> {finding.recommendation}"
        )


def _mx_session_opened_event(
    session_id: str,
    reason: str,
    attestor: str,
    inspection_scope: list[str],
    mode: str = "mx",
    *,
    contract: str = "",
    contract_pin: dict[str, str] | None = None,
    rts: str = "",
) -> LedgerEvent:
    """Build the mx_session_opened ledger event (the enter anchor).

    Typed by :class:`gzkit.events.MxSessionOpenedEvent` at parse time. Under safe mode
    ``contract_pin`` carries the contract's hash and its suspended and exit bodies, so
    the ledger records what was switched off at entry (operator ruling 2026-10-18).

    Returns:
        The ``mx_session_opened`` :class:`LedgerEvent`.

    """
    return LedgerEvent(
        event="mx_session_opened",
        id=session_id,
        extra={
            "session_id": session_id,
            "reason": reason,
            "attestor": attestor,
            "inspection_scope": list(inspection_scope),
            "mode": mode,
            "contract": contract,
            **(contract_pin or {}),
            "rts": rts,
        },
    )


def _resolve_contract(root: Path, mode: str, contract: str | None) -> str:
    """Return the contract path safe mode records, or exit 1 with the reason.

    Safe mode (GHI #1244) is entered under a contract that says what it suspends and
    what still binds; the hangar carries none. The path is project-relative and must
    name a readable file, so the banner every turn points at something real.

    Returns:
        The project-relative contract path, or an empty string in mx mode; invalid input exits 1
        instead.

    """
    if mode == "mx":
        if contract not in {None, ""}:
            console.print(
                "[red]ERROR:[/red] --contract belongs to --level drydock; the hangar carries no "
                "contract."
            )
            sys.exit(1)
        return ""
    text = (contract or "").strip()
    if not text:
        console.print(
            "[red]ERROR:[/red] --level drydock requires --contract <path>: the contract names what "
            "safe mode suspends and what still binds (GHI #1244)."
        )
        sys.exit(1)
    relative = Path(text)
    target = relative if relative.is_absolute() else root / relative
    if not target.is_file():
        console.print(f"[red]ERROR:[/red] --contract {contract} is not a readable file.")
        sys.exit(1)
    try:
        return target.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        console.print(f"[red]ERROR:[/red] --contract {contract} is outside the project.")
        sys.exit(1)


_RTS_CITE = "(W32; contract § Rulings of 2026-12-10, act 4 decisions 4 and 6; GHI #1303)"
_RTS_RULING = f"every opening of the flag has a return to service package {_RTS_CITE}"


def _refuse_entry(message: str, code: int) -> NoReturn:
    console.print("[red]ERROR:[/red]", escape(message))
    sys.exit(code)


def _resolve_rts(root: Path, mode: str, rts: str, contract: str | None) -> tuple[str, str | None]:
    """Return the RTS an opening cites and the contract it opens under, or exit with the reason.

    The package must be in the store, not closed and backing no opening (W32). Ruling 6
    (A): the drydock opens under an incident's package and reads its contract from the
    record, a disagreeing ``--contract`` refused; the hangar opens under a check level's.

    Returns:
        The RTS id, and the contract to open under: the record's under the drydock, the
        call's (refused by ``_resolve_contract``) under the hangar.

    """
    if not rts.strip():
        _refuse_entry(
            f"gz mx enter requires --rts <RTS-id>: {_RTS_RULING}. Write one with "
            "`uv run gz mx rts new --slug <slug> --why <text> (--contract <path> | --check C|D)`.",
            1,
        )
    held = load_catalog(root).rts_named(rts.strip())
    if held is None:
        _refuse_entry(
            f"--rts {rts} is not in data/catalog/return_to_service.json; {_RTS_RULING}. "
            "Write it with `uv run gz mx rts new`.",
            1,
        )
    ledger = Ledger(root.joinpath(*_LEDGER_RELPATH))
    if held.id in closed_rts_ids(ledger):
        _refuse_entry(f"{held.id} has closed and opens nothing; {_RTS_RULING}.", 3)
    if (backed := rts_session(ledger, held.id)) is not None:
        _refuse_entry(f"{held.id} already backs session {backed}; {_RTS_RULING}.", 3)
    spec = held.specification
    if mode == "safe":
        if not isinstance(spec, ContractSpecification):
            _refuse_entry(
                f"{held.id} names check level {spec.check}, not a contract; the drydock opens "
                f"under an incident's package, its contract the specification {_RTS_CITE}.",
                3,
            )
        given = (contract or "").strip()
        if given and _relative(root, given) != _relative(root, spec.contract):
            _refuse_entry(
                f"--contract {given} is not {held.id}'s contract, {spec.contract}; the drydock "
                f"reads its contract from the package {_RTS_CITE}.",
                3,
            )
        return held.id, spec.contract
    if not isinstance(spec, CheckSpecification):
        _refuse_entry(
            f"{held.id} names a contract; an incident's package opens the drydock, "
            f"`--level drydock` {_RTS_CITE}.",
            3,
        )
    return held.id, contract


def _relative(root: Path, path: str) -> str:
    target = Path(path) if Path(path).is_absolute() else root / path
    return target.resolve().as_posix()


def mx_enter_cmd(
    reason: str,
    attestor: str,
    inspection_scope: list[str],
    project_root: Path | None = None,
    *,
    mode: str = "mx",
    contract: str | None = None,
    rts: str,
    _airlock_reach: Callable[[str], list[str] | None] | None = None,
) -> None:
    """Open the MX maintenance hangar, or safe mode with ``mode="safe"``.

    Sets the marker file, writes one ``mx_session_opened`` ledger event, and
    captures the inspection scope.  The operator (``attestor``) is required;
    an agent cannot open the hangar autonomously.  Empty or whitespace-only
    ``reason`` or ``attestor`` fails closed with exit 1. Safe mode, the
    toggle (GHI #1244), requires a readable ``contract``; the hangar refuses a
    contract. ``mode`` carries the commanded level in the ledger's own words. ``rts`` is
    the return to service package the opening serves, required (W32, GHI #1303): the
    drydock reads its contract from it, and the hangar needs a check level's.
    """
    if not reason.strip():
        console.print("[red]ERROR:[/red] --reason cannot be empty.")
        sys.exit(1)
    if not attestor.strip():
        console.print(
            "[red]ERROR:[/red] --attestor cannot be empty. "
            "MX cannot be opened autonomously — an operator attestor is required."
        )
        sys.exit(1)

    root = project_root if project_root is not None else get_project_root()
    if mode not in ("mx", "safe"):
        console.print(f"[red]ERROR:[/red] --mode must be mx or safe, not {mode!r}.")
        sys.exit(1)
    if mode == "mx" and contract not in {None, ""}:
        _resolve_contract(root, mode, contract)
    rts_id, contract = _resolve_rts(root, mode, rts, contract)
    contract_path = _resolve_contract(root, mode, contract)

    if marker.is_active(root):
        console.print("[red]ERROR:[/red] MX mode is already active.")
        sys.exit(1)

    # Acquire the session on the lock_manager token rail to serialize concurrent entry.
    # The MX session mints its own id, never a harness session's, which each /clear
    # replaces, and that id holds the lease (RP-12 rulings 3 and 149).
    session_id = str(uuid.uuid4())
    lock = LockData(
        obpi_id=marker.SESSION_LOCK_KEY,
        agent=session_id,
        pid=os.getpid(),
        session_id=session_id,
        claimed_at=datetime.now(UTC).isoformat(),
        branch=lock_manager.current_branch(),
        ttl_minutes=_DEFAULT_TTL_MINUTES,
    )
    # An orphan from a crashed session blocks entry forever otherwise: write_lock
    # is exclusive-creation and never consults TTL (GHI #848).
    _clear_expired_session_lock(root)
    try:
        lock_manager.write_lock(root, lock)
    except FileExistsError:
        console.print(
            f"[red]ERROR:[/red] MX entry refused — {
                _entry_refusal_message(lock_manager.read_lock(root, marker.SESSION_LOCK_KEY))
            }"
        )
        sys.exit(1)

    # airlock-IN fires BEFORE the hangar marker write (ADR-0.33.0; BI-2): the gate
    # crosses on EVERY entry regardless of --reason. DIAGNOSTIC-ONLY — a NO-GO logs
    # a refusal, it never blocks the marker (real-entry accounting is deferred).
    _run_mx_airlock_in_diagnostic(inspection_scope, root, reach_fn=_airlock_reach)

    # Write the marker (sets MX==TRUE).
    now = datetime.now(UTC).isoformat()
    m = Marker(
        session_id=session_id,
        opened_at=now,
        reason=reason.strip(),
        attestor=attestor.strip(),
        inspection_scope=list(inspection_scope),
        level=marker.LEVEL_OF_MODE[mode],
        contract=contract_path,
        rts=rts_id,
    )
    marker.write(m, root)

    # Write the mx_session_opened ledger event (binds the marker anti-contrivance).
    ledger = Ledger(root.joinpath(*_LEDGER_RELPATH))
    ledger.append(
        _mx_session_opened_event(
            session_id,
            reason.strip(),
            attestor.strip(),
            inspection_scope,
            mode,
            contract=contract_path,
            contract_pin=contract_pin_for(root / contract_path) if contract_path else None,
            rts=rts_id,
        )
    )

    label = "Safe mode opened" if mode == "safe" else "MX session opened"
    console.print(
        f"[green]{label}.[/green] session_id={session_id}, attestor={attestor.strip()}"
        + (f", contract={contract_path}" if contract_path else "")
        + f", rts={rts_id}"
    )


def _mx_session_closed_event(
    session_id: str, attestor: str, operator_text: str, rts: str = ""
) -> LedgerEvent:
    """Build the mx_session_closed ledger event (the exit anchor), return to service.

    Typed by :class:`gzkit.events.MxSessionClosedEvent` at parse time; the operator's
    words are recorded on it (RP-12 ruling 224), and the return to service package it
    closes, its closing event (act 4 decision 5).

    Returns:
        The ``mx_session_closed`` :class:`LedgerEvent`.

    """
    return LedgerEvent(
        event="mx_session_closed",
        id=session_id,
        extra={
            "session_id": session_id,
            "attestor": attestor,
            "operator_text": operator_text,
            "rts": rts,
        },
    )


def _default_run_guards(project_root: Path) -> int:
    """Run gz check at full strength (the held marker is ``exiting`` — nothing demotes)."""
    result = subprocess.run([resolve_executable("uv"), "run", "gz", "check"], cwd=project_root)  # noqa: S603 — uv run gz check, a fixed argv; executable resolved
    return result.returncode


def _refuse_exit_call(attestor: str, operator_text: str, *, called_by_subagent: bool) -> None:
    """Refuse an exit that is not the operator's act, before anything is read (RP-12 224).

    The shared operator's mark (`gzkit.attestor.operator_mark`): a call stamped as a
    subagent's exits 3, as ``gz wp close`` refuses one (ruling 77); a blank attestor or
    blank words exit 1. Nothing is read or written.
    """
    mark = operator_mark(
        "Return to service, `gz mx exit`,",
        attestor,
        operator_text,
        stamped=called_by_subagent,
        recovery=(
            "Run it again through the gz-mx skill: `uv run gz mx exit --attestor g0 "
            "--operator-text <the operator's words>`."
        ),
    )
    if isinstance(mark, OperatorActRefusal):
        console.print("[red]ERROR:[/red]", escape(mark.message))
        sys.exit(3 if mark.stamped else 1)


def mx_exit_cmd(
    attestor: str,
    project_root: Path | None = None,
    _run_guards: Callable[[Path], int] | None = None,
    *,
    operator_text: str,
    called_by_subagent: bool = False,
    _airlock_reach: Callable[[str], list[str] | None] | None = None,
) -> None:
    """Hard gate: re-run every guard at full strength; write mx_session_closed on all-green.

    Return to service, the operator's act (RP-12 rulings 32 and 224): it takes the
    attestor and the operator's words verbatim, failing closed when either is blank, and
    refuses a call the dispatch stamp marks as a subagent's at exit 3 before anything
    is read or written, as ``gz wp close`` does (ruling 77). The words are recorded on
    ``mx_session_closed``.

    Holds the marker through the re-run, marked ``exiting``, so checkpoint.resolve()
    demotes nothing and every guard emits at real severity, while the marker stays
    on disk and the open session is never a dangling state — as ``gz obpi complete``
    holds its lock through its checks (GHI #1257). Puts the marker back, not exiting,
    and exits 3 if any guard is red. On all-green, writes the mx_session_closed
    ledger event, then removes the marker.

    """
    _refuse_exit_call(attestor, operator_text, called_by_subagent=called_by_subagent)

    root = project_root if project_root is not None else get_project_root()

    if not marker.is_active(root):
        console.print("[red]ERROR:[/red] No active MX session. Use 'gz mx enter' first.")
        sys.exit(1)

    m = marker.read(root)
    if m is None:
        console.print("[red]ERROR:[/red] Marker file unreadable. Recover with `gz mx repair`.")
        sys.exit(1)

    runner = _run_guards if _run_guards is not None else _default_run_guards

    # Hold the marker, marked exiting, so checkpoint.resolve() demotes nothing
    # (guards emit at their real severity) and the session stays bound to it.
    marker_file = marker.marker_path(root)
    unheld = m.model_copy(update={"exiting": False})
    marker.write(m.model_copy(update={"exiting": True}), root)

    # Whatever ends the run before the close is booked, the hold ends with it, so no
    # interrupt or failure leaves the marker exiting (GHI #1273).
    closed = False
    closes = ""
    try:
        if runner(root) != 0:
            console.print("[red]Guards reported failures. MX session remains open.[/red]")
            sys.exit(3)

        # All-green — assemble the complete-by-construction MX log and render it for
        # operator review BEFORE the close signature is taken (REQ-06-03). The log is
        # derived from the ledger events + commits in the enter→exit window, so it
        # cannot be hand-narrated or forgotten. It is the maintenance record's view, and a
        # record or a git it cannot read takes no signature (RP-12 rulings 166, 190, 193).
        # Its text is performers' and commit authors', so it prints as written: no markup,
        # emoji codes, highlighting or rewrapping.
        try:
            rendered = log.assemble_and_render(root, m.session_id)
        except (EntryError, CommitsUnreadableError, log.LedgerUnreadableError) as exc:
            if isinstance(exc, EntryError):
                what = "maintenance record"
            elif isinstance(exc, log.LedgerUnreadableError):
                what = "ledger"
            else:
                what = "window's commits"
            console.print("[red]ERROR:[/red]", escape(str(exc)))
            console.print(f"[red]The {what} cannot be read. MX session remains open.[/red]")
            sys.exit(3)
        console.print(rendered, markup=False, emoji=False, highlight=False, soft_wrap=True)

        # airlock-OUT fires (co-equal exit membrane, ADR-0.33.0) — ADDITIVE to the hard
        # guard-gate above, never a replacement: it runs only after the guards pass,
        # before the close signature. DIAGNOSTIC-ONLY (real-entry accounting deferred).
        _run_mx_airlock_out_diagnostic(m.inspection_scope, root, reach_fn=_airlock_reach)

        # Signature: write mx_session_closed, then clear the marker. The close event
        # lands first, so no window shows an open session with no marker (BI#4).
        ledger = Ledger(root.joinpath(*_LEDGER_RELPATH))
        closes = session_rts(ledger, m.session_id) or ""
        ledger.append(
            _mx_session_closed_event(m.session_id, attestor.strip(), operator_text.strip(), closes)
        )
        closed = True
    finally:
        if not closed:
            marker.write(unheld, root)

    marker_file.unlink(missing_ok=True)

    # Release the lock the matching enter claimed. Without this the hangar is
    # single-use per repository: write_lock refuses on the orphan forever
    # (GHI #848).
    _release_session_lock(root)

    label = "Safe mode closed" if m.level == "drydock" else "MX session closed"
    console.print(
        f"[green]{label}.[/green] session_id={m.session_id}, attestor={attestor.strip()}"
        + (f", closes {closes}" if closes else "")
    )


def _now() -> datetime:
    """Return the current UTC time (a seam the renewal tests move forward)."""
    return datetime.now(UTC)


def _marker_from_session(root: Path, session_id: str) -> Marker:
    """Rebuild the marker the session's ``mx_session_opened`` event binds.

    Returns:
        The marker as ``gz mx enter`` wrote it, its ``opened_at`` the event's ``ts``.

    """
    ledger = Ledger(root.joinpath(*_LEDGER_RELPATH))
    opened = [
        event
        for event in ledger.query(event_type="mx_session_opened")
        if event.extra.get("session_id") == session_id
    ][-1]
    return Marker(
        session_id=session_id,
        opened_at=opened.ts,
        reason=str(opened.extra.get("reason", "")),
        attestor=str(opened.extra.get("attestor", "")),
        inspection_scope=list(opened.extra.get("inspection_scope", [])),
        level=marker.LEVEL_OF_MODE.get(str(opened.extra.get("mode")), "hangar"),
        contract=str(opened.extra.get("contract", "")),
        rts=session_rts(ledger, session_id) or "",
    )


def mx_repair_cmd(attestor: str, project_root: Path | None = None) -> None:
    """Repair the marker: the recovery the condition's announcement names (GHI #1273).

    Operator ruling 2026-10-31, "b". A marker unreadable, missing or naming the wrong
    session is rewritten from the one session the ledger keeps open; a marker no
    session backs is removed; a healthy marker is left alone. Rewriting lowers
    protection again, so it takes the operator's attestor. Two open sessions refuse
    rather than guess. Refuses with exit 1 on an empty attestor.
    """
    if not attestor.strip():
        console.print(
            "[red]ERROR:[/red] --attestor cannot be empty. Only the operator repairs the marker."
        )
        sys.exit(1)

    root = project_root if project_root is not None else get_project_root()
    cause = marker.condition(root).cause
    sessions = sorted(hardening.open_sessions(root))
    if cause == "on" or (cause == "absent" and not sessions):
        console.print(f"[green]Nothing to repair.[/green] The marker reads {cause}.")
        return
    if len(sessions) > 1:
        console.print(
            f"[red]ERROR:[/red] {len(sessions)} sessions are open in the ledger "
            f"({', '.join(sessions)}); the repair will not choose between them."
        )
        sys.exit(1)

    session_id = sessions[0] if sessions else ""
    if session_id:
        marker.write(_marker_from_session(root, session_id), root)
    else:
        marker.marker_path(root).unlink()
    action = "rewritten" if session_id else "removed"
    Ledger(root.joinpath(*_LEDGER_RELPATH)).append(
        LedgerEvent(
            event="mx_marker_repaired",
            id=session_id or marker.SESSION_LOCK_KEY,
            extra={
                "session_id": session_id,
                "attestor": attestor.strip(),
                "cause": cause,
                "action": action,
            },
        )
    )
    console.print(f"[green]Marker {action}.[/green] It read {cause}; attestor={attestor.strip()}.")


def mx_renew_cmd(attestor: str, project_root: Path | None = None) -> None:
    """Renew the open MX session's lease without leaving the hangar (GHI #1261).

    Lease-only, by operator ruling (2026-10-20, "Make renewal lease-only, as the
    10-18 ruling already implies."): the ``mx-session`` lock is claimed afresh for
    the same session and one ``mx_session_lease_renewed`` event is booked. No guard
    runs, the marker is untouched, and advisory debt keeps aging from the contract's
    first open (GHI #1258). ``gz mx exit`` stays the only full-strength gate.
    Refuses with exit 1 on an empty attestor or when no ledger-bound session is open.
    """
    if not attestor.strip():
        console.print(
            "[red]ERROR:[/red] --attestor cannot be empty. Only the operator renews the lease."
        )
        sys.exit(1)

    root = project_root if project_root is not None else get_project_root()
    held = marker.read(root)
    if held is None or not marker.is_valid(root):
        console.print(
            "[red]ERROR:[/red] no open MX session to renew. "
            "Open one with `gz mx enter` through the gz-mx skill."
        )
        sys.exit(1)

    renewed_at = _now()
    # A lease that ran out mid-session is booked expired before the new one starts,
    # once, as the session orientation books it at boot, and announced (GHI #1257, #1261).
    if lapsed := lease.book_lease_expiries(root, now=renewed_at):
        console.print(
            f"[yellow]Lease expiry booked.[/yellow] The lease of session {', '.join(lapsed)} "
            "ran out before this renewal; its expiry is booked once, never an eviction."
        )
    lock_manager.delete_lock(root, marker.SESSION_LOCK_KEY)
    lock_manager.write_lock(
        root,
        LockData(
            obpi_id=marker.SESSION_LOCK_KEY,
            # The MX session holds the lease, whichever harness session renews it (3, 149).
            agent=held.session_id,
            pid=os.getpid(),
            session_id=held.session_id,
            claimed_at=renewed_at.isoformat(),
            branch=lock_manager.current_branch(),
            ttl_minutes=_DEFAULT_TTL_MINUTES,
        ),
    )
    Ledger(root.joinpath(*_LEDGER_RELPATH)).append(
        LedgerEvent(
            event="mx_session_lease_renewed",
            id=held.session_id,
            extra={
                "session_id": held.session_id,
                "attestor": attestor.strip(),
                "renewed_at": renewed_at.isoformat(),
                "lease_minutes": _DEFAULT_TTL_MINUTES,
            },
        )
    )
    console.print(
        f"[green]Lease renewed.[/green] session_id={held.session_id}, "
        f"lease={_DEFAULT_TTL_MINUTES // 60}h, attestor={attestor.strip()}. "
        "No guards were run; `gz mx exit` remains the full-strength gate."
    )
