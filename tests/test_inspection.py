"""The (I) points an order owes, the verb that mints a QAI dispatch, and the gates (RP-12 O6).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: an order owes a point at each
tag hanging and each clearing (rulings 14 and 242); `gz wp inspect` mints the one QAI
dispatch against an owed point and composes its brief (rulings 236, 245 and 246); a point
is signed by an accepted inspection with no finding (ruling 247); a hanging point gates
commencement (ruling 243).
"""

import json
import secrets
import unittest
from pathlib import Path
from typing import TYPE_CHECKING, override

from gzkit.acceptance import REVIEW_SCHEMA
from gzkit.arb.pair_reporter import PairReceipt
from gzkit.events import (
    INSPECTION_POINT_PATTERN,
    BaselinedReq,
    DeclaredControl,
    OrderTransitionedEvent,
    TagIssuedEvent,
)
from gzkit.ledger import ledger_row
from gzkit.ledger_events import acceptance_recorded_event
from gzkit.mx.discrepancies import InspectorFinding, InspectorRejection, inspector_rejection_lines
from gzkit.mx.inspection import (
    Inspection,
    InspectionError,
    InspectRequest,
    record_inspection_dispatch,
)
from gzkit.mx.inspection_points import (
    InspectionPointError,
    final_point,
    final_signed,
    is_point_id,
    owed_points,
    review_id,
    signed_points,
    unsigned_points,
)
from gzkit.order_ledger import OrderLedgerError, OrderMove, record_order_transition
from gzkit.schemas import load_schema
from gzkit.work_package_run import (
    DISPATCH_LINE_PREFIX,
    BlockRequest,
    UnblockRequest,
    inspector_stop_event,
    record_dispatch_void,
    record_work_package_block,
    record_work_package_unblock,
)
from tests.booked_ts import assert_returns_the_committed_ts
from tests.mx.inspected import inspection_receipt, sign_final, sign_points
from tests.test_tag_out import (
    _ORDER,
    _REPAIR,
    _SESSION,
    _SPARE,
    _ClearCase,
    _HangCase,
    _raised,
    _rows,
    _TagCase,
)

if TYPE_CHECKING:
    from gzkit.events import CheckTier

_DIGEST = "digest-of-the-order"

_RED_RECEIPT = "arb-red-commit-" + "a" * 12 + "-" + "0" * 32
_GREEN_RECEIPT = "arb-step-pairgreen-" + "0" * 32


def _hang_point(tag_id: str) -> str:
    return f"{tag_id}/hang"


class _InspectCase(_HangCase):
    """Mint a QAI dispatch through the writer, the order's digest read only on success."""

    def inspect(self, point: str, **fields: object) -> Inspection:
        request = InspectRequest.model_validate(
            {
                "work_package": _REPAIR,
                "order": _ORDER,
                "point": point,
                "model": "opus",
                "root": Path(self._dir.name).resolve().as_posix(),
                **fields,
            }
        )
        return record_inspection_dispatch(
            self.catalog,
            self.ledger,
            request,
            input_digest=lambda: _DIGEST,
        )

    def assert_inspect_refused(self, point: str, failed: str = "", **fields: object) -> str:
        """Assert the inspection is refused by the check *failed* names, booking nothing.

        Returns:
            The refusal's text.

        """
        before = _rows(self.path)
        raised = _raised(lambda: self.inspect(point, **fields))
        self.assertIsInstance(raised, InspectionError)
        self.assertIn(failed, str(raised))
        self.assertEqual(_rows(self.path), before)
        return str(raised)


class OwedPointTests(_HangCase):
    def test_an_unhung_tag_owes_no_point(self) -> None:
        """Ruling 242: a point is owed at a tag's hanging, so an issued tag owes none."""
        self.assertEqual(owed_points(self.ledger, _ORDER), [])

    def test_a_hung_tag_owes_its_hanging_point(self) -> None:
        self.hang()
        owed = owed_points(self.ledger, _ORDER)
        self.assertEqual(
            [(point.point_id, point.kind) for point in owed],
            [(_hang_point(self.tag.tag_id), "hang")],
        )

    def test_another_orders_tag_owes_this_order_nothing(self) -> None:
        self.hang()
        self.assertEqual(owed_points(self.ledger, "RO-0009-other"), [])


