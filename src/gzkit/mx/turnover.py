"""The shift turnover's three views, read as the ledger stood at an instant (RP-12 O7 task 1).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: while the hangar is open a
session relief is a shift turnover (C11), and ruling 19 has `gz handoff create` compose
its § Shift turnover from three views and `gz check`'s own `Handoff turnover replay` step
replay the ledger to each handoff's timestamp (ruling 295). Both read the views here: the
tags hung and not cleared, each with its holder (ruling 4); the findings awaiting buy-back,
the open inspector's lines alone (rulings 16 and 284); and the orders from commencement to
close, each with the stops holding it (ruling 283). An instant reads the ledger as it stood
then: its rows to that instant, netted only by the corrections booked by then (ruling 285).
A view that cannot be read refuses; it never reads as empty.
"""

import re
import shlex
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Literal, NoReturn, override

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from gzkit.events import OrderTransitionedEvent
from gzkit.handoff_validation import TURNOVER_SECTION
from gzkit.ledger import BoundaryRepair, Ledger, LedgerEvent
from gzkit.ledger_corrections import (
    CORRECTION_EVENT,
    VOID,
    SubjectKey,
    correction_state,
    parse_ledger_ts,
    subject_key,
)
from gzkit.mx.record_rows import (
    INSPECTOR_REJECTION,
    DiscrepancyError,
    discrepancy_list,
    malformed_row_message,
)
from gzkit.mx.tag_rows import TagOutError, tag_clears, tag_hangs
from gzkit.work_package_ledger import Hold, WorkPackageLedgerError, holds

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

#: The order states ruling 283 turns over: from commencement to close.
TurnoverState = Literal["commenced", "accepted"]
_TURNED_OVER: tuple[TurnoverState, ...] = ("commenced", "accepted")


class TurnoverError(ValueError):
    """A turnover view the ledger cannot supply, or a write through a read-only view."""


def _refuse(message: str) -> NoReturn:
    raise TurnoverError(message)


_READ_ONLY = (
    "The ledger read as it stood at an instant is a read-only view (RP-12 ruling 285); "
    "nothing was written. Write through the ledger itself."
)


def _aware(instant: datetime) -> datetime:
    """Read a naive instant as UTC, the rule the ledger's own timestamps follow.

    Returns:
        *instant*, made aware when it was naive.

    """
    return instant.replace(tzinfo=UTC) if instant.tzinfo is None else instant


def _voided_ever(rows: list[tuple[LedgerEvent, datetime | None]]) -> set[SubjectKey]:
    """Read the rows a correction voids, whenever it was booked (ruling 293).

    A row whose ``ts`` does not parse stood at no instant, so a void of it reaches every
    instant; it is read over the whole history, never only the corrections by then.

    Returns:
        The subject key of each row whose standing disposition is void.

    """
    everything = [row for row, _ in rows]
    return {key for key, disposition in correction_state(everything).items() if disposition == VOID}


def _unplaced(row: LedgerEvent, instant: datetime) -> NoReturn:
    command = shlex.join(
        [
            "uv",
            "run",
            "gz",
            "ledger",
            "correct",
            "--subject-event",
            row.event,
            "--subject-id",
            row.id,
            "--subject-ts",
            row.ts,
            "--disposition",
            "void",
            "--cause",
            "agent-error",
            "--reason",
            "<why>",
            "--attestor",
            "g0",
        ]
    )
    _refuse(
        f"The ledger's {row.event} row {row.id!r} carries a ts that does not parse "
        f"({row.ts!r}), so it cannot be placed before or after {instant.isoformat()} and the "
        f"ledger cannot be read as it stood then (RP-12 rulings 285 and 286). Void the row with "
        f"`{command}`; a void of it reaches every instant (ruling 293), and the read goes on."
    )


class _ReadOnlyLedger(Ledger):
    """A ledger no write reaches: every write path the ledger exposes is refused here once."""

    @override
    def append_many(self, events: Sequence[LedgerEvent]) -> list[LedgerEvent]:
        del events  # nothing is written through a read-only ledger
        _refuse(_READ_ONLY)

    @override
    def create(self) -> None:
        _refuse(_READ_ONLY)

    @override
    def restore_record_boundary(self) -> BoundaryRepair:
        _refuse(_READ_ONLY)


