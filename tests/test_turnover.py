"""The shift turnover's three views, read as the ledger stood at an instant (RP-12 O7 task 1).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: ruling 19 has `gz handoff
create` compose § Shift turnover from three views and `gz check` replay the ledger to
each handoff's timestamp, in a step of its own (ruling 295). The views are the tags hung
and not cleared with their holder (ruling 4), the findings awaiting buy-back, the open
inspector's lines alone (ruling 284), and the orders from commencement to close with
the stops holding each (ruling 283). An instant reads the ledger as it stood then: its
rows to that instant, netted only by the corrections booked by then (ruling 285). A
view that cannot be read refuses; it never reads as empty.

Every row is booked at a stated ``ts`` on a fixed timeline, so an instant falls before,
on or after a row by construction, never by the wall clock.
"""

import io
import json
import unittest
from contextlib import redirect_stdout
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, override
from unittest.mock import patch

from rich.console import Console

from gzkit.commands.handoff import handoff_create_cmd, handoff_resume_cmd
from gzkit.commands.quality import _STEP_GUARD_META, _apply_mx_seam, _build_check_steps
from gzkit.enforcement import _run_single_claim, production_enforcement_registry
from gzkit.events import (
    DiscrepancyClearedEvent,
    DiscrepancyRecordedEvent,
    OrderTransitionedEvent,
    TagClearedEvent,
    TagHungEvent,
    TagIssuedEvent,
)
from gzkit.handoff_api import create_handoff, resume_handoff
from gzkit.handoff_archive import execute_archive, plan_archive_one
from gzkit.handoff_validation import TURNOVER_SECTION, HandoffValidationError
from gzkit.ledger import Ledger, LedgerEvent, ledger_row
from gzkit.ledger_corrections import CORRECTION_EVENT
from gzkit.mx import levels
from gzkit.mx.turnover import (
    HandedOver,
    TurnoverError,
    file_instant,
    ledger_at,
    parse_turnover,
    read_turnover,
    render_turnover,
    review_turnover,
    turnover_body,
)
from gzkit.quality import run_handoff_document_audit, run_handoff_turnover_replay
from gzkit.session_exit import book_exit_bookmark
from tests.mx.held import open_marker

_START = datetime(2026, 1, 1, tzinfo=UTC)
_PACKAGE = "RP-0001-stamp"
_ORDER = "RO-0001-import"
_REVIEW = "a" * 64
_HANGER = "D-00000000000000aa"
_ITEM = {
    "work_package": _PACKAGE,
    "tag_class": "Danger",
    "surface_kind": "path",
    "position": "off",
    "hazard": "The stamp generator is rewritten.",
    "removal_procedure": "Re-register the hook.",
    "source": "order-work",
    "check_level": "C",
}


def _at(minute: int) -> datetime:
    return _START + timedelta(minutes=minute)


def _ts(minute: int) -> str:
    return _at(minute).isoformat()


def _tag_id(n: int) -> str:
    return f"TAG-{n:04d}-stamp"


def _handed(body: str) -> HandedOver:
    """Read a composed section back, which a composed section always parses to."""
    handed = parse_turnover(body)
    if handed is None:
        raise AssertionError(body)
    return handed


