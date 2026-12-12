r"""Quote-aware shell-command reading — the single source of gzkit's lexer facts.

Two PreToolUse gates read a Bash command string before the harness runs it, and
they ask different questions of it:

* :mod:`gzkit.handoff_resume_gate` asks *is this a mutation* (Operator
  Authorization Gate, GHI #574).
* :mod:`gzkit.verifier_pipe_gate` asks *does this mask a verifier's exit status*
  (`.gzkit/rules/tests.md` § Verification exit-code integrity, GHI #589).

Different predicates, one lexer. The lexer *configuration* below is the part that
was established by probing the real ``shlex`` rather than by reasoning about it,
and it is load-bearing in three ways:

* ``posix=True`` is REQUIRED. In non-posix mode a quote that opens mid-token
  raises ``No closing quotation`` — which would fail closed on an ordinary
  quoted argument such as ``git log --since='60 days ago' --grep='^fix('``, the
  command defect-fix routing required until its fix() criterion was dropped on
  2026-09-17.
* ``punctuation_chars=True`` emits real control operators as standalone tokens,
  so a metacharacter *inside a quoted argument* is never mistaken for one. A
  regex over the raw string cannot tell ``a | b`` from ``grep "a\\|b"``, and the
  first resume-gate implementation refused ``jq`` filters and alternation
  patterns — the most ordinary instruments those gates have.
* Tokenization ALONE is not sufficient. Backticks are not punctuation to
  ``shlex``, so ``gz state `rm -rf x``` yields no operator token at all. A caller
  that cares about command substitution must check for it separately; this module
  deliberately does not decide that for anyone.

Restating this configuration in a second reader is exactly how two gates drift
apart on the same input, so both import from here — the single-reader discipline
``rule_version_of()`` and ``TaskId.parse`` already follow.
"""

import re
import shlex
from collections.abc import Iterable

__all__ = [
    "PIPE",
    "STATEMENT_SEPARATORS",
    "next_quote",
    "normalize_statement_newlines",
    "program_name",
    "split_on",
    "strip_heredocs",
    "strip_uv_run",
    "tokenize_shell",
]

#: Token that opens a new pipeline stage. Exact-match only — ``punctuation_chars``
#: emits ``||`` as a single token, so a logical-or is never read as a pipe.
PIPE = "|"

#: The tokens that END one command and begin another. **Declared, never derived.**
#: A reader that instead asks "does this token look like an operator" also splits
#: on redirection operators, which separate a command from its OPERAND rather
#: than from another command — so the operand becomes a phantom command that no
#: allowlist can match (GHI #800 residual, 2026-08-14). ``|`` is held out because
#: :mod:`gzkit.verifier_pipe_gate` needs pipeline stages *within* a statement;
#: readers wanting every command boundary use ``STATEMENT_SEPARATORS | {PIPE}``.
STATEMENT_SEPARATORS: frozenset[str] = frozenset({";", "&&", "||", "&", "\n"})


