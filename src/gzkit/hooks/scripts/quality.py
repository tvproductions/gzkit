"""Quality-related Claude hook script generators."""

from textwrap import dedent

from gzkit.core.models import ADR_SHORT_ID_BODY, OBPI_SHORT_ID_BODY
from gzkit.executables import standalone_source


def _verifier_pipe_gate_script() -> str:
    """Return the PreToolUse verification exit-code integrity hook script (GHI #589).

    Refuses a Bash command that pipes a verifier into another process, because the
    shell then reports the last stage's exit status rather than the verifier's.
    Thin adapter: the DECISION is :func:`gzkit.verifier_pipe_gate.decide`, so the
    gate stays unit-testable and ``@enforces``-able (generated text is neither).

    Fail-OPEN on infrastructure failure (unreadable stdin, gzkit not importable):
    a gate that bricks the agent when its own plumbing breaks is worse than the
    hole it plugs. There is no evidence read here to fail closed on — the verdict
    is a pure function of the command string.

    Returns:
        The hook script source, dedented.

    """
    return dedent(
        """\
            #!/usr/bin/env python3
            \"\"\"Verification Exit-Code Integrity Hook (GHI #589).

            PreToolUse hook on Bash. Refuses a command that pipes a verifier
            (`unittest`, `behave`, `mkdocs --strict`, `gz check`, any ARB-wrapped
            verifier) into another process: the shell reports the LAST stage's exit
            status, so a failing suite reads back as a green run.

            The mechanical form of `.gzkit/rules/tests.md` § Verification exit-code
            integrity, which was binding prose enforced by nothing since rule 0.8.0
            (`docs/governance/advisory-rules-audit.md` row 66).

            Thin adapter only: the decision is `gzkit.verifier_pipe_gate.decide`.

            Exit codes:
              0 - Allow operation
              2 - Block operation (a verifier's exit status would be discarded)
            \"\"\"

            import json
            import sys


            def main() -> None:
                try:
                    payload = json.load(sys.stdin)
                except (json.JSONDecodeError, OSError):
                    sys.exit(0)

                try:
                    from gzkit.mx.alarms import alarms_off  # noqa: PLC0415 - optional: fail-open
                    from gzkit.verifier_pipe_gate import decide  # noqa: PLC0415 - optional: fail-open
                except ImportError:
                    # Fail-open: gzkit unavailable is a plumbing failure, not a
                    # governance signal.
                    sys.exit(0)

                if alarms_off():
                    sys.exit(0)  # safe mode: alarms are off until gz mx exit

                verdict = decide(
                    str(payload.get("tool_name") or ""),
                    payload.get("tool_input") or {},
                )
                if verdict.blocked:
                    print(verdict.reason, file=sys.stderr)
                    sys.exit(2)
                sys.exit(0)


            if __name__ == "__main__":
                main()
        """
    )


def destructive_command_gate_script() -> str:
    """Return the PreToolUse destructive-command hook script (GHI #1423).

    Refuses a Bash command that would destroy what git cannot restore: a recursive
    deletion or forced ``git clean`` outside a temp root, or a history-rewriting push.
    Thin adapter: the DECISION is :func:`gzkit.hooks.destructive_command_gate.decide`.

    Deliberately NOT routed through ``gzkit.mx.alarms``: irreversible damage stays an
    alarm at every level (``docs/governance/safe-mode-doctrine.md`` § The instruments
    item 5). Fail-OPEN only on missing plumbing (unreadable stdin, gzkit not importable),
    like its siblings.

    Returns:
        The hook script source, dedented.

    """
    return dedent(
        """\
            #!/usr/bin/env python3
            \"\"\"Destructive-Command Hook (GHI #1423).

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
            \"\"\"

            import json
            import sys


            def main() -> None:
                try:
                    payload = json.load(sys.stdin)
                except (json.JSONDecodeError, OSError):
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
                    sys.stderr.write(verdict.reason + "\\n")
                    sys.exit(2)
                sys.exit(0)


            if __name__ == "__main__":
                main()
        """
    )


