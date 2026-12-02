"""RP-12's § Mode Contract: each row's Accepted cell is derived from its red point (ruling 275).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: a control restored under a
repair order counts as accepted only through its red-witness (I) review (ruling 18), and
each row of § Mode Contract names the red point that accepts it,
``<ORD-id>/red/<kind>:<name>`` on the dock-trial order once that order is opened, and
none before (ruling 275). This scope reads that table. A row naming a point reads
``accepted`` exactly when an accepted (I) review with no finding signs the point on the
ledger, as `gzkit.mx.inspection_points.signed_points` reads it, and ``not yet``
otherwise; a row naming none reads ``not yet``. A cell that disagrees is refused, so a
hand-typed accepted fails from the first row, and so are a point outside the red-point
grammar and a table without its Red point or Accepted column.

An Accepted cell is judged by its first words, ``accepted`` or ``not yet``; the text after
them is free. The page is gzkit's own, so the scope reads nothing in an adopter project,
and in gzkit's tree a missing page or section is a finding.
"""

import re
import textwrap
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from gzkit.core.validation_rules import ValidationError
from gzkit.events import DECLARED_CONTROL_PATTERN, ORDER_ID_IN_ID_PATTERN
from gzkit.ledger import Ledger
from gzkit.mx.inspection_points import signed_points
from gzkit.rules import is_framework_tree

_TYPE = "mode_contract_accepted"
_PREFIX = "[mode-contract-accepted]"
_SCOPE = "mode-contract-accepted"

PAGE = "docs/governance/harbor-ro12-contractor-kit.md"
SECTION = "## Mode Contract"
POINT_COLUMN = "Red point"
ACCEPTED_COLUMN = "Accepted"
NO_POINT = "none"
ACCEPTED = "accepted"
NOT_YET = "not yet"
_LEDGER_PATH = Path(".gzkit") / "ledger.jsonl"

_RED_POINT = re.compile(rf"^(?P<order>{ORDER_ID_IN_ID_PATTERN})/red/{DECLARED_CONTROL_PATTERN}$")
_CELL_BOUNDARY = re.compile(r"(?<!\\)\|")
_SEPARATOR_CELL = re.compile(r"^:?-{3,}:?$")
_STATE = re.compile(rf"^({ACCEPTED}|{NOT_YET})(?![A-Za-z])")

_RECOVERY = (
    "Write the cell the ledger derives: `accepted` only once an accepted (I) review with "
    "no finding signs the row's red point, `not yet` otherwise and for a row naming "
    "`none` (RP-12 ruling 275), then re-run `uv run gz validate --{scope}`."
)


class ContractRow(BaseModel):
    """One row of § Mode Contract as the scope reads it."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    line: int = Field(..., description="The row's 1-based line number on the page")
    control: str = Field(..., description="The row's Control cell")
    point: str = Field(..., description="The row's Red point cell, backticks dropped")
    accepted: str = Field(..., description="The row's Accepted cell")


def _cells(line: str) -> list[str]:
    """Split a table line on its unescaped pipes; an escaped pipe is restored as cell text."""
    parts = _CELL_BOUNDARY.split(line.strip())[1:]
    if parts and not parts[-1]:
        parts.pop()
    return [part.strip().replace("\\|", "|") for part in parts]


def _section(text: str) -> list[tuple[int, str]] | None:
    """Return § Mode Contract's lines with their line numbers, or None when it is absent."""
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if line.strip() == SECTION:
            body: list[tuple[int, str]] = []
            for number, following in enumerate(lines[index + 1 :], start=index + 2):
                if following.startswith("## "):
                    break
                body.append((number, following))
            return body
    return None


def contract_rows(text: str) -> tuple[list[ContractRow], list[str]]:
    """Read § Mode Contract's table from *text*.

    Returns:
        The table's rows, and a reason for each thing that kept the table from being read.

    """
    section = _section(text)
    if section is None:
        return [], [f"has no `{SECTION}` section"]
    table = [(number, _cells(line)) for number, line in section if line.lstrip().startswith("|")]
    if not table:
        return [], [f"`{SECTION}` holds no table"]
    header = table[0][1]
    missing = [name for name in (POINT_COLUMN, ACCEPTED_COLUMN) if name not in header]
    if missing:
        return [], [f"`{SECTION}`'s table has no {' or '.join(repr(m) for m in missing)} column"]
    point_at, accepted_at = header.index(POINT_COLUMN), header.index(ACCEPTED_COLUMN)
    rows: list[ContractRow] = []
    problems: list[str] = []
    for number, cells in table[1:]:
        if cells and all(_SEPARATOR_CELL.match(cell) for cell in cells):
            continue
        if len(cells) != len(header):
            problems.append(
                f"line {number} has {len(cells)} cells where the header has {len(header)}"
            )
            continue
        rows.append(
            ContractRow(
                line=number,
                control=cells[0],
                point=cells[point_at].strip("`"),
                accepted=cells[accepted_at],
            )
        )
    return rows, problems


def _state(cell: str) -> str | None:
    """Read an Accepted cell's state from its first words, or None when it states neither."""
    match = _STATE.match(cell)
    return match.group(1) if match else None


def _named(control: str) -> str:
    """Shorten a Control cell for a message."""
    return textwrap.shorten(control, width=60, placeholder="...")


def _row_finding(row: ContractRow, signed: dict[str, set[str]], ledger: Ledger) -> str | None:
    """Judge one row against the ledger.

    Returns:
        Why the row is refused, or None when its Accepted cell is the derived one.

    """
    actual = _state(row.accepted)
    if row.point == NO_POINT:
        expected = NOT_YET
    else:
        match = _RED_POINT.match(row.point)
        if match is None:
            return (
                f"names {row.point!r} in its {POINT_COLUMN} column, which is neither "
                f"`{NO_POINT}` nor a red point `<ORD-id>/red/<kind>:<name>`"
            )
        order = match.group("order")
        if order not in signed:
            signed[order] = signed_points(ledger, order)
        expected = ACCEPTED if row.point in signed[order] else NOT_YET
    if actual is None:
        opening = textwrap.shorten(row.accepted, width=40, placeholder="...")
        return f"reads {opening!r}, which starts with neither `{ACCEPTED}` nor `{NOT_YET}`"
    if actual != expected:
        derives = "naming no red point" if row.point == NO_POINT else f"naming `{row.point}`"
        return f"reads `{actual}` where a row {derives} derives `{expected}`"
    return None


def audit_mode_contract_accepted(project_root: Path) -> list[ValidationError]:
    """Fail closed on an Accepted cell of RP-12's § Mode Contract the ledger does not derive.

    Returns:
        One finding per refused row and per thing that kept the table from being read;
        nothing in an adopter project.

    """
    if not is_framework_tree(project_root):
        return []
    page = project_root / PAGE
    if not page.is_file():
        return [_error(f"{PAGE} is absent; the scope reads § Mode Contract there")]
    rows, problems = contract_rows(page.read_text(encoding="utf-8"))
    errors = [_error(f"{PAGE} {problem}") for problem in problems]
    ledger = Ledger(project_root / _LEDGER_PATH)
    signed: dict[str, set[str]] = {}
    for row in rows:
        finding = _row_finding(row, signed, ledger)
        if finding is not None:
            errors.append(_error(f"{PAGE}:{row.line} row {_named(row.control)!r} {finding}"))
    return errors


def _error(detail: str) -> ValidationError:
    """Build the scope's finding, carrying its recovery."""
    return ValidationError(
        type=_TYPE,
        artifact=PAGE,
        message=f"{_PREFIX} {detail}. {_RECOVERY.format(scope=_SCOPE)}",
    )