class ClearingPointTests(_ClearCase):
    def test_a_cleared_tag_owes_its_clearing_point_with_its_events(self) -> None:
        """Ruling 242: a clearing point carries the tag's four events, the clear among them."""
        self.clear()
        clearing = next(p for p in owed_points(self.ledger, _ORDER) if p.kind == "clear")
        self.assertEqual(clearing.point_id, f"{self.tag.tag_id}/clear")
        self.assertIsNotNone(clearing.clear)
        self.assertIsNotNone(clearing.clearance)

    def test_the_kind_filter_reads_one_kind_alone(self) -> None:
        self.clear()
        self.assertEqual(unsigned_points(self.ledger, _ORDER, "hang"), [])
        self.assertEqual(len(unsigned_points(self.ledger, _ORDER, "clear")), 1)

    def test_the_clearing_points_brief_quotes_four_events_and_the_removal(self) -> None:
        """Ruling 246: a clearing's brief carries the tag's issue, hang, clearance and clear."""
        self.clear()
        point = f"{self.tag.tag_id}/clear"
        request = InspectRequest(
            work_package=_REPAIR,
            order=_ORDER,
            point=point,
            model="opus",
            root=Path(self._dir.name).resolve().as_posix(),
        )
        minted = record_inspection_dispatch(
            self.catalog, self.ledger, request, input_digest=lambda: _DIGEST
        )
        assert_returns_the_committed_ts(self, self.ledger, minted.event)
        events = [line.split(":", 1)[0] for line in minted.brief.splitlines() if line[:4] == "tag_"]
        self.assertEqual(
            events, ["tag_issued", "tag_hung", "tag_clearance_authorized", "tag_cleared"]
        )
        check = next(line for line in minted.brief.splitlines() if line.startswith("The check"))
        self.assertIn(self.tag.removal_procedure.rstrip("."), check)

    def test_the_clearing_point_is_unsigned_until_inspected(self) -> None:
        """Ruling 243: the clearing holds readiness; the red point is owed and holds nothing."""
        self.clear()
        unsigned = [point.point_id for point in unsigned_points(self.ledger, _ORDER)]
        self.assertEqual(unsigned, [f"{self.tag.tag_id}/clear"])
        # the red point is not signed either: it stays owed, and no reader calls it passed
        red = f"{self.tag.tag_id}/red"
        self.assertIn(red, [point.point_id for point in owed_points(self.ledger, _ORDER)])
        self.assertNotIn(red, signed_points(self.ledger, _ORDER))


class SignedPointTests(_HangCase):
    def book_review(
        self,
        point: str,
        *,
        tier: CheckTier = "inspection",
        verdict: str = "accepted",
        findings: tuple[dict[str, str], ...] = (),
    ) -> None:
        self.book_receipt(point, inspection_receipt(verdict=verdict, findings=findings), tier)

    def book_receipt(
        self,
        point: str,
        receipt: dict[str, object],
        tier: CheckTier = "inspection",
        order: str = _ORDER,
    ) -> None:
        self.ledger.append(
            acceptance_recorded_event(
                order,
                "review",
                receipt,
                check_tier=tier,
                dispatch_id=f"D-{secrets.token_hex(8)}",
                point=point,
            )
        )

    def test_an_accepted_inspection_with_no_finding_signs_its_point(self) -> None:
        self.hang()
        point = _hang_point(self.tag.tag_id)
        self.book_review(point)
        self.assertEqual(signed_points(self.ledger, _ORDER), {point})

    def test_a_refuted_inspection_or_one_with_a_finding_signs_nothing(self) -> None:
        """Ruling 247: only an accepted inspection with no finding signs its point."""
        self.hang()
        point = _hang_point(self.tag.tag_id)
        finding = {"id": "f-1", "kind": "counterexample", "description": "Not isolated."}
        self.book_review(point, verdict="refuted")
        self.book_review(point, findings=(finding,))
        self.assertEqual(signed_points(self.ledger, _ORDER), set())

    def test_a_row_replay_would_refuse_signs_nothing(self) -> None:
        """A failed receipt, two envelopes, another stage or a malformed finding sign nothing."""
        self.hang()
        point = _hang_point(self.tag.tag_id)
        good = inspection_receipt()
        twice = str(good["stdout_tail"]) * 2
        malformed = inspection_receipt(findings=({"id": "f-1"},))
        for receipt in (
            {**good, "exit_status": 1},
            {**good, "run_id": "not-an-arb-step"},
            {**good, "stdout_tail": twice},
            {**good, "stdout_tail": str(good["stdout_tail"]).replace('"inspection"', '"spec"')},
            malformed,
        ):
            self.book_receipt(point, receipt)
        self.assertEqual(signed_points(self.ledger, _ORDER), set())

    def test_another_orders_row_signs_nothing_here(self) -> None:
        self.hang()
        self.book_receipt(_hang_point(self.tag.tag_id), inspection_receipt(), order="RO-0009-x")
        self.assertEqual(signed_points(self.ledger, _ORDER), set())

    def test_a_second_person_row_naming_a_point_signs_nothing(self) -> None:
        """Ruling 15: only an inspection signs an (I) mark."""
        self.hang()
        self.book_review(_hang_point(self.tag.tag_id), tier="second-person")
        self.assertEqual(signed_points(self.ledger, _ORDER), set())


