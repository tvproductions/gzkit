#!/usr/bin/env python3
"""uv-Python Hook (operator ruling 2026-12-12).

PreToolUse hook on Bash and PowerShell. Refuses a command that runs a
Python interpreter (`python`, `python3`, `.venv/bin/python`, `py` ...)
outside uv: AGENTS.md says "always `uv run` for Python commands".

On at every safe-mode level.

Thin adapter only: the decision is `gzkit.hooks.uv_python_gate.decide`.

Exit codes:
  0 - Allow operation
  2 - Block operation (the command runs Python outside uv)
"""

import json
import sys


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError, OSError:
        sys.exit(0)

    try:
        from gzkit.hooks.uv_python_gate import decide  # noqa: PLC0415 - optional: fail-open
    except ImportError:
        # Fail-open: gzkit unavailable is a plumbing failure, not a
        # governance signal.
        sys.exit(0)

    verdict = decide(
        str(payload.get("tool_name") or ""),
        payload.get("tool_input") or {},
    )
    if verdict.blocked:
        sys.stderr.write(verdict.reason + "\n")
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
