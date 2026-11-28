"""The typed resolution: RP-12 O5 task 3.

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: a resolution is one answer
from a closed list fitted to its trigger, carrying the resolver's mark and evidence the
ledger resolves, refused from anyone but the named resolver, for an answer the trigger
does not allow, or with evidence the ledger does not resolve (ruling 13). The
inspector's deficiency is seated with its buy-back and the surveillance hold with its
resolution, each refused until O6 and O8 build them (ruling 213). The coordinator's mark
is the open MX session's id, read from the marker, and its answer is refused on a
subagent's stamped call (ruling 214). Rework and a tag discrepancy take the remedy's
authorization, which clears nothing and admits that remedy's acts alone, then rework done
or tag corrected citing the evidence booked since (ruling 215). Escalate is the
coordinator's, once, on an unclear procedure; the operator then answers with the
pen-and-ink change or a change order on their words (ruling 216). A pen-and-ink change's
commit is resolved by git (ruling 217). A rework remedy admits the stopped order's
performer dispatch, its entries and its footprint writes by both fence arms; a tag
discrepancy's the Restoration dispatch and the clear on the stopped surface, never the
coordinator's clearance (ruling 218). A refusal writes nothing.
"""

import subprocess
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, get_args, override

from gzkit.cli.parser_wp import STOP_ANSWERS as VERB_ANSWERS
from gzkit.events import (
    ESCALATED_ANSWERS,
    NON_CLEARING_ANSWERS,
    STOP_ANSWERS,
    StopAnswer,
    TagClearanceAuthorizedEvent,
    TagClearedEvent,
    TagHungEvent,
    WorkPackageBlockedEvent,
    WorkPackageChangedEvent,
    WorkPackageUnblockedEvent,
    unblock_clears,
)
from gzkit.hooks.guards import _work_package_commit_refusal
from gzkit.ledger import ledger_row
from gzkit.models.catalog import Departure
from gzkit.mx.entries import EntryBook, EntryError, record_entry_book
from gzkit.mx.git_commits import GitCommitReader
from gzkit.mx.tag_out import LINE_ITEM, TagOutError, record_tag_clear, record_tag_clearance
from gzkit.order_ledger import OrderLedgerError, OrderMove, record_order_transition
from gzkit.pipeline_stage_fence import work_package_write_refusal
from gzkit.work_package_fence import fenced_packages
from gzkit.work_package_ledger import WorkPackageLedgerError, is_held, standing_stop
from gzkit.work_package_run import (
    DispatchRequest,
    UnblockRequest,
    record_work_package_dispatch,
    record_work_package_unblock,
)
from tests.commands.common import _isolated_git_env
from tests.test_stop_hold import _IMPORT, _PATH, _SESSION, _SIBLING, _STAMP, _HoldCase
from tests.test_stop_record import (
    _ORDER,
    _REPAIR,
    OPERATOR_WORDS,
    SESSION,
    FakeCommits,
    _rows,
    _seat_entry,
    _seat_tag,
    _StopCase,
    amending_commit,
    seat_change_order,
)

#: Each trigger's answers, written out from rulings 13, 213, 215 and 216, so the table the
#: code reads is compared to the rulings and never to itself.
_ANSWERS_FROM_RULINGS: dict[str, tuple[str, ...]] = {
    "unclear-procedure": ("pen-and-ink", "escalate"),
    "rework": ("remedy-authorized", "rework-done"),
    "tag-discrepancy": ("remedy-authorized", "tag-corrected"),
    "surveillance-hold": ("surveillance-resolved",),
    "out-of-specification": ("change-order", "accepted-departure"),
    "destructive": ("operator-ruling",),
    "scope-change": ("change-order",),
    "inspector-deficiency": ("buy-back",),
    "operator-decision": ("operator-ruling",),
}
_SURFACE = "check:module-size"