class InspectTests(_InspectCase):
    def test_the_verb_books_a_qai_dispatch_whose_subject_is_the_point(self) -> None:
        """Rulings 236 and 245: the runtime mints the QAI dispatch, its subject the point."""
        self.hang()
        point = _hang_point(self.tag.tag_id)
        inspection = self.inspect(point)
        row = _rows(self.path)[-1]
        self.assertEqual(
            (row["event"], row["role"], row["subject"], row["order"]),
            ("work_package_dispatched", "QAI", point, _ORDER),
        )
        self.assertEqual(inspection.event.dispatch_id, row["dispatch_id"])

    def test_the_brief_carries_the_line_the_events_the_check_and_the_envelope(self) -> None:
        """Ruling 246: the brief is the point's events and its check, none the coordinator's."""
        self.hang()
        inspection = self.inspect(_hang_point(self.tag.tag_id))
        lines = inspection.brief.splitlines()
        dispatch_id = inspection.event.dispatch_id
        self.assertEqual(lines[0], f"{DISPATCH_LINE_PREFIX}{dispatch_id}")
        events = [line.split(": ", 1) for line in lines if line.startswith("tag_")]
        self.assertEqual([name for name, _ in events], ["tag_issued", "tag_hung"])
        self.assertEqual(json.loads(events[0][1])["tag_id"], self.tag.tag_id)
        envelope = json.loads(next(line for line in lines if line.startswith("{")))
        self.assertEqual(
            (envelope["schema"], envelope["stage"], envelope["input_digest"]),
            (REVIEW_SCHEMA, "inspection", _DIGEST),
        )
        self.assertEqual((envelope["obligation_ids"], envelope["proof_ids"]), ([], []))
        check = next(line for line in lines if line.startswith("The check this point owes"))
        self.assertIn(self.tag.surface, check)
        self.assertIn(self.tag.position, check)

    def test_a_point_not_owed_is_refused(self) -> None:
        """Rulings 245 and 268: an unhung tag owes no point, and a malformed id names none."""
        self.assert_inspect_refused(_hang_point(self.tag.tag_id), "owes no point")
        self.assert_inspect_refused("TAG-0001-x/red", "owes no point")
        for point in ("TAG-0001-x/final", "RO-0001-import"):
            with self.subTest(point=point):
                self.assert_inspect_refused(point, "names no (I) point")

    def test_a_signed_point_is_refused(self) -> None:
        self.hang()
        sign_points(self.ledger, _ORDER)
        self.assert_inspect_refused(_hang_point(self.tag.tag_id), "signed already")

    def test_a_point_holding_a_live_qai_dispatch_is_refused(self) -> None:
        self.hang()
        point = _hang_point(self.tag.tag_id)
        live = self.inspect(point).event.dispatch_id
        self.assert_inspect_refused(point, str(live))

    def test_a_voided_or_spent_dispatch_leaves_the_point_open(self) -> None:
        """Ruling 241: a dispatch signs one review; a refuted round takes a new dispatch."""
        self.hang()
        point = _hang_point(self.tag.tag_id)
        voided = str(self.inspect(point).event.dispatch_id)
        record_dispatch_void(self.ledger, _REPAIR, voided, "never spawned")
        spent = str(self.inspect(point).event.dispatch_id)
        self.ledger.append(
            acceptance_recorded_event(
                _ORDER,
                "review",
                inspection_receipt(verdict="refuted"),
                check_tier="inspection",
                dispatch_id=spent,
                point=point,
            )
        )
        self.assertIsNone(_raised(lambda: self.inspect(point)))

    def test_another_package_or_a_delivery_package_is_refused(self) -> None:
        self.hang()
        point = _hang_point(self.tag.tag_id)
        for package, failed in (
            (_SPARE, "not one of"),
            ("WP-0002-build", "not a repair one"),
            ("RP-0099-missing", "not in data/catalog"),
        ):
            with self.subTest(package=package):
                self.assert_inspect_refused(point, failed, work_package=package)

    def test_an_order_whose_package_is_not_a_repair_package_is_refused(self) -> None:
        """Ruling 245: an (I) point is owed by a repair package's order alone."""
        self.hang()
        packages = [
            held.model_copy(update={"kind": "work"}) if held.id == _REPAIR else held
            for held in self.catalog.work_packages
        ]
        self.catalog = self.catalog.model_copy(update={"work_packages": packages})
        self.assert_inspect_refused(_hang_point(self.tag.tag_id), "not a repair one")

    def test_an_empty_model_is_refused(self) -> None:
        self.hang()
        self.assert_inspect_refused(_hang_point(self.tag.tag_id), "model tier", model=" ")

    def test_a_hanging_point_after_commencement_is_refused_for_the_orders_state(self) -> None:
        """Rulings 14 and 243: a hanging is inspected before commencement alone."""
        self.hang()
        point = _hang_point(self.tag.tag_id)
        sign_points(self.ledger, _ORDER)
        self.move("commenced")
        self.assert_inspect_refused(point, "inspected while its order is frozen")

    def test_a_blocked_order_takes_no_inspection(self) -> None:
        """Rulings 13 and 59: an order held by a stop takes no dispatch, a QAI's included."""
        self.hang()
        block = BlockRequest(
            work_package=_REPAIR,
            reason="r",
            next_action="n",
            trigger="operator-decision",
            order=_ORDER,
        )
        record_work_package_block(self.catalog, self.ledger, block, refutations={})
        self.assert_inspect_refused(_hang_point(self.tag.tag_id), "blocked")


