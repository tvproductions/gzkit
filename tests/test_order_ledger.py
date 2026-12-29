"""The order's Layer-2 writer: RP-12 O2 task 3, act 1.

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: an order's lifecycle
lives only in the ledger (ruling 44), `opened` booked on the operator's words when
the order is written (ruling 52), then `frozen`, `commenced` and `accepted` one
step at a time; `closed` is Gate 5 at the order, O2 task 4. A freeze carries the
risk note, the reviewer's receipt and a baseline of repair REQs held on the
order's package (rulings 2, 45), each in one live order's baseline at a time
(ruling 53), and approves the package's alterations no earlier freeze approved
(ruling 63). A refusal writes nothing.
"""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override

from gzkit.events import (
    BaselinedReq,
    DeclaredControl,
    DiscrepancyClearedEvent,
    DiscrepancyRecordedEvent,
    OrderTransitionedEvent,
    parse_typed_event,
)
from gzkit.ledger import Ledger, ledger_row
from gzkit.models.catalog import (
    Alteration,
    Catalog,
    CatalogReq,
    Criterion,
    Order,
    RepairReq,
    WorkPackage,
)
from gzkit.mx.discrepancies import DiscrepancyRecord, record_discrepancy
from gzkit.mx.tag_rows import TagOutError
from gzkit.ontology.corpus import project_corpus
from gzkit.order_ledger import (
    OrderLedgerError,
    OrderMove,
    booked_order_ids,
    order_holds,
    order_state,
    order_work_package,
    record_order_transition,
)

if TYPE_CHECKING:
    from collections.abc import Callable

from gzkit.work_package_ledger import (
    TransitionRequest,
    declared_modules,
    footprint_sealed,
    record_work_package_transition,
)
from gzkit.work_package_run import (
    BlockRequest,
    UnblockRequest,
    record_work_package_block,
    record_work_package_unblock,
)
from tests.mx.inspected import sign_final, sign_points
from tests.test_tag_rows import seat_clear, seat_hang, seat_issue


def _package(wp_id: str, kind: str = "repair") -> WorkPackage:
    repair = kind == "repair"
    return WorkPackage(
        id=wp_id,
        kind=kind,  # ty: ignore[invalid-argument-type]
        outcome=None if repair else "OUT-0011-ses1-1",
        issues=(1301,) if wp_id == "RP-0001-stamp" else (1302,) if repair else (),
        lane="lite" if repair else None,
        modules=("src/stamp.py",) if repair else (),
        initial_conditions="NA",
        procedure="NA",
        test_and_inspection="NA",
        system_restoration="NA",
        oqe=(),
        alterations=(),
        departures=(),
    )


def _repair_req(req_id: str, held_on: str) -> RepairReq:
    return RepairReq(
        id=req_id,
        specialization="repair",
        held_on=held_on,
        problem_report=1301 if held_on == "RP-0001-stamp" else 1302,
        statement="The stamp generator imports again.",
        criteria=(Criterion(state_or_input="an import", required_outcome="ok", evidence="t"),),
        kind="BEHAVIOR",
        revision=1,
    )


def _order(order_id: str, package: str = "RP-0001-stamp") -> Order:
    return Order(id=order_id, work_package=package, aliases=(), purpose="Fix.", procedure="NA")


def _catalog() -> Catalog:
    return Catalog(
        families=(),
        outcomes=(),
        reqs=(
            _repair_req("REQ-0001-stamp", "RP-0001-stamp"),
            _repair_req("REQ-0002-import", "RP-0001-stamp"),
            _repair_req("REQ-0003-other", "RP-0003-other"),
        ),
        work_packages=(_package("RP-0001-stamp"), _package("RP-0003-other")),
        orders=(
            _order("RO-0001-import"),
            _order("RO-0002-matcher"),
            _order("RO-0003-other", "RP-0003-other"),
        ),
    )


def _raised(act: Callable[[], object]) -> Exception | None:
    """Run *act* and return what it raised, so a crash fails an assertion rather than erroring."""
    try:
        act()
    except Exception as exc:  # a crash in place of the behaviour must fail, not error
        return exc
    return None


def _rows(path: Path) -> list[dict[str, object]]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


_FREEZE = {
    "baseline": (BaselinedReq(req="REQ-0001-stamp", revision=1),),
    "risk_note": "The import touches the hook.",
    "review_receipt": "review-01",
}
_CLOSE: dict[str, object] = {
    "decision": "proceed",
    "attestor": "g0",
    "attestation_text": "the import holds",
    "residual_risk": "none",
}
_PAYLOADS: dict[str, dict[str, object]] = {
    "opened": {"operator_text": "open the import order"},
    "frozen": _FREEZE,
    "commenced": {"no_isolation": "The repair isolates nothing."},
    "accepted": {"acceptance_ready": True},
}


