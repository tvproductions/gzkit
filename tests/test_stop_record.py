"""The stop record: RP-12 O5 task 1.

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: a stop is the shared block
extended (ruling 12), carrying one trigger from a closed list of nine, ruling 11's
eight and the operator's decision owed, which is today's block (ruling 206). Its
reach and resolver are read from the trigger, never typed (rulings 11 and 207; the
record's C4). The finder books it (ruling 207): a live performer's stamped call stops
its own order on five triggers, the coordinator's unstamped call books those or the
operator's decision owed on the order or package it names, the tag clear books the
tag discrepancy and nothing else, and a surveillance hold or an inspector's
deficiency is refused until O8 and O6 build their positions. A block booked before
ruling 206 reads as the operator's decision owed. A refusal writes nothing.
"""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal, get_args, override

from gzkit.cli.parser_wp import STOP_TRIGGERS
from gzkit.events import BaselinedReq, StopTrigger, WorkPackageBlockedEvent, stop_trigger
from gzkit.ledger import Ledger
from gzkit.models.catalog import Catalog, Criterion, Order, RepairReq, WorkPackage
from gzkit.order_ledger import OrderMove, record_order_transition
from gzkit.work_package_ledger import (
    TransitionRequest,
    WorkPackageLedgerError,
    record_work_package_transition,
)
from gzkit.work_package_run import (
    COORDINATOR_TRIGGERS,
    PERFORMER_TRIGGERS,
    STOP_ROUTES,
    BlockRequest,
    DispatchRequest,
    record_dispatch_void,
    record_work_package_block,
    record_work_package_dispatch,
)

_REPAIR = "WP-01-stamp"
_DELIVERY = "WP-02-deliver"
_ORDER = "ORD-01-import"


def _package(wp_id: str, kind: Literal["delivery", "repair"]) -> WorkPackage:
    return WorkPackage(
        id=wp_id,
        kind=kind,
        outcome=None,
        issues=(1301,),
        lane="lite",
        aliases=(),
        modules=("src/stamp.py",),
        initial_conditions="NA",
        procedure="NA",
        test_and_inspection="NA",
        system_restoration="NA",
        oqe=(),
        alterations=(),
        departures=(),
    )


def _catalog() -> Catalog:
    req = RepairReq(
        id="REQ-1",
        specialization="repair",
        held_on=_REPAIR,
        problem_report=1301,
        statement="The stamp generator imports again.",
        criteria=(Criterion(state_or_input="an import", required_outcome="ok", evidence="t"),),
        kind="BEHAVIOR",
        revision=1,
    )
    return Catalog(
        families=(),
        outcomes=(),
        reqs=(req,),
        work_packages=(_package(_REPAIR, "repair"),),
        orders=(
            Order(id=_ORDER, work_package=_REPAIR, aliases=(), purpose="Fix.", procedure="NA"),
        ),
    )


def _rows(path: Path) -> list[dict[str, object]]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


class _StopCase(unittest.TestCase):
    """The repair package initiated, its order commenced with no isolation, an Implementer
    dispatched on it against the order's frozen REQ."""

    @override
    def setUp(self) -> None:
        self._dir = TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = Path(self._dir.name) / "ledger.jsonl"
        self.ledger = Ledger(self.path)
        self.catalog = _catalog()
        record_work_package_transition(
            self.catalog,
            self.ledger,
            TransitionRequest(
                work_package=_REPAIR, to_state="initiated", evidence="e", operator_text="go"
            ),
        )
        for to_state, fields in (
            ("opened", {"operator_text": "open it"}),
            (
                "frozen",
                {
                    "baseline": (BaselinedReq(req="REQ-1", revision=1),),
                    "risk_note": "The import touches the hook.",
                    "review_receipt": "review-01",
                },
            ),
            ("commenced", {"no_isolation": "The fix isolates no surface."}),
        ):
            move = OrderMove.model_validate(
                {"order": _ORDER, "to_state": to_state, "evidence": "evt-1", **fields}
            )
            record_order_transition(self.catalog, self.ledger, move)
        self.dispatch = self.book("Implementer")

    def book(self, role: str) -> str:
        request = DispatchRequest(
            work_package=_REPAIR,
            role=role,
            model="opus",
            req="REQ-1",
            root=Path(self._dir.name).resolve().as_posix(),
            order=_ORDER,
        )
        return str(record_work_package_dispatch(self.catalog, self.ledger, request).dispatch_id)

    def stop(
        self,
        trigger: str,
        *,
        stamped_id: str | None = None,
        by_tag_clear: bool = False,
        **fields: object,
    ) -> WorkPackageBlockedEvent:
        request = BlockRequest.model_validate(
            {
                "work_package": _REPAIR,
                "reason": "why",
                "next_action": "what is owed",
                "trigger": trigger,
                **fields,
            }
        )
        return record_work_package_block(
            self.catalog,
            self.ledger,
            request,
            refutations={},
            stamped_id=stamped_id,
            by_tag_clear=by_tag_clear,
        )

    def refused(self, trigger: str, **kwargs: object) -> str:
        """Assert the stop is refused and nothing is written.

        Returns:
            The refusal's message.

        """
        before = _rows(self.path)
        with self.assertRaises(WorkPackageLedgerError) as caught:
            self.stop(trigger, **kwargs)  # ty: ignore[invalid-argument-type]
        self.assertEqual(_rows(self.path), before)
        return str(caught.exception)