class StoppedOrderTests(_InspectCase):
    """Ruling 250: a stopped order's points stay inspectable until its package closes."""

    def stop_and_commence(self) -> None:
        block = BlockRequest(
            work_package=_REPAIR,
            reason="r",
            next_action="rule",
            trigger="operator-decision",
            order=_ORDER,
        )
        record_work_package_block(self.catalog, self.ledger, block, refutations={})
        stop = UnblockRequest(
            work_package=_REPAIR,
            order=_ORDER,
            operator_text="stop it",
            attestor="g0",
            exit_taken="terminate",
        )
        record_work_package_unblock(self.catalog, self.ledger, stop)
        move = OrderMove(order=_ORDER, to_state="commenced", evidence="stopped")
        record_order_transition(self.catalog, self.ledger, move)

    def test_a_stopped_orders_hanging_point_is_inspected_after_commencement(self) -> None:
        self.hang()
        self.stop_and_commence()
        point = _hang_point(self.tag.tag_id)
        self.assertEqual(self.inspect(point).event.subject, point)


class AcceptedClearingTests(_ClearCase):
    def test_an_accepted_orders_uncarried_clearing_is_refused(self) -> None:
        """Rulings 243 and 249: off its commenced order only a carried clearing is admitted."""
        self.clear()
        self.seat_move("commenced", "accepted", acceptance_ready=True)
        request = InspectRequest(
            work_package=_REPAIR,
            order=_ORDER,
            point=f"{self.tag.tag_id}/clear",
            model="opus",
            root=Path(self._dir.name).resolve().as_posix(),
        )
        before = _rows(self.path)
        refusal = _raised(
            lambda: record_inspection_dispatch(
                self.catalog, self.ledger, request, input_digest=lambda: _DIGEST
            )
        )
        self.assertIsInstance(refusal, InspectionError)
        self.assertIn("inspected while its order is commenced", str(refusal))
        self.assertEqual(_rows(self.path), before)


class CommencementGateTests(_HangCase):
    def commence(self) -> object:
        move = OrderMove(order=_ORDER, to_state="commenced", evidence="tags hung")
        return _raised(lambda: record_order_transition(self.catalog, self.ledger, move))

    def test_a_hung_tag_with_no_inspection_holds_commencement(self) -> None:
        """Ruling 243: no work runs on an isolation no inspector has checked."""
        self.hang()
        before = _rows(self.path)
        refusal = self.commence()
        self.assertIsInstance(refusal, OrderLedgerError)
        self.assertIn(_hang_point(self.tag.tag_id), str(refusal))
        self.assertEqual(_rows(self.path), before)

    def test_a_signed_hanging_point_lets_the_order_commence(self) -> None:
        self.hang()
        sign_points(self.ledger, _ORDER)
        self.assertIsNone(self.commence())
        self.assertEqual(_rows(self.path)[-1]["to_state"], "commenced")


