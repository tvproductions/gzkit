"""The shift turnover's three views, read as the ledger stood at an instant (RP-12 O7 task 1).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: ruling 19 has `gz handoff
create` compose § Shift turnover from three views and the `handoff-documents` gate
replay the ledger to each handoff's timestamp. The views are the tags hung and not
cleared with their holder (ruling 4), the findings awaiting buy-back, the open
inspector's lines alone (ruling 284), and the orders from commencement to close with
the stops holding each (ruling 283). An instant reads the ledger as it stood then: its
rows to that instant, netted only by the corrections booked by then (ruling 285). A
view that cannot be read refuses; it never reads as empty.
"""

import json
import unittest
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override

from gzkit.events import DiscrepancyClearedEvent, DiscrepancyRecordedEvent, OrderTransitionedEvent
from gzkit.ledger import Ledger, LedgerEvent, ledger_row
from gzkit.ledger_corrections import CORRECTION_EVENT
from gzkit.mx.turnover import TurnoverError, ledger_at, read_turnover
from tests.test_tag_rows import seat_clear, seat_hang, seat_issue

_PACKAGE = "WP-01-stamp"
_ORDER = "ORD-01-import"
_REVIEW = "a" * 64


def _tag_id(n: int) -> str:
    return f"TAG-{n:02d}-stamp"


class _TurnoverCase(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self._dir = TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.ledger = Ledger(Path(self._dir.name) / "ledger.jsonl")

    def now(self) -> datetime:
        return datetime.now(UTC)

    def move(self, order: str, to_state: str) -> None:
        event = OrderTransitionedEvent.model_validate(
            {
                "event": "order_transitioned",
                "id": order,
                "order": order,
                "work_package": _PACKAGE,
                "to_state": to_state,
                "evidence": "evt",
            }
        )
        self.ledger.append(ledger_row(event))

    def line(self, discrepancy_id: str, source: str, **fields: object) -> None:
        event = DiscrepancyRecordedEvent.model_validate(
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
            }
        )
        self.ledger.append(ledger_row(event))

    def clear_line(self, discrepancy_id: str) -> None:
        event = DiscrepancyClearedEvent.model_validate(
            {
                "event": "discrepancy_cleared",
                "id": discrepancy_id,
                "discrepancy_id": discrepancy_id,
                "order": _ORDER,
                "work_package": _PACKAGE,
                "entry_id": "ENT-01-rework",
                "mx_session_id": "mx-1",
            }
        )
        self.ledger.append(ledger_row(event))

    def block(self, order: str) -> None:
        # A block before ruling 206 reads as the operator's decision owed, held on its order.
        row = {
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
        }
        self.ledger.append(LedgerEvent.model_validate(row))

    def void(self, row: LedgerEvent) -> None:
        self.ledger.append(
            LedgerEvent.model_validate(
                {
                    "event": CORRECTION_EVENT,
                    "id": row.id,
                    "subject_event": row.event,
                    "subject_id": row.id,
                    "subject_ts": row.ts,
                    "disposition": "void",
                    "cause": "agent-error",
                    "attestor": "g0",
                    "reason": "booked in error",
                }
            )
        )


class TheTagsView(_TurnoverCase):
    """Ruling 4: the tags hung and not cleared, each with its holder, the MX session."""

    def test_an_empty_ledger_turns_over_nothing(self) -> None:
        # given a ledger with no row
        # when the turnover is read now
        turnover = read_turnover(self.ledger, self.now())
        # then every view is empty
        self.assertEqual((turnover.tags, turnover.findings, turnover.orders), ((), (), ()))

    def test_only_a_hung_tag_not_cleared_is_turned_over_with_its_holder(self) -> None:
        # given one tag issued only, one hung, and one hung and cleared
        for n in (1, 2, 3):
            seat_issue(self.ledger, n)
        seat_hang(self.ledger, 2)
        seat_hang(self.ledger, 3)
        seat_clear(self.ledger, 3)
        # when the turnover is read now
        tags = read_turnover(self.ledger, self.now()).tags
        # then the hung tag alone is turned over, held by the MX session that hung it
        self.assertEqual([tag.tag_id for tag in tags], [_tag_id(2)])
        self.assertEqual((tags[0].order, tags[0].holder), (_ORDER, "mx-1"))

    def test_a_tag_cleared_after_the_instant_still_hangs_at_it(self) -> None:
        # given a tag hung, an instant, then its clear
        seat_issue(self.ledger, 1)
        seat_hang(self.ledger, 1)
        instant = self.now()
        seat_clear(self.ledger, 1)
        # when the turnover is read at the instant and now
        at_instant = read_turnover(self.ledger, instant).tags
        now = read_turnover(self.ledger, self.now()).tags
        # then the tag hangs at the instant and not now
        self.assertEqual([tag.tag_id for tag in at_instant], [_tag_id(1)])
        self.assertEqual(now, ())

    def test_a_tag_hung_after_the_instant_is_not_turned_over_at_it(self) -> None:
        # given a tag issued, an instant, then its hang
        seat_issue(self.ledger, 1)
        instant = self.now()
        seat_hang(self.ledger, 1)
        # when the turnover is read at the instant
        tags = read_turnover(self.ledger, instant).tags
        # then nothing hung yet
        self.assertEqual(tags, ())


