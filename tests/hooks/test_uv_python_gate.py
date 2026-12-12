"""uv-Python gate: a shell command that runs Python outside uv is refused.

Contract (`src/gzkit/hooks/uv_python_gate.py`, operator ruling 2026-12-12, verbatim
"RUN ALL PYTHON VIA UV"): any simple command whose program is a Python interpreter, by
name or by path, is refused on Bash and PowerShell, wherever it sits in the command line;
Python run through ``uv`` and an interpreter only mentioned (an argument, a comment, a
heredoc body) pass. The gate is a pure function of the string: nothing here runs a command
except the generated hook script, run once end to end on a refused and an admitted payload.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gzkit.hooks.codex import hook_output
from gzkit.hooks.scripts.quality import uv_python_gate_script
from gzkit.hooks.uv_python_gate import decide, python_run


class TestInterpretersOutsideUvAreRefused(unittest.TestCase):
    def test_every_interpreter_name_and_path_is_refused(self) -> None:
        for command in (
            "python x.py",
            "python3 -c 1",
            "python3.14 x.py",
            "python3.14t x.py",
            "pythonw x.py",
            "py -3 x.py",
            ".venv/bin/python x.py",
            "/usr/bin/python3 x.py",
        ):
            with self.subTest(command=command):
                self.assertIsNotNone(python_run(command))

    def test_a_refusal_is_found_anywhere_in_the_command_line(self) -> None:
        for command in (
            "ls && python3 x.py",
            "ls; python3 x.py",
            "ls || python3 x.py",
            "ls | python3 x.py",
            "ls\npython3 x.py",
            "ls\n# then\npython3 x.py",
            "(python3 x.py)",
            "echo $(python3 -c 1)",
            "echo `python3 -c 1`",
        ):
            with self.subTest(command=command):
                self.assertIsNotNone(python_run(command))

    def test_wrappers_and_assignments_are_read_through(self) -> None:
        for prefix in (
            "PYTHONPATH=.",
            "env",
            "env -i FOO=1",
            "env -u HOME",
            "sudo -u root",
            "exec",
            "command",
            "nohup",
            "time",
            "nice -n 5",
            "timeout 30",
            "timeout -s KILL 30",
            "xargs -n 1",
        ):
            with self.subTest(prefix=prefix):
                self.assertIsNotNone(python_run(f"{prefix} python3 x.py"))

    def test_nested_shells_and_eval_are_read_again(self) -> None:
        for command in ('bash -c "python3 x.py"', 'sh -lc "ls; python x.py"', "eval python3 x.py"):
            with self.subTest(command=command):
                self.assertIsNotNone(python_run(command))

    def test_powershell_paths_keep_their_backslashes(self) -> None:
        for command in (r"C:\Py\python.exe x.py", r"& C:\tools\py.exe -3 x.py", "python x.py"):
            with self.subTest(command=command):
                self.assertTrue(decide("PowerShell", {"command": command}).blocked)


class TestPythonThroughUvAndMentionsPass(unittest.TestCase):
    def test_uv_runs_pass(self) -> None:
        for command in (
            "uv run python -c 1",
            "uv run python3 x.py",
            "uv run -m unittest tests.x",
            "uv run --project . python x.py",
            "uvx ruff check .",
        ):
            with self.subTest(command=command):
                self.assertIsNone(python_run(command))

    def test_a_mentioned_interpreter_is_not_run(self) -> None:
        for command in (
            "which python3",
            "echo python",
            "ls # python3 x.py",
            "ls\n# python3 x.py\nls",
            "cat > x.sh <<'EOF'\npython3 x.py\nEOF",
            "git commit -m \"$(cat <<'EOF'\nrun python3 x.py\nEOF\n)\"",
            "pytest-free run",
            "pyright .",
        ):
            with self.subTest(command=command):
                self.assertIsNone(python_run(command))


class TestDecide(unittest.TestCase):
    def test_only_shell_tools_are_judged(self) -> None:
        command = {"command": "python3 x.py"}
        self.assertTrue(decide("Bash", command).blocked)
        self.assertTrue(decide("PowerShell", command).blocked)
        self.assertFalse(decide("Grep", command).blocked)

    def test_a_refusal_names_what_why_and_next(self) -> None:
        reason = decide("Bash", {"command": "python3 x.py"}).reason
        # what failed: the interpreter word
        self.assertIn("`python3`", reason)
        # why: the cited rule and the operator's ruling
        self.assertIn("AGENTS.md § Project Identity", reason)
        self.assertIn("RUN ALL PYTHON VIA UV", reason)
        # the governed next step: a runnable form and the operator's own escape
        self.assertIn("uv run python", reason)
        self.assertIn("! <command>", reason)

    def test_safe_mode_does_not_lower_it(self) -> None:
        with mock.patch("gzkit.mx.alarms.alarms_off", return_value=True):
            self.assertTrue(decide("Bash", {"command": "python3 x.py"}).blocked)

    def test_codex_shell_tools_are_refused_through_the_same_gate(self) -> None:
        for tool_name, key in (("Bash", "command"), ("exec_command", "cmd")):
            with self.subTest(tool_name=tool_name):
                output = hook_output(
                    {
                        "hook_event_name": "PreToolUse",
                        "tool_name": tool_name,
                        "tool_input": {key: "python3 x.py"},
                    }
                )
                self.assertEqual(output["hookSpecificOutput"]["permissionDecision"], "deny")
                self.assertIn("RUN ALL PYTHON VIA UV", json.dumps(output))


class TestGeneratedHookScript(unittest.TestCase):
    def _run(self, command: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "uv-python-gate.py"
            script.write_text(uv_python_gate_script(), encoding="utf-8")
            payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
            return subprocess.run(  # noqa: S603 - this interpreter, a generated script
                [sys.executable, str(script)],
                input=payload,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )

    def test_the_script_blocks_with_exit_two_and_prose(self) -> None:
        result = self._run("python3 x.py")
        self.assertEqual(result.returncode, 2)
        self.assertIn("BLOCKED", result.stderr)

    def test_the_script_admits_uv_run(self) -> None:
        result = self._run("uv run python x.py")
        self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
