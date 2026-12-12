r"""uv-Python gate: refuse a shell command that runs a Python interpreter outside uv.

``AGENTS.md`` § Project Identity: "always ``uv run`` for Python commands". The rule was
written and still broken: on 2026-12-12 an agent read a JSON file with a bare ``python3``,
and the operator ruled, verbatim, "RUN ALL PYTHON VIA UV" and asked for a hook. A bare
interpreter runs whatever Python the shell finds first, not the project's locked
environment, so its result says nothing about the environment gzkit runs in.

The verdict refuses a command when any simple command in it runs, as its program, a Python
interpreter: ``python``, ``python3``, ``python3.14``, ``python3.14t``, ``pythonw``, the
Windows launcher ``py``, by bare name or by path (``.venv/bin/python``, ``C:\...\python.exe``).
``uv run python …`` and ``uv run -m …`` pass, because their program is ``uv``.

What the reading follows: statements joined by ``;``, ``&&``, ``||``, ``&``, pipes and
newlines; ``(``, ``$(`` and backticks, whose contents are commands; comments, which are
not; heredoc bodies, which are data; leading ``NAME=value`` assignments; the wrappers
``env``, ``sudo``, ``doas``, ``exec``, ``command``, ``builtin``, ``nohup``, ``time``,
``nice``, ``timeout``, ``stdbuf`` and ``xargs``, with the options that take a value;
and ``bash``/``sh``/``zsh``/``dash``/``ksh`` ``-c`` strings and ``eval``, read again.

What it cannot see, by design: an interpreter a script or another program starts
(``make``, a shebang), a program name built at run time (``$PY``), and a command it cannot
tokenize (unbalanced quotes), which the shell rejects anyway. A command only mentioned as
an argument (``which python3``, ``echo python``) is not run, so it passes.

NOT a safe-mode alarm: the operator ruled it at the drydock level, so it is on at every
level and never consults :func:`gzkit.mx.alarms.alarms_off`.

Mode contract (`.gzkit/rules/mode-contract.md`):

* Behavior: ON at the operational condition, the hangar level and the drydock level.
* MEL: no level lowers it, so it carries no (M) bypass procedure. (O) limitation: the forms
  named above as out of its sight. Placard: the refusal prose. Restore: not applicable,
  never off. The operator's own ``! <command>`` is outside the hook.
* Self-test: its unit tests, ``tests/hooks/test_uv_python_gate.py``, run by ``gz check``
  whenever the gate or its tests change. No enforcement claim or guard canary, by the
  operator's ruling (2026-12-12, verbatim: "Remove the canaries, keep the hook lean").
"""

import re
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from gzkit.shell_reading import (
    PIPE,
    STATEMENT_SEPARATORS,
    normalize_statement_newlines,
    program_name,
    split_on,
    strip_heredocs,
    tokenize_shell,
)

__all__ = ["Verdict", "decide", "python_run"]

#: Every token that ends one simple command and begins another, a group or substitution
#: opening or closing included.
_SEPARATORS: frozenset[str] = STATEMENT_SEPARATORS | {PIPE, "|&", ";;", "(", ")"}
_PYTHON = re.compile(r"(?:python|pythonw)(?:\d+(?:\.\d+)*t?)?|py", re.IGNORECASE)
_ASSIGNMENT = re.compile(r"^[A-Za-z_]\w*=")
_SHELLS = frozenset({"bash", "sh", "zsh", "dash", "ksh"})
#: Wrappers that run the command after their own options, and the options of each that
#: take the next word as their value.
_WRAPPERS: dict[str, frozenset[str]] = {
    "env": frozenset({"-u", "--unset", "-C", "--chdir", "-S", "--split-string"}),
    "sudo": frozenset({"-u", "-g", "-C", "-D", "-R", "-h", "-p", "-r", "-t", "-U"}),
    "doas": frozenset({"-u", "-C"}),
    "exec": frozenset({"-a"}),
    "command": frozenset(),
    "builtin": frozenset(),
    "nohup": frozenset(),
    "time": frozenset({"-f", "-o", "--format", "--output"}),
    "nice": frozenset({"-n", "--adjustment"}),
    "timeout": frozenset({"-k", "--kill-after", "-s", "--signal"}),
    "stdbuf": frozenset({"-i", "-o", "-e"}),
    "xargs": frozenset({"-a", "-d", "-E", "-e", "-I", "-i", "-L", "-l", "-n", "-P", "-s"}),
}
#: Wrappers whose first operand is not the command: ``timeout``'s duration.
_LEADING_OPERANDS: dict[str, int] = {"timeout": 1}


