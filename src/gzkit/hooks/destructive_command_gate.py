r"""Destructive-command gate: refuse a shell command that destroys what git cannot restore.

GHI #1423. The 2026-08-29 incident behind GHI #920 deleted a working repository, and
every gitignored file in it was lost for good. #920 closed the in-process cut (the NC
runner's ``rmtree``). This is the shell cut: an agent's own command. The verdict refuses,
before the harness runs it, a command that would

* delete recursively outside a temp root (``rm -r``/``-R``/``--recursive`` in any
  flag bundle; ``find`` with ``-delete`` or ``-exec rm``);
* delete untracked or ignored files outside a temp root (``git clean`` with
  ``-f``/``--force`` and without ``-n``/``--dry-run``);
* rewrite or delete remote history (``git push`` with ``--force``, ``-f``,
  ``--force-with-lease``, ``--force-if-includes``, ``--mirror``, ``--delete``/``-d``,
  ``--prune``, or a ``+refspec``/``:refspec``), unless it is a dry run.

A temp root is :func:`tempfile.gettempdir` and, off Windows, ``/tmp``; the session
scratchpad lives under one of them. A target must lie strictly INSIDE a root: deleting
the root itself is refused.

What the reading follows: statements joined by ``;``, ``&&``, ``||``, ``&``, pipes and
newlines; reserved words opening a command (``if``, ``then``, ``else``, ``elif``, ``do``,
``while``, ``until``, ``!``, ``{``, ``coproc``); ``cd`` and ``pushd`` (``popd`` leaves
the directory unknown); ``NAME=value`` assignments, ``export`` and ``declare``;
``$VAR``/``${VAR}``, and ``~`` and ``~+`` (from ``HOME`` and ``PWD``, also at the head of
an assigned value); ``$(...)`` and backtick substitutions outside single quotes
and backslash escapes, which are read as commands in their own right, and whose value is
known only for a plain ``mktemp`` (a temp path); the wrappers ``uv run``, ``sudo``,
``doas``, ``env``, ``nohup``, ``time``, ``nice``, ``command``, ``exec``, ``builtin`` and
``xargs`` (whose targets arrive on stdin, so they are unknown); ``bash``/``sh``/``zsh``/
``dash``/``ksh`` ``-c`` strings and ``eval``, read recursively; heredoc bodies, which are
data when their marker is outside quotes and their terminator line is present, though an
unquoted delimiter's body still runs its substitutions (a here-string ``<<<`` is not a
heredoc).

How it treats state, by over-approximation rather than simulation (GHI #1423, after three
reviews found the simulation leaking): a ``cd`` or assignment counts for a later command
only when bash certainly carries it there. That is an unconditional assignment, or a
change earlier in an ``&&`` chain the later command needs to have succeeded. Every other
change makes the directory or variable unknown: anything in a compound command (a child
shell, a group, a branch, a pipeline, a background job), a change after ``||``, and a
``cd`` once its ``&&`` chain ends, since a ``cd`` that failed leaves the commands after
``;`` running where they were. A ``-c`` child trusts no variable, since ``sudo`` and
``env -i`` reset them. A builtin that can assign or move unmodelled (``unset``, ``read``,
``source``/``.``, ``mapfile``/``readarray``, ``let``, ``getopts``, ``printf -v``,
``declare -n``, ``wait -p``) makes every directory and variable unknown, the hook's own
environment fallback included; only a builtin can change the shell's own state. A wrapper
that moves its command (``env -C``/``--chdir``, ``sudo -D``/``-R``) leaves that command's
directory unknown. ``PWD`` and ``OLDPWD`` never fall back to the hook's environment, and a
relative ``cd`` under ``CDPATH`` lands somewhere unknown. Any other tilde prefix (``~-``,
``~N``, ``~user``) and a ``:~`` inside an assigned value are unknown; on Windows so is a
path with a root but no drive (``/x``, read by Git Bash against its mount table) or a
drive but no root (``C:x``). A target the reading cannot resolve is refused: an unknown
target is not a temp one, and a command the reading cannot finish is refused too. The
prices are a refused in-temp relative delete written in compound form, such as
``(cd <tmp> && rm -rf build)``, a refused delete under a named user's home, and, on
Windows, a refused delete written in Git Bash's own form (``/c/...``, ``/tmp/...``); an
absolute path is admitted.

How it finds the command, by the same over-approximation: the known wrappers' options
are read as getopt reads them (in ``sudo -Hu git``, ``-u`` takes ``git``); after them the
command is normally the first word. When a word naming ``rm``, ``find``, ``git``, a
shell or ``eval`` stands later instead, a wrapper the gate does not know is in front
(``timeout 30``, ``flock /var/lock/git``), and every such word is read as a possible
command, the first refusal winning. Every word before a candidate is taken as a wrapper
that may run it elsewhere and may supply its targets. The price: a bare mention reads
as the command (``echo rm -rf build`` is refused), and behind an unknown wrapper so does
a ``git rm`` subcommand (``timeout 30 git rm -r dir``); a quoted string is one word.

What it cannot see, by design: a deletion inside another interpreter (``python -c``
calling ``shutil.rmtree``, a script file), which stays #920's cut; PowerShell's
``Remove-Item``; and a command it cannot tokenize (unbalanced quotes), which the shell
rejects anyway.

NOT a safe-mode alarm. ``docs/governance/safe-mode-doctrine.md`` § The instruments item 5:
"damage that cannot be undone and the rules that define gzkit stay alarms". The hook
adapters therefore never consult :func:`gzkit.mx.alarms.alarms_off`.

Mode contract (`.gzkit/rules/mode-contract.md`):

* Behavior: ON at the operational condition, the hangar level and the drydock level.
* MEL: no level lowers it, so it carries no (M) bypass procedure. (O) limitation: the forms
  named above as out of its sight. Placard: the refusal prose. Restore: not applicable,
  never off. The operator's own ``! <command>`` is outside the hook and is the sanctioned
  way past it.
* Self-test: the ``destructive-command-outside-temp-refused`` and
  ``destructive-command-inside-temp-admitted`` negative controls
  (:mod:`gzkit.hooks.destructive_command_claims`), run by the enforcement floor in every
  ``gz check``.
"""

