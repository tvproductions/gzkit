"""The inspector's findings and the buy-back (RP-12 O6 task 3).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: a refuted (I) review's import
books each finding as an inspector's line graded blocks return to service (rulings 251 and
256) and the inspector's deficiency stop on the point's order from its bound QAI dispatch
(ruling 252), the stop admitting its own order's rework and holding every other act; the
buy-back is the accepted re-inspection named on `gz wp unblock`, its mark the review's
bound QAI dispatch (ruling 253), its lines and entries a typed `buy_back` (ruling 255),
cleared by it alone (ruling 251); a refuted re-inspection may carry a typed `stop`
(ruling 257), which its import escalates to the operator on the standing deficiency
(ruling 258).
"""

import json
import os
import stat
from contextlib import contextmanager
from itertools import starmap
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar
from unittest import mock

from gzkit import work_package_run
from gzkit.acceptance import BuyBack
from gzkit.acceptance_store import record_review
from gzkit.arb.paths import receipts_root
from gzkit.commands.wp_discrepancy import _cleared_line
from gzkit.config import GzkitConfig
from gzkit.events import (
    DiscrepancyRecordedEvent,
    OrderTransitionedEvent,
    WorkPackageBlockedEvent,
    WorkPackageUnblockedEvent,
)
from gzkit.ledger import Ledger, ledger_row
from gzkit.ledger_events import acceptance_recorded_event
from gzkit.models.catalog import load_catalog
from gzkit.mx import inspection
from gzkit.mx.discrepancies import DiscrepancyClear, record_discrepancy_clear
from gzkit.mx.entries import EntryBook, EntryError, record_entry_book
from gzkit.mx.inspection import (
    InspectionError,
    InspectRequest,
    compose_brief,
    record_inspection_dispatch,
)
from gzkit.mx.inspection_points import owed_points, review_id, signed_points
from gzkit.mx.record_rows import discrepancy_list, open_inspector_lines
from gzkit.mx.reinspection import (
    ReinspectionBarredError,
    ReinspectionTerms,
    reinspection_terms,
)
from gzkit.work_package_fence import fenced_packages
from gzkit.work_package_ledger import WorkPackageLedgerError, holds, standing_stop
from gzkit.work_package_run import (
    UnblockRequest,
    record_dispatch_void,
    record_work_package_unblock,
)
from tests import test_inspection, test_tag_out
from tests.commands.test_wp_acceptance import _rewritten
from tests.commands.test_wp_order_acceptance import _ReviewTierCase, _under
from tests.commands.test_wp_order_run import _ORDER, _PACKAGE
from tests.mx.inspected import inspection_receipt
from tests.test_order_ledger import _raised
from tests.test_stop_record import (
    OPERATOR_WORDS,
    FakeCommits,
    amending_commit,
    seat_change_order,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Generator

_SESSION = "mx-20261129-task3"
_TAG_ORDER = test_tag_out._ORDER
_FINDING = {
    "id": "F-1 Isolation leaks",
    "kind": "counterexample",
    "description": "The hook still fires while the tag says off.",
}

_SECOND_FINDING = {
    "id": "F-2 Tag ignored",
    "kind": "counterexample",
    "description": "The off tag is not read at registration.",
}


def _bought(
    line: str,
    *entries: str,
    root_cause: str = "The hook was registered before the tag was read.",
    corrective_action: str = "Read the tag before registering the hook.",
) -> dict[str, Any]:
    """One `buy_back` item: the line, the entries citing it and the inspector's judgment (262)."""
    return {
        "discrepancy_id": line,
        "entry_ids": list(entries),
        "root_cause": root_cause,
        "corrective_action": corrective_action,
    }


@contextmanager
def _fsync_failing_once_written(path: Path, rows: int) -> Generator[None]:
    """Fail the ledger FILE's barrier that makes its *rows*-th row durable, as a full disk would.

    The act's last row is the one the failure lands on: an act booked as one write takes
    one barrier, holding all its rows, so that barrier fails and the act books nothing; an
    act booked row by row has made its earlier rows durable by then, and they stay. Only
    a regular file's barrier is judged, never the directory entry's, and only once, so
    the retry the test makes after the context meets a sound disk.
    """
    real = os.fsync
    fired = False

    def fsync(fd: int) -> None:
        nonlocal fired
        if not fired and stat.S_ISREG(os.fstat(fd).st_mode):
            held = len(path.read_text(encoding="utf-8").splitlines()) if path.exists() else 0
            if held >= rows:
                fired = True
                raise OSError(28, "No space left on device")
        real(fd)

    with mock.patch("gzkit.ledger.os.fsync", fsync):
        yield


class _Witnesses:
    """A hand-written fake of the clear's `ClearWitnesses` port; the ledger answers all here."""

    min_occurrences = 3
    separation_hours = 1.0

    def issue_state(self, number: int) -> str | None:
        return "open"

    def resolve_cite(self, cite: str) -> None:
        return None


class _FindingsCase(_ReviewTierCase):
    """A commenced repair order whose (I) point a QAI dispatch inspects."""

    _REINSPECT = "D-00000000000000b2"

    @property
    def ledger(self) -> Ledger:
        """A fresh reader each act, as each command opens one; another writer appends too."""
        return Ledger(Path(".gzkit") / "ledger.jsonl")

    def ledger_rows(self, event: str) -> list[dict[str, Any]]:
        return [row for row in self.rows(event) if row.get("order") == _ORDER]

    def booked(self) -> tuple[object, ...]:
        """What an import or a buy-back books: reviews, lines, stops, unblocks and clears."""
        return (
            self.booked_reviews(),
            self.rows("discrepancy_recorded"),
            self.rows("work_package_blocked"),
            self.rows("work_package_unblocked"),
            self.rows("discrepancy_cleared"),
        )

    def refusal(
        self, act: Callable[[], object], pins: str, error: type[ValueError] = ValueError
    ) -> str:
        """Run a refused act: its error pins `pins`, and nothing it books is written."""
        before = self.booked()
        raised = act()
        self.assertIsInstance(raised, error)
        message = " ".join(str(raised).split())
        self.assertIn(pins, message)
        self.assertEqual(self.booked(), before)
        return message

    def receipt(
        self, dispatch_id: str, verdict: str, findings: tuple[dict[str, str], ...] = (), **more: Any
    ) -> dict[str, object]:
        receipt = _under(
            inspection_receipt(self.held.input_digest, verdict=verdict, findings=findings),
            dispatch_id,
        )
        return _rewritten(receipt, **more) if more else receipt

    def import_review(self, receipt: dict[str, object], session: str | None = _SESSION) -> object:
        return _raised(
            lambda: record_review(self.root, _ORDER, receipt, read_session=lambda: session)
        )

    def refute(self, *findings: dict[str, str]) -> dict[str, object]:
        """Import a refuted inspection of the point under the first QAI dispatch."""
        self.seat_dispatch("QAI", self._QAI_ID)
        receipt = self.receipt(self._QAI_ID, "refuted", findings or (_FINDING,))
        self.assertIsNone(self.import_review(receipt))
        return receipt

    def line(self) -> str:
        return str(self.ledger_rows("discrepancy_recorded")[-1]["discrepancy_id"])

    def performer(self) -> str:
        payload = self.json_of(self.dispatch("--json"))
        return str(payload["dispatch_id"])

    def book_entry(self, dispatch_id: str, *lines: str) -> str:
        event = record_entry_book(
            self.ledger,
            EntryBook(
                slug="reisolate",
                dispatch=dispatch_id,
                description="Re-registered the hook off.",
                before="fires",
                after="silent",
                witness="uv run -m unittest tests.test_hook",
                discrepancies=lines,
            ),
            stamped_id=dispatch_id,
            mx_session_id=_SESSION,
        )
        return event.entry_id

    def reinspect(self, verdict: str = "accepted", **more: Any) -> str:
        """Import the accepted re-inspection of the point under a new QAI dispatch (241)."""
        self._minted = getattr(self, "_minted", 0) + 1
        dispatch_id = f"D-00000000000000{0xB1 + self._minted:x}"
        self.seat_dispatch("QAI", dispatch_id)
        self.last_qai = dispatch_id
        receipt = self.receipt(dispatch_id, verdict, **more)
        self.assertIsNone(self.import_review(receipt))
        return review_id(receipt)

    def buy_back(self, review: str | None, **fields: Any) -> object:
        stamped = bool(fields.pop("stamped", False))
        request = UnblockRequest(
            work_package=_PACKAGE, order=_ORDER, answer="buy-back", review=review, **fields
        )
        return _raised(
            lambda: record_work_package_unblock(
                load_catalog(self.root),
                self.ledger,
                request,
                stamped=stamped,
                mx_session_id=_SESSION,
            )
        )


class TheRefutedImportBooksItsFindings(_FindingsCase):
    """Rulings 251, 252 and 256: the import books the lines and the deficiency stop."""

    def test_each_finding_is_an_inspectors_line_blocking_return_to_service(self) -> None:
        second = {**_FINDING, "id": "F-2", "description": "The removal step is unreadable."}
        receipt = self.refute(_FINDING, second)
        lines = [
            DiscrepancyRecordedEvent.model_validate(row)
            for row in self.ledger_rows("discrepancy_recorded")
        ]
        self.assertEqual(len(lines), 2)
        for line, finding in zip(lines, (_FINDING, second), strict=True):
            self.assertEqual(
                (line.source, line.grade, line.description, line.finding_id),
                ("inspector-rejection", "blocks-return-to-service", finding["description"],
                 finding["id"]),
            )  # fmt: skip
            self.assertEqual(
                (line.point, line.review_id, line.dispatch_id, line.mx_session_id),
                (self._POINT, review_id(receipt), self._QAI_ID, _SESSION),
            )
        self.assertNotEqual(lines[0].discrepancy_id, lines[1].discrepancy_id)

    def test_the_import_books_one_deficiency_stop_from_the_qai_dispatch(self) -> None:
        self.refute()
        stops = [
            WorkPackageBlockedEvent.model_validate(r) for r in self.rows("work_package_blocked")
        ]
        self.assertEqual(len(stops), 1)
        stop = stops[0]
        self.assertEqual(
            (stop.trigger, stop.order, stop.reach, stop.resolver, stop.dispatch_id),
            ("inspector-deficiency", _ORDER, "order", "inspector", self._QAI_ID),
        )
        self.assertIn("--answer buy-back", stop.next_operator_action)

    def test_an_accepted_inspection_books_no_line_and_no_stop(self) -> None:
        self.seat_dispatch("QAI", self._QAI_ID)
        self.assertIsNone(self.import_review(self.receipt(self._QAI_ID, "accepted")))
        self.assertEqual(self.ledger_rows("discrepancy_recorded"), [])
        self.assertEqual(self.rows("work_package_blocked"), [])

    def test_with_no_mx_session_open_the_import_books_nothing(self) -> None:
        self.seat_dispatch("QAI", self._QAI_ID)
        receipt = self.receipt(self._QAI_ID, "refuted", (_FINDING,))
        self.refusal(lambda: self.import_review(receipt, None), "No MX session is open")

    def test_a_refuted_inspection_with_no_finding_is_refused(self) -> None:
        self.seat_dispatch("QAI", self._QAI_ID)
        before = self.booked_reviews()
        self.assertIsInstance(self.import_review(self.receipt(self._QAI_ID, "refuted")), ValueError)
        self.assertEqual(self.booked_reviews(), before)

    def test_another_stop_standing_on_the_order_refuses_the_import_whole(self) -> None:
        self.wp("block", _PACKAGE, "--trigger", "rework", "--order", _ORDER,
                "--reason", "R", "--next-action", "N")  # fmt: skip
        self.seat_dispatch("QAI", self._QAI_ID)
        receipt = self.receipt(self._QAI_ID, "refuted", (_FINDING,))
        pins = f"Order {_ORDER} is already blocked on the coordinator: one stop stands"
        self.refusal(lambda: self.import_review(receipt), pins, WorkPackageLedgerError)

    def test_the_review_verb_prints_the_booking_of_the_stop_it_leaves(self) -> None:
        """Ruling 235: a stop's booking is printed wherever the stop is read (O6 finding 5)."""
        # given a refuted inspection's receipt captured under the receipts root
        self.seat_dispatch("QAI", self._QAI_ID)
        receipt = self.receipt(self._QAI_ID, "refuted", (_FINDING,))
        config = GzkitConfig.load(self.root / ".gzkit.json")
        receipts = receipts_root(config=config, project_root=self.root)
        captured = receipts / f"{receipt['run_id']}.json"
        captured.write_text(json.dumps(receipt), encoding="utf-8")
        # when the verb imports it, the open MX session read as the marker would
        session = mock.patch(
            "gzkit.commands.obpi_acceptance.open_session_id", return_value=_SESSION
        )
        with session:
            printed = self.json_of(
                self.wp("acceptance", _ORDER, "review", "--receipt", str(receipt["run_id"]))
            )
        # then it prints the deficiency stop's booking, the `--stop` a change order names
        (stop,) = self.rows("work_package_blocked")
        self.assertEqual(printed["stop_booked_at"], stop["ts"])

    def test_a_second_refutation_joins_the_standing_deficiency(self) -> None:
        self.refute()
        self.seat_dispatch("QAI", self._REINSPECT)
        again = self.receipt(self._REINSPECT, "refuted", ({**_FINDING, "id": "F-9"},))
        self.assertIsNone(self.import_review(again))
        self.assertEqual(len(self.ledger_rows("discrepancy_recorded")), 2)
        self.assertEqual(len(self.rows("work_package_blocked")), 1)


class TheInspectorsStopOnAReview(_FindingsCase):
    """Ruling 257: `stop` is a refuted inspection's, its trigger one of two."""

    _STOP: ClassVar[dict[str, str]] = {
        "trigger": "scope-change",
        "reason": "The rework rewrote the hook.",
    }

    def test_a_stop_on_an_accepted_inspection_is_refused(self) -> None:
        self.seat_dispatch("QAI", self._QAI_ID)
        receipt = self.receipt(self._QAI_ID, "accepted", stop=self._STOP)
        self.refusal(
            lambda: self.import_review(receipt), "an inspector's stop is a refuted inspection's"
        )

    def test_a_stop_on_a_second_person_review_is_refused(self) -> None:
        reviewer = self.reviewer()
        receipt = _rewritten(_under(self.receipt_of_spec(), reviewer), stop=self._STOP)
        self.refusal(
            lambda: _raised(lambda: record_review(self.root, _ORDER, receipt)),
            "only an inspection carries a buy-back or a stop",
        )

    def test_a_buy_back_on_a_refuted_inspection_is_refused(self) -> None:
        """Ruling 255: a buy-back is an accepted inspection's field alone."""
        self.seat_dispatch("QAI", self._QAI_ID)
        buy_back = [_bought("DSC-0001-x")]
        receipt = self.receipt(self._QAI_ID, "refuted", (_FINDING,), buy_back=buy_back)
        self.refusal(lambda: self.import_review(receipt), "a buy-back is an accepted inspection")

    def test_an_accepted_inspection_carrying_findings_is_refused(self) -> None:
        """Rulings 247, 251 and 254: an inspection's findings are a refutation's, each a line.

        An accepted inspection with findings signed nothing and booked no line, yet its
        buy-back cleared the lines (O6's inspection, finding 17).
        """
        # given a QAI dispatch on the point
        self.seat_dispatch("QAI", self._QAI_ID)
        # when its review returns accepted with a finding
        receipt = self.receipt(self._QAI_ID, "accepted", (_FINDING,))
        before = self.ledger_rows("acceptance_recorded")
        # then the import refuses it and books nothing
        self.refusal(lambda: self.import_review(receipt), "an accepted inspection carries no")
        self.assertEqual(self.ledger_rows("acceptance_recorded"), before)

    def test_an_inspectors_line_without_its_provenance_or_blocking_grade_is_refused(self) -> None:
        """Rulings 251 and 256: the event carries the provenance and the blocking grade."""
        line = {
            "event": "discrepancy_recorded", "id": "DSC-0001-x", "discrepancy_id": "DSC-0001-x",
            "order": _ORDER, "work_package": _PACKAGE, "grade": "blocks-return-to-service",
            "source": "inspector-rejection", "description": "d", "mx_session_id": _SESSION,
            "dispatch_id": self._QAI_ID, "point": self._POINT, "review_id": "a" * 64,
            "finding_id": "F-1",
        }  # fmt: skip
        self.assertIsNotNone(DiscrepancyRecordedEvent.model_validate(line))
        for broken in ({"finding_id": None}, {"grade": "due-by-event", "due_by": "O9"}):
            with self.subTest(broken=broken):
                self.assertIsInstance(
                    _raised(
                        lambda b=broken: DiscrepancyRecordedEvent.model_validate({**line, **b})
                    ),
                    ValueError,
                )
        coordinators = {**line, "source": "left-broken", "dispatch_id": None}
        self.assertIsInstance(
            _raised(lambda: DiscrepancyRecordedEvent.model_validate(coordinators)), ValueError
        )

    def test_a_trigger_outside_the_two_is_refused(self) -> None:
        self.seat_dispatch("QAI", self._QAI_ID)
        stop = {"trigger": "rework", "reason": "r"}
        receipt = self.receipt(self._QAI_ID, "refuted", (_FINDING,), stop=stop)
        pins = "stop.trigger Input should be 'unclear-procedure' or 'scope-change'"
        self.refusal(lambda: self.import_review(receipt), pins)

    def receipt_of_spec(self) -> dict[str, object]:
        from tests.commands.test_wp_acceptance import _receipt  # noqa: PLC0415 - one test's

        return _receipt(self.held, "spec", verdict="accepted")


class TheInspectorsStopEscalatesTheDeficiency(_FindingsCase):
    """Ruling 258: a re-inspection's `stop` escalates the standing deficiency in place."""

    _ANSWERS: ClassVar[dict[str, str]] = {
        "unclear-procedure": "pen-and-ink",
        "scope-change": "change-order",
    }

    def stop_on_reinspection(
        self, trigger: str = "scope-change", dispatch_id: str = _FindingsCase._REINSPECT
    ) -> dict[str, object]:
        self.seat_dispatch("QAI", dispatch_id)
        stop = {"trigger": trigger, "reason": "The rework rewrote the hook."}
        return self.receipt(dispatch_id, "refuted", ({**_FINDING, "id": "F-9"},), stop=stop)

    def test_the_import_books_its_lines_and_one_escalation_from_the_qai_dispatch(self) -> None:
        self.refute()
        receipt = self.stop_on_reinspection()
        self.assertIsNone(self.import_review(receipt))
        lines = [
            DiscrepancyRecordedEvent.model_validate(row)
            for row in self.ledger_rows("discrepancy_recorded")
        ]
        self.assertEqual(len(lines), 2)
        self.assertEqual(
            (lines[1].source, lines[1].grade, lines[1].review_id, lines[1].dispatch_id),
            ("inspector-rejection", "blocks-return-to-service", review_id(receipt),
             self._REINSPECT),
        )  # fmt: skip
        self.assertEqual(len(self.rows("work_package_blocked")), 1, "no second stop is booked")
        escalations = [
            WorkPackageUnblockedEvent.model_validate(row)
            for row in self.rows("work_package_unblocked")
        ]
        self.assertEqual(len(escalations), 1)
        escalation = escalations[0]
        self.assertEqual(
            (escalation.answer, escalation.order, escalation.dispatch_id, escalation.ruling,
             escalation.mx_session_id),
            ("escalate", _ORDER, self._REINSPECT, None, None),
        )  # fmt: skip
        stop = escalation.inspector_stop
        self.assertEqual(
            (getattr(stop, "trigger", None), getattr(stop, "reason", None)),
            ("scope-change", "The rework rewrote the hook."),
        )
        standing = standing_stop(self.ledger, _PACKAGE, _ORDER)
        self.assertEqual(getattr(standing, "trigger", None), "inspector-deficiency")

    def assert_escalated_for(self, trigger: str) -> None:
        answer = self._ANSWERS[trigger]
        self.refute()
        self.assertIsNone(self.import_review(self.stop_on_reinspection(trigger)))
        hold = standing_stop(self.ledger, _PACKAGE, _ORDER)
        assert hold is not None
        self.assertEqual(
            (hold.trigger, hold.escalated, hold.resolver, hold.escalated_for),
            ("inspector-deficiency", True, "operator", trigger),
        )
        self.assertEqual(hold.next_answers(), (answer,))
        lift = hold.lift()
        self.assertIn(f"--answer {answer}", lift)
        self.assertIn("--operator-text", lift)
        self.assertNotIn("--answer buy-back", lift)

    def test_an_unclear_procedure_escalated_takes_the_pen_and_ink_change(self) -> None:
        self.assert_escalated_for("unclear-procedure")

    def test_a_change_of_scope_escalated_takes_the_change_order(self) -> None:
        self.assert_escalated_for("scope-change")

    def test_a_stop_with_no_deficiency_standing_is_refused(self) -> None:
        receipt = self.stop_on_reinspection(dispatch_id=self._QAI_ID)
        message = self.refusal(
            lambda: self.import_review(receipt), "no inspector's deficiency stands on"
        )
        self.assertIn("ruling 258", message)

    def test_a_stop_on_a_deficiency_already_escalated_is_refused(self) -> None:
        self.refute()
        self.assertIsNone(self.import_review(self.stop_on_reinspection()))
        again = self.stop_on_reinspection("unclear-procedure", "D-00000000000000b3")
        message = self.refusal(lambda: self.import_review(again), "is escalated already")
        self.assertIn("ruling 258", message)

    def test_a_stop_while_another_triggers_stop_stands_is_refused(self) -> None:
        self.wp("block", _PACKAGE, "--trigger", "rework", "--order", _ORDER,
                "--reason", "R", "--next-action", "N")  # fmt: skip
        receipt = self.stop_on_reinspection(dispatch_id=self._QAI_ID)
        message = self.refusal(lambda: self.import_review(receipt), "the rework stop stands on")
        self.assertIn("ruling 258", message)

    def test_the_event_carries_the_inspectors_stop_on_its_escalation_alone(self) -> None:
        row = {
            "event": "work_package_unblocked", "id": _ORDER, "work_package": _PACKAGE,
            "order": _ORDER, "covered": (), "answer": "escalate",
            "dispatch_id": self._REINSPECT,
            "inspector_stop": {"trigger": "unclear-procedure", "reason": "r"},
        }  # fmt: skip
        self.assertIsNotNone(WorkPackageUnblockedEvent.model_validate(row))
        words = {"dispatch_id": None, "ruling": "w", "operator": "g0"}
        broken = (
            {"answer": "pen-and-ink", "commit": "a" * 40, **words},
            {"inspector_stop": None},
            {**words},
            {"inspector_stop": {"trigger": "rework", "reason": "r"}},
        )
        for change in broken:
            with self.subTest(change=change):
                self.assertIsInstance(
                    _raised(
                        lambda c=change: WorkPackageUnblockedEvent.model_validate({**row, **c})
                    ),
                    ValueError,
                )


class TheOperatorsAnswerHandsTheStopBack(_FindingsCase):
    """Ruling 258: the operator's answer hands the escalated stop back to the inspector."""

    _ESCALATING = "D-00000000000000c1"
    _ANSWERS: ClassVar[dict[str, str]] = {
        "unclear-procedure": "pen-and-ink",
        "scope-change": "change-order",
    }

    def escalate(self, trigger: str, dispatch_id: str = _ESCALATING) -> None:
        """Import a refuted re-inspection carrying `stop`, escalating the deficiency."""
        self.seat_dispatch("QAI", dispatch_id)
        stop = {"trigger": trigger, "reason": "The rework rewrote the hook."}
        finding = {**_FINDING, "id": f"F-{dispatch_id[-2:]}"}
        self.assertIsNone(
            self.import_review(self.receipt(dispatch_id, "refuted", (finding,), stop=stop))
        )

    def answer(
        self,
        answer: str,
        *,
        words: dict[str, str] | None = None,
        stamped: bool = False,
        **fields: Any,
    ) -> object:
        """Answer the order's standing stop as the operator would; the refusal, or None."""
        hold = standing_stop(self.ledger, _PACKAGE, _ORDER)
        assert hold is not None
        commit = amending_commit(hold.booked_at)
        if answer == "pen-and-ink":
            fields.setdefault("commit", commit.sha)
        if answer == "change-order":
            seat_change_order(self.ledger, _PACKAGE, hold.booked_at)
        request = UnblockRequest(
            work_package=_PACKAGE,
            order=_ORDER,
            answer=answer,
            **(OPERATOR_WORDS if words is None else words),
            **fields,
        )
        return _raised(
            lambda: record_work_package_unblock(
                load_catalog(self.root),
                self.ledger,
                request,
                stamped=stamped,
                mx_session_id=_SESSION,
                commits=FakeCommits(commit),
            )
        )

    def assert_handed_back(self, trigger: str) -> None:
        self.refute()
        self.escalate(trigger)
        self.assertIsNone(self.answer(self._ANSWERS[trigger]))
        event = WorkPackageUnblockedEvent.model_validate(self.rows("work_package_unblocked")[-1])
        self.assertEqual(
            (event.answer, event.handed_back, event.ruling, event.dispatch_id),
            (self._ANSWERS[trigger], True, "go on", None),
        )
        hold = standing_stop(self.ledger, _PACKAGE, _ORDER)
        assert hold is not None
        self.assertEqual(
            (hold.trigger, hold.escalated, hold.escalated_for, hold.resolver),
            ("inspector-deficiency", False, None, "inspector"),
        )
        self.assertEqual(hold.next_answers(), ("buy-back",))
        self.assertIn("--answer buy-back", hold.lift())
        self.assertEqual(len(self.rows("work_package_blocked")), 1, "ruling 59: one stop")
        self.assertEqual(len(self.ledger_rows("discrepancy_recorded")), 2)
        self.assertEqual(self.ledger_rows("discrepancy_cleared"), [], "the lines stay open")

    def test_the_pen_and_ink_change_hands_an_unclear_procedure_back(self) -> None:
        self.assert_handed_back("unclear-procedure")

    def test_the_change_order_hands_a_change_of_scope_back(self) -> None:
        self.assert_handed_back("scope-change")

    def test_after_the_hand_back_the_buy_back_clears_the_lines_and_resolves_the_stop(
        self,
    ) -> None:
        self.assert_handed_back("unclear-procedure")
        lines = [str(row["discrepancy_id"]) for row in self.ledger_rows("discrepancy_recorded")]
        entry = self.book_entry(self.performer(), *lines)
        review = self.reinspect(buy_back=[_bought(line, entry) for line in lines])
        self.assertIsNone(self.buy_back(review))
        cleared = self.ledger_rows("discrepancy_cleared")
        self.assertEqual(sorted(c["discrepancy_id"] for c in cleared), sorted(lines))
        self.assertIsNone(standing_stop(self.ledger, _PACKAGE, _ORDER))

    def test_after_the_hand_back_a_new_stop_escalates_again(self) -> None:
        self.assert_handed_back("unclear-procedure")
        self.escalate("scope-change", "D-00000000000000c2")
        hold = standing_stop(self.ledger, _PACKAGE, _ORDER)
        assert hold is not None
        self.assertEqual((hold.escalated, hold.escalated_for), (True, "scope-change"))
        self.assertEqual(len(self.rows("work_package_blocked")), 1, "ruling 59: one stop")

    def test_the_other_answer_is_refused(self) -> None:
        self.refute()
        self.escalate("unclear-procedure")
        self.refusal(lambda: self.answer("change-order"), "and not 'change-order'")

    def test_the_buy_back_while_escalated_is_refused(self) -> None:
        self.refute()
        self.escalate("scope-change")
        message = self.refusal(lambda: self.buy_back("ab" * 32), "takes change-order now")
        self.assertIn("ruling 258", message)

    def test_no_operator_words_are_refused(self) -> None:
        self.refute()
        self.escalate("unclear-procedure")
        self.refusal(lambda: self.answer("pen-and-ink", words={}), "--operator-text")

    def test_a_stamped_call_is_refused(self) -> None:
        self.refute()
        self.escalate("unclear-procedure")
        self.refusal(lambda: self.answer("pen-and-ink", stamped=True), "subagent")

    def test_the_event_carries_the_hand_back_on_the_operators_two_answers_alone(self) -> None:
        words = {"ruling": "w", "operator": "g0"}
        row = {
            "event": "work_package_unblocked", "id": _ORDER, "work_package": _PACKAGE,
            "order": _ORDER, "covered": (), "handed_back": True, **words,
        }  # fmt: skip
        answers = (
            {"answer": "pen-and-ink", "commit": "a" * 40},
            {"answer": "change-order", "change_booked_at": "2026-11-29T00:00:00Z"},
        )
        for answer in answers:
            with self.subTest(answer=answer):
                self.assertTrue(
                    WorkPackageUnblockedEvent.model_validate({**row, **answer}).handed_back
                )
        broken = (
            {"answer": "escalate"},
            {"answer": "rework-done", "entries": ("ENT-20261129-reisolate",)},
            {"answer": "operator-ruling"},
            {"answer": "buy-back", "review": "ab" * 32, "dispatch_id": self._REINSPECT,
             "ruling": None, "operator": None},
            {"answer": "pen-and-ink", "commit": "a" * 40, "ruling": None, "operator": None,
             "mx_session_id": _SESSION},
        )  # fmt: skip
        for change in broken:
            with self.subTest(change=change):
                self.assertIsInstance(
                    _raised(
                        lambda c=change: WorkPackageUnblockedEvent.model_validate({**row, **c})
                    ),
                    ValueError,
                )


class TheDeficiencyAdmitsItsRework(_FindingsCase):
    """Ruling 252: the stop admits its order's performer, entries and footprint writes."""

    def test_a_performers_dispatch_and_its_entry_pass_under_the_stop(self) -> None:
        self.refute()
        performer = self.performer()
        entry = self.book_entry(performer, self.line())
        booked = [row for row in self.ledger_rows("entry_booked") if row["entry_id"] == entry]
        self.assertEqual([row["dispatch_id"] for row in booked], [performer])
        stop = standing_stop(self.ledger, _PACKAGE, _ORDER)
        self.assertEqual(getattr(stop, "trigger", None), "inspector-deficiency")

    def test_a_reviewer_and_a_lifecycle_move_stay_held(self) -> None:
        self.refute()
        held = self.wp("dispatch", _PACKAGE, "--order", _ORDER, "--role", "SpecReviewer",
                       "--model", "m", "--req", "REQ-0001-stamp", code=3)  # fmt: skip
        stop = f"Order {_ORDER} is blocked on the inspector; it"
        buy_back = f"--order {_ORDER} --answer buy-back --review"
        self.assertIn(f"{stop} takes no dispatch until", " ".join(held.split()))
        self.assertIn(buy_back, held)
        moved = " ".join(self.gz("accept", _ORDER, "--evidence", "e", code=3).split())
        self.assertIn(f"{stop} does not move until", moved)
        self.assertIn(buy_back, moved)

    def test_with_no_stop_standing_the_reviewers_dispatch_is_admitted(self) -> None:
        """The control: the same dispatch the deficiency holds passes with no stop."""
        self.seat_dispatch("QAI", self._QAI_ID)
        self.assertIsNone(self.import_review(self.receipt(self._QAI_ID, "accepted")))
        self.wp("dispatch", _PACKAGE, "--order", _ORDER, "--role", "SpecReviewer",
                "--model", "m", "--req", "REQ-0001-stamp")  # fmt: skip

    def test_the_fence_admits_a_write_inside_the_footprint_and_holds_one_outside(self) -> None:
        self.refute()
        (fence,) = (fence for fence in fenced_packages(self.root) if fence.order == _ORDER)
        self.assertFalse(fence.holds("src/stamp.py"), "the stop admits its footprint's writes")
        self.assertTrue(fence.holds("src/other.py"), "a write outside the footprint is held")

    def test_the_stop_holds_the_order(self) -> None:
        self.refute()
        self.assertEqual([h.trigger for h in holds(self.ledger, _PACKAGE, _ORDER)],
                         ["inspector-deficiency"])  # fmt: skip


class EntriesCiteTheirLines(_FindingsCase):
    """Ruling 255: an entry cites the open lines of its own order."""

    def test_an_entry_books_the_lines_it_cites(self) -> None:
        self.refute()
        line = self.line()
        self.book_entry(self.performer(), line)
        self.assertEqual(self.ledger_rows("entry_booked")[-1]["discrepancies"], [line])

    def test_a_line_not_open_on_the_order_is_refused(self) -> None:
        self.refute()
        performer = self.performer()
        before = self.ledger_rows("entry_booked")
        for cited in ("DSC-0099-absent", "DSC-0001-other"):
            with self.subTest(cited=cited):
                raised = _raised(lambda cited=cited: self.book_entry(performer, cited))
                self.assertIsInstance(raised, EntryError)
        self.assertEqual(self.ledger_rows("entry_booked"), before)


class TheBuyBack(_FindingsCase):
    """Rulings 16, 253 and 255: the accepted re-inspection, named on the unblock, clears."""

    def ready(self) -> tuple[str, str]:
        self.refute()
        line = self.line()
        entry = self.book_entry(self.performer(), line)
        return line, entry

    def test_the_buy_back_clears_the_lines_and_resolves_the_stop(self) -> None:
        line, entry = self.ready()
        review = self.reinspect(buy_back=[_bought(line, entry)])
        self.assertIsNone(self.buy_back(review))
        unblock = self.rows("work_package_unblocked")[-1]
        self.assertEqual(
            (unblock["answer"], unblock["review"], unblock["dispatch_id"], unblock.get("ruling")),
            ("buy-back", review, self.last_qai, None),
        )
        self.assertIsNone(unblock.get("mx_session_id"))
        cleared = self.ledger_rows("discrepancy_cleared")
        self.assertEqual([(c["discrepancy_id"], c["review_id"]) for c in cleared], [(line, review)])
        self.assertIsNone(standing_stop(self.ledger, _PACKAGE, _ORDER))
        self.assertIn(self._POINT, signed_points(self.ledger, _ORDER))

    def test_a_void_after_the_import_leaves_the_buy_back_standing(self) -> None:
        """Rulings 240 and 253: the mark is the binding the import booked (O6 finding 11)."""
        # given the accepted re-inspection booked, then its spent QAI dispatch voided
        line, entry = self.ready()
        review = self.reinspect(buy_back=[_bought(line, entry)])
        record_dispatch_void(self.ledger, _PACKAGE, self.last_qai, "spent")
        # when it is named on the buy-back, then the lines clear and the stop resolves
        self.assertIsNone(self.buy_back(review))
        self.assertIsNone(standing_stop(self.ledger, _PACKAGE, _ORDER))

    def test_a_booked_accepted_review_with_findings_buys_nothing_back(self) -> None:
        """Ruling 254: a review that signs no point buys nothing back (O6 finding 17).

        The import refuses such a review now; a row booked before it is still refused here.
        """
        # given the deficiency's line, its entry and an accepted review with a finding, booked
        line, entry = self.ready()
        self.seat_dispatch("QAI", self._REINSPECT)
        receipt = self.receipt(
            self._REINSPECT, "accepted", (_FINDING,), buy_back=[_bought(line, entry)]
        )
        self.ledger.append(
            acceptance_recorded_event(
                _ORDER, "review", receipt, check_tier="inspection",
                dispatch_id=self._REINSPECT, point=self._POINT,
            )
        )  # fmt: skip
        # when it is named on the buy-back, then the unblock is refused and books nothing
        refusal = self.refusal(lambda: self.buy_back(review_id(receipt)), "accepted with findings")
        # output-contract: the recovery is the runnable re-inspection of that point
        self.assertIn(f"gz wp inspect {_PACKAGE} --order {_ORDER} --point {self._POINT}", refusal)

    def test_each_clear_carries_its_items_root_cause_and_corrective_action(self) -> None:
        """Rulings 181 and 262: each line's clear books the inspector's judgment, unedited."""
        self.refute(_FINDING, _SECOND_FINDING)
        first, second = (row["discrepancy_id"] for row in self.ledger_rows("discrepancy_recorded"))
        entry = self.book_entry(self.performer(), first, second)
        judged = {
            first: ("The hook was registered  before the tag was read.", "Read the tag first."),
            second: ("Registration skipped the off tag.", "Consult the tag at registration. "),
        }
        review = self.reinspect(
            buy_back=[
                _bought(line, entry, root_cause=cause, corrective_action=action)
                for line, (cause, action) in judged.items()
            ]
        )
        self.assertIsNone(self.buy_back(review))
        cleared = {
            row["discrepancy_id"]: (row["root_cause"], row["corrective_action"])
            for row in self.ledger_rows("discrepancy_cleared")
        }
        self.assertEqual(cleared, judged)

    def test_an_item_lacking_its_root_cause_or_corrective_action_is_refused(self) -> None:
        """Ruling 262: each item carries both, refused blank; the import books nothing."""
        line, entry = self.ready()
        for minted, (field, given, pins) in enumerate(
            (
                ("root_cause", None, "root_cause Field required"),
                ("corrective_action", None, "corrective_action Field required"),
                ("root_cause", "", "root_cause String should have at least 1 character"),
                ("corrective_action", " \t ", "corrective_action Value error, is blank"),
            )
        ):
            with self.subTest(field=field, given=given):
                item = _bought(line, entry)
                if given is None:
                    del item[field]
                else:
                    item[field] = given
                dispatch_id = f"D-00000000000000{0xD1 + minted:x}"
                self.seat_dispatch("QAI", dispatch_id)
                receipt = self.receipt(dispatch_id, "accepted", buy_back=[item])
                self.refusal(lambda receipt=receipt: self.import_review(receipt), pins)

    def refused(self, review: str | None, pins: str, **fields: Any) -> str:
        return self.refusal(lambda: self.buy_back(review, **fields), pins, WorkPackageLedgerError)

    def refused_at_import(self, pins: str, *items: dict[str, Any]) -> str:
        """Rulings 254 and 255: the import refuses the `buy_back` the unblock would refuse."""
        self._minted = getattr(self, "_minted", 0) + 1
        dispatch_id = f"D-00000000000000{0xE1 + self._minted:x}"
        self.seat_dispatch("QAI", dispatch_id)
        receipt = self.receipt(dispatch_id, "accepted", buy_back=list(items))
        message = self.refusal(lambda: self.import_review(receipt), pins)
        self.assertIn("rulings 254 and 255", message)
        self.assertNotIn(self._POINT, signed_points(self.ledger, _ORDER))
        return message

    def test_no_review_named_is_refused(self) -> None:
        self.ready()
        self.refused(None, "names the accepted (I) review")

    def test_a_review_the_order_does_not_book_is_refused(self) -> None:
        self.ready()
        self.refused("0" * 64, "books no review")

    def test_a_second_person_review_is_refused(self) -> None:
        line, entry = self.ready()
        from tests.commands.test_wp_acceptance import _receipt  # noqa: PLC0415 - one test's

        # The deficiency holds a reviewer's dispatch, so a reviewer's row is seated.
        self.seat_dispatch("SpecReviewer", "D-00000000000000c1")
        receipt = _under(_receipt(self.held, "spec", verdict="accepted"), "D-00000000000000c1")
        record_review(self.root, _ORDER, receipt)
        self.refused(review_id(receipt), "second-person review")
        del line, entry

    def test_a_refuted_re_inspection_is_refused(self) -> None:
        self.ready()
        review = self.reinspect("refuted", findings=[{**_FINDING, "id": "F-7"}])
        self.refused(review, "is refuted")

    def test_a_line_not_open_on_the_order_is_refused(self) -> None:
        line, entry = self.ready()
        self.refused_at_import(
            "not an open inspector's line", _bought(line, entry), _bought("DSC-0099-absent", entry)
        )

    def test_an_open_line_of_its_point_left_out_is_refused(self) -> None:
        # Ruling 260: the buy-back names its point's open lines, none left out.
        self.refute(_FINDING, _SECOND_FINDING)
        first, _ = (row["discrepancy_id"] for row in self.ledger_rows("discrepancy_recorded"))
        entry = self.book_entry(self.performer(), first)
        message = self.refused_at_import("leaves out", _bought(first, entry))
        self.assertIn("rulings 254 and 260", message)

    def test_a_line_no_entry_cites_is_refused(self) -> None:
        self.refute()
        line = self.line()
        self.book_entry(self.performer())
        self.refused_at_import("no rework cited", _bought(line))

    def test_entries_not_exactly_those_citing_the_line_are_refused(self) -> None:
        line, entry = self.ready()
        second = self.book_entry(self.performer(), line)
        for named in ([entry], [entry, second, "ENT-0099-absent"]):
            with self.subTest(named=named):
                self.refused_at_import(
                    "names each entry that cites its line", _bought(line, *named)
                )

    def test_a_stamped_call_or_the_operators_words_are_refused(self) -> None:
        line, entry = self.ready()
        review = self.reinspect(buy_back=[_bought(line, entry)])
        self.refused(review, "stamped as a subagent's", stamped=True)
        self.refused(review, "never by the operator's words", operator_text="go", attestor="g0")

    def test_a_review_bound_to_another_dispatch_than_a_qai_is_refused(self) -> None:
        # A row an import never books: an inspection bound to the craftsman's own dispatch.
        line, entry = self.ready()
        from gzkit.ledger_events import acceptance_recorded_event  # noqa: PLC0415 - one test's

        craftsman = self.performer()
        receipt = self.receipt(craftsman, "accepted", buy_back=[_bought(line, entry)])
        self.ledger.append(
            acceptance_recorded_event(
                _ORDER, "review", receipt, check_tier="inspection", dispatch_id=craftsman,
                point=self._POINT,
            )
        )  # fmt: skip
        self.refused(review_id(receipt), "never the craftsman's own dispatch")

    def test_a_review_bound_to_a_dispatch_the_ledger_never_booked_is_refused(self) -> None:
        # A row an import never books: an inspection bound to a dispatch no row seats.
        line, entry = self.ready()
        from gzkit.ledger_events import acceptance_recorded_event  # noqa: PLC0415 - one test's

        unseated = "D-00000000000000fe"
        receipt = self.receipt(unseated, "accepted", buy_back=[_bought(line, entry)])
        self.ledger.append(
            acceptance_recorded_event(
                _ORDER, "review", receipt, check_tier="inspection", dispatch_id=unseated,
                point=self._POINT,
            )
        )  # fmt: skip
        message = self.refused(review_id(receipt), f"is bound to {unseated}, which no dispatch")
        self.assertNotIn("None", message)


class TheBuyBackIsPerPoint(_FindingsCase):
    """Ruling 260: a buy-back names its point's open lines; the last resolves the stop."""

    _OTHER = "TAG-0001-stamp/clear"
    _OTHER_QAI = "D-00000000000000a2"

    def two_points(self) -> tuple[tuple[str, str], tuple[str, str]]:
        """Refute both points of the order, each line's rework booked.

        Returns:
            Each point's line and the entry citing it, the first point's first.

        """
        self.refute(_FINDING)
        self.seat_dispatch("QAI", self._OTHER_QAI, subject=self._OTHER)
        other = self.receipt(self._OTHER_QAI, "refuted", (_SECOND_FINDING,))
        self.assertIsNone(self.import_review(other))
        lines = [str(row["discrepancy_id"]) for row in self.ledger_rows("discrepancy_recorded")]
        self.assertEqual(len(lines), 2)
        performer = self.performer()
        return (
            (lines[0], self.book_entry(performer, lines[0])),
            (lines[1], self.book_entry(performer, lines[1])),
        )

    def reinspect_at(self, point: str, *named: tuple[str, str]) -> str:
        """Import an accepted re-inspection of *point*, buying back *named*."""
        self._minted = getattr(self, "_minted", 0) + 1
        dispatch_id = f"D-00000000000000{0xC1 + self._minted:x}"
        self.seat_dispatch("QAI", dispatch_id, subject=point)
        receipt = self.receipt(
            dispatch_id,
            "accepted",
            buy_back=list(starmap(_bought, named)),
        )
        self.assertIsNone(self.import_review(receipt))
        return review_id(receipt)

    def open_lines(self) -> list[str]:
        return [item.line.discrepancy_id for item in open_inspector_lines(self.ledger, _ORDER)]

    def refused(self, review: str, pins: str) -> None:
        self.refusal(lambda: self.buy_back(review), pins, WorkPackageLedgerError)

    def test_each_points_buy_back_clears_its_lines_and_the_last_resolves_the_stop(self) -> None:
        a, b = self.two_points()
        self.assertIsNone(self.buy_back(self.reinspect_at(self._POINT, a)))
        self.assertEqual(self.open_lines(), [b[0]], "the first clears its point's line alone")
        self.assertIsNotNone(standing_stop(self.ledger, _PACKAGE, _ORDER), "the stop stands")
        self.assertTrue(self.rows("work_package_unblocked")[-1]["stop_stands"])
        self.assertIsNone(self.buy_back(self.reinspect_at(self._OTHER, b)))
        self.assertEqual(self.open_lines(), [])
        self.assertIsNone(standing_stop(self.ledger, _PACKAGE, _ORDER), "the last resolves it")
        self.assertFalse(self.rows("work_package_unblocked")[-1]["stop_stands"])
        cleared = [row["discrepancy_id"] for row in self.ledger_rows("discrepancy_cleared")]
        self.assertEqual(cleared, [a[0], b[0]])

    def test_a_review_of_a_point_holding_no_open_line_is_refused(self) -> None:
        # Rulings 254 and 260: a `buy_back` belongs to the re-inspection of a point holding
        # an open inspector's line, so one at any other point is refused at its import and
        # never signs that point; a review buying back nothing there is refused at the unblock.
        self.refute()
        line = self.line()
        entry = self.book_entry(self.performer(), line)
        dispatch_id = "D-00000000000000ce"
        self.seat_dispatch("QAI", dispatch_id, subject=self._OTHER)
        receipt = self.receipt(dispatch_id, "accepted", buy_back=[_bought(line, entry)])
        message = self.refusal(lambda: self.import_review(receipt), "holds no open inspector's")
        self.assertIn("rulings 254 and 260", message)
        self.assertNotIn(self._OTHER, signed_points(self.ledger, _ORDER))
        self.refused(self.reinspect_at(self._OTHER), "holds no open inspector's")

    def test_a_review_naming_one_line_twice_is_refused_at_its_import(self) -> None:
        self.refute()
        line = self.line()
        entry = self.book_entry(self.performer(), line)
        dispatch_id = "D-00000000000000cd"
        self.seat_dispatch("QAI", dispatch_id, subject=self._POINT)
        twice = [_bought(line, entry), _bought(line, entry)]
        receipt = self.receipt(dispatch_id, "accepted", buy_back=twice)
        message = self.refusal(lambda: self.import_review(receipt), f"names {line} twice")
        self.assertIn("ruling 255", message)
        self.assertNotIn(self._POINT, signed_points(self.ledger, _ORDER))

    def test_a_review_naming_a_line_of_another_point_is_refused(self) -> None:
        # Rulings 254 and 255: refused at its import, the unblock's check run there.
        a, b = self.two_points()
        dispatch_id = "D-00000000000000cf"
        self.seat_dispatch("QAI", dispatch_id, subject=self._POINT)
        receipt = self.receipt(dispatch_id, "accepted", buy_back=list(starmap(_bought, (a, b))))
        message = self.refusal(
            lambda: self.import_review(receipt),
            f"{b[0]}, an open inspector's line of {self._OTHER}",
        )
        self.assertIn("ruling 260", message)
        self.assertIn("rulings 254 and 255", message)
        self.assertNotIn(self._POINT, signed_points(self.ledger, _ORDER))

    def test_the_stop_stands_flag_rides_the_buy_back_alone(self) -> None:
        words = {"ruling": "w", "operator": "g0"}
        row = {
            "event": "work_package_unblocked", "id": _ORDER, "work_package": _PACKAGE,
            "order": _ORDER, "covered": (), "stop_stands": True,
        }  # fmt: skip
        bought = {"answer": "buy-back", "review": "ab" * 32, "dispatch_id": self._REINSPECT}
        self.assertTrue(WorkPackageUnblockedEvent.model_validate({**row, **bought}).stop_stands)
        for change in (
            {"answer": "operator-ruling", **words},
            {"answer": "escalate", **words},
            {"answer": "pen-and-ink", "commit": "a" * 40, **words},
        ):
            with self.subTest(change=change):
                raised = _raised(
                    lambda c=change: WorkPackageUnblockedEvent.model_validate({**row, **c})
                )
                self.assertIsInstance(raised, ValueError)
                self.assertIn("ruling 260", str(raised))


class TheImportChecksTheBuyBack(_FindingsCase):
    """Rulings 254 and 255: signing the point and buying back are one act, checked at import.

    An accepted inspection with no finding signs its point at import, and `gz wp inspect`
    refuses a signed point, so a re-inspection whose `buy_back` the unblock would refuse is
    refused at its import, writing nothing: the point stays unsigned and its QAI dispatch,
    bound to no review, takes the corrected re-inspection.
    """

    _OTHER = TheBuyBackIsPerPoint._OTHER

    def two_lines(self) -> tuple[str, str, str]:
        self.refute(_FINDING, _SECOND_FINDING)
        first, second = (row["discrepancy_id"] for row in self.ledger_rows("discrepancy_recorded"))
        return first, second, self.book_entry(self.performer(), first, second)

    def test_a_buy_back_leaving_out_a_line_is_refused_at_import_and_signs_nothing(self) -> None:
        first, _, entry = self.two_lines()
        self.seat_dispatch("QAI", self._REINSPECT)
        receipt = self.receipt(self._REINSPECT, "accepted", buy_back=[_bought(first, entry)])
        message = self.refusal(lambda: self.import_review(receipt), "leaves out")
        self.assertIn("rulings 254 and 255", message)
        self.assertIn("with its `buy_back` corrected", message)
        self.assertNotIn(self._POINT, signed_points(self.ledger, _ORDER))

    def test_the_corrected_re_inspection_imports_under_the_same_dispatch_and_buys_back(
        self,
    ) -> None:
        first, second, entry = self.two_lines()
        self.seat_dispatch("QAI", self._REINSPECT)
        wrong = self.receipt(self._REINSPECT, "accepted", buy_back=[_bought(first, entry)])
        self.assertIsInstance(self.import_review(wrong), ValueError)
        right = self.receipt(
            self._REINSPECT, "accepted", buy_back=[_bought(first, entry), _bought(second, entry)]
        )
        self.assertIsNone(self.import_review(right))
        self.assertIsNone(self.buy_back(review_id(right)))
        self.assertIsNone(standing_stop(self.ledger, _PACKAGE, _ORDER))
        self.assertIn(self._POINT, signed_points(self.ledger, _ORDER))

    def test_an_accepted_inspection_of_a_point_holding_no_open_line_imports(self) -> None:
        self.refute()
        dispatch_id = "D-00000000000000c9"
        self.seat_dispatch("QAI", dispatch_id, subject=self._OTHER)
        self.assertIsNone(self.import_review(self.receipt(dispatch_id, "accepted")))
        self.assertIn(self._OTHER, signed_points(self.ledger, _ORDER))

    def test_a_stop_on_a_first_inspection_of_another_point_is_refused(self) -> None:
        """Rulings 257 and 258: the stop escalates a re-inspection of a point holding a line."""
        self.refute()
        dispatch_id = "D-00000000000000ca"
        self.seat_dispatch("QAI", dispatch_id, subject=self._OTHER)
        stop = {"trigger": "scope-change", "reason": "The rework rewrote the hook."}
        receipt = self.receipt(dispatch_id, "refuted", (_SECOND_FINDING,), stop=stop)
        message = self.refusal(lambda: self.import_review(receipt), "holds no open inspector's")
        self.assertIn("rulings 257 and 258", message)


class EachActIsOneLedgerWrite(_FindingsCase):
    """An import's or a buy-back's rows are booked together or not at all (review finding 2).

    A failure after the first row stranded the rest: a re-import returns early as a
    duplicate, so the lines and the stop were lost for good; a buy-back's unblock without
    its clears left the stop gone and the lines open, with no verb left to clear them.
    """

    def ledger_path(self) -> Path:
        return Path(".gzkit") / "ledger.jsonl"

    def stored(self) -> list[dict[str, Any]]:
        text = self.ledger_path().read_text(encoding="utf-8")
        return [json.loads(line) for line in text.splitlines()]

    def test_an_import_books_its_review_lines_and_stop_together_or_not_at_all(self) -> None:
        self.seat_dispatch("QAI", self._QAI_ID)
        receipt = self.receipt(self._QAI_ID, "refuted", (_FINDING, _SECOND_FINDING))
        before = len(self.stored())
        # The barrier making the act's fourth and last row durable fails: the review, its
        # two lines and the stop are one write, so its one barrier is that one.
        with _fsync_failing_once_written(self.ledger_path(), before + 4):
            failure = self.import_review(receipt)
        self.assertIsInstance(failure, OSError)
        self.assertEqual(self.stored()[before:], [], "a failed import must book nothing")
        # Retryable: nothing booked, so the re-import is no duplicate and books every row.
        self.assertIsNone(self.import_review(receipt), "a failed import must be retryable")
        booked = [row["event"] for row in self.stored()[before:]]
        self.assertEqual(booked.count("discrepancy_recorded"), 2, booked)
        self.assertEqual(booked.count("work_package_blocked"), 1, booked)
        self.assertEqual(len(booked), 4, booked)
        self.assertIsNotNone(standing_stop(self.ledger, _PACKAGE, _ORDER))

    def test_a_buy_back_books_its_unblock_and_clears_together_or_not_at_all(self) -> None:
        self.refute()
        line = self.line()
        entry = self.book_entry(self.performer(), line)
        review = self.reinspect(buy_back=[_bought(line, entry)])
        before = len(self.stored())
        # The unblock and its one clear are one write; the barrier holding the clear fails.
        with _fsync_failing_once_written(self.ledger_path(), before + 2):
            failure = self.buy_back(review)
        self.assertIsInstance(failure, OSError)
        self.assertEqual(self.stored()[before:], [], "a failed buy-back must book nothing")
        self.assertIsNotNone(standing_stop(self.ledger, _PACKAGE, _ORDER))
        self.assertIsNone(self.buy_back(review), "a failed buy-back must be retryable")
        booked = [row["event"] for row in self.stored()[before:]]
        self.assertEqual(booked, ["work_package_unblocked", "discrepancy_cleared"])
        cleared = self.ledger_rows("discrepancy_cleared")
        self.assertEqual([c["discrepancy_id"] for c in cleared], [line])
        self.assertIsNone(standing_stop(self.ledger, _PACKAGE, _ORDER))


class _OperatorClearCase(_FindingsCase):
    """The operator's clear of an inspector's line, words and ruling 181's two fields."""

    _WORDS: ClassVar[dict[str, str]] = {"attestor": "g0", "operator_text": "clear it"}
    _CAUSE: ClassVar[dict[str, str]] = {"root_cause": "r", "corrective_action": "c"}

    def clear(self, line: str, *, stamped_id: str | None = None, **fields: Any) -> object:
        return _raised(
            lambda: record_discrepancy_clear(
                self.ledger,
                DiscrepancyClear(discrepancy=line, **fields),
                stamped_id=stamped_id,
                mx_session_id=_SESSION,
                witnesses=_Witnesses(),
            )
        )

    def lift(self) -> None:
        request = UnblockRequest(work_package=_PACKAGE, order=_ORDER, lift=True, **self._WORDS)
        self.assertIsNone(
            _raised(
                lambda: record_work_package_unblock(
                    load_catalog(self.root), self.ledger, request, mx_session_id=_SESSION
                )
            )
        )

    def open_lines(self) -> list[str]:
        return [item.line.discrepancy_id for item in open_inspector_lines(self.ledger, _ORDER)]

    def accepted(self) -> None:
        """Seat the order's acceptance, a state no block reaches (ruling 69)."""
        self.ledger.append(
            ledger_row(
                OrderTransitionedEvent.model_validate(
                    {"event": "order_transitioned", "id": _ORDER, "order": _ORDER,
                     "work_package": _PACKAGE, "to_state": "accepted", "evidence": "e"}
                )
            )
        )  # fmt: skip

    def paused_under_a_find_block(self) -> list[dict[str, Any]]:
        """Seat Gate 5's pause and the find block its out-of-position clear books (188, 207)."""
        self.accepted()
        self.ledger.append(
            ledger_row(
                OrderTransitionedEvent.model_validate(
                    {"event": "order_transitioned", "id": _ORDER, "order": _ORDER,
                     "work_package": _PACKAGE, "from_state": "accepted", "to_state": "closed",
                     "evidence": "e", "decision": "pause", "attestor": "g0",
                     "attestation_text": "pause it", "revisit_condition": "the carry"}
                )
            )
        )  # fmt: skip
        block = WorkPackageBlockedEvent.model_validate(
            {"event": "work_package_blocked", "id": _ORDER, "work_package": _PACKAGE,
             "order": _ORDER, "reason": "The tag was found advisory.", "fix_cycles": {},
             "next_operator_action": "Authorize the remedy.", "refutations": {}, "bound": 0,
             "at_bound": (), "held": (), "exits_used": (), "reopened": (),
             "trigger": "tag-discrepancy", "reach": "surface", "resolver": "coordinator",
             "surface": "hook:stamp", "dispatch_id": "D-00000000000000c1"}
        )  # fmt: skip
        self.ledger.append(ledger_row(block))
        return self.ledger_rows("work_package_blocked")


class TheInspectorsLineHasOneClearingPathWhileTheStopStands(_OperatorClearCase):
    """Rulings 251 and 261: while the deficiency stands, only the buy-back clears its line."""

    def test_the_discrepancy_clear_refuses_an_inspectors_line_on_its_evidence(self) -> None:
        self.refute()
        line = self.line()
        entry = self.book_entry(self.performer(), line)
        pins = "--answer buy-back"
        self.refusal(lambda: self.clear(line, entry=entry, **self._CAUSE), pins)

    def test_the_operators_clear_is_refused_while_the_deficiency_stands(self) -> None:
        self.refute()
        line = self.line()
        message = self.refusal(
            lambda: self.clear(line, **self._WORDS, **self._CAUSE), "deficiency stop stands"
        )
        self.assertIn("rulings 251, 252 and 261", message)


class TheOperatorClearsALiftedDeficiencysLines(_OperatorClearCase):
    """Ruling 261: once lifted, the operator clears each inspector's line on their words."""

    def test_the_operators_clear_books_the_clear_and_the_line_closes(self) -> None:
        self.refute(_FINDING, _SECOND_FINDING)
        self.lift()
        first, second = self.open_lines()
        self.assertIsNone(self.clear(first, **self._WORDS, **self._CAUSE))
        cleared = self.ledger_rows("discrepancy_cleared")
        self.assertEqual(
            [(c["discrepancy_id"], c["attestor"], c["operator_text"], c["root_cause"],
              c["corrective_action"], c.get("review_id")) for c in cleared],
            [(first, "g0", "clear it", "r", "c", None)],
        )  # fmt: skip
        self.assertEqual(self.open_lines(), [second])
        recorded = self.ledger_rows("discrepancy_recorded")[0]
        self.assertEqual(recorded["source"], "inspector-rejection")
        self.assertEqual(recorded["dispatch_id"], self._QAI_ID)

    def test_the_show_view_names_the_operators_words_as_the_clears_ground(self) -> None:
        self.refute()
        self.lift()
        line = self.line()
        self.assertIsNone(self.clear(line, **self._WORDS, **self._CAUSE))
        shown = next(
            item for item in discrepancy_list(self.ledger) if item.record.discrepancy_id == line
        )
        self.assertTrue(_cleared_line(shown).endswith(" on the operator's words (g0)"))

    def test_no_operator_words_are_refused(self) -> None:
        self.refute()
        self.lift()
        line = self.line()
        for words in ({}, {"attestor": "g0"}, {"attestor": "g0", "operator_text": " "}):
            with self.subTest(words=words):
                self.refusal(lambda w=words: self.clear(line, **w, **self._CAUSE), "--attestor")

    def test_a_stamped_call_is_refused(self) -> None:
        self.refute()
        self.lift()
        line = self.line()
        clear = lambda: self.clear(  # noqa: E731
            line, stamped_id=self._QAI_ID, **self._WORDS, **self._CAUSE
        )
        self.refusal(clear, f"stamped with {self._QAI_ID}")

    def test_a_blank_or_missing_root_cause_or_corrective_action_is_refused(self) -> None:
        self.refute()
        self.lift()
        line = self.line()
        for cause in (
            {"root_cause": " ", "corrective_action": "c"},
            {"root_cause": "r", "corrective_action": " "},
            {"root_cause": "r"},
            {},
        ):
            with self.subTest(cause=cause):
                self.refusal(lambda c=cause: self.clear(line, **self._WORDS, **c), "181")

    def test_evidence_beside_the_words_is_refused(self) -> None:
        self.refute()
        self.lift()
        line = self.line()
        clear = lambda: self.clear(line, ghi=7, **self._WORDS, **self._CAUSE)  # noqa: E731
        self.refusal(clear, "the operator's words alone, never --ghi")


class AnOrderTakingNoBlockBooksTheLinesAlone(_OperatorClearCase):
    """Ruling 263: on an order that takes no block the import books its lines and no stop."""

    def test_the_import_books_its_lines_and_no_stop_and_the_operator_clears_them(self) -> None:
        self.accepted()
        self.refute()
        self.assertEqual(len(self.ledger_rows("discrepancy_recorded")), 1)
        self.assertEqual(self.ledger_rows("work_package_blocked"), [])
        self.assertIsNone(standing_stop(self.ledger, _PACKAGE, _ORDER))
        line = self.line()
        self.assertEqual(self.open_lines(), [line])
        self.assertIsNone(self.clear(line, **self._WORDS, **self._CAUSE))
        self.assertEqual(self.open_lines(), [])

    def test_a_stop_on_such_an_orders_import_is_refused(self) -> None:
        self.accepted()
        self.seat_dispatch("QAI", self._QAI_ID)
        stop = {"trigger": "scope-change", "reason": "The rework rewrote the hook."}
        receipt = self.receipt(self._QAI_ID, "refuted", (_FINDING,), stop=stop)
        self.refusal(lambda: self.import_review(receipt), "ruling 263")


class ABuyBackWithNoDeficiencyStandingIsRefused(_OperatorClearCase):
    """Ruling 265: with no deficiency standing, an accepted re-inspection's `buy_back` is
    refused at import, writing nothing; returned without it, the review signs its point and
    the lines stay the operator's to clear."""

    def assert_refused_then_signs_without_it(self, line: str) -> None:
        self.seat_dispatch("QAI", self._REINSPECT)
        carrying = self.receipt(self._REINSPECT, "accepted", buy_back=[_bought(line)])
        message = self.refusal(lambda: self.import_review(carrying), "no inspector's deficiency")
        self.assertIn("ruling 265", message)
        self.assertNotIn(self._POINT, signed_points(self.ledger, _ORDER))
        self.assertIsNone(self.import_review(self.receipt(self._REINSPECT, "accepted")))
        self.assertIn(self._POINT, signed_points(self.ledger, _ORDER))
        self.assertEqual(self.open_lines(), [line])

    def test_after_the_operators_lift(self) -> None:
        self.refute()
        self.lift()
        self.assert_refused_then_signs_without_it(self.line())

    def test_on_an_order_that_takes_no_block(self) -> None:
        self.accepted()
        self.refute()
        self.assert_refused_then_signs_without_it(self.line())

    def test_beside_a_paused_orders_find_block(self) -> None:
        """A stop stands, but not an inspector's deficiency (ruling 264)."""
        self.paused_under_a_find_block()
        self.refute()
        self.assert_refused_then_signs_without_it(self.line())


class TheImportAdmitsWhatTheTermsSay(_OperatorClearCase):
    """Ruling 265's class: in every state the buy-back meets, the import refuses a `buy_back`
    or `stop` with the bar the re-inspection's terms name, and admits it where they name
    none, the terms being the rulings' (254, 257, 258, 260 and 263 to 265)."""

    _ESCALATING = "D-00000000000000e7"
    _STOP: ClassVar[dict[str, str]] = {"trigger": "scope-change", "reason": "Rewrote it."}

    def assert_barred(self, raised: object, bar: str | None) -> None:
        """A bar refuses with the typed error naming it; no bar leaves any other outcome."""
        if bar is None:
            self.assertNotIsInstance(raised, ReinspectionBarredError)
            return
        self.assertIsInstance(raised, ReinspectionBarredError)
        assert isinstance(raised, ReinspectionBarredError)
        self.assertEqual(raised.bar, bar)

    def assert_import_matches_terms(
        self, bars: tuple[str | None, str | None], point: str = _FindingsCase._POINT
    ) -> None:
        terms = reinspection_terms(
            self.ledger, _ORDER, point, open_inspector_lines(self.ledger, _ORDER)
        )
        self.assertEqual((terms.buy_back_bar, terms.stop_bar), bars)
        self.seat_dispatch("QAI", self._REINSPECT, subject=point)
        carrying = self.receipt(self._REINSPECT, "accepted", buy_back=[_bought(self.line())])
        raised = self.import_review(carrying)
        # No entry cites the line, so an unbarred buy-back is refused by its own check.
        self.assertIsInstance(raised, ValueError)
        self.assert_barred(raised, terms.buy_back_bar)
        stopping = self.receipt(self._REINSPECT, "refuted", (_SECOND_FINDING,), stop=self._STOP)
        raised = self.import_review(stopping)
        if terms.stop:
            self.assertIsNone(raised)
        self.assert_barred(raised, terms.stop_bar)

    def test_the_deficiency_standing(self) -> None:
        self.refute()
        self.assert_import_matches_terms((None, None))

    def test_the_deficiency_escalated(self) -> None:
        self.refute()
        self.seat_dispatch("QAI", self._ESCALATING)
        escalating = self.receipt(
            self._ESCALATING, "refuted", ({**_FINDING, "id": "F-9"},), stop=self._STOP
        )
        self.assertIsNone(self.import_review(escalating))
        self.assert_import_matches_terms((None, "escalated"))

    def test_the_deficiency_lifted(self) -> None:
        self.refute()
        self.lift()
        self.assert_import_matches_terms(("no-deficiency", "no-deficiency"))

    def test_an_order_taking_no_block(self) -> None:
        self.accepted()
        self.refute()
        self.assert_import_matches_terms(("no-deficiency", "no-deficiency"))

    def test_a_paused_orders_find_block(self) -> None:
        self.paused_under_a_find_block()
        self.refute()
        self.assert_import_matches_terms(("no-deficiency", "another-stop"))

    def test_a_point_holding_no_line(self) -> None:
        self.refute()
        self.assert_import_matches_terms(
            ("point-holds-no-line", "point-holds-no-line"), point=TheBuyBackIsPerPoint._OTHER
        )


class APausedOrdersFindBlockTakesNoDeficiencyStop(_OperatorClearCase):
    """Ruling 264: under a paused order's carried-tag find block, the import books lines alone."""

    def test_the_import_books_its_lines_and_no_stop_beside_the_find_block(self) -> None:
        blocked = self.paused_under_a_find_block()
        self.refute()
        self.assertEqual(len(self.ledger_rows("discrepancy_recorded")), 1)
        recorded = self.ledger_rows("discrepancy_recorded")[0]
        self.assertEqual(recorded["grade"], "blocks-return-to-service")
        self.assertEqual(self.ledger_rows("work_package_blocked"), blocked)
        standing = standing_stop(self.ledger, _PACKAGE, _ORDER)
        assert standing is not None
        self.assertEqual(standing.trigger, "tag-discrepancy")

    def test_the_operator_clears_the_line_while_the_find_block_stands(self) -> None:
        self.paused_under_a_find_block()
        self.refute()
        line = self.line()
        self.assertIsNone(self.clear(line, **self._WORDS, **self._CAUSE))
        self.assertEqual(self.open_lines(), [])
        standing = standing_stop(self.ledger, _PACKAGE, _ORDER)
        assert standing is not None
        self.assertEqual(standing.trigger, "tag-discrepancy")


class EachReadIsTakenOnce(_FindingsCase):
    """Review findings 6 and 10(a): an unblock resolves its buy-back once, and an inspect
    request reads the open inspector's lines only when a deficiency stop is weighed."""

    def test_a_buy_back_unblock_resolves_the_buy_back_once(self) -> None:
        self.refute()
        line = self.line()
        entry = self.book_entry(self.performer(), line)
        review = self.reinspect(buy_back=[_bought(line, entry)])
        with mock.patch(
            "gzkit.work_package_run.bought_back", wraps=work_package_run.bought_back
        ) as resolved:
            self.assertIsNone(self.buy_back(review))
        # The mark, the evidence and the clears all carry the one read.
        self.assertEqual(resolved.call_count, 1)
        unblock = self.rows("work_package_unblocked")[-1]
        self.assertEqual((unblock["review"], unblock["dispatch_id"]), (review, self.last_qai))
        cleared = self.ledger_rows("discrepancy_cleared")
        self.assertEqual([c["discrepancy_id"] for c in cleared], [line])

    def test_an_inspect_request_with_no_stop_standing_reads_no_open_lines(self) -> None:
        self.assertIsNone(standing_stop(self.ledger, _PACKAGE, _ORDER))
        request = InspectRequest(
            work_package=_PACKAGE,
            order=_ORDER,
            point="not-a-point",
            model="sonnet",
            root=str(self.root.resolve()),
        )
        with mock.patch(
            "gzkit.mx.inspection.open_inspector_lines", wraps=inspection.open_inspector_lines
        ) as read:
            raised = _raised(
                lambda: record_inspection_dispatch(
                    load_catalog(self.root), self.ledger, request, input_digest=lambda: "d"
                )
            )
        # Refused past the order's check, at the point, with no stop weighed on the way.
        self.assertIsInstance(raised, InspectionError)
        self.assertIn("names no (I) point", " ".join(str(raised).split()))
        self.assertEqual(read.call_count, 0)


class TheRepairDispatchBooksTheHangingRework(test_inspection._RefutedHangCase):
    """Ruling 259: on a frozen order its deficiency stops, the Repair dispatch books the rework."""

    def entry(self, *lines: str, dispatch_id: str | None = None) -> str:
        dispatch_id = dispatch_id or self.dispatch
        event = record_entry_book(
            self.ledger,
            EntryBook(
                slug="rehang",
                dispatch=dispatch_id,
                description="Re-hung the tag on the hook's registration.",
                before="fires",
                after="silent",
                witness="uv run -m unittest tests.test_hook",
                discrepancies=lines,
            ),
            stamped_id=dispatch_id,
            mx_session_id=_SESSION,
        )
        return event.entry_id

    def entries(self) -> list[dict[str, Any]]:
        return [row for row in test_tag_out._rows(self.path) if row["event"] == "entry_booked"]

    def lines(self) -> list[str]:
        return [line.line.discrepancy_id for line in open_inspector_lines(self.ledger, _TAG_ORDER)]

    def refused(self, act: Callable[[], object], pins: str) -> None:
        """The entry is refused naming ruling 259 and *pins*, and no entry is written."""
        before = self.entries()
        raised = test_tag_out._raised(act)
        self.assertIsInstance(raised, EntryError)
        message = " ".join(str(raised).split())
        self.assertIn("ruling 259", message)
        self.assertIn(pins, message)
        self.assertEqual(self.entries(), before)

    def test_the_repair_dispatch_books_an_entry_citing_the_open_line(self) -> None:
        self.refuted()
        line = self.lines()[0]
        entry = self.entry(line)
        booked = self.entries()[-1]
        self.assertEqual(
            (booked["entry_id"], booked["dispatch_id"], booked["order"], booked["discrepancies"]),
            (entry, self.dispatch, _TAG_ORDER, [line]),
        )

    def test_an_entry_citing_no_line_is_refused(self) -> None:
        self.refuted()
        self.refused(self.entry, "cites no line")

    def test_an_entry_citing_a_line_not_an_open_inspectors_line_is_refused(self) -> None:
        self.refuted()
        line = self.lines()[0]
        self.refused(lambda: self.entry(line, "DSC-0099-absent"), "DSC-0099-absent")

    def test_with_no_deficiency_standing_the_entry_is_refused(self) -> None:
        self.hang()
        self.refused(lambda: self.entry("DSC-0001-absent"), "no inspector's deficiency stands")

    def test_a_dispatch_other_than_the_repair_dispatch_is_refused(self) -> None:
        self.refuted()
        line = self.lines()[0]
        other = self.seat_dispatch("Implementer", _TAG_ORDER)
        self.refused(lambda: self.entry(line, dispatch_id=other), "its live Repair dispatch")

    def test_the_buy_back_citing_the_entry_clears_the_line(self) -> None:
        point, _ = self.refuted()
        line = self.lines()[0]
        entry = self.entry(line)
        minted = str(self.inspect(point).event.dispatch_id)
        receipt = _rewritten(inspection_receipt(), buy_back=[_bought(line, entry)])
        self.ledger.append(
            acceptance_recorded_event(
                _TAG_ORDER, "review", receipt, check_tier="inspection", dispatch_id=minted,
                point=point,
            )
        )  # fmt: skip
        request = UnblockRequest(
            work_package=test_tag_out._REPAIR, order=_TAG_ORDER, answer="buy-back",
            review=review_id(receipt),
        )  # fmt: skip
        record_work_package_unblock(self.catalog, self.ledger, request, mx_session_id=_SESSION)
        self.assertEqual(self.lines(), [])
        self.assertIsNone(standing_stop(self.ledger, test_tag_out._REPAIR, _TAG_ORDER))


class TheReInspectionsBriefNamesItsPointsLines(test_inspection._RefutedHangCase):
    """Ruling 260: the re-inspection's brief lists its point's open lines as the ones to buy."""

    def test_the_brief_lists_the_points_lines_and_says_others_stand(self) -> None:
        point, other = self.refuted()
        elsewhere = test_inspection.InspectorFinding(finding_id="F-2", description="Leaks.")
        rejection = test_inspection.InspectorRejection(
            order=test_inspection._ORDER, work_package=test_inspection._REPAIR, point=other,
            review_id="cd" * 32, dispatch_id="D-00000000000000e1", findings=(elsewhere,),
        )  # fmt: skip
        for line in test_inspection.inspector_rejection_lines(
            self.ledger, rejection, mx_session_id="mx-s"
        ):
            self.ledger.append(test_inspection.ledger_row(line))
        lines = self.inspect(point).brief.splitlines()
        named = [text for text in lines if text.startswith("- DSC-")]
        self.assertEqual(len(named), 1, "the point's one open line alone is listed")
        self.assertIn(self._FINDING.description, named[0])
        self.assertNotIn(elsewhere.description, " ".join(lines))
        self.assertIn("other points", " ".join(lines))


class TheBriefOffersTheBuyBackWhileTheDeficiencyStands(test_inspection._RefutedHangCase):
    """Ruling 265: the brief asks for a `buy_back` only while the order's inspector's
    deficiency stands; with none standing, the lines are the operator's to clear."""

    # output-contract: the brief is the inspector's instructions, relayed unaltered (246).

    def test_with_the_deficiency_standing_the_brief_asks_for_the_buy_back(self) -> None:
        point, _ = self.refuted()
        brief = " ".join(self.inspect(point).brief.split())
        self.assertIn('To buy back, return "accepted"', brief)
        self.assertNotIn('Return no "buy_back"', brief)

    def test_with_none_standing_the_brief_lists_the_lines_and_asks_for_no_buy_back(
        self,
    ) -> None:
        point, _ = self.refuted(stop=False)
        lines = self.inspect(point).brief.splitlines()
        brief = " ".join(" ".join(lines).split())
        self.assertEqual(len([text for text in lines if text.startswith("- DSC-")]), 1)
        self.assertNotIn("To buy back", brief)
        self.assertIn("no inspector's deficiency stands", brief)
        self.assertIn('Return no "buy_back" and no "stop"', brief)
        # A refuted return books a new deficiency where the order takes a block (ruling 252).
        self.assertIn("a new inspector's deficiency", brief)


class TheEscalatedDeficiencysBriefOffersNoStop(test_inspection._RefutedHangCase):
    """Ruling 258: while the deficiency stands escalated, a second `stop` is refused, so the
    re-inspection's brief offers the buy-back and no `stop`."""

    # output-contract: the brief is the inspector's instructions, relayed unaltered (246).

    def test_the_brief_offers_the_buy_back_and_no_stop(self) -> None:
        point, _ = self.refuted()
        # The escalation a refuted re-inspection's typed stop books (ruling 258).
        self.ledger.append(
            ledger_row(
                WorkPackageUnblockedEvent.model_validate(
                    {"event": "work_package_unblocked", "id": test_inspection._ORDER,
                     "work_package": test_inspection._REPAIR, "order": test_inspection._ORDER,
                     "answer": "escalate", "dispatch_id": "D-00000000000000e9",
                     "inspector_stop": {"trigger": "scope-change", "reason": "Rewrote it."},
                     "covered": ()}
                )
            )
        )  # fmt: skip
        standing = standing_stop(self.ledger, test_inspection._REPAIR, test_inspection._ORDER)
        assert standing is not None
        self.assertTrue(standing.escalated)
        brief = " ".join(self.inspect(point).brief.split())
        self.assertIn('To buy back, return "accepted"', brief)
        self.assertNotIn('"stop": {"trigger"', brief)
        self.assertIn("stands escalated", brief)


class TheBriefOffersWhatTheTermsSay(test_inspection._RefutedHangCase):
    """Ruling 265's class: the brief offers a `buy_back` or `stop` exactly where the
    re-inspection's terms admit it, and says what a refuted return books as they do."""

    # output-contract: the brief is the inspector's instructions, relayed unaltered (246).

    _REFUTED: ClassVar[dict[str, str]] = {
        "new-deficiency": "a new inspector's deficiency",
        "alone": "lines alone",
        "refused": "is refused while",
    }

    def test_each_terms_offers_what_it_admits(self) -> None:
        point_id, other = self.refuted()
        order = test_inspection._ORDER
        point = next(item for item in owed_points(self.ledger, order) if item.point_id == point_id)
        lines = tuple(open_inspector_lines(self.ledger, order))
        deficiency = standing_stop(self.ledger, test_inspection._REPAIR, order)
        assert deficiency is not None
        holds = {
            "standing": deficiency,
            "escalated": deficiency.model_copy(
                update={"escalated": True, "escalated_for": "scope-change"}
            ),
            "another": deficiency.model_copy(update={"trigger": "tag-discrepancy"}),
            "none": None,
        }
        for name, subject, takes_block in (
            ("standing", point_id, True),
            ("escalated", point_id, True),
            ("none", point_id, True),
            ("none", point_id, False),
            ("another", point_id, False),
            ("another", point_id, True),
            ("standing", other, True),
        ):
            with self.subTest(stop=name, point=subject, takes_block=takes_block):
                terms = ReinspectionTerms(
                    standing=holds[name], point=subject, lines=lines, takes_block=takes_block
                )
                composed = compose_brief(point, "D-0000000000000001", "/r", "d", terms=terms)
                brief = " ".join(composed.split())
                self.assertEqual('"buy_back": one' in brief, terms.buy_back)
                self.assertEqual('"stop": {"trigger"' in brief, terms.stop)
                if terms.held and not terms.buy_back:
                    said = {key for key, text in self._REFUTED.items() if text in brief}
                    self.assertEqual(said, {terms.refuted_books})


class TheBuyBacksLinesAreInIdOrder(_FindingsCase):
    """Confirming review nit 3: `BuyBackRead.lines` is `discrepancy_id` order whatever its
    constructor, not only the order `bought_back` sorts its items into."""

    def test_lines_are_sorted_from_items_given_out_of_order(self) -> None:
        def item(line: str) -> BuyBack:
            return BuyBack(discrepancy_id=line, root_cause="cause", corrective_action="action")

        read = work_package_run.BuyBackRead(
            review_id="r",
            dispatch_id="d",
            items=(item("DSC-0002-b"), item("DSC-0001-a")),
            stop_stands=False,
        )
        self.assertEqual(read.lines, ("DSC-0001-a", "DSC-0002-b"))