class RedWitnessPointTests(_ClearCase):
    """Rulings 266 and 270: a tag cleared on a control surface owes a red witness."""

    def test_a_cleared_control_tag_owes_its_red_witness_after_its_clearing(self) -> None:
        self.clear()
        owed = owed_points(self.ledger, _ORDER)
        self.assertEqual([point.kind for point in owed], ["hang", "clear", "red"])
        red = owed[-1]
        self.assertEqual(red.point_id, f"{self.tag.tag_id}/red")
        self.assertEqual(red.issue.tag_id if red.issue else None, self.tag.tag_id)
        self.assertIsNone(red.control)
        # the red witness carries the clearing's events, which its brief quotes
        self.assertIsNotNone(red.clearance)
        self.assertIsNotNone(red.clear)

    def test_an_uncleared_control_tag_owes_no_red_witness(self) -> None:
        owed = owed_points(self.ledger, _ORDER)
        self.assertEqual([point.kind for point in owed], ["hang"])

    def mint_red(self, pair: PairReceipt | None) -> Inspection:
        request = InspectRequest(
            work_package=_REPAIR,
            order=_ORDER,
            point=f"{self.tag.tag_id}/red",
            model="opus",
            root=Path(self._dir.name).resolve().as_posix(),
            pair_receipt=pair,
        )
        return record_inspection_dispatch(
            self.catalog, self.ledger, request, input_digest=lambda: _DIGEST
        )

    def pair(self, point: str | None = None, verdict: str = "paired") -> PairReceipt:
        return PairReceipt.model_validate(
            {
                "run_id": f"arb-pair-{'a' * 12}-{'b' * 32}",
                "point": point or f"{self.tag.tag_id}/red",
                "commit": "a" * 40,
                "red_receipt": _RED_RECEIPT,
                "red_verdict": "driven" if verdict == "paired" else "undriven",
                "green_receipt": _GREEN_RECEIPT,
                "green_exit_status": 0,
                "verdict": verdict,
            }
        )

    def assert_red_refused(self, pair: PairReceipt | None, failed: str) -> None:
        before = _rows(self.path)
        raised = _raised(lambda: self.mint_red(pair))
        self.assertIsInstance(raised, InspectionError)
        self.assertIn(failed, str(raised))
        self.assertEqual(_rows(self.path), before)

    def test_a_red_point_without_its_pair_receipt_is_refused(self) -> None:
        """Ruling 274: a red witness is inspected on its pair, written by `gz arb pair`."""
        self.clear()
        self.assert_red_refused(None, "gz arb pair --commit <sha>")

    def test_a_paired_receipt_mints_the_red_witness_and_its_brief_quotes_it(self) -> None:
        self.clear()
        minted = self.mint_red(self.pair())
        self.assertEqual(minted.point.point_id, f"{self.tag.tag_id}/red")
        events = [line for line in minted.brief.splitlines() if line.startswith("pair receipt:")]
        self.assertEqual(len(events), 1)
        self.assertIn(_RED_RECEIPT, events[0])
        check = next(line for line in minted.brief.splitlines() if line.startswith("The check"))
        self.assertIn(self.tag.surface, check)

    def test_a_pair_for_another_point_is_refused(self) -> None:
        self.clear()
        self.assert_red_refused(self.pair(point="TAG-0009-other/red"), "not TAG-")

    def test_an_unpaired_receipt_is_refused(self) -> None:
        self.clear()
        self.assert_red_refused(self.pair(verdict="unpaired"), "is not paired")

    def test_a_pair_receipt_on_a_point_that_is_no_red_witness_is_refused(self) -> None:
        self.clear()
        request = InspectRequest(
            work_package=_REPAIR,
            order=_ORDER,
            point=f"{self.tag.tag_id}/clear",
            model="opus",
            root=Path(self._dir.name).resolve().as_posix(),
            pair_receipt=self.pair(),
        )
        raised = _raised(
            lambda: record_inspection_dispatch(
                self.catalog, self.ledger, request, input_digest=lambda: _DIGEST
            )
        )
        self.assertIsInstance(raised, InspectionError)
        self.assertIn("takes no pair receipt", str(raised))


class PathTagRedWitnessTests(_ClearCase):
    """Ruling 266: a path tag's clearing restores no control, so it owes no red witness."""

    @override
    def issue(self, session: str | None = _SESSION, **fields: object) -> TagIssuedEvent:
        return super().issue(session, **{"surface": "path:src/stamp.py", **fields})

    def test_a_cleared_path_tag_owes_no_red_witness(self) -> None:
        self.clear()
        owed = owed_points(self.ledger, _ORDER)
        self.assertEqual([point.kind for point in owed], ["hang", "clear"])