class TheAnswerListIsClosed(unittest.TestCase):
    """Rulings 13 and 213: ten answers, every trigger seated, the verb offering all ten."""

    def test_every_trigger_takes_the_answers_its_rulings_give(self) -> None:
        self.assertEqual(STOP_ANSWERS, _ANSWERS_FROM_RULINGS)

    def test_the_list_is_ten_and_each_answer_fits_a_trigger(self) -> None:
        answers = set(get_args(StopAnswer))
        self.assertEqual(len(answers), 10)
        self.assertEqual({a for fits in STOP_ANSWERS.values() for a in fits}, answers)

    def test_the_verb_offers_the_closed_list(self) -> None:
        self.assertEqual(VERB_ANSWERS, get_args(StopAnswer))

    def test_an_escalated_stop_takes_the_operators_two(self) -> None:
        self.assertEqual(ESCALATED_ANSWERS, ("pen-and-ink", "change-order"))

    def test_escalate_and_the_remedy_clear_nothing_and_a_row_before_task_3_clears(self) -> None:
        self.assertEqual(NON_CLEARING_ANSWERS, frozenset({"escalate", "remedy-authorized"}))
        self.assertFalse(unblock_clears({"answer": "escalate"}))
        self.assertTrue(unblock_clears({"answer": "rework-done"}))
        self.assertTrue(unblock_clears({"ruling": "go on", "operator": "g0"}))


class TheStoredResolution(unittest.TestCase):
    """Rulings 13 and 214: one mark, the operator's words or the MX session, and the
    evidence its answer cites; a row booked before task 3 parses."""

    _ROW: ClassVar[dict[str, object]] = {
        "event": "work_package_unblocked",
        "id": _ORDER,
        "work_package": _REPAIR,
        "order": _ORDER,
        "covered": [],
    }

    def test_a_row_booked_before_task_3_parses_as_the_operators_ruling(self) -> None:
        event = WorkPackageUnblockedEvent.model_validate({**self._ROW, **OPERATOR_WORDS})
        self.assertIsNone(event.answer)
        self.assertTrue(unblock_clears(event.model_dump()))

    def test_a_row_with_two_marks_or_none_is_refused(self) -> None:
        for marks in ({**OPERATOR_WORDS, "mx_session_id": SESSION}, {}, {"ruling": "go on"}):
            with self.subTest(marks=marks), self.assertRaises(ValueError):
                WorkPackageUnblockedEvent.model_validate(
                    {**self._ROW, "answer": "operator-ruling", **marks}
                )

    def test_evidence_off_its_answer_or_missing_from_it_is_refused(self) -> None:
        coordinator = {"mx_session_id": SESSION}
        for fields in (
            {"answer": "remedy-authorized", "entries": ["ENT-01-rework"]},
            {"answer": "rework-done"},
            {"answer": "remedy-authorized", "exit_taken": "terminate"},
        ):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                WorkPackageUnblockedEvent.model_validate({**self._ROW, **coordinator, **fields})


class _ResolveCase(_StopCase):
    """The order commenced with its Implementer dispatched; the resolver's answers."""

    def answer(
        self,
        answer: str | None,
        *,
        words: dict[str, str] | None = None,
        mx: str | None = SESSION,
        stamped: bool = False,
        commits: FakeCommits | None = None,
        **fields: object,
    ) -> WorkPackageUnblockedEvent:
        request = UnblockRequest.model_validate(
            {"work_package": _REPAIR, "order": _ORDER, "answer": answer, **(words or {}), **fields}
        )
        return record_work_package_unblock(
            self.catalog,
            self.ledger,
            request,
            stamped=stamped,
            mx_session_id=mx,
            commits=commits,
        )

    def refused_answer(self, answer: str | None, **kwargs: object) -> str:
        """Assert the answer is refused and nothing is written.

        Returns:
            The refusal's message.

        """
        before = _rows(self.path)
        with self.assertRaises(WorkPackageLedgerError) as caught:
            self.answer(answer, **kwargs)  # ty: ignore[invalid-argument-type]
        self.assertEqual(_rows(self.path), before, "a refusal writes nothing")
        return str(caught.exception)

    def seat_stop(self, trigger: str, **fields: object) -> None:
        """Seat a stop no writer books yet, its route the trigger's (rulings 207 and 213)."""
        row = {
            "event": "work_package_blocked",
            "id": _ORDER,
            "work_package": _REPAIR,
            "order": _ORDER,
            "reason": "r",
            "next_operator_action": "n",
            "fix_cycles": {},
            "refutations": {},
            "bound": 2,
            "at_bound": [],
            "held": [],
            "exits_used": [],
            "reopened": [],
            "trigger": trigger,
            **fields,
        }
        self.ledger.append(ledger_row(WorkPackageBlockedEvent.model_validate(row)))