def tokenize_shell(command: str) -> list[str] | None:
    """Return quote-aware tokens with control operators split out, or None.

    ``None`` means the command is unparseable (unbalanced quotes). Callers decide
    what that means for them — the resume gate fails CLOSED on it (an
    unparseable command is not a recognized read), while the verifier-pipe gate
    declines to guess (the shell will reject it anyway).

    Comments are removed as the shell removes them (:func:`_rewrite`), and
    ``shlex``'s own comment reading is off: it treats a ``#`` anywhere in a word
    as a comment running to the end of the input, so ``echo a#b`` lost ``b`` and,
    on a normalized command, every statement after it.

    Returns:
        The posix shlex tokens with control operators as separate tokens, or None when the command
        cannot be tokenized (unbalanced quotes).

    """
    try:
        lexer = shlex.shlex(_rewrite(command, "\n"), posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        lexer.commenters = ""
        return list(lexer)
    except ValueError:
        return None


#: Characters after which a ``#`` begins a word, and so a comment, as the shell reads it.
_WORD_START_BEFORE = frozenset(" \t\n;&|()<>")


def _comment_end(command: str, index: int) -> int | None:
    """Return where an unquoted comment starting at *index* ends, or None when none starts.

    A ``#`` opens a comment only at the start of a word: ``a#b`` and ``$#`` are words.

    Returns:
        The index of the newline that ends the comment, or the command's length when no newline
        follows; None when *index* does not open a comment.

    """
    if command[index] != "#" or (index > 0 and command[index - 1] not in _WORD_START_BEFORE):
        return None
    end = command.find("\n", index)
    return len(command) if end < 0 else end


def _rewrite(command: str, newline: str) -> str:
    """Remove every unquoted comment and write every unquoted newline as *newline*.

    Quote- and escape-aware: a ``#`` or a newline inside quotes, or escaped, is
    data. A comment is removed up to, never through, its newline, so the
    statement after it survives.

    Returns:
        The rewritten command; all other characters unchanged.

    """
    out: list[str] = []
    quote: str | None = None
    index = 0
    while index < len(command):
        if quote is None and (comment_end := _comment_end(command, index)) is not None:
            index = comment_end
            continue
        if _escapes(command, index, quote):
            out.append(command[index : index + 2])
            index += 2
            continue
        char = command[index]
        out.append(newline if quote is None and char == "\n" else char)
        quote = next_quote(quote, char)
        index += 1
    return "".join(out)


def _escapes(command: str, index: int, quote: str | None) -> bool:
    """Say whether a backslash at *index* escapes the next character (not in single quotes)."""
    return command[index] == "\\" and quote != "'" and index + 1 < len(command)


def next_quote(quote: str | None, char: str) -> str | None:
    """Return the quote state after *char*: a quote opens only outside quotes and closes itself.

    Returns:
        The quote character now open, or None outside quotes.

    """
    if quote is None:
        return char if char in "'\"" else None
    return None if char == quote else quote


#: A heredoc marker: ``<<`` or ``<<-``, never ``<<<`` (a here-string), and its delimiter,
#: quoted (group 1 holds the quote) or not.
_HEREDOC = re.compile(r"(?<!<)<<-?(?!<)\s*(['\"]?)([A-Za-z_][\w.-]*)\1")


def _terminator(lines: list[str], start: int, delimiter: str) -> int | None:
    """Return the index of the line that ends a heredoc opened before *start*, or None."""
    return next((i for i in range(start, len(lines)) if lines[i].strip() == delimiter), None)


def _heredoc_marker(line: str) -> re.Match[str] | None:
    """Return the first heredoc marker on *line* that is outside quotes, or None."""
    for match in _HEREDOC.finditer(line):
        quote: str | None = None
        for char in line[: match.start()]:
            quote = next_quote(quote, char)
        if quote is None:
            return match
    return None


def strip_heredocs(command: str) -> tuple[str, list[str]]:
    """Remove each heredoc body whose terminator line is present; a body is data.

    A marker with no terminator (``$((1<<n))``, a quoted ``<<EOF``) removes nothing. An
    unquoted delimiter's body still runs its ``$(...)`` and backtick substitutions, so
    those bodies are returned for a reader that follows substitutions.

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


def normalize_statement_newlines(command: str) -> str:
    r"""Rewrite unquoted newlines as ``;`` so a multi-line command reads as a sequence.

    ``shlex`` treats ``\n`` as whitespace, so a newline never survives
    :func:`tokenize_shell` as a token and the ``"\n"`` entry in
    :data:`STATEMENT_SEPARATORS` is unreachable by that route. A multi-line
    command therefore collapses into ONE statement, which is precisely the shape
    the harness's background surface sends (GHI #940) — three statements on three
    lines read as a single run, and any per-statement reasoning silently sees one.

    A newline and a ``;`` end a statement identically, so rewriting loses nothing
    a statement-level reader needs. The scan is quote- and escape-aware because a
    newline INSIDE a quoted argument is data, not a separator.

    The ``;`` is written with a space on each side. Written bare, a line ending in
    ``;`` became ``;;``, which ``shlex`` emits as one case-arm token that a reader
    splitting on :data:`STATEMENT_SEPARATORS` does not split on.

    Unquoted comments are removed first. Kept, a comment line swallowed every
    statement after it once its newline had become ``;``: ``ls`` / ``# note`` /
    ``rm -rf ~/x`` read as ``ls`` alone, and every gate built on this reader
    admitted what followed the comment line.

    Offered as a separate function rather than folded into :func:`tokenize_shell`:
    other readers of this grammar are entitled to the tokens the shell would
    actually produce, and only a caller reasoning about statement sequence needs
    this normalization.

    Returns:
        The command with every unquoted comment removed and every unquoted, unescaped newline
        replaced by ` ; `; all other characters unchanged.

    """
    return _rewrite(command, " ; ")


def strip_uv_run(tokens: Iterable[str]) -> list[str]:
    """Return tokens with every leading ``uv run`` prefix removed.

    Repeated rather than single because ``uv run uv run gz check`` is legal and
    would otherwise smuggle a command past a prefix match.

    Returns:
        A new list of the tokens with every leading `uv run` pair removed; unchanged when there is
        none.

    """
    parts = list(tokens)
    while parts[:2] == ["uv", "run"]:
        parts = parts[2:]
    return parts


def split_on[ItemT](tokens: Iterable[ItemT], separators: frozenset[str]) -> list[list[ItemT]]:
    """Split a token stream into segments on exact separator tokens.

    Exact-match, never substring: ``punctuation_chars`` emits ``||`` as one token,
    so splitting on ``{"|"}`` correctly leaves a logical-or intact rather than
    reading it as two empty pipelines. Items need not be strings: a reader that has
    nested a group into one item (GHI #1008) splits around it, never inside it.

    Returns:
        The segments between separator tokens, in order; always one more segment than separators, so
        empty segments appear where separators are adjacent or at either end.

    """
    segments: list[list[ItemT]] = []
    current: list[ItemT] = []
    for token in tokens:
        if token in separators:
            segments.append(current)
            current = []
        else:
            current.append(token)
    segments.append(current)
    return segments


def program_name(token: str) -> str:
    r"""Return the bare program name from a command head.

    Splits on both separators rather than using ``pathlib``: the token is a
    *shell word*, not a path this process resolves, and a Windows-shaped
    ``C:\\tools\\ruff.exe`` must reduce on a POSIX host (and vice versa) because
    the gate reads commands, not the filesystem.

    Returns:
        The token's last `/`- or `\`-separated component with any trailing `.exe` removed.

    """
    name = token.replace("\\", "/").rsplit("/", 1)[-1]
    return name.removesuffix(".exe")