class _TurnoverCase(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self._dir = TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.ledger = Ledger(Path(self._dir.name) / "ledger.jsonl")

    def book(self, minute: int, model: Any, fields: dict[str, object]) -> LedgerEvent:
        return self.ledger.append(ledger_row(model.model_validate({**fields, "ts": _ts(minute)})))

    def raw(self, minute: int, fields: dict[str, object]) -> LedgerEvent:
        return self.ledger.append(LedgerEvent.model_validate({**fields, "ts": _ts(minute)}))

    def issue(self, minute: int, n: int) -> None:
        surface = f"src/stamp{n}.py"
        self.book(
            minute,
            TagIssuedEvent,
            {
                **_ITEM,
                "event": "tag_issued",
                "id": _tag_id(n),
                "tag_id": _tag_id(n),
                "order": _ORDER,
                "surface": f"path:{surface}",
                "surface_name": surface,
                "mx_session_id": "mx-1",
            },
        )

    def hang(self, minute: int, n: int) -> LedgerEvent:
        surface = f"src/stamp{n}.py"
        return self.book(
            minute,
            TagHungEvent,
            {
                **_ITEM,
                "event": "tag_hung",
                "id": _tag_id(n),
                "tag_id": _tag_id(n),
                "order": _ORDER,
                "surface": f"path:{surface}",
                "surface_name": surface,
                "dispatch_id": _HANGER,
                "issued_by_session": "mx-1",
                "mx_session_id": "mx-1",
            },
        )

    def clear(self, minute: int, n: int) -> None:
        self.book(
            minute,
            TagClearedEvent,
            {
                "event": "tag_cleared",
                "id": _tag_id(n),
                "tag_id": _tag_id(n),
                "order": _ORDER,
                "work_package": _PACKAGE,
                "dispatch_id": "D-00000000000000bb",
                "hanging_dispatch_id": _HANGER,
                "position_found": "off",
                "authorized_by_session": "mx-1",
                "mx_session_id": "mx-1",
            },
        )

    def move(self, minute: int, order: str, to_state: str) -> LedgerEvent:
        return self.book(
            minute,
            OrderTransitionedEvent,
            {
                "event": "order_transitioned",
                "id": order,
                "order": order,
                "work_package": _PACKAGE,
                "to_state": to_state,
                "evidence": "evt",
            },
        )

    def commence(self, minute: int, order: str) -> None:
        for offset, state in enumerate(("opened", "frozen", "commenced")):
            self.move(minute + offset, order, state)

    def line(self, minute: int, discrepancy_id: str, source: str, **fields: object) -> None:
        self.book(
            minute,
            DiscrepancyRecordedEvent,
            {
                "event": "discrepancy_recorded",
                "id": discrepancy_id,
                "discrepancy_id": discrepancy_id,
                "order": _ORDER,
                "work_package": _PACKAGE,
                "grade": "blocks-return-to-service",
                "source": source,
                "description": "What is wrong.",
                "mx_session_id": "mx-1",
                **fields,
            },
        )

    def inspector_line(self, minute: int, discrepancy_id: str, finding: str) -> None:
        self.line(
            minute,
            discrepancy_id,
            "inspector-rejection",
            point=f"{_ORDER}/final",
            review_id=_REVIEW,
            finding_id=finding,
            dispatch_id=_HANGER,
        )

    def clear_line(self, minute: int, discrepancy_id: str) -> None:
        self.book(
            minute,
            DiscrepancyClearedEvent,
            {
                "event": "discrepancy_cleared",
                "id": discrepancy_id,
                "discrepancy_id": discrepancy_id,
                "order": _ORDER,
                "work_package": _PACKAGE,
                "entry_id": "ENT-0001-rework",
                "mx_session_id": "mx-1",
            },
        )

    def block(self, minute: int, order: str) -> None:
        # A block before ruling 206 reads as the operator's decision owed, held on its order.
        self.raw(
            minute,
            {
                "event": "work_package_blocked",
                "id": order,
                "work_package": _PACKAGE,
                "order": order,
                "reason": "r",
                "next_operator_action": "n",
                "fix_cycles": {},
                "refutations": {},
                "bound": 2,
                "at_bound": [],
                "held": [],
                "exits_used": [],
                "reopened": [],
            },
        )

    def void(self, minute: int, subject: dict[str, Any]) -> None:
        self.raw(
            minute,
            {
                "event": CORRECTION_EVENT,
                "id": subject["id"],
                "subject_event": subject["event"],
                "subject_id": subject["id"],
                "subject_ts": subject["ts"],
                "disposition": "void",
                "cause": "agent-error",
                "attestor": "g0",
                "reason": "booked in error",
            },
        )


class TheEmptyLedger(_TurnoverCase):
    """Ruling 19: an empty ledger is a readable ledger, turning over nothing."""

    def test_an_empty_ledger_turns_over_nothing(self) -> None:
        # given a ledger with no row
        # when the turnover is read
        turnover = read_turnover(self.ledger, _at(10))
        # then every view is empty
        self.assertEqual((turnover.tags, turnover.findings, turnover.orders), ((), (), ()))


class TheTagsView(_TurnoverCase):
    """Ruling 4: the tags hung and not cleared, each with its holder, the MX session."""

    def test_only_a_hung_tag_not_cleared_is_turned_over_with_its_holder(self) -> None:
        # given one tag issued only, one hung, and one hung and cleared
        for n in (1, 2, 3):
            self.issue(n, n)
        self.hang(4, 2)
        self.hang(5, 3)
        self.clear(6, 3)
        # when the turnover is read after them
        tags = read_turnover(self.ledger, _at(10)).tags
        # then the hung tag alone is turned over, held by the MX session that hung it
        self.assertEqual([tag.tag_id for tag in tags], [_tag_id(2)])
        self.assertEqual((tags[0].order, tags[0].holder), (_ORDER, "mx-1"))

    def test_a_tag_cleared_after_the_instant_still_hangs_at_it(self) -> None:
        # given a tag hung at minute 2 and cleared at minute 4
        self.issue(1, 1)
        self.hang(2, 1)
        self.clear(4, 1)
        # when the turnover is read at minute 3 and at minute 5
        at_three = read_turnover(self.ledger, _at(3)).tags
        at_five = read_turnover(self.ledger, _at(5)).tags
        # then the tag hangs at minute 3 and not at minute 5
        self.assertEqual([tag.tag_id for tag in at_three], [_tag_id(1)])
        self.assertEqual(at_five, ())

    def test_a_tag_hung_after_the_instant_is_not_turned_over_at_it(self) -> None:
        # given a tag issued at minute 1 and hung at minute 3
        self.issue(1, 1)
        self.hang(3, 1)
        # when the turnover is read at minute 2
        tags = read_turnover(self.ledger, _at(2)).tags
        # then nothing hung yet
        self.assertEqual(tags, ())

    def test_a_row_booked_at_the_instant_itself_stands_at_it(self) -> None:
        # given a tag hung at minute 2
        self.issue(1, 1)
        self.hang(2, 1)
        # when the turnover is read at exactly minute 2
        tags = read_turnover(self.ledger, _at(2)).tags
        # then the ledger at an instant holds the rows to it inclusive
        self.assertEqual([tag.tag_id for tag in tags], [_tag_id(1)])


class TheCorrectionsAsTheyStood(_TurnoverCase):
    """Ruling 285: the ledger as it stood at the instant, corrected only by then."""

    def test_a_void_booked_after_the_instant_does_not_reach_back(self) -> None:
        # given a tag hung at minute 2 whose hang is voided at minute 4
        self.issue(1, 1)
        hang = self.hang(2, 1)
        self.void(4, hang.model_dump())
        # when the turnover is read at minute 3 and at minute 5
        at_three = read_turnover(self.ledger, _at(3)).tags
        at_five = read_turnover(self.ledger, _at(5)).tags
        # then the hang stood at minute 3, and the void removes it only from minute 4
        self.assertEqual([tag.tag_id for tag in at_three], [_tag_id(1)])
        self.assertEqual(at_five, ())

    def test_a_void_booked_before_the_instant_applies_at_it(self) -> None:
        # given a tag hung at minute 2 whose hang is voided at minute 3
        self.issue(1, 1)
        hang = self.hang(2, 1)
        self.void(3, hang.model_dump())
        # when the turnover is read at minute 4
        tags = read_turnover(self.ledger, _at(4)).tags
        # then the voided hang never stood
        self.assertEqual(tags, ())

    def test_a_void_of_an_orders_commencement_after_the_instant_does_not_reach_back(
        self,
    ) -> None:
        # given an order commenced at minute 3 whose commencement is voided at minute 5
        self.move(1, _ORDER, "opened")
        self.move(2, _ORDER, "frozen")
        commenced = self.move(3, _ORDER, "commenced")
        self.void(5, commenced.model_dump())
        # when the turnover is read at minute 4 and at minute 6
        at_four = read_turnover(self.ledger, _at(4)).orders
        at_six = read_turnover(self.ledger, _at(6)).orders
        # then the order was commenced at minute 4, and frozen again from the void on
        self.assertEqual([(o.order, o.state) for o in at_four], [(_ORDER, "commenced")])
        self.assertEqual(at_six, ())


class TheFindingsView(_TurnoverCase):
    """Ruling 284: the findings awaiting buy-back are the open inspector's lines alone."""

    def test_an_open_inspectors_line_is_turned_over_and_no_other(self) -> None:
        # given an open inspector's line, a bought-back one, and an open line from the work
        self.inspector_line(1, "DSC-0001-found", "F-1")
        self.inspector_line(2, "DSC-0002-bought", "F-2")
        self.clear_line(3, "DSC-0002-bought")
        self.line(4, "DSC-0003-work", "found-in-work", dispatch_id="D-00000000000000bb")
        # when the turnover is read after them
        findings = read_turnover(self.ledger, _at(10)).findings
        # then the open inspector's line alone, with its order, point and finding
        self.assertEqual([f.discrepancy_id for f in findings], ["DSC-0001-found"])
        self.assertEqual(
            (findings[0].order, findings[0].point, findings[0].finding_id),
            (_ORDER, f"{_ORDER}/final", "F-1"),
        )

    def test_a_line_bought_back_after_the_instant_still_awaits_buy_back_at_it(self) -> None:
        # given an inspector's line recorded at minute 1 and cleared at minute 3
        self.inspector_line(1, "DSC-0001-found", "F-1")
        self.clear_line(3, "DSC-0001-found")
        # when the turnover is read at minute 2
        findings = read_turnover(self.ledger, _at(2)).findings
        # then the line still awaits its buy-back
        self.assertEqual([f.discrepancy_id for f in findings], ["DSC-0001-found"])


class TheOrdersView(_TurnoverCase):
    """Ruling 283: every order from commencement to close, with the stops holding it."""

    def test_a_commenced_and_an_accepted_order_are_turned_over_and_no_other(self) -> None:
        # given orders opened, frozen, commenced, accepted and closed
        states = {
            "RO-0001-opened": ["opened"],
            "RO-0002-frozen": ["opened", "frozen"],
            "RO-0003-work": ["opened", "frozen", "commenced"],
            "RO-0004-done": ["opened", "frozen", "commenced", "accepted"],
            "RO-0005-closed": ["opened", "frozen", "commenced", "accepted", "closed"],
        }
        minute = 0
        for order, moves in states.items():
            for state in moves:
                minute += 1
                self.move(minute, order, state)
        # when the turnover is read after them
        orders = read_turnover(self.ledger, _at(minute + 1)).orders
        # then the commenced and the accepted orders, each with its state
        self.assertEqual(
            [(o.order, o.state) for o in orders],
            [("RO-0003-work", "commenced"), ("RO-0004-done", "accepted")],
        )

    def test_a_stopped_order_carries_the_stop_holding_it(self) -> None:
        # given a commenced order its stop holds, and one no stop holds
        self.commence(1, "RO-0001-held")
        self.commence(4, "RO-0002-free")
        self.block(7, "RO-0001-held")
        # when the turnover is read after them
        orders = {o.order: o for o in read_turnover(self.ledger, _at(10)).orders}
        # then the held order names its stop and the other names none
        self.assertEqual(
            [(stop.order, stop.resolver) for stop in orders["RO-0001-held"].stops],
            [("RO-0001-held", "operator")],
        )
        self.assertEqual(orders["RO-0002-free"].stops, ())

    def test_a_stop_booked_after_the_instant_does_not_hold_the_order_at_it(self) -> None:
        # given an order commenced by minute 3 and blocked at minute 5
        self.commence(1, _ORDER)
        self.block(5, _ORDER)
        # when the turnover is read at minute 4
        (order,) = read_turnover(self.ledger, _at(4)).orders
        # then no stop held it yet
        self.assertEqual(order.stops, ())

    def test_an_order_commenced_after_the_instant_reads_in_its_earlier_state(self) -> None:
        # given an order frozen at minute 2 and commenced at minute 4
        self.move(1, _ORDER, "opened")
        self.move(2, _ORDER, "frozen")
        self.move(4, _ORDER, "commenced")
        # when the turnover is read at minute 3
        orders = read_turnover(self.ledger, _at(3)).orders
        # then the order was not yet commenced
        self.assertEqual(orders, ())


class AViewThatCannotBeRead(_TurnoverCase):
    """Ruling 19: an unreadable view refuses, naming itself; it never reads as empty."""

    def test_a_malformed_hang_refuses_the_tags_view(self) -> None:
        # given a tag_hung row its event's shape does not admit
        self.raw(1, {"event": "tag_hung", "id": _tag_id(1), "order": _ORDER})
        # when the turnover is read
        with self.assertRaises(TurnoverError) as caught:
            read_turnover(self.ledger, _at(2))
        # then the refusal names the view and the void that recovers the row
        self.assertIn("tags view", str(caught.exception))
        self.assertIn("gz ledger correct", str(caught.exception))

    def test_a_malformed_line_refuses_the_findings_view(self) -> None:
        # given a discrepancy_recorded row its event's shape does not admit
        self.raw(1, {"event": "discrepancy_recorded", "id": "DSC-0001-bad", "order": _ORDER})
        # when the turnover is read
        with self.assertRaises(TurnoverError) as caught:
            read_turnover(self.ledger, _at(2))
        # then the refusal names the findings view
        self.assertIn("findings view", str(caught.exception))

    def test_a_malformed_order_move_refuses_the_orders_view(self) -> None:
        # given an order_transitioned row its event's shape does not admit
        self.raw(1, {"event": "order_transitioned", "id": _ORDER, "order": _ORDER})
        # when the turnover is read
        with self.assertRaises(TurnoverError) as caught:
            read_turnover(self.ledger, _at(2))
        # then the refusal names the orders view
        self.assertIn("orders view", str(caught.exception))

    def test_a_malformed_stop_row_refuses_the_orders_view(self) -> None:
        # given a commenced order and a block row with no package
        self.commence(1, _ORDER)
        self.raw(5, {"event": "work_package_blocked", "id": _ORDER, "order": _ORDER})
        # when the turnover is read
        with self.assertRaises(TurnoverError) as caught:
            read_turnover(self.ledger, _at(6))
        # then the refusal names the orders view and the order whose stops it could not read
        self.assertIn("orders view", str(caught.exception))
        self.assertIn(_ORDER, str(caught.exception))


class TheLedgerAtAnInstant(_TurnoverCase):
    """Ruling 285: a read-only view of the ledger as it stood at an instant."""

    def test_the_view_holds_the_rows_to_the_instant_alone(self) -> None:
        # given one order move at minute 1 and a second at minute 3
        self.move(1, _ORDER, "opened")
        self.move(3, _ORDER, "frozen")
        # when the ledger is read at minute 2
        rows = ledger_at(self.ledger, _at(2)).query(event_type="order_transitioned")
        # then the first move alone
        self.assertEqual([row.extra["to_state"] for row in rows], ["opened"])

    def test_a_naive_instant_is_read_as_utc(self) -> None:
        # given one order move at minute 1 and a second at minute 3, UTC
        self.move(1, _ORDER, "opened")
        self.move(3, _ORDER, "frozen")
        # when the ledger is read at minute 2 given without a timezone
        naive = _at(2).replace(tzinfo=None)
        rows = ledger_at(self.ledger, naive).query(event_type="order_transitioned")
        # then it is read as UTC, as the ledger reads a naive ts
        self.assertEqual([row.extra["to_state"] for row in rows], ["opened"])
        self.assertEqual(read_turnover(self.ledger, naive).instant, _at(2))

    def test_every_write_through_the_view_is_refused_and_the_file_is_unchanged(self) -> None:
        # given a ledger ending in an unterminated fragment the boundary repair would cut
        self.move(1, _ORDER, "opened")
        with self.ledger.path.open("a", encoding="utf-8") as handle:
            handle.write('{"broken')
        before = self.ledger.path.read_bytes()
        view = ledger_at(self.ledger, _at(2))
        row = LedgerEvent.model_validate({"event": "probe", "id": "x"})
        typed = OrderTransitionedEvent.model_validate(
            {
                "event": "order_transitioned",
                "id": _ORDER,
                "order": _ORDER,
                "work_package": _PACKAGE,
                "to_state": "frozen",
                "evidence": "e",
            }
        )
        writes = {
            "append": lambda: view.append(row),
            "append_many": lambda: view.append_many([row]),
            "book": lambda: view.book(typed),
            "create": view.create,
            "restore_record_boundary": view.restore_record_boundary,
        }
        for name, write in writes.items():
            # when the view is written through
            # then the write is refused
            with self.subTest(write=name), self.assertRaises(TurnoverError):
                write()
        # and the ledger's bytes are untouched
        self.assertEqual(self.ledger.path.read_bytes(), before)

    def test_a_row_whose_ts_does_not_parse_refuses_the_view(self) -> None:
        # given a stored row whose ts cannot be placed before or after any instant
        row = {"schema": "gzkit.ledger.v1", "event": "probe", "id": "x", "ts": "not a time"}
        self.ledger.path.write_text(json.dumps(row) + "\n", encoding="utf-8")
        # when the ledger is read at an instant
        # then the view refuses, naming the row and the quoted void that recovers it
        with self.assertRaises(TurnoverError) as caught:
            ledger_at(self.ledger, _at(1)).read_all()
        self.assertIn("--subject-ts 'not a time'", str(caught.exception))

    def test_an_unplaced_correction_is_inert_and_left_out(self) -> None:
        # given an order move, then a correction voiding it whose own ts does not parse
        opened = self.move(1, _ORDER, "opened")
        bad = {
            "schema": "gzkit.ledger.v1",
            "event": CORRECTION_EVENT,
            "id": _ORDER,
            "ts": "not a time",
            "subject_event": "order_transitioned",
            "subject_id": _ORDER,
            "subject_ts": opened.ts,
            "disposition": "void",
            "cause": "agent-error",
            "attestor": "g0",
            "reason": "r",
        }
        with self.ledger.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(bad) + "\n")
        # when the ledger is read at minute 2
        view = ledger_at(self.ledger, _at(2))
        rows = view.query(event_type="order_transitioned")
        # then the correction voids nothing, the view reads on, and its history leaves it out
        self.assertEqual([row.extra["to_state"] for row in rows], ["opened"])
        self.assertEqual(view.query(event_type=CORRECTION_EVENT, stream="history"), [])

    def test_a_void_of_the_unplaced_row_lets_the_read_go_on(self) -> None:
        # given that row, then its void booked at minute 1, as the refusal names it
        row = {"schema": "gzkit.ledger.v1", "event": "probe", "id": "x", "ts": "not a time"}
        self.ledger.path.write_text(json.dumps(row) + "\n", encoding="utf-8")
        self.void(1, row)
        # when the ledger is read at minute 2
        rows = ledger_at(self.ledger, _at(2)).read_all()
        # then the void drops the row and the read goes on
        self.assertEqual(rows, [])