class _OrderCase(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self._dir = TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = Path(self._dir.name) / "ledger.jsonl"
        self.ledger = Ledger(self.path)
        self.catalog = _catalog()
        for package in ("RP-0001-stamp", "RP-0003-other"):
            self.initiate(package)

    def initiate(self, package: str) -> None:
        request = TransitionRequest(
            work_package=package, to_state="initiated", evidence="e", operator_text="go"
        )
        record_work_package_transition(self.catalog, self.ledger, request)

    def move(self, to_state: str, **fields: object) -> OrderTransitionedEvent:
        order = str(fields.get("order", "RO-0001-import"))
        if to_state == "commenced":
            # Ruling 243: a hung tag's hanging point is inspected before commencement.
            sign_points(self.ledger, order)
        if to_state == "closed":
            # Rulings 271 and 273: Gate 5 but a pause waits on the final inspection.
            sign_final(self.ledger, order)
        request = OrderMove.model_validate(
            {"order": "RO-0001-import", "to_state": to_state, "evidence": "evt-1", **fields}
        )
        event = record_order_transition(self.catalog, self.ledger, request)
        if to_state == "accepted":
            sign_final(self.ledger, order)
        return event

    def walk_to(self, state: str, order: str = "RO-0001-import", **fields: object) -> None:
        states = tuple(_PAYLOADS)
        for step in states[: states.index(state) + 1]:
            extra = fields if step == "frozen" else {}
            self.move(step, order=order, **{**_PAYLOADS[step], **extra})

    def assert_refused(self, to_state: str, **fields: object) -> str:
        if to_state == "commenced":
            sign_points(self.ledger, str(fields.get("order", "RO-0001-import")))
        if to_state == "closed":
            sign_final(self.ledger, str(fields.get("order", "RO-0001-import")))
        before = _rows(self.path)
        raised = _raised(lambda: self.move(to_state, **fields))
        self.assertIsInstance(raised, OrderLedgerError)
        self.assertEqual(_rows(self.path), before)
        return str(raised)


class LifecycleTests(_OrderCase):
    def test_an_order_with_no_event_is_not_opened(self) -> None:
        self.assertIsNone(order_state(self.ledger, "RO-0001-import"))

    def test_an_order_with_no_event_has_no_package_on_the_ledger(self) -> None:
        held: list[str | None] = []
        self.assertIsNone(
            _raised(lambda: held.append(order_work_package(self.ledger, "RO-0001-import")))
        )
        self.assertEqual(held, [None])
        self.move("opened", **_PAYLOADS["opened"])
        self.assertEqual(order_work_package(self.ledger, "RO-0001-import"), "RP-0001-stamp")

    def test_only_the_freeze_books_the_packages_footprint(self) -> None:
        """Ruling 56: the footprint is sealed at the freeze, so no other move carries it."""
        for state in ("opened", "frozen", "commenced", "accepted"):
            with self.subTest(state=state):
                event = self.move(state, **_PAYLOADS[state])
                expected = ("src/stamp.py",) if state == "frozen" else ()
                self.assertEqual(event.modules, expected)

    def test_opening_is_booked_on_the_operators_words(self) -> None:
        """Ruling 52: the order is born on the ledger, as a package is initiated."""
        event = self.move("opened", operator_text="open the import order")
        self.assertEqual(
            (event.id, event.order, event.work_package, event.from_state, event.to_state),
            ("RO-0001-import", "RO-0001-import", "RP-0001-stamp", None, "opened"),
        )
        self.assertEqual(event.operator_text, "open the import order")
        persisted = parse_typed_event(_rows(self.path)[-1])
        self.assertIsInstance(persisted, OrderTransitionedEvent)
        self.assertEqual(persisted, event)  # the row, its committed ts included (GHI #1420)
        self.assertEqual(order_state(self.ledger, "RO-0001-import"), "opened")

    def test_opening_without_the_operators_words_is_refused(self) -> None:
        self.assert_refused("opened")
        self.assert_refused("opened", operator_text="  ")

    def test_the_lifecycle_walks_one_step_at_a_time_to_accepted(self) -> None:
        self.walk_to("accepted")
        moves = [r["to_state"] for r in _rows(self.path) if r["event"] == "order_transitioned"]
        self.assertEqual(moves, ["opened", "frozen", "commenced", "accepted"])

    def test_a_skipped_or_backward_step_is_refused(self) -> None:
        self.assert_refused("frozen", **_FREEZE)
        self.move("opened", **_PAYLOADS["opened"])
        self.assert_refused("commenced")
        self.assert_refused("opened", **_PAYLOADS["opened"])

    def test_an_accepted_order_closes_through_gate_5(self) -> None:
        """Rulings 44 and 74: the lifecycle ends accepted -> closed."""
        self.walk_to("accepted")
        self.assertEqual(self.move("closed", **_CLOSE).from_state, "accepted")

    def test_an_accepted_move_books_its_readiness(self) -> None:
        """Ruling 86: the writer refuses an accepted move that books no readiness."""
        self.walk_to("commenced")
        self.assertIn("84 and 86", self.assert_refused("accepted"))

    def test_an_order_not_stopped_is_never_booked_not_ready(self) -> None:
        """Ruling 86: an order no exit stopped is accepted only once ready (ruling 60)."""
        self.walk_to("commenced")
        self.assertIn("60 and 86", self.assert_refused("accepted", acceptance_ready=False))
        self.assertTrue(self.move("accepted", acceptance_ready=True).acceptance_ready)

    def test_an_accepted_order_moves_no_further(self) -> None:
        self.walk_to("accepted")
        for state in ("opened", "frozen", "commenced", "accepted"):
            with self.subTest(state=state):
                self.assert_refused(state, **_PAYLOADS[state])

    def test_an_order_the_store_lacks_is_refused(self) -> None:
        self.assert_refused("opened", order="RO-0009-ghost", **_PAYLOADS["opened"])

    def test_a_field_the_target_state_does_not_carry_is_refused(self) -> None:
        self.assert_refused("opened", operator_text="go", risk_note="Too early.")
        self.move("opened", **_PAYLOADS["opened"])
        self.assert_refused("frozen", **_FREEZE, operator_text="again")

    def test_empty_evidence_is_refused(self) -> None:
        self.assert_refused("opened", evidence=" ", **_PAYLOADS["opened"])

    def test_each_order_keeps_its_own_state(self) -> None:
        self.walk_to("commenced")
        self.move("opened", order="RO-0002-matcher", **_PAYLOADS["opened"])
        self.assertEqual(order_state(self.ledger, "RO-0001-import"), "commenced")
        self.assertEqual(order_state(self.ledger, "RO-0002-matcher"), "opened")

    def test_an_order_moves_only_while_its_package_is_open(self) -> None:
        """Rulings 2 and 44: the package stays initiated while its orders run."""
        catalog = self.catalog.model_copy(
            update={"work_packages": (*self.catalog.work_packages, _package("RP-0004-idle"))}
        )
        self.catalog = catalog.model_copy(
            update={"orders": (*catalog.orders, _order("RO-0004-idle", "RP-0004-idle"))}
        )
        output = self.assert_refused("opened", order="RO-0004-idle", **_PAYLOADS["opened"])
        self.assertIn("not initiated", output)

    def test_booked_order_ids_reads_every_order_the_ledger_names(self) -> None:
        self.move("opened", **_PAYLOADS["opened"])
        self.move("opened", order="RO-0003-other", **_PAYLOADS["opened"])
        self.assertEqual(booked_order_ids(self.ledger), {"RO-0001-import", "RO-0003-other"})


class FreezeTests(_OrderCase):
    @override
    def setUp(self) -> None:
        super().setUp()
        self.move("opened", **_PAYLOADS["opened"])

    def test_a_freeze_lacking_its_risk_note_or_receipt_is_refused(self) -> None:
        for missing in ("risk_note", "review_receipt"):
            with self.subTest(missing=missing):
                self.assert_refused("frozen", **{**_FREEZE, missing: " "})

    def test_a_catalog_req_in_the_baseline_is_refused(self) -> None:
        """Rulings 2 and 45: an order freezes only repair REQs held on its own package."""
        catalog_req = CatalogReq(
            id="REQ-0005-matcher", specialization="catalog", member_of="OUT-0011-ses1-1",
            derives_from=(), applies_to=(), significant=False, decided_by=None,
            statement="s", kind="BEHAVIOR", revision=1,
            criteria=(Criterion(state_or_input="a", required_outcome="b", evidence="c"),),
        )  # fmt: skip
        self.catalog = self.catalog.model_copy(update={"reqs": (*self.catalog.reqs, catalog_req)})
        before = _rows(self.path)
        freeze = {**_FREEZE, "baseline": (BaselinedReq(req="REQ-0005-matcher", revision=1),)}
        raised = _raised(lambda: self.move("frozen", **freeze))
        self.assertIsInstance(raised, OrderLedgerError)
        self.assertEqual(_rows(self.path), before)

    def test_an_empty_baseline_is_refused(self) -> None:
        """Ruling 61: an order freezes at least one requirement."""
        self.assertIn("ruling 61", self.assert_refused("frozen", **{**_FREEZE, "baseline": ()}))

    def test_the_freeze_records_its_baseline_note_and_receipt(self) -> None:
        event = self.move("frozen", **_FREEZE)
        self.assertEqual(event.baseline, (BaselinedReq(req="REQ-0001-stamp", revision=1),))
        self.assertEqual(
            (event.risk_note, event.review_receipt), ("The import touches the hook.", "review-01")
        )

    def test_the_baseline_holds_repair_reqs_held_on_the_orders_package(self) -> None:
        """Rulings 2 and 45: a repair order freezes its own package's repair REQs."""
        for req, revision in (("REQ-0003-other", 1), ("REQ-0001-stamp", 2), ("REQ-0009-stray", 1)):
            with self.subTest(req=req):
                baseline = (BaselinedReq(req=req, revision=revision),)
                self.assert_refused("frozen", **{**_FREEZE, "baseline": baseline})

    def test_a_baseline_req_held_elsewhere_is_named_where_it_is_held(self) -> None:
        # output-contract: the refusal's what-failed part, RP-12 ruling 101
        baseline = (BaselinedReq(req="REQ-0003-other", revision=1),)
        refusal = self.assert_refused("frozen", **{**_FREEZE, "baseline": baseline})
        self.assertEqual(
            refusal,
            "REQ-0003-other is held on RP-0003-other; order RO-0001-import freezes only the "
            "repair REQs held on its package RP-0001-stamp (RP-12 rulings 2 and 45).",
        )

    def test_a_req_sits_in_one_live_orders_baseline_at_a_time(self) -> None:
        """Ruling 53: a second live order cannot freeze a REQ the first holds."""
        self.move("frozen", **_FREEZE)
        self.move("opened", order="RO-0002-matcher", **_PAYLOADS["opened"])
        output = self.assert_refused("frozen", order="RO-0002-matcher", **_FREEZE)
        self.assertIn("RO-0001-import", output)
        both = (BaselinedReq(req="REQ-0002-import", revision=1),)
        self.assertEqual(
            self.move("frozen", order="RO-0002-matcher", **{**_FREEZE, "baseline": both}).baseline,
            both,
        )

    def test_an_order_opened_and_not_frozen_holds_no_baseline(self) -> None:
        """Ruling 53 reads only frozen baselines: an open order beside holds nothing."""
        self.move("opened", order="RO-0002-matcher", **_PAYLOADS["opened"])
        self.assertEqual(self.move("frozen", **_FREEZE).to_state, "frozen")

    def test_an_unknown_state_is_refused(self) -> None:
        self.assert_refused("inspected")

    def supersede_req_1(self) -> None:
        successor = _repair_req("REQ-0004-resume", "RP-0001-stamp").model_copy(
            update={"supersedes": "REQ-0001-stamp"}
        )
        self.catalog = self.catalog.model_copy(update={"reqs": (*self.catalog.reqs, successor)})

    def test_a_superseded_req_alone_is_never_frozen(self) -> None:
        """Ruling 85: a superseded REQ is retired whole, so no order freezes it."""
        self.supersede_req_1()
        self.assertIn("ruling 85", self.assert_refused("frozen", **_FREEZE))

    def test_a_superseded_req_beside_its_successor_is_never_frozen(self) -> None:
        """Ruling 85: no order owes a replaced obligation together with its replacement."""
        self.supersede_req_1()
        both = (
            BaselinedReq(req="REQ-0001-stamp", revision=1),
            BaselinedReq(req="REQ-0004-resume", revision=1),
        )
        self.assertIn("ruling 85", self.assert_refused("frozen", **{**_FREEZE, "baseline": both}))

    def test_the_successor_is_frozen_in_its_place(self) -> None:
        self.supersede_req_1()
        successor = (BaselinedReq(req="REQ-0004-resume", revision=1),)
        frozen = self.move("frozen", **{**_FREEZE, "baseline": successor})
        self.assertEqual(frozen.baseline, successor)

    def test_a_chain_names_the_req_that_supersedes_it_last(self) -> None:
        """Ruling 85: the refusal names the REQ that can be frozen, the chain's head."""
        self.supersede_req_1()
        head = _repair_req("REQ-0005-matcher", "RP-0001-stamp").model_copy(
            update={"supersedes": "REQ-0004-resume"}
        )
        self.catalog = self.catalog.model_copy(update={"reqs": (*self.catalog.reqs, head)})
        output = self.assert_refused("frozen", **_FREEZE)
        self.assertIn("Freeze REQ-0005-matcher instead", output)

    def test_a_split_names_every_head_of_the_chain(self) -> None:
        """Ruling 87: a REQ split into two successors names both as REQs to freeze."""
        self.supersede_req_1()
        split = _repair_req("REQ-0006-split", "RP-0001-stamp").model_copy(
            update={"supersedes": "REQ-0001-stamp"}
        )
        head = _repair_req("REQ-0007-carry", "RP-0001-stamp").model_copy(
            update={"supersedes": "REQ-0006-split"}
        )
        self.catalog = self.catalog.model_copy(update={"reqs": (*self.catalog.reqs, split, head)})
        output = self.assert_refused("frozen", **_FREEZE)
        self.assertIn("Freeze REQ-0004-resume or REQ-0007-carry instead", output)

    def test_a_cycled_chain_names_no_req_to_freeze(self) -> None:
        """Ruling 87: a hand-made cycle has no head, so the refusal names none."""
        self.supersede_req_1()
        reqs = tuple(
            req.model_copy(update={"supersedes": "REQ-0004-resume"})
            if req.id == "REQ-0001-stamp"
            else req
            for req in self.catalog.reqs
        )
        self.catalog = self.catalog.model_copy(update={"reqs": reqs})
        output = self.assert_refused("frozen", **_FREEZE)
        self.assertIn("chain cycles", output)
        self.assertNotIn("Freeze REQ", output)

    def test_an_order_frozen_before_the_supersession_runs_on(self) -> None:
        """Ruling 85: a later supersession leaves an order already frozen on the REQ."""
        self.move("frozen", **_FREEZE)
        self.supersede_req_1()
        self.assertEqual(self.move("commenced", **_PAYLOADS["commenced"]).to_state, "commenced")
        self.assertEqual(self.move("accepted", **_PAYLOADS["accepted"]).to_state, "accepted")

    def test_an_accepted_order_holds_its_req_until_its_gate_5(self) -> None:
        """Ruling 82: an accepted order awaiting Gate 5 still holds its baseline."""
        self.move("frozen", **_FREEZE)
        self.move("commenced", **_PAYLOADS["commenced"])
        self.move("accepted", **_PAYLOADS["accepted"])
        self.move("opened", order="RO-0002-matcher", **_PAYLOADS["opened"])
        output = self.assert_refused("frozen", order="RO-0002-matcher", **_FREEZE)
        self.assertIn("ruling 82", output)
        self.move("closed", decision="terminate", attestor="g0", attestation_text="stop")
        self.assertEqual(self.move("frozen", order="RO-0002-matcher", **_FREEZE).to_state, "frozen")


class GateFiveTests(_OrderCase):
    """Rulings 30, 73, 74 and 75: Gate 5 at the order."""

    def close(self, **fields: object) -> OrderTransitionedEvent:
        return self.move("closed", **fields)

    def refused(self, **fields: object) -> str:
        return self.assert_refused("closed", **fields)

    def test_proceed_books_the_decision_the_words_and_the_residual_risk(self) -> None:
        self.walk_to("accepted")
        event = self.close(**_CLOSE)
        self.assertEqual(
            (event.decision, event.attestor, event.attestation_text, event.residual_risk),
            ("proceed", "g0", "the import holds", "none"),
        )
        self.assertEqual(order_state(self.ledger, "RO-0001-import"), "closed")

    def test_a_frozen_or_commenced_order_does_not_close(self) -> None:
        """Ruling 74: a frozen or commenced order closes only after it is accepted."""
        for state in ("frozen", "commenced"):
            with self.subTest(state=state):
                self.setUp()  # a fresh ledger each time, so one failing case spoils no other
                self.walk_to(state)
                self.assertIn("ruling 74", self.refused(**_CLOSE))

    def test_an_order_never_frozen_closes_only_as_terminate(self) -> None:
        """Ruling 74: an opened order holds no REQ, so it is only withdrawn."""
        self.move("opened", **_PAYLOADS["opened"])
        self.assertIn("ruling 74", self.refused(**_CLOSE))
        words = {"attestor": "g0", "attestation_text": "withdraw it"}
        held: list[OrderTransitionedEvent] = []
        self.assertIsNone(_raised(lambda: held.append(self.close(decision="terminate", **words))))
        self.assertEqual((held[0].from_state, held[0].decision), ("opened", "terminate"))

    def test_the_attestor_the_words_and_the_decision_are_required(self) -> None:
        self.walk_to("accepted")
        for missing in ("attestor", "attestation_text", "decision"):
            with self.subTest(missing=missing):
                fields = {k: v for k, v in _CLOSE.items() if k != missing}
                self.refused(**fields)
        self.refused(**{**_CLOSE, "attestation_text": "  "})

    def test_each_decision_carries_its_own_field_and_refuses_the_others(self) -> None:
        """Ruling 73: proceed the residual risk, redirect its successor, pause the revisit."""
        self.walk_to("accepted")
        words = {"attestor": "g0", "attestation_text": "ruled"}
        for decision, fields in (
            ("proceed", {}),
            ("proceed", {"residual_risk": "none", "revisit_condition": "later"}),
            ("pause", {}),
            ("pause", {"revisit_condition": "later", "residual_risk": "none"}),
            ("redirect", {}),
            ("terminate", {"residual_risk": "none"}),
        ):
            with self.subTest(decision=decision, fields=sorted(fields)):
                self.refused(decision=decision, **words, **fields)
        paused = self.close(decision="pause", revisit_condition="after RP-14", **words)
        self.assertEqual(paused.revisit_condition, "after RP-14")

    def test_a_blank_field_of_another_decision_is_refused_too(self) -> None:
        """Ruling 73: a decision refuses the others' fields, given blank or not."""
        self.walk_to("accepted")
        for foreign in ({"revisit_condition": "  "}, {"superseded_by": " "}):
            with self.subTest(foreign=foreign):
                self.assertIn("ruling 73", self.refused(**_CLOSE, **foreign))
        own_blank = self.refused(**{**_CLOSE, "residual_risk": "  "})
        self.assertIn("carries residual-risk", own_blank)  # its own field, given blank

    def test_the_attestor_is_booked_stripped_and_the_words_verbatim(self) -> None:
        self.walk_to("accepted")
        event = self.close(**{**_CLOSE, "attestor": " g0 ", "attestation_text": " my words "})
        self.assertEqual((event.attestor, event.attestation_text), ("g0", " my words "))

    def test_a_redirect_names_an_opened_order_of_the_same_package(self) -> None:
        """Ruling 75: the successor is opened, not frozen, and sits in the same package."""
        self.walk_to("accepted")
        words = {"decision": "redirect", "attestor": "g0", "attestation_text": "rework"}
        for successor in ("RO-0002-matcher", "RO-0003-other", "RO-0001-import", "RO-0009-ghost"):
            with self.subTest(successor=successor):
                self.refused(superseded_by=successor, **words)
        self.move("opened", order="RO-0003-other", **_PAYLOADS["opened"])
        other = self.refused(superseded_by="RO-0003-other", **words)
        self.assertIn("not another order of RP-0001-stamp", other)  # opened, but elsewhere
        self.move("opened", order="RO-0002-matcher", **_PAYLOADS["opened"])
        held: list[OrderTransitionedEvent] = []
        self.assertIsNone(
            _raised(lambda: held.append(self.close(superseded_by="RO-0002-matcher", **words)))
        )
        self.assertEqual(held[0].superseded_by, "RO-0002-matcher")

    def test_a_redirects_successor_that_has_frozen_is_refused(self) -> None:
        self.walk_to("accepted")
        second = {**_FREEZE, "baseline": (BaselinedReq(req="REQ-0002-import", revision=1),)}
        self.walk_to("frozen", order="RO-0002-matcher", **second)
        words = {"decision": "redirect", "attestor": "g0", "attestation_text": "rework"}
        self.assertIn("ruling 75", self.refused(superseded_by="RO-0002-matcher", **words))

    def test_a_proceed_holds_the_reqs_the_order_froze(self) -> None:
        """Ruling 78: a repair REQ holds at the revision a proceed-closed order froze it."""
        self.walk_to("accepted")
        self.assertEqual(order_holds(self.ledger, "RO-0001-import"), {})
        self.close(**_CLOSE)
        self.assertEqual(order_holds(self.ledger, "RO-0001-import"), {"REQ-0001-stamp": 1})

    def test_no_other_decision_holds_a_req(self) -> None:
        self.walk_to("accepted")
        self.close(decision="terminate", attestor="g0", attestation_text="stop")
        self.assertEqual(order_holds(self.ledger, "RO-0001-import"), {})

    def test_a_held_req_is_never_frozen_again_at_that_revision(self) -> None:
        """Ruling 81: a REQ a proceed holds is delivered there, so no later order freezes it."""
        self.walk_to("accepted")
        self.close(**_CLOSE)
        self.move("opened", order="RO-0002-matcher", **_PAYLOADS["opened"])
        output = self.assert_refused("frozen", order="RO-0002-matcher", **_FREEZE)
        self.assertIn("ruling 81", output)
        # Ruling 83: the route it names is one a held REQ can take; a reopen is not.
        self.assertIn("supersedes", output)
        self.assertNotIn("reopen", output)

    def test_a_closed_order_moves_no_further_and_releases_its_reqs(self) -> None:
        """Ruling 53: a terminated order holds no REQ, so a later order freezes it again."""
        self.walk_to("accepted")
        self.close(decision="terminate", attestor="g0", attestation_text="stop")
        for state in ("opened", "frozen", "commenced", "accepted", "closed"):
            with self.subTest(state=state):
                self.assert_refused(state, **_PAYLOADS.get(state, _CLOSE))
        self.move("opened", order="RO-0002-matcher", **_PAYLOADS["opened"])
        self.assertEqual(self.move("frozen", order="RO-0002-matcher", **_FREEZE).to_state, "frozen")


class FootprintSealTests(_OrderCase):
    """Ruling 56: each order's freeze seals its repair package's footprint."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.move("opened", **_PAYLOADS["opened"])

    def package(self, *modules: str) -> WorkPackage:
        return _package("RP-0001-stamp").model_copy(update={"modules": modules})

    def test_the_freeze_records_the_packages_footprint(self) -> None:
        self.assertEqual(self.move("frozen", **_FREEZE).modules, ("src/stamp.py",))

    def test_before_any_order_freezes_the_store_is_the_footprint(self) -> None:
        self.assertFalse(footprint_sealed(self.ledger, "RP-0001-stamp"))
        edited = self.package("src/stamp.py", "src/extra.py")
        self.assertEqual(declared_modules(self.ledger, edited), edited.modules)

    def test_a_store_edited_after_the_freeze_moves_nothing(self) -> None:
        self.move("frozen", **_FREEZE)
        self.assertTrue(footprint_sealed(self.ledger, "RP-0001-stamp"))
        edited = self.package("src/other.py")
        self.assertEqual(declared_modules(self.ledger, edited), ("src/stamp.py",))

    def test_a_later_orders_freeze_seals_the_store_as_it_then_reads(self) -> None:
        """The limit ruling 56 states: a later freeze can widen what the first sealed."""
        self.move("frozen", **_FREEZE)
        widened = self.package("src/stamp.py", "src/extra.py")
        self.catalog = self.catalog.model_copy(
            update={"work_packages": (widened, _package("RP-0003-other"))}
        )
        self.move("opened", order="RO-0002-matcher", **_PAYLOADS["opened"])
        second = {**_FREEZE, "baseline": (BaselinedReq(req="REQ-0002-import", revision=1),)}
        self.move("frozen", order="RO-0002-matcher", **second)
        self.assertEqual(
            declared_modules(self.ledger, self.package()), ("src/stamp.py", "src/extra.py")
        )

    def test_a_later_freeze_refuses_a_store_that_dropped_a_sealed_path(self) -> None:
        """Ruling 71: a sealed footprint only grows, so a narrowed store is refused."""
        self.move("frozen", **_FREEZE)
        narrowed = self.package("src/extra.py")
        self.catalog = self.catalog.model_copy(
            update={"work_packages": (narrowed, _package("RP-0003-other"))}
        )
        self.move("opened", order="RO-0002-matcher", **_PAYLOADS["opened"])
        second = {**_FREEZE, "baseline": (BaselinedReq(req="REQ-0002-import", revision=1),)}
        output = self.assert_refused("frozen", order="RO-0002-matcher", **second)
        self.assertIn("src/stamp.py", output)
        self.assertIn("rulings 56 and 71", output)

    def test_another_packages_order_does_not_seal_this_one(self) -> None:
        self.move("opened", order="RO-0003-other", **_PAYLOADS["opened"])
        other = {**_FREEZE, "baseline": (BaselinedReq(req="REQ-0003-other", revision=1),)}
        self.move("frozen", order="RO-0003-other", **other)
        self.assertFalse(footprint_sealed(self.ledger, "RP-0001-stamp"))


def _alteration(alteration_id: str) -> Alteration:
    return Alteration(id=alteration_id, description="A remodel.", configuration_change="replaced")


class AlterationApprovalTests(_OrderCase):
    """Ruling 63: each order's freeze approves the alterations no earlier freeze approved."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.plan("ALT-1", "ALT-2")
        self.move("opened", **_PAYLOADS["opened"])
        self.move("opened", order="RO-0002-matcher", **_PAYLOADS["opened"])

    def plan(self, *alterations: str, package: str = "RP-0001-stamp") -> None:
        held = [
            wp.model_copy(update={"alterations": tuple(map(_alteration, alterations))})
            if wp.id == package
            else wp
            for wp in self.catalog.work_packages
        ]
        self.catalog = self.catalog.model_copy(update={"work_packages": tuple(held)})

    def freeze(self, *approved: str, order: str = "RO-0001-import", req: str = "REQ-0001-stamp"):
        baseline = (BaselinedReq(req=req, revision=1),)
        return self.move(
            "frozen", order=order, **{**_FREEZE, "baseline": baseline},
            approved_alterations=approved,
        )  # fmt: skip

    def test_the_first_freeze_approves_every_planned_alteration(self) -> None:
        for approved in ((), ("ALT-1",), ("ALT-1", "ALT-2", "ALT-9")):
            with self.subTest(approved=approved):
                output = self.assert_refused(
                    "frozen", **_FREEZE, approved_alterations=approved
                )  # fmt: skip
                self.assertIn("ruling 63", output)
        event = self.freeze("ALT-2", "ALT-1")
        self.assertEqual(set(event.approved_alterations), {"ALT-1", "ALT-2"})
        persisted = parse_typed_event(_rows(self.path)[-1])
        self.assertIsInstance(persisted, OrderTransitionedEvent)

    def test_a_later_freeze_approves_only_what_was_planned_since(self) -> None:
        self.freeze("ALT-1", "ALT-2")
        self.plan("ALT-1", "ALT-2", "ALT-3")
        output = self.assert_refused(
            "frozen", order="RO-0002-matcher",
            **{**_FREEZE, "baseline": (BaselinedReq(req="REQ-0002-import", revision=1),)},
            approved_alterations=("ALT-1", "ALT-2", "ALT-3"),
        )  # fmt: skip
        self.assertIn("['ALT-3'] are due", output)
        event = self.freeze("ALT-3", order="RO-0002-matcher", req="REQ-0002-import")
        self.assertEqual(event.approved_alterations, ("ALT-3",))

    def test_nothing_due_is_an_empty_approval(self) -> None:
        self.freeze("ALT-1", "ALT-2")
        event = self.freeze(order="RO-0002-matcher", req="REQ-0002-import")
        self.assertEqual(event.approved_alterations, ())

    def test_another_packages_approvals_do_not_count(self) -> None:
        self.plan("ALT-1", package="RP-0003-other")
        self.move("opened", order="RO-0003-other", **_PAYLOADS["opened"])
        held: list[OrderTransitionedEvent] = []
        self.assertIsNone(
            _raised(
                lambda: held.append(
                    self.freeze("ALT-1", order="RO-0003-other", req="REQ-0003-other")
                )
            )
        )
        self.assertEqual(held[0].approved_alterations, ("ALT-1",))
        self.assert_refused("frozen", **_FREEZE, approved_alterations=("ALT-2",))
        self.assertEqual(
            set(self.freeze("ALT-1", "ALT-2").approved_alterations), {"ALT-1", "ALT-2"}
        )


class CorpusTests(_OrderCase):
    def test_the_corpus_projection_accounts_for_the_event(self) -> None:
        self.move("opened", **_PAYLOADS["opened"])
        project_corpus(self.ledger)


def _declared(control: str, surface_name: str | None = None) -> DeclaredControl:
    kind, _, name = control.partition(":")
    return DeclaredControl.model_validate(
        {"control": control, "kind": kind, "surface_name": surface_name or name}
    )


class DeclaredControlTests(_OrderCase):
    """Rulings 266, 268 and 269: a freeze declares the controls its order restores untagged."""

    def test_the_freeze_books_its_declared_controls(self) -> None:
        self.move("opened", **_PAYLOADS["opened"])
        controls = (_declared("validator:hexagon-tests", "hexagon_tests"), _declared("skill:gz-mx"))
        event = self.move("frozen", **_FREEZE, declared_controls=controls)
        persisted = parse_typed_event(_rows(self.path)[-1])
        self.assertIsInstance(persisted, OrderTransitionedEvent)
        assert isinstance(persisted, OrderTransitionedEvent)
        self.assertEqual(event.declared_controls, controls)
        self.assertEqual(persisted.declared_controls, controls)

    def test_a_control_declared_twice_is_refused(self) -> None:
        self.move("opened", **_PAYLOADS["opened"])
        twice = (_declared("rule:mx-mode"), _declared("rule:mx-mode"))
        refusal = self.assert_refused("frozen", **_FREEZE, declared_controls=twice)
        self.assertIn("rule:mx-mode", refusal)

    def test_only_the_freeze_declares_a_control(self) -> None:
        self.walk_to("frozen")
        self.assert_refused(
            "commenced",
            no_isolation="The repair isolates nothing.",
            declared_controls=(_declared("rule:mx-mode"),),
        )

    def test_a_kind_outside_the_five_is_not_a_declared_control(self) -> None:
        for control in ("path:src/stamp.py", "persona:qai", "validator"):
            with self.subTest(control=control):
                kind = control.partition(":")[0]
                raised = _raised(
                    lambda c=control, k=kind: DeclaredControl.model_validate(
                        {"control": c, "kind": k, "surface_name": "x"}
                    )
                )
                self.assertIsInstance(raised, ValueError)


class FinalInspectionGateTests(_OrderCase):
    """Rulings 271 and 273: Gate 5 but a pause waits on the order's signed final point."""

    def close_unsigned(self, **fields: object) -> Exception | None:
        request = OrderMove.model_validate(
            {"order": "RO-0001-import", "to_state": "closed", "evidence": "gate 5", **fields}
        )
        return _raised(lambda: record_order_transition(self.catalog, self.ledger, request))

    def walk_unsigned_to_accepted(self) -> None:
        for step in ("opened", "frozen", "commenced"):
            self.move(step, **_PAYLOADS[step])
        request = OrderMove.model_validate(
            {"order": "RO-0001-import", "to_state": "accepted", "evidence": "e"}
            | {"acceptance_ready": True}
        )
        record_order_transition(self.catalog, self.ledger, request)

    def test_a_proceed_or_terminate_waits_on_the_final_point(self) -> None:
        self.walk_unsigned_to_accepted()
        for decision in ({**_CLOSE}, {**_CLOSE, "decision": "terminate", "residual_risk": None}):
            with self.subTest(decision=decision["decision"]):
                fields = {k: v for k, v in decision.items() if v is not None}
                before = _rows(self.path)
                raised = self.close_unsigned(**fields)
                self.assertIsInstance(raised, OrderLedgerError)
                self.assertIn("RO-0001-import/final", str(raised))
                self.assertEqual(_rows(self.path), before)

    def test_a_signed_final_point_lets_gate_5_close_the_order(self) -> None:
        self.walk_unsigned_to_accepted()
        sign_final(self.ledger, "RO-0001-import")
        self.assertIsNone(self.close_unsigned(**_CLOSE))
        self.assertEqual(order_state(self.ledger, "RO-0001-import"), "closed")

    def test_an_owed_point_unsigned_holds_gate_5_even_with_the_final_signed(self) -> None:
        """Gate 5 reads every point that holds the order, not the final signature alone.

        The tag here is cleared before the final is signed, and nobody inspected the
        clearing, so Gate 5 still waits on it.
        """
        self.walk_unsigned_to_accepted()
        cleared = seat_issue(self.ledger, 1)
        seat_hang(self.ledger, 1)
        sign_points(self.ledger, "RO-0001-import", "hang")
        seat_clear(self.ledger, 1)
        sign_final(self.ledger, "RO-0001-import")
        for decision in ({**_CLOSE}, {**_CLOSE, "decision": "terminate", "residual_risk": None}):
            with self.subTest(decision=decision["decision"]):
                fields = {k: v for k, v in decision.items() if v is not None}
                before = _rows(self.path)
                raised = self.close_unsigned(**fields)
                self.assertIsInstance(raised, OrderLedgerError)
                self.assertIn(f"{cleared}/clear", str(raised))
                self.assertEqual(_rows(self.path), before)

    def test_a_declared_controls_unsigned_red_point_does_not_hold_gate_5(self) -> None:
        """Operator ruling 2026-12-29: a check that breaks code is a chore, never a gate."""
        self.move("opened", **_PAYLOADS["opened"])
        self.move("frozen", **_FREEZE, declared_controls=(_declared("rule:mx-mode"),))
        self.move("commenced", **_PAYLOADS["commenced"])
        self.move("accepted", **_PAYLOADS["accepted"])
        sign_final(self.ledger, "RO-0001-import")
        self.assertIsNone(self.close_unsigned(**_CLOSE))
        self.assertEqual(order_state(self.ledger, "RO-0001-import"), "closed")

    def test_a_pause_closes_without_the_final_point(self) -> None:
        self.walk_unsigned_to_accepted()
        pause = {"decision": "pause", "attestor": "g0", "attestation_text": "hold it"}
        self.assertIsNone(self.close_unsigned(**pause, revisit_condition="the tag clears"))
        self.assertEqual(order_state(self.ledger, "RO-0001-import"), "closed")

    def test_an_order_never_frozen_terminates_without_the_final_point(self) -> None:
        self.move("opened", **_PAYLOADS["opened"])
        stop = {"decision": "terminate", "attestor": "g0", "attestation_text": "not needed"}
        self.assertIsNone(self.close_unsigned(**stop))


if __name__ == "__main__":
    unittest.main()


class CommencementTagTests(_OrderCase):
    """Rulings 108, 117 and 143: commencement waits on the tags issued on the order."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.walk_to("frozen")

    def test_an_unhung_tag_holds_commencement_and_is_named(self) -> None:
        """Ruling 108: the order commences only once every tag issued on it is hung."""
        unhung = seat_issue(self.ledger, 1)
        hung = seat_issue(self.ledger, 2)
        seat_hang(self.ledger, 2)
        refusal = self.assert_refused("commenced")
        # output-contract: the refusal names the unhung tag and not the hung one
        self.assertIn(unhung, refusal)
        self.assertNotIn(hung, refusal)

    def test_commencement_passes_once_every_tag_is_hung(self) -> None:
        """Ruling 108: with each tag hung, the order commences and states no no-isolation."""
        seat_issue(self.ledger, 1)
        seat_hang(self.ledger, 1)
        event = self.move("commenced")
        self.assertEqual((event.to_state, event.no_isolation), ("commenced", None))

    def test_no_tag_and_no_statement_is_refused(self) -> None:
        """Ruling 117: with no tag issued, commencement needs the coordinator's statement."""
        refusal = self.assert_refused("commenced")
        # output-contract: the refusal names the option that states it
        self.assertIn("--no-isolation", refusal)

    def test_no_tag_with_a_statement_books_it_on_the_event(self) -> None:
        """Ruling 117: the empty case is a recorded statement, not a silence."""
        event = self.move("commenced", no_isolation="The repair edits a doc only.")
        self.assertEqual(event.no_isolation, "The repair edits a doc only.")

    def test_a_statement_with_a_tag_issued_is_refused(self) -> None:
        """Ruling 117: with a tag issued, the no-isolation option is refused."""
        seat_issue(self.ledger, 1)
        seat_hang(self.ledger, 1)
        self.assert_refused("commenced", no_isolation="Nothing to isolate.")

    def test_a_blank_statement_is_refused(self) -> None:
        """Ruling 117: a statement with no reason says nothing."""
        self.assert_refused("commenced", no_isolation="  ")

    def test_another_orders_tag_does_not_hold_it(self) -> None:
        """Ruling 108: commencement waits on the tags issued on its own order."""
        seat_issue(self.ledger, 1, order="RO-0009-other")
        event = self.move("commenced", no_isolation="The repair edits a doc only.")
        self.assertEqual(event.to_state, "commenced")

    def test_a_stopped_order_commences_without_its_tags(self) -> None:
        """Ruling 143: a stopped order does no work, so it owes no hang and no statement."""
        seat_issue(self.ledger, 1)
        block = BlockRequest(
            trigger="operator-decision",
            work_package="RP-0001-stamp",
            order="RO-0001-import",
            reason="r",
            next_action="rule",
        )
        record_work_package_block(self.catalog, self.ledger, block, refutations={})
        unblock = UnblockRequest(
            work_package="RP-0001-stamp",
            order="RO-0001-import",
            operator_text="stop it",
            attestor="g0",
            exit_taken="terminate",
        )
        # Ruling 156's form: the exit on the open order's block answers (rulings 59 and 199).
        self.assertIsNone(
            _raised(lambda: record_work_package_unblock(self.catalog, self.ledger, unblock))
        )
        moved: list[OrderTransitionedEvent] = []
        self.assertIsNone(_raised(lambda: moved.append(self.move("commenced"))))
        self.assertEqual([(e.to_state, e.no_isolation) for e in moved], [("commenced", None)])

    def test_a_malformed_tag_row_is_refused_not_read_past(self) -> None:
        """Ruling 141: the leaf reader refuses a row it cannot read; nothing is booked."""
        row = {"schema": "gzkit.ledger.v1", "event": "tag_issued", "id": "TAG-7-bad"}
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({**row, "ts": "2026-11-18T00:00:00+00:00"}) + "\n")
        before = _rows(self.path)
        raised = _raised(lambda: self.move("commenced", no_isolation="x"))
        self.assertIsInstance(raised, (OrderLedgerError, TagOutError))
        self.assertEqual(_rows(self.path), before)