class TheAnswerFitsTheTrigger(_ResolveCase):
    """Ruling 13: one answer its trigger allows; the operator's ruling the block's default."""

    def test_no_answer_on_the_operators_decision_is_the_operators_ruling(self) -> None:
        self.stop("operator-decision", order=_ORDER)
        event = self.answer(None, words=OPERATOR_WORDS)
        self.assertEqual(event.answer, "operator-ruling")
        self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))

    def test_no_answer_on_another_trigger_is_refused_naming_its_answer(self) -> None:
        self.stop("destructive", order=_ORDER)
        self.assertIn("operator-ruling", self.refused_answer(None, words=OPERATOR_WORDS))

    def test_an_answer_the_trigger_does_not_take_is_refused(self) -> None:
        for trigger, answer in (
            ("rework", "pen-and-ink"),
            ("destructive", "change-order"),
            ("operator-decision", "rework-done"),
            ("scope-change", "accepted-departure"),
        ):
            with self.subTest(trigger=trigger, answer=answer):
                self.stop(trigger, order=_ORDER)
                self.refused_answer(answer, words=OPERATOR_WORDS)
                self.clear_stop()

    def test_an_answer_outside_the_closed_list_is_refused(self) -> None:
        self.stop("operator-decision", order=_ORDER)
        self.refused_answer("lifted", words=OPERATOR_WORDS)

    def test_the_inspectors_deficiency_takes_the_buy_back_refused_until_o6(self) -> None:
        self.seat_stop("inspector-deficiency", reach="order", resolver="inspector")
        self.assertIn("O6", self.refused_answer("buy-back"))

    def test_the_surveillance_hold_takes_its_resolution_refused_until_o8(self) -> None:
        self.seat_stop(
            "surveillance-hold", reach="surface", resolver="coordinator", surface=_SURFACE
        )
        self.assertIn("O8", self.refused_answer("surveillance-resolved"))


class TheResolverMarksIt(_ResolveCase):
    """Rulings 12, 13 and 214: the named resolver alone, by its own mark."""

    def test_a_coordinators_answer_on_a_subagents_call_is_refused(self) -> None:
        self.stop("rework", order=_ORDER)
        self.refused_answer("remedy-authorized", stamped=True)

    def test_a_coordinators_answer_with_no_mx_session_is_refused(self) -> None:
        self.stop("rework", order=_ORDER)
        self.assertIn("gz-mx", self.refused_answer("remedy-authorized", mx=None))

    def test_a_coordinators_answer_carrying_the_operators_words_is_refused(self) -> None:
        self.stop("rework", order=_ORDER)
        self.refused_answer("remedy-authorized", words=OPERATOR_WORDS)

    def test_a_coordinators_answer_carries_the_mx_session_and_no_words(self) -> None:
        self.stop("rework", order=_ORDER)
        event = self.answer("remedy-authorized")
        self.assertEqual((event.mx_session_id, event.ruling, event.operator), (SESSION, None, None))

    def test_an_operators_answer_without_the_operators_words_is_refused(self) -> None:
        self.stop("destructive", order=_ORDER)
        self.refused_answer("operator-ruling")
        self.refused_answer("operator-ruling", words={"ruling": "go on", "operator": " "})

    def test_an_operators_answer_carries_the_words_and_no_mx_session(self) -> None:
        self.stop("destructive", order=_ORDER)
        event = self.answer("operator-ruling", words=OPERATOR_WORDS)
        self.assertEqual((event.ruling, event.operator, event.mx_session_id), ("go on", "g0", None))