class DeclaredControlPointTests(_TagCase):
    """Rulings 266 and 268: each control a freeze declares owes a red witness, tagless."""

    def test_a_malformed_declared_control_names_the_void_that_recovers_it(self) -> None:
        """Ruling 212's pattern: an unreadable row names its repair (O6 finding 18)."""
        # given a frozen row whose declared control its model does not admit
        frozen = OrderTransitionedEvent.model_validate(
            {"event": "order_transitioned", "id": _ORDER, "order": _ORDER,
             "work_package": _REPAIR, "from_state": "opened", "to_state": "frozen",
             "evidence": "seated", "risk_note": "r", "review_receipt": "v",
             "baseline": [{"req": "REQ-0001-stamp", "revision": 1}]}
        )  # fmt: skip
        row = ledger_row(frozen)
        row.extra["declared_controls"] = [{"control": "rule:mx-mode", "kind": "lint"}]
        self.ledger.append(row)
        # when the owed points are read
        raised = _raised(lambda: owed_points(self.ledger, _ORDER))
        # then the read refuses with the void that recovers the row, not a bare parse error
        self.assertIsInstance(raised, InspectionPointError)
        self.assertIn("uv run gz ledger correct --subject-event order_transitioned", str(raised))

    def test_each_declared_control_owes_a_red_witness_and_no_tag(self) -> None:
        control = DeclaredControl.model_validate(
            {"control": "rule:mx-mode", "kind": "rule", "surface_name": "mx-mode"}
        )
        self.move(
            "frozen",
            baseline=(BaselinedReq(req="REQ-0001-stamp", revision=1),),
            risk_note="The order restores the rule.",
            review_receipt="review-01",
            declared_controls=(control,),
        )
        owed = owed_points(self.ledger, _ORDER)
        self.assertEqual(
            [(point.point_id, point.kind, point.work_package) for point in owed],
            [(f"{_ORDER}/red/rule:mx-mode", "red", _REPAIR)],
        )
        self.assertIsNone(owed[0].issue)
        self.assertEqual(owed[0].control, control)

    def test_a_rule_red_point_is_refused_even_on_a_paired_code_receipt(self) -> None:
        """Ruling 270: a skill's or rule's red point waits on RP-13's self-test receipt."""
        for kind, name in (("rule", "mx-mode"), ("skill", "gz-wp")):
            with self.subTest(kind=kind):
                point = f"{_ORDER}/red/{kind}:{name}"
                if kind == "rule":
                    control = DeclaredControl.model_validate(
                        {"control": f"{kind}:{name}", "kind": kind, "surface_name": name}
                    )
                    self.move(
                        "frozen",
                        baseline=(BaselinedReq(req="REQ-0001-stamp", revision=1),),
                        risk_note="The order restores the rule.",
                        review_receipt="review-01",
                        declared_controls=(
                            control,
                            DeclaredControl.model_validate(
                                {"control": "skill:gz-wp", "kind": "skill", "surface_name": "gz-wp"}
                            ),
                        ),
                    )
                    move = OrderMove(
                        order=_ORDER,
                        to_state="commenced",
                        evidence="no tag",
                        no_isolation="the order restores two canonical files and isolates none",
                    )
                    record_order_transition(self.catalog, self.ledger, move)
                pair = PairReceipt.model_validate(
                    {
                        "run_id": f"arb-pair-{'a' * 12}-{'b' * 32}",
                        "point": point,
                        "commit": "a" * 40,
                        "red_receipt": _RED_RECEIPT,
                        "red_verdict": "driven",
                        "green_receipt": _GREEN_RECEIPT,
                        "green_exit_status": 0,
                        "verdict": "paired",
                    }
                )
                request = InspectRequest(
                    work_package=_REPAIR,
                    order=_ORDER,
                    point=point,
                    model="opus",
                    root=Path(self._dir.name).resolve().as_posix(),
                    pair_receipt=pair,
                )
                before = _rows(self.path)
                raised = _raised(
                    lambda request=request: record_inspection_dispatch(
                        self.catalog, self.ledger, request, input_digest=lambda: _DIGEST
                    )
                )
                self.assertIsInstance(raised, InspectionError)
                self.assertIn("RP-13", str(raised))
                self.assertEqual(_rows(self.path), before)

    def test_a_declared_red_point_waits_for_commencement(self) -> None:
        """Ruling 266: a red witness is inspected while its order is commenced."""
        self.move(
            "frozen",
            baseline=(BaselinedReq(req="REQ-0001-stamp", revision=1),),
            risk_note="The order restores the validator.",
            review_receipt="review-01",
            declared_controls=(
                DeclaredControl.model_validate(
                    {"control": "validator:catalog", "kind": "validator", "surface_name": "catalog"}
                ),
            ),
        )
        point = f"{_ORDER}/red/validator:catalog"
        pair = PairReceipt.model_validate(
            {
                "run_id": f"arb-pair-{'a' * 12}-{'b' * 32}",
                "point": point,
                "commit": "a" * 40,
                "red_receipt": _RED_RECEIPT,
                "red_verdict": "driven",
                "green_receipt": _GREEN_RECEIPT,
                "green_exit_status": 0,
                "verdict": "paired",
            }
        )
        request = InspectRequest(
            work_package=_REPAIR,
            order=_ORDER,
            point=point,
            model="opus",
            root=Path(self._dir.name).resolve().as_posix(),
            pair_receipt=pair,
        )
        before = _rows(self.path)
        raised = _raised(
            lambda: record_inspection_dispatch(
                self.catalog, self.ledger, request, input_digest=lambda: _DIGEST
            )
        )
        self.assertIsInstance(raised, InspectionError)
        self.assertIn("is frozen", str(raised))
        self.assertIn("while its order is commenced", str(raised))
        self.assertEqual(_rows(self.path), before)

    def test_an_order_frozen_with_no_declaration_owes_no_red_witness(self) -> None:
        self.freeze()
        self.assertEqual(owed_points(self.ledger, _ORDER), [])