class _LedgerAt(_ReadOnlyLedger):
    """A read-only view of a ledger as it stood at an instant (ruling 285).

    Its history is the source's rows whose ``ts`` is at or before the instant, so every
    reader built on the ledger (the live stream, the evidence stream, ``query``) nets
    only the corrections booked by then. A row whose ``ts`` cannot be read cannot be
    placed before or after the instant, so the view refuses rather than guess, unless a
    correction voids it, whenever booked, since such a row stood at no instant (ruling
    293); a correction whose own ``ts`` does not parse is inert and is left out. Every
    write path the ledger exposes is refused.
    """

    def __init__(self, source: Ledger, instant: datetime) -> None:
        super().__init__(source.path)
        self._source = source
        self._instant = _aware(instant)

    @override
    def read_history(self) -> list[LedgerEvent]:
        if self._cached_events is None:
            placed = [(row, parse_ledger_ts(row.ts)) for row in self._source.read_history()]
            voided = _voided_ever(placed)
            rows: list[LedgerEvent] = []
            for row, stamped in placed:
                if stamped is None:
                    # A correction whose own ts does not parse is inert (`is_well_formed`
                    # refuses it, and no correction voids a correction); any other row
                    # that cannot be placed stood at no instant, so a void of it, booked
                    # whenever, drops it here, and without one the view refuses (293).
                    if row.event != CORRECTION_EVENT and subject_key(row) not in voided:
                        _unplaced(row, self._instant)
                    continue
                if stamped <= self._instant:
                    rows.append(row)
            self._cached_events = rows
        return self._cached_events


def ledger_at(ledger: Ledger, instant: datetime) -> Ledger:
    """Read *ledger* as it stood at *instant*: its rows to then, corrected only by then.

    A row that cannot be placed in time is dropped by a void booked at any time, since it
    stood at no instant (ruling 293).

    A naive *instant* is read as UTC, as the ledger reads a naive ``ts``.

    Returns:
        A read-only ledger view; every write through it is refused.

    """
    return _LedgerAt(ledger, instant)


class TurnoverTag(BaseModel):
    """A tag hung and not cleared at the instant, and its holder (ruling 4)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    tag_id: str = Field(..., description="TAG-<NN>-<slug>")
    order: str = Field(..., description="The order the tag is issued on")
    work_package: str = Field(..., description="The repair package of the order")
    surface: str = Field(..., description="The surface as written, <kind>:<name>")
    position: str = Field(..., description="The position it is hung in")
    holder: str = Field(..., description="The MX session that holds it, open at the hang")


class TurnoverFinding(BaseModel):
    """An open inspector's line at the instant, a finding awaiting buy-back (ruling 284)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    discrepancy_id: str = Field(..., description="The line's id")
    order: str = Field(..., description="The order the line is on")
    work_package: str = Field(..., description="The repair package of the order")
    point: str | None = Field(..., description="The (I) point the refuted review signed")
    finding_id: str | None = Field(..., description="The review's finding the line carries")
    description: str = Field(..., description="What is wrong")


class TurnoverOrder(BaseModel):
    """An order from commencement to close at the instant, and its holding stops (283)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    order: str = Field(..., description="The order's id")
    work_package: str = Field(..., description="The package the order sits in")
    state: TurnoverState = Field(..., description="Its state at the instant")
    stops: tuple[Hold, ...] = Field(..., description="Every standing stop holding it, own first")


class Turnover(BaseModel):
    """The three views a shift turnover is composed from, as of one instant (ruling 19)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    instant: datetime = Field(..., description="The instant the ledger was read as of")
    tags: tuple[TurnoverTag, ...] = Field(..., description="Tags hung and not cleared")
    findings: tuple[TurnoverFinding, ...] = Field(..., description="Findings awaiting buy-back")
    orders: tuple[TurnoverOrder, ...] = Field(..., description="Orders commenced to closed")


def _tags(ledger: Ledger) -> tuple[TurnoverTag, ...]:
    try:
        hangs, clears = tag_hangs(ledger), tag_clears(ledger)
    except TagOutError as exc:
        _refuse(f"The turnover's tags view cannot be read (RP-12 ruling 19): {exc}")
    return tuple(
        TurnoverTag(
            tag_id=hang.tag_id,
            order=hang.order,
            work_package=hang.work_package,
            surface=hang.surface,
            position=hang.position,
            holder=hang.mx_session_id,
        )
        for tag, hang in hangs.items()
        if tag not in clears
    )