def uv_python_gate_script() -> str:
    """Return the PreToolUse uv-Python hook script (operator ruling 2026-12-12).

    Refuses a Bash or PowerShell command that runs a Python interpreter outside uv.
    Thin adapter: the DECISION is :func:`gzkit.hooks.uv_python_gate.decide`.

    Not routed through ``gzkit.mx.alarms``: the operator ruled it at the drydock level, so it
    is on at every level. Fail-OPEN only on missing plumbing (unreadable stdin, gzkit not
    importable), like its siblings.

    Returns:
        The hook script source, dedented.

    """
    return dedent(
        """\
            #!/usr/bin/env python3
            \"\"\"uv-Python Hook (operator ruling 2026-12-12).

            PreToolUse hook on Bash and PowerShell. Refuses a command that runs a
            Python interpreter (`python`, `python3`, `.venv/bin/python`, `py` ...)
            outside uv: AGENTS.md says "always `uv run` for Python commands".

            On at every safe-mode level.

            Thin adapter only: the decision is `gzkit.hooks.uv_python_gate.decide`.

            Exit codes:
              0 - Allow operation
              2 - Block operation (the command runs Python outside uv)
            \"\"\"

            import json
            import sys


            def main() -> None:
                try:
                    payload = json.load(sys.stdin)
                except (json.JSONDecodeError, OSError):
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
                    sys.stderr.write(verdict.reason + "\\n")
                    sys.exit(2)
                sys.exit(0)


            if __name__ == "__main__":
                main()
        """
    )


def _post_edit_ruff_script() -> str:
    """Return the non-blocking post-edit ruff hook script."""
    return dedent(
        """\
            #!/usr/bin/env python3
            \"\"\"Post-Edit Ruff Hook.

            PostToolUse hook that runs `gz lint` (Ruff against data/ruff_baseline.json,
            lint-only, no fix) on edited Python files immediately after each
            Write/Edit operation, so only findings the baseline does not hold show.

            Reports lint issues without modifying files — avoids the import-removal
            problem where --fix deletes an import before the next Edit adds usage
            (GHI #239). On non-zero exit, the first N lines of ruff output are
            written to stderr so the agent sees the warning in the same turn and
            can correct course before the import colocation window closes.

            Exit codes:
              0 - Always (non-blocking; lint failures do not prevent edits)
            \"\"\"

            import errno
            import json
            import os
            import shutil
            import subprocess
            import sys
            from contextlib import suppress
            from pathlib import Path

            TIMEOUT_SECONDS = 8
            MAX_OUTPUT_LINES = 20


            __resolve_executable__


            def main():
                \"\"\"Run ruff on the edited file if it is a Python file.\"\"\"
                try:
                    input_data = json.load(sys.stdin)
                except json.JSONDecodeError:
                    sys.exit(0)

                tool_input = input_data.get("tool_input", {})
                file_path = tool_input.get("file_path", "")

                if not file_path.endswith(".py"):
                    sys.exit(0)

                cwd = input_data.get("cwd", "")
                try:
                    target = Path(file_path)
                    if not target.is_absolute() and cwd:
                        target = Path(cwd) / target
                    target = target.resolve()
                except (ValueError, TypeError, OSError):
                    sys.exit(0)

                if not target.is_file():
                    sys.exit(0)

                posix_path = target.as_posix()

                with suppress(FileNotFoundError, subprocess.TimeoutExpired, OSError):
                    result = subprocess.run(  # noqa: S603 — gz lint over the edited file; executable resolved
                        [resolve_executable("uv"), "run", "gz", "lint", posix_path],
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=TIMEOUT_SECONDS,
                    )
                    if result.returncode != 0:
                        combined = (result.stdout or "") + (result.stderr or "")
                        lines = combined.splitlines()[:MAX_OUTPUT_LINES]
                        if lines:
                            sys.stderr.write(f"post-edit-ruff: lint findings on {target.name}\\n")
                            sys.stderr.write("\\n".join(lines) + "\\n")

                sys.exit(0)


            if __name__ == "__main__":
                main()
            """
    ).replace("__resolve_executable__", standalone_source())