class TheCorrectionsAsTheyStood(_TurnoverCase):
    """Ruling 285: the ledger as it stood at the instant, corrected only by then."""

    def test_a_void_booked_after_the_instant_does_not_reach_back(self) -> None:
        # given a tag hung, an instant, then its hang voided
        seat_issue(self.ledger, 1)
        seat_hang(self.ledger, 1)
        instant = self.now()
        (hang,) = self.ledger.query(event_type="tag_hung")
        self.void(hang)
        # when the turnover is read at the instant and now
        at_instant = read_turnover(self.ledger, instant).tags
        now = read_turnover(self.ledger, self.now()).tags
        # then the hang stood at the instant, and the void removes it only from then on
        self.assertEqual([tag.tag_id for tag in at_instant], [_tag_id(1)])
        self.assertEqual(now, ())

    def test_a_void_booked_before_the_instant_applies_at_it(self) -> None:
        # given a tag hung and its hang voided, then an instant
        seat_issue(self.ledger, 1)
        seat_hang(self.ledger, 1)
        (hang,) = self.ledger.query(event_type="tag_hung")
        self.void(hang)
        instant = self.now()
        # when the turnover is read at the instant
        tags = read_turnover(self.ledger, instant).tags
        # then the voided hang never stood
        self.assertEqual(tags, ())


class TheFindingsView(_TurnoverCase):
    """Ruling 284: the findings awaiting buy-back are the open inspector's lines alone."""

    def test_an_open_inspectors_line_is_turned_over_and_no_other(self) -> None:
        # given an open inspector's line, a cleared one, and an open line from the work
        self.line(
            "DSC-01-found",
            "inspector-rejection",
            point=f"{_ORDER}/final",
            review_id=_REVIEW,
            finding_id="F-1",
            dispatch_id="D-00000000000000aa",
        )
        self.line(
            "DSC-02-bought",
            "inspector-rejection",
            point=f"{_ORDER}/final",
            review_id=_REVIEW,
            finding_id="F-2",
            dispatch_id="D-00000000000000aa",
        )
        self.clear_line("DSC-02-bought")
        self.line("DSC-03-work", "found-in-work", dispatch_id="D-00000000000000bb")
        # when the turnover is read now
        findings = read_turnover(self.ledger, self.now()).findings
        # then the open inspector's line alone, with its order, point and finding
        self.assertEqual([f.discrepancy_id for f in findings], ["DSC-01-found"])
        self.assertEqual(
            (findings[0].order, findings[0].point, findings[0].finding_id),
            (_ORDER, f"{_ORDER}/final", "F-1"),
        )