class TheTriggerListIsClosed(unittest.TestCase):
    """Ruling 206: nine triggers, each with a route, and the verb offers all nine."""

    def test_every_trigger_has_a_reach_and_a_resolver(self) -> None:
        self.assertEqual(set(STOP_ROUTES), set(get_args(StopTrigger)))
        self.assertEqual(len(get_args(StopTrigger)), 9)

    def test_the_verb_offers_the_closed_list(self) -> None:
        self.assertEqual(set(STOP_TRIGGERS), set(get_args(StopTrigger)))

    def test_routes_follow_ruling_11_and_the_records_c4(self) -> None:
        expected = {
            "unclear-procedure": ("order", "coordinator"),
            "rework": ("order", "coordinator"),
            "tag-discrepancy": ("surface", "coordinator"),
            "surveillance-hold": ("surface", "coordinator"),
            "out-of-specification": ("order", "operator"),
            "destructive": ("order", "operator"),
            "scope-change": ("package", "operator"),
            "inspector-deficiency": ("order", "inspector"),
            "operator-decision": ("order", "operator"),
        }
        self.assertEqual(STOP_ROUTES, expected)

    def test_the_coordinator_raises_the_performers_triggers_and_the_operators(self) -> None:
        self.assertEqual(COORDINATOR_TRIGGERS, PERFORMER_TRIGGERS | {"operator-decision"})
        self.assertNotIn("operator-decision", PERFORMER_TRIGGERS)

    def test_a_block_before_ruling_206_reads_as_the_operators_decision(self) -> None:
        self.assertEqual(stop_trigger({"event": "work_package_blocked"}), "operator-decision")
        self.assertEqual(stop_trigger({"trigger": "rework"}), "rework")


class TheCoordinatorBooksAStop(_StopCase):
    """Ruling 207: the coordinator's unstamped call names the order or package."""

    def test_each_trigger_records_its_routed_reach_and_resolver(self) -> None:
        for trigger in sorted(PERFORMER_TRIGGERS):
            with self.subTest(trigger=trigger):
                event = self.stop(trigger, order=_ORDER)
                self.assertEqual(event.trigger, trigger)
                routed = STOP_ROUTES[stop_trigger(event.model_dump())]
                self.assertEqual((event.reach, event.resolver), routed)
                self.assertEqual(event.order, _ORDER)
                self.assertIsNone(event.dispatch_id)
                self.seat_unblock()

    def seat_unblock(self) -> None:
        with self.path.open("a", encoding="utf-8") as stream:
            row = {
                "schema": "gzkit.ledger.v1",
                "event": "work_package_unblocked",
                "id": _ORDER,
                "ts": "2026-11-28T00:00:00+00:00",
                "work_package": _REPAIR,
                "ruling": "go on",
                "operator": "g0",
                "covered": [],
                "order": _ORDER,
            }
            stream.write(json.dumps(row) + "\n")
        self.ledger = Ledger(self.path)

    def test_the_operators_decision_on_an_order_holds_the_order(self) -> None:
        event = self.stop("operator-decision", order=_ORDER)
        self.assertEqual((event.reach, event.resolver), ("order", "operator"))

    def test_a_stop_other_than_the_operators_decision_names_its_order(self) -> None:
        self.assertIn("--order", self.refused("unclear-procedure"))

    def test_an_unstamped_call_naming_a_dispatch_is_refused(self) -> None:
        message = self.refused("rework", order=_ORDER, dispatch=self.dispatch)
        self.assertIn("not stamped", message)

    def test_the_operators_decision_on_a_delivery_package_holds_the_package(self) -> None:
        catalog = self.catalog.model_copy(
            update={"work_packages": (*self.catalog.work_packages, _package(_DELIVERY, "delivery"))}
        )
        record_work_package_transition(
            catalog,
            self.ledger,
            TransitionRequest(
                work_package=_DELIVERY, to_state="initiated", evidence="e", operator_text="go"
            ),
        )
        request = BlockRequest(
            work_package=_DELIVERY, reason="r", next_action="n", trigger="operator-decision"
        )
        event = record_work_package_block(catalog, self.ledger, request, refutations={})
        self.assertEqual((event.reach, event.resolver), ("package", "operator"))
        self.assertIsNone(event.order)


