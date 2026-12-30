# noqa: INP001 — a chore script run by path, never imported as a package
"""Name each catalog record changed outside gz, and who changed it (REQ-0034)."""

import sys
from pathlib import Path

from gzkit.governance.trust_audits.catalog import (
    GitUnreadableError,
    read_outside_changes,
    traced_or_named,
)


def main() -> int:
    """Check the project in the working directory; reads alone, writes nothing.

    Returns:
        0 when every record reads as gz last wrote it, 3 when one does not, a save is
        unfinished, or a save left a copy aside, and 1 when nothing of the kind was found and a
        file could not be read.

    """
    root = Path.cwd()
    reading = read_outside_changes(root)
    for path in reading.unmarked:
        sys.stdout.write(f"{path} has no fingerprint yet; its next gz save books one.\n")
    for save in (*reading.unread, *reading.unfinished, *reading.kept):
        sys.stdout.write(f"{save.message}\n")
    found = 0
    unread = len(reading.unread) > 0
    try:
        for change in traced_or_named(root, reading):
            sys.stdout.write(f"{change.message}\n")
            found += 1
    except GitUnreadableError as exc:
        sys.stdout.write(f"Who made them, and when, could not be read: {exc}\n")
        unread = True
    sys.stdout.write(f"{found} change(s) made outside gz.\n")
    if found > 0 or reading.unfinished or reading.kept:
        return 3
    return 1 if unread else 0


if __name__ == "__main__":
    raise SystemExit(main())
