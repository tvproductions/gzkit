# noqa: INP001 — a chore script run by path, never imported as a package
"""Run gzkit's canaries on request (operator ruling 2026-12-29); no gate calls this."""

import argparse
import sys
from pathlib import Path

from gzkit.enforcement import production_enforcement_registry
from gzkit.guard_canary import check_canaries, sweep_main


def main() -> int:
    """Check each canary's binding, or run each canary's mutant.

    Returns:
        0 when nothing was found, 3 when a canary needs attention.

    """
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--bindings", action="store_true", help="Is each canary still current?")
    mode.add_argument("--canaries", action="store_true", help="Run every canary's mutant")
    if parser.parse_args().canaries:
        return sweep_main(Path.cwd())
    # The tests a canary names are resolved from the project, not from this script's folder.
    sys.path.insert(0, str(Path.cwd()))
    claims = {record.claim_id for record in production_enforcement_registry()}
    found = check_canaries(Path.cwd(), claims)
    for finding in found:
        sys.stdout.write(f"{finding.artifact}: {finding.message}\n")
    sys.stdout.write(f"{len(found)} canary finding(s).\n")
    return 3 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
