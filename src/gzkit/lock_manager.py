"""Lock file I/O and TTL logic for OBPI work locks.

Provides the data layer for gz obpi lock commands. All functions take
``project_root: Path`` as input — no config or initialization required.
"""

import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Protocol

import yaml
from pydantic import BaseModel, ConfigDict, Field, computed_field

from gzkit.core.id_resolver import IdentityContext, IdResolutionError, ancestor_id, resolve
from gzkit.core.models import IdKind
from gzkit.exchange_records import exchange_dir
from gzkit.executables import resolve_executable
from gzkit.mx import marker as mx_marker
from gzkit.obpi_dispatch_channel import project_identity_context

if TYPE_CHECKING:
    from gzkit.ledger import LedgerEvent


# Canonical default lock TTL: 24 hours (token-block-discipline.md § Sub-Invariant 4).
# Single source of truth for the CLI claim default and the preflight expiry fallback, so
# the value cannot drift between sites (GHI #604).
DEFAULT_LOCK_TTL_MINUTES = 24 * 60

# The maintenance lease: one week (operator, 2026-12-29: "change the maintenance lease for
# like a week"). Single source of truth for the MX session lock, its expiry and its renewal.
MX_LEASE_MINUTES = 7 * 24 * 60


class _LedgerSink(Protocol):
    """Structural type for the reap event sink — anything with ``append``.

    The reaper only needs to append release events; it does not need the full
    ``gzkit.ledger.Ledger`` surface. Typing the parameter structurally keeps the
    data layer free of a *runtime* layering import on ``gzkit.ledger`` (the
    ``LedgerEvent`` annotation is resolved under ``TYPE_CHECKING`` only, which
    sidesteps the ledger/ledger_events load-order cycle) and lets tests pass a
    lightweight capturing double (dependency inversion). The real
    ``gzkit.ledger.Ledger`` satisfies this Protocol structurally.
    """

    def append(self, event: LedgerEvent) -> object: ...  # the reaper reads no result


def read_claim_time(claimed_at: str) -> datetime:
    """Read a lock's claim time; one that names no zone is read as UTC.

    Every writer stamps an offset, so a zoneless time is a hand edit. Reading it as
    UTC gives it an age, so the lock is judged and booked like any other and stays
    held where any other would (GHI #1205's class; expiry never evicts). A string that
    is no ISO time lets ``datetime.fromisoformat``'s ``ValueError`` propagate.

    Returns:
        A timezone-aware time.

    """
    claimed = datetime.fromisoformat(claimed_at)
    return claimed if claimed.tzinfo else claimed.replace(tzinfo=UTC)


