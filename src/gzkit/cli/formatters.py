"""Output formatter — single chokepoint for all CLI output.

Supports 5 modes:
- human: Rich tables, colors, progress (default)
- json:  Valid JSON to stdout, logs to stderr — never mixed
- quiet: Errors only (stderr)
- verbose: Debug-level information
- debug: Full diagnostic output including internals

Mode selection maps to CLI flags:
  default → human, --json → json, --quiet → quiet, --verbose → verbose
"""

import enum
import json
import sys
from collections.abc import Mapping
from typing import Any, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator
from rich.console import Console
from rich.markup import escape
from rich.table import Table
from rich.text import Text

from gzkit.color_env import should_disable_color, should_force_terminal


class TableColumn(BaseModel):
    """One column of a table crossing the output port."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    header: str = Field(..., description="Column heading")
    style: str | None = Field(None, description="Style name applied to the whole column")
    no_wrap: bool = Field(default=False, description="Keep each cell on one line")
    fold: bool = Field(default=False, description="Fold over-long cells onto further lines")


class TableCell(BaseModel):
    """One cell carrying its own style; a plain ``str`` cell carries none."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    text: str = Field(..., description="Cell text, rendered literally")
    style: str | None = Field(None, description="Style name applied to this cell")


class TableView(BaseModel):
    """A table as a value: the port's table type, so no caller needs Rich (GHI #1321)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    title: str | None = Field(None, description="Title rendered above the table")
    columns: tuple[TableColumn, ...] = Field(..., description="Columns, in order")
    rows: tuple[tuple[str | TableCell, ...], ...] = Field((), description="Rows of cells")

    @model_validator(mode="after")
    def _rows_match_columns(self) -> Self:
        width = len(self.columns)
        for index, row in enumerate(self.rows):
            if len(row) != width:
                msg = f"row {index} has {len(row)} cells; the table has {width} columns"
                raise ValueError(msg)
        return self

    def records(self) -> list[dict[str, str]]:
        """Return each row as a mapping of column heading to cell text."""
        headers = [column.header for column in self.columns]
        return [
            {header: _cell_text(cell) for header, cell in zip(headers, row, strict=True)}
            for row in self.rows
        ]


def _cell_text(cell: str | TableCell) -> str:
    return cell.text if isinstance(cell, TableCell) else cell


def _rich_table(view: TableView) -> Table:
    """Render a :class:`TableView` as a Rich table: the adapter side of the port."""
    table = Table(title=view.title)
    for column in view.columns:
        table.add_column(
            column.header,
            style=column.style or "",
            no_wrap=column.no_wrap,
            overflow="fold" if column.fold else "ellipsis",
        )
    for row in view.rows:
        table.add_row(*(_rich_cell(cell) for cell in row))
    return table


def _rich_cell(cell: str | TableCell) -> Text:
    """Return the cell's text, never parsed as markup; a style spans the text, not the padding."""
    if not isinstance(cell, TableCell):
        return Text(cell)
    text = Text(cell.text)
    if cell.style not in {None, ""}:
        text.stylize(cell.style)
    return text


class OutputMode(enum.StrEnum):
    """Output mode for the CLI formatter.

    Extends ``StrEnum`` so enum members compare equal to their string values,
    preserving backwards-compatibility with callers that use plain strings.
    """

    HUMAN = "human"
    JSON = "json"
    QUIET = "quiet"
    VERBOSE = "verbose"
    DEBUG = "debug"


VALID_MODES: frozenset[str] = frozenset(m.value for m in OutputMode)