class FinalPointTests(_ClearCase):
    """Rulings 271 and 273: the final point is owed once every other point is signed."""

    def mint(self, point: str) -> Inspection:
        request = InspectRequest(
            work_package=_REPAIR,
            order=_ORDER,
            point=point,
            model="opus",
            root=Path(self._dir.name).resolve().as_posix(),
        )
        return record_inspection_dispatch(
            self.catalog, self.ledger, request, input_digest=lambda: _DIGEST
        )

    def test_the_final_point_is_not_owed_while_a_point_is_unsigned(self) -> None:
        self.clear()
        self.assertIsNone(final_point(self.ledger, _ORDER))
        before = _rows(self.path)
        raised = _raised(lambda: self.mint(f"{_ORDER}/final"))
        self.assertIsInstance(raised, InspectionError)
        self.assertIn(f"{self.tag.tag_id}/clear", str(raised))
        self.assertEqual(_rows(self.path), before)

    def test_the_final_point_is_owed_while_only_a_red_point_is_unsigned(self) -> None:
        """Operator ruling 2026-12-29: a red witness is a chore, so the final never waits on it."""
        self.clear()
        sign_points(self.ledger, _ORDER, "hang")
        sign_points(self.ledger, _ORDER, "clear")
        final = final_point(self.ledger, _ORDER)
        self.assertIsNotNone(final)

    def test_the_final_refusal_names_only_the_points_still_unsigned(self) -> None:
        """Ruling 271: the final waits on the unsigned points, and names those alone."""
        self.clear()
        sign_points(self.ledger, _ORDER, "hang")
        raised = _raised(lambda: self.mint(f"{_ORDER}/final"))
        self.assertIsInstance(raised, InspectionError)
        self.assertIn(f"unsigned: {self.tag.tag_id}/clear", str(raised))
        self.assertNotIn(f"{self.tag.tag_id}/hang", str(raised))

    def test_the_final_point_is_owed_once_every_point_is_signed(self) -> None:
        self.clear()
        sign_points(self.ledger, _ORDER, None)
        final = final_point(self.ledger, _ORDER)
        self.assertIsNotNone(final)
        assert final is not None
        self.assertEqual((final.point_id, final.kind), (f"{_ORDER}/final", "final"))

    def test_the_final_inspection_is_minted_once_the_order_is_accepted(self) -> None:
        self.clear()
        sign_points(self.ledger, _ORDER, None)
        self.seat_move("commenced", "accepted", acceptance_ready=True)
        minted = self.mint(f"{_ORDER}/final")
        self.assertIn("the order's final inspection", minted.brief)
        self.assertIn("None of its own", minted.brief)
        check = next(line for line in minted.brief.splitlines() if line.startswith("The check"))
        self.assertIn(f"gz wp order show {_ORDER}", check)

    def test_a_final_before_the_orders_last_tag_out_row_counts_for_nothing(self) -> None:
        """Ruling 281: a final judges the record as it stands, so a later clear unsigns it."""
        # given a final signed while the tag still hangs, as a stopped order's may be (250)
        sign_points(self.ledger, _ORDER, "hang")
        sign_final(self.ledger, _ORDER)
        self.assertTrue(final_signed(self.ledger, _ORDER), "precondition: the final is signed")
        # when the tag is cleared after it
        self.clear()
        # then that final no longer counts, and a new one is owed once the new points sign
        self.assertFalse(final_signed(self.ledger, _ORDER))
        sign_points(self.ledger, _ORDER, None)
        sign_final(self.ledger, _ORDER)
        self.assertTrue(final_signed(self.ledger, _ORDER))

    def test_a_final_a_later_tag_out_unsigned_is_minted_again(self) -> None:
        """Ruling 281: the new final a later clear makes owed can be inspected (spec A)."""
        # given a final signed before the tag cleared, then the cleared tag's points signed
        sign_points(self.ledger, _ORDER, "hang")
        sign_final(self.ledger, _ORDER)
        self.clear()
        sign_points(self.ledger, _ORDER, None)
        self.seat_move("commenced", "accepted", acceptance_ready=True)
        # when the order's final is minted again
        minted = self.mint(f"{_ORDER}/final")
        # then it is admitted, the stale signature notwithstanding
        self.assertEqual(minted.event.subject, f"{_ORDER}/final")

    def test_the_final_inspection_waits_for_acceptance(self) -> None:
        self.clear()
        sign_points(self.ledger, _ORDER, None)
        raised = _raised(lambda: self.mint(f"{_ORDER}/final"))
        self.assertIsInstance(raised, InspectionError)
        self.assertIn("accepted", str(raised))


