"""The work-package Layer-2 writers: RO-5 tranche 1.

`docs/governance/harbor-ro5-work-packages.md`: a package moves `initiated`,
`frozen`, `commenced`, `accepted`, `closed` one step at a time (ruling 5 as
amended 2026-10-28); a freeze carries the risk note, the reviewer's receipt, a
baseline at the catalog's revisions and the operator's approval of every
alteration; a close carries Gate 5's attestor and decision, the residual risk
and every alteration accounted. A change names its rung on the ladder, the
approver the rung requires and what it supersedes (amendments 3 and 4).
"""

import json
import unittest
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, override

from gzkit.events import (
    BaselinedReq,
    DiscrepancyRecordedEvent,
    OrderTransitionedEvent,
    WorkPackageChangedEvent,
    WorkPackageIssueClosedEvent,
    WorkPackageTransitionedEvent,
    parse_typed_event,
)
from gzkit.ledger import Ledger, ledger_row
from gzkit.models.catalog import (
    Alteration,
    Catalog,
    CatalogReq,
    Criterion,
    Departure,
    Outcome,
    OutcomeSource,
    RepairReq,
    WorkPackage,
)
from gzkit.ontology.corpus import project_corpus
from gzkit.work_package_ledger import (
    ChangeRequest,
    IssueClosure,
    TransitionRequest,
    WorkPackageLedgerError,
    declared_modules,
    open_issues,
    record_work_package_change,
    record_work_package_issue_closed,
    record_work_package_transition,
    work_package_lane,
    work_package_state,
)
from tests.mx.inspected import sign_final, sign_points
from tests.test_order_ledger import _raised
from tests.test_tag_rows import seat_clear, seat_hang, seat_issue

_ALTERATION = Alteration(
    id="ALT-1", description="Rekey the matrix.", configuration_change="replaced"
)
_DEPARTURE = Departure(
    id="DFS-1",
    description="The closing test cannot run on Windows yet.",
    form="waiver",
    duration="temporary",
    clear_by="the Windows runner lands",
    req=None,
)


def _req(
    req_id: str = "REQ-0001-stamp", member_of: str = "OUT-0011-ses1-1", revision: int = 2
) -> CatalogReq:
    return CatalogReq(
        id=req_id,
        specialization="catalog",
        member_of=member_of,
        statement="A resumed session names its predecessor.",
        criteria=(
            Criterion(state_or_input="a handoff", required_outcome="named", evidence="a test"),
        ),
        kind="BEHAVIOR",
        revision=revision,
        derives_from=("FR-001",),
        applies_to=(),
        significant=False,
        decided_by=None,
    )


def _outcome(code: str) -> Outcome:
    return Outcome(
        id=f"OUT-{int(code[3:].replace('.', '')):04d}-{code.lower().replace('.', '-')}",
        code=code,
        capability=code.partition(".")[0],
        source=OutcomeSource(door="operator", record="2026-12-18T09:00:00.000000+00:00"),
        modules=("src/",),
        specification=None,
        statement="The operator can resume a session.",
        owner="g0",
        user_facing=False,
        governed_by=(),
        depends_on=(),
        feature=None,
        retired=False,
    )


def _package(wp_id: str, kind: str = "work") -> WorkPackage:
    delivery = kind == "work"
    return WorkPackage(
        id=wp_id,
        kind=kind,  # ty: ignore[invalid-argument-type]
        outcome="OUT-0011-ses1-1" if delivery else None,
        issues=() if delivery else (1183,),
        lane=None if delivery else "lite",
        initial_conditions="NA",
        procedure="Task cards one and two.",
        test_and_inspection="REQ-0001-stamp at revision 2.",
        system_restoration="NA",
        oqe=(),
        alterations=(_ALTERATION,),
        departures=(_DEPARTURE,),
    )


def _repair_req() -> RepairReq:
    return RepairReq(
        id="REQ-0003-other",
        specialization="repair",
        held_on="RP-0002-astral",
        problem_report=1183,
        statement="The toolchain pin holds again.",
        criteria=(Criterion(state_or_input="a sync", required_outcome="pinned", evidence="t"),),
        kind="BEHAVIOR",
        revision=2,
    )


def _catalog() -> Catalog:
    astral = _package("RP-0002-astral", "repair").model_copy(update={"issues": (1183, 1184)})
    return Catalog(
        families=(),
        outcomes=(_outcome("SES1.1"), _outcome("SES2.1")),
        reqs=(_req(), _req("REQ-0002-import", member_of="OUT-0021-ses2-1"), _repair_req()),
        work_packages=(_package("WP-0001-resume"), astral),
    )


def _rows(ledger_path: Path) -> list[dict[str, object]]:
    if not ledger_path.is_file():
        return []
    lines = ledger_path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


