"""Record governance-artifact edits at the COMMIT locus (GHI #847).

The PostToolUse principal this backs up — ``.claude/hooks/ledger-writer.py`` —
binds ``Edit|Write`` and keys on ``tool_input.file_path``, a field a Bash
payload does not carry. So a governance artifact written by ``sed``, a heredoc,
inline ``python``, ``git apply``, or an editor outside the session emits
nothing at all. Measured 2026-08-21 across the three sessions that implemented
OBPI-0.35.0-09: 3h38m between ``pipeline_launched`` and ``brief_reconciled``
with zero ``artifact_edited`` rows, and exactly one such row in the whole day.

That blindness is not merely a partial Layer-2 record. ``gz validate
--orphaned-implementation`` reads ``(ts, path)`` pairs from this event type to
detect implementation outside an OBPI's allowed paths; for the Bash channel it
has been silently inert, and absence of events is indistinguishable from
absence of work.

Reading the commit answers the question the hook was asked but could not hear:
did a governance artifact change, and did anything record it? This is the
remedy shape ``1700f99b`` and ``dc572677`` established for the sibling arms,
applied to a recorder rather than a gate.

**Backstop, not a second emitter.** A path already carrying an
``artifact_edited`` row since the previous commit is skipped, so this fires
exactly when the tool locus was bypassed and stays silent when it was not.
That is the operator's 2026-08-22 ruling, taken against a measurement rather
than a worry: unconditional commit-locus emission would have added 1165 rows
over 60 days (229 commits, median 1 per commit, max 197), roughly doubling the
type, while the tool locus already emits 2.71x per (path, day) because every
``Edit`` call fires.

**Declared coverage limits.** A write that is never committed stays invisible —
the commit is the state this observes, and an uncommitted edit has no state to
observe. Merge commits produce no ``diff-tree`` output without ``-m`` and are
not walked; gzkit commits directly to main (operator directive 2026-06-16), so
authored content does not arrive that way. A rebase replays commits and can
re-record a path whose original row fell outside the replayed window.

**Delivery: pre-commit's legacy hook, never a pre-commit hook (GHI #1092).**
pre-commit stashes unstaged changes before every hook stage, post-commit
included, and restores them with ``git apply``. While the ledger carries
unstaged rows — mid-session it nearly always does — a row appended inside that
window conflicts with the restore, and pre-commit rolls it back after this
module has printed ``recorded 1``. pre-commit runs ``post-commit.legacy``
before it stashes, so ``gz init`` installs the recorder there
(:func:`install_recorder_hook`), and the delivery audit checks it is on disk.
"""

import json
import os
import stat
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from gzkit.config import GzkitConfig
from gzkit.events import ArtifactEditedEvent
from gzkit.executables import resolve_executable
from gzkit.hooks.core import is_governance_artifact
from gzkit.ledger import Ledger, LedgerEvent, artifact_edited_event
from gzkit.lock_manager import harness_session_id
from gzkit.models.catalog import GZ_WRITTEN

_ARTIFACT_EDITED = "artifact_edited"

#: The file pre-commit's post-commit shim runs before it stashes.
RECORDER_HOOK_NAME = "post-commit.legacy"
#: Identifies the hook as gzkit's; a legacy hook without it is someone else's.
RECORDER_HOOK_MARKER = "# gzkit commit-locus recorder (GHI #847, GHI #1092)"
#: The hook's shell names the commit as it starts, before uv and Python load. A commit that
#: follows reads its parent after this one landed and runs its own pre-commit hooks first, so
#: the head has not moved yet (REQ-0036).
_RECORDER_COMMAND = 'uv run -m gzkit.hooks.commit_ledger "$(git rev-parse HEAD)"'


def render_recorder_hook(command: str = _RECORDER_COMMAND) -> str:
    """Return the body of the ``post-commit.legacy`` hook that runs *command*."""
    return (
        "#!/usr/bin/env sh\n"
        f"{RECORDER_HOOK_MARKER}\n"
        "# Installed by `gz init`. pre-commit runs this before it stashes unstaged\n"
        "# changes, so the ledger row it appends survives a partial-stage commit.\n"
        f"exec {command}\n"
    )


def install_recorder_hook(hooks_dir: Path, *, command: str = _RECORDER_COMMAND) -> str:
    """Install the recorder as ``hooks_dir/post-commit.legacy``; return a status line.

    Idempotent. A legacy hook that is not gzkit's is never overwritten: it is
    the project's own post-commit hook, which pre-commit moved aside on install.

    Returns:
        A status line: installed, or not installed because a foreign legacy hook is in place.

    """
    target = hooks_dir / RECORDER_HOOK_NAME
    if target.exists():
        try:
            existing = target.read_text(encoding="utf-8", errors="replace")
        except OSError:
            existing = ""
        if RECORDER_HOOK_MARKER not in existing:
            return (
                f"Commit-locus recorder NOT installed: {target.as_posix()} is another "
                "post-commit hook, and gz init does not overwrite it. Chain "
                f"`{command}` from it to record governance edits made outside the tool locus."
            )
    hooks_dir.mkdir(parents=True, exist_ok=True)
    target.write_text(render_recorder_hook(command), encoding="utf-8", newline="\n")
    mode = target.stat().st_mode
    target.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return f"Installed commit-locus recorder ({RECORDER_HOOK_NAME})"


