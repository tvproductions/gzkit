"""Cross-platform exclusive advisory file lock (GHI #945).

This module exists so the repository holds exactly ONE implementation of
"block until this process has exclusive access to a store". Two stores need
it today — the append-only corpus (``gzkit.content.corpus_store``) and the
section-ownership declaration (``gzkit.content.ownership``) — and both run a
whole-file read-modify-write, where an unserialized second writer computes
its result from a snapshot the first is already replacing and silently
discards the first writer's committed change.

It lives at package level rather than under ``gzkit.content`` because nothing
about ``flock`` / ``msvcrt.locking`` on a ``<name>.lock`` sidecar is
content-specific: the home belongs to neither caller. Reaching a shared
primitive through a private name in one caller's module (the shape this
module replaces) made the coupling invisible to ruff and to every test, so a
rename or inline in the owning module would have broken the other caller with
no mechanical signal.

The rejected alternative is restating the platform-conditional pair in each
caller. Two implementations of an OS lock drift apart, and the drift only
manifests under concurrency — the one condition ordinary use does not
exercise and ordinary tests do not reach.

Not to be confused with ``gzkit.lock_manager``, which owns OBPI *work* locks:
TTL-bearing coordination records for agents, not kernel locks on a file.
"""

import contextlib
import errno
import sys
import time
from collections.abc import Generator
from contextvars import ContextVar
from pathlib import Path
from typing import IO

#: Codes a refused Windows lock attempt reports when another handle holds the
#: byte: ``LK_NBLCK`` reports ``EACCES``; ``LK_LOCK`` reports ``EDEADLK`` once its
#: own ten one-second tries expire (GHI #1178). Anything else is a broken handle.
_CONTENTION = frozenset({errno.EACCES, errno.EDEADLK})
#: First pause after a refused try, and the longest the doubling reaches. A
#: waiter wakes within that longest pause of the holder's release (GHI #1256).
_FIRST_PAUSE = 0.001
_LONGEST_PAUSE = 0.05


#: When a wait for a lock ends, on the monotonic clock; None for no end.
_until: ContextVar[float | None] = ContextVar("_until", default=None)


class LockBusyError(TimeoutError):
    """Another process held the lock past the time this one could wait."""


@contextlib.contextmanager
def lock_wait_limit(seconds: float) -> Generator[None]:
    """Give up on any lock not had within *seconds*, for a caller that must not hang.

    Inside it a lock still held then raises `LockBusyError`, and nothing was read or written
    under it. Everywhere else a wait has no end, since contention is never a failure.
    """
    token = _until.set(time.monotonic() + seconds)
    try:
        yield
    finally:
        _until.reset(token)


def _wait(delay: float) -> float:
    """Pause after a refused try and return the next pause; refuse past the caller's limit."""
    end = _until.get()
    if end is not None and time.monotonic() >= end:
        msg = "another process held the lock for longer than this one could wait"
        raise LockBusyError(msg)
    _pause(delay)
    return min(delay * 2, _LONGEST_PAUSE)


def _pause(seconds: float) -> None:
    """Wait between refused lock attempts. A seam, so tests can observe the waits."""
    time.sleep(seconds)


if sys.platform == "win32":  # pragma: no cover - selected by platform, not by test

    def _take_exclusive(handle: IO[bytes]) -> None:
        """Block until this process holds the lock byte (Windows).

        ``LK_LOCK`` is not a blocking wait: it retries once a second, so a
        writer that found the byte held slept a whole second however soon the
        holder released, where ``flock`` wakes on release (GHI #1256). Each
        try is ``LK_NBLCK``, which is refused at once, and a refusal pauses
        from 1 ms doubling to 50 ms before the next try. Contention is never
        a failure (GHI #1178); any other ``OSError`` is a failure of the handle
        and is raised.
        """
        import msvcrt  # noqa: PLC0415 - platform-conditional, unimportable elsewhere

        delay = _FIRST_PAUSE
        while True:
            try:
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as exc:
                if exc.errno not in _CONTENTION:
                    raise
                delay = _wait(delay)
            else:
                return

    def _release_exclusive(handle: IO[bytes]) -> None:
        """Release the lock byte (Windows)."""
        import msvcrt  # noqa: PLC0415 - platform-conditional, unimportable elsewhere

        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)

else:

    def _take_exclusive(handle: IO[bytes]) -> None:
        """Block until this process holds the lock (POSIX).

        ``flock`` waits without end and wakes on release, so it is tried again and again only
        where the caller set a limit.
        """
        import fcntl  # noqa: PLC0415 - platform-conditional, unimportable elsewhere

        if _until.get() is None:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            return
        delay = _FIRST_PAUSE
        while True:
            try:
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                delay = _wait(delay)
            else:
                return

    def _release_exclusive(handle: IO[bytes]) -> None:
        """Release the lock (POSIX)."""
        import fcntl  # noqa: PLC0415 - platform-conditional, unimportable elsewhere

        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


@contextlib.contextmanager
def exclusive_file_lock(path: Path) -> Generator[None]:
    """Serialize a read-modify-write sequence for *path* across writers.

    The lock is an OS lock on a sidecar file, never a marker file whose
    presence means "held": a marker survives the process that created it, so
    one crash would wedge an append-only canon store permanently. Both
    ``flock`` and ``msvcrt.locking`` are released by the kernel when the
    handle closes — including on abnormal exit.

    The sidecar is NOT *path*. Callers commit by replacing *path*, which on
    POSIX gives the new file a different inode; a lock taken on the old inode
    would protect a file no later writer opens.

    The caller owns *path*'s parent directory: the sidecar is opened beside
    *path*, so a caller whose store directory may not exist yet must create it
    before entering. *path* itself is neither created nor read here.
    """
    lock_path = path.with_name(f"{path.name}.lock")
    with lock_path.open("ab+") as handle:
        _take_exclusive(handle)
        try:
            yield
        finally:
            _release_exclusive(handle)