class AnUnclearProcedureEscalates(_ResolveCase):
    """Ruling 216: escalate is the coordinator's, once; the operator then answers."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.stop("unclear-procedure", order=_ORDER)

    def escalate(self) -> None:
        self.answer("escalate")

    def test_escalate_clears_nothing_and_hands_the_stop_to_the_operator(self) -> None:
        self.escalate()
        hold = standing_stop(self.ledger, _REPAIR, _ORDER)
        assert hold is not None
        self.assertTrue(hold.escalated)
        self.assertEqual(hold.resolver, "operator")
        self.assertTrue(is_held(self.ledger, _REPAIR, _ORDER))

    def test_escalate_is_given_once(self) -> None:
        self.escalate()
        self.refused_answer("escalate")

    def test_once_escalated_the_coordinator_no_longer_answers(self) -> None:
        self.escalate()
        commit = amending_commit()
        self.refused_answer("pen-and-ink", commit=commit.sha, commits=FakeCommits(commit))

    def test_once_escalated_the_operator_answers_with_the_pen_and_ink_change(self) -> None:
        self.escalate()
        commit = amending_commit()
        event = self.answer(
            "pen-and-ink", words=OPERATOR_WORDS, commit=commit.sha, commits=FakeCommits(commit)
        )
        self.assertEqual(event.commit, commit.sha)
        self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))

    def test_once_escalated_the_operator_answers_with_a_change_order(self) -> None:
        self.escalate()
        seat_change_order(self.ledger, _REPAIR)
        self.answer("change-order", words=OPERATOR_WORDS)
        self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))

    def test_a_change_order_waits_on_the_escalation(self) -> None:
        seat_change_order(self.ledger, _REPAIR)
        self.refused_answer("change-order", words=OPERATOR_WORDS)
        self.refused_answer("change-order")


class APenAndInkChangeIsResolvedByGit(_ResolveCase):
    """Ruling 217: the commit exists, is on HEAD, follows the stop and touches a procedure."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.stop("unclear-procedure", order=_ORDER)

    def cite(self, **fields: object) -> str:
        commit = amending_commit(**fields)
        return self.refused_answer("pen-and-ink", commit=commit.sha, commits=FakeCommits(commit))

    def test_no_commit_cited_is_refused(self) -> None:
        self.refused_answer("pen-and-ink", commits=FakeCommits(amending_commit()))

    def test_a_commit_git_does_not_hold_is_refused(self) -> None:
        self.refused_answer("pen-and-ink", commit="cd" * 20, commits=FakeCommits())

    def test_a_commit_off_heads_history_is_refused(self) -> None:
        self.cite(on_head=False)

    def test_a_commit_before_the_stop_is_refused(self) -> None:
        self.cite(committed_at=(datetime.now(UTC) - timedelta(hours=1)).isoformat())

    def test_a_commit_touching_only_product_code_or_nothing_is_refused(self) -> None:
        for paths in (("src/gzkit/stamp.py",), ()):
            with self.subTest(paths=paths):
                self.cite(paths=paths)

    def test_the_commit_is_recorded_by_its_full_id(self) -> None:
        commit = amending_commit(paths=("src/gzkit/stamp.py", "docs/procedure.md"))
        commits = FakeCommits(commit)
        event = self.answer("pen-and-ink", commit=commit.sha[:9], commits=commits)
        self.assertEqual(event.commit, commit.sha)
        self.assertEqual(commits.reads, [commit.sha[:9]])
        self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))