import os
import re
import tempfile
from pathlib import Path, PureWindowsPath
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from gzkit.shell_reading import (
    PIPE,
    STATEMENT_SEPARATORS,
    normalize_statement_newlines,
    program_name,
    strip_uv_run,
    tokenize_shell,
)

__all__ = ["Verdict", "decide", "destructive_reason", "temp_roots"]

#: Every token that ends one simple command and begins another.
_COMMAND_SEPARATORS: frozenset[str] = STATEMENT_SEPARATORS | {PIPE, "|&", ";;"}

_OPEN = "("
_CLOSE = ")"
_SUBSTITUTION = "__gz_substitution_{}__"
_SUBSTITUTION_PATTERN = re.compile(r"__gz_substitution_(\d+)__")
_VARIABLE = re.compile(r"\$(?:\{(\w+)\}|(\w+))")
_ASSIGNMENT = re.compile(r"^([A-Za-z_]\w*)=(.*)$", re.DOTALL)
_HEREDOC = re.compile(r"(?<!<)<<-?(?!<)\s*(['\"]?)([A-Za-z_][\w.-]*)\1")
_REDIRECTION_CHARS = frozenset("<>&|")
_CONTROL_CHARS = frozenset("();&|")
#: Longest first, so a run is split into the operators the shell would read.
_CONTROL_OPERATORS = ("&&", "||", "|&", ";;", "(", ")", ";", "&", "|")

