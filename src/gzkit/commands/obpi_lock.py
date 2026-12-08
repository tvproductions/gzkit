"""OBPI lock management CLI commands.

Thin orchestration layer over ``lock_manager`` I/O functions and ledger
event emission.  Each command validates inputs, calls the data layer,
appends a ledger event, and formats output.
"""

import json
import sys
from pathlib import Path

from rich.markup import escape

from gzkit.commands.common import console, ensure_initialized, get_project_root
from gzkit.core.id_resolver import ancestor_id
from gzkit.core.models import IdKind
from gzkit.exchange_records import (
    ABANDON_CATEGORIES,
    AbandonSpec,
    InvalidAbandonSpec,
    find_exchange_for_release,
    parse_abandon_spec,
    write_degenerate_exchange,
)
from gzkit.executables import resolve_executable
from gzkit.ledger import Ledger, slug_id_for
from gzkit.ledger_events import obpi_lock_claimed_event, obpi_lock_released_event
from gzkit.lock_manager import (
    LockData,
    current_branch,
    delete_lock,
    list_locks,
    read_lock,
    reap_expired_locks,
    resolve_agent,
    resolve_session_id,
    write_lock,
)
from gzkit.obpi_dispatch_channel import project_identity_context
from gzkit.pipeline_markers import find_obpi_brief


def _slug_obpi_id(project_root: Path, adrs: str, obpi_id: str) -> str:
    """Key the lock file and its ledger events by the brief's slug id (GHI #1118).

    A lock keyed by the bare id typed let a second agent claim the same brief
    under its slug, and booked events the ledger did not resolve to the OBPI.

    Returns:
        The brief's slug id, or ``obpi_id`` unchanged when no brief is found.

    """
    brief = find_obpi_brief(project_root / adrs, obpi_id)
    return slug_id_for(obpi_id, brief.stem) if brief is not None else obpi_id


def obpi_lock_claim_cmd(
    obpi_id: str,
    ttl_minutes: int,
    as_json: bool,
    agent: str | None = None,
) -> None:
    """Claim an OBPI work lock with ledger accounting."""
    config = ensure_initialized()
    project_root = get_project_root()
    obpi_id = _slug_obpi_id(project_root, config.paths.adrs, obpi_id)

    resolved_agent = resolve_agent(agent)
    existing = read_lock(project_root, obpi_id)

    # An expired lock is still held: expiry is booked and announced, never an
    # eviction (operator ruling 2026-10-18), so it refuses another agent's claim.
    if existing is not None and existing.agent != resolved_agent:
        if as_json:
            print(
                json.dumps(
                    {
                        "status": "conflict",
                        "holder": existing.model_dump(),
                        "expired": existing.is_expired,
                    }
                )
            )
        else:
            console.print(
                f"[red]CONFLICT:[/red] {obpi_id} locked by {existing.agent} "
                f"at {existing.claimed_at} (TTL {existing.ttl_minutes}m, "
                f"{existing.elapsed_minutes:.0f}m elapsed)"
            )
            if existing.is_expired:
                console.print(
                    "  The lease has expired; the lock stays held and expiry is booked, "
                    "never evicted. It is freed by its holder's completion, or by "
                    f"`gz obpi lock release {obpi_id} --force --abandon <category>:<reason>` "
                    "on the operator's word."
                )
        sys.exit(1)

    # Same-agent re-claim: delete first to make room for the exclusive-creation
    # write below.
    if existing is not None:
        delete_lock(project_root, obpi_id)

    import os  # noqa: PLC0415

    lock_data = LockData(
        obpi_id=obpi_id,
        agent=resolved_agent,
        pid=os.getpid(),
        session_id=resolve_session_id(),
        claimed_at=_now_iso(),
        branch=current_branch(),
        ttl_minutes=ttl_minutes,
    )
    try:
        write_lock(project_root, lock_data)
    except FileExistsError:
        # Race winner already wrote the lock between our read_lock check and
        # write_lock attempt. Re-read so we report the actual holder, not the
        # ghost from our earlier read.
        actual_holder = read_lock(project_root, obpi_id)
        holder_payload = (
            actual_holder.model_dump(exclude={"is_expired", "elapsed_minutes"})
            if actual_holder is not None
            else {"obpi_id": obpi_id}
        )
        if as_json:
            print(json.dumps({"status": "conflict", "holder": holder_payload, "race": True}))
        else:
            agent_name = actual_holder.agent if actual_holder is not None else "another agent"
            console.print(
                f"[red]CONFLICT:[/red] {obpi_id} race-locked by {agent_name} "
                "(exclusive-creation enforced; second writer rejected)"
            )
        sys.exit(1)

    ledger = Ledger(project_root / config.paths.ledger)
    ledger.append(
        obpi_lock_claimed_event(
            obpi_id=obpi_id,
            agent=resolved_agent,
            ttl_minutes=ttl_minutes,
            branch=lock_data.branch,
            session_id=lock_data.session_id,
        )
    )

    if as_json:
        print(
            json.dumps(
                {
                    "status": "claimed",
                    "lock": lock_data.model_dump(exclude={"is_expired", "elapsed_minutes"}),
                }
            )
        )
    else:
        console.print(
            f"[green]Claimed:[/green] {obpi_id} (agent={resolved_agent}, ttl={ttl_minutes}m)"
        )