class ReworkIsAuthorizedThenDone(_ResolveCase):
    """Ruling 215: the remedy's authorization, then rework done on entries booked since."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.stop("rework", order=_ORDER)

    def test_the_remedy_clears_nothing(self) -> None:
        self.answer("remedy-authorized")
        booked = self.ledger.query(event_type="work_package_unblocked")[-1]
        hold = standing_stop(self.ledger, _REPAIR, _ORDER)
        assert hold is not None
        self.assertEqual(hold.remedy_since, booked.ts)
        self.assertTrue(is_held(self.ledger, _REPAIR, _ORDER))

    def test_the_remedy_is_authorized_once(self) -> None:
        self.answer("remedy-authorized")
        self.refused_answer("remedy-authorized")

    def test_rework_done_waits_on_the_remedy(self) -> None:
        entry = _seat_entry(self.ledger, _REPAIR, _ORDER)
        self.refused_answer("rework-done", entries=(entry,))

    def test_rework_done_cites_its_entries(self) -> None:
        self.answer("remedy-authorized")
        self.refused_answer("rework-done")

    def test_an_entry_unbooked_on_another_order_or_before_the_remedy_is_refused(self) -> None:
        early = _seat_entry(self.ledger, _REPAIR, _ORDER)
        self.answer("remedy-authorized")
        elsewhere = _seat_entry(self.ledger, _REPAIR, "ORD-09-else")
        for entry in ("ENT-80-none", elsewhere, early):
            with self.subTest(entry=entry):
                self.refused_answer("rework-done", entries=(entry,))

    def test_rework_done_on_entries_booked_since_clears_the_stop(self) -> None:
        self.answer("remedy-authorized")
        entry = _seat_entry(self.ledger, _REPAIR, _ORDER)
        event = self.answer("rework-done", entries=(entry, entry))
        self.assertEqual(event.entries, (entry,))
        self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))


class ATagDiscrepancyIsAuthorizedThenCorrected(_ResolveCase):
    """Ruling 215: the remedy's authorization, then tag corrected on its surface's events."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.stop("tag-discrepancy", by_tag_clear=True, order=_ORDER, surface=_SURFACE)

    def test_tag_corrected_waits_on_the_remedy(self) -> None:
        tag = _seat_tag(self.ledger, _REPAIR, _ORDER, _SURFACE)
        self.refused_answer("tag-corrected", tags=(tag,))

    def test_a_tag_on_another_surface_is_refused(self) -> None:
        self.answer("remedy-authorized")
        tag = _seat_tag(self.ledger, _REPAIR, _ORDER, "check:other")
        self.refused_answer("tag-corrected", tags=(tag,))

    def test_a_tag_with_no_tag_out_event_since_the_remedy_is_refused(self) -> None:
        tag = _seat_tag(self.ledger, _REPAIR, _ORDER, _SURFACE)
        self.answer("remedy-authorized")
        self.refused_answer("tag-corrected", tags=(tag,))

    def test_tag_corrected_on_the_surfaces_events_since_clears_the_stop(self) -> None:
        self.answer("remedy-authorized")
        tag = _seat_tag(self.ledger, _REPAIR, _ORDER, _SURFACE)
        self.assertEqual(self.answer("tag-corrected", tags=(tag,)).tags, (tag,))
        self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))