def _stop_turn_feedback_script() -> str:
    """Return the blocking stop-turn-feedback Stop hook script (ADR-0.0.70, GHI #620)."""
    return (
        dedent(
            """\
            #!/usr/bin/env python3
            \"\"\"Stop-Turn-Feedback Hook (ADR-0.0.70 OBPI-0.0.70-01; claim-grounding GHI #620).

            Stop hook with two independent turn-end checks:

            1. `gz lint` (Ruff against data/ruff_baseline.json, lint-only) over
               git-dirty Python files.
            2. Claim-grounding: the assistant's last turn is scanned for governance
               state-claims ("OBPI-X is attested-complete", "the lock is held",
               "tests pass", "the tree is clean") with no citation token (a `gz`
               command + output, a commit SHA, a ledger reference, or a file:line)
               within CLAIM_PROXIMITY_CHARS. This gates FORM (citation presence),
               not TRUTH — a citation does not itself prove the claim, but its
               absence means the claim was never checked against Layer-1/Layer-2
               truth (AGENTS.md § Behavior Rules: completion evidence is the ledger; GHI #620).

            Either check blocks the stop with agent-actionable prose — what failed,
            why it is forbidden, the governed next step
            (.gzkit/rules/guardrail-feedback-prose.md) — so the agent self-corrects
            before declaring done (the Buetow stop-hook mechanism). Ruff runs first;
            the claim-grounding check only runs when ruff passed (or there were no
            dirty files) — at most one block per turn.

            Fail-open contract (ADR-0.0.70 Boundary Invariant 1: a turn can always end):
              - `stop_hook_active` true in the stdin payload -> never block again
              - GZ_STOP_FEEDBACK=off -> disabled without editing settings.json
              - malformed stdin, missing ruff, subprocess timeout, non-git cwd -> allow
              - missing/unreadable transcript, no assistant text -> allow

            Telemetry: each block appends one JSON line to
            .gzkit/sensors/stop-turn-feedback.jsonl (gitignored). Cap 1 MiB; an
            over-cap log is rewritten keeping only its newest 500 lines.

            Exit codes:
              0 - Allow the stop (default; all failure modes)
              2 - Block the stop; stderr carries the feedback prose. Under an open
                  hangar or safe-mode marker the same prose is reported with exit 0
                  (`finish`, GHI #1273).
            \"\"\"

            import errno
            import json
            import os
            import re
            import shutil
            import subprocess
            import sys
            import tempfile
            from contextlib import suppress
            from datetime import UTC, datetime
            from pathlib import Path

            try:
                from gzkit.mx import checkpoint as _mx_checkpoint
            except ImportError:  # gzkit not importable: no open mode can demote the hook
                _mx_checkpoint = None

            TIMEOUT_SECONDS = 2
            MAX_OUTPUT_LINES = 20
            MAX_CLAIM_MATCHES = 10
            OFF_SWITCH_ENV = "GZ_STOP_FEEDBACK"
            TELEMETRY_PATH = ".gzkit/sensors/stop-turn-feedback.jsonl"
            TELEMETRY_MAX_BYTES = 1_048_576
            TELEMETRY_KEEP_LINES = 500
            CLAIM_PROXIMITY_CHARS = 300

            CLAIM_PATTERNS = [
                re.compile(
                    r"\\b(?:__obpi_short__|__adr_short__)[\\w.-]*\\s+is\\s+"
                    r"(?:attested[- _]?completed?|complete\\b|completed\\b)",
                    re.IGNORECASE,
                ),
                re.compile(r"\\b(?:the\\s+)?lock\\s+is\\s+(?:held|released)\\b", re.IGNORECASE),
                re.compile(r"\\bno\\s+active\\s+locks\\b", re.IGNORECASE),
                re.compile(r"\\b(?:all\\s+)?tests\\s+pass(?:es|ing)?\\b", re.IGNORECASE),
                re.compile(r"\\b(?:the\\s+)?(?:working\\s+)?tree\\s+is\\s+clean\\b", re.IGNORECASE),
            ]
            CITATION_RE = re.compile(
                r"`[^`\\n]{2,}`"  # inline code span (command or observed output)
                r"|```"  # fenced code block marker
                r"|\\b[0-9a-f]{7,40}\\b"  # commit SHA
                r"|\\.gzkit/ledger\\.jsonl"  # explicit ledger reference
            )


            __resolve_executable__


            def collect_dirty_python_files(cwd: Path) -> list[str]:
                \"\"\"Return git working-tree dirty .py paths that exist on disk.\"\"\"
                result = subprocess.run(  # noqa: S603 — git with a fixed subcommand; executable resolved
                    [resolve_executable("git"), "status", "--porcelain"],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    cwd=cwd,
                    timeout=TIMEOUT_SECONDS,
                )
                if result.returncode != 0:
                    return []
                files: list[str] = []
                for line in result.stdout.splitlines():
                    if len(line) < 4:
                        continue
                    path = line[3:].strip().strip('"')
                    if " -> " in path:  # rename entries: keep the destination
                        path = path.split(" -> ", 1)[1].strip('"')
                    if path.endswith(".py") and (cwd / path).is_file():
                        files.append(path)
                return files


            def run_lint(files: list[str], cwd: Path) -> tuple[int, str]:
                \"\"\"Run `gz lint` over the files; return (returncode, combined output).\"\"\"
                result = subprocess.run(  # noqa: S603 — gz lint over the dirty files; executable resolved
                    [resolve_executable("uv"), "run", "gz", "lint", *files],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    cwd=cwd,
                    timeout=TIMEOUT_SECONDS,
                )
                return result.returncode, (result.stdout or "") + (result.stderr or "")


            def build_block_message(findings: str, file_count: int) -> str:
                \"\"\"Render the three-part guardrail-feedback-prose bar.\"\"\"
                lines = findings.splitlines()[:MAX_OUTPUT_LINES]
                return (
                    f"stop-turn-feedback: BLOCKED — turn-end lint check failed across "
                    f"{file_count} dirty Python file(s).\\n\\n"
                    "What failed:\\n" + "\\n".join(lines) + "\\n\\n"
                    "Why this is forbidden: gzkit forbids ending a turn while the cheap "
                    "deterministic tier is red (ADR-0.0.70 turn-end feedback; "
                    ".gzkit/rules/guardrail-feedback-prose.md).\\n\\n"
                    "Governed next step: fix the findings above, verify with "
                    "`uv run gz lint <files>`, then end the turn. One block per turn — "
                    "the next stop proceeds even if findings remain (fail-open)."
                )


            def append_telemetry(cwd: Path, *, files: int, findings_lines: int) -> None:
                \"\"\"Append one JSON line; rewrite an over-cap log keeping the newest lines.\"\"\"
                log = cwd / TELEMETRY_PATH
                log.parent.mkdir(parents=True, exist_ok=True)
                if log.is_file() and log.stat().st_size > TELEMETRY_MAX_BYTES:
                    kept = log.read_text(encoding="utf-8").splitlines()[-TELEMETRY_KEEP_LINES:]
                    log.write_text("\\n".join(kept) + "\\n", encoding="utf-8")
                record = {
                    "ts": datetime.now(UTC).isoformat(),
                    "blocked": True,
                    "files": files,
                    "findings_lines": findings_lines,
                }
                with log.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(record) + "\\n")


            def append_claim_telemetry(cwd: Path, *, claims: int) -> None:
                \"\"\"Append one JSON line for a claim-grounding block.\"\"\"
                log = cwd / TELEMETRY_PATH
                log.parent.mkdir(parents=True, exist_ok=True)
                if log.is_file() and log.stat().st_size > TELEMETRY_MAX_BYTES:
                    kept = log.read_text(encoding="utf-8").splitlines()[-TELEMETRY_KEEP_LINES:]
                    log.write_text("\\n".join(kept) + "\\n", encoding="utf-8")
                record = {
                    "ts": datetime.now(UTC).isoformat(),
                    "blocked": True,
                    "check": "claim-grounding",
                    "claims": claims,
                }
                with log.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(record) + "\\n")


            def _last_assistant_text(transcript_path: Path) -> str:
                \"\"\"Concatenate text-content blocks of the most recent assistant turn.\"\"\"
                if not transcript_path.is_file():
                    return ""
                try:
                    lines = transcript_path.read_text(encoding="utf-8").splitlines()
                except OSError:
                    return ""
                for raw in reversed(lines):
                    if not raw.strip():
                        continue
                    try:
                        entry = json.loads(raw)
                    except json.JSONDecodeError:
                        continue
                    if entry.get("type") != "assistant":
                        continue
                    message = entry.get("message", {})
                    content = message.get("content", [])
                    if not isinstance(content, list):
                        continue
                    text_parts: list[str] = []
                    for block in content:
                        if not isinstance(block, dict):
                            continue
                        if block.get("type") != "text":
                            continue
                        text = block.get("text", "")
                        if isinstance(text, str):
                            text_parts.append(text)
                    return "\\n".join(text_parts)
                return ""


            def find_unbacked_claims(text: str) -> list[str]:
                \"\"\"Return governance state-claim matches with no citation token nearby.

                Gates FORM (a citation token is present within
                CLAIM_PROXIMITY_CHARS), not TRUTH — the citation is not verified
                against the claim it accompanies (GHI #620).

                Returns:
                    The unbacked claim matches in pattern order, at most ``MAX_CLAIM_MATCHES``.

                \"\"\"
                unbacked: list[str] = []
                for pattern in CLAIM_PATTERNS:
                    for match in pattern.finditer(text):
                        start = max(0, match.start() - CLAIM_PROXIMITY_CHARS)
                        end = min(len(text), match.end() + CLAIM_PROXIMITY_CHARS)
                        window = text[start:end]
                        if not CITATION_RE.search(window):
                            unbacked.append(match.group(0))
                return unbacked[:MAX_CLAIM_MATCHES]


            def build_claim_block_message(claims: list[str]) -> str:
                \"\"\"Render the three-part guardrail-feedback-prose bar for unbacked claims.\"\"\"
                listed = "\\n".join(f'- "{c}"' for c in claims)
                return (
                    f"stop-turn-feedback: BLOCKED — {len(claims)} governance "
                    f"state-claim(s) in this turn have no citation nearby.\\n\\n"
                    "What failed:\\n" + listed + "\\n\\n"
                    "Why this is forbidden: gzkit forbids ending a turn on an "
                    "unbacked governance state-claim (AGENTS.md § MAKE LLM "
                    "STOCHASTIC VIBES INERT; AGENTS.md § Behavior Rules: "
                    '"Completion evidence is the ledger."; GHI #620).\\n\\n'
                    "Governed next step: re-state the claim with a citation — a "
                    "`gz` command and its observed output, a commit SHA, a "
                    "`.gzkit/ledger.jsonl` reference, or a file:line — then end "
                    "the turn. This gates citation PRESENCE, not the claim's "
                    "truth: a citation does not itself prove the claim, but its "
                    "absence means the claim was never checked."
                )


            def run_demo() -> int:
                \"\"\"Run the check pipeline on a synthetic violation; print the prose.\"\"\"
                with tempfile.TemporaryDirectory() as tmp:
                    sample = Path(tmp) / "demo_violation.py"
                    sample.write_text("import os\\n", encoding="utf-8")
                    try:
                        _, findings = run_lint([sample.name], Path(tmp))
                    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
                        findings = "demo_violation.py:1:8: F401 [*] `os` imported but unused"
                sys.stdout.write(build_block_message(findings, 1) + "\\n")
                return 0


            def finish(cwd: Path, message: str) -> int:
                \"\"\"Block with *message*, or report it when an open MX mode demotes the hook.

                `gzkit.mx.checkpoint.hangar_demotes` is the one demotion authority: an
                open hangar or safe-mode marker demotes, an `exiting` one does not, and
                an unreadable marker keeps the block (GHI #1273).

                Returns:
                    0 when the open mode demotes the hook, else 2.
                \"\"\"
                demoted = False
                if _mx_checkpoint is not None:
                    with suppress(OSError, ValueError):
                        demoted = _mx_checkpoint.hangar_demotes(cwd)
                if demoted:
                    sys.stderr.write(
                        "[MX advisory] an open MX mode demotes this hook: reported, not "
                        "blocking.\\n" + message + "\\n"
                    )
                    return 0
                sys.stderr.write(message + "\\n")
                return 2


            def main(argv: list[str]) -> int:
                \"\"\"Run the turn-end check; 0 allows the stop, 2 blocks with feedback.\"\"\"
                if "--demo" in argv:
                    return run_demo()

                if os.environ.get(OFF_SWITCH_ENV, "").lower() == "off":
                    return 0

                try:
                    payload = json.load(sys.stdin)
                except (json.JSONDecodeError, TypeError, ValueError, OSError):
                    return 0

                if payload.get("stop_hook_active"):
                    return 0

                try:
                    cwd = Path(payload.get("cwd") or os.getcwd()).resolve()
                except (OSError, ValueError):
                    return 0

                try:
                    files = collect_dirty_python_files(cwd)
                except (FileNotFoundError, subprocess.TimeoutExpired, OSError, ValueError):
                    files = []

                if files:
                    try:
                        returncode, findings = run_lint(files, cwd)
                    except (FileNotFoundError, subprocess.TimeoutExpired, OSError, ValueError):
                        returncode, findings = 0, ""
                    if returncode != 0:
                        with suppress(OSError):
                            findings_lines = len(findings.splitlines())
                            append_telemetry(cwd, files=len(files), findings_lines=findings_lines)
                        return finish(cwd, build_block_message(findings, len(files)))

                transcript_path = payload.get("transcript_path")
                if isinstance(transcript_path, str):
                    text = _last_assistant_text(Path(transcript_path))
                    if text:
                        unbacked = find_unbacked_claims(text)
                        if unbacked:
                            with suppress(OSError):
                                append_claim_telemetry(cwd, claims=len(unbacked))
                            return finish(cwd, build_claim_block_message(unbacked))

                return 0


            if __name__ == "__main__":
                sys.exit(main(sys.argv[1:]))
        """
        )
        .replace("__obpi_short__", OBPI_SHORT_ID_BODY)
        .replace("__adr_short__", ADR_SHORT_ID_BODY)
        .replace("__resolve_executable__", standalone_source())
    )