class Verdict(BaseModel):
    """Whether a tool call is refused, and the guardrail prose when it is."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    blocked: bool = Field(..., description="True when the command runs Python outside uv")
    reason: str = Field("", description="Three-part guardrail prose when blocked")


def _is_python(word: str) -> bool:
    """Say whether a command word names a Python interpreter, by name or by path."""
    return _PYTHON.fullmatch(program_name(word)) is not None


def _peel(words: list[str]) -> list[str]:
    """Drop leading assignments and known wrappers with their options.

    Returns:
        The words from the program the simple command runs.

    """
    while words:
        if _ASSIGNMENT.match(words[0]):
            words = words[1:]
            continue
        wrapper = program_name(words[0])
        if wrapper not in _WRAPPERS:
            return words
        words = _skip_options(words[1:], _WRAPPERS[wrapper])
        words = words[_LEADING_OPERANDS.get(wrapper, 0) :]
    return words


def _skip_options(words: list[str], valued: frozenset[str]) -> list[str]:
    """Return *words* after a wrapper's options, each valued option's value included."""
    index = 0
    while index < len(words) and words[index].startswith("-") and words[index] != "-":
        if words[index] == "--":
            return words[index + 1 :]
        index += 2 if words[index] in valued else 1
    return words[index:]


def _nested(words: list[str]) -> str | None:
    """Return the command string a shell ``-c`` (``-lc``, ``-ec`` …) or ``eval`` runs, or None."""
    head = program_name(words[0])
    if head == "eval":
        return " ".join(words[1:])
    if head not in _SHELLS:
        return None
    for index, word in enumerate(words[1:-1], start=1):
        if word.startswith("-") and not word.startswith("--") and "c" in word[1:]:
            return words[index + 1]
    return None


def _for_powershell(command: str) -> str:
    r"""Rewrite a PowerShell command so the POSIX reading sees its words.

    PowerShell has no backslash escape, so a ``C:\...\python.exe`` path keeps its
    separators as ``/``; its escape and line-continuation character is the backtick,
    never a substitution, so it is dropped.

    Returns:
        The command with backslashes written as ``/`` and backticks removed.

    """
    return command.replace("\\", "/").replace("`", "")


def python_run(command: str, *, powershell: bool = False) -> str | None:
    """Return the Python interpreter word *command* runs outside uv, or None.

    Args:
        command: The shell command string the harness is about to run.
        powershell: Read it as a PowerShell command rather than a Bash one.

    Returns:
        The first interpreter word found in command position, or None.

    """
    kept, _ = strip_heredocs(command)
    kept = _for_powershell(kept) if powershell else kept.replace("`", " ; ")
    tokens = tokenize_shell(normalize_statement_newlines(kept))
    if tokens is None:
        return None
    for segment in split_on(tokens, _SEPARATORS):
        words = _peel([word for word in segment if word != "$"])
        if not words:
            continue
        if _is_python(words[0]):
            return words[0]
        inner = _nested(words)
        found = None if inner is None else python_run(inner, powershell=powershell)
        if found is not None:
            return found
    return None


def _block_prose(word: str) -> str:
    """Return the three-part guardrail prose for a refusal."""
    return (
        f"BLOCKED: this command runs Python as `{word}`, outside uv.\n"
        "Why: AGENTS.md § Project Identity says 'always `uv run` for Python commands'; a bare "
        "interpreter runs whatever Python the shell finds, not the project's locked environment "
        "(operator ruling 2026-12-12, verbatim: 'RUN ALL PYTHON VIA UV').\n"
        "Next: run it as `uv run python …` or `uv run -m <module>`, or use the `gz` verb that "
        "does the job; if it must run outside uv, stop and ask the operator, who can run it "
        "themselves with `! <command>`."
    )


def decide(tool_name: str, tool_input: dict[str, Any] | None = None) -> Verdict:
    """Decide whether a shell tool call runs a Python interpreter outside uv.

    Returns:
        A blocking Verdict with guardrail prose when it does; otherwise a non-blocking Verdict.

    """
    if tool_name not in {"Bash", "PowerShell"}:
        return Verdict(blocked=False)
    command = str((tool_input or {}).get("command", ""))
    word = python_run(command, powershell=tool_name == "PowerShell")
    if word is None:
        return Verdict(blocked=False)
    return Verdict(blocked=True, reason=_block_prose(word))