class TheSectionAsWritten(_TurnoverCase):
    """Ruling 19: the section is written from the views and read back by entry id."""

    def seat_everything(self) -> None:
        self.issue(1, 1)
        self.hang(2, 1)
        self.inspector_line(3, "DSC-0001-found", "F-1")
        self.commence(4, _ORDER)
        self.block(7, _ORDER)

    def test_every_entry_is_written_and_read_back_by_its_id(self) -> None:
        # given a hung tag, an open inspector's line and a stopped commenced order
        self.seat_everything()
        turnover = read_turnover(self.ledger, _at(10))
        # when the section is written and read back
        handed = _handed(render_turnover(turnover))
        # then each view's ids come back, each in its own view
        self.assertEqual(handed.tags, (_tag_id(1),))
        self.assertEqual(handed.findings, ("DSC-0001-found",))
        self.assertEqual(handed.orders, (_ORDER,))

    def test_an_empty_view_is_written_as_none_and_reads_back_empty(self) -> None:
        # given an empty ledger
        turnover = read_turnover(self.ledger, _at(1))
        # when the section is written and read back
        body = render_turnover(turnover)
        handed = _handed(body)
        # then each view says none and reads back empty
        self.assertEqual(body.count("- none"), 3)
        self.assertEqual((handed.tags, handed.findings, handed.orders), ((), (), ()))

    def test_a_note_is_written_after_the_entries_and_read_as_no_entry(self) -> None:
        # given a hung tag, and a note that itself names a tag in backticks
        self.issue(1, 1)
        self.hang(2, 1)
        turnover = read_turnover(self.ledger, _at(3))
        note = f"`{_tag_id(9)}` was discussed and never issued."
        # when the section is written with the note and read back
        body = render_turnover(turnover, notes=[note])
        handed = _handed(body)
        # then the note is in the section, after the entries, and adds no entry
        self.assertIn(note, body)
        self.assertGreater(body.index(note), body.index(_tag_id(1)))
        self.assertEqual(handed.tags, (_tag_id(1),))

    def test_the_section_names_the_instant_it_was_read_as_of(self) -> None:
        # given an empty ledger read at minute 5
        turnover = read_turnover(self.ledger, _at(5))
        # when the section is written
        body = render_turnover(turnover)
        # then it names the instant, so a reader knows what it was composed from
        self.assertIn(_ts(5), body)

    def test_a_section_with_no_view_heading_reads_as_no_turnover(self) -> None:
        # given text that is not a composed turnover
        # when it is read
        handed = parse_turnover("- `TAG-0001-stamp` hangs.")
        # then it is no turnover at all, never one handing over nothing
        self.assertIsNone(handed)

    def test_free_text_cannot_write_structure_the_reader_takes(self) -> None:
        # given a finding whose description, and a note, carry newlines that spell a
        # heading, a section break and an entry
        hostile = "bad\nNotes:\n## Broken\nTags hung and not cleared:\n- `TAG-0099-fake` hangs"
        self.inspector_line(1, "DSC-0001-found", "F-1")
        self.inspector_line(2, "DSC-0002-found", "F-2")
        lines = self.ledger.read_history()
        self.ledger.path.write_text("", encoding="utf-8")
        for row in lines:
            fields = row.model_dump()
            if fields.get("discrepancy_id") == "DSC-0001-found":
                fields["description"] = hostile
            self.ledger.append(LedgerEvent.model_validate(fields))
        self.commence(3, _ORDER)
        turnover = read_turnover(self.ledger, _at(10))
        # when the section is written with the hostile note and read back
        body = render_turnover(turnover, notes=[hostile])
        handed = _handed(body)
        # then exactly the entries written come back, and no free text starts a line
        self.assertEqual(handed.findings, ("DSC-0001-found", "DSC-0002-found"))
        self.assertEqual(handed.tags, ())
        self.assertEqual(handed.orders, (_ORDER,))
        self.assertFalse(any(line.startswith("## ") for line in body.splitlines()))


