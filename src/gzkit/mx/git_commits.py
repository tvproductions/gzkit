"""Git's commits as the maintenance record's views read them (RP-12 rulings 170, 192 and 193).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: the commit that lands an
entry's work names it in its subject (ruling 170), and both views of the record, the
MX log at `gz mx exit` and `gz wp entry show`, join each entry to those commits
through `gzkit.mx.entries.landings`, which takes the commits as a parameter (ruling
192). This module is the one git reader both views call, so both read the subject as
git does, ``%s``: the first paragraph of the message, its lines joined.

A git that cannot be read is never an empty history (ruling 193): the reader raises
`CommitsUnreadableError` naming the cause, the exit refuses on it, and
`gz wp entry show` names it in place of each Landed line.

`GitCommitReader` is the adapter behind `gzkit.work_package_run.CommitReader`, the port a
pen-and-ink change's commit is resolved through (ruling 217).
"""

import subprocess
from typing import TYPE_CHECKING

from gzkit.executables import resolve_argv
from gzkit.mx.entries import LandingCommit
from gzkit.work_package_run import CommitRead

if TYPE_CHECKING:
    from pathlib import Path

#: git log field and record separators: the ASCII unit and record separators, which
#: do not appear in normal commit text; a message carrying one splits its record, and
#: the reader refuses that record as unreadable rather than misread it.
FIELD_SEP = "\x1f"
RECORD_SEP = "\x1e"

#: The repository's main branch, named in full so no tag or other ref named main shadows it.
_MAIN_BRANCH = "refs/heads/main"


class CommitsUnreadableError(RuntimeError):
    """Git could not be read, so no view may read the commits as none (ruling 193)."""


def git_log(root: Path, selection: list[str], fields: tuple[str, ...]) -> list[list[str]]:
    """Read ``git log`` over *selection*: each commit's SHA, then each of *fields* (``%s``, ``%B``).

    Returns:
        One list per commit, newest first: its SHA, then exactly one value per field.

    Raises:
        CommitsUnreadableError: git could not run, or exited non-zero (not a
            repository, or one with no commit yet), or a record did not split into
            its SHA and fields (a message carrying a separator); the message names
            the cause.

    """
    pretty = "%H" + "".join(FIELD_SEP + field for field in fields) + RECORD_SEP
    result = _git(root, ["log", *selection, f"--pretty=format:{pretty}"])
    if result.returncode != 0:
        msg = f"`git log` exited {result.returncode}: {_cause(result)}"
        raise CommitsUnreadableError(msg)
    records: list[list[str]] = []
    # git puts a newline between records; strip only that, never str.strip(), which
    # reads the separators themselves as whitespace and would drop an empty field.
    for raw in result.stdout.split(RECORD_SEP):
        if not (record := raw.lstrip("\n")):
            continue
        parts = record.split(FIELD_SEP, len(fields))
        if len(parts) != len(fields) + 1:
            msg = f"a `git log` record did not parse: {record[:60]!r}"
            raise CommitsUnreadableError(msg)
        records.append(parts)
    return records


def commits_citing_entries(root: Path) -> list[LandingCommit]:
    """Read every commit in HEAD's ancestry whose message carries ``ENT-`` (ruling 192).

    `gz wp entry show` joins the record to these through `gzkit.mx.entries.landings`,
    which reads each whole id from the subject alone; git's ``--grep`` only narrows
    the read.

    Returns:
        Each such commit, newest first, its subject as git reads it (``%s``).

    """
    return [
        LandingCommit(commit_sha=sha, subject=subject.strip())
        for sha, subject in git_log(root, ["--fixed-strings", "--grep", "ENT-"], ("%s",))
    ]