class OutputFormatter:
    """Single chokepoint for all CLI output.

    All CLI output flows through this class. Mode determines where and
    how content is rendered.
    """

    def __init__(
        self,
        mode: OutputMode | str = OutputMode.HUMAN,
        *,
        console: Console | None = None,
        env: Mapping[str, str] | None = None,
    ) -> None:
        """Initialize the formatter with the given output mode.

        ``env`` overrides the process environment for the colour decision
        (GHI #663); ``None`` reads ``os.environ`` as before.
        """
        if not isinstance(mode, OutputMode):
            try:
                mode = OutputMode(mode)
            except ValueError:
                msg = f"Invalid output mode: {mode!r}. Must be one of {sorted(VALID_MODES)}"
                raise ValueError(msg) from None
        self._mode: OutputMode = mode

        if console is not None:
            self._console = console
        else:
            self._console = Console(
                no_color=should_disable_color(env) or mode != OutputMode.HUMAN,
                stderr=mode == OutputMode.JSON,
                force_terminal=should_force_terminal(env) and mode == OutputMode.HUMAN,
            )
        self._stdout_console = Console(
            no_color=True,
            file=sys.stdout,
            highlight=False,
        )

    @property
    def mode(self) -> OutputMode:
        """Current output mode."""
        return self._mode

    # ------------------------------------------------------------------
    # Legacy methods (backwards-compatible)
    # ------------------------------------------------------------------

    def print(self, message: str, *, err: bool = False) -> None:
        """Print a message respecting the current mode.

        Args:
            message: Text to output.
            err: Force output to stderr (used for errors in all modes).

        """
        if self._mode == OutputMode.QUIET and not err:
            return

        if err:
            print(message, file=sys.stderr)  # noqa: T201
            return

        if self._mode == OutputMode.JSON:
            # In json mode, non-data text goes to stderr
            print(message, file=sys.stderr)  # noqa: T201
            return

        self._console.print(message)

    def data(self, payload: Any) -> None:
        """Output structured data.

        In json mode, serialises to stdout as JSON.
        In human mode, prints a human-readable representation.
        In quiet mode, suppressed (use err() for errors).
        In verbose/debug modes, prints with detail annotation.
        """
        if self._mode == OutputMode.QUIET:
            return

        if self._mode == OutputMode.JSON:
            json_str = json.dumps(payload, indent=2, default=str)
            print(json_str, file=sys.stdout)  # noqa: T201
            return

        if isinstance(payload, dict | list):
            formatted = json.dumps(payload, indent=2, default=str)
            self._console.print(formatted)
        else:
            self._console.print(str(payload))

    def table(self, view: TableView) -> None:
        """Render a table.

        In json mode, this is a no-op — callers should use data() for
        machine-readable output instead.
        In quiet mode, suppressed.
        """
        if self._mode in (OutputMode.QUIET, OutputMode.JSON):
            return

        self._console.print(_rich_table(view))

    def err(self, message: str) -> None:
        """Output an error message (always to stderr, all modes)."""
        print(message, file=sys.stderr)  # noqa: T201

    def log(self, message: str) -> None:
        """Output a log/diagnostic message.

        Shown in verbose and debug modes. In json mode, goes to stderr.
        In human mode, shown. In quiet mode, suppressed.
        """
        if self._mode == OutputMode.QUIET:
            return

        if self._mode == OutputMode.JSON:
            print(message, file=sys.stderr)  # noqa: T201
            return

        self._console.print(message)

    def debug(self, message: str) -> None:
        """Output debug-level diagnostic information.

        Only shown in debug mode. In json mode, goes to stderr.
        """
        if self._mode == OutputMode.DEBUG:
            self._console.print(f"[dim]DEBUG: {escape(message)}[/dim]")
        elif self._mode == OutputMode.JSON:
            print(f"DEBUG: {message}", file=sys.stderr)  # noqa: T201

    def verbose(self, message: str) -> None:
        """Output verbose-level information.

        Shown in verbose and debug modes only.
        """
        if self._mode in (OutputMode.VERBOSE, OutputMode.DEBUG):
            self._console.print(message)

    @staticmethod
    def mode_from_flags(
        *,
        json_flag: bool = False,
        quiet: bool = False,
        verbose: bool = False,
        debug: bool = False,
    ) -> OutputMode:
        """Resolve output mode from CLI flags.

        Priority: json > quiet > debug > verbose > human (default).

        Returns:
            The output mode the highest-priority set flag selects; ``OutputMode.HUMAN`` when none is
            set.

        """
        if json_flag:
            return OutputMode.JSON
        if quiet:
            return OutputMode.QUIET
        if debug:
            return OutputMode.DEBUG
        if verbose:
            return OutputMode.VERBOSE
        return OutputMode.HUMAN

    # ------------------------------------------------------------------
    # New emit* methods (REQ-04 through REQ-08)
    # ------------------------------------------------------------------

    def emit(self, data: Any) -> None:
        """Route data to the appropriate renderer based on mode.

        - dict/list: json.dumps in JSON mode; formatted print in HUMAN mode.
        - str: direct output.
        - Pydantic BaseModel: model_dump_json() in JSON mode; model_dump() in HUMAN mode.
        - Quiet mode: all output suppressed.
        - JSON mode: all data goes to stdout as valid JSON.
        """
        if self._mode == OutputMode.QUIET:
            return

        if hasattr(data, "model_dump_json"):
            # Pydantic BaseModel (duck-typed)
            if self._mode == OutputMode.JSON:
                print(data.model_dump_json(), file=sys.stdout)  # noqa: T201
            else:
                formatted = json.dumps(data.model_dump(), indent=2, sort_keys=True)
                self._console.print(formatted)
            return

        if isinstance(data, str):
            if self._mode == OutputMode.JSON:
                print(data, file=sys.stdout)  # noqa: T201
            else:
                # Text, never markup: a verb's line can carry an operator's words.
                self._console.print(data, markup=False, emoji=False)
            return

        if isinstance(data, dict | list):
            json_str = json.dumps(data, indent=2, sort_keys=True)
            if self._mode == OutputMode.JSON:
                print(json_str, file=sys.stdout)  # noqa: T201
            else:
                self._console.print(json_str)
            return

        # Fallback for other types
        if self._mode == OutputMode.JSON:
            print(json.dumps(data, default=str), file=sys.stdout)  # noqa: T201
        else:
            self._console.print(str(data))

    def emit_verbatim(self, text: str) -> None:
        """Print *text* exactly as written: no wrap, markup, emoji or highlight.

        For a block a reader relays unaltered, such as the QAI's composed brief (RP-12
        ruling 246), which a wrap at the terminal's width would split mid-value.
        """
        if self._mode == OutputMode.QUIET:
            return
        if self._mode == OutputMode.JSON:
            print(text, file=sys.stdout)  # noqa: T201
            return
        self._console.print(text, markup=False, emoji=False, highlight=False, soft_wrap=True)

    def emit_error(self, message: str) -> None:
        """Write an error message to stderr regardless of output mode.

        Errors are NEVER suppressed, even in quiet mode.
        """
        print(message, file=sys.stderr)  # noqa: T201

    def emit_table(self, view: TableView) -> None:
        """Render a table in HUMAN mode; emit dict-list JSON in JSON mode.

        In quiet mode, suppressed.
        """
        if self._mode == OutputMode.QUIET:
            return

        if self._mode == OutputMode.JSON:
            print(json.dumps(view.records(), indent=2, sort_keys=True), file=sys.stdout)  # noqa: T201
            return

        self._console.print(_rich_table(view))

    def emit_status(self, label: str, success: bool) -> None:
        """Render a status line with check/cross symbols in HUMAN mode.

        In JSON mode, emits ``{"label": label, "success": success}`` to stdout.
        In quiet mode, suppressed.
        """
        if self._mode == OutputMode.QUIET:
            return

        if self._mode == OutputMode.JSON:
            print(json.dumps({"label": label, "success": success}, sort_keys=True), file=sys.stdout)  # noqa: T201
            return

        symbol = "\u2713" if success else "\u2717"
        colour = "green" if success else "red"
        self._console.print(f"[{colour}]{symbol}[/{colour}] {label}")

    def emit_blocker(self, message: str) -> None:
        """Write a BLOCKERS message to stderr in ALL modes.

        Always emitted; never suppressed.
        """
        print(f"BLOCKERS: {message}", file=sys.stderr)  # noqa: T201

    def progress_context(self, total: int, description: str = "Working") -> ProgressContext:
        """Return a progress context manager for step-counted work.

        In human mode with a TTY: renders a Rich progress bar on stderr.
        In human mode without a TTY: prints ``[step/total] description`` to stderr.
        In quiet/JSON modes: all output suppressed (no-op advance).

        Args:
            total: Number of steps (must be a known count, never indeterminate).
            description: Label for the progress display.

        Returns:
            A context manager whose ``advance(label)`` method ticks progress.

        """
        suppressed = self._mode in (OutputMode.QUIET, OutputMode.JSON)
        is_tty = sys.stderr.isatty() if not suppressed else False
        return ProgressContext(
            total=total,
            description=description,
            suppressed=suppressed,
            is_tty=is_tty,
        )


