"""RP-12's § Mode Contract: each row's Accepted cell is derived from its red point (ruling 275).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: a control restored under a
repair order counts as accepted only through its red-witness (I) review (ruling 18), and
each row of § Mode Contract names the red point that accepts it,
``<order-id>/red/<kind>:<name>`` on the dock-trial order once that order is opened, and
none before (ruling 275). This scope reads that table. A row naming a point reads
``accepted`` exactly when an accepted (I) review with no finding signs the point on the
ledger, as `gzkit.mx.inspection_points.signed_points` reads it, and ``not yet``
otherwise; a row naming none reads ``not yet``. A cell that disagrees is refused, so a
hand-typed accepted fails from the first row, and so are a point outside the red-point
grammar and a table without its Red point or Accepted column, or naming one twice.

The point sits on the dock-trial order alone, which ``data/dock_trial_order.json`` names,
``null`` until the commit that opens it writes its id (ruling 276). While it names none, a
row naming any point is refused; once it names one, an order the ledger has not opened is
refused, and so is a row whose point sits on another order.

The table is the section's first line holding an unescaped pipe, its delimiter row and
every line after it up to a blank line, read as GitHub-flavoured Markdown reads a table, a
row's outer pipes optional; a table with no row, a header without its delimiter row and a
table-looking line elsewhere in the section are refused, and so is a second § Mode
Contract, so no row hides from the read.

An Accepted cell is judged by its first words, ``accepted`` or ``not yet``; the text after
them is free. The page is gzkit's own, so the scope reads nothing in an adopter project,
and in gzkit's tree a missing page or section is a finding.
"""

import re
import textwrap
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field
from pydantic import ValidationError as PydanticValidationError

from gzkit.core.validation_rules import ValidationError
from gzkit.events import DECLARED_CONTROL_PATTERN, ORDER_ID_IN_ID_PATTERN
from gzkit.ledger import Ledger
from gzkit.models.catalog import ORDER_ID_PATTERN
from gzkit.mx.inspection_points import signed_points
from gzkit.order_ledger import order_state
from gzkit.registries import RegistryJsonError, RegistryUnreadableError, load_registry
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
DOCK_TRIAL = "dock_trial_order.json"
DOCK_TRIAL_PATH = f"data/{DOCK_TRIAL}"

_RED_POINT = re.compile(rf"^(?P<order>{ORDER_ID_IN_ID_PATTERN})/red/{DECLARED_CONTROL_PATTERN}$")
_CELL_BOUNDARY = re.compile(r"(?<!\\)\|")
_SEPARATOR_CELL = re.compile(r"^:?-+:?$")
_STATE = re.compile(rf"^({ACCEPTED}|{NOT_YET})(?![\w-])")

_RERUN = f"then re-run `uv run gz validate --{_SCOPE}`"
_RECOVERY = (
    "Write the cell the ledger derives: `accepted` only once an accepted (I) review with "
    "no finding signs the row's red point, `not yet` otherwise and for a row naming "
    f"`none` (RP-12 ruling 275), {_RERUN}."
)
_POINT_RECOVERY = (
    f"Name `none` in the row's {POINT_COLUMN} column until {DOCK_TRIAL_PATH} names the opened "
    f"dock-trial order, and then a point on that order alone (RP-12 rulings 275 and 276), {_RERUN}."
)
_TABLE_RECOVERY = (
    f"Restore `{SECTION}`'s table on {PAGE}: a header holding `{POINT_COLUMN}` and "
    f"`{ACCEPTED_COLUMN}`, its delimiter row, then one row per control with the header's cells "
    f"and no blank line between them (RP-12 ruling 275), {_RERUN}."
)
_IDENTITY_RECOVERY = (
    f'Keep {DOCK_TRIAL_PATH} as `{{"_doc": <text>, "order": null}}` until the commit that opens '
    f"the dock-trial order with `uv run gz wp order new`, and write that order's id there in that "
    f"commit (RP-12 ruling 276), {_RERUN}."
)