class AcceptanceTagTests(_OrderCase):
    """Refusal 6, rulings 129, 135 and 142: acceptance waits on every tag the order hung."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.walk_to("frozen")
        self.hung = seat_issue(self.ledger, 1)
        seat_hang(self.ledger, 1)
        self.move("commenced")

    def stop(self) -> None:
        block = BlockRequest(
            trigger="operator-decision",
            work_package="RP-0001-stamp",
            order="RO-0001-import",
            reason="r",
            next_action="rule",
        )
        record_work_package_block(self.catalog, self.ledger, block, refutations={})
        unblock = UnblockRequest(
            work_package="RP-0001-stamp", order="RO-0001-import", operator_text="stop it",
            attestor="g0",
            exit_taken="terminate",
        )  # fmt: skip
        # Ruling 156's form: the exit on the open order's block answers (rulings 59 and 199).
        self.assertIsNone(
            _raised(lambda: record_work_package_unblock(self.catalog, self.ledger, unblock))
        )

    def test_a_hung_tag_not_cleared_holds_acceptance_and_is_named(self) -> None:
        """Refusal 6: an order read ready is still refused while its hung tag is uncleared."""
        cleared = seat_issue(self.ledger, 2)
        seat_hang(self.ledger, 2)
        seat_clear(self.ledger, 2)
        refusal = self.assert_refused("accepted", acceptance_ready=True)
        # output-contract: the refusal names the uncleared tag and not the cleared one
        self.assertIn(self.hung, refusal)
        self.assertNotIn(cleared, refusal)

    def test_the_refusal_names_the_clears_steps(self) -> None:
        """Ruling 142: the recovery is the clear, authorized, then run by a Restoration dispatch."""
        refusal = self.assert_refused("accepted", acceptance_ready=True)
        # output-contract: the next steps are the authorize, the dispatch and the clear
        for named in (
            f"gz wp tag authorize {self.hung}",
            "--role Restoration",
            f"gz wp tag clear {self.hung}",
        ):
            self.assertIn(named, refusal)

    def test_acceptance_passes_once_every_hung_tag_is_cleared(self) -> None:
        """Refusal 6: with the tag cleared, the order is accepted."""
        seat_clear(self.ledger, 1)
        self.assertEqual(self.move("accepted", acceptance_ready=True).to_state, "accepted")

    def test_a_stopped_order_is_held_by_its_hung_tag(self) -> None:
        """Rulings 135 and 142: a stopping exit excuses readiness, never a hung tag."""
        self.stop()
        self.assertIn(self.hung, self.assert_refused("accepted", acceptance_ready=False))

    def test_another_orders_hung_tag_does_not_hold_it(self) -> None:
        """Refusal 6 reads the tags the order itself hung."""
        seat_clear(self.ledger, 1)
        seat_issue(self.ledger, 2, order="RO-0009-other")
        seat_hang(self.ledger, 2, order="RO-0009-other")
        self.assertEqual(self.move("accepted", acceptance_ready=True).to_state, "accepted")


def seat_cleared_line(ledger: Ledger, discrepancy_id: str) -> None:
    """Seat a line's clear directly, so a test reads a line off the list (ruling 9)."""
    clear = DiscrepancyClearedEvent.model_validate(
        {
            "event": "discrepancy_cleared",
            "id": discrepancy_id,
            "discrepancy_id": discrepancy_id,
            "order": "RO-0001-import",
            "work_package": "RP-0001-stamp",
            "ghi": 1301,
            "mx_session_id": "mx-1",
        }
    )
    ledger.append(ledger_row(clear))