class ProgressContext:
    """Step-counted progress display.

    Use as a context manager and call :meth:`advance` for each step.
    """

    def __init__(
        self,
        *,
        total: int,
        description: str,
        suppressed: bool,
        is_tty: bool,
    ) -> None:
        """Initialize progress context with step count and display settings."""
        self._total = total
        self._description = description
        self._suppressed = suppressed
        self._is_tty = is_tty
        self._current = 0
        self._progress: Any = None
        self._task_id: Any = None

    def __enter__(self) -> ProgressContext:
        """Enter the progress context and start the progress display."""
        if self._suppressed:
            return self

        if self._is_tty:
            from rich.progress import (
                BarColumn,
                MofNCompleteColumn,
                Progress,
                TextColumn,
                TimeElapsedColumn,
            )

            console = Console(file=sys.stderr)
            self._progress = Progress(
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                MofNCompleteColumn(),
                TimeElapsedColumn(),
                console=console,
            )
            self._progress.start()
            self._task_id = self._progress.add_task(self._description, total=self._total)
        return self

    def __exit__(self, *exc: object) -> None:
        """Exit the progress context and stop the progress display."""
        if self._progress is not None:
            self._progress.stop()

    def advance(self, label: str | None = None) -> None:
        """Tick one step forward.

        Args:
            label: Optional label for this step (shown in non-TTY mode).

        """
        self._current += 1
        if self._suppressed:
            return

        if self._is_tty and self._progress is not None:
            desc = label or self._description
            self._progress.update(self._task_id, advance=1, description=desc)
        else:
            # Non-TTY: periodic status lines to stderr
            step_label = label or self._description
            print(  # noqa: T201
                f"[{self._current}/{self._total}] {step_label}",
                file=sys.stderr,
            )