class AResultOutsideItsSpecification(_ResolveCase):
    """Ruling 13: a change order, or an accepted departure from specification, since."""

    @override
    def setUp(self) -> None:
        super().setUp()
        (package,) = self.catalog.work_packages
        departures = (
            Departure(
                id="DEP-1",
                description="Waived.",
                form="waiver",
                duration="permanent",
                clear_by=None,
                req=None,
            ),
            Departure(
                id="DEP-2",
                description="Deviated.",
                form="deviation",
                duration="permanent",
                clear_by=None,
                req=None,
            ),
        )
        self.catalog = self.catalog.model_copy(
            update={"work_packages": (package.model_copy(update={"departures": departures}),)}
        )

    def test_a_change_order_before_the_stop_is_refused(self) -> None:
        seat_change_order(self.ledger, _REPAIR)
        self.stop("out-of-specification", order=_ORDER)
        self.refused_answer("change-order", words=OPERATOR_WORDS)

    def test_a_change_order_since_clears_and_is_cited_by_its_ts(self) -> None:
        self.stop("out-of-specification", order=_ORDER)
        seat_change_order(self.ledger, _REPAIR)
        change = self.ledger.query(event_type="work_package_changed")[-1]
        event = self.answer("change-order", words=OPERATOR_WORDS)
        self.assertEqual(event.change_booked_at, change.ts)
        self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))

    def test_an_accepted_departure_is_a_waiver_recorded_since(self) -> None:
        self.stop("out-of-specification", order=_ORDER)
        # A waiver not recorded since the stop is no evidence, and a deviation recorded is
        # not an accepted departure.
        self.refused_answer("accepted-departure", words=OPERATOR_WORDS, departure="DEP-1")
        seat_departure(self, "DEP-2")
        self.refused_answer("accepted-departure", words=OPERATOR_WORDS, departure="DEP-2")
        seat_departure(self, "DEP-1")
        event = self.answer("accepted-departure", words=OPERATOR_WORDS, departure="DEP-1")
        self.assertEqual(event.departure, "DEP-1")
        self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))


def seat_departure(case: _ResolveCase, item: str) -> None:
    """Seat a departure recorded on the package by hand; `gz wp change` refuses on its own."""
    row = {
        "event": "work_package_changed",
        "id": _REPAIR,
        "work_package": _REPAIR,
        "rung": "departure",
        "approver": "operator",
        "change": "Waived.",
        "item": item,
        "form": "waiver" if item == "DEP-1" else "deviation",
        "duration": "permanent",
    }
    case.ledger.append(ledger_row(WorkPackageChangedEvent.model_validate(row)))


class EvidenceAndExitsFitTheAnswer(_ResolveCase):
    """Ruling 13 and RO-14 ruling 12: evidence an answer does not cite, and an exit off
    the operator's decision owed, are refused."""

    def test_evidence_an_answer_does_not_cite_is_refused(self) -> None:
        self.stop("rework", order=_ORDER)
        entry = _seat_entry(self.ledger, _REPAIR, _ORDER)
        self.refused_answer("remedy-authorized", entries=(entry,))
        self.refused_answer("remedy-authorized", commit="ab" * 20)

    def test_an_exit_off_the_operators_decision_is_refused(self) -> None:
        self.stop("destructive", order=_ORDER)
        self.refused_answer("operator-ruling", words=OPERATOR_WORDS, exit_taken="terminate")
        self.refused_answer("operator-ruling", words=OPERATOR_WORDS, req="REQ-1")

    def test_the_operators_decision_still_takes_its_exit(self) -> None:
        self.stop("operator-decision", order=_ORDER)
        event = self.answer(None, words=OPERATOR_WORDS, exit_taken="terminate")
        self.assertEqual(event.exit_taken, "terminate")


class _RemedyCase(_HoldCase):
    """Rulings 215 and 218 on the hold: the remedy admits its acts and no other."""

    def answer(self, answer: str, order: str = _IMPORT, **fields: object) -> None:
        request = UnblockRequest.model_validate(
            {"work_package": _STAMP, "order": order, "answer": answer, **fields}
        )
        record_work_package_unblock(self.catalog, self.ledger, request, mx_session_id=_SESSION)

    def book(self, role: str, order: str = _IMPORT) -> str:
        req = "REQ-1" if order == _IMPORT else "REQ-2"
        request = DispatchRequest(
            work_package=_STAMP,
            role=role,
            model="opus",
            req=None if role in {"Restoration", "Repair"} else req,
            root=self.root.resolve().as_posix(),
            order=order,
        )
        return str(record_work_package_dispatch(self.catalog, self.ledger, request).dispatch_id)

    def entry(self, dispatch: str) -> object:
        book = EntryBook(
            slug="stamp-import",
            dispatch=dispatch,
            description="The stamp imports again.",
            before="fails",
            after="passes",
            witness="uv run -m unittest tests.test_stamp",
        )
        return record_entry_book(self.ledger, book, stamped_id=dispatch, mx_session_id=_SESSION)