def _findings(ledger: Ledger) -> tuple[TurnoverFinding, ...]:
    try:
        lines = discrepancy_list(ledger)
    except DiscrepancyError as exc:
        _refuse(f"The turnover's findings view cannot be read (RP-12 ruling 19): {exc}")
    return tuple(
        TurnoverFinding(
            discrepancy_id=item.record.discrepancy_id,
            order=item.record.order,
            work_package=item.record.work_package,
            point=item.record.point,
            finding_id=item.record.finding_id,
            description=item.record.description,
        )
        for item in lines
        if item.is_open and item.record.source == INSPECTOR_REJECTION
    )


def _last_moves(ledger: Ledger) -> dict[str, OrderTransitionedEvent]:
    last: dict[str, OrderTransitionedEvent] = {}
    for row in ledger.query(event_type="order_transitioned"):
        try:
            move = OrderTransitionedEvent.model_validate(row.model_dump())
        except ValidationError as exc:
            _refuse(
                "The turnover's orders view cannot be read (RP-12 ruling 19): "
                + malformed_row_message(row, exc, "no order's state can be read", ruling=19)
            )
        last[move.order] = move
    return last


def _stops(ledger: Ledger, work_package: str, order: str) -> tuple[Hold, ...]:
    # `holds` reads the stop rows and the tag issues; a row neither's shape admits is
    # refused there, by type or by a field the row lacks, and named here for the view.
    try:
        return holds(ledger, work_package, order)
    except (WorkPackageLedgerError, TagOutError, ValidationError, KeyError) as exc:
        _refuse(
            f"The turnover's orders view cannot read the stops holding {order} "
            f"(RP-12 ruling 283): {exc!r}. A malformed stop row is recovered by voiding it with "
            "`uv run gz ledger correct`, never by editing the ledger."
        )


def _orders(ledger: Ledger) -> tuple[TurnoverOrder, ...]:
    turned_over: list[TurnoverOrder] = []
    for order, move in _last_moves(ledger).items():
        if move.to_state not in _TURNED_OVER:
            continue
        state: TurnoverState = "commenced" if move.to_state == "commenced" else "accepted"
        turned_over.append(
            TurnoverOrder(
                order=order,
                work_package=move.work_package,
                state=state,
                stops=_stops(ledger, move.work_package, order),
            )
        )
    return tuple(turned_over)


def read_turnover(ledger: Ledger, instant: datetime) -> Turnover:
    """Read the shift turnover's three views as the ledger stood at *instant* (ruling 19).

    A view the ledger cannot supply refuses with :class:`TurnoverError`; nothing reads as
    empty in its place. A naive *instant* is read as UTC.

    Returns:
        The tags hung and not cleared in the order they were hung, the open inspector's
        lines in the order they were recorded, and the orders from commencement to close
        in the order they were opened.

    """
    view = ledger_at(ledger, instant)
    return Turnover(
        instant=_aware(instant),
        tags=_tags(view),
        findings=_findings(view),
        orders=_orders(view),
    )


#: The section's three view headings, each followed by its entries (ruling 19).
TAGS_HEADING = "Tags hung and not cleared"
FINDINGS_HEADING = "Findings awaiting buy-back"
ORDERS_HEADING = "Orders from commencement to close"
NOTES_HEADING = "Notes"
_VIEW_HEADINGS = (TAGS_HEADING, FINDINGS_HEADING, ORDERS_HEADING)
#: An entry is a bullet whose first token is the entry's id in backticks.
_ENTRY_RE = re.compile(r"^- `([^`]+)`")