_SECTIONS = {
    "Current State Summary": "Task 2 is building the composition.",
    "Important Context": "The hangar is open.",
    "Decisions Made": "- [agent-chose] Composed from the views.",
    "Immediate Next Steps": "1. Review the composition.",
    "Pending Work / Open Loops": "The replay gate is task 3.",
    "Verification Checklist": "- [ ] Tests pass.",
    "Evidence / Artifacts": "The ledger rows the views read.",
}


class _HandoffCase(_TurnoverCase):
    """A project whose ledger the views read, and the handoffs written in it."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.base = Path(self._dir.name) / "project"
        self.ledger = Ledger(self.base / ".gzkit" / "ledger.jsonl")
        self.ledger.path.parent.mkdir(parents=True)

    def write(self, minute: int, **kwargs: Any) -> Path:
        return create_handoff(
            branch="main",
            agent="test-agent",
            slug=f"turnover-{minute}",
            sections=kwargs.pop("sections", _SECTIONS),
            base_path=self.base,
            timestamp=_ts(minute),
            **kwargs,
        )

    def open_session(self, minute: int, session: str = "s-replay") -> None:
        # The hangar, as the ledger stood: a session opened on the fixed timeline, with its
        # marker, since the write and the replay read the ledger's session (ruling 298).
        self.raw(minute, {"event": "mx_session_opened", "id": session, "session_id": session})
        open_marker(self.base)

    def section(self, path: Path) -> str | None:
        return turnover_body(path.read_text(encoding="utf-8")) or None

    def written(self) -> list[Path]:
        return sorted((self.base / ".gzkit" / "handoffs").glob("*.md"))


class TheComposition(_HandoffCase):
    """Rulings 19 and 287: while the hangar is open every handoff carries the turnover."""

    def test_a_hangar_handoff_carries_the_turnover_at_its_timestamp(self) -> None:
        # given an open hangar, a tag hung at minute 2 and another hung at minute 12
        self.open_session(0)
        for n, minute in ((1, 2), (2, 12)):
            self.issue(minute - 1, n)
            self.hang(minute, n)
        # when a handoff is written at minute 10
        body = self.section(self.write(10))
        # then its turnover names the tag hung by then and not the later one
        self.assertIsNotNone(body)
        self.assertEqual(_handed(body or "").tags, (_tag_id(1),))

    def test_a_checkpoint_carries_it_too(self) -> None:
        # given an open hangar and a hung tag
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        # when a checkpoint is written
        body = self.section(self.write(10, mode="CHECKPOINT"))
        # then it carries the turnover as a concluding handoff does
        self.assertEqual(_handed(body or "").tags, (_tag_id(1),))

    def test_a_handoff_written_with_the_ledger_session_open_and_no_marker_passes_its_replay(
        self,
    ) -> None:
        # given an MX session open in the ledger, its marker gone, and a hung tag
        self.raw(0, {"event": "mx_session_opened", "id": "s-dangling", "session_id": "s-dangling"})
        self.issue(1, 1)
        self.hang(2, 1)
        # when a handoff is written
        path = self.write(10)
        # then it carries the turnover the replay judges it by, and passes it (ruling 298)
        self.assertEqual(_handed(self.section(path) or "").tags, (_tag_id(1),))
        self.assertTrue(run_handoff_turnover_replay(self.base).success)

    def _plant_unplaceable(self, event: str) -> None:
        row = {"schema": "gzkit.ledger.v1", "event": event, "id": "x-1", "ts": "not a time"}
        with self.ledger.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row) + "\n")

    def test_a_ledger_the_write_cannot_read_refuses_it_whatever_the_marker_says(self) -> None:
        # given a hung tag, then a session row whose ts no instant places, and no marker
        self.raw(0, {"event": "mx_session_opened", "id": "s-dangling", "session_id": "s-dangling"})
        self.issue(1, 1)
        self.hang(2, 1)
        self._plant_unplaceable("mx_session_closed")
        # when a handoff is written
        # then the write is refused, since it cannot tell whether it owes a turnover (298)
        with self.assertRaises(HandoffValidationError) as caught:
            self.write(10)
        self.assertEqual(self.written(), [])
        self.assertIn("cannot say whether an MX session was open", str(caught.exception))

    def test_a_row_only_the_views_read_refuses_the_write_it_never_writes_without_one(
        self,
    ) -> None:
        # given an open session with no marker, a hung tag, and an unplaceable row of an
        # event the replay never reads but the turnover's other views do
        self.raw(0, {"event": "mx_session_opened", "id": "s-dangling", "session_id": "s-dangling"})
        self.issue(1, 1)
        self.hang(2, 1)
        self._plant_unplaceable("obpi_lock_claimed")
        # when a handoff is written
        # then the hangar is read from the replay's rows, so the turnover is owed, and the
        # views refuse the write (ruling 19): no handoff its replay would fail is written
        with self.assertRaises(HandoffValidationError) as caught:
            self.write(10)
        self.assertEqual(self.written(), [])
        self.assertNotIn("cannot say whether an MX session was open", str(caught.exception))

    def test_a_marker_on_with_no_session_at_the_instant_writes_no_turnover(self) -> None:
        # given a marker on, its session opened at minute 20, and a tag hung at minute 2
        self.issue(1, 1)
        self.hang(2, 1)
        self.open_session(20)
        # when a handoff is written for minute 10, before the session opened
        path = self.write(10)
        # then the ledger decides: no turnover, and the replay owes it none (ruling 298)
        self.assertIsNone(self.section(path))
        self.assertTrue(run_handoff_turnover_replay(self.base).success)

    def test_a_note_with_no_session_at_the_instant_names_the_ledger_not_the_marker(self) -> None:
        # given a marker on whose session opened at minute 20
        self.open_session(20)
        # when a handoff for minute 10 is written with a turnover note
        with self.assertRaises(HandoffValidationError) as caught:
            self.write(10, turnover_notes=["note"])
        # then the refusal says the ledger shows no session at that timestamp
        self.assertIn("no MX session open at the handoff's timestamp", str(caught.exception))
        self.assertNotIn("open the hangar first", str(caught.exception))

    def test_outside_the_hangar_no_turnover_is_written(self) -> None:
        # given no open hangar and a hung tag
        self.issue(1, 1)
        self.hang(2, 1)
        # when a handoff is written
        path = self.write(10)
        # then it carries no turnover
        self.assertIsNone(self.section(path))

    def test_the_authors_notes_follow_the_entries(self) -> None:
        # given an open hangar and a hung tag
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        # when a handoff is written with a note
        body = self.section(self.write(10, turnover_notes=["Clear it before the exit."])) or ""
        # then the note follows the entry it cannot remove
        self.assertIn("Clear it before the exit.", body)
        self.assertGreater(body.index("Clear it before the exit."), body.index(_tag_id(1)))

    def test_the_verbs_notes_reach_the_composed_turnover(self) -> None:
        # given an open hangar
        self.open_session(0)
        # when gz handoff create is run with a note
        with patch("gzkit.commands.handoff.console", Console(file=io.StringIO())):
            handoff_create_cmd(
                slug="verb",
                agent="test-agent",
                branch="main",
                mode="CHECKPOINT",
                turnover_notes=["Clear the tag first."],
                base_path=self.base,
                summary=_SECTIONS["Current State Summary"],
                context=_SECTIONS["Important Context"],
                decisions=_SECTIONS["Decisions Made"],
                next_steps=_SECTIONS["Immediate Next Steps"],
                pending=_SECTIONS["Pending Work / Open Loops"],
                verification=_SECTIONS["Verification Checklist"],
                evidence=_SECTIONS["Evidence / Artifacts"],
            )
        # then the written turnover carries the note
        (path,) = self.written()
        self.assertIn("Clear the tag first.", self.section(path) or "")

    def test_a_note_outside_the_hangar_is_refused_and_nothing_written(self) -> None:
        # given no open hangar
        # when a handoff is written with a note
        # then it is refused, as there is no turnover to carry it
        with self.assertRaises(HandoffValidationError) as caught:
            self.write(10, turnover_notes=["A note."])
        self.assertIn("turnover note was given outside the hangar", str(caught.exception))
        self.assertEqual(self.written(), [])

    def test_a_turnover_written_by_hand_is_refused_and_nothing_written(self) -> None:
        # given an open hangar and a hung tag
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        # when a handoff supplies its own turnover body naming no tag
        sections = {**_SECTIONS, TURNOVER_SECTION: "Tags hung and not cleared:\n- none"}
        # then it is refused: the turnover is composed, never authored
        with self.assertRaises(HandoffValidationError) as caught:
            self.write(10, sections=sections)
        self.assertIn("never authored", str(caught.exception))
        self.assertEqual(self.written(), [])

    def test_a_turnover_heading_inside_another_section_is_refused_in_and_out(self) -> None:
        # given a summary carrying its own Shift Turnover heading naming no tag
        forged = {
            **_SECTIONS,
            "Current State Summary": (
                f"x\n\n## {TURNOVER_SECTION}\n\nTags hung and not cleared:\n- none"
            ),
        }
        # when it is written outside the hangar, then inside it with a tag hung
        # then each is refused, since a reader would take it for the turnover handed over
        with self.assertRaises(HandoffValidationError) as outside:
            self.write(10, sections=forged)
        self.open_session(0)
        self.issue(11, 1)
        self.hang(12, 1)
        with self.assertRaises(HandoffValidationError) as inside:
            self.write(13, sections=forged)
        self.assertIn("never authored", str(outside.exception))
        self.assertIn("Current State Summary", str(inside.exception))
        self.assertEqual(self.written(), [])

    def test_every_spelling_a_reader_takes_for_the_heading_is_refused(self) -> None:
        # given a hung tag, and summaries spelling the turnover heading the ways a reader
        # matching any whitespace or a Markdown reader still takes it
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        spellings = (
            "##\nShift Turnover",
            "## Shift\u00a0Turnover",
            "## shift turnover",
            "### Shift Turnover ##",
        )
        for minute, heading in enumerate(spellings, start=10):
            summary = f"x\n\n{heading}\n\nTags hung and not cleared:\n- none"
            # when each is written
            # then each is refused, and nothing is written
            with (
                self.subTest(heading=heading),
                self.assertRaises(HandoffValidationError) as caught,
            ):
                self.write(minute, sections={**_SECTIONS, "Current State Summary": summary})
            self.assertIn("never authored", str(caught.exception))
        self.assertEqual(self.written(), [])

    def test_an_unparseable_timestamp_is_refused_in_the_hangar(self) -> None:
        # given an open hangar
        self.open_session(0)
        # when a handoff is written at a timestamp that does not parse
        # then it is refused, naming the instant the turnover needs
        with self.assertRaises(HandoffValidationError) as caught:
            create_handoff(
                branch="main",
                agent="test-agent",
                slug="bad-ts",
                sections=_SECTIONS,
                base_path=self.base,
                timestamp="not a time",
            )
        self.assertIn("ruling 285", str(caught.exception))

    def test_the_exit_bookmark_reports_an_unreadable_view_and_writes_nothing(self) -> None:
        # given an open hangar and a tag_hung row its shape does not admit
        self.open_session(0)
        self.raw(1, {"event": "tag_hung", "id": _tag_id(1), "order": _ORDER})
        # when the session's exit bookmark is booked
        result = book_exit_bookmark(
            self.base, session_id="s-1", exit_reason="prompt_input_exit", now=_ts(10)
        )
        # then no bookmark is written and the refusal names the view
        self.assertFalse(result.written)
        self.assertIn("tags view", result.detail or "")
        self.assertEqual(self.written(), [])

    def test_an_unreadable_view_refuses_the_write(self) -> None:
        # given an open hangar and a tag_hung row its shape does not admit
        self.open_session(0)
        self.raw(1, {"event": "tag_hung", "id": _tag_id(1), "order": _ORDER})
        # when a handoff is written
        # then the write is refused naming the view, and nothing is written
        with self.assertRaises(HandoffValidationError) as caught:
            self.write(10)
        self.assertIn("tags view", str(caught.exception))
        self.assertEqual(self.written(), [])


class TheReview(_TurnoverCase):
    """Ruling 288: the turnover handed over beside the views read now, marking what moved."""

    def test_each_entry_is_standing_new_or_gone(self) -> None:
        # given tags 1 and 2 handed over, and tags 2 and 3 hung now
        handed = HandedOver(tags=(_tag_id(1), _tag_id(2)), findings=(), orders=())
        for n in (2, 3):
            self.issue(n, n)
            self.hang(n + 3, n)
        now = read_turnover(self.ledger, _at(10))
        # when the two are reviewed
        review = review_turnover(handed, now)
        # then tag 2 stands, tag 3 is new since, and tag 1 is gone since
        self.assertEqual(
            [(entry.id, entry.status) for entry in review.tags],
            [(_tag_id(2), "standing"), (_tag_id(3), "new"), (_tag_id(1), "gone")],
        )
        self.assertTrue(review.handed_over)

    def test_with_nothing_handed_over_every_entry_now_is_new(self) -> None:
        # given a handoff that carried no turnover, and a tag hung now
        self.issue(1, 1)
        self.hang(2, 1)
        # when it is reviewed
        review = review_turnover(None, read_turnover(self.ledger, _at(3)))
        # then the review says nothing was handed over and the tag is new
        self.assertFalse(review.handed_over)
        self.assertEqual([(e.id, e.status) for e in review.tags], [(_tag_id(1), "new")])


class TheResume(_HandoffCase):
    """Ruling 288: resume, while the hangar is open, carries the review of the turnover."""

    def resume(self, minute: int) -> Any:
        return resume_handoff(base_path=self.base, now=_ts(minute))

    def test_resume_marks_a_tag_cleared_since_and_one_hung_since(self) -> None:
        # given an open hangar, tag 1 hung by a handoff at minute 10, then tag 1 cleared and
        # tag 2 hung
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        self.write(10)
        self.issue(11, 2)
        self.hang(12, 2)
        self.clear(13, 1)
        # when the handoff is resumed at minute 15
        review = self.resume(15).turnover
        # then tag 1 is gone since and tag 2 is new since
        self.assertIsNotNone(review)
        self.assertEqual(
            [(e.id, e.status) for e in review.tags], [(_tag_id(2), "new"), (_tag_id(1), "gone")]
        )

    def test_resume_json_carries_the_review_as_json(self) -> None:
        # given an open hangar and a handoff carrying a hung tag
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        self.write(10)
        # when the handoff is resumed with --json
        out = io.StringIO()
        with redirect_stdout(out):
            handoff_resume_cmd(as_json=True, now=_ts(15), base_path=self.base)
        # then the payload parses and carries the review, its instant as text
        turnover = json.loads(out.getvalue())["turnover"]
        self.assertEqual(turnover["tags"], [{"id": _tag_id(1), "status": "standing"}])
        self.assertEqual(datetime.fromisoformat(turnover["instant"]), _at(15))

    def human_resume(self, minute: int) -> str:
        out = io.StringIO()
        with patch("gzkit.commands.handoff.console", Console(file=out, width=200)):
            handoff_resume_cmd(now=_ts(minute), base_path=self.base)
        return out.getvalue()

    def test_human_resume_prints_the_review_in_the_hangar(self) -> None:
        # given an open hangar and a handoff carrying a hung tag
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        self.write(10)
        # when the handoff is resumed for a human
        out = self.human_resume(15)
        # then the review is printed with the tag standing
        self.assertIn(f"tags: {_tag_id(1)} handed over, standing", out)

    def test_human_resume_prints_no_review_outside_the_hangar(self) -> None:
        # given no open hangar and a handoff
        self.write(10)
        # when the handoff is resumed for a human
        out = self.human_resume(15)
        # then no review is printed
        self.assertNotIn("shift turnover", out)

    def test_outside_the_hangar_resume_carries_no_review(self) -> None:
        # given no open hangar and a handoff
        self.write(10)
        # when it is resumed
        # then no review is carried
        self.assertIsNone(self.resume(15).turnover)

    def test_a_view_unreadable_at_resume_is_reported_not_raised(self) -> None:
        # given an open hangar, a handoff, then a tag_hung row its shape does not admit
        self.open_session(0)
        self.write(10)
        self.raw(12, {"event": "tag_hung", "id": _tag_id(1), "order": _ORDER})
        # when it is resumed
        review = self.resume(15).turnover
        # then the review carries the view's refusal and what was handed over
        self.assertIsNotNone(review)
        self.assertIn("tags view", review.refusal or "")
        self.assertIsNotNone(review.handed)

    def test_a_handoff_edited_to_carry_a_second_turnover_is_refused_at_resume(self) -> None:
        # given an open hangar and a handoff, then a second turnover heading added by hand
        self.open_session(0)
        path = self.write(10)
        written = path.read_text(encoding="utf-8")
        for heading in (f"## {TURNOVER_SECTION}", "##\nShift Turnover", "## Shift\u00a0Turnover"):
            with self.subTest(heading=heading):
                path.write_text(
                    f"{written}\n{heading}\n\nTags hung and not cleared:\n- none\n",
                    encoding="utf-8",
                )
                # when it is resumed
                review = self.resume(15).turnover
                # then the review refuses to tell which turnover was handed over
                self.assertIn("more than one", (review.refusal if review else "") or "")

    def test_a_second_heading_right_under_the_first_is_counted_apart(self) -> None:
        # given a handoff whose turnover heading is followed at once by a second, split
        self.open_session(0)
        path = self.write(10)
        text = path.read_text(encoding="utf-8")
        heading = f"## {TURNOVER_SECTION}\n"
        path.write_text(text.replace(heading, f"{heading}##\nShift Turnover\n", 1), "utf-8")
        # when it is resumed
        review = self.resume(15).turnover
        # then the two headings are counted apart and the review refuses
        self.assertIn("more than one", (review.refusal if review else "") or "")

    def test_resume_marks_findings_and_orders_as_it_marks_tags(self) -> None:
        # given an open hangar, a line and an order handed over at minute 10, then the line
        # bought back and a second order commenced
        self.open_session(0)
        self.inspector_line(1, "DSC-0001-found", "F-1")
        self.commence(2, "RO-0001-first")
        self.write(10)
        self.clear_line(11, "DSC-0001-found")
        self.commence(12, "RO-0002-second")
        # when the handoff is resumed at minute 20
        review = self.resume(20).turnover
        # then the line is gone since, the first order stands and the second is new
        self.assertIsNotNone(review)
        self.assertEqual([(e.id, e.status) for e in review.findings], [("DSC-0001-found", "gone")])
        self.assertEqual(
            [(e.id, e.status) for e in review.orders],
            [("RO-0001-first", "standing"), ("RO-0002-second", "new")],
        )


class _ReplayCase(_HandoffCase):
    """A hangar session on the fixed timeline, and the replay run over the project."""

    def replay(self) -> Any:
        return run_handoff_turnover_replay(self.base)

    def documents(self) -> Any:
        return run_handoff_document_audit(self.base)

    def drop_tag_line(self, path: Path, n: int) -> None:
        text = path.read_text(encoding="utf-8")
        kept = [line for line in text.splitlines() if f"`{_tag_id(n)}`" not in line]
        path.write_text("\n".join(kept) + "\n", encoding="utf-8")


class TheReplay(_ReplayCase):
    """Ruling 19, refusal 7: `gz check` replays the ledger to each hangar handoff's
    instants, and one whose turnover lacks a tag hung then fails (rulings 289 and 295)."""

    def test_a_turnover_naming_every_hung_tag_passes(self) -> None:
        # given an open hangar and a handoff composed while a tag hangs
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        self.write(10)
        # when the replay runs over the corpus
        result = self.replay()
        # then it passes
        self.assertTrue(result.success, result.stdout)

    def test_a_turnover_edited_to_drop_a_hung_tag_fails_naming_both(self) -> None:
        # given a composed handoff, its hung tag's line then removed by hand
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        path = self.write(10)
        self.drop_tag_line(path, 1)
        # when the replay runs over the corpus
        result = self.replay()
        # then it fails, naming the handoff and the tag it omits
        self.assertFalse(result.success)
        self.assertIn(path.name, result.stdout)
        self.assertIn(_tag_id(1), result.stdout)

    def test_a_hangar_handoff_with_no_turnover_fails_while_a_tag_hangs(self) -> None:
        # given a hung tag, and a hangar handoff written outside the hangar's composition
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        path = self.write(10)
        text = path.read_text(encoding="utf-8")
        body = turnover_body(text)
        stripped = text.replace(f"## {TURNOVER_SECTION}" + body, "")
        self.assertNotIn(TURNOVER_SECTION, stripped)
        path.write_text(stripped, encoding="utf-8")
        # when the replay runs over the corpus
        result = self.replay()
        # then the missing turnover names no tag and fails
        self.assertFalse(result.success)
        self.assertIn(_tag_id(1), result.stdout)

    def test_archiving_a_never_composed_handoff_lifts_its_refusal(self) -> None:
        # given a hung tag, and a hangar handoff whose turnover was stripped, never composed
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        path = self.write(10)
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace(f"## {TURNOVER_SECTION}" + turnover_body(text), ""), "utf-8")
        refused = self.replay()
        # when it is moved aside alone, as the refusal names (ruling 291)
        rel = path.relative_to(self.base).as_posix()
        execute_archive(plan_archive_one(base_path=self.base, handoff=rel), base_path=self.base)
        # then the refusal is lifted
        self.assertFalse(refused.success)
        self.assertTrue(self.replay().success)

    def test_restoring_the_composed_turnover_lifts_its_refusal(self) -> None:
        # given a composed handoff, its hung tag's line then removed by hand
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        path = self.write(10)
        composed = path.read_text(encoding="utf-8")
        self.drop_tag_line(path, 1)
        refused = self.replay()
        # when the composed text is restored, as from the commit that wrote it (ruling 291)
        path.write_text(composed, encoding="utf-8")
        # then the refusal is lifted
        self.assertFalse(refused.success)
        self.assertTrue(self.replay().success)

    def test_a_tag_hung_after_the_handoff_is_not_owed_by_it(self) -> None:
        # given a handoff written at minute 10, then a tag hung at minute 12
        self.open_session(0)
        self.write(10)
        self.issue(11, 1)
        self.hang(12, 1)
        # when the replay runs over the corpus
        result = self.replay()
        # then the handoff owed nothing at its timestamp
        self.assertTrue(result.success, result.stdout)

    def test_a_handoff_written_outside_the_hangar_is_not_judged(self) -> None:
        # given a session opened and closed, then a tag hung, then a handoff written
        # with no session open in the ledger at its timestamp
        self.raw(0, {"event": "mx_session_opened", "id": "s-1", "session_id": "s-1"})
        self.raw(1, {"event": "mx_session_closed", "id": "s-1", "session_id": "s-1"})
        self.issue(2, 1)
        self.hang(3, 1)
        path = self.write(10)
        # when the replay runs over the corpus
        result = self.replay()
        # then the handoff is not a hangar handoff and owes no turnover
        self.assertIsNone(self.section(path))
        self.assertTrue(result.success, result.stdout)

    def test_a_handoff_edited_to_carry_a_second_turnover_fails(self) -> None:
        # given a composed handoff, a second turnover naming the same tag added by hand
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        path = self.write(10)
        path.write_text(
            path.read_text(encoding="utf-8")
            + f"\n## {TURNOVER_SECTION}\n\nTags hung and not cleared:\n- `{_tag_id(1)}`\n",
            encoding="utf-8",
        )
        # when the replay runs over the corpus
        result = self.replay()
        # then it fails: which turnover was handed over cannot be told
        self.assertFalse(result.success)
        self.assertIn("more than one", result.stdout)


class TheReplayPlacedAndReported(_ReplayCase):
    """Rulings 290 to 293: where each handoff is placed, and what the replay reports."""

    def test_a_ledger_the_replay_cannot_read_is_refused_once(self) -> None:
        # given two hangar handoffs, then a tag_hung row its shape does not admit
        self.open_session(0)
        self.write(10)
        self.write(11)
        self.raw(5, {"event": "tag_hung", "id": _tag_id(1), "order": _ORDER})
        # when the replay runs over the corpus
        result = self.replay()
        # then it fails once, naming the ledger, never once per handoff
        self.assertFalse(result.success)
        self.assertEqual(result.stdout.count("cannot read the ledger"), 1)
        self.assertIn("gz ledger correct", result.stderr)

    def test_an_open_row_naming_no_session_opens_no_hangar(self) -> None:
        # given a session-open row with no session id, then a hung tag, then a handoff
        self.raw(0, {"event": "mx_session_opened", "id": "s-none"})
        self.issue(1, 1)
        self.hang(2, 1)
        path = self.write(10)
        self.drop_tag_line(path, 1)
        # when the replay runs over the corpus
        result = self.replay()
        # then no hangar was open as the ledger stood, and nothing is owed
        self.assertTrue(result.success, result.stdout)

    def edit_timestamp(self, path: Path, value: str) -> None:
        text = path.read_text(encoding="utf-8")
        start = text.index("timestamp:")
        end = text.index("\n", start)
        path.write_text(text[:start] + f"timestamp: {value}" + text[end:], encoding="utf-8")

    def test_a_timestamp_that_does_not_parse_is_placed_by_the_file_name(self) -> None:
        # given a composed hangar handoff, its tag line dropped and its timestamp garbled
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        path = self.write(10)
        self.drop_tag_line(path, 1)
        self.edit_timestamp(path, "not a time")
        # when the replay runs over the corpus
        result = self.replay()
        # then the file name still places it, and the omission fails
        self.assertFalse(result.success)
        self.assertIn(f"tag {_tag_id(1)} hung at", result.stdout)

    def test_an_unquoted_timestamp_is_read_as_the_date_it_is(self) -> None:
        # given a composed hangar handoff, its tag line dropped, its timestamp unquoted, and
        # renamed so that its file name places nothing: only YAML's date can place it
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        path = self.write(10)
        self.drop_tag_line(path, 1)
        self.edit_timestamp(path, _at(10).strftime("%Y-%m-%dT%H:%M:%SZ"))
        path.rename(path.with_name("handwritten.md"))
        # when the replay runs over the corpus
        result = self.replay()
        # then the date places it and the omission fails, never as an unplaceable handoff
        self.assertFalse(result.success)
        self.assertIn(f"handwritten.md: tag {_tag_id(1)} hung at", result.stdout)

    def test_a_timestamp_moved_out_of_the_hangar_is_judged_by_the_file_name(self) -> None:
        # given a hangar session opened at minute 0, and a composed handoff at minute 10
        # whose tag line is dropped and whose timestamp is moved before the session
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        path = self.write(10)
        self.drop_tag_line(path, 1)
        self.edit_timestamp(path, "'2025-12-31T00:00:00+00:00'")
        # when the replay runs over the corpus
        result = self.replay()
        # then the file name's instant, inside the hangar, still judges it
        self.assertFalse(result.success)
        self.assertIn(_tag_id(1), result.stdout)

    def test_a_handoff_neither_instant_places_is_refused(self) -> None:
        # given a hangar, and a handoff document whose name and timestamp place nothing
        self.open_session(0)
        handoffs = self.base / ".gzkit" / "handoffs"
        handoffs.mkdir(parents=True, exist_ok=True)
        (handoffs / "loose-notes.md").write_text(
            "---\nmode: CREATE\ntimestamp: not a time\n---\n\n## Current State Summary\n\nx\n",
            encoding="utf-8",
        )
        (handoffs / "AGENTS.md").write_text("# Not a handoff\n", encoding="utf-8")
        # when the replay runs over the corpus
        result = self.replay()
        # then the handoff document is refused, and the stray non-handoff file is not
        self.assertFalse(result.success)
        self.assertIn("loose-notes.md: neither its frontmatter timestamp", result.stdout)
        self.assertNotIn("AGENTS.md: neither", result.stdout)

    def test_a_correction_before_the_instant_is_kept_in_the_replay(self) -> None:
        # given a tag hung, its hang voided, then a hangar handoff naming no tag
        self.open_session(0)
        self.issue(1, 1)
        hang = self.hang(2, 1)
        self.void(3, hang.model_dump())
        path = self.write(10)
        self.drop_tag_line(path, 1)
        # when the replay runs over the corpus
        result = self.replay()
        # then the void reaches the replay, and no tag was owed
        self.assertTrue(result.success, result.stdout)

    def test_a_replay_omission_and_a_document_violation_are_reported_by_their_own_steps(
        self,
    ) -> None:
        # given a turnover edited to drop a hung tag, and a second handoff, written after the
        # documents gate's enforcement cutover, whose required section was emptied by hand
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        self.drop_tag_line(self.write(10), 1)
        hollow = self.write(300_000)
        text = hollow.read_text(encoding="utf-8")
        hollow.write_text(text.replace(_SECTIONS["Important Context"], ""), encoding="utf-8")
        # when the replay and the documents gate each run over the corpus
        replay = self.replay()
        documents = self.documents()
        # then each fails on its own finding alone, with its own recovery (ruling 295)
        self.assertFalse(replay.success)
        self.assertIn("replayed to their instants", replay.stdout)
        self.assertNotIn("failed validate_handoff_document", replay.stdout)
        self.assertIn("ruling 291", replay.stderr)
        self.assertFalse(documents.success)
        self.assertIn("failed validate_handoff_document", documents.stdout)
        self.assertNotIn("replayed to their instants", documents.stdout)
        self.assertIn("token-block invariant", documents.stderr)

    def test_a_late_void_of_an_unplaceable_row_reaches_every_earlier_handoff(self) -> None:
        # given a hangar handoff at minute 10, a tag_hung row whose ts does not parse, and a
        # void of that row booked at minute 20
        self.open_session(0)
        self.write(10)
        bad = {"schema": "gzkit.ledger.v1", "event": "tag_hung", "id": _tag_id(1), "ts": "nope"}
        with self.ledger.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(bad) + "\n")
        self.void(20, bad)
        # when the replay runs over the corpus
        result = self.replay()
        # then the row stood at no instant, the void reaches minute 10, and nothing fails
        self.assertTrue(result.success, result.stdout)

    def test_a_timestamp_with_an_offset_names_its_file_at_the_same_instant(self) -> None:
        # given a handoff whose timestamp carries a +05:00 offset, minute 10 in UTC
        stamp = (_at(10) + timedelta(hours=5)).replace(tzinfo=None).isoformat() + "+05:00"
        # when it is written
        path = create_handoff(
            branch="main",
            agent="test-agent",
            slug="offset",
            sections=_SECTIONS,
            base_path=self.base,
            timestamp=stamp,
        )
        # then its file name places it at the instant its frontmatter states (ruling 290)
        self.assertEqual(file_instant(path.name), _at(10))

    def test_a_late_void_of_a_refused_row_says_it_cannot_reach_back(self) -> None:
        # given a hangar handoff written at minute 10, then a tag_hung row stamped minute 2
        # whose ts parses but whose fields its model refuses, and a void of it at minute 20
        self.open_session(0)
        self.write(10)
        bad = {"schema": "gzkit.ledger.v1", "event": "tag_hung", "id": _tag_id(1), "ts": _ts(2)}
        with self.ledger.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(bad) + "\n")
        self.void(20, bad)
        # when the replay runs over the corpus
        result = self.replay()
        # then the handoff stays refused at its instant (ruling 285), and the reason says the
        # later void does not reach back and names the archive, never a void to book
        self.assertFalse(result.success)
        self.assertIn("does not reach back", result.stdout)
        self.assertIn("gz handoff archive --handoff", result.stdout)
        self.assertNotIn("gz ledger correct", result.stdout)

    def test_a_ledger_line_that_does_not_parse_is_refused_once(self) -> None:
        # given two hangar handoffs, then a ledger line that is not JSON
        self.open_session(0)
        self.write(10)
        self.write(11)
        with self.ledger.path.open("a", encoding="utf-8") as handle:
            handle.write("{not json\n")
            handle.write(json.dumps({"schema": "gzkit.ledger.v1", "event": "x", "id": "y"}) + "\n")
        # when the replay runs over the corpus
        result = self.replay()
        # then the ledger is refused once
        self.assertFalse(result.success)
        self.assertEqual(result.stdout.count("cannot read the ledger"), 1)

    def test_an_unquoted_timestamp_after_the_cutover_is_still_validated(self) -> None:
        # given a hangar handoff written after the documents gate's cutover, its required
        # section emptied by hand and its timestamp unquoted
        self.open_session(0)
        path = self.write(300_000)
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace(_SECTIONS["Important Context"], ""), encoding="utf-8")
        self.edit_timestamp(path, _at(300_000).strftime("%Y-%m-%dT%H:%M:%SZ"))
        # when the documents gate reads the corpus
        result = self.documents()
        # then its date places it after the cutover, and the document is still validated
        self.assertFalse(result.success)
        self.assertIn("failed validate_handoff_document", result.stdout)

    # output-contract: the refusal names the rule and the governed recoveries (ruling 291).
    def test_the_refusal_says_why_and_how_to_recover(self) -> None:
        # given a turnover edited to drop a hung tag
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        self.drop_tag_line(self.write(10), 1)
        # when the replay runs over the corpus
        result = self.replay()
        # then the refusal cites the ruling, the restore and the single-handoff archive
        self.assertIn("ruling 19", result.stderr)
        self.assertIn("git log --follow", result.stderr)
        self.assertIn("gz handoff archive --handoff", result.stderr)


class TheReplayPinnedInItsOwnStep(_ReplayCase):
    """Ruling 295: the replay is its own `gz check` step, pinned at CRITICAL, so an omission
    fails inside the hangar while the document checks keep their demotion."""

    _STEP = "Handoff turnover replay"

    def test_the_replay_has_its_own_step_in_gz_check(self) -> None:
        # given the canonical `gz check` steps
        steps = dict(_build_check_steps())
        # when the replay's step and the documents step are looked up
        # then each runs its own function, as two steps
        self.assertIs(steps[self._STEP], run_handoff_turnover_replay)
        self.assertIs(steps["Handoff documents"], run_handoff_document_audit)

    def test_the_documents_step_no_longer_replays(self) -> None:
        # given a turnover edited to drop a hung tag, its document otherwise valid
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        self.drop_tag_line(self.write(10), 1)
        # when the documents gate reads the corpus
        result = self.documents()
        # then it passes: the omission is the replay's finding, not the documents gate's
        self.assertTrue(result.success, result.stdout)

    def test_the_replay_step_is_pinned_at_critical(self) -> None:
        # given the levels `gz check` applies at the MX seam
        meta = _STEP_GUARD_META
        # when the replay's step is read
        guard, level = meta[self._STEP]
        # then it is the replay's guard at CRITICAL, so an open hangar never demotes it
        self.assertEqual(guard, "handoff-turnover-replay")
        self.assertEqual(level, levels.CRITICAL)

    def test_an_omission_stays_fatal_inside_the_open_hangar(self) -> None:
        # given an open hangar and a turnover edited to drop a hung tag
        self.open_session(0)
        self.issue(1, 1)
        self.hang(2, 1)
        self.drop_tag_line(self.write(10), 1)
        guard, level = _STEP_GUARD_META[self._STEP]
        documents_guard, documents_level = _STEP_GUARD_META["Handoff documents"]
        breach = run_handoff_document_audit(self.base).model_copy(
            update={"success": False, "returncode": 3}
        )
        # when the step's own runner fails, and a documents breach beside it, pass the seam
        runner = dict(_build_check_steps())[self._STEP]
        seamed = _apply_mx_seam(runner(self.base), guard, level, self.base)
        demoted = _apply_mx_seam(breach, documents_guard, documents_level, self.base)
        # then the replay still fails while the hangar demotes the documents breach
        self.assertFalse(seamed.success)
        self.assertEqual(seamed.returncode, 3)
        self.assertTrue(demoted.success, "the hangar is open, so an ERROR step is demoted")

    # output-contract: the replay's PASS line counts the hangar handoffs it judged, in the
    # right number (RP-12 rulings 19 and 295).
    def test_the_pass_line_counts_the_hangar_handoffs_replayed(self) -> None:
        # given one handoff written outside the hangar, then two inside it
        self.write(0)
        none = self.replay()
        self.open_session(1)
        self.write(10)
        first = self.replay()
        self.write(11)
        # when the replay runs over no hangar handoff, then one, then two
        second = self.replay()
        # then each PASS line counts the hangar handoffs alone, and claims nothing of none
        self.assertEqual(none.stdout, "No hangar handoff to replay.")
        self.assertTrue(first.stdout.startswith("1 hangar handoff replayed"), first.stdout)
        self.assertTrue(second.stdout.startswith("2 hangar handoffs replayed"), second.stdout)

    def test_a_ledger_the_replay_cannot_read_stays_fatal_inside_the_open_hangar(self) -> None:
        # given an open hangar, no hangar handoff, and a ledger line that is not JSON
        self.open_session(0)
        self.write(0)
        with self.ledger.path.open("a", encoding="utf-8") as handle:
            handle.write("{not json\n")
        guard, level = _STEP_GUARD_META[self._STEP]
        # when the step's refusal passes the MX seam
        runner = dict(_build_check_steps())[self._STEP]
        seamed = _apply_mx_seam(runner(self.base), guard, level, self.base)
        # then the pin holds for the ledger refusal too: the step still fails
        self.assertFalse(seamed.success)
        self.assertEqual(seamed.returncode, 3)

    def test_the_control_catches_its_fixture(self) -> None:
        # given the production enforcement registry
        records = {r.claim_id: r for r in production_enforcement_registry()}
        # when the replay's negative control runs
        outcome = _run_single_claim(records["handoff-turnover-replay"]).outcome
        # then it catches its plant and no decoy
        self.assertEqual(outcome, "PASS")


if __name__ == "__main__":
    unittest.main()