def obpi_lock_release_cmd(
    obpi_id: str,
    as_json: bool,
    force: bool = False,
    agent: str | None = None,
    abandon: str | None = None,
) -> None:
    """Release an OBPI work lock with ownership validation.

    The ``abandon`` parameter accepts ``<category>:<reason>`` per token-block
    discipline (``.gzkit/rules/token-block-discipline.md`` § Sub-Invariant 1).
    When provided, a degenerate exchange record is written under
    ``.gzkit/locks/exchange/`` and the released event carries ``handoff_path``
    (the ledger key is frozen on the wire; GHI #763).

    Releasing without ``--abandon`` AND without a matching register entry is
    fail-closed (exit 3) per token-block discipline § Sub-Invariant 5: a token
    cannot be surrendered without a register entry.
    """
    config = ensure_initialized()
    project_root = get_project_root()
    obpi_id = _slug_obpi_id(project_root, config.paths.adrs, obpi_id)

    # Validate abandon spec early so we fail before deleting the lock.
    abandon_spec: AbandonSpec | None = None
    if abandon is not None:
        try:
            abandon_spec = parse_abandon_spec(abandon)
        except InvalidAbandonSpec as e:
            allowed = " | ".join(ABANDON_CATEGORIES)
            msg = f"INVALID --abandon: {e}\n  closed category enum: {allowed}"
            if as_json:
                print(json.dumps({"status": "invalid_abandon", "error": str(e)}))
            else:
                console.print(f"[red]{escape(msg)}[/red]")
            sys.exit(1)

    existing = read_lock(project_root, obpi_id)
    if existing is None:
        if as_json:
            print(json.dumps({"status": "not_found", "obpi_id": obpi_id}))
        else:
            console.print(f"[yellow]No lock found:[/yellow] {obpi_id}")
        return

    resolved_agent = resolve_agent(agent)
    if not force and existing.agent != resolved_agent:
        if as_json:
            print(
                json.dumps(
                    {
                        "status": "ownership_error",
                        "obpi_id": obpi_id,
                        "holder": existing.agent,
                        "requester": resolved_agent,
                    }
                )
            )
        else:
            console.print(
                f"[red]OWNERSHIP ERROR:[/red] {obpi_id} is held by {existing.agent}, "
                f"not {resolved_agent}. Use --force to override."
            )
        sys.exit(1)

    # Resolve handoff_path: either by writing a degenerate handoff (abandon
    # path) or by searching for an existing register entry that postdates the
    # lock claim (normal-release path). Absence of both is fail-closed (exit 3).
    handoff_path_str: str | None = None
    if abandon_spec is not None:
        adr_id = _adr_id_from_obpi(project_root, obpi_id)
        handoff_path = write_degenerate_exchange(
            project_root,
            obpi_id=obpi_id,
            adr_id=adr_id,
            agent=resolved_agent,
            spec=abandon_spec,
            last_claim_timestamp=existing.claimed_at,
            commit_sha=_current_commit_sha(),
            branch=existing.branch,
        )
        handoff_path_str = handoff_path.relative_to(project_root).as_posix()
    else:
        handoff_match = find_exchange_for_release(
            project_root,
            obpi_id=obpi_id,
            after_timestamp=existing.claimed_at,
        )
        if handoff_match is None:
            # Fail-closed (token-block discipline § Sub-Invariant 5): a token
            # cannot be surrendered without a register entry. Name BOTH recovery
            # surfaces — completion (which writes the exchange record mechanically)
            # and the explicit --abandon escape. It previously named the
            # `gz-session-handoff` skill, which authors a SESSION handoff and can
            # never produce a token register entry — the vocabulary collision
            # reaching all the way into the recovery prose (GHI #763).
            message = (
                f"FAIL-CLOSED: refusing to release {obpi_id} without an exchange "
                "record. Complete the OBPI with `gz obpi complete` (which writes "
                "the record and surrenders the lock mechanically), or surrender "
                "explicitly with `--abandon <category>:<reason>` "
                "(token-block discipline § Sub-Invariant 5)."
            )
            if as_json:
                print(json.dumps({"status": "fail_closed", "obpi_id": obpi_id, "error": message}))
            else:
                print(message, file=sys.stderr)
            sys.exit(3)
        handoff_path_str = handoff_match.relative_to(project_root).as_posix()

    delete_lock(project_root, obpi_id)

    ledger = Ledger(project_root / config.paths.ledger)
    ledger.append(
        obpi_lock_released_event(
            obpi_id=obpi_id,
            agent=resolved_agent,
            force=force,
            handoff_path=handoff_path_str,
        )
    )

    if as_json:
        payload: dict[str, object] = {
            "status": "released",
            "obpi_id": obpi_id,
            "handoff_path": handoff_path_str,
        }
        if abandon_spec is not None:
            payload["abandoned"] = True
            payload["category"] = abandon_spec.category
            payload["reason"] = abandon_spec.reason
        print(json.dumps(payload))
    else:
        console.print(f"[green]Released:[/green] {obpi_id}")