_FREEZE = {
    "baseline": (BaselinedReq(req="REQ-0001-stamp", revision=2),),
    "risk_note": "Resume touches the handoff chain.",
    "review_receipt": "review-01",
    "approved_alterations": ("ALT-1",),
}
_CLOSE = {
    "attestor": "g0",
    "decision": "proceed",
    "residual_risk": "None known.",
    "configuration_changes": ("ALT-1",),
    "open_departures": ("DFS-1",),
}
#: A repair package's close is the operator's act, on their words (RP-12 ruling 225).
_REPAIR_CLOSE = {
    **{k: v for k, v in _CLOSE.items() if k != "decision"},
    "operator_text": "close the repair",
}
#: The operator's mark on the operator's rungs (RP-12 rulings 221 and 225).
_WORDS = {"attestor": "g0", "operator_text": "make the change"}
#: The coordinator's mark on pen and ink, the open MX session (RP-12 ruling 226).
_SESSION = "mx-session-1"
_PAYLOADS: dict[str, dict[str, object]] = {
    "initiated": {"operator_text": "start the resume package"},
    "frozen": _FREEZE,
    "commenced": {},
    "accepted": {},
    "closed": _CLOSE,
}
_LIFECYCLE = tuple(_PAYLOADS)


class _LedgerCase(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self._dir = TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = Path(self._dir.name) / "ledger.jsonl"
        self.ledger = Ledger(self.path)

    def move(self, to_state: str, **fields: object) -> WorkPackageTransitionedEvent:
        request = TransitionRequest.model_validate(
            {"work_package": "WP-0001-resume", "to_state": to_state, "evidence": "evt-1", **fields}
        )
        return record_work_package_transition(_catalog(), self.ledger, request)

    def walk_to(self, state: str, **fields: object) -> None:
        for step in _LIFECYCLE[: _LIFECYCLE.index(state) + 1]:
            self.move(step, **fields, **_PAYLOADS[step])

    def change(
        self, rung: str, *, stamped: bool = False, mx: str | None = _SESSION, **fields: object
    ) -> WorkPackageChangedEvent:
        """Book a change, the operator's words on their rungs unless the call names its own.

        ``mx`` is the open MX session the marker read returns, read only once the change's
        own refusals pass (RP-12 ruling 226).

        Returns:
            The event booked.

        """
        words = (
            {} if rung == "pen_and_ink" or {"attestor", "operator_text"} & set(fields) else _WORDS
        )
        request = ChangeRequest.model_validate(
            {
                "work_package": "WP-0001-resume",
                "rung": rung,
                "change": "Resequence cards.",
                **words,
                **fields,
            }
        )
        return record_work_package_change(
            _catalog(), self.ledger, request, stamped=stamped, read_session=lambda: mx
        )

    def assert_refused(self, call: object, **kwargs: object) -> None:
        before = _rows(self.path)
        raised = _raised(lambda: call(**kwargs))  # ty: ignore[not-callable]
        self.assertIsInstance(raised, WorkPackageLedgerError)
        self.assertEqual(_rows(self.path), before)


class TransitionTests(_LedgerCase):
    def test_a_package_with_no_event_is_not_initiated(self) -> None:
        self.assertIsNone(work_package_state(self.ledger, "WP-0001-resume"))

    def test_initiation_is_booked_on_the_operators_words(self) -> None:
        event = self.move("initiated", operator_text="start the resume package")
        (row,) = _rows(self.path)
        persisted = parse_typed_event(row)
        self.assertIsInstance(persisted, WorkPackageTransitionedEvent)
        self.assertEqual(persisted, event)  # the row, its committed ts included (GHI #1420)
        self.assertEqual(
            (event.id, event.from_state, event.to_state), ("WP-0001-resume", None, "initiated")
        )
        self.assertEqual(event.operator_text, "start the resume package")

    def test_initiation_without_the_operators_words_is_refused(self) -> None:
        self.assert_refused(self.move, to_state="initiated")

    def test_the_whole_lifecycle_walks_one_step_at_a_time(self) -> None:
        self.walk_to("closed")
        events = [parse_typed_event(row) for row in _rows(self.path)]
        moves = [e for e in events if isinstance(e, WorkPackageTransitionedEvent)]
        self.assertEqual(len(moves), len(events))  # every row is a transition
        self.assertEqual(
            [(e.from_state, e.to_state) for e in moves],
            list(zip((None, *_LIFECYCLE[:-1]), _LIFECYCLE, strict=True)),
        )
        self.assertEqual(work_package_state(self.ledger, "WP-0001-resume"), "closed")

    def test_a_skipped_or_backward_step_is_refused(self) -> None:
        self.assert_refused(self.move, to_state="frozen", **_FREEZE)
        self.walk_to("frozen")
        self.assert_refused(self.move, to_state="accepted")
        self.assert_refused(self.move, to_state="initiated", operator_text="again")

    def test_a_closed_package_moves_no_further(self) -> None:
        self.walk_to("closed")
        for state in _LIFECYCLE:
            with self.subTest(state=state):
                self.assert_refused(self.move, to_state=state, **_PAYLOADS[state])

    def test_a_package_the_store_lacks_is_refused(self) -> None:
        self.assert_refused(
            self.move, to_state="initiated", work_package="RP-0009-ghost", operator_text="x"
        )

    def test_a_field_the_target_state_does_not_carry_is_refused(self) -> None:
        self.assert_refused(self.move, to_state="initiated", operator_text="go", risk_note="early")
        self.walk_to("frozen")
        self.assert_refused(self.move, to_state="commenced", attestor="g0")

    def test_each_package_keeps_its_own_state(self) -> None:
        self.walk_to("frozen")
        self.move("initiated", work_package="RP-0002-astral", operator_text="start the repair")
        self.assertEqual(work_package_state(self.ledger, "WP-0001-resume"), "frozen")
        self.assertEqual(work_package_state(self.ledger, "RP-0002-astral"), "initiated")


class FreezeTests(_LedgerCase):
    @override
    def setUp(self) -> None:
        super().setUp()
        self.move("initiated", operator_text="start the resume package")

    def test_a_freeze_lacking_its_risk_note_or_receipt_is_refused(self) -> None:
        for missing in ("risk_note", "review_receipt"):
            with self.subTest(missing=missing):
                self.assert_refused(self.move, to_state="frozen", **{**_FREEZE, missing: " "})

    def test_a_delivery_freeze_carries_a_baseline(self) -> None:
        self.assert_refused(self.move, to_state="frozen", **{**_FREEZE, "baseline": ()})

    def test_the_baseline_holds_the_catalogs_revision_of_the_packages_own_outcome(self) -> None:
        for entry in (
            BaselinedReq(req="REQ-0001-stamp", revision=1),
            BaselinedReq(req="REQ-0009-stray", revision=1),
            BaselinedReq(req="REQ-0002-import", revision=2),
            # RP-12 ruling 45: a repair REQ is held on its repair package, never a delivery's.
            BaselinedReq(req="REQ-0003-other", revision=2),
        ):
            with self.subTest(entry=entry):
                self.assert_refused(
                    self.move, to_state="frozen", **{**_FREEZE, "baseline": (entry,)}
                )

    def test_every_planned_alteration_is_approved_at_freeze(self) -> None:
        for approved in ((), ("ALT-1", "ALT-2")):
            with self.subTest(approved=approved):
                self.assert_refused(
                    self.move, to_state="frozen", **{**_FREEZE, "approved_alterations": approved}
                )

    def test_the_freeze_event_carries_the_baseline_and_the_approvals(self) -> None:
        event = self.move("frozen", **_FREEZE)
        self.assertEqual(event.baseline, (BaselinedReq(req="REQ-0001-stamp", revision=2),))
        self.assertEqual(event.approved_alterations, ("ALT-1",))
        self.assertEqual(event.review_receipt, "review-01")


class _RepairCase(_LedgerCase):
    """An initiated repair package, its orders booked on this test's own ledger."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.move("initiated", work_package="RP-0002-astral", operator_text="start the repair")

    def book_order(self, order: str, to_state: str, **fields: object) -> None:
        """Book one order move on this test's own ledger, as the order writer would."""
        package = fields.pop("package", "RP-0002-astral")
        event = OrderTransitionedEvent.model_validate(
            {"event": "order_transitioned", "id": order, "order": order,
             "work_package": package, "to_state": to_state, "evidence": "e", **fields}
        )  # fmt: skip
        self.ledger.append(ledger_row(event))

    def close(self) -> WorkPackageTransitionedEvent:
        return self.move("closed", work_package="RP-0002-astral", **_REPAIR_CLOSE)

    def withdraw_an_order(self, order: str = "RO-0001-x") -> None:
        self.book_order(order, "opened", operator_text="open it")
        self.book_order(order, "closed", decision="terminate", attestor="g0",
                        attestation_text="withdraw it")  # fmt: skip


class RepairLifecycleTests(_RepairCase):
    """RP-12 ruling 44: a repair package moves only initiated -> closed; ruling 62 its close."""

    def test_the_run_states_are_refused_and_name_the_orders_verb(self) -> None:
        for to_state, verb, payload in (
            ("frozen", "freeze", {**_FREEZE, "baseline": ()}),
            ("commenced", "commence", {}),
            ("accepted", "accept", {}),
        ):
            with self.subTest(to_state=to_state):
                before = _rows(self.path)
                with self.assertRaisesRegex(WorkPackageLedgerError, f"gz wp order {verb}"):
                    self.move(to_state, work_package="RP-0002-astral", **payload)
                self.assertEqual(_rows(self.path), before)
        self.assertEqual(work_package_state(self.ledger, "RP-0002-astral"), "initiated")

    def test_a_hung_tag_on_any_order_holds_the_close_and_is_named(self) -> None:
        """Refusal 6 and ruling 30: the package does not close over a tag still hung."""
        self.withdraw_an_order()
        self.withdraw_an_order("RO-0002-y")
        cleared = seat_issue(self.ledger, 1, order="RO-0001-x")
        seat_hang(self.ledger, 1, order="RO-0001-x")
        seat_clear(self.ledger, 1, order="RO-0001-x")
        hung = seat_issue(self.ledger, 2, order="RO-0002-y")
        seat_hang(self.ledger, 2, order="RO-0002-y")
        before = _rows(self.path)
        raised = _raised(self.close)
        self.assertIsInstance(raised, WorkPackageLedgerError)
        # output-contract: the refusal names the hung tag and its order, not the cleared one
        self.assertIn(f"{hung} (RO-0002-y)", str(raised))
        self.assertNotIn(cleared, str(raised))
        self.assertEqual(_rows(self.path), before)

    def test_an_open_inspectors_line_on_any_order_holds_the_close_and_is_named(self) -> None:
        """Rulings 263 and 282: an inspector's line holds the package's close (O6 finding 3)."""
        # given every order closed and an inspector's line left open on one of them
        self.withdraw_an_order()
        line = DiscrepancyRecordedEvent.model_validate(
            {"event": "discrepancy_recorded", "id": "DSC-0001-hook",
             "discrepancy_id": "DSC-0001-hook",
             "order": "RO-0001-x", "work_package": "RP-0002-astral",
             "grade": "blocks-return-to-service", "source": "inspector-rejection",
             "description": "The hook still fires.", "mx_session_id": _SESSION,
             "dispatch_id": "D-00000000000000a1", "point": "TAG-0001-hook/clear",
             "review_id": "a" * 64, "finding_id": "F-1"}
        )  # fmt: skip
        self.ledger.append(ledger_row(line))
        before = _rows(self.path)
        # when the package is closed
        raised = _raised(self.close)
        # then the close is refused, names the line and its clear, and books nothing
        self.assertIsInstance(raised, WorkPackageLedgerError)
        self.assertIn("DSC-0001-hook (RO-0001-x)", str(raised))
        self.assertIn("gz wp discrepancy clear", str(raised))
        self.assertEqual(_rows(self.path), before)

    def test_the_hung_tag_refusal_names_the_clear_as_its_recovery(self) -> None:
        """Rulings 30 and 171: a carry ends at the tag's clear, so the refusal names the clear."""
        self.withdraw_an_order()
        seat_issue(self.ledger, 1, order="RO-0001-x")
        seat_hang(self.ledger, 1, order="RO-0001-x")
        raised = _raised(self.close)
        self.assertIsInstance(raised, WorkPackageLedgerError)
        # output-contract: the recovery is the paused order's clear, each step runnable as named
        for step in (
            "gz wp tag authorize <TAG-id>",
            "--order <order-id> --role Restoration",
            "gz wp tag clear <TAG-id> --dispatch D-<id> --position-found <position>",
            "ruling 187",
        ):
            self.assertIn(step, str(raised))

    def test_every_tag_cleared_lets_the_close_pass(self) -> None:
        """Refusal 6: with each hung tag cleared, the package closes."""
        self.withdraw_an_order()
        seat_issue(self.ledger, 1, order="RO-0001-x")
        seat_hang(self.ledger, 1, order="RO-0001-x")
        seat_clear(self.ledger, 1, order="RO-0001-x")
        sign_points(self.ledger, "RO-0001-x", None)
        self.assertEqual(self.close().to_state, "closed")

    def test_an_unsigned_point_holds_the_close_and_is_named(self) -> None:
        """Ruling 249: nothing returns to service with an uninspected point."""
        self.withdraw_an_order()
        tag = seat_issue(self.ledger, 1, order="RO-0001-x")
        seat_hang(self.ledger, 1, order="RO-0001-x")
        seat_clear(self.ledger, 1, order="RO-0001-x")
        sign_points(self.ledger, "RO-0001-x", "hang")
        refusal = _raised(self.close)
        self.assertIsInstance(refusal, WorkPackageLedgerError)
        self.assertIn(f"{tag}/clear", str(refusal))
        self.assertNotIn(f"{tag}/hang", str(refusal))

    def test_another_packages_hung_tag_does_not_hold_the_close(self) -> None:
        """Ruling 30: the close reads the tags its own orders hung."""
        self.withdraw_an_order()
        self.book_order("RO-0009-y", "opened", package="WP-0001-resume", operator_text="open it")
        seat_issue(self.ledger, 1, order="RO-0009-y")
        seat_hang(self.ledger, 1, order="RO-0009-y")
        self.assertEqual(self.close().to_state, "closed")

    def test_another_packages_open_order_does_not_hold_the_close(self) -> None:
        """Ruling 62: a repair package's close reads its own orders alone."""
        self.withdraw_an_order()
        self.book_order("RO-0009-y", "opened", package="WP-0001-resume", operator_text="open it")
        closed = []
        self.assertIsNone(_raised(lambda: closed.append(self.close())))
        self.assertEqual(closed[0].order_decisions, {"RO-0001-x": "terminate"})

    def test_a_package_with_no_closed_order_does_not_close(self) -> None:
        """Ruling 79: Gate 5 is recorded somewhere, so at least one order has closed."""
        before = _rows(self.path)
        with self.assertRaisesRegex(WorkPackageLedgerError, "ruling 79"):
            self.close()
        self.assertEqual(_rows(self.path), before)

    def test_the_close_follows_initiation_and_keeps_the_payload(self) -> None:
        """Rulings 62 and 76: the payload stays, less a Gate 5 decision of its own."""
        self.withdraw_an_order()
        event = self.close()
        self.assertEqual((event.from_state, event.to_state), ("initiated", "closed"))
        self.assertEqual((event.attestor, event.decision), ("g0", None))
        self.assertEqual(event.configuration_changes, ("ALT-1",))
        self.assertEqual(event.open_departures, ("DFS-1",))
        self.assertEqual(event.lane, "lite")

    def test_the_close_records_the_operators_words(self) -> None:
        """RP-12 rulings 32 and 225: the repair close is the operator's act, on their words."""
        self.withdraw_an_order()
        self.assertEqual(self.close().operator_text, "close the repair")

    def test_the_close_stores_the_operators_words_stripped(self) -> None:
        self.withdraw_an_order()
        fields = {**_REPAIR_CLOSE, "attestor": " g0 ", "operator_text": "  close the repair "}
        event = self.move("closed", work_package="RP-0002-astral", **fields)
        self.assertEqual((event.attestor, event.operator_text), ("g0", "close the repair"))

    def test_the_close_without_the_operators_words_is_refused(self) -> None:
        self.withdraw_an_order()
        for words in ({}, {"operator_text": "  "}):
            with self.subTest(words=words):
                fields = {k: v for k, v in _REPAIR_CLOSE.items() if k != "operator_text"}
                self.assert_refused(
                    self.move, to_state="closed", work_package="RP-0002-astral", **fields, **words
                )

    def test_the_close_still_needs_its_attestor_and_every_alteration(self) -> None:
        for missing in ("attestor", "residual_risk", "configuration_changes"):
            with self.subTest(missing=missing):
                fields = {k: v for k, v in _REPAIR_CLOSE.items() if k != missing}
                self.assert_refused(
                    self.move, to_state="closed", work_package="RP-0002-astral", **fields
                )

    def test_a_repair_close_books_no_gate_5_decision_of_its_own(self) -> None:
        """Ruling 76: Gate 5 sits at the order (ruling 30)."""
        with self.assertRaisesRegex(WorkPackageLedgerError, "rulings 30 and 76"):
            self.move("closed", work_package="RP-0002-astral", **_CLOSE)

    def test_the_close_waits_for_every_order_and_records_their_decisions(self) -> None:
        """Ruling 76: the package closes once each order is closed, reading its Gate 5."""
        self.book_order("RO-0001-x", "opened", operator_text="open it")
        self.book_order("RO-0002-y", "opened", operator_text="open it")
        self.book_order("RO-0002-y", "closed", decision="terminate", attestor="g0",
                        attestation_text="withdraw it")  # fmt: skip
        before = _rows(self.path)
        refused = _raised(self.close)
        self.assertIsInstance(refused, WorkPackageLedgerError)
        self.assertIn("RO-0001-x", str(refused))
        self.assertEqual(_rows(self.path), before)
        self.book_order("RO-0001-x", "closed", decision="terminate", attestor="g0",
                        attestation_text="withdraw it too")  # fmt: skip
        self.assertEqual(
            self.close().order_decisions, {"RO-0001-x": "terminate", "RO-0002-y": "terminate"}
        )

    def test_the_close_lists_the_reqs_a_proceed_holds(self) -> None:
        """Ruling 78: each REQ at the revision a proceed-closed order froze it."""
        frozen = {"baseline": [{"req": "REQ-0003-other", "revision": 2}], "risk_note": "r",
                  "review_receipt": "v"}  # fmt: skip
        self.book_order("RO-0001-x", "opened", operator_text="open it")
        self.book_order("RO-0001-x", "frozen", **frozen)
        self.book_order("RO-0001-x", "closed", decision="proceed", attestor="g0",
                        attestation_text="it holds", residual_risk="none")  # fmt: skip
        self.book_order("RO-0002-y", "opened", operator_text="open it")
        self.book_order("RO-0002-y", "closed", decision="terminate", attestor="g0",
                        attestation_text="withdraw it")  # fmt: skip
        proceed = {"decision": "proceed", "attestor": "g0", "attestation_text": "it holds",
                   "residual_risk": "none"}  # fmt: skip
        self.book_order("RO-0003-z", "opened", operator_text="open it")  # the same REQ again
        self.book_order("RO-0003-z", "frozen", **frozen)
        self.book_order("RO-0003-z", "closed", **proceed)
        elsewhere = {**frozen, "baseline": [{"req": "REQ-0009-stray", "revision": 1}]}
        self.book_order("RO-0004-w", "opened", package="WP-0001-resume", operator_text="open it")
        self.book_order("RO-0004-w", "frozen", package="WP-0001-resume", **elsewhere)
        self.book_order("RO-0004-w", "closed", package="WP-0001-resume", **proceed)
        # a proceed closed each frozen order on its final inspection (rulings 267 and 273)
        for order in ("RO-0001-x", "RO-0003-z"):
            sign_final(self.ledger, order)
        self.assertEqual(self.close().held_reqs, ("REQ-0003-other@2",))


class SealedFootprintTests(_LedgerCase):
    """Ruling 56: the sealed footprint grows by a change order after the seal, and nothing else."""

    def test_a_change_order_after_the_seal_adds_its_paths(self) -> None:
        self.walk_to("frozen")
        self.change(
            "change_order", superseded="x", work_stopped=True,
            modules=("src/new.py",),
        )  # fmt: skip
        self.assertEqual(declared_modules(self.ledger, _package("WP-0001-resume")), ("src/new.py",))

    def test_a_change_on_another_rung_adds_nothing_to_the_seal(self) -> None:
        self.walk_to("frozen")
        self.change("attachment", modules=("src/stray.py",))
        self.assertEqual(declared_modules(self.ledger, _package("WP-0001-resume")), ())


class CloseTests(_LedgerCase):
    @override
    def setUp(self) -> None:
        super().setUp()
        self.walk_to("accepted")

    def test_a_close_needs_gate_5s_attestor_decision_and_residual(self) -> None:
        for missing in ("attestor", "decision", "residual_risk"):
            with self.subTest(missing=missing):
                fields = {k: v for k, v in _CLOSE.items() if k != missing}
                self.assert_refused(self.move, to_state="closed", **fields)

    def test_every_alteration_is_accounted_and_only_held_departures_named_open(self) -> None:
        for alteration in ({"configuration_changes": ()}, {"open_departures": ("DFS-9",)}):
            with self.subTest(alteration=alteration):
                self.assert_refused(self.move, to_state="closed", **{**_CLOSE, **alteration})

    def test_a_delivery_close_takes_no_operator_words(self) -> None:
        """RP-12 rulings 76 and 225: a work package's close is unchanged until RP-14."""
        self.assert_refused(
            self.move, to_state="closed", **_CLOSE, operator_text="close it"
        )  # fmt: skip

    def test_the_close_records_the_decision_and_the_open_departures(self) -> None:
        event = self.move("closed", **_CLOSE)
        self.assertEqual((event.attestor, event.decision), ("g0", "proceed"))
        self.assertEqual(event.open_departures, ("DFS-1",))

    def test_the_close_records_the_lane_the_writer_derives(self) -> None:
        event = self.move("closed", **_CLOSE)
        self.assertEqual(event.lane, "lite")
        with self.assertRaises(ValueError):  # the caller never supplies the lane
            TransitionRequest.model_validate(
                {"work_package": "WP-0001-resume", "to_state": "closed", "evidence": "e",
                 "lane": "heavy", **_CLOSE}
            )  # fmt: skip


class LaneTests(unittest.TestCase):
    """Ruling 4 and decision 10: a delivery lane is its outcome's; a repair lane is stored."""

    def test_a_delivery_package_is_heavy_exactly_when_its_outcome_is_user_facing(self) -> None:
        for user_facing, lane in ((False, "lite"), (True, "heavy")):
            with self.subTest(user_facing=user_facing):
                outcome = _outcome("SES1.1").model_copy(update={"user_facing": user_facing})
                catalog = _catalog().model_copy(update={"outcomes": (outcome, _outcome("SES2.1"))})
                self.assertEqual(work_package_lane(catalog, "WP-0001-resume"), lane)

    def test_a_repair_package_reads_its_stored_lane(self) -> None:
        heavy = _catalog().work_packages[1].model_copy(update={"lane": "heavy"})
        catalog = _catalog().model_copy(
            update={"work_packages": (_catalog().work_packages[0], heavy)}
        )
        self.assertEqual(work_package_lane(catalog, "RP-0002-astral"), "heavy")


class ChangeTests(_LedgerCase):
    @override
    def setUp(self) -> None:
        super().setUp()
        self.move("initiated", operator_text="start the resume package")

    def test_pen_and_ink_is_the_coordinators_and_keeps_what_it_supersedes(self) -> None:
        event = self.change("pen_and_ink", superseded="Cards two, one.")
        (_, row) = _rows(self.path)
        persisted = parse_typed_event(row)
        self.assertIsInstance(persisted, WorkPackageChangedEvent)
        self.assertEqual(persisted, event)  # the row, its committed ts included (GHI #1420)
        self.assertEqual((event.rung, event.approver), ("pen_and_ink", "coordinator"))
        self.assertEqual(event.superseded, "Cards two, one.")
        self.assert_refused(self.change, rung="pen_and_ink")


class TheRungDecidesWhoApproves(_LedgerCase):
    """RP-12 rulings 221 and 226: the approver is read from the rung, never typed.

    The operator's five rungs take the attestor and the operator's words verbatim, fail
    closed when either is blank, are refused on a subagent's stamped call and record the
    words; pen and ink is the coordinator's, marked with the open MX session's id, refused
    with no session open, carrying the operator's words, or on a subagent's stamped call.
    """

    _OPERATORS: tuple[tuple[str, dict[str, Any]], ...] = (
        ("change_order", {"superseded": "x", "work_stopped": True}),
        ("attachment", {}),
        ("supplement", {"supplement": "RP-0002-astral"}),
        ("alteration", {"item": "ALT-1"}),
        ("departure", {"item": "DFS-1"}),
    )

    @override
    def setUp(self) -> None:
        super().setUp()
        self.move("initiated", operator_text="start the resume package")

    def test_the_operators_five_rungs_record_the_attestor_and_their_words(self) -> None:
        for rung, fields in self._OPERATORS:
            with self.subTest(rung=rung):
                event = self.change(rung, attestor=" g0 ", operator_text=" do it ", **fields)
                self.assertEqual(
                    (event.approver, event.attestor, event.operator_text, event.mx_session_id),
                    ("operator", "g0", "do it", None),
                )

    def test_an_operators_rung_without_both_marks_is_refused(self) -> None:
        for rung, fields in self._OPERATORS:
            for words in (
                {"attestor": None, "operator_text": None},
                {"attestor": "g0", "operator_text": "  "},
                {"attestor": " ", "operator_text": "do it"},
            ):
                with self.subTest(rung=rung, words=words):
                    self.assert_refused(self.change, rung=rung, **words, **fields)

    def test_an_operators_rung_on_a_subagents_stamped_call_is_refused(self) -> None:
        for rung, fields in self._OPERATORS:
            with self.subTest(rung=rung):
                self.assert_refused(self.change, rung=rung, stamped=True, **fields)

    def test_pen_and_ink_records_the_open_mx_session_and_no_words(self) -> None:
        event = self.change("pen_and_ink", superseded="x", mx=f" {_SESSION} ")
        self.assertEqual(
            (event.approver, event.mx_session_id, event.attestor, event.operator_text),
            ("coordinator", _SESSION, None, None),
        )

    def test_pen_and_ink_with_no_mx_session_open_is_refused(self) -> None:
        for mx in (None, " "):
            with self.subTest(mx=mx):
                self.assert_refused(self.change, rung="pen_and_ink", superseded="x", mx=mx)

    def test_pen_and_ink_carrying_the_operators_words_is_refused(self) -> None:
        self.assert_refused(self.change, rung="pen_and_ink", superseded="x", **_WORDS)

    def test_pen_and_ink_on_a_subagents_stamped_call_is_refused(self) -> None:
        self.assert_refused(self.change, rung="pen_and_ink", superseded="x", stamped=True)

    def test_a_stamped_call_is_refused_before_any_other_refusal(self) -> None:
        """A subagent's call is refused first, whatever else the change gets wrong."""
        cases: tuple[dict[str, Any], ...] = (
            {"rung": "attachment", "attestor": None, "operator_text": None},
            {"rung": "pen_and_ink"},
            {"rung": "engineering_order"},
            {"rung": "attachment", "work_package": "RP-0002-astral"},
        )
        for fields in cases:
            with self.subTest(fields=fields):
                raised = _raised(partial(self.change, stamped=True, **fields))
                self.assertIsInstance(raised, WorkPackageLedgerError)
                self.assertIn("stamped as a subagent's", str(raised))

    def test_the_marker_is_read_only_once_the_changes_own_refusals_pass(self) -> None:
        """Ruling 226 read as ruling 214's path: the writer's refusals answer first."""
        reads: list[None] = []

        def session() -> str:
            reads.append(None)
            return _SESSION

        refused = ChangeRequest(work_package="WP-0001-resume", rung="pen_and_ink", change="c")
        raised = _raised(
            lambda: record_work_package_change(
                _catalog(), self.ledger, refused, read_session=session
            )
        )
        self.assertIn("keeps the content it supersedes", str(raised))
        self.assertEqual(reads, [], "a refused change reads no marker")
        booked = refused.model_copy(update={"superseded": "x"})
        record_work_package_change(_catalog(), self.ledger, booked, read_session=session)
        self.assertEqual(len(reads), 1)

    def test_the_request_takes_no_typed_approver(self) -> None:
        with self.assertRaises(ValueError):
            ChangeRequest.model_validate(
                {"work_package": "WP-0001-resume", "rung": "attachment", "change": "c",
                 "approver": "operator", **_WORDS}
            )  # fmt: skip

    def test_a_row_booked_before_task_4_carries_the_approver_alone_and_parses(self) -> None:
        row = {"event": "work_package_changed", "id": "WP-0001-resume",
               "work_package": "WP-0001-resume", "rung": "attachment", "approver": "operator",
               "change": "c"}  # fmt: skip
        event = WorkPackageChangedEvent.model_validate(row)
        self.assertEqual((event.approver, event.attestor), ("operator", None))

    def test_a_stored_mark_its_approver_does_not_carry_is_refused(self) -> None:
        row = {"event": "work_package_changed", "id": "WP-0001-resume",
               "work_package": "WP-0001-resume", "change": "c"}  # fmt: skip
        for fields in (
            {"rung": "attachment", "approver": "operator", "attestor": "g0"},
            {"rung": "pen_and_ink", "approver": "coordinator", **_WORDS},
            {"rung": "attachment", "approver": "operator", "mx_session_id": _SESSION},
        ):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                WorkPackageChangedEvent.model_validate({**row, **fields})


class ChangeLadderTests(_LedgerCase):
    @override
    def setUp(self) -> None:
        super().setUp()
        self.move("initiated", operator_text="start the resume package")

    def test_a_change_order_stops_work_and_nothing_else_does(self) -> None:
        self.assert_refused(self.change, rung="change_order", superseded="x")
        self.assert_refused(self.change, rung="attachment", work_stopped=True)
        event = self.change("change_order", superseded="x", work_stopped=True)
        self.assertTrue(event.work_stopped)

    def test_a_supplement_names_another_package_the_store_holds(self) -> None:
        for supplement in (None, "WP-0001-resume", "RP-0009-ghost"):
            with self.subTest(supplement=supplement):
                self.assert_refused(self.change, rung="supplement", supplement=supplement)
        event = self.change("supplement", supplement="RP-0002-astral")
        self.assertEqual(event.supplement, "RP-0002-astral")

    def test_a_departure_copies_its_form_duration_and_clear_by_from_the_store(self) -> None:
        event = self.change("departure", item="DFS-1")
        self.assertEqual(
            (event.form, event.duration, event.clear_by),
            ("waiver", "temporary", "the Windows runner lands"),
        )
        self.assert_refused(self.change, rung="departure", item="DFS-9")

    def test_an_alteration_names_one_the_package_plans(self) -> None:
        self.assertEqual(self.change("alteration", item="ALT-1").item, "ALT-1")
        self.assert_refused(self.change, rung="alteration", item="ALT-9")
        self.assert_refused(self.change, rung="attachment", item="ALT-1")

    def test_an_unknown_rung_is_refused(self) -> None:
        self.assert_refused(self.change, rung="engineering_order")

    def test_no_change_before_initiation_or_after_close(self) -> None:
        request = ChangeRequest(work_package="RP-0002-astral", rung="attachment", change="Add.")
        with self.assertRaises(WorkPackageLedgerError):
            record_work_package_change(_catalog(), self.ledger, request)
        for step in _LIFECYCLE[1:]:
            self.move(step, **_PAYLOADS[step])
        self.assert_refused(self.change, rung="attachment")


class IssueClosedTests(_LedgerCase):
    """Ruling 10: an issue's close is recorded against its repair package, never closing it."""

    @override
    def setUp(self) -> None:
        super().setUp()
        request = TransitionRequest(
            work_package="RP-0002-astral", to_state="initiated", evidence="e", operator_text="go"
        )
        record_work_package_transition(_catalog(), self.ledger, request)

    def close_issue(self, **fields: object) -> WorkPackageIssueClosedEvent:
        closure = IssueClosure.model_validate(
            {"work_package": "RP-0002-astral", "issue": 1183, "commit": "abc1234",
             "reviewer": "spec-reviewer", **fields}
        )  # fmt: skip
        return record_work_package_issue_closed(_catalog(), self.ledger, closure)

    def test_the_close_is_booked_with_its_fix_and_reviewer(self) -> None:
        event = self.close_issue()
        (_, row) = _rows(self.path)
        persisted = parse_typed_event(row)
        self.assertIsInstance(persisted, WorkPackageIssueClosedEvent)
        self.assertEqual(persisted, event)  # the row, its committed ts included (GHI #1420)
        self.assertEqual(
            (event.issue, event.commit, event.reviewer), (1183, "abc1234", "spec-reviewer")
        )
        self.assertEqual(open_issues(_catalog(), self.ledger, "RP-0002-astral"), (1184,))

    def test_the_last_issue_closed_leaves_the_package_in_its_state(self) -> None:
        self.close_issue()
        self.close_issue(issue=1184)
        self.assertEqual(open_issues(_catalog(), self.ledger, "RP-0002-astral"), ())
        self.assertEqual(work_package_state(self.ledger, "RP-0002-astral"), "initiated")

    def test_an_issue_the_package_does_not_carry_is_refused(self) -> None:
        self.assert_refused(self.close_issue, issue=7)

    def test_an_issue_is_closed_against_its_package_once(self) -> None:
        self.close_issue()
        self.assert_refused(self.close_issue)

    def test_the_fix_and_the_reviewer_are_named(self) -> None:
        self.assert_refused(self.close_issue, commit=" ")
        self.assert_refused(self.close_issue, reviewer="")

    def test_a_delivery_package_carries_no_issue(self) -> None:
        self.move("initiated", operator_text="go")
        self.assert_refused(self.close_issue, work_package="WP-0001-resume")

    def test_a_package_not_live_takes_no_issue_close(self) -> None:
        fresh = TemporaryDirectory()
        self.addCleanup(fresh.cleanup)
        ledger = Ledger(Path(fresh.name) / "ledger.jsonl")
        closure = IssueClosure(
            work_package="RP-0002-astral", issue=1183, commit="abc1234", reviewer="r"
        )
        with self.assertRaises(WorkPackageLedgerError):
            record_work_package_issue_closed(_catalog(), ledger, closure)


class CorpusTests(_LedgerCase):
    def test_the_corpus_projection_accounts_for_both_events(self) -> None:
        self.walk_to("frozen")
        self.change("attachment")
        fidelity = project_corpus(self.ledger).fidelity
        self.assertTrue(fidelity.complete, fidelity)


if __name__ == "__main__":
    unittest.main()