class DockTrialOrder(BaseModel):
    """``data/dock_trial_order.json``: the order every red point sits on (ruling 276)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    doc: str = Field(..., alias="_doc", min_length=1, description="What the file is")
    order: str | None = Field(
        ..., pattern=ORDER_ID_PATTERN, description="The dock-trial order's id, or null before"
    )


class ContractRow(BaseModel):
    """One row of § Mode Contract as the scope reads it."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    line: int = Field(..., description="The row's 1-based line number on the page")
    control: str = Field(..., description="The row's Control cell")
    point: str = Field(..., description="The row's Red point cell, backticks dropped")
    accepted: str = Field(..., description="The row's Accepted cell")


def _cells(line: str) -> list[str]:
    """Split a table line on its unescaped pipes, its outer pipes optional.

    An escaped pipe is restored as cell text.

    Returns:
        The line's cells, stripped.

    """
    stripped = line.strip()
    parts = _CELL_BOUNDARY.split(stripped)
    if stripped.startswith("|"):
        parts = parts[1:]
    if stripped.endswith("|") and not stripped.endswith("\\|"):
        parts = parts[:-1]
    return [part.strip().replace("\\|", "|") for part in parts]


def _is_table_line(line: str) -> bool:
    """Say whether a line holds an unescaped pipe, as every table line does."""
    return _CELL_BOUNDARY.search(line) is not None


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


def _header_problem(lines: list[tuple[int, str]], header: list[str]) -> str | None:
    """Judge the table's header and delimiter row.

    Returns:
        Why the table cannot be read by its header, or None when it can.

    """
    delimiter = _cells(lines[1][1]) if len(lines) > 1 else []
    if not delimiter or not all(_SEPARATOR_CELL.match(cell) for cell in delimiter):
        return f"line {lines[0][0]}'s header has no delimiter row under it"
    if len(delimiter) != len(header):
        return (
            f"line {lines[1][0]}'s delimiter row has {len(delimiter)} cells where the header "
            f"has {len(header)}"
        )
    counts = {name: header.count(name) for name in (POINT_COLUMN, ACCEPTED_COLUMN)}
    if missing := [name for name, count in counts.items() if count == 0]:
        absent = " or ".join(repr(m) for m in missing)
        return f"`{SECTION}`'s table has no {absent} column"
    if doubled := [name for name, count in counts.items() if count > 1]:
        twice = " and ".join(repr(d) for d in doubled)
        return f"`{SECTION}`'s table names its {twice} column more than once"
    return None


def contract_rows(text: str) -> tuple[list[ContractRow], list[str]]:
    """Read § Mode Contract's table from *text*.

    Returns:
        The table's rows, and a reason for each thing that kept the table from being read.

    """
    headings = [at for at, line in enumerate(text.splitlines(), 1) if line.strip() == SECTION]
    if len(headings) > 1:
        lines = ", ".join(map(str, headings))
        return [], [f"holds more than one `{SECTION}` section, at lines {lines}"]
    section = _section(text)
    if section is None:
        return [], [f"has no `{SECTION}` section"]
    start = next((at for at, (_, line) in enumerate(section) if _is_table_line(line)), None)
    if start is None:
        return [], [f"`{SECTION}` holds no table"]
    end = next(
        (at for at in range(start, len(section)) if not section[at][1].strip()), len(section)
    )
    lines = section[start:end]
    problems = [
        f"line {number} reads as a table row outside the table, below a blank line"
        for number, line in section[end:]
        if _is_table_line(line)
    ]
    header = _cells(lines[0][1])
    if (refused := _header_problem(lines, header)) is not None:
        return [], [*problems, refused]
    point_at, accepted_at = header.index(POINT_COLUMN), header.index(ACCEPTED_COLUMN)
    body = lines[2:]
    if not body:
        return [], [*problems, f"`{SECTION}`'s table holds no row"]
    rows: list[ContractRow] = []
    for number, line in body:
        cells = _cells(line)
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


