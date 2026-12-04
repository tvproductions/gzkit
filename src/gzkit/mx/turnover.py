"""The shift turnover's three views, read as the ledger stood at an instant (RP-12 O7 task 1).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: while the hangar is open a
session relief is a shift turnover (C11), and ruling 19 has `gz handoff create` compose
its § Shift turnover from three views and the `handoff-documents` gate replay the ledger
to each handoff's timestamp. Both read the views here: the tags hung and not cleared,
each with its holder (ruling 4); the findings awaiting buy-back, the open inspector's
lines alone (rulings 16 and 284); and the orders from commencement to close, each with
the stops holding it (ruling 283). An instant reads the ledger as it stood then: its rows
to that instant, netted only by the corrections booked by then (ruling 285). A view that
cannot be read refuses; it never reads as empty.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Literal, NoReturn, override

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from gzkit.events import OrderTransitionedEvent
from gzkit.ledger import Ledger, LedgerEvent
from gzkit.ledger_corrections import parse_ledger_ts
from gzkit.mx.record_rows import (
    INSPECTOR_REJECTION,
    DiscrepancyError,
    discrepancy_list,
    malformed_row_message,
)
from gzkit.mx.tag_rows import TagOutError, tag_clears, tag_hangs
from gzkit.work_package_ledger import Hold, holds

if TYPE_CHECKING:
    from collections.abc import Sequence

#: The order states ruling 283 turns over: from commencement to close.
TurnoverState = Literal["commenced", "accepted"]
_TURNED_OVER: tuple[TurnoverState, ...] = ("commenced", "accepted")


class TurnoverError(ValueError):
    """A turnover view the ledger cannot supply, or a write through a read-only view."""


def _refuse(message: str) -> NoReturn:
    raise TurnoverError(message)


class _LedgerAt(Ledger):
    """A read-only view of a ledger as it stood at an instant (ruling 285).

    Its history is the source's rows whose ``ts`` is at or before the instant, so every
    reader built on the ledger (the live stream, the evidence stream, ``query``) nets
    only the corrections booked by then. A row whose ``ts`` cannot be read cannot be
    placed before or after the instant, so the view refuses rather than guess.
    """

    def __init__(self, source: Ledger, instant: datetime) -> None:
        super().__init__(source.path)
        self._source = source
        self._instant = instant

    @override
    def read_history(self) -> list[LedgerEvent]:
        if self._cached_events is None:
            rows: list[LedgerEvent] = []
            for row in self._source.read_history():
                stamped = parse_ledger_ts(row.ts)
                if stamped is None:
                    _refuse(
                        f"The ledger's {row.event} row {row.id!r} carries a ts that does not "
                        f"parse ({row.ts!r}), so the ledger cannot be read as it stood at "
                        f"{self._instant.isoformat()} (RP-12 ruling 285). Void the row with "
                        f"`uv run gz ledger correct --subject-event {row.event} --subject-id "
                        f"{row.id} --subject-ts {row.ts} --disposition void --cause agent-error "
                        '--reason "<why>" --attestor g0`, then read it again.'
                    )
                if stamped <= self._instant:
                    rows.append(row)
            self._cached_events = rows
        return self._cached_events

    @override
    def append_many(self, events: Sequence[LedgerEvent]) -> list[LedgerEvent]:
        del events  # nothing is written through the view
        _refuse(
            "The ledger read as it stood at an instant is a read-only view (RP-12 ruling 285); "
            "nothing was written. Append through the ledger itself."
        )

    @override
    def create(self) -> None:
        _refuse(
            "The ledger read as it stood at an instant is a read-only view (RP-12 ruling 285); "
            "it creates no ledger."
        )


def ledger_at(ledger: Ledger, instant: datetime) -> Ledger:
    """Read *ledger* as it stood at *instant*: its rows to then, corrected only by then.

    Returns:
        A read-only ledger view; any write through it is refused.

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
                stops=holds(ledger, move.work_package, order),
            )
        )
    return tuple(turned_over)


def read_turnover(ledger: Ledger, instant: datetime) -> Turnover:
    """Read the shift turnover's three views as the ledger stood at *instant* (ruling 19).

    A view the ledger cannot supply refuses with :class:`TurnoverError`; nothing reads as
    empty in its place.

    Returns:
        The tags hung and not cleared, the open inspector's lines and the orders from
        commencement to close, each in ledger order.

    """
    view = ledger_at(ledger, instant)
    return Turnover(
        instant=instant,
        tags=_tags(view),
        findings=_findings(view),
        orders=_orders(view),
    )