class TheUnbuiltPositionsAndTheClear(_StopCase):
    """Ruling 207: O8's and O6's triggers refused; the tag discrepancy is the clear's."""

    def test_a_surveillance_hold_waits_on_o8(self) -> None:
        self.assertIn("O8", self.refused("surveillance-hold", order=_ORDER))

    def test_an_inspectors_deficiency_waits_on_o6(self) -> None:
        self.assertIn("O6", self.refused("inspector-deficiency", order=_ORDER))

    def test_a_performer_cannot_book_the_unbuilt_triggers_either(self) -> None:
        for trigger in ("surveillance-hold", "inspector-deficiency"):
            with self.subTest(trigger=trigger):
                self.refused(trigger, stamped_id=self.dispatch, dispatch=self.dispatch)

    def test_the_verb_cannot_book_a_tag_discrepancy(self) -> None:
        message = self.refused("tag-discrepancy", order=_ORDER, surface="check:module-size")
        self.assertIn("tag clear", message)

    def test_the_clear_books_a_tag_discrepancy_holding_its_surface(self) -> None:
        event = self.stop(
            "tag-discrepancy", by_tag_clear=True, order=_ORDER, surface="check:module-size"
        )
        self.assertEqual((event.reach, event.resolver), ("surface", "coordinator"))
        self.assertEqual(event.surface, "check:module-size")
        self.assertEqual(event.order, _ORDER)

    def test_the_clear_books_no_other_trigger(self) -> None:
        self.refused("operator-decision", by_tag_clear=True, order=_ORDER)

    def test_the_clears_stop_names_its_surface(self) -> None:
        self.refused("tag-discrepancy", by_tag_clear=True, order=_ORDER)


class APerformerStopsItsOwnOrder(_StopCase):
    """Ruling 207: a live performer's stamped call, its order read from its dispatch."""

    def test_the_stop_lands_on_the_dispatchs_order_and_names_the_dispatch(self) -> None:
        event = self.stop("rework", stamped_id=self.dispatch, dispatch=self.dispatch)
        self.assertEqual(event.order, _ORDER)
        self.assertEqual(event.dispatch_id, self.dispatch)
        self.assertEqual((event.reach, event.resolver), ("order", "coordinator"))

    def test_a_scope_change_holds_the_package(self) -> None:
        event = self.stop("scope-change", stamped_id=self.dispatch, dispatch=self.dispatch)
        self.assertEqual((event.reach, event.resolver), ("package", "operator"))

    def test_the_operators_decision_is_not_a_performers_trigger(self) -> None:
        self.refused("operator-decision", stamped_id=self.dispatch, dispatch=self.dispatch)

    def test_a_typed_order_is_refused(self) -> None:
        message = self.refused(
            "rework", stamped_id=self.dispatch, dispatch=self.dispatch, order=_ORDER
        )
        self.assertIn("never typed", message)

    def test_a_dispatch_other_than_the_stamp_is_refused(self) -> None:
        self.refused("rework", stamped_id=self.dispatch, dispatch="D-0000000000000000")
        self.refused("rework", stamped_id=self.dispatch)

    def test_a_voided_dispatch_is_refused(self) -> None:
        record_dispatch_void(self.ledger, _REPAIR, self.dispatch, "killed by TaskStop")
        self.refused("rework", stamped_id=self.dispatch, dispatch=self.dispatch)

    def test_a_reviewer_does_not_stop_the_work(self) -> None:
        reviewer = self.book("SpecReviewer")
        self.refused("rework", stamped_id=reviewer, dispatch=reviewer)


if __name__ == "__main__":
    unittest.main()