class HandedOver(BaseModel):
    """The entry ids a written § Shift turnover names, each view apart (ruling 19)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    tags: tuple[str, ...] = Field(..., description="The tag ids under the tags heading")
    findings: tuple[str, ...] = Field(..., description="The line ids under the findings heading")
    orders: tuple[str, ...] = Field(..., description="The order ids under the orders heading")


def _one_line(text: str) -> str:
    """Collapse every run of whitespace to one space, so free text cannot start a line.

    A description or a note carrying a newline could otherwise write a view heading or
    an entry bullet the reader takes as structure (O7 task 2's reviews).

    Returns:
        *text* on one line.

    """
    return " ".join(text.split())


def _tag_line(tag: TurnoverTag) -> str:
    return (
        f"- `{tag.tag_id}` on `{tag.order}` ({tag.work_package}): `{tag.surface}` in "
        f"{tag.position}, held by `{tag.holder}`"
    )


def _finding_line(finding: TurnoverFinding) -> str:
    point = f" at `{finding.point}`" if finding.point is not None else ""
    named = f", finding `{finding.finding_id}`" if finding.finding_id is not None else ""
    return f"- `{finding.discrepancy_id}` on `{finding.order}`{point}{named}: {finding.description}"


def _order_line(order: TurnoverOrder) -> str:
    stops = "; ".join(
        f"{stop.trigger} stop on {stop.order or stop.work_package}, for the {stop.resolver}"
        for stop in order.stops
    )
    held = f", held by: {stops}" if stops else ""
    return f"- `{order.order}` ({order.work_package}) {order.state}{held}"


def render_turnover(turnover: Turnover, notes: Sequence[str] = ()) -> str:
    """Write § Shift turnover's body from the three views, the author's notes after (19).

    Each entry is a bullet led by its id in backticks, under its view's heading, and an
    empty view reads ``- none``; the notes follow under their own heading, so a note
    adds no entry and removes none. Every entry and note is written on one line, so
    free text cannot write a heading or a bullet the reader takes as structure.

    Returns:
        The section body, without its heading.

    """
    views = (
        (TAGS_HEADING, [_one_line(_tag_line(tag)) for tag in turnover.tags]),
        (FINDINGS_HEADING, [_one_line(_finding_line(f)) for f in turnover.findings]),
        (ORDERS_HEADING, [_one_line(_order_line(order)) for order in turnover.orders]),
    )
    lines = [
        (
            f"Composed from the ledger as it stood at {turnover.instant.isoformat()} "
            "(RP-12 rulings 19 and 285); an entry is never removed by hand."
        ),
    ]
    for heading, entries in views:
        lines.extend(["", f"{heading}:", *(entries or ["- none"])])
    if notes:
        lines.extend(["", f"{NOTES_HEADING}:", *(f"- {_one_line(note)}" for note in notes)])
    return "\n".join(lines)


def parse_turnover(body: str) -> HandedOver | None:
    """Read the entry ids a written § Shift turnover names, under each view's heading.

    A bullet outside a view's heading, a note included, names no entry.

    Returns:
        Each view's ids in the order written; None when no view heading is found, so a
        section that is not a composed turnover never reads as one handing over nothing.

    """
    found: dict[str, list[str]] = {heading: [] for heading in _VIEW_HEADINGS}
    current: str | None = None
    headed = False
    for raw in body.splitlines():
        line = raw.strip()
        if line.endswith(":") and line[:-1] in {*_VIEW_HEADINGS, NOTES_HEADING}:
            current = line[:-1] if line[:-1] in found else None
            headed = headed or current is not None
            continue
        if current is not None and (match := _ENTRY_RE.match(line)):
            found[current].append(match.group(1))
    if not headed:
        return None
    return HandedOver(
        tags=tuple(found[TAGS_HEADING]),
        findings=tuple(found[FINDINGS_HEADING]),
        orders=tuple(found[ORDERS_HEADING]),
    )


#: A turnover heading in any spelling a Markdown reader, or a reader matching ``\\s``,
#: could take for it: any level, any case, any whitespace (a newline or a non-breaking
#: space included), closing hashes, ending at its own line's end. One pattern serves
#: the write guard, the resume count and the turnover's reader, so no spelling passes
#: the guard and is read at resume (O7 task 2's reviews and re-reviews).
TURNOVER_HEADING_RE = re.compile(
    r"^\s*#{1,6}\s+"
    + r"\s+".join(map(re.escape, TURNOVER_SECTION.split()))
    + r"[^\S\n]*#*[^\S\n]*$",
    re.MULTILINE | re.IGNORECASE,
)


def turnover_body(content: str) -> str:
    """Return the body of the document's turnover, read with the guard's own pattern.

    Returns:
        The text from the turnover heading to the next ``##`` heading; empty without one.

    """
    match = TURNOVER_HEADING_RE.search(content)
    if match is None:
        return ""
    rest = content[match.end() :]
    nxt = re.search(r"^##\s+", rest, re.MULTILINE)
    return rest[: nxt.start()] if nxt else rest


#: How an entry stands at resume against the turnover handed over (ruling 288).
ReviewStatus = Literal["standing", "new", "gone"]


class ReviewEntry(BaseModel):
    """One entry of a view, read now or handed over, and how it stands (ruling 288)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(..., description="The entry's id: a tag, a discrepancy line or an order")
    status: ReviewStatus = Field(
        ..., description="standing: handed over and read now; new: read now only; gone: since"
    )


class TurnoverReview(BaseModel):
    """The turnover handed over beside the views read now, for the relief's review (288)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    handed_over: bool = Field(..., description="Whether the resumed handoff carried a turnover")
    handed: HandedOver | None = Field(
        None, description="What the resumed handoff handed over, kept when the views refuse"
    )
    instant: datetime | None = Field(None, description="The instant the views were read now")
    tags: tuple[ReviewEntry, ...] = Field((), description="The tags view, reviewed")
    findings: tuple[ReviewEntry, ...] = Field((), description="The findings view, reviewed")
    orders: tuple[ReviewEntry, ...] = Field((), description="The orders view, reviewed")
    refusal: str | None = Field(None, description="Why the views could not be read now")


def _reviewed(handed: tuple[str, ...], now: tuple[str, ...]) -> tuple[ReviewEntry, ...]:
    current = [
        ReviewEntry(id=entry, status="standing" if entry in handed else "new") for entry in now
    ]
    gone = [ReviewEntry(id=entry, status="gone") for entry in handed if entry not in now]
    return (*current, *gone)


def review_turnover(handed: HandedOver | None, now: Turnover) -> TurnoverReview:
    """Set the turnover handed over beside the views read now (ruling 288).

    *handed* is None when the resumed handoff carried no turnover; every entry read now
    is then new.

    Returns:
        Each view's entries read now, standing or new, in the views' order, then those
        handed over and gone since, in the order written.

    """
    given = handed if handed is not None else HandedOver(tags=(), findings=(), orders=())
    return TurnoverReview(
        handed_over=handed is not None,
        handed=handed,
        instant=now.instant,
        tags=_reviewed(given.tags, tuple(tag.tag_id for tag in now.tags)),
        findings=_reviewed(given.findings, tuple(f.discrepancy_id for f in now.findings)),
        orders=_reviewed(given.orders, tuple(order.order for order in now.orders)),
    )


#: The rows the replay reads: the tags' hangs and clears, the MX sessions' opens and
#: closes, and the corrections that may void any of them (ruling 19, refusal 7).
_REPLAY_EVENTS = frozenset(
    {"tag_hung", "tag_cleared", "mx_session_opened", "mx_session_closed", CORRECTION_EVENT}
)


class _Rows(_ReadOnlyLedger):
    """A read-only ledger over a fixed list of rows, the replay's narrow source."""

    def __init__(self, path: Path, rows: list[LedgerEvent]) -> None:
        """Hold *rows* as the ledger at *path*, never read from or written to disk."""
        super().__init__(path)
        self._rows = tuple(rows)

    @override
    def read_history(self) -> list[LedgerEvent]:
        return list(self._rows)


def _hangar_open(view: Ledger) -> bool:
    opened: set[str] = set()
    for row in view.query():
        session = row.extra.get("session_id")
        if not isinstance(session, str):
            continue
        if row.event == "mx_session_opened":
            opened.add(session)
        elif row.event == "mx_session_closed":
            opened.discard(session)
    return bool(opened)


def hangar_open_at(ledger: Ledger, instant: datetime) -> bool:
    """Say whether an MX session was open in *ledger* as it stood at *instant* (289, 298).

    The one predicate for a hangar handoff: the replay judges a handoff by it, and
    ``gz handoff create`` composes § Shift Turnover by it, so a handoff gz writes always
    passes its replay, whatever the marker says (ruling 298). It reads the replay's rows
    alone, the tag, session and correction events, so a row of any other event never
    decides it. A ledger that holds, as it stood then, one of those rows the view cannot
    place refuses as the view does, with TurnoverError; a ledger line that cannot be read
    raises ValueError, and a ledger file that cannot be opened OSError.

    Returns:
        True when a session opened by then is not closed by then.

    """
    rows = [row for row in ledger.read_history() if row.event in _REPLAY_EVENTS]
    return _hangar_open(ledger_at(_Rows(ledger.path, rows), instant))


#: A handoff's file name leads with the instant `gz handoff create` wrote it (ruling 290).
_FILE_INSTANT_RE = re.compile(r"^(\d{8}T\d{6}Z)-")


def file_instant(name: str) -> datetime | None:
    """Read the instant a handoff's file name carries, to the second (ruling 290).

    Returns:
        The aware instant, or None when the name carries none.

    """
    match = _FILE_INSTANT_RE.match(name)
    if match is None:
        return None
    return datetime.strptime(match.group(1), "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC)


def frontmatter_instant(raw: object) -> datetime | None:
    """Read a frontmatter timestamp, a string or the date YAML makes of an unquoted one.

    Returns:
        The aware instant, a naive one read as UTC; None when it cannot be read.

    """
    if isinstance(raw, datetime):
        return _aware(raw)
    return parse_ledger_ts(raw)


def handoff_instants(stated: datetime | None, named: datetime | None) -> tuple[datetime, ...]:
    """Return the instants a handoff is judged at: its frontmatter's and its file name's.

    The file name carries the instant to the second, so a frontmatter instant inside the
    same second is one placement, judged once at the frontmatter's own instant.

    Returns:
        Each distinct placement, the frontmatter's first; empty when neither places it.

    """
    if stated is None:
        return () if named is None else (named,)
    if named is None or stated.replace(microsecond=0) == named:
        return (stated,)
    return (stated, named)


class TurnoverReplay:
    """Replay the ledger to each hangar handoff's instants (rulings 19, 289 and 290).

    Built once over the ledger's tag, session and correction rows, then asked of each
    handoff in turn, so a corpus is replayed without re-reading the ledger. A ledger the
    replay cannot read is refused once, as :attr:`refusal`, never once per handoff.
    """

    def __init__(self, ledger: Ledger) -> None:
        """Read *ledger*'s tag, session and correction rows once, for every replay."""
        rows = [row for row in ledger.read_history() if row.event in _REPLAY_EVENTS]
        self._ledger = _Rows(ledger.path, rows)
        self.judged = 0
        self.refusal: str | None = None
        try:
            # Every row the replay reads, read once at the far end of time: a row the
            # views refuse is refused here, once, rather than at every handoff after it.
            _tags(ledger_at(self._ledger, datetime.max.replace(tzinfo=UTC)))
        except TurnoverError as exc:
            self.refusal = str(exc)

    def omissions(self, content: str, instants: tuple[datetime, ...]) -> tuple[str, ...]:
        """Name what a handoff placed at *instants* fails to turn over.

        A hangar handoff, one written while an MX session was open as the ledger stood
        at any of its instants, is judged at each such instant by the same rule (rulings
        289 and 290): every tag hung and not cleared then must be named under its
        turnover's tags heading, a missing turnover naming none. A handoff carrying more
        than one turnover heading cannot say which it handed over, and is named for that.

        Returns:
            One reason per omission; empty when the handoff turns over every hung tag at
            every instant, or was written outside the hangar.

        """
        handed = parse_turnover(turnover_body(content))
        named = set(handed.tags) if handed is not None else set()
        reasons: list[str] = []
        hangar = False
        for instant in instants:
            if not hangar_open_at(self._ledger, instant):
                continue
            view = ledger_at(self._ledger, instant)
            if not hangar:
                hangar = True
                self.judged += 1
            if len(TURNOVER_HEADING_RE.findall(content)) > 1:
                return (f"it carries more than one {TURNOVER_SECTION} heading",)
            reasons.extend(
                f"tag {tag.tag_id} hung at {_aware(instant).isoformat()} is not in its "
                f"{TURNOVER_SECTION}"
                for tag in _tags(view)
                if tag.tag_id not in named
            )
        return tuple(dict.fromkeys(reasons))