def obpi_lock_check_cmd(obpi_id: str, as_json: bool) -> None:
    """Check if an OBPI is locked.  Exit 0 if held, exit 1 if free."""
    config = ensure_initialized()
    project_root = get_project_root()
    obpi_id = _slug_obpi_id(project_root, config.paths.adrs, obpi_id)

    existing = read_lock(project_root, obpi_id)

    if existing is not None:
        if as_json:
            print(
                json.dumps(
                    {
                        "status": "held",
                        "expired": existing.is_expired,
                        "lock": existing.model_dump(exclude={"is_expired", "elapsed_minutes"}),
                        "elapsed_minutes": round(existing.elapsed_minutes, 1),
                        "remaining_minutes": round(
                            max(0, existing.ttl_minutes - existing.elapsed_minutes), 1
                        ),
                    }
                )
            )
        else:
            remaining = max(0, existing.ttl_minutes - existing.elapsed_minutes)
            lease = "  [yellow]lease expired[/yellow]" if existing.is_expired else ""
            console.print(
                f"[green]HELD:[/green] {obpi_id}  agent={existing.agent}  "
                f"elapsed={existing.elapsed_minutes:.0f}m  remaining={remaining:.0f}m{lease}"
            )
        return  # exit 0

    if as_json:
        print(json.dumps({"status": "free", "obpi_id": obpi_id}))
    else:
        console.print(f"[dim]FREE:[/dim] {obpi_id}")
    sys.exit(1)


def obpi_lock_list_cmd(adr_id: str | None, as_json: bool) -> None:
    """List held OBPI locks, an expired one marked and its expiry booked.

    An expired lock stays held (operator ruling 2026-10-18); only the orphan session
    lock is reaped.
    """
    config = ensure_initialized()
    project_root = get_project_root()

    ledger = Ledger(project_root / config.paths.ledger)
    reaped = reap_expired_locks(
        project_root,
        ledger=ledger,
        reaper_agent=resolve_agent(None),
    )
    active = list_locks(project_root, adr_filter=adr_id)

    if as_json:
        print(
            json.dumps(
                {
                    "locks": [
                        {
                            **lk.model_dump(exclude={"is_expired", "elapsed_minutes"}),
                            "expired": lk.is_expired,
                        }
                        for lk in active
                    ],
                    "reaped": [
                        lk.model_dump(exclude={"is_expired", "elapsed_minutes"}) for lk in reaped
                    ],
                    "count": len(active),
                }
            )
        )
    else:
        if reaped:
            for rp in reaped:
                console.print(f"  [dim]Reaped expired:[/dim] {rp.obpi_id} (agent={rp.agent})")
        if not active:
            console.print("[dim]No active locks.[/dim]")
            return
        for lk in active:
            state = "[yellow]LEASE EXPIRED[/yellow]" if lk.is_expired else "[green]ACTIVE[/green]"
            console.print(
                f"  {lk.obpi_id}  {state}  agent={lk.agent}  "
                f"elapsed={lk.elapsed_minutes:.0f}m  ttl={lk.ttl_minutes}m"
            )


# Keep lock_dir accessible for tests that need to set up lock directories.
__all__ = [
    "obpi_lock_check_cmd",
    "obpi_lock_claim_cmd",
    "obpi_lock_list_cmd",
    "obpi_lock_release_cmd",
]


def _now_iso() -> str:
    """Return current UTC time as ISO 8601 string."""
    from datetime import UTC, datetime  # noqa: PLC0415

    return datetime.now(UTC).isoformat()


def _adr_id_from_obpi(project_root: Path, obpi_id: str) -> str | None:
    """Read an OBPI's ADR through the identity seam, its stored parent first.

    Used by the degenerate-handoff writer so the handoff frontmatter carries the
    parent ADR ID without the caller needing to thread it through (RP-0002 task 4).
    Absence is recorded as absence: the stand-in ``ADR-unknown`` it once returned is
    an id the exchange record's validator refuses (GHI #709).

    Returns:
        The ADR's canonical id, or None when the OBPI names none.

    """
    return ancestor_id(obpi_id, IdKind.ADR, project_identity_context(project_root))


def _current_commit_sha() -> str:
    """Return the current HEAD commit SHA, or 'unknown' on failure."""
    import subprocess  # noqa: PLC0415

    try:
        result = subprocess.run(  # noqa: S603 — git with a fixed subcommand; executable resolved
            [resolve_executable("git"), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
        )
        return result.stdout.strip() if result.returncode == 0 else "unknown"
    except subprocess.SubprocessError, FileNotFoundError:
        return "unknown"