class AReworkRemedyAdmitsItsOrdersWork(_RemedyCase):
    """Ruling 218: a performer's dispatch on the stopped order, its entries and its footprint
    writes by both fence arms; everything else stays held."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.early = self.book("Implementer")
        self.stop("rework")

    def test_before_the_remedy_the_orders_work_is_held(self) -> None:
        self.refused(WorkPackageLedgerError, lambda: self.book("Implementer"))
        self.refused(EntryError, lambda: self.entry(self.early))
        self.assertIsNotNone(work_package_write_refusal(self.root, "src/stamp.py"))

    def test_the_remedy_admits_a_performers_dispatch_and_its_entries(self) -> None:
        self.answer("remedy-authorized")
        self.assertTrue(self.book("Implementer").startswith("D-"))
        self.assertEqual(getattr(self.entry(self.early), "order", None), _IMPORT)

    def test_the_remedy_admits_no_reviewer(self) -> None:
        self.answer("remedy-authorized")
        self.refused(WorkPackageLedgerError, lambda: self.book("SpecReviewer"))

    def test_the_remedy_admits_no_lifecycle_move(self) -> None:
        self.answer("remedy-authorized")
        move = OrderMove.model_validate(
            {"order": _IMPORT, "to_state": "accepted", "evidence": "evt-2"}
        )
        self.refused(
            OrderLedgerError, lambda: record_order_transition(self.catalog, self.ledger, move)
        )

    def test_the_remedy_admits_writes_inside_the_footprint_by_both_arms(self) -> None:
        self.answer("remedy-authorized")
        self.assertIsNone(work_package_write_refusal(self.root, "src/stamp.py"))
        self.assertIsNone(_work_package_commit_refusal(self.root, ["src/stamp.py"]))

    def test_a_write_outside_the_footprint_stays_held_by_both_arms(self) -> None:
        self.answer("remedy-authorized")
        self.assertIsNotNone(work_package_write_refusal(self.root, "src/other.py"))
        self.assertIsNotNone(_work_package_commit_refusal(self.root, ["src/other.py"]))

    def test_another_stop_on_the_order_holds_what_the_remedy_admits(self) -> None:
        self.answer("remedy-authorized")
        self.stop("scope-change", order=_SIBLING)
        self.refused(WorkPackageLedgerError, lambda: self.book("Implementer"))
        (fence,) = (fence for fence in fenced_packages(self.root) if fence.order == _IMPORT)
        self.assertTrue(fence.holds("src/stamp.py"), "the package stop admits no footprint")


class ATagRemedyAdmitsTheRestoration(_RemedyCase):
    """Ruling 218: the Restoration dispatch and the clear of a tag on the stopped surface,
    and not the coordinator's clearance, which the clear reuses."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.issue = self.seat_tag("TAG-01-stamp", _IMPORT, _PATH)
        hang = {
            **{field: getattr(self.issue, field) for field in LINE_ITEM},
            "event": "tag_hung",
            "id": self.issue.tag_id,
            "tag_id": self.issue.tag_id,
            "dispatch_id": "D-00000000000000aa",
            "issued_by_session": _SESSION,
            "mx_session_id": _SESSION,
        }
        self.ledger.append(ledger_row(TagHungEvent.model_validate(hang)))
        self.restorer = self.book("Restoration")

    def authorize_clearance(self) -> None:
        row = {
            "event": "tag_clearance_authorized",
            "id": self.issue.tag_id,
            "tag_id": self.issue.tag_id,
            "order": _IMPORT,
            "work_package": _STAMP,
            "hanging_dispatch_id": "D-00000000000000aa",
            "repair_activity": "not-available",
            "hanging_dispatch_over": "ended",
            "mx_session_id": _SESSION,
        }
        self.ledger.append(ledger_row(TagClearanceAuthorizedEvent.model_validate(row)))

    def clear(self) -> object:
        return record_tag_clear(
            self.catalog,
            self.ledger,
            self.issue.tag_id,
            self.restorer,
            "off",
            stamped_id=self.restorer,
            mx_session_id=_SESSION,
            read_refutations=lambda _order: {},
        )

    def test_before_the_remedy_the_restoration_and_the_clear_are_held(self) -> None:
        self.authorize_clearance()
        self.discrepancy(_PATH)
        self.refused(WorkPackageLedgerError, lambda: self.book("Restoration"))
        self.refused(TagOutError, self.clear)

    def test_the_remedy_admits_the_restoration_and_the_clear(self) -> None:
        self.authorize_clearance()
        self.discrepancy(_PATH)
        self.answer("remedy-authorized")
        self.assertTrue(self.book("Restoration").startswith("D-"))
        self.assertIsInstance(self.clear(), TagClearedEvent)
        self.answer("tag-corrected", tags=(self.issue.tag_id,))
        self.assertFalse(is_held(self.ledger, _STAMP, _IMPORT))

    def test_the_remedy_admits_no_clearance(self) -> None:
        self.discrepancy(_PATH)
        self.answer("remedy-authorized")
        refusal = self.refused(
            TagOutError,
            lambda: record_tag_clearance(self.ledger, self.issue.tag_id, mx_session_id=_SESSION),
        )
        self.assertIn("clearances among them", refusal)

    def test_the_remedy_admits_no_implementer(self) -> None:
        self.discrepancy(_PATH)
        self.answer("remedy-authorized")
        self.refused(WorkPackageLedgerError, lambda: self.book("Implementer"))

    def test_an_order_held_with_no_tag_on_the_surface_takes_no_restoration(self) -> None:
        self.discrepancy(_PATH)
        self.answer("remedy-authorized")
        self.assertTrue(is_held(self.ledger, _STAMP, _SIBLING), "its footprint covers the path")
        self.refused(WorkPackageLedgerError, lambda: self.book("Restoration", order=_SIBLING))