class LockData(BaseModel):
    """Immutable representation of a single OBPI work lock."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    obpi_id: str = Field(..., description="OBPI identifier, e.g. OBPI-0.0.14-01")
    agent: str = Field(..., description="Agent identity string")
    pid: int = Field(..., description="Process ID of the locking process")
    session_id: str = Field(..., description="Session or process identifier")
    claimed_at: str = Field(..., description="ISO 8601 timestamp when lock was claimed")
    branch: str = Field(..., description="Git branch active at claim time")
    ttl_minutes: int = Field(..., description="Time-to-live in minutes")

    def elapsed_minutes_at(self, now: datetime) -> float:
        """Return minutes elapsed since ``claimed_at`` as measured at *now*.

        *now* must be timezone-aware; ``claimed_at`` is an offset-bearing ISO
        timestamp and subtracting a naive datetime from an aware one raises.

        This is the clock seam (GHI #865). ``gzkit.handoff_api._classify_staleness``
        already takes its clock as a parameter; these two did not, so a test
        needing a specific expiry state had to reach for a real timestamp. That
        produced a time bomb: a fixture pinned an absolute ``claimed_at`` against
        a finite TTL, passed for a day, then failed forever once the wall clock
        crossed expiry — in a change that touched no production code.

        Returns:
            Minutes, as a float, from ``claimed_at`` to *now*.

        """
        return (now - read_claim_time(self.claimed_at)).total_seconds() / 60

    def is_expired_at(self, now: datetime) -> bool:
        """Return True if the lock TTL has elapsed as measured at *now*.

        The comparison is ``>=``, so a lock is expired exactly at its TTL. The
        wall-clock property below delegates here rather than repeating the
        arithmetic — a seam that is a second implementation proves nothing about
        the behavior the runtime actually takes.

        Returns:
            True when the elapsed minutes at *now* reach or exceed the TTL; False otherwise.

        """
        return self.elapsed_minutes_at(now) >= self.ttl_minutes

    @computed_field
    @property
    def is_expired(self) -> bool:
        """Whether the lock TTL has elapsed, measured against the wall clock."""
        return self.is_expired_at(datetime.now(UTC))

    @computed_field
    @property
    def elapsed_minutes(self) -> float:
        """Minutes elapsed since claimed_at, measured against the wall clock."""
        return self.elapsed_minutes_at(datetime.now(UTC))


def resolve_agent(agent_override: str | None = None) -> str:
    """Resolve agent identity.

    If *agent_override* is provided it is returned as-is. Otherwise the
    running environment is inspected: ``CLAUDECODE`` env var (Claude Code
    exports this; ``CLAUDE_CODE`` is accepted too) → ``"claude-code[-<sid8>]"``,
    the session id read from ``CLAUDE_CODE_SESSION_ID``, else ``CLAUDE_SESSION_ID``;
    ``CODEX_SANDBOX`` env var → ``"codex"``, fallback → ``"unknown-<pid>"``.

    Returns:
        *agent_override* when given; else ``claude-code-<sid8>`` (or ``claude-code`` without a
        session id), ``codex``, or ``unknown-<pid>``.

    """
    if agent_override is not None:
        return agent_override
    claudecode = os.environ.get("CLAUDECODE")
    if claudecode not in {None, ""} or os.environ.get("CLAUDE_CODE") not in {None, ""}:
        sid = harness_session_id()
        return f"claude-code-{sid[:8]}" if sid is not None else "claude-code"
    if os.environ.get("CODEX_SANDBOX") not in {None, ""}:
        return "codex"
    return f"unknown-{os.getpid()}"


#: The harness's session variables, the first that is set winning.
_SESSION_VARIABLES = ("CLAUDE_CODE_SESSION_ID", "CLAUDE_SESSION_ID")


def harness_session_shell() -> str:
    """Return the shell expression that reads what :func:`harness_session_id` returns."""
    first, second = _SESSION_VARIABLES
    return f"${{{first}:-${second}}}"


def harness_session_id() -> str | None:
    """Return the agent harness's session id, or None when it exports none.

    Claude Code exports ``CLAUDE_CODE_SESSION_ID``; ``CLAUDE_SESSION_ID`` is the
    older name, read second. This is the one place gzkit reads either (GHI #484,
    GHI #1360): every hook and resolver calls it, so a renamed variable is
    corrected once. ``gz validate --harness-session-single-source`` holds that
    fence (GHI #1370).

    Returns:
        The first non-empty of the two variables, else ``None``.

    """
    return next(filter(None, map(os.environ.get, _SESSION_VARIABLES)), None)


def resolve_session_id() -> str:
    """Return the harness session id, or fall back to the PID."""
    return harness_session_id() or str(os.getpid())


def current_branch() -> str:
    """Return the current git branch name, or ``"unknown"`` on error."""
    try:
        result = subprocess.run(  # noqa: S603 — git with a fixed subcommand; executable resolved
            [resolve_executable("git"), "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
        )
        return result.stdout.strip() if result.returncode == 0 else "unknown"
    except subprocess.SubprocessError, FileNotFoundError:
        return "unknown"


def lock_dir(project_root: Path) -> Path:
    """Return the OBPI lock directory, creating it if it does not exist."""
    d = project_root / ".gzkit" / "locks" / "obpi"
    d.mkdir(parents=True, exist_ok=True)
    return d


def lock_path(project_root: Path, obpi_id: str) -> Path:
    """Return the lock file path for *obpi_id*."""
    return lock_dir(project_root) / f"{obpi_id}.lock.json"


def read_lock(project_root: Path, obpi_id: str) -> LockData | None:
    """Read and parse a lock file.

    Returns ``None`` if the file does not exist or contains invalid JSON.

    Returns:
        The parsed lock; None when the file is absent, unreadable, not valid JSON, or not a valid
        lock.

    """
    path = lock_path(project_root, obpi_id)
    if not path.is_file():
        return None
    try:
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw)
        return LockData(**data)
    except json.JSONDecodeError, OSError, TypeError, ValueError:
        return None


def write_lock(project_root: Path, lock: LockData) -> Path:
    """Serialize *lock* to disk via exclusive-creation and return the written path.

    Uses ``open(path, "x")`` so that the second concurrent attempt raises
    ``FileExistsError`` instead of silently overwriting an existing lock. This
    closes the check-then-write race the token-block doctrine
    (``.gzkit/rules/token-block-discipline.md``) names as the load-bearing
    exclusion property of the lock primitive.

    Computed fields (``is_expired``, ``elapsed_minutes``) are excluded from the
    stored payload.

    Returns:
        The path of the newly created lock file.

    """
    path = lock_path(project_root, lock.obpi_id)
    payload = lock.model_dump(exclude={"is_expired", "elapsed_minutes"})
    with path.open("x", encoding="utf-8") as f:
        f.write(json.dumps(payload, indent=2))
    return path


def delete_lock(project_root: Path, obpi_id: str) -> bool:
    """Delete the lock file for *obpi_id*.

    Returns ``True`` if the file existed and was removed, ``False`` if it was
    not found.

    Returns:
        True when the lock file existed and was removed; False when it was not found.

    """
    path = lock_path(project_root, obpi_id)
    if not path.is_file():
        return False
    path.unlink()
    return True


def list_locks(project_root: Path, adr_filter: str | None = None) -> list[LockData]:
    """Return all parseable locks, optionally filtered by ADR prefix.

    *adr_filter* is an ADR identifier, short (``"ADR-0.0.14"``) or full. A lock
    matches when its OBPI's ADR, read through the identity seam from stored
    fields first (RP-0002 task 4), is the ADR the filter names.

    Returns:
        Parseable locks in lock-file name order, only those whose parent ADR equals *adr_filter*
        when it is given; unparseable files are skipped.

    """
    d = lock_dir(project_root)
    locks: list[LockData] = []
    context = project_identity_context(project_root) if adr_filter is not None else None
    wanted = (
        _canonical_adr(adr_filter, context)
        if adr_filter is not None and context is not None
        else None
    )
    for lock_file in sorted(d.glob("*.lock.json")):
        try:
            raw = lock_file.read_text(encoding="utf-8")
            data = json.loads(raw)
            lock = LockData(**data)
        except json.JSONDecodeError, OSError, TypeError, ValueError, RecursionError:
            continue

        if context is not None and ancestor_id(lock.obpi_id, IdKind.ADR, context) != wanted:
            continue

        locks.append(lock)
    return locks


def _canonical_adr(adr_id: str, context: IdentityContext) -> str:
    """Read an ADR id to the id the ledger records it under, or keep it as given."""
    try:
        return resolve(adr_id, context).canonical_id
    except IdResolutionError:
        return adr_id


def _head_commit_sha() -> str:
    """Return the current HEAD commit SHA, or ``"unknown"`` on failure."""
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


def _write_reaping_exchange(project_root: Path, lock: LockData, reaper_agent: str) -> Path:
    """Write an ``abandoned_by_reaper`` exchange record under ``.gzkit/locks/exchange/``.

    The exchange record pairs a reaped lock surrender with a durable audit
    artifact (token-block discipline § Sub-Invariant 3). Frontmatter carries the
    reaping-specific fields (``abandoned: true``, ``category: reaping``,
    ``abandoned_by``, ``abandoned_at``, ``previous_agent``) plus the
    Sub-Invariant 2 minimum-information fields (``last_lock_event_timestamp``,
    ``last_commit_sha``). Returns the on-disk path written.

    Returns:
        The path of the register entry written.

    """
    handoff_dir = exchange_dir(project_root)
    handoff_dir.mkdir(parents=True, exist_ok=True)

    now = datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    timestamp_token = now.replace(":", "").replace("-", "")
    filename = f"{timestamp_token}-{lock.obpi_id}-reaped.md"
    path = handoff_dir / filename

    # The OBPI's ADR through the identity seam, stored fields first (RP-0002 task 4).
    # On failure record absence, never a stand-in: the previous fallback wrote the
    # OBPI id into `adr_id`, a value `_ADR_ID_RE` rejects outright, so the reaping
    # register entry this function exists to guarantee could not itself validate.
    # `adr_id` is optional (GHI #709), so absence is now representable.
    adr_id = ancestor_id(lock.obpi_id, IdKind.ADR, project_identity_context(project_root))
    frontmatter = {
        "mode": "CREATE",
        "adr_id": adr_id,
        "obpi_id": lock.obpi_id,
        "branch": lock.branch,
        "timestamp": now,
        "agent": reaper_agent,
        "abandoned": True,
        "category": "reaping",
        "abandoned_by": reaper_agent,
        "abandoned_at": now,
        "previous_agent": lock.agent,
        "last_lock_event_timestamp": lock.claimed_at,
        "last_commit_sha": _head_commit_sha(),
    }

    body = (
        "---\n"
        + yaml.safe_dump(frontmatter, sort_keys=False)
        + "---\n\n"
        + f"<!-- abandoned_by_reaper register entry for {lock.obpi_id} -->\n\n"
        + "## Current State Summary\n\n"
        + f"Lock for {lock.obpi_id} (held by `{lock.agent}`) reaped by "
        + f"`{reaper_agent}` after TTL ({lock.ttl_minutes}m) expired.\n\n"
        + "## Decisions Made\n\n"
        + f"- Forcible surrender: TTL exceeded; last claim at {lock.claimed_at}.\n"
    )

    path.write_text(body, encoding="utf-8")
    return path


def _lease_expiry_booked(ledger: _LedgerSink, lock: LockData) -> bool:
    """Whether this claim's expiry is already booked; a sink that cannot be read has not."""
    query = getattr(ledger, "query", None)
    if not callable(query):
        return False
    return any(
        event.id == lock.obpi_id and event.extra.get("claimed_at") == lock.claimed_at
        for event in query(event_type="obpi_lock_lease_expired")
    )


def reap_expired_locks(
    project_root: Path,
    *,
    ledger: _LedgerSink | None = None,
    reaper_agent: str | None = None,
) -> list[LockData]:
    """Book expired work locks; reap only the orphan session lock.

    Operator ruling 2026-10-18 ("at worst, we book a status at least expiry and
    notify", applied to the token block as to the hangar): an expired work lock is
    never evicted. It is booked once as ``obpi_lock_lease_expired`` (when *ledger* is
    given) and stays held; the holder's completion, or a release with an abandon
    category on the operator's word, frees it. The one lock still reaped is the
    ``mx-session`` lock with no open hangar behind it, the crash orphan (GHI #848),
    which no occupant holds. The return value lists the locks reaped.

    For every reaped lock the reaper writes an ``abandoned_by_reaper`` register
    entry BEFORE deleting the lock (token-block discipline § Sub-Invariant 3),
    then deletes the lock, then — only after a successful delete — emits the
    ``obpi_lock_released`` event. The ordering is the load-bearing invariant:

    - handoff write fails → lock NOT deleted, NO event, lock excluded from the
      returned list (fail-closed; the register entry is the precondition);
    - lock already gone / unlink fails → NO event for a release that did not
      happen, lock excluded from the returned list (no duplicate-event-on-retry,
      no crash on a concurrently-reaped lock).

    When *ledger* is provided, the event cites the written register entry's
    ``handoff_path``. When *ledger* is ``None`` the register entry is still
    written and the lock still reaped, but no event is emitted (no sink).

    Returns:
        The orphan session locks actually reaped (register entry written and lock deleted); expired
        work locks, which are only booked, never appear, so the list is usually empty.

    """
    # Lazy import: gzkit.ledger_events ↔ gzkit.ledger form a load-order cycle
    # (ledger_events imports LedgerEvent from ledger; ledger re-imports the event
    # constructors from ledger_events). Doing it at call time keeps lock_manager —
    # the config-free data layer — free of the ledger stack at module load. Load
    # gzkit.ledger FIRST: it defines LedgerEvent before its own ledger_events
    # import, so loading it fully resolves the pair and the constructor import
    # then succeeds even when reap is the first caller to touch the ledger stack
    # (e.g. an isolated unit test, which is how the REQ-coverage gate runs).
    import gzkit.ledger  # noqa: F401, PLC0415 — force-load to settle the cycle
    from gzkit.ledger_events import (  # noqa: PLC0415
        obpi_lock_lease_expired_event,
        obpi_lock_released_event,
    )

    agent = reaper_agent or resolve_agent(None)
    reaped: list[LockData] = []
    for lock in list_locks(project_root):
        if not lock.is_expired:
            continue
        if lock.obpi_id != mx_marker.SESSION_LOCK_KEY:
            if ledger is not None and not _lease_expiry_booked(ledger, lock):
                ledger.append(
                    obpi_lock_lease_expired_event(
                        obpi_id=lock.obpi_id,
                        agent=lock.agent,
                        claimed_at=lock.claimed_at,
                        ttl_minutes=lock.ttl_minutes,
                        elapsed_minutes=round(lock.elapsed_minutes, 1),
                    )
                )
            continue
        # The hangar's lease is not evicted while its session is open: expiry is
        # booked and announced instead (GHI #1257, operator ruling 2026-10-18).
        # A session lock no open hangar backs is the crash orphan, reaped as before.
        if mx_marker.is_valid(project_root):
            continue
        try:
            handoff_path = _write_reaping_exchange(project_root, lock, agent)
        except OSError:
            # Fail-closed: no register entry → lock survives, no event emitted.
            continue
        try:
            lock_path(project_root, lock.obpi_id).unlink()
        except OSError:
            # Lock vanished (concurrent reaper) or could not be removed: emit no
            # release event for a surrender that did not complete here, and leave
            # any still-present lock for the next pass. The register entry we just
            # wrote is harmless if orphaned.
            continue
        if ledger is not None:
            ledger.append(
                obpi_lock_released_event(
                    obpi_id=lock.obpi_id,
                    agent=agent,
                    force=True,
                    handoff_path=handoff_path.relative_to(project_root).as_posix(),
                )
            )
        reaped.append(lock)
    return reaped