class CarryTests(_OrderCase):
    """Rulings 30, 142, 171, 184 and 186: a due-by line carries a hung tag past acceptance."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.walk_to("frozen")
        self.hung = seat_issue(self.ledger, 1)
        seat_hang(self.ledger, 1)
        self.move("commenced")

    def line(self, slug: str = "carry", **fields: object) -> str:
        """Record a coordinator line on the order citing the hung tag, by default."""
        request = DiscrepancyRecord.model_validate(
            {
                "slug": slug,
                "grade": "due-by-event",
                "source": "left-broken",
                "description": "The surface stays isolated past acceptance.",
                "due_by": "O9's carry",
                "order": "RO-0001-import",
                "tag": self.hung,
                **fields,
            }
        )
        recorded = record_discrepancy(
            self.catalog, self.ledger, request, stamped_id=None, mx_session_id="mx-1"
        )
        return recorded.discrepancy_id

    def test_a_carried_tag_is_accepted_and_the_carry_is_booked(self) -> None:
        """Rulings 171 and 184: the accepted move books each hung tag with the line carrying it."""
        carrying = self.line()
        event = self.move("accepted", acceptance_ready=True)
        self.assertEqual(event.to_state, "accepted")
        self.assertEqual(
            [(carry.tag_id, carry.discrepancy_id) for carry in event.carried],
            [(self.hung, carrying)],
        )

    def test_two_lines_on_one_tag_hold_acceptance_and_both_are_named(self) -> None:
        """Ruling 186: one line carries a tag, so two qualifying lines refuse it."""
        first, second = self.line("first"), self.line("second", due_by="the RP-12 exit")
        refusal = self.assert_refused("accepted", acceptance_ready=True)
        self.assertIn("ruling 186", refusal)
        self.assertIn(first, refusal)
        self.assertIn(second, refusal)

    def test_a_blocking_line_does_not_carry(self) -> None:
        """Ruling 171: the carry is a line graded due by a named event; a blocking one is not."""
        self.line(grade="blocks-return-to-service", due_by=None)
        self.assertIn(self.hung, self.assert_refused("accepted", acceptance_ready=True))

    def seat_line(self, **fields: object) -> None:
        """Seat a due-by line citing the hung tag past the writer, the guard under test the
        acceptance's own (the writer refuses these lines before they reach it)."""
        line = DiscrepancyRecordedEvent.model_validate(
            {
                "event": "discrepancy_recorded",
                "id": "DSC-0001-seated",
                "discrepancy_id": "DSC-0001-seated",
                "order": "RO-0001-import",
                "work_package": "RP-0001-stamp",
                "grade": "due-by-event",
                "due_by": "O9's carry",
                "source": "left-broken",
                "description": "Seated past the writer.",
                "tag_id": self.hung,
                "mx_session_id": "mx-1",
                **fields,
            }
        )
        self.ledger.append(ledger_row(line))

    def test_a_performers_line_does_not_carry(self) -> None:
        """Ruling 171: the carry is the coordinator's unstamped line; a stamped one is not."""
        self.seat_line(source="found-in-work", dispatch_id="D-0123456789abcdef")
        self.assertIn(self.hung, self.assert_refused("accepted", acceptance_ready=True))

    def test_another_orders_line_does_not_carry(self) -> None:
        """Ruling 171: the carry cites that tag and that order; another order's line is not."""
        self.seat_line(order="RO-0002-matcher")
        self.assertIn(self.hung, self.assert_refused("accepted", acceptance_ready=True))

    def test_a_malformed_carry_row_is_refused_with_its_void(self) -> None:
        """Ruling 184: Gate 5 reads the booked carry; a row it cannot read is refused, typed."""
        row = {
            "schema": "gzkit.ledger.v1", "event": "order_transitioned", "id": "RO-0001-import",
            "ts": "2026-11-21T00:00:00+00:00", "order": "RO-0001-import",
            "work_package": "RP-0001-stamp", "from_state": "commenced", "to_state": "accepted",
            "evidence": "seated", "acceptance_ready": True, "carried": [{"tag_id": "bad"}],
        }  # fmt: skip
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row) + "\n")
        # a terminate is the decision Gate 5 reads the carry for; a pause needs no reading
        refusal = self.assert_refused(
            "closed", decision="terminate", attestor="g0", attestation_text="ruled"
        )
        self.assertIn("gz ledger correct", refusal)

    def test_a_cleared_line_carries_nothing(self) -> None:
        """Ruling 171: the carry reads open lines; a cleared one is off the list."""
        carrying = self.line()
        seat_cleared_line(self.ledger, carrying)
        self.assertIn(self.hung, self.assert_refused("accepted", acceptance_ready=True))

    def test_an_order_with_no_hung_tag_books_no_carry(self) -> None:
        seat_clear(self.ledger, 1)
        self.assertEqual(self.move("accepted", acceptance_ready=True).carried, ())

    def close(self, decision: str, **fields: object) -> OrderTransitionedEvent:
        words = {"attestor": "g0", "attestation_text": "ruled"}
        return self.move("closed", decision=decision, **words, **fields)

    def carried_and_accepted(self) -> None:
        """A fresh ledger with the order accepted on a carry of its hung tag."""
        self.setUp()
        self.line()
        self.move("accepted", acceptance_ready=True)

    def test_a_carried_tag_still_hung_admits_a_pause_alone(self) -> None:
        """Ruling 171: while a carried tag hangs, Gate 5 refuses every decision but pause."""
        words = {"attestor": "g0", "attestation_text": "ruled"}
        for decision, fields in (
            ("proceed", {"residual_risk": "none"}),
            ("terminate", {}),
        ):
            with self.subTest(decision=decision):
                self.carried_and_accepted()  # a fresh ledger, so one failing case spoils no other
                refusal = self.assert_refused("closed", decision=decision, **words, **fields)
                self.assertIn("ruling 171", refusal)
                self.assertIn(self.hung, refusal)
        self.carried_and_accepted()
        closed: list[OrderTransitionedEvent] = []
        paused = _raised(lambda: closed.append(self.close("pause", revisit_condition="O9's carry")))
        self.assertIsNone(paused)
        self.assertEqual([event.decision for event in closed], ["pause"])
        # Ruling 184: the acceptance books the carry; the pause close books none of its own.
        self.assertEqual([event.carried for event in closed], [()])

    def test_a_carried_tag_cleared_before_gate_5_admits_any_decision(self) -> None:
        """Ruling 171: the pause binds only while the carried tag is still hung.

        The cleared tag owes its clearing point, which Gate 5 waits on (ruling 18), so the
        fixture signs every owed point as the QAI's inspections would.
        """
        self.carried_and_accepted()
        seat_clear(self.ledger, 1)
        sign_points(self.ledger, "RO-0001-import", None)
        closed: list[OrderTransitionedEvent] = []
        self.assertIsNone(
            _raised(lambda: closed.append(self.close("proceed", residual_risk="none")))
        )
        self.assertEqual([event.decision for event in closed], ["proceed"])