_SHELLS = frozenset({"bash", "sh", "zsh", "dash", "ksh"})
_DECLARERS = frozenset({"export", "local", "declare", "readonly", "typeset"})
_PLAIN_WRAPPERS = frozenset({"nohup", "exec", "builtin", "command", "time"})
#: Reserved words that may open a command position; the command after them is still read.
_RESERVED_HEADS = frozenset(
    {"if", "then", "else", "elif", "do", "while", "until", "!", "{", "coproc"}
)
#: A command holding any of these is compound: a child shell, a group or a branch may run
#: or not, so no ``cd`` or assignment in it is trusted by the commands after it.
_COMPOUND_WORDS = frozenset(
    {"&", PIPE, "|&", "(", ")", "{", "}", "!", "if", "then", "else", "elif", "fi", "for"}
    | {"while", "until", "do", "done", "case", "esac", "select", "coproc", "function"}
)
_AND_THEN = "&&"
_OR_ELSE = "||"
#: The value of a variable the reading cannot be sure of; it never expands to a path.
_UNKNOWN = "$?"
#: The value of a readonly ``PWD`` or ``OLDPWD``: unknown, and no later ``cd`` resets it.
_PINNED = "$!"
_SHELL_DIRECTORIES = frozenset({"PWD", "OLDPWD"})
_DIRECTORY_CHANGERS = frozenset({"cd", "pushd", "popd"})
#: Wrapper options that consume the next word as their value.
_VALUED_OPTIONS: dict[str, frozenset[str]] = {
    "sudo": frozenset({"-u", "-g", "-C", "-D", "-h", "-p", "-r", "-t", "-U", "-R"})
    | {"--user", "--group", "--close-from", "--chdir", "--host", "--prompt", "--role"}
    | {"--type", "--other-user", "--chroot", "--command-timeout"},
    "doas": frozenset({"-u", "-C"}),
    "env": frozenset({"-u", "-C", "-S", "--unset", "--chdir", "--split-string"}),
    "nice": frozenset({"-n", "--adjustment"}),
    "xargs": frozenset({"-I", "-n", "-P", "-L", "-s", "-d", "-E", "-a", "-J", "-R", "-S"})
    | {"--arg-file", "--delimiter", "--max-args", "--max-procs", "--max-lines", "--max-chars"}
    | {"--eof", "--process-slot-var"},
}
#: Wrapper options that run the wrapped command in another directory (or root).
_CHDIR_OPTIONS = frozenset({"-C", "--chdir", "-D", "-R", "--chroot"})
#: The same flags as letters, so a bundle (``env -iC dir``) is read as moving too.
_CHDIR_LETTERS = frozenset("CDR")
#: The programs whose targets the gate reads, and those it finds wherever they stand: a
#: nested shell or ``eval`` behind a wrapper the gate misreads still has its string read.
_TARGET_PROGRAMS = frozenset({"rm", "find", "git"})
_FOUND_PROGRAMS = _TARGET_PROGRAMS | _SHELLS | {"eval"}
#: Builtins that can assign a variable or move the directory in ways the reading does not
#: model; after one, every directory and variable is unknown. Only a builtin can change the
#: shell's own state: an external program cannot.
_STATE_BUILTINS = frozenset(
    {"unset", "read", "source", ".", "mapfile", "readarray", "let", "getopts"}
)
_GIT_VALUED_GLOBALS = frozenset(
    {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--super-prefix", "--config-env"}
)
_PUSH_DESTRUCTIVE_LONG = frozenset(
    {"--force", "--force-if-includes", "--mirror", "--delete", "--prune"}
)
_PUSH_DESTRUCTIVE_SHORT = frozenset("fd")
_MKTEMP_SAFE_OPTIONS = frozenset({"-d", "-q", "-u", "--directory", "--quiet", "--dry-run"})
_FIND_EXEC = frozenset({"-exec", "-execdir", "-ok", "-okdir"})


class Verdict(BaseModel):
    """Gate decision for one tool call. ``blocked`` is the whole contract."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    blocked: bool = Field(..., description="True when the tool call must be refused")
    reason: str = Field(default="", description="Three-part guardrail prose; empty when allowed")


def temp_roots() -> tuple[Path, ...]:
    """Return the resolved temp roots a destructive target may lie inside.

    Returns:
        The real path of :func:`tempfile.gettempdir` and, off Windows, of ``/tmp``.

    """
    roots = {Path(os.path.realpath(tempfile.gettempdir()))}
    if os.name != "nt":
        roots.add(Path(os.path.realpath("/tmp")))  # noqa: S108 - a root to admit, not to write
    return tuple(sorted(roots))


def _inside_temp(target: Path) -> bool:
    """Return True when *target* lies strictly inside a temp root (never the root itself)."""
    return any(root != target and root in target.parents for root in temp_roots())


class _Reading(BaseModel):
    """What the reading knows while it walks one command string (mutable as it walks)."""

    model_config = ConfigDict(extra="forbid")

    cwd: Path | None = Field(..., description="Directory the next command runs in; None if unknown")
    env: dict[str, str] = Field(default_factory=dict, description="Assignments seen so far")
    inherits_environment: bool = Field(
        default=True,
        description="False in a shell's -c child, where sudo or env -i may reset every variable",
    )
    substitutions: dict[str, Path | None] = Field(
        default_factory=dict, description="Placeholder word to its known value, None if unknown"
    )


# ---------------------------------------------------------------------------
# Pre-tokenizing passes: heredoc bodies are data; substitutions are commands.
# ---------------------------------------------------------------------------


def _terminator(lines: list[str], start: int, delimiter: str) -> int | None:
    """Return the index of the line that ends a heredoc opened before *start*, or None."""
    return next((i for i in range(start, len(lines)) if lines[i].strip() == delimiter), None)


def _heredoc_marker(line: str) -> re.Match[str] | None:
    """Return the first heredoc marker on *line* that is outside quotes, or None."""
    for match in _HEREDOC.finditer(line):
        quote: str | None = None
        for char in line[: match.start()]:
            quote = _next_quote(quote, char)
        if quote is None:
            return match
    return None


def _strip_heredocs(command: str) -> tuple[str, list[str]]:
    """Remove each heredoc body whose terminator line is present; a body is data.

    A marker with no terminator (``$((1<<n))``, a quoted ``<<EOF``) removes nothing. An
    unquoted delimiter's body still runs its ``$(...)`` and backtick substitutions, so
    those bodies are returned for reading.

    Returns:
        The command without the removed bodies, and the bodies of unquoted heredocs.

    """
    lines = command.split("\n")
    kept: list[str] = []
    bodies: list[str] = []
    index = 0
    while index < len(lines):
        kept.append(lines[index])
        index += 1
        match = _heredoc_marker(kept[-1])
        end = None if match is None else _terminator(lines, index, match.group(2))
        if match is None or end is None:
            continue
        if not match.group(1):
            bodies.append("\n".join(lines[index:end]))
        index = end + 1
    return "\n".join(kept), bodies


def _body_substitutions(body: str) -> list[str]:
    """Return the substitutions an unquoted heredoc body runs (its quotes are literal)."""
    found: list[str] = []
    index = 0
    while index < len(body):
        if body[index] == "\\":
            index += 2
            continue
        hit = _substitution_at(body, index)
        if hit is None or hit[1] < 0:
            index += 1
            continue
        found.append(hit[0])
        index = hit[1]
    return found


def _substitution_end(command: str, start: int) -> int:
    """Return the index just past the ``)`` closing the ``$(`` opened at *start*, or -1."""
    depth = 0
    quote: str | None = None
    index = start
    while index < len(command):
        char = command[index]
        if quote is not None:
            quote = None if char == quote else quote
        elif char in "'\"":
            quote = char
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return index + 1
        index += 1
    return -1


def _substitution_at(command: str, index: int) -> tuple[str, int] | None:
    """Return (inner command, end index) for a substitution opening at *index*.

    Returns:
        None when no substitution opens at *index*; an end of -1 when one opens and never
        closes.

    """
    if command.startswith("$(", index):
        end = _substitution_end(command, index + 1)
        return (command[index + 2 : end - 1], end) if end >= 0 else ("", -1)
    if command[index] == "`":
        end = command.find("`", index + 1)
        return (command[index + 1 : end], end + 1) if end >= 0 else ("", -1)
    return None


def _next_quote(quote: str | None, char: str) -> str | None:
    """Return the quote state after *char*: a quote opens only outside quotes, closes itself."""
    if quote is None:
        return char if char in "'\"" else None
    return None if char == quote else quote


def _lift_substitutions(command: str, first: int = 0) -> tuple[str, list[str]] | None:
    """Replace each ``$(...)`` and backtick span with a placeholder word.

    Returns:
        The rewritten command and the inner commands in placeholder order; None when a
        substitution never closes (the shell would reject the command).

    """
    out: list[str] = []
    inner: list[str] = []
    quote: str | None = None
    index = 0
    while index < len(command):
        char = command[index]
        if char == "\\" and quote != "'":
            out.append(command[index : index + 2])
            index += 2
            continue
        found = None if quote == "'" else _substitution_at(command, index)
        if found is None:
            quote = _next_quote(quote, char)
            out.append(char)
            index += 1
            continue
        text, end = found
        if end < 0:
            return None
        inner.append(text)
        out.append(_SUBSTITUTION.format(first + len(inner) - 1))
        index = end
    return "".join(out), inner


def _mktemp_value(inner: str) -> Path | None:
    """Return a temp path when *inner* is a plain ``mktemp``; otherwise None (unknown)."""
    tokens = tokenize_shell(inner.strip())
    if tokens is None or not tokens or program_name(tokens[0]) != "mktemp":
        return None
    for word in tokens[1:]:
        unsafe_option = word.startswith("-") and word not in _MKTEMP_SAFE_OPTIONS | {"-t"}
        if "/" in word or unsafe_option:
            return None
    return Path(os.path.realpath(tempfile.gettempdir())) / "mktemp"


# ---------------------------------------------------------------------------
# Resolution of one word to a filesystem path.
# ---------------------------------------------------------------------------


def _variable_value(match: re.Match[str], reading: _Reading) -> str:
    """Return a variable's value, or a ``$``-bearing word when the reading cannot know it.

    A value the command assigned comes first: bash expands ``$PWD`` and ``~+`` from the
    ``PWD`` variable, which an assignment changes and ``cd`` resets. Unassigned, ``PWD``
    is the directory the reading follows and ``OLDPWD`` is unknown; neither falls back to
    the hook's environment. Any other unrecorded name falls back to it only while the
    reading still inherits it.

    Returns:
        The value, or a word still holding ``$`` when the value cannot be known.

    """
    name = match.group(1) or match.group(2)
    if name in reading.env:
        return reading.env[name]
    if name in {"PWD", "OLDPWD"}:
        return str(reading.cwd) if name == "PWD" and reading.cwd is not None else _UNKNOWN
    return os.environ.get(name, match.group(0)) if reading.inherits_environment else _UNKNOWN


def _expand_tilde(word: str, reading: _Reading) -> str | None:
    """Replace *word*'s leading tilde prefix as bash would; None when the reading cannot know it.

    Bash reads ``~`` from the shell's ``HOME`` (never ``USERPROFILE``) and ``~+`` from
    ``PWD``. ``~-`` (``OLDPWD``), ``~N`` (the directory stack) and ``~user`` (the password
    database) are not followed, so they are unknown.

    Returns:
        *word* with its tilde prefix replaced, *word* itself when it has none, or None.

    """
    if not word.startswith("~"):
        return word
    prefix, slash, rest = word[1:].partition("/")
    name = {"": "HOME", "+": "PWD"}.get(prefix)
    if name is None:
        return None
    value = _VARIABLE.sub(lambda match: _variable_value(match, reading), "${" + name + "}")
    return None if "$" in value else value + slash + rest


def _expand(word: str, reading: _Reading) -> str | None:
    """Expand ``~``, variables and known substitutions in *word*; None when any is unknown."""
    tilde = _expand_tilde(word, reading)
    if tilde is None:
        return None
    word = _VARIABLE.sub(lambda match: _variable_value(match, reading), tilde)
    if "$" in word:
        return None
    for match in _SUBSTITUTION_PATTERN.finditer(word):
        value = reading.substitutions.get(match.group(0))
        if value is None:
            return None
        word = word.replace(match.group(0), str(value))
    return word


def _read_differently_on_windows(path: str) -> bool:
    """Return True on Windows when Git Bash and Python may read *path* differently.

    Git Bash reads a root without a drive (``/x``) against its own mount table, and a
    drive without a root (``C:x``) against a per-drive directory the gate cannot see.

    Returns:
        True when the path lacks exactly one of a drive and a root, on Windows only.

    """
    if os.name != "nt":
        return False
    pure = PureWindowsPath(path)
    return bool(pure.drive) != bool(pure.root)


def _resolve(word: str, reading: _Reading, base: Path | None = None) -> Path | None:
    """Return the real path *word* names, or None when the reading cannot know it."""
    expanded = _expand(word, reading)
    if expanded is None or not expanded or _read_differently_on_windows(expanded):
        return None
    path = Path(expanded)
    if not path.is_absolute():
        anchor = base if base is not None else reading.cwd
        if anchor is None:
            return None
        path = anchor / path
    return Path(os.path.realpath(path))


def _first_outside(words: list[str], reading: _Reading, base: Path | None = None) -> str | None:
    """Return the first word that does not resolve strictly inside a temp root."""
    for word in words:
        target = _resolve(word, reading, base)
        if target is None or not _inside_temp(target):
            return word
    return None


# ---------------------------------------------------------------------------
# Simple-command readers.
# ---------------------------------------------------------------------------


def _drop_redirections(words: list[str]) -> list[str]:
    """Remove redirection operators, their operands and a leading fd number."""
    kept: list[str] = []
    skip = False
    for word in words:
        if skip:
            skip = False
            continue
        if word and set(word) <= _REDIRECTION_CHARS:
            if kept and kept[-1].isdigit():
                kept.pop()
            skip = True
            continue
        kept.append(word)
    return kept


def _unwrap(words: list[str]) -> tuple[list[str], bool, bool]:
    """Strip reserved words, prefix assignments and wrapper programs.

    Returns:
        The wrapped command, whether its arguments arrive on stdin, and whether a wrapper
        runs it in another directory (``env -C``, ``sudo -D``).

    """
    from_stdin = False
    moves = False
    while words:
        words = strip_uv_run(words)
        while words and (_ASSIGNMENT.match(words[0]) or words[0] in _RESERVED_HEADS):
            words = words[1:]
        head = program_name(words[0]) if words else ""
        if head in _PLAIN_WRAPPERS or head in _VALUED_OPTIONS:
            from_stdin = from_stdin or head == "xargs"
            rest = _skip_options(words[1:], _VALUED_OPTIONS.get(head, frozenset()))
            moves = moves or _moves_directory(words[1 : len(words) - len(rest)])
            words = rest
            continue
        break
    return words, from_stdin, moves


def _moves_directory(options: list[str]) -> bool:
    """Return True when a wrapper's options run the wrapped command elsewhere."""
    return any(
        word in _CHDIR_OPTIONS
        or word.startswith("--chdir=")
        or bool(set(_short_flags(word)) & _CHDIR_LETTERS)
        for word in options
    )


def _skip_options(words: list[str], valued: frozenset[str]) -> list[str]:
    """Drop leading options (and a valued option's value) and ``NAME=value`` words."""
    index = 0
    while index < len(words):
        word = words[index]
        if word in valued or _bundle_takes_next(word, valued):
            index += 2
            continue
        if word.startswith("-") or _ASSIGNMENT.match(word):
            index += 1
            continue
        break
    return words[index:]


def _bundle_takes_next(word: str, valued: frozenset[str]) -> bool:
    """Return True when a short-option bundle ends in an option whose value is the next word.

    As getopt reads ``-Hu git``: ``-H`` is a flag and ``-u`` takes a value; nothing
    follows it in the bundle, so the value is the next word. In ``-uroot`` the value is
    attached, and the next word is the program.

    Returns:
        True when the bundle's first value-taking option is its last letter.

    """
    letters = _short_flags(word)
    for position, letter in enumerate(letters):
        if f"-{letter}" in valued:
            return position == len(letters) - 1
    return False


def _short_flags(word: str) -> str:
    """Return the letters of a single-dash flag bundle, or '' for anything else."""
    return word[1:] if word.startswith("-") and not word.startswith("--") else ""


def _read_rm(args: list[str], reading: _Reading, *, from_stdin: bool) -> str | None:
    """Return a refusal reason for a recursive ``rm`` outside a temp root."""
    recursive = False
    targets: list[str] = []
    options_done = False
    for word in args:
        if not options_done and word == "--":
            options_done = True
        elif not options_done and word == "--recursive":
            recursive = True
        elif not options_done and word.startswith("-") and word != "-":
            recursive = recursive or bool(set(_short_flags(word)) & {"r", "R"})
        else:
            targets.append(word)
    if not recursive:
        return None
    if from_stdin:
        return "a recursive `rm` whose targets arrive on stdin, which the gate cannot read"
    outside = _first_outside(targets, reading)
    return None if outside is None else f"a recursive `rm` of `{outside}`, outside a temp root"


def _read_find(args: list[str], reading: _Reading) -> str | None:
    """Return a refusal reason for a deleting ``find`` rooted outside a temp root."""
    index = 0
    while index < len(args) and args[index] in {"-H", "-L", "-P"}:
        index += 1
    paths: list[str] = []
    while index < len(args) and not args[index].startswith(("-", "(", "!")):
        paths.append(args[index])
        index += 1
    expression = args[index:]
    deletes = "-delete" in expression or any(
        word in _FIND_EXEC
        and position + 1 < len(expression)
        and program_name(expression[position + 1]) == "rm"
        for position, word in enumerate(expression)
    )
    if not deletes:
        return None
    outside = _first_outside(paths or ["."], reading)
    return None if outside is None else f"a deleting `find` over `{outside}`, outside a temp root"


def _git_subcommand(args: list[str], reading: _Reading) -> tuple[str, list[str], Path | None]:
    """Skip git's global options; return (subcommand, its args, the directory it runs in)."""
    directory = reading.cwd
    index = 0
    while index < len(args) and args[index].startswith("-"):
        word = args[index]
        if word in _GIT_VALUED_GLOBALS and index + 1 < len(args):
            if word == "-C":
                directory = _resolve(args[index + 1], reading, directory)
            index += 2
            continue
        index += 1
    if index >= len(args):
        return "", [], directory
    return args[index], args[index + 1 :], directory


def _read_git_push(args: list[str]) -> str | None:
    """Return a refusal reason for a history-rewriting or deleting ``git push``."""
    if "--dry-run" in args or any("n" in _short_flags(word) for word in args):
        return None
    for word in args:
        long_form = word.split("=", 1)[0]
        if long_form in _PUSH_DESTRUCTIVE_LONG or long_form == "--force-with-lease":
            return f"a `git push {word}`, which rewrites or deletes remote history"
        if set(_short_flags(word)) & _PUSH_DESTRUCTIVE_SHORT:
            return f"a `git push {word}`, which rewrites or deletes remote history"
        if not word.startswith("-") and word.startswith(("+", ":")) and len(word) > 1:
            return f"a `git push` of refspec `{word}`, which rewrites or deletes remote history"
    return None


def _read_git_clean(args: list[str], reading: _Reading, directory: Path | None) -> str | None:
    """Return a refusal reason for a deleting ``git clean`` outside a temp root."""
    flags = {word for word in args if word.startswith("--")}
    letters = {letter for word in args for letter in _short_flags(word)}
    if "--dry-run" in flags or "n" in letters:
        return None
    if "--force" not in flags and "f" not in letters:
        return None
    pathspecs = [word for word in args if not word.startswith("-")]
    if directory is None:
        return "a `git clean` in a directory the gate could not follow"
    outside = _first_outside(pathspecs or ["."], reading, directory)
    if outside is None:
        return None
    return f"a `git clean` of `{outside}`, deleting untracked files git cannot restore"


def _read_git(args: list[str], reading: _Reading) -> str | None:
    """Return a refusal reason for a destructive ``git`` subcommand."""
    subcommand, rest, directory = _git_subcommand(args, reading)
    if subcommand == "push":
        return _read_git_push(rest)
    if subcommand == "clean":
        return _read_git_clean(rest, reading, directory)
    return None


def _read_cd(head: str, args: list[str], reading: _Reading) -> None:
    """Follow a ``cd`` or ``pushd``; ``popd`` and anything unfollowable leave it unknown.

    Bash expands the operand first, with any ``PWD`` the command assigned, and then resets
    ``PWD`` and ``OLDPWD``, so an assigned value of either stops counting after the move.
    Dropping them is a change :func:`_state_changes` sees, so a move bash may not carry
    leaves them unknown rather than back at the directory the reading follows.
    """
    reading.cwd = _cd_target(head, args, reading)
    for name in _SHELL_DIRECTORIES:
        if reading.env.get(name) != _PINNED:
            reading.env.pop(name, None)


def _cd_target(head: str, args: list[str], reading: _Reading) -> Path | None:
    """Return where a ``cd`` or ``pushd`` lands, or None when the reading cannot know it."""
    operands = [word for word in args if not word.startswith("-") or word == "-"]
    rotates = head == "pushd" and ("-n" in args or not operands or operands[0].startswith("+"))
    if head == "popd" or rotates:
        return None
    if not operands:
        return _resolve("~", reading)
    if operands[0] == "-" or _searches_cdpath(operands[0], reading):
        return None
    return _resolve(operands[0], reading)


def _searches_cdpath(operand: str, reading: _Reading) -> bool:
    """Return True when a ``cd`` operand may resolve against ``CDPATH``, not the cwd."""
    if operand.startswith(("/", ".", "~")) or (os.name == "nt" and PureWindowsPath(operand).drive):
        return False
    inherited = os.environ.get("CDPATH") if reading.inherits_environment else None
    return bool(reading.env.get("CDPATH", inherited))


def _record_assignments(words: list[str], reading: _Reading) -> None:
    """Record ``NAME=value`` words into the reading's variables."""
    for word in words:
        match = _ASSIGNMENT.match(word)
        if match is not None:
            reading.env[match.group(1)] = _assigned_value(match.group(2), reading)


def _assigned_value(value: str, reading: _Reading) -> str:
    """Return *value* as bash assigns it: a leading tilde expands now, at assignment.

    Returns:
        The value, or a ``$``-bearing word when a tilde in it cannot be known.

    """
    if ":~" in value:
        return _UNKNOWN
    expanded = _expand_tilde(value, reading)
    return _UNKNOWN if expanded is None else expanded


def _child_reading(reading: _Reading) -> _Reading:
    """Return what the reading may assume in a shell's ``-c`` child: its directory only.

    A new process receives exported names, but ``sudo`` resets them and ``env -i`` clears
    them, and the wrappers are not modelled that finely: no variable is trusted there.

    Returns:
        A reading with the parent's directory and substitutions and no variables.

    """
    return _Reading(
        cwd=reading.cwd,
        substitutions=dict(reading.substitutions),
        inherits_environment=False,
    )


def _read_simple(words: list[str], reading: _Reading) -> str | None:
    """Return a refusal reason for one simple command, updating the reading as it goes."""
    words = _drop_redirections(words)
    if words and all(_ASSIGNMENT.match(word) for word in words):
        _record_assignments(words, reading)
        return None
    words, from_stdin, moves = _unwrap(words)
    if not words:
        return None
    head, args = program_name(words[0]), words[1:]
    if _changes_state(head, args) or head in _DECLARERS | _DIRECTORY_CHANGERS:
        _apply_state(head, args, reading)
        return None
    return _read_first_target(words, reading, moves=moves, from_stdin=from_stdin)


def _read_first_target(
    words: list[str], reading: _Reading, *, moves: bool, from_stdin: bool
) -> str | None:
    """Read the word naming a program the gate reads, wherever it stands.

    After the wrappers the gate knows, the command is normally the first word. When it
    is not, a wrapper the gate does not know (``timeout 30``, ``flock /var/lock/git``)
    stands in front, and any later word naming a program may be the command: every one
    is read, and the first refusal wins. Every word before a candidate is taken as a
    wrapper that may run it elsewhere and may supply its targets.

    Returns:
        The first refusal reason among the candidates, or None when none refuses.

    """
    found = [i for i, word in enumerate(words) if program_name(word) in _FOUND_PROGRAMS]
    for position in found[:1] if found[:1] == [0] else found:
        reason = _read_candidate(words, position, reading, moves=moves, from_stdin=from_stdin)
        if reason is not None:
            return reason
    return None


def _read_candidate(
    words: list[str], position: int, reading: _Reading, *, moves: bool, from_stdin: bool
) -> str | None:
    """Read ``words[position]`` as the command, the words before it as wrappers.

    Returns:
        The candidate's refusal reason, or None when it is admitted.

    """
    head, rest = program_name(words[position]), words[position + 1 :]
    wrapped = position > 0
    target_reading = _moved(reading) if moves or wrapped else reading
    if head in _SHELLS or head == "eval":
        return _read_nested(head, rest, target_reading)
    bare = all(item.startswith("-") for item in rest)
    return _read_target(head, rest, target_reading, from_stdin=from_stdin or (wrapped and bare))


def _apply_state(head: str, args: list[str], reading: _Reading) -> None:
    """Record what a state-changing command does: lose all state, assign, or move."""
    if _changes_state(head, args):
        _lose_state(reading)
    elif head in _DECLARERS:
        _record_assignments(args, reading)
        _pin_readonly(head, args, reading)
    else:
        _read_cd(head, args, reading)


def _pin_readonly(head: str, args: list[str], reading: _Reading) -> None:
    """Pin a ``PWD`` or ``OLDPWD`` a declaration makes readonly.

    Checked in bash: with ``PWD`` readonly, ``cd`` still moves and exits 0, but ``PWD``
    keeps its value, so ``~+`` and ``$PWD`` stop following the directory. A pin survives
    being forgotten or lost with all state; the price is that a pin made in a child shell
    is still refused after it.
    """
    readonly = head == "readonly" or any(word.startswith("-") and "r" in word[1:] for word in args)
    if not readonly:
        return
    for word in args:
        name = word.partition("=")[0]
        if name in _SHELL_DIRECTORIES:
            reading.env[name] = _PINNED


def _moved(reading: _Reading) -> _Reading:
    """Return a copy of *reading* for a command a wrapper runs in another directory."""
    moved = reading.model_copy(deep=True)
    moved.cwd = None
    return moved


def _read_target(head: str, args: list[str], reading: _Reading, *, from_stdin: bool) -> str | None:
    """Return a refusal reason for a command the gate reads targets of; None for others."""
    readers = {
        "rm": lambda: _read_rm(args, reading, from_stdin=from_stdin),
        "find": lambda: _read_find(args, reading),
        "git": lambda: _read_git(args, reading),
    }
    reader = readers.get(head)
    return reader() if reader is not None else None


def _changes_state(head: str, args: list[str]) -> bool:
    """Return True for a builtin that can change variables or the directory unmodelled."""
    letters = {letter for word in args for letter in _short_flags(word)}
    return (
        head in _STATE_BUILTINS
        or (head == "printf" and "v" in letters)
        or (head in {"declare", "typeset", "local"} and "n" in letters)
        or (head == "wait" and "p" in letters)
    )


def _lose_state(reading: _Reading) -> None:
    """Make every directory and variable unknown, the environment fallback included."""
    reading.cwd = None
    reading.env = {name: _still_unknown(value) for name, value in reading.env.items()}
    reading.inherits_environment = False


def _still_unknown(value: str) -> str:
    """Return the unknown a value becomes: a pinned one stays pinned."""
    return _PINNED if value == _PINNED else _UNKNOWN


def _read_nested(head: str, args: list[str], reading: _Reading) -> str | None:
    """Read an ``eval`` string or a shell's ``-c`` string as a command of its own.

    ``eval`` runs in this shell, so its ``cd`` and assignments persist; a shell's ``-c``
    string runs in a new process, read against :func:`_child_reading`.

    Returns:
        The nested command's refusal reason, or None when it is admitted or absent.

    """
    if head == "eval":
        return _read_command(" ".join(args), reading)
    for position, word in enumerate(args):
        if "c" in _short_flags(word) and position + 1 < len(args):
            return _read_command(args[position + 1], _child_reading(reading))
    return None


# ---------------------------------------------------------------------------
# The walk over one command string.
# ---------------------------------------------------------------------------


def _explode(tokens: list[str]) -> list[str]:
    """Split control-operator runs ``shlex`` glued together (``);``, ``)&&``) into operators."""
    out: list[str] = []
    for word in tokens:
        if not word or not set(word) <= _CONTROL_CHARS or word in _COMMAND_SEPARATORS:
            out.append(word)
            continue
        index = 0
        while index < len(word):
            operator = next(op for op in _CONTROL_OPERATORS if word.startswith(op, index))
            out.append(operator)
            index += len(operator)
    return out


def _is_find(words: list[str]) -> bool:
    """Return True when the command being gathered is a ``find`` (its parens are its own)."""
    stripped = strip_uv_run(words)
    return bool(stripped) and program_name(stripped[0]) == "find"


def _belongs_to_find(word: str, words: list[str], depth: int) -> bool:
    """Return True when a paren is ``find``'s own grouping, not the shell's subshell."""
    if not _is_find(words):
        return False
    return word == _OPEN or (word == _CLOSE and depth > 0)


def _commands(tokens: list[str]) -> list[tuple[list[str], str | None]]:
    """Group the tokens into simple commands, each with the operator that ended it.

    Returns:
        ``(words, ended_by)`` pairs in order; ``ended_by`` is a separator, a paren, or None
        for the last command.

    """
    commands: list[tuple[list[str], str | None]] = []
    words: list[str] = []
    find_depth = 0
    for word in tokens:
        if _belongs_to_find(word, words, find_depth):
            find_depth += 1 if word == _OPEN else -1
            words.append(word)
        elif word == _OPEN and words:
            words.append(word)
        elif word in _COMMAND_SEPARATORS or word in {_OPEN, _CLOSE}:
            commands.append((words, word))
            words, find_depth = [], 0
        else:
            words.append(word)
    commands.append((words, None))
    return commands


def _state_changes(reading: _Reading, before: _Reading) -> tuple[bool, set[str]]:
    """Return whether the directory moved, and which variables changed or went, since *before*."""
    names = {
        name
        for name in reading.env.keys() | before.env.keys()
        if reading.env.get(name) != before.env.get(name)
    }
    return reading.cwd != before.cwd, names


def _forget(reading: _Reading, changes: tuple[bool, set[str]]) -> None:
    """Make a directory or variable the reading cannot be sure of unknown."""
    cwd_changed, names = changes
    if cwd_changed:
        reading.cwd = None
    for name in names:
        reading.env[name] = _still_unknown(reading.env.get(name, _UNKNOWN))


def _cannot_fail(words: list[str]) -> bool:
    """Return True for an assignment, the one state change that always takes effect."""
    words = _drop_redirections(words)
    if words and all(_ASSIGNMENT.match(word) for word in words):
        return True
    return bool(words) and program_name(words[0]) in _DECLARERS


def _walk(tokens: list[str], reading: _Reading) -> str | None:
    """Read each simple command in order; return the first refusal reason.

    A ``cd`` or assignment is trusted by a later command only when bash certainly carries
    it there; otherwise it becomes unknown, and an unknown target is refused. Certain:
    an unconditional assignment, and a change made earlier in an ``&&`` chain that the
    later command needs to have succeeded. Not certain: anything in a compound command
    (a child shell, a group, a branch: :data:`_COMPOUND_WORDS`), a change after ``||``,
    and a ``cd`` or conditional assignment once its ``&&`` chain ends, since a failed
    ``cd`` leaves the commands after ``;`` running where they were.

    Returns:
        The first refusal reason, or None when every command is admitted.

    """
    compound = any(word in _COMPOUND_WORDS for word in tokens)
    pending: tuple[bool, set[str]] = (False, set())
    previous: str | None = None
    for words, ended_by in _commands(tokens):
        before = reading.model_copy(deep=True)
        reason = _read_simple(words, reading) if words else None
        if reason is not None:
            return reason
        cwd_changed, names = _state_changes(reading, before)
        conditional = previous in {_AND_THEN, _OR_ELSE}
        if compound or conditional or not _cannot_fail(words):
            pending = (pending[0] or cwd_changed, pending[1] | names)
        if compound or ended_by != _AND_THEN or previous == _OR_ELSE:
            _forget(reading, pending)
            pending = (False, set())
        previous = ended_by
    return None


def _read_command(command: str, reading: _Reading) -> str | None:
    """Return the refusal reason for a whole command string, or None to allow it."""
    stripped, bodies = _strip_heredocs(command)
    for inner_command in (found for body in bodies for found in _body_substitutions(body)):
        reason = _read_command(inner_command, reading.model_copy(deep=True))
        if reason is not None:
            return reason
    first = len(reading.substitutions)
    lifted = _lift_substitutions(stripped, first)
    if lifted is None:
        return None
    rewritten, inner = lifted
    for position, inner_command in enumerate(inner, start=first):
        reason = _read_command(inner_command, reading.model_copy(deep=True))
        if reason is not None:
            return reason
        reading.substitutions[_SUBSTITUTION.format(position)] = _mktemp_value(inner_command)
    tokens = tokenize_shell(normalize_statement_newlines(rewritten))
    if tokens is None:
        return None
    return _walk(_explode(tokens), reading)


def destructive_reason(command: str, cwd: Path | str | None = None) -> str | None:
    """Return why *command* would destroy what git cannot restore, or None when it would not.

    Args:
        command: The shell command string the harness is about to run.
        cwd: The directory it runs in; the process's own when omitted.

    Returns:
        A short description of the first destructive act found, or None.

    """
    start = Path(os.path.realpath(cwd if cwd is not None else Path.cwd()))
    return _read_command(command, _Reading(cwd=start))


def _block_prose(what: str) -> str:
    """Return the three-part guardrail prose for a refusal."""
    return (
        f"BLOCKED: this command contains {what}.\n"
        "Why: it destroys state git cannot restore (untracked or ignored files, or remote "
        "history); the 2026-08-29 loss of a whole repository is the precedent "
        "(GHI #920, GHI #1423).\n"
        "Next: delete only inside the session scratchpad or the system temp root, or stop "
        "and ask the operator, who can run it themselves with `! <command>`."
    )


def _unread_prose(error: Exception) -> str:
    """Return the three-part guardrail prose for a command the reading could not finish."""
    return (
        f"BLOCKED: the destructive-command gate could not finish reading this command "
        f"({type(error).__name__}: {error}).\n"
        "Why: an unread command may destroy state git cannot restore, so the gate refuses "
        "what it cannot read rather than admit it (GHI #1423).\n"
        "Next: run it in a simpler form the gate can read, or stop and ask the operator, "
        "who can run it themselves with `! <command>`."
    )


def decide(
    tool_name: str, tool_input: dict[str, Any] | None = None, cwd: Path | str | None = None
) -> Verdict:
    """Decide whether a Bash tool call would destroy what git cannot restore.

    Returns:
        A blocking Verdict with guardrail prose when the command is destructive outside a temp
        root; otherwise a non-blocking Verdict.

    """
    if tool_name != "Bash":
        return Verdict(blocked=False)
    command = str((tool_input or {}).get("command", ""))
    try:
        what = destructive_reason(command, cwd)
    except Exception as error:  # noqa: BLE001 - a reading the gate cannot finish is refused
        return Verdict(blocked=True, reason=_unread_prose(error))
    if what is None:
        return Verdict(blocked=False)
    return Verdict(blocked=True, reason=_block_prose(what))