class TheOrdersView(_TurnoverCase):
    """Ruling 283: every order from commencement to close, with the stops holding it."""

    def test_a_commenced_and_an_accepted_order_are_turned_over_and_no_other(self) -> None:
        # given orders opened, frozen, commenced, accepted and closed
        states = {
            "ORD-01-opened": ["opened"],
            "ORD-02-frozen": ["opened", "frozen"],
            "ORD-03-work": ["opened", "frozen", "commenced"],
            "ORD-04-done": ["opened", "frozen", "commenced", "accepted"],
            "ORD-05-closed": ["opened", "frozen", "commenced", "accepted", "closed"],
        }
        for order, moves in states.items():
            for state in moves:
                self.move(order, state)
        # when the turnover is read now
        orders = read_turnover(self.ledger, self.now()).orders
        # then the commenced and the accepted orders, each with its state
        self.assertEqual(
            [(o.order, o.state) for o in orders],
            [("ORD-03-work", "commenced"), ("ORD-04-done", "accepted")],
        )

    def test_a_stopped_order_carries_the_stop_holding_it(self) -> None:
        # given a commenced order its stop holds, and one no stop holds
        for order in ("ORD-01-held", "ORD-02-free"):
            for state in ("opened", "frozen", "commenced"):
                self.move(order, state)
        self.block("ORD-01-held")
        # when the turnover is read now
        orders = {o.order: o for o in read_turnover(self.ledger, self.now()).orders}
        # then the held order names its stop and the other names none
        self.assertEqual(
            [(stop.order, stop.resolver) for stop in orders["ORD-01-held"].stops],
            [("ORD-01-held", "operator")],
        )
        self.assertEqual(orders["ORD-02-free"].stops, ())

    def test_an_order_commenced_after_the_instant_reads_in_its_earlier_state(self) -> None:
        # given an order frozen, an instant, then commenced
        for state in ("opened", "frozen"):
            self.move(_ORDER, state)
        instant = self.now()
        self.move(_ORDER, "commenced")
        # when the turnover is read at the instant
        orders = read_turnover(self.ledger, instant).orders
        # then the order was not yet commenced
        self.assertEqual(orders, ())


class AViewThatCannotBeRead(_TurnoverCase):
    """Ruling 19: an unreadable view refuses; it never reads as empty."""

    def test_a_malformed_hang_refuses_the_tags_view(self) -> None:
        # given a tag_hung row its event's shape does not admit
        self.ledger.append(
            LedgerEvent.model_validate({"event": "tag_hung", "id": _tag_id(1), "order": _ORDER})
        )
        # when the turnover is read now
        with self.assertRaises(TurnoverError) as caught:
            read_turnover(self.ledger, self.now())
        # then the refusal names the view and the void that recovers the row
        self.assertIn("tags", str(caught.exception))
        self.assertIn("gz ledger correct", str(caught.exception))

    def test_a_malformed_order_move_refuses_the_orders_view(self) -> None:
        # given an order_transitioned row its event's shape does not admit
        self.ledger.append(
            LedgerEvent.model_validate(
                {"event": "order_transitioned", "id": _ORDER, "order": _ORDER}
            )
        )
        # when the turnover is read now
        with self.assertRaises(TurnoverError) as caught:
            read_turnover(self.ledger, self.now())
        # then the refusal names the orders view
        self.assertIn("orders", str(caught.exception))


class TheLedgerAtAnInstant(_TurnoverCase):
    """Ruling 285: a read-only view of the ledger as it stood at an instant."""

    def test_the_view_holds_the_rows_to_the_instant_alone(self) -> None:
        # given one order move, an instant, then a second
        self.move(_ORDER, "opened")
        instant = self.now()
        self.move(_ORDER, "frozen")
        # when the ledger is read at the instant
        rows = ledger_at(self.ledger, instant).query(event_type="order_transitioned")
        # then the first move alone
        self.assertEqual([row.extra["to_state"] for row in rows], ["opened"])

    def test_the_view_refuses_a_write(self) -> None:
        # given the ledger read at an instant
        view = ledger_at(self.ledger, self.now())
        # when a row is appended through the view
        # then it is refused, and the ledger is unchanged
        with self.assertRaises(TurnoverError):
            view.append(LedgerEvent.model_validate({"event": "probe", "id": "x"}))
        self.assertEqual(self.ledger.read_history(), [])

    def test_a_row_whose_ts_does_not_parse_refuses_the_view(self) -> None:
        # given a stored row whose ts cannot be placed before or after any instant
        row = {"schema": "gzkit.ledger.v1", "event": "probe", "id": "x", "ts": "not-a-time"}
        self.ledger.path.write_text(json.dumps(row) + "\n", encoding="utf-8")
        # when the ledger is read at an instant
        # then the view refuses, naming the row and the void that recovers it
        with self.assertRaises(TurnoverError) as caught:
            ledger_at(self.ledger, self.now()).read_all()
        self.assertIn("not-a-time", str(caught.exception))
        self.assertIn("gz ledger correct", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