class TheGitReader(unittest.TestCase):
    """Ruling 217's adapter, read against a real git in a temporary repository."""

    @override
    def setUp(self) -> None:
        self._dir = TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.root = Path(self._dir.name)
        self.git("init", "-q")
        self.first = self.commit("docs/procedure.md", "Step 3.\n")

    def git(self, *args: str) -> str:
        identity = ["-c", "user.name=g0", "-c", "user.email=g0@example.invalid"]
        return subprocess.run(  # noqa: S603 - a fixture's git, in its own repository
            ["git", *identity, *args],
            cwd=self.root,
            env=_isolated_git_env(),
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        ).stdout.strip()

    def commit(self, path: str, text: str) -> str:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        self.git("add", path)
        self.git("commit", "-q", "-m", f"change {path}")
        return self.git("rev-parse", "HEAD")

    def test_a_commit_on_head_reads_by_its_full_id_and_its_paths(self) -> None:
        read = GitCommitReader(self.root).read(self.first[:8])
        assert read is not None
        self.assertEqual(
            (read.sha, read.on_head, read.paths), (self.first, True, ("docs/procedure.md",))
        )
        self.assertIsNotNone(datetime.fromisoformat(read.committed_at).tzinfo)

    def test_a_ref_git_does_not_hold_reads_as_none(self) -> None:
        self.assertIsNone(GitCommitReader(self.root).read("0" * 40))

    def test_a_commit_off_heads_history_is_not_on_head(self) -> None:
        self.git("checkout", "-q", "-b", "aside")
        aside = self.commit("docs/aside.md", "Aside.\n")
        self.git("checkout", "-q", "-")
        read = GitCommitReader(self.root).read(aside)
        assert read is not None
        self.assertFalse(read.on_head)


if __name__ == "__main__":
    unittest.main()