def recorder_undelivered_reason(hooks_dir: Path) -> str | None:
    """Return why the recorder would not run on the next commit, or None when it would."""
    target = hooks_dir / RECORDER_HOOK_NAME
    if not target.is_file():
        return f"the commit-locus recorder is not installed at {target.as_posix()}"
    try:
        body = target.read_text(encoding="utf-8", errors="replace")
    except OSError:
        body = ""
    if RECORDER_HOOK_MARKER not in body:
        return f"{target.as_posix()} is not the gzkit commit-locus recorder"
    if not os.access(target, os.X_OK):
        return f"{target.as_posix()} is not executable, so pre-commit skips it"
    return None


def _git(args: list[str], root: Path) -> str:
    """Return stdout of ``git <args>`` run from ``root``; empty on any failure."""
    try:
        result = subprocess.run(  # noqa: S603 — git argv this module builds, never user text; executable resolved
            [resolve_executable("git"), *args],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError, OSError:
        return ""
    return result.stdout or ""


def _parse_ts(value: str) -> datetime | None:
    """Parse an ISO-8601 timestamp as aware-UTC, tolerating a trailing ``Z``."""
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def governance_paths_in_commit(root: Path, rev: str = "HEAD") -> list[str]:
    """Governance artifacts added, modified, or renamed into place by ``rev``.

    Deletions are excluded on purpose: the ``Edit|Write`` principal cannot
    observe one, and a backstop that recorded more than the locus it backs up
    would be asserting a different claim.

    Returns:
        The sorted governance-artifact paths the commit added, modified or renamed into place.

    """
    out = _git(
        ["diff-tree", "--no-commit-id", "-r", "--root", "--diff-filter=AMR", "--name-only", rev],
        root,
    )
    candidates = (line.strip() for line in out.splitlines())
    return sorted({path for path in candidates if path and is_governance_artifact(path)})


def _window_start(root: Path, rev: str = "HEAD") -> datetime | None:
    """Commit time of ``rev``'s first parent, or ``None`` for a root commit.

    The parent bounds the dedup window. Suppressing on any row anywhere in
    history would blind the recorder to every edit after a file's first.

    Returns:
        The commit time of the first parent; None for a root commit.

    """
    return _parse_ts(_git(["log", "-1", "--format=%cI", f"{rev}^"], root).strip())


def paths_recorded_since(ledger_path: Path, since: datetime | None) -> set[str]:
    """Paths already carrying an ``artifact_edited`` row at or after ``since``.

    ``since`` is ``None`` for a root commit, where the window is all of
    history — which for a first commit is an empty ledger anyway.

    Returns:
        The paths of ``artifact_edited`` rows at or after ``since``; empty when the ledger cannot be
        read.

    """
    recorded: set[str] = set()
    try:
        text = ledger_path.read_text(encoding="utf-8")
    except OSError:
        return recorded
    for line in text.splitlines():
        stripped = line.strip()
        # Cheap prefilter: the ledger is ~15k lines and most are other types.
        if not stripped or _ARTIFACT_EDITED not in stripped:
            continue
        try:
            row = json.loads(stripped)
        except json.JSONDecodeError:
            continue
        if not isinstance(row, dict) or row.get("event") != _ARTIFACT_EDITED:
            continue
        path = row.get("path") or row.get("id")
        if not isinstance(path, str):
            continue
        ts = _parse_ts(str(row.get("ts") or ""))
        if since is None or (ts is not None and ts >= since):
            recorded.add(path)
    return recorded


def record_committed_artifact_edits(root: Path, rev: str = "HEAD") -> list[str]:
    """Emit one backstop ``artifact_edited`` row per bypassed governance write.

    Returns the paths recorded, sorted. Empty when the commit touched no
    governance artifact, when every one was already recorded, or when the
    project has no ledger — none of which is an error condition here.

    Returns:
        The sorted paths recorded; empty when the commit touched no governance artifact, all were
        already recorded, or the project has no ledger.

    """
    # The head may move while this runs, so one id names the paths, the window and the rows.
    commit = _git(["rev-parse", rev], root).strip()
    changed = governance_paths_in_commit(root, commit) if commit else []
    if not changed:
        return []
    ledger_path = root / GzkitConfig.load(root / ".gzkit.json").paths.ledger
    if not ledger_path.exists():
        return []
    since, session = _window_start(root, commit), harness_session_id()

    def unrecorded(_reading: Ledger) -> list[LedgerEvent]:
        """Read under the lock what is recorded, so two runs of the step record it once."""
        already = paths_recorded_since(ledger_path, since)
        return [
            artifact_edited_event(path, session, commit=commit)
            for path in changed
            if path not in already
        ]

    return [event.id for event in Ledger(ledger_path).book_checked_act(unrecorded)]


def record_catalog_commit(root: Path, rev: str = "HEAD") -> list[str]:
    """Book a commit and its session for each catalog file gz writes that it changed (REQ-0036).

    Agents commit under the operator's identity, so the ledger alone says which session made
    a commit; the message gains nothing (operator, 2026-12-29: "A"). Unlike the backstop above,
    a file a tool already recorded is booked too: that row names no commit.

    Returns:
        The paths booked; empty when the commit changed none of the files, or is booked already.

    """
    # Another commit may move the head while this runs, so one id names both files and row.
    commit = _git(["rev-parse", rev], root).strip()
    listed = ["diff-tree", "--no-commit-id", "-r", "--root", "--relative", "--name-only", commit]
    changed = {line.strip() for line in _git(listed, root).splitlines()} & GZ_WRITTEN
    ledger_path = root / GzkitConfig.load(root / ".gzkit.json").paths.ledger
    if not changed or not ledger_path.exists():
        return []
    session = harness_session_id()

    def unbooked(reading: Ledger) -> list[ArtifactEditedEvent]:
        """Read under the lock what is booked, so two runs of the step book it once."""
        booked = {
            row.extra.get("path")
            for row in reading.query(event_type=_ARTIFACT_EDITED)
            if row.extra.get("commit") == commit
        }
        return [
            ArtifactEditedEvent(
                event="artifact_edited", id=path, path=path, session=session, commit=commit
            )
            for path in sorted(changed - booked)
        ]

    return [event.path for event in Ledger(ledger_path).book_checked_act(unbooked)]


def _install_from_cli(root: Path) -> int:
    """Install the recorder into the hooks directory git reads; 0 when installed."""
    hooks = _git(["rev-parse", "--git-path", "hooks"], root).strip()
    if not hooks:
        print("[ledger] not a git worktree; nothing installed", file=sys.stderr)  # noqa: T201
        return 1
    status = install_recorder_hook(root / hooks)
    print(status)  # noqa: T201
    return 0 if status.startswith("Installed") else 1


def main(argv: list[str] | None = None) -> int:
    """post-commit entry point. A recording run always exits 0 — a recorder gates nothing.

    Git ignores a post-commit hook's exit status, so a non-zero return would
    be theatre. Failure is reported on stderr and the commit stands.

    ``--install`` installs the recorder hook instead of recording, for a clone
    that ran ``pre-commit install`` but not ``gz init`` (GHI #1092).

    Any other argument is the commit to record, which the hook's shell names as it starts;
    with none, or an empty one, it is the head as this starts. Every recorder below gets that
    one id, so a commit landing meanwhile is never recorded as this one.

    Returns:
        0 for a recording run, whatever happened. With ``--install``: 0 when the recorder was
        installed, 1 when it was not (no git worktree, or a foreign legacy hook is in place).

    """
    args = sys.argv[1:] if argv is None else argv
    if args == ["--install"]:
        return _install_from_cli(Path.cwd())
    named = args[0] if args else ""
    commit = named or _git(["rev-parse", "HEAD"], Path.cwd()).strip() or "HEAD"
    try:
        recorded = record_committed_artifact_edits(Path.cwd(), commit)
    except Exception as exc:  # noqa: BLE001 - never let a recorder break a commit
        print(f"[ledger] commit-locus recorder skipped: {exc}", file=sys.stderr)  # noqa: T201
        return 0
    if recorded:
        noun = "edit" if len(recorded) == 1 else "edits"
        print(  # noqa: T201
            f"[ledger] recorded {len(recorded)} governance {noun} the tool locus did not see"
        )
    try:
        record_catalog_commit(Path.cwd(), commit)
    except Exception as exc:  # noqa: BLE001 - never let a recorder break a commit
        print(f"[ledger] catalog commit's session not recorded: {exc}", file=sys.stderr)  # noqa: T201
    _book_contract_amendment(Path.cwd(), commit)
    return 0


def _book_contract_amendment(root: Path, commit: str) -> None:
    """Book an open safe-mode session's contract when *commit* changed it.

    Operator ruling 2026-10-18 ("Hash at entry + amend event"): the commit is the
    locus at which a contract edit has state, as it is for the backstop above.
    """
    from gzkit.mx import contract  # noqa: PLC0415

    try:
        booked = contract.book_committed_contract_amendment(root, commit)
    except Exception as exc:  # noqa: BLE001 - never let a recorder break a commit
        print(f"[ledger] safe-mode contract booking skipped: {exc}", file=sys.stderr)  # noqa: T201
        return
    if booked:
        print("[ledger] recorded an amendment to the open safe-mode contract")  # noqa: T201


if __name__ == "__main__":
    raise SystemExit(main())