def dock_trial_order(project_root: Path, ledger: Ledger) -> tuple[str | None, list[str]]:
    """Read the dock-trial order from ``data/dock_trial_order.json`` (ruling 276).

    Returns:
        The order's id when the file names one the ledger has opened, otherwise None;
        and why the file was refused, when it was.

    """
    try:
        payload = load_registry(project_root, DOCK_TRIAL)
    except (RegistryUnreadableError, RegistryJsonError) as exc:
        return None, [f"{DOCK_TRIAL_PATH} cannot be read ({exc})"]
    if not isinstance(payload, dict):
        return None, [f"{DOCK_TRIAL_PATH} is not a JSON object"]
    try:
        identity = DockTrialOrder.model_validate(payload)
    except PydanticValidationError as exc:
        fields = ", ".join(".".join(map(str, error["loc"])) for error in exc.errors())
        return None, [f"{DOCK_TRIAL_PATH} is not an `_doc` and an `order` id or null ({fields})"]
    if identity.order is None:
        return None, []
    if order_state(ledger, identity.order) is None:
        return None, [
            f"{DOCK_TRIAL_PATH} names {identity.order!r}, which the ledger has not opened"
        ]
    return identity.order, []


def _point_finding(row: ContractRow, dock_order: str | None) -> tuple[str, str] | str:
    """Read a row's red point.

    Returns:
        The point's order when the row may name it, otherwise why the row is refused
        and its recovery.

    """
    match = _RED_POINT.match(row.point)
    if match is None:
        return (
            (
                f"names {row.point!r} in its {POINT_COLUMN} column, which is neither "
                f"`{NO_POINT}` nor a red point `<order-id>/red/<kind>:<name>`"
            ),
            _POINT_RECOVERY,
        )
    order = match.group("order")
    if dock_order is None:
        return (
            f"names `{row.point}` while {DOCK_TRIAL_PATH} names no opened dock-trial order",
            _POINT_RECOVERY,
        )
    if order != dock_order:
        return (
            f"names `{row.point}`, on {order} and not the dock-trial order {dock_order}",
            _POINT_RECOVERY,
        )
    return order


def _row_finding(
    row: ContractRow, signed: dict[str, set[str]], ledger: Ledger, dock_order: str | None
) -> tuple[str, str] | None:
    """Judge one row against the ledger and the dock-trial order.

    Returns:
        Why the row is refused and its recovery, or None when its Accepted cell is the
        derived one.

    """
    actual = _state(row.accepted)
    if row.point == NO_POINT:
        expected = NOT_YET
    else:
        order = _point_finding(row, dock_order)
        if isinstance(order, tuple):
            return order
        if order not in signed:
            signed[order] = signed_points(ledger, order)
        expected = ACCEPTED if row.point in signed[order] else NOT_YET
    if actual is None:
        opening = textwrap.shorten(row.accepted, width=40, placeholder="...")
        return (
            f"reads {opening!r}, which starts with neither `{ACCEPTED}` nor `{NOT_YET}`",
            _RECOVERY,
        )
    if actual != expected:
        derives = "naming no red point" if row.point == NO_POINT else f"naming `{row.point}`"
        return f"reads `{actual}` where a row {derives} derives `{expected}`", _RECOVERY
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
        return [_error(f"{PAGE} is absent; the scope reads § Mode Contract there", _TABLE_RECOVERY)]
    rows, problems = contract_rows(page.read_text(encoding="utf-8"))
    errors = [_error(f"{PAGE} {problem}", _TABLE_RECOVERY) for problem in problems]
    ledger = Ledger(project_root / _LEDGER_PATH)
    dock_order, refused = dock_trial_order(project_root, ledger)
    errors.extend(_error(why, _IDENTITY_RECOVERY, DOCK_TRIAL_PATH) for why in refused)
    signed: dict[str, set[str]] = {}
    for row in rows:
        finding = _row_finding(row, signed, ledger, dock_order)
        if finding is not None:
            detail, recovery = finding
            errors.append(
                _error(f"{PAGE}:{row.line} row {_named(row.control)!r} {detail}", recovery)
            )
    return errors


def _error(detail: str, recovery: str = _RECOVERY, artifact: str = PAGE) -> ValidationError:
    """Build the scope's finding, carrying the recovery that answers it."""
    return ValidationError(type=_TYPE, artifact=artifact, message=f"{_PREFIX} {detail}. {recovery}")