class PointGrammarTests(unittest.TestCase):
    """Rulings 245, 268 and 271: the five shapes of an (I) point's id, and no other."""

    def test_each_ruled_shape_is_a_point(self) -> None:
        for point in (
            "TAG-0001-stamp/hang",
            "TAG-0001-stamp/clear",
            "TAG-0001-stamp/red",
            "RO-0001-import/red/validator:hexagon-tests",
            "RO-0001-import/red/hook:settings:dispatch-stamp.py",
            "RO-0001-import/red/rule:mx-mode",
            "RO-0001-import/final",
        ):
            with self.subTest(point=point):
                self.assertTrue(is_point_id(point))

    def test_a_shape_no_ruling_admits_is_not_a_point(self) -> None:
        for point in (
            "TAG-0001-stamp/final",
            "RO-0001-import/hang",
            "RO-0001-import/red",
            "RO-0001-import/red/path:src/stamp.py",
            "RO-0001-import/red/persona:qai",
            "TAG-0001-stamp/red/rule:mx-mode",
            "RO-0001-import/final/extra",
        ):
            with self.subTest(point=point):
                self.assertFalse(is_point_id(point))

    def test_the_ledger_schemas_point_patterns_are_the_code_grammar(self) -> None:
        """Rulings 245, 268 and 271: the schema's copies of the point grammar cannot drift.

        `acceptance_recorded` and `discrepancy_recorded` each restate the point pattern in
        `src/gzkit/schemas/ledger.json`; a replay validates rows against them, so a grammar
        widened in code alone would refuse valid rows.
        """
        schema = load_schema("ledger")
        events = schema["events"]
        patterns = {
            name: events[name]["properties"]["point"]["pattern"]
            for name in ("acceptance_recorded", "discrepancy_recorded")
        }
        for name, pattern in patterns.items():
            with self.subTest(event=name):
                self.assertEqual(pattern, f"^{INSPECTION_POINT_PATTERN}$")


class _RefutedHangCase(_InspectCase):
    """A frozen order whose hanging point is refuted, its deficiency standing (ruling 252)."""

    _FINDING = InspectorFinding(finding_id="F-1", description="The hook still fires.")

    def refuted(self, *, stop: bool = True) -> tuple[str, str]:
        """Hang two tags, then book the hanging point's refutation as its import books it.

        With *stop* false the lines are booked and no deficiency stands (ruling 265).

        Returns:
            The refuted point and the other tag's point.

        """
        self.hang()
        other = self.issue(slug="second", surface="path:src/stamp.py")
        self.hang(tag_id=other.tag_id)
        point = _hang_point(self.tag.tag_id)
        minted = str(self.inspect(point).event.dispatch_id)
        receipt = inspection_receipt(verdict="refuted")
        self.ledger.append(
            acceptance_recorded_event(
                _ORDER, "review", receipt, check_tier="inspection", dispatch_id=minted,
                point=point,
            )
        )  # fmt: skip
        rejection = InspectorRejection(
            order=_ORDER, work_package=_REPAIR, point=point, review_id=review_id(receipt),
            dispatch_id=minted, findings=(self._FINDING,),
        )  # fmt: skip
        for line in inspector_rejection_lines(self.ledger, rejection, mx_session_id="mx-s"):
            self.ledger.append(ledger_row(line))
        if stop:
            request = BlockRequest(
                work_package=_REPAIR, order=_ORDER, trigger="inspector-deficiency", reason="r",
                next_action="n",
            )  # fmt: skip
            event = inspector_stop_event(
                self.catalog, self.ledger, request, dispatch_id=minted, refutations={}
            )
            self.ledger.append(ledger_row(event))
        return point, _hang_point(other.tag_id)


class ReInspectionTests(_RefutedHangCase):
    """Rulings 252 to 254: the buy-back is the re-inspection of the point left unsigned."""

    def test_the_deficiency_admits_the_re_inspection_of_its_point(self) -> None:
        point, _ = self.refuted()
        minted: list[Inspection] = []
        self.assertIsNone(_raised(lambda: minted.append(self.inspect(point))))
        self.assertEqual(minted[0].event.subject, point)

    def test_the_deficiency_holds_an_inspection_of_another_point(self) -> None:
        _, other = self.refuted()
        self.assert_inspect_refused(other, "blocked")

    def test_the_re_inspections_brief_names_the_open_lines_and_the_two_fields(self) -> None:
        point, _ = self.refuted()
        lines = self.inspect(point).brief.splitlines()
        named = [text for text in lines if text.startswith("- DSC-")]
        self.assertEqual(len(named), 1, "the one open line is named")
        line = named[0]
        self.assertIn(self._FINDING.description, line)
        self.assertIn("Rework cited: none", line)
        guidance = " ".join(lines)
        fields = ('"buy_back"', '"root_cause"', '"corrective_action"', '"stop"')
        for field in (*fields, "unclear-procedure", "scope-change"):
            with self.subTest(field=field):
                self.assertIn(field, guidance)

    def test_a_first_inspections_brief_names_no_buy_back(self) -> None:
        self.hang()
        brief = self.inspect(_hang_point(self.tag.tag_id)).brief
        self.assertNotIn("buy_back", brief)


if __name__ == "__main__":
    unittest.main()
