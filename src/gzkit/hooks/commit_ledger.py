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
observe. A merge is recorded for the files that differ from every parent's, which
are those it settled itself; the rest arrived in commits of their own. A rebase
replays commits and can re-record a path whose original row fell outside the
replayed window.

**Delivery: pre-commit's legacy hook, never a pre-commit hook (GHI #1092).**
pre-commit stashes unstaged changes before every hook stage, post-commit
included, and restores them with ``git apply``. While the ledger carries
unstaged rows — mid-session it nearly always does — a row appended inside that
window conflicts with the restore, and pre-commit rolls it back after this
module has printed ``recorded 1``. pre-commit runs ``post-commit.legacy``
before it stashes, so ``gz init`` installs the recorder there
(:func:`install_recorder_hook`), and the delivery audit checks it is on disk.

**Which session made a commit is asked of the Git process that makes it (REQ-0038).** By the
time a step after the commit reads HEAD, another session may have moved it, and nothing in
the repository tells a commit just made from one a branch only moved to. So three hooks run
inside the act. ``prepare-commit-msg``, which Git runs when it is about to make a commit and
at no other time, marks that Git process, by its id and the second it started.
``reference-transaction`` runs as a branch moves: where the process moving it carries the
mark, the commit is that process's own, and a note is left in the git directory, the commit's
id with the session. ``git am`` runs ``post-applypatch`` in place of the first. A process that
only moves a branch is never marked, whatever its caller labels the work. The recorder books
the notes. It keeps each for ninety days and books it again where its rows are gone, for a
reset or a checkout may put the ledger back as it was. It waits while Git replays a series of
commits, for a row written then would dirty the ledger the next one writes; a watcher the
second hook leaves runs it once that Git has ended. Where the hooks are missing, or cannot name
the process, no session is recorded.
"""

import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, NamedTuple

from gzkit.config import GzkitConfig
from gzkit.events import ArtifactEditedEvent
from gzkit.executables import resolve_executable
from gzkit.file_lock import lock_wait_limit
from gzkit.hooks.core import is_governance_artifact
from gzkit.ledger import Ledger, LedgerEvent, artifact_edited_event
from gzkit.lock_manager import harness_session_shell
from gzkit.models.catalog import GZ_WRITTEN

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

_ARTIFACT_EDITED = "artifact_edited"

#: The hook Git runs after a commit, and the file pre-commit's shim there runs before it stashes.
STEP_HOOK_NAME = "post-commit"
RECORDER_HOOK_NAME = "post-commit.legacy"
#: Identifies the hook as gzkit's; a legacy hook without it is someone else's.
RECORDER_HOOK_MARKER = "# gzkit commit-locus recorder (GHI #847, GHI #1092)"
_RECORDER_COMMAND = "uv run -m gzkit.hooks.commit_ledger"

#: The hook Git runs at each change of a ref.
NOTES_HOOK_NAME = "reference-transaction"
#: The hook Git runs when it is about to make a commit, and what `git am` runs once it has.
MAKING_HOOK_NAME = "prepare-commit-msg"
APPLIED_HOOK_NAME = "post-applypatch"
#: Identifies the hook as gzkit's; one without it is someone else's.
NOTES_HOOK_MARKER = "# gzkit commit notes (REQ-0038)"
#: Where, in the git directory, a commit's note waits until it is booked.
_NOTES = "gzkit-commits"
#: What the name of a note begins with once its rows are booked, and how long it is kept: as
#: long as Git keeps its own log of where a branch was.
_BOOKED = "kept-"
_KEPT_SECONDS = 90 * 24 * 60 * 60
#: How long a commit waits for a ledger another gz command holds before its note is left for
#: the next run of the step.
_LOCK_SECONDS = 20
_COMMIT_ID = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")

_INSTALL = "uv run -m gzkit.hooks.commit_ledger --install"

#: Git's output as this module and the tracer read it, whatever the user's settings color it,
#: add to it or encode it in.
PLAIN_GIT = (
    *("-c", "color.ui=false", "-c", "color.grep=false"),
    *(
        "-c",
        "log.showSignature=false",
        "-c",
        "log.follow=false",
        "-c",
        "trailer.separators=:",
        "-c",
        "i18n.logOutputEncoding=UTF-8",
    ),
)
#: The first Git that runs `reference-transaction`.
_FIRST_GIT = (2, 28)

#: Shell that names the Git process a hook runs in, through whatever runs the hook for it.
#: Git's own shell on Windows cannot see the program that started it, so Windows is asked, by
#: `[wmi]`, which loads no module. A parent is followed only where it started before its child,
#: for Windows gives a dead one's id to another. `env` starts the shell through a process that
#: ends at once and breaks the chain; the `env` Git itself started still waits, so each one
#: waiting on this hook is followed. Two commits at once name both their Gits, each of which is
#: in the hook too. Each question is given ten seconds, for a commit waits on the answer, and
#: is answered in a file, for one given up may hold a pipe open.
_MAKER = f"""within() {{
  "$@" < /dev/null > "$notes/.asked.$$" &
  asked=$!
  (
    trap 'kill "$nap"; exit' TERM
    sleep 10 &
    nap=$!
    wait "$nap"
    kill -9 "$asked"
  ) < /dev/null > /dev/null &
  limit=$!
  wait "$asked"
  kill "$limit"
  cat "$notes/.asked.$$"
  rm -f "$notes/.asked.$$"
}}
maker() {{
  if [ -r "/proc/$$/winpid" ]; then
    found=$(within powershell.exe -NoProfile -NonInteractive -Command "
      \\$ErrorActionPreference = 'Stop'
      function Find-Git(\\$at) {{
        \\$born = '9'
        foreach (\\$step in 1..30) {{
          try {{ \\$ran = [wmi]('Win32_Process.Handle=' + \\$at); \\$made = \\$ran.CreationDate }}
          catch {{ return }}
          if (-not \\$made -or \\$made -gt \\$born) {{ return }}
          \\$born = \\$made
          if (\\$ran.Name -eq 'git.exe') {{ return '' + \\$at + '.' + \\$made.Substring(0, 21) }}
          \\$at = \\$ran.ParentProcessId
        }}
      }}
      \\$git = @(Find-Git $(cat "/proc/$$/winpid"))
      if (-not \\$git) {{
        foreach (\\$stub in ([wmiclass]'Win32_Process').GetInstances()) {{
          \\$ours = \\$stub.Name -eq 'env.exe' -and \\$stub.CommandLine -like '*${{0##*/}}*'
          if (\\$ours) {{ \\$git += @(Find-Git \\$stub.ProcessId) }}
        }}
      }}
      \\$git -join ' '" | tr -d '\\r\\n')
    [ -n "$found" ] && echo "$found"
    return
  fi
  at=$PPID
  while [ "${{at:-0}}" -gt 1 ]; do
    set -- $(LC_ALL=C TZ=UTC0 within ps -ww -o ppid= -o lstart= -o comm= -p "$at")
    [ $# -gt 6 ] || return 1
    up=$1 began=$3$4$5$6
    shift 6
    ran=$*
    case ${{ran##*/}} in git | git-*) echo "$at.$began" | tr -d ':'; return ;; esac
    at=$up
  done
  return 1
}}
notes=$(git rev-parse --git-path {_NOTES})"""

#: Shell that notes the commit `$made` with the session, whole or not at all.
_NOTE = f"""printf '%s' "{harness_session_shell()}" > "$notes/.new.$who" &&
  mv -f "$notes/.new.$who" "$notes/$made\""""


def render_recorder_hook(command: str = _RECORDER_COMMAND) -> str:
    """Return the body of the ``post-commit.legacy`` hook that runs *command*."""
    return (
        "#!/usr/bin/env sh\n"
        f"{RECORDER_HOOK_MARKER}\n"
        "# Installed by `gz init`. pre-commit runs this before it stashes unstaged\n"
        "# changes, so the ledger row it appends survives a partial-stage commit.\n"
        f"exec {command}\n"
    )


def render_making_hook() -> str:
    """Return the ``prepare-commit-msg`` body: it marks the Git process about to make a commit.

    pre-commit may run it, and on Windows finds a shell only through ``env``: it refuses the
    commit where a hook's first line names ``/bin/sh``.

    A commit given up leaves its mark, which no other process can carry; old ones are cleared.

    Returns:
        The hook's text.

    """
    return f"""#!/usr/bin/env sh
{NOTES_HOOK_MARKER}
# Installed by `gz init`. Marks the Git process that is about to make a commit.
exec 2> /dev/null
{_MAKER}
mkdir -p "$notes"
for who in $(maker); do : > "$notes/.making.$who"; done
find "$notes" -name '.*.*' -type f -mtime +2 -delete
exit 0
"""


def render_notes_hook(command: str = _RECORDER_COMMAND) -> str:
    """Return the ``reference-transaction`` body: it notes a commit its own process made.

    Only the branch checked out is asked, for a commit is made on no other. While patches are
    applied the commit is set down for ``post-applypatch`` to claim. Git runs no hook once a
    rebase or a series of picks is over, finished or given up, so a watcher waits for that,
    however long, and books the notes; a later act on the same series takes over from it. Where
    a watcher was stopped, as by a restart, the next change of any ref books what is left. The
    watcher holds none of Git's open files, or a program reading Git's output would wait for it,
    and it for Git; and it stands in no folder of the project's, which may be moved or deleted.

    It always exits 0: Git gives up the change of a ref whose hook fails.

    Returns:
        The hook's text.

    """
    return f"""#!/bin/sh
{NOTES_HOOK_MARKER}
# Installed by `gz init`. Notes which session made a commit, for the step after it to book.
[ "$1" = committed ] || exit 0
exec 2> /dev/null
branch=$(git symbolic-ref -q HEAD)
made=
while read -r old new ref; do
  [ "$ref" = HEAD ] || [ "$ref" = "$branch" ] || continue
  case $new in "$old" | ref:*) ;; *[!0]*) made=$new ;; esac
done
whole() {{
  while read -r at; do case $at in /* | [A-Za-z]:*) echo "$at" ;; *) echo "$PWD/$at" ;; esac; done
}}
kept=$(git rev-parse --git-path rebase-merge --git-path rebase-apply --git-path sequencer | whole)
series() {{ echo "$kept" | while read -r at; do [ -d "$at" ] && echo "${{at##*/}}"; done; }}
open=$(series)
{_MAKER}
notes=$(echo "$notes" | whole)
if [ -z "$made$open" ]; then
  set -- "$notes"/[0-9a-f]*
  [ -e "$1" ] && ({command} --noted) < /dev/null > /dev/null 2>&1 &
  exit 0
fi
set -- "$notes"/.making.*
[ -e "$1" ] || [ -n "$open" ] || exit 0
mkdir -p "$notes"
who=$(maker) || exit 0
if [ -n "$made" ] && [ -e "$notes/.making.$who" ]; then
  {_NOTE}
  rm -f "$notes/.making.$who"
elif [ -n "$made" ]; then
  case $open in *rebase-apply*) echo "$made" > "$notes/.moved.$who" ;; esac
fi
if [ -n "$open" ] && [ "$(cat "$notes/.watcher")" != "$who" ]; then
  echo "$who" > "$notes/.watcher"
  (
    root=$PWD
    cd /
    if [ -r "/proc/$$/winpid" ]; then
      powershell.exe -NoProfile -NonInteractive -Command "
        try {{ [Diagnostics.Process]::GetProcessById(${{who%%.*}}).WaitForExit() }} catch {{ }}"
    else
      while ps -o stat= -p "${{who%%.*}}" | grep -qv '^Z'; do sleep 0.2; done
    fi
    pause=1
    while [ -n "$(series)" ]; do
      [ "$(cat "$notes/.watcher")" = "$who" ] || exit
      sleep $pause
      [ $pause -ge 30 ] || pause=$((pause + 1))
    done
    set -- "$notes"/[0-9a-f]*
    [ -e "$1" ] && cd "$root" && exec {command} --noted
  ) < /dev/null > /dev/null 2>&1 &
fi
exit 0
"""


def render_applied_hook() -> str:
    """Return the ``post-applypatch`` body: the commit its Git process moved to is its own.

    Returns:
        The hook's text.

    """
    return f"""#!/bin/sh
{NOTES_HOOK_MARKER}
# Installed by `gz init`. Notes which session made a commit from a patch.
exec 2> /dev/null
{_MAKER}
[ -d "$notes" ] || exit 0
who=$(maker) && read -r made < "$notes/.moved.$who" &&
  {_NOTE}
rm -f "$notes/.moved.$who"
exit 0
"""


class _Hook(NamedTuple):
    """One hook gzkit installs: its file, the line that marks it, what it does and its text."""

    name: str
    marker: str
    what: str
    body: str


def _entry(hooks_dir: Path, name: str) -> str:
    """Name the file that is run for a hook: Git's own, or the one pre-commit's shim runs."""
    shim = _hook_text(hooks_dir / name)
    return f"{name}.legacy" if "hook-impl" in shim or "generated by pre-commit" in shim else name


def _note_hooks(hooks_dir: Path, command: str = _RECORDER_COMMAND) -> tuple[_Hook, ...]:
    """Name the hooks that note a commit's session, each where Git or pre-commit runs it.

    Returns:
        The hooks. Where pre-commit has ``prepare-commit-msg``, gzkit's is the one it runs first.

    """
    return tuple(
        _Hook(name, NOTES_HOOK_MARKER, "commit-notes hook", body)
        for name, body in (
            (NOTES_HOOK_NAME, render_notes_hook(command)),
            (_entry(hooks_dir, MAKING_HOOK_NAME), render_making_hook()),
            (APPLIED_HOOK_NAME, render_applied_hook()),
        )
    )


def _hooks(hooks_dir: Path, command: str = _RECORDER_COMMAND) -> tuple[_Hook, ...]:
    body = render_recorder_hook(command)
    name = _entry(hooks_dir, STEP_HOOK_NAME)
    recorder = _Hook(name, RECORDER_HOOK_MARKER, "commit-locus recorder", body)
    return (recorder, *_note_hooks(hooks_dir, command))


def install_recorder_hook(hooks_dir: Path, *, command: str = _RECORDER_COMMAND) -> str:
    """Install the recorder and the hooks that note commits for it; return a status line.

    Idempotent. A hook that is not gzkit's is never overwritten: it is the project's own.

    Returns:
        A status line: installed, or not installed because another program's hook is in place.

    """
    hooks_dir.mkdir(parents=True, exist_ok=True)
    hooks = _hooks(hooks_dir, command)
    refused = []
    for name, marker, what, body in hooks:
        target = hooks_dir / name
        if target.exists() and marker not in _hook_text(target):
            refused.append(
                f"{what} NOT installed: {target.as_posix()} is another hook, and gzkit does not "
                "overwrite it. Move it aside, or have it run gzkit's too, to record commits."
            )
            continue
        target.write_text(body, encoding="utf-8", newline="\n")
        target.chmod(target.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    if refused:
        return " ".join(refused)
    named = ", ".join(hook.name for hook in hooks)
    status = f"Installed commit-locus recorder ({named})"
    reason = _unnamed_maker()
    return status if reason is None else f"{status}. No session is recorded: {reason}"


def _hook_text(target: Path) -> str:
    try:
        return target.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def hooks_path_git_names(root: Path) -> Path | None:
    """Ask Git for ``core.hooksPath``, from every config file it reads; None where none sets it."""
    named = _git(["config", "--path", "--get", "core.hooksPath"], root).strip()
    return root / named if named else None


def shared_hooks_dir(root: Path) -> Path | None:
    """Ask Git where a linked worktree's hooks are: with the repository it is linked to."""
    named = _git(["rev-parse", "--git-path", "hooks"], root).strip()
    return root / named if named else None


def _undelivered(hooks_dir: Path, hook: _Hook) -> str | None:
    name, marker, what, _body = hook
    target = hooks_dir / name
    if not target.is_file():
        return f"the {what} is not installed at {target.as_posix()}"
    if marker not in _hook_text(target):
        return f"{target.as_posix()} is not the gzkit {what}"
    if not os.access(target, os.X_OK):
        return f"{target.as_posix()} is not executable, so it does not run"
    return None


def recorder_undelivered_reason(hooks_dir: Path) -> str | None:
    """Return why the next commit would not be recorded with its session, or None."""
    missing = (_undelivered(hooks_dir, hook) for hook in _hooks(hooks_dir))
    return next(filter(None, missing), None) or _unnamed_maker()


def _unnamed_maker() -> str | None:
    """Return why the hooks, though installed, cannot say who makes a commit here, or None."""
    here = Path.cwd()
    version = re.search(r"(\d+)\.(\d+)", _git(["--version"], here))
    if version is not None and tuple(map(int, version.groups())) < _FIRST_GIT:
        return f"Git {version.group()} does not run {NOTES_HOOK_NAME}; 2.28 is the first that does"
    if os.name == "nt":
        found = shutil.which("powershell")
        return None if found else "PowerShell, which says which process runs a hook, is missing"
    asked = ["ps", "-ww", "-o", "ppid=", "-o", "lstart=", "-o", "comm=", "-p", str(os.getpid())]
    try:
        ran = subprocess.run(  # noqa: S603 — a fixed argv; executable resolved
            [resolve_executable(asked[0]), *asked[1:]],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
    except OSError, subprocess.TimeoutExpired:
        ran = None
    if ran is None or ran.returncode != 0 or not ran.stdout.strip():
        return "this system's `ps` does not say which process runs a hook"
    return None


def _run(args: list[str], root: Path) -> subprocess.CompletedProcess[str] | None:
    """Run ``git <args>`` from ``root``; None where git could not run at all."""
    try:
        return subprocess.run(  # noqa: S603 — git argv this module builds, never user text; executable resolved
            [resolve_executable("git"), *PLAIN_GIT, *args],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError:
        return None


def _git(args: list[str], root: Path) -> str:
    """Return stdout of ``git <args>`` run from ``root``; empty on any failure."""
    ran = _run(args, root)
    return ran.stdout if ran is not None else ""


class GitReadError(RuntimeError):
    """Git could not read a commit, which is never the same as a commit that changed nothing."""


def _read(args: list[str], root: Path) -> str:
    """Return stdout of ``git <args>``, and never take a failure for an empty answer.

    Returns:
        What git printed.

    Raises:
        GitReadError: Git could not run, or did not succeed.

    """
    ran = _run(args, root)
    if ran is None or ran.returncode != 0:
        why = f"exited {ran.returncode}: {ran.stderr.strip()}" if ran is not None else "did not run"
        msg = f"`git {args[0]}` {why}"
        raise GitReadError(msg)
    return ran.stdout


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
    out = _read(
        [
            "diff-tree",
            "--no-commit-id",
            "-c",
            "-r",
            "--root",
            "--diff-filter=AMR",
            "--name-only",
            rev,
        ],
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
    parents = _read(["log", "-1", "--format=%P", rev], root).split()
    if not parents:
        return None
    return _parse_ts(_read(["log", "-1", "--format=%cI", parents[0]], root).strip())


def paths_recorded_since(ledger_path: Path, since: datetime | None) -> set[str]:
    """Paths already carrying an ``artifact_edited`` row at or after ``since``.

    ``since`` is ``None`` for a root commit, where the window is all of
    history — which for a first commit is an empty ledger anyway.

    Returns:
        The paths of ``artifact_edited`` rows at or after ``since``; empty when the ledger cannot be
        read.

    """
    return _paths_since(_edit_rows(ledger_path), since)


def _paths_since(rows: Iterable[dict[str, Any]], since: datetime | None) -> set[str]:
    recorded: set[str] = set()
    for row in rows:
        path = row.get("path") or row.get("id")
        if not isinstance(path, str):
            continue
        ts = _parse_ts(str(row.get("ts") or ""))
        if since is None or (ts is not None and ts >= since):
            recorded.add(path)
    return recorded


def _edit_rows(ledger_path: Path) -> Iterator[dict[str, Any]]:
    """Read the ``artifact_edited`` rows the file holds now; none when it cannot be read."""
    try:
        text = ledger_path.read_text(encoding="utf-8")
    except OSError:
        return
    yield from _edits_in(text)


def _edits_in(text: str) -> Iterator[dict[str, Any]]:
    for line in text.splitlines():
        # Cheap prefilter: the ledger is long and most rows are other types.
        if _ARTIFACT_EDITED not in line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(row, dict) and row.get("event") == _ARTIFACT_EDITED:
            yield row


def record_committed_artifact_edits(
    root: Path, rev: str = "HEAD", session: str | None = None
) -> list[str]:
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
    ledger_path = _ledger_path(root)
    if not ledger_path.exists():
        return []
    since = _window_start(root, commit)

    def unrecorded(_reading: Ledger) -> list[LedgerEvent]:
        """Read under the lock what is recorded, so two runs of the step record it once."""
        already = paths_recorded_since(ledger_path, since)
        return [
            artifact_edited_event(path, session, commit=commit)
            for path in changed
            if path not in already
        ]

    return [event.id for event in Ledger(ledger_path).book_checked_act(unrecorded)]


def _catalog_files(root: Path, commit: str) -> set[str]:
    """Read which of the catalog files gz writes a commit changed."""
    ask = ("diff-tree", "--no-commit-id", "-c", "-r", "--root", "--relative", "--name-only")
    return {line.strip() for line in _read([*ask, commit], root).splitlines()} & GZ_WRITTEN


def record_catalog_commit(root: Path, commit: str, session: str | None) -> list[str]:
    """Book a commit and its session for each catalog file gz writes that it changed (REQ-0038).

    Agents commit under the operator's identity, so the ledger alone says which session made
    a commit; the message gains nothing (operator, 2026-12-29: "A"). Unlike the backstop above,
    a file a tool already recorded is booked too: that row names no commit.

    Returns:
        The paths booked; empty when the commit changed none of the files, or is booked already.

    """
    changed = _catalog_files(root, commit)
    ledger_path = _ledger_path(root)
    if not changed or not ledger_path.exists():
        return []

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


class _Note(NamedTuple):
    """A commit made here, as the hook that saw it made noted it.

    ``rows`` are those booked for it, 0 until they are.
    """

    commit: str
    session: str | None
    path: Path
    rows: int = 0


def _ledger_path(root: Path) -> Path:
    return root / GzkitConfig.load(root / ".gzkit.json").paths.ledger


def _noted_commits(root: Path) -> list[_Note]:
    """Read the commits made here, those booked in the last ninety days too, in the order made.

    Returns:
        The notes; none where Git does not say where they are, for a note is deleted in the end.

    """
    held = _git(["rev-parse", "--git-path", _NOTES], root).strip()
    if not held:
        return []
    found = []
    for path in (root / held).glob("*"):
        commit = path.name.removeprefix(_BOOKED)
        if not _COMMIT_ID.fullmatch(commit):
            continue
        if path.name != commit and path.with_name(commit).exists():
            continue  # the same commit was made again since, and the newer note stands
        try:
            made, said = path.stat().st_mtime_ns, path.read_text(encoding="utf-8")
            rows, session = said.split(" ", 1) if path.name != commit else ("0", said)
            found.append((made, _Note(commit, session or None, path, int(rows))))
        except OSError:
            continue  # another run of the step booked it meanwhile, or it waits for the next
    return [note for _made, note in sorted(found)]


def main(argv: list[str] | None = None) -> int:
    """post-commit entry point. A recording run always exits 0 — a recorder gates nothing.

    Git ignores a post-commit hook's exit status, so a non-zero return would
    be theatre. Failure is reported on stderr and the commit stands.

    ``--noted`` books the notes alone, once a rebase or a series of picks is over: its head may be
    a commit made elsewhere. ``--install`` installs the hooks instead of recording, for a clone
    that ran ``pre-commit install`` but not ``gz init`` (GHI #1092).

    Each noted commit is booked with its own session, whichever session's commit ran this, and
    its note kept ninety days. Where the head has no
    note, as when the hook that writes them is not installed, its edits are recorded with no
    session, and its catalog files not at all (REQ-0038).

    Returns:
        0 for a recording run, whatever happened. With ``--install``: 0 when the hooks were
        installed, 1 when one was not (no git worktree, or another program's hook in place).

    """
    args = sys.argv[1:] if argv is None else argv
    root = Path.cwd()
    if args == ["--install"]:
        return _install_from_cli(root)
    try:
        with lock_wait_limit(_LOCK_SECONDS):
            _record_waiting(root, noted_only=args == ["--noted"])
    except Exception as exc:  # noqa: BLE001 - never let a recorder break a commit
        print(f"[ledger] commit-locus recorder stopped: {exc}", file=sys.stderr)  # noqa: T201
    return 0


def _record_waiting(root: Path, *, noted_only: bool) -> None:
    """Book each noted commit, then, unless told not to, the head's edits where it has no note."""
    if not _ledger_path(root).exists():
        return  # the notes wait for it
    if _replaying(root):
        return  # a row now would dirty the ledger that the next commit replayed writes
    # Read before the notes: a commit is noted before the head moves to it.
    head = _git(["rev-parse", "HEAD"], root).strip()
    notes = _noted_commits(root)
    _book_notes(root, notes)
    held = _git(["rev-parse", "--git-path", _NOTES], root).strip()
    if noted_only:
        return
    waiting = (root / held / head).exists()
    if not head or not held or waiting or head in {note.commit for note in notes}:
        return
    hooks = root / _git(["rev-parse", "--git-path", "hooks"], root).strip()
    missing_hook = filter(None, (_undelivered(hooks, hook) for hook in _note_hooks(hooks)))
    if (reason := next(missing_hook, None) or _unnamed_maker()) is not None:
        missing = f"[ledger] this commit's session is not recorded: {reason}. Run `{_INSTALL}`."
        print(missing, file=sys.stderr)  # noqa: T201
    _record(root, head, None, catalog=False)


def _book_notes(root: Path, notes: list[_Note]) -> None:
    """Book each note's commit, and again where its rows are gone from the ledger since.

    A reset, a stash or a checkout may put the ledger back as it was, committed rows included,
    so a booked note stays under another name for as long as Git's own log of a branch does. It
    is booked again only where the head's history holds the commit: another branch's ledger
    says nothing of it.
    """
    here = _rows_by_commit(root)
    lost = [note for note in notes if note.rows > here[note.commit]]
    history = set(_git(["rev-list", "HEAD"], root).split()) if lost else set()
    for note in notes:
        if _is_done_with(root, note):
            note.path.unlink(missing_ok=True)
        elif note.rows == 0 or (note in lost and note.commit in history):
            rows = _record(root, note.commit, note.session, catalog=True)
            if rows is not None:
                _keep_note(note, rows)


def _is_done_with(root: Path, note: _Note) -> bool:
    """Say whether a note is of no more use: booked long ago, or its commit is gone unbooked."""
    if note.rows == 0:
        return _gone(root, note.commit)
    try:
        return time.time() - note.path.stat().st_mtime > _KEPT_SECONDS
    except FileNotFoundError:
        return True  # another run of the step dropped it


def _keep_note(note: _Note, rows: int) -> None:
    """Put a booked note under its other name, with the rows it has; drop one that needed none."""
    kept = note.path.with_name(f"{_BOOKED}{note.commit}")
    if rows > 0:
        staged = kept.with_name(f".{kept.name}.{os.getpid()}")
        staged.write_text(f"{rows} {note.session or ''}", encoding="utf-8")
        staged.replace(kept)
    if rows == 0 or note.path != kept:
        note.path.unlink(missing_ok=True)


def _rows_by_commit(root: Path) -> Counter[str]:
    try:
        return _count_commits(_ledger_path(root).read_text(encoding="utf-8"))
    except OSError:
        return Counter()


def _count_commits(ledger: str) -> Counter[str]:
    """Count the edits a ledger's text holds for each commit."""
    return Counter(str(row.get("commit")) for row in _edits_in(ledger))


def _replaying(root: Path) -> bool:
    """Say whether Git is partway through a rebase or a series of picks, patches or reverts."""
    return any(
        (root / _read(["rev-parse", "--git-path", name], root).strip()).exists()
        for name in ("rebase-merge", "rebase-apply", "sequencer")
    )


def _gone(root: Path, commit: str) -> bool:
    """Say whether Git itself says it no longer holds a commit, so nothing is left to book."""
    asked = _run(["cat-file", "-e", commit], root)
    return asked is not None and asked.returncode == 1


def _record(root: Path, commit: str, session: str | None, *, catalog: bool) -> int | None:
    """Book one commit.

    Returns:
        How many rows the ledger holds for it; None where not all of them were booked, for a
        note is kept until then.

    """
    try:
        recorded = record_committed_artifact_edits(root, commit, session)
        if catalog:
            record_catalog_commit(root, commit, session)
    except Exception as exc:  # noqa: BLE001 - never let a recorder break a commit
        print(f"[ledger] commit {commit[:9]} not recorded: {exc}", file=sys.stderr)  # noqa: T201
        return None
    if recorded:
        noun = "edit" if len(recorded) == 1 else "edits"
        print(  # noqa: T201
            f"[ledger] recorded {len(recorded)} governance {noun} the tool locus did not see"
        )
    _book_contract_amendment(root, commit)
    return _rows_held(root, commit, catalog=catalog)


def _rows_held(root: Path, commit: str, *, catalog: bool) -> int | None:
    """Read back, once, what the ledger holds for a commit: it may be replaced at any moment."""
    rows = list(_edit_rows(_ledger_path(root)))
    try:
        edits = set(governance_paths_in_commit(root, commit))
        edits -= _paths_since(rows, _window_start(root, commit))
        files = _catalog_files(root, commit) if catalog else set()
    except GitReadError:
        return None
    own = [row for row in rows if row.get("commit") == commit]
    return None if edits or files - {row.get("path") for row in own} else len(own)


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