def _git(root: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    """Run one read-only git command in *root*, its output decoded as git writes it.

    Returns:
        The completed process; the caller reads its exit code.

    Raises:
        CommitsUnreadableError: git could not run.

    """
    try:
        return subprocess.run(  # noqa: S603 — the read-only git argv this module builds
            resolve_argv(["git", *args]),
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as exc:
        msg = f"git could not run ({exc})"
        raise CommitsUnreadableError(msg) from exc


def _cause(result: subprocess.CompletedProcess[str]) -> str:
    """Read git's own cause from a failed command: the first line of its stderr (ruling 193).

    The first line is git's ``fatal:`` or ``error:``; the hints that may follow it are not
    the cause, and every view that names the cause renders it on one line.

    Returns:
        That line, or ``no message`` when git wrote none.

    """
    lines = result.stderr.strip().splitlines()
    return lines[0] if lines else "no message"


class GitCommitReader:
    """The git adapter behind `gzkit.work_package_run.CommitReader` (RP-12 ruling 217).

    A pen-and-ink change cites the commit that amends the procedure; git says whether it
    exists, its full id, whether it is an ancestor of HEAD, when it was committed and
    which paths it touches. A git that cannot be read raises, never reads as no commit.
    """

    def __init__(self, root: Path) -> None:
        """Read the repository at *root*."""
        self._root = root

    def read(self, ref: str) -> CommitRead | None:
        """Read one commit, or None when the repository holds no commit by *ref*.

        Returns:
            The commit as git reads it.

        Raises:
            CommitsUnreadableError: git could not run, could not read the repository (not
                a repository, dubious ownership, corrupt), or failed on a commit it
                resolved; the message carries git's own cause.

        """
        # No --end-of-options: the `^{commit}` suffix already keeps a ref spelled like an
        # option from parsing as one, and a git whose rev-parse predates the flag may read it as
        # a revision, so a real commit may read as missing.
        resolved = _git(self._root, ["rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"])
        if resolved.returncode not in {0, 1}:
            # Exit 1 is git's "no such commit"; any other is a git that cannot be read.
            msg = f"`git rev-parse` exited {resolved.returncode}: {_cause(resolved)}"
            raise CommitsUnreadableError(msg)
        if resolved.returncode == 1 or not resolved.stdout.strip():
            return None
        sha = resolved.stdout.strip()
        shown = _git(self._root, ["show", "-s", "--format=%cI", sha])
        # A merge is read against its first parent, the paths it brought to that line;
        # without it diff-tree prints nothing for a merge.
        touched = _git(
            self._root,
            [
                "diff-tree",
                "--root",
                "--diff-merges=first-parent",
                "--no-commit-id",
                "--name-only",
                "-r",
                "-z",
                sha,
            ],
        )
        ancestry = _git(self._root, ["merge-base", "--is-ancestor", sha, "HEAD"])
        # merge-base exits 1 for "not an ancestor", an answer and not a failure.
        for step, read, answers in (
            ("show", shown, {0}),
            ("diff-tree", touched, {0}),
            ("merge-base", ancestry, {0, 1}),
        ):
            if read.returncode not in answers:
                msg = f"git could not read commit {sha}: `git {step}` exited {read.returncode}: "
                raise CommitsUnreadableError(msg + _cause(read))
        return CommitRead(
            sha=sha,
            committed_at=shown.stdout.strip(),
            on_head=ancestry.returncode == 0,
            # -z leaves each path unquoted, as git stores it.
            paths=tuple(path for path in touched.stdout.split("\0") if path),
        )

    def on_main(self, sha: str) -> bool:
        """Say whether git admits *sha* as an ancestor of the repository's main branch.

        A landed commit is one `git merge-base --is-ancestor` admits as an ancestor of
        the branch ``main`` (REQ-0010-landed-close-on-final-point). The branch is named
        in full, ``refs/heads/main``, so a tag or other ref also called ``main`` is never
        read in its place.

        Returns:
            True when *sha* is the tip of ``refs/heads/main`` or one of its ancestors.

        Raises:
            CommitsUnreadableError: git could not run, or could not answer: no branch
                ``main``, or a repository it cannot read; the message carries git's cause.

        """
        ancestry = _git(self._root, ["merge-base", "--is-ancestor", sha, _MAIN_BRANCH])
        # merge-base exits 1 for "not an ancestor", an answer and not a failure.
        if ancestry.returncode not in {0, 1}:
            msg = (
                f"git could not say whether {sha} is on main: `git merge-base` exited "
                f"{ancestry.returncode}: {_cause(ancestry)}"
            )
            raise CommitsUnreadableError(msg)
        return ancestry.returncode == 0
