# noqa: INP001 — a chore script run by path, never imported as a package
"""Name each catalog record changed outside gz, and who changed it (REQ-0034)."""

import sys
from pathlib import Path

from gzkit.governance.trust_audits.catalog import read_outside_changes, trace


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
    found = trace(root, reading)
    for change in found:
        sys.stdout.write(f"{change.message}\n")
    sys.stdout.write(f"{len(found)} change(s) made outside gz.\n")
    if found or reading.unfinished or reading.kept:
        return 3
    return 1 if reading.unread else 0


if __name__ == "__main__":
    raise SystemExit(main())
