"""Swap two files so that neither is ever overwritten (REQ-0037).

A rename over a file destroys whatever it holds at that instant, an editor's save made a moment
before included. A swap keeps both, so the caller can read what came out and put it back.
"""

import ctypes
import errno
import os
import sys
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pathlib import Path

_RENAME_SWAP = 2  # macOS <stdio.h>
_RENAME_EXCHANGE = 2  # Linux <linux/fs.h>
_AT_FDCWD = -100  # Linux <fcntl.h>


def swap_files(one: Path, other: Path) -> None:
    """Give each of two files in one directory the other's name.

    macOS and Linux do it in one system call. Windows replaces *other* with *one* and keeps
    what *other* held under a third name, which then takes the name of *one*.

    Raises:
        OSError: The files were not swapped: a file is missing or held open, or this system or
            disk has no such swap. Both hold what they held.

    """
    if os.name == "nt":
        _replace_keeping(one, other)
        return
    libc: Any = ctypes.CDLL(None, use_errno=True)
    first, second = os.fsencode(one), os.fsencode(other)
    try:
        if sys.platform == "darwin":
            failed = libc.renamex_np(first, second, _RENAME_SWAP)
        else:
            failed = libc.renameat2(_AT_FDCWD, first, _AT_FDCWD, second, _RENAME_EXCHANGE)
    except AttributeError as exc:
        msg = "this system cannot swap two files"
        raise OSError(errno.ENOSYS, msg, str(other)) from exc
    if failed:
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code), str(other))


def _replace_keeping(one: Path, other: Path) -> None:
    """Swap through ReplaceFileW, which keeps the replaced file as a backup."""
    kept = other.with_name(f"{other.name}.gz.out")
    # The API exists only on Windows; POSIX ctypes type stubs omit it.
    kernel32 = getattr(ctypes, "WinDLL")("kernel32", use_last_error=True)  # noqa: B009 - platform-conditional ctypes API
    kernel32.ReplaceFileW.argtypes = (
        [ctypes.c_wchar_p] * 3 + [ctypes.c_uint32] + [ctypes.c_void_p] * 2
    )
    kernel32.ReplaceFileW.restype = ctypes.c_int32
    if not kernel32.ReplaceFileW(str(other), str(one), str(kept), 0, None, None):
        code = getattr(ctypes, "get_last_error")()  # noqa: B009 - platform-conditional ctypes API
        if kept.exists() and not other.exists():
            kept.rename(other)
        raise getattr(ctypes, "WinError")(code)  # noqa: B009 - platform-conditional ctypes API
    kept.rename(one)
