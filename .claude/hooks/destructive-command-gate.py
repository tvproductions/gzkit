#!/usr/bin/env python3
"""Destructive-Command Hook (GHI #1423).

PreToolUse hook on Bash. Refuses a command that would destroy what git
cannot restore: a recursive `rm`, a deleting `find` or a forced
`git clean` outside a temp root, or a `git push` that rewrites or deletes
remote history.

On at every safe-mode level: irreversible damage stays an alarm
(docs/governance/safe-mode-doctrine.md, The instruments, item 5).

Thin adapter only: the decision is `gzkit.hooks.destructive_command_gate.decide`.

Exit codes:
  0 - Allow operation
  2 - Block operation (the command would destroy unrecoverable state)
"""

import json
import sys


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError, OSError:
        sys.exit(0)

    try:
        from gzkit.hooks.destructive_command_gate import decide  # noqa: PLC0415 - optional: fail-open
    except ImportError:
        # Fail-open: gzkit unavailable is a plumbing failure, not a
        # governance signal.
        sys.exit(0)

    verdict = decide(
        str(payload.get("tool_name") or ""),
        payload.get("tool_input") or {},
        payload.get("cwd") or None,
    )
    if verdict.blocked:
        sys.stderr.write(verdict.reason + "\n")
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
