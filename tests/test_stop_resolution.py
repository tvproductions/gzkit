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
coordinator's clearance (ruling 218). A stopping exit outranks a rework remedy, which
admits nothing on a stopped order (ruling 219), the rework remedy alone, a tag
discrepancy's still admitting the Restoration dispatch and the clear there (ruling 233),
and a clear under the tag remedy that
finds the tag out of position again is refused naming the find (ruling 220). A refusal
writes nothing.
"""

import argparse
import contextlib
import json
import subprocess
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, ClassVar, get_args, override
from unittest import mock

from gzkit.cli.main import _build_parser
from gzkit.cli.parser_wp import STOP_ANSWERS as VERB_ANSWERS
from gzkit.commands.wp import wp_unblock_cmd
from gzkit.core.exceptions import PolicyBreachError
from gzkit.events import (
    ANSWER_EVIDENCE,
    ESCALATED_ANSWERS,
    EVIDENCE,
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
from gzkit.ledger import Ledger, LedgerEvent, ledger_row
from gzkit.models.catalog import Departure
from gzkit.mx.entries import EntryBook, EntryError, record_entry_book
from gzkit.mx.git_commits import CommitsUnreadableError, GitCommitReader
from gzkit.mx.marker import Condition, ConditionCause
from gzkit.mx.tag_out import (
    LINE_ITEM,
    TagOutError,
    record_tag_clear,
    record_tag_clearance,
    tag_log,
)
from gzkit.order_ledger import OrderLedgerError, OrderMove, record_order_transition
from gzkit.pipeline_stage_fence import work_package_write_refusal
from gzkit.work_package_fence import fenced_packages
from gzkit.work_package_ledger import (
    ChangeRequest,
    Hold,
    WorkPackageLedgerError,
    is_held,
    record_work_package_change,
    standing_stop,
)
from gzkit.work_package_run import (
    EVIDENCE_RESOLVERS,
    BlockRequest,
    CommitRead,
    CommitReaderNotWiredError,
    DispatchRequest,
    UnblockRequest,
    _check_mark,
    history_move,
    order_run_position,
    record_work_package_block,
    record_work_package_dispatch,
    record_work_package_unblock,
)
from tests.booked_ts import assert_returns_the_committed_ts
from tests.commands.common import _isolated_git_env
from tests.test_stop_hold import _IMPORT, _PATH, _SESSION, _SIBLING, _STAMP, _HoldCase
from tests.test_stop_record import (
    _ORDER,
    _REPAIR,
    AFTER_THE_STOP,
    OPERATOR_WORDS,
    SESSION,
    STORED_WORDS,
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
        event = WorkPackageUnblockedEvent.model_validate({**self._ROW, **STORED_WORDS})
        self.assertIsNone(event.answer)
        self.assertTrue(unblock_clears(event.model_dump()))

    def test_a_row_with_two_marks_or_none_is_refused(self) -> None:
        for marks in ({**STORED_WORDS, "mx_session_id": SESSION}, {}, {"ruling": "go on"}):
            with self.subTest(marks=marks), self.assertRaises(ValueError):
                WorkPackageUnblockedEvent.model_validate(
                    {**self._ROW, "answer": "operator-ruling", **marks}
                )

    def test_evidence_off_its_answer_or_missing_from_it_is_refused(self) -> None:
        coordinator = {"mx_session_id": SESSION}
        for fields in (
            {"answer": "remedy-authorized", "entries": ["ENT-0001-rework"]},
            {"answer": "rework-done"},
            {"answer": "remedy-authorized", "exit_taken": "terminate"},
        ):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                WorkPackageUnblockedEvent.model_validate({**self._ROW, **coordinator, **fields})


class _ResolveCase(_StopCase):
    """The order commenced with its Implementer dispatched; the resolver's answers."""

    def booking(self) -> str:
        """Read the booking of the order's standing stop, which its evidence names (232).

        Returns:
            The stop's booking.

        """
        hold = standing_stop(self.ledger, _REPAIR, _ORDER)
        self.assertIsNotNone(hold)
        return str(hold.booked_at if hold else "")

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

    def refused_answer(self, answer: str | None, *, pins: str, **kwargs: object) -> str:
        """Assert the answer is refused by the check ``pins`` names, and nothing is written.

        ``pins`` is a phrase of that check's own substance, so a test whose guard is
        removed fails even when a later check refuses the answer too.

        Returns:
            The refusal's message.

        """
        before = _rows(self.path)
        with self.assertRaises(WorkPackageLedgerError) as caught:
            self.answer(answer, **kwargs)  # ty: ignore[invalid-argument-type]
        self.assertEqual(_rows(self.path), before, "a refusal writes nothing")
        message = " ".join(str(caught.exception).split())
        self.assertIn(pins, message, "the refusal is its own check's")
        return message

    def amend(self, *, after: timedelta = AFTER_THE_STOP, **fields: object) -> CommitRead:
        """Compose the amending commit, committed ``after`` the stop's booking (217).

        Returns:
            The commit.

        """
        hold = standing_stop(self.ledger, _REPAIR, _ORDER)
        assert hold is not None
        return amending_commit(hold.booked_at, after=after, **fields)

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
        refusal = self.refused_answer(
            None, pins="is answered from the closed list", words=OPERATOR_WORDS
        )
        self.assertIn("operator-ruling", refusal)

    def test_an_answer_the_trigger_does_not_take_is_refused(self) -> None:
        for trigger, answer in (
            ("rework", "pen-and-ink"),
            ("destructive", "change-order"),
            ("operator-decision", "rework-done"),
            ("scope-change", "accepted-departure"),
        ):
            with self.subTest(trigger=trigger, answer=answer):
                self.stop(trigger, order=_ORDER)
                self.refused_answer(answer, pins=f"and not {answer!r}", words=OPERATOR_WORDS)
                self.clear_stop()

    def test_an_answer_outside_the_closed_list_is_refused(self) -> None:
        self.stop("operator-decision", order=_ORDER)
        self.refused_answer("lifted", pins="and not 'lifted'", words=OPERATOR_WORDS)

    def test_the_inspectors_deficiency_takes_the_buy_back_on_its_review(self) -> None:
        """Rulings 213 and 253: the buy-back is taken now, and cites the review that buys back."""
        self.seat_stop("inspector-deficiency", reach="order", resolver="inspector")
        self.refused_answer("buy-back", pins="names the accepted (I) review")

    def test_the_surveillance_hold_takes_its_resolution_refused_until_o8(self) -> None:
        self.seat_stop(
            "surveillance-hold", reach="surface", resolver="coordinator", surface=_SURFACE
        )
        self.refused_answer("surveillance-resolved", pins="refused until O8")


class TheResolverMarksIt(_ResolveCase):
    """Rulings 12, 13 and 214: the named resolver alone, by its own mark."""

    def test_a_coordinators_answer_on_a_subagents_call_is_refused(self) -> None:
        self.stop("rework", order=_ORDER)
        self.refused_answer("remedy-authorized", pins="stamped as a subagent's", stamped=True)

    def test_a_coordinators_answer_with_no_mx_session_is_refused(self) -> None:
        self.stop("rework", order=_ORDER)
        refusal = self.refused_answer("remedy-authorized", pins="no MX session is open", mx=None)
        self.assertIn("gz-mx", refusal)

    def test_a_coordinators_answer_carrying_the_operators_words_is_refused(self) -> None:
        self.stop("rework", order=_ORDER)
        self.refused_answer(
            "remedy-authorized", pins="never the operator's words", words=OPERATOR_WORDS
        )

    def test_a_coordinators_answer_carries_the_mx_session_and_no_words(self) -> None:
        self.stop("rework", order=_ORDER)
        event = self.answer("remedy-authorized")
        self.assertEqual((event.mx_session_id, event.ruling, event.operator), (SESSION, None, None))
        assert_returns_the_committed_ts(self, self.ledger, event)

    def test_an_operators_answer_without_the_operators_words_is_refused(self) -> None:
        self.stop("destructive", order=_ORDER)
        words = "the operator's words verbatim in --operator-text"
        self.refused_answer("operator-ruling", pins=words)
        self.refused_answer(
            "operator-ruling", pins=words, words={"operator_text": "go on", "attestor": " "}
        )

    def test_an_operators_answer_on_a_subagents_call_is_refused(self) -> None:
        """RP-12 rulings 17 and 32: the operator's answer is never given from a subagent."""
        self.stop("destructive", order=_ORDER)
        self.refused_answer(
            "operator-ruling", pins="stamped as a subagent's", words=OPERATOR_WORDS, stamped=True
        )

    def test_a_stamped_operators_answer_is_refused_before_any_other_refusal(self) -> None:
        """The stamped refusal answers first: an answer the trigger does not take, an exit
        off its answer and missing words are each refused only after it."""
        self.stop("destructive", order=_ORDER)
        cases: tuple[tuple[str, dict[str, str], dict[str, Any]], ...] = (
            ("rework-done", OPERATOR_WORDS, {}),
            ("operator-ruling", OPERATOR_WORDS, {"exit_taken": "terminate"}),
            ("operator-ruling", {}, {}),
        )
        for answer, words, fields in cases:
            with self.subTest(answer=answer, words=words, fields=fields):
                self.refused_answer(
                    answer, pins="stamped as a subagent's", stamped=True, words=words, **fields
                )

    def test_the_inspectors_answer_never_passes_on_the_coordinators_mark(self) -> None:
        # given an inspector's stop, whose mark ruling 253 reads from the buy-back's review
        # (ruling 234); the hold is built directly
        hold = Hold(
            work_package=_REPAIR,
            order=_ORDER,
            trigger="inspector-deficiency",
            reach="order",
            resolver="inspector",
            booked_at="2026-11-29T00:00:00+00:00",
        )
        request = UnblockRequest(work_package=_REPAIR, order=_ORDER, answer="buy-back")
        # when the answer carries the coordinator's MX session and names no review
        with self.assertRaises(WorkPackageLedgerError) as caught:
            _check_mark(
                Ledger(self.path), hold, "buy-back", request, stamped=False, mx_session_id=SESSION
            )
        # then it is refused, never read as the coordinator's: the mark is the review's
        message = " ".join(str(caught.exception).split())
        self.assertIn("names the accepted (I) review", message)
        self.assertIn("rulings 253", message)

    def test_an_operators_answer_carries_the_words_and_no_mx_session(self) -> None:
        self.stop("destructive", order=_ORDER)
        event = self.answer("operator-ruling", words=OPERATOR_WORDS)
        self.assertEqual((event.ruling, event.operator, event.mx_session_id), ("go on", "g0", None))


def _unblock_rows(ledger: Ledger) -> list[LedgerEvent]:
    return list(ledger.query(event_type="work_package_unblocked"))


class TheOperatorLiftsAnyStop(_ResolveCase):
    """Rulings 222 and 223: `gz wp unblock --lift` ends any standing stop, whatever its
    trigger or resolver, on the attestor and the operator's words alone, booked as a lift and
    not an answer; refused without both words, beside an answer, an exit or any evidence, on
    a run with no stop, or on a subagent's stamped call. A refusal writes nothing."""

    def lift(self) -> WorkPackageUnblockedEvent:
        return self.answer(None, words=OPERATOR_WORDS, lift=True)

    def refused_lift(
        self, *, pins: str, words: dict[str, str] | None = None, stamped: bool = False
    ) -> str:
        return self.refused_answer(
            None,
            pins=pins,
            words=OPERATOR_WORDS if words is None else words,
            stamped=stamped,
            lift=True,
        )

    def test_the_lift_ends_a_stop_whatever_its_trigger_or_resolver(self) -> None:
        stops = {
            "operator-decision": lambda: self.stop("operator-decision", order=_ORDER),
            "destructive": lambda: self.stop("destructive", order=_ORDER),
            "rework": lambda: self.stop("rework", order=_ORDER),
            "unclear-procedure": lambda: self.stop("unclear-procedure", order=_ORDER),
            "scope-change": lambda: self.stop("scope-change", order=_ORDER),
            "out-of-specification": lambda: self.stop("out-of-specification", order=_ORDER),
            "inspector-deficiency": lambda: self.seat_stop(
                "inspector-deficiency", reach="order", resolver="inspector"
            ),
            "surveillance-hold": lambda: self.seat_stop(
                "surveillance-hold", reach="surface", resolver="coordinator", surface=_SURFACE
            ),
        }
        for trigger, seat in stops.items():
            with self.subTest(trigger=trigger):
                seat()
                event = self.lift()
                self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))
                self.assertEqual(
                    (event.lift, event.answer, event.ruling, event.operator, event.mx_session_id),
                    (True, None, "go on", "g0", None),
                )
                self.assertEqual(event.covered, ())

    def test_a_reader_tells_the_lift_from_a_resolution(self) -> None:
        """Ruling 222: the run's history and position read the lift as lifted, not cleared."""
        # given: one stop resolved, then one lifted
        self.stop("operator-decision", order=_ORDER)
        resolved = self.answer(None, words=OPERATOR_WORDS)
        self.stop("operator-decision", order=_ORDER)
        lifted = self.lift()
        rows = {row.extra.get("lift", False): row for row in _unblock_rows(self.ledger)}
        # then
        self.assertEqual(history_move(rows[False]), resolved.answer)
        self.assertEqual(history_move(rows[True]), "lifted")
        self.assertTrue(lifted.lift)
        (order,) = (o for o in self.catalog.orders if o.id == _ORDER)
        position = order_run_position(self.catalog, self.ledger, order)
        assert position is not None
        self.assertEqual((position.event, position.move), ("work_package_unblocked", "lifted"))

    def test_the_lift_ends_an_escalated_stop_and_a_remedied_one(self) -> None:
        for trigger, first in (("unclear-procedure", "escalate"), ("rework", "remedy-authorized")):
            with self.subTest(trigger=trigger):
                self.stop(trigger, order=_ORDER)
                self.answer(first)
                self.lift()
                self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))

    def test_the_lift_without_both_words_is_refused(self) -> None:
        self.stop("rework", order=_ORDER)
        for words in (
            {},
            {"operator_text": "go on"},
            {"attestor": "g0"},
            {"operator_text": " ", "attestor": "g0"},
        ):
            with self.subTest(words=words):
                self.refused_lift(pins="is the operator's act", words=words)

    def test_the_lift_on_a_subagents_call_is_refused(self) -> None:
        self.stop("destructive", order=_ORDER)
        self.refused_lift(pins="stamped as a subagent's", stamped=True)

    def test_the_lift_beside_an_answer_an_exit_or_evidence_is_refused(self) -> None:
        self.stop("operator-decision", order=_ORDER)
        for fields in (
            {"answer": "operator-ruling"},
            {"exit_taken": "terminate"},
            {"req": "REQ-0001-stamp"},
            {"commit": "ab" * 20},
            {"entries": ("ENT-0001-rework",)},
            {"tags": ("TAG-0001-check",)},
            {"departure": "DEP-1"},
        ):
            with self.subTest(fields=fields):
                answer = fields.pop("answer", None)
                before = _rows(self.path)
                request = UnblockRequest.model_validate(
                    {"work_package": _REPAIR, "order": _ORDER, "answer": answer, "lift": True,
                     **OPERATOR_WORDS, **fields}
                )  # fmt: skip
                with self.assertRaises(WorkPackageLedgerError) as caught:
                    record_work_package_unblock(self.catalog, self.ledger, request)
                self.assertEqual(_rows(self.path), before, "a refusal writes nothing")
                self.assertIn("carries the operator's words alone", str(caught.exception))

    def test_a_stamped_lift_is_refused_before_any_other_refusal(self) -> None:
        """A subagent's lift is refused first, even on a run with no stop to lift."""
        self.refused_lift(pins="stamped as a subagent's", stamped=True)

    def test_the_lift_on_a_run_with_no_stop_is_refused(self) -> None:
        self.refused_lift(pins="is not blocked")

    def test_the_stored_lift_carries_the_words_alone(self) -> None:
        row = {**TheStoredResolution._ROW, "lift": True}
        event = WorkPackageUnblockedEvent.model_validate({**row, **STORED_WORDS})
        self.assertTrue(unblock_clears(event.model_dump()))
        for fields in (
            {**STORED_WORDS, "answer": "operator-ruling"},
            {**STORED_WORDS, "exit_taken": "terminate"},
            {**STORED_WORDS, "entries": ["ENT-0001-rework"]},
            {"mx_session_id": SESSION},
        ):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                WorkPackageUnblockedEvent.model_validate({**row, **fields})

    def test_the_verb_lifts_a_coordinators_stop_without_reading_the_marker(self) -> None:
        """Ruling 222: the lift is the operator's, so a marker not on never pre-empts it."""
        self.stop("rework", order=_ORDER)
        context = (Path(self._dir.name), self.catalog, self.ledger)
        with (
            mock.patch("gzkit.commands.wp._context", return_value=context),
            mock.patch("gzkit.mx.marker.condition", return_value=Condition(cause="exiting")),
            mock.patch("gzkit.commands.wp.GitCommitReader", return_value=FakeCommits()),
            mock.patch("gzkit.commands.wp.OutputFormatter"),
        ):
            wp_unblock_cmd(
                fields={"work_package": _REPAIR, "order": _ORDER, "lift": True, **OPERATOR_WORDS},
                called_by_subagent=False,
                as_json=True,
            )
        self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))

    def test_the_verb_takes_the_lift_and_the_renamed_words_flags(self) -> None:
        """Rulings 223 and 225: `--lift`, `--operator-text` and `--attestor`; the old names gone."""
        unblock = _subcommands(_subcommands(_build_parser())["wp"])["unblock"]
        flags = {flag for action in unblock._actions for flag in action.option_strings}
        self.assertLessEqual({"--lift", "--operator-text", "--attestor"}, flags)
        self.assertEqual(flags & {"--ruling", "--operator"}, set())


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
        self.refused_answer("escalate", pins="it is escalated, once")

    def test_once_escalated_the_coordinator_no_longer_answers(self) -> None:
        self.escalate()
        commit = self.amend()
        self.refused_answer(
            "pen-and-ink",
            pins="the coordinator no longer answers it",
            commit=commit.sha,
            commits=FakeCommits(commit),
        )

    def test_once_escalated_the_operator_answers_with_the_pen_and_ink_change(self) -> None:
        self.escalate()
        commit = self.amend()
        event = self.answer(
            "pen-and-ink", words=OPERATOR_WORDS, commit=commit.sha, commits=FakeCommits(commit)
        )
        self.assertEqual(event.commit, commit.sha)
        self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))

    def test_once_escalated_the_operator_answers_with_a_change_order(self) -> None:
        self.escalate()
        seat_change_order(self.ledger, _REPAIR, self.booking())
        self.answer("change-order", words=OPERATOR_WORDS)
        self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))

    def test_a_change_order_waits_on_the_escalation(self) -> None:
        seat_change_order(self.ledger, _REPAIR, self.booking())
        waits = "a change order answers it once the coordinator escalates it"
        self.refused_answer("change-order", pins=waits, words=OPERATOR_WORDS)
        self.refused_answer("change-order", pins=waits)


class APenAndInkChangeIsResolvedByGit(_ResolveCase):
    """Ruling 217: the commit exists, is on HEAD, follows the stop and touches a procedure."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.stop("unclear-procedure", order=_ORDER)

    def cite(self, pins: str, *, after: timedelta = AFTER_THE_STOP, **fields: object) -> str:
        commit = self.amend(after=after, **fields)
        return self.refused_answer(
            "pen-and-ink", pins=pins, commit=commit.sha, commits=FakeCommits(commit)
        )

    def test_no_commit_cited_is_refused(self) -> None:
        self.refused_answer(
            "pen-and-ink",
            pins="cites the commit that amends the procedure",
            commits=FakeCommits(self.amend()),
        )

    def test_a_commit_git_does_not_hold_is_refused(self) -> None:
        self.refused_answer(
            "pen-and-ink",
            pins="does not exist in this repository",
            commit="cd" * 20,
            commits=FakeCommits(),
        )

    def test_a_commit_off_heads_history_is_refused(self) -> None:
        self.cite("is not an ancestor of HEAD", on_head=False)

    def test_a_commit_before_the_stop_is_refused(self) -> None:
        self.cite("not after the stop was booked", after=-timedelta(hours=1))

    def test_a_commit_touching_only_product_code_or_nothing_is_refused(self) -> None:
        for paths in (("src/gzkit/stamp.py",), ()):
            with self.subTest(paths=paths):
                self.cite("touches no file outside src/", paths=paths)

    def test_no_git_reader_wired_is_a_fault_not_a_refusal(self) -> None:
        commit = self.amend()
        before = _rows(self.path)
        with self.assertRaises(CommitReaderNotWiredError):
            self.answer("pen-and-ink", commit=commit.sha, commits=None)
        self.assertEqual(_rows(self.path), before, "a fault writes nothing")

    def test_a_git_that_cannot_be_read_propagates_its_cause(self) -> None:
        failure = CommitsUnreadableError("`git rev-parse` exited 128: fatal: not a git repository")
        before = _rows(self.path)
        with self.assertRaises(CommitsUnreadableError) as caught:
            self.answer("pen-and-ink", commit="ab" * 20, commits=FakeCommits(failure=failure))
        self.assertIn("not a git repository", str(caught.exception))
        self.assertEqual(_rows(self.path), before)

    def test_the_commit_is_recorded_by_its_full_id(self) -> None:
        commit = self.amend(paths=("src/gzkit/stamp.py", "docs/procedure.md"))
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
        self.refused_answer("remedy-authorized", pins="its remedy was authorized at")

    def test_rework_done_waits_on_the_remedy(self) -> None:
        entry = _seat_entry(self.ledger, _REPAIR, _ORDER)
        self.refused_answer("rework-done", pins="its remedy is authorized first", entries=(entry,))

    def test_rework_done_cites_its_entries(self) -> None:
        self.answer("remedy-authorized")
        self.refused_answer("rework-done", pins="cites its maintenance record entries")

    def test_an_entry_unbooked_on_another_order_or_before_the_remedy_is_refused(self) -> None:
        early = _seat_entry(self.ledger, _REPAIR, _ORDER)
        self.answer("remedy-authorized")
        elsewhere = _seat_entry(self.ledger, _REPAIR, "RO-0009-else")
        for entry, pins in (
            ("ENT-0080-none", "is not booked"),
            (elsewhere, "is booked on RO-0009-else"),
            (early, "before the remedy was authorized"),
        ):
            with self.subTest(entry=entry):
                self.refused_answer("rework-done", pins=pins, entries=(entry,))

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
        self.refused_answer("tag-corrected", pins="its remedy is authorized first", tags=(tag,))

    def test_a_tag_on_another_surface_is_refused(self) -> None:
        self.answer("remedy-authorized")
        tag = _seat_tag(self.ledger, _REPAIR, _ORDER, "check:other")
        self.refused_answer("tag-corrected", pins="is issued on check:other", tags=(tag,))

    def test_a_tag_never_issued_is_refused(self) -> None:
        self.answer("remedy-authorized")
        self.refused_answer("tag-corrected", pins="is not issued", tags=("TAG-0080-none",))

    def test_a_tag_with_no_tag_out_event_since_the_remedy_is_refused(self) -> None:
        tag = _seat_tag(self.ledger, _REPAIR, _ORDER, _SURFACE)
        self.answer("remedy-authorized")
        self.refused_answer(
            "tag-corrected", pins="has no tag-out event since the remedy", tags=(tag,)
        )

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
        seat_change_order(self.ledger, _REPAIR, None)
        self.stop("out-of-specification", order=_ORDER)
        self.refused_answer(
            "change-order", pins="No change order is recorded on", words=OPERATOR_WORDS
        )

    def test_a_change_order_since_clears_and_is_cited_by_its_ts(self) -> None:
        self.stop("out-of-specification", order=_ORDER)
        seat_change_order(self.ledger, _REPAIR, self.booking())
        change = self.ledger.query(event_type="work_package_changed")[-1]
        event = self.answer("change-order", words=OPERATOR_WORDS)
        self.assertEqual(event.change_booked_at, change.ts)
        self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))

    def test_an_accepted_departure_is_a_waiver_recorded_since(self) -> None:
        self.stop("out-of-specification", order=_ORDER)
        # A waiver not recorded since the stop is no evidence, and a deviation recorded is
        # not an accepted departure.
        self.refused_answer(
            "accepted-departure",
            pins="Departure DEP-1 is not recorded for the stop",
            words=OPERATOR_WORDS,
            departure="DEP-1",
        )
        seat_departure(self, "DEP-2")
        self.refused_answer(
            "accepted-departure", pins="DEP-2 is not one", words=OPERATOR_WORDS, departure="DEP-2"
        )
        seat_departure(self, "DEP-1", stop=self.booking())
        event = self.answer("accepted-departure", words=OPERATOR_WORDS, departure="DEP-1")
        self.assertEqual(event.departure, "DEP-1")
        self.assertIsNone(standing_stop(self.ledger, _REPAIR, _ORDER))


def seat_departure(case: _ResolveCase, item: str, *, stop: str | None = None) -> None:
    """Seat a departure recorded on the package by hand; `gz wp change` refuses on its own.

    ``stop`` is the booking of the stop it answers (RP-12 ruling 232).
    """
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
        "stop": stop,
    }
    case.ledger.append(ledger_row(WorkPackageChangedEvent.model_validate(row)))


class EvidenceAndExitsFitTheAnswer(_ResolveCase):
    """Ruling 13 and RO-14 ruling 12: evidence an answer does not cite, and an exit off
    the operator's decision owed, are refused."""

    def test_evidence_an_answer_does_not_cite_is_refused(self) -> None:
        self.stop("rework", order=_ORDER)
        entry = _seat_entry(self.ledger, _REPAIR, _ORDER)
        self.refused_answer("remedy-authorized", pins="cites no --entry", entries=(entry,))
        self.refused_answer("remedy-authorized", pins="cites no --commit", commit="ab" * 20)

    def test_an_exit_off_the_operators_decision_is_refused(self) -> None:
        self.stop("destructive", order=_ORDER)
        off = "An exit is the operator's ruling on the operator's decision owed"
        self.refused_answer(
            "operator-ruling", pins=off, words=OPERATOR_WORDS, exit_taken="terminate"
        )
        self.refused_answer("operator-ruling", pins=off, words=OPERATOR_WORDS, req="REQ-0001-stamp")

    def test_the_operators_decision_still_takes_its_exit(self) -> None:
        self.stop("operator-decision", order=_ORDER)
        event = self.answer(None, words=OPERATOR_WORDS, exit_taken="terminate")
        self.assertEqual(event.exit_taken, "terminate")


class TheVerbReadsTheMarkAndGit(_ResolveCase):
    """`gz wp unblock`: the marker read only for the coordinator's answer (ruling 214), and a
    git that cannot be read a policy breach carrying git's cause (rulings 193 and 217)."""

    def verb(
        self,
        fields: dict[str, object],
        *,
        cause: ConditionCause = "on",
        commits: FakeCommits | None = None,
    ) -> str:
        """Run the verb on this case's ledger, the marker read as ``cause``, and refuse.

        Returns:
            The policy breach's message.

        """
        context = (Path(self._dir.name), self.catalog, self.ledger)
        before = _rows(self.path)
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch("gzkit.commands.wp._context", return_value=context))
            stack.enter_context(
                mock.patch("gzkit.commands.wp.open_session_id", return_value=SESSION)
                if cause == "on"
                else mock.patch("gzkit.mx.marker.condition", return_value=Condition(cause=cause))
            )
            reader = commits or FakeCommits()
            stack.enter_context(
                mock.patch("gzkit.commands.wp.GitCommitReader", return_value=reader)
            )
            caught = stack.enter_context(self.assertRaises(PolicyBreachError))
            wp_unblock_cmd(
                fields={"work_package": _REPAIR, "order": _ORDER, **fields},
                called_by_subagent=False,
                as_json=True,
            )
        self.assertEqual(_rows(self.path), before, "a refusal writes nothing")
        return " ".join(str(caught.exception).split())

    def test_an_operators_answer_under_a_marker_not_on_gets_the_writers_refusal(self) -> None:
        self.stop("operator-decision", order=_ORDER)
        refusal = self.verb({}, cause="exiting")
        self.assertIn("the operator's words verbatim in --operator-text", refusal)
        self.assertNotIn("marker", refusal)

    def test_a_run_with_no_stop_under_a_marker_not_on_is_not_blocked(self) -> None:
        refusal = self.verb({"answer": "remedy-authorized"}, cause="exiting")
        self.assertIn("is not blocked", refusal)

    def test_a_coordinators_answer_under_a_marker_not_on_names_the_marker(self) -> None:
        self.stop("rework", order=_ORDER)
        refusal = self.verb({"answer": "remedy-authorized"}, cause="exiting")
        self.assertIn("The MX marker is present but exiting", refusal)

    def test_a_git_that_cannot_be_read_is_a_breach_carrying_gits_cause(self) -> None:
        self.stop("unclear-procedure", order=_ORDER)
        cause = "`git rev-parse` exited 128: fatal: not a git repository"
        failure = FakeCommits(failure=CommitsUnreadableError(cause))
        refusal = self.verb({"answer": "pen-and-ink", "commit": "ab" * 20}, commits=failure)
        self.assertIn(cause, refusal)


class TheEvidenceTableIsOne(unittest.TestCase):
    """One table holds each evidence field's flag and placeholder (rulings 13, 215, 217)."""

    def test_the_verbs_evidence_flags_are_the_tables(self) -> None:
        unblock = _subcommands(_subcommands(_build_parser())["wp"])["unblock"]
        typed = {
            action.dest: action.option_strings[0]
            for action in unblock._actions
            if action.dest not in _RESOLUTION_FLAGS
        }
        table = {name: field.flag for name, field in EVIDENCE.items() if field.flag is not None}
        self.assertEqual(typed, table)

    def test_every_evidence_field_an_answer_cites_is_in_the_table(self) -> None:
        cited = {field for field in ANSWER_EVIDENCE.values() if field is not None}
        self.assertEqual(cited, set(EVIDENCE))

    def test_the_requests_evidence_fields_are_the_tables_typed_fields(self) -> None:
        # given: the request's fields less its run, its answer, its mark and its exit
        evidence = set(UnblockRequest.model_fields) - _REQUEST_RESOLUTION_FIELDS
        # then: each typed field of the table is the request's, and no other
        typed = {name for name, field in EVIDENCE.items() if field.flag is not None}
        self.assertEqual(evidence, typed)

    def test_every_evidence_field_has_its_resolver(self) -> None:
        self.assertEqual(set(EVIDENCE_RESOLVERS), set(EVIDENCE))


def _subcommands(parser: argparse.ArgumentParser) -> dict[str, argparse.ArgumentParser]:
    """Read a parser's subcommands by name.

    Returns:
        Each subcommand's parser.

    """
    (action,) = (a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    return dict(action.choices)


#: The request's fields that are not evidence: the run, the answer or the lift, its mark and
#: its exit.
_REQUEST_RESOLUTION_FIELDS = frozenset(
    {"work_package", "order", "answer", "lift", "operator_text", "attestor", "exit_taken", "req"}
)
#: The verb's flags that are not evidence: the run, the answer or the lift, its mark and its
#: exit, and the flags every verb carries.
_RESOLUTION_FLAGS = frozenset(
    {
        *("help", "quiet", "verbose", "debug", "as_json"),
        *("work_package", "order", "answer", "lift", "operator_text", "attestor"),
        *("exit_taken", "req"),
    }
)


class _RemedyCase(_HoldCase):
    """Rulings 215 and 218 on the hold: the remedy admits its acts and no other."""

    def answer(self, answer: str, order: str = _IMPORT, **fields: object) -> None:
        request = UnblockRequest.model_validate(
            {"work_package": _STAMP, "order": order, "answer": answer, **fields}
        )
        record_work_package_unblock(self.catalog, self.ledger, request, mx_session_id=_SESSION)

    def book(self, role: str, order: str = _IMPORT) -> str:
        req = "REQ-0001-stamp" if order == _IMPORT else "REQ-0002-import"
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

    def stop_by_an_exit(self) -> None:
        """Stop the order with a terminate exit at the operator's decision owed (ruling 59)."""
        self.stop("operator-decision")
        stopped = UnblockRequest(
            work_package=_STAMP,
            order=_IMPORT,
            operator_text="stop the order",
            attestor="g0",
            exit_taken="terminate",
        )
        record_work_package_unblock(self.catalog, self.ledger, stopped)

    def assert_names_no_answer(self, refusal: str) -> None:
        """Assert a refusal says no answer clears the stop and names the lift (rulings 219, 223).

        No entry can be booked under the remedy, so rework done cannot succeed; the stop
        stands until the operator's lift without a resolution, `gz wp unblock --lift`.
        """
        # output-contract: the refusal's next step is the one the ledger can take
        said = " ".join(refusal.split())
        self.assertIn("took a stopping exit", said)
        self.assertIn("no answer clears the stop", said)
        self.assertIn("ruling 219", said)
        self.assertIn(f"gz wp unblock {_STAMP} --order {_IMPORT} --lift", said)
        self.assertNotIn("task 4", said, "the lift is built, so no refusal defers to it")
        self.assertNotIn("--answer", said, "no answer the stop takes can succeed")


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
        refusal = " ".join(self.refused(EntryError, lambda: self.entry(self.early)).split())
        self.assertIn("--answer remedy-authorized` authorizes the remedy", refusal)
        self.assertNotIn("stopping exit", refusal, "the order took no stopping exit")
        self.assertIsNotNone(work_package_write_refusal(self.root, "src/stamp.py"))

    def test_an_entry_held_by_another_trigger_names_no_remedy(self) -> None:
        self.unblock()
        self.stop("destructive")
        refusal = self.refused(EntryError, lambda: self.entry(self.early))
        self.assertNotIn("remedy", refusal, "only a rework stop's remedy admits entries")
        self.assertNotIn("stopping exit", refusal, "the order took no stopping exit")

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


class AStoppingExitOutranksTheRemedy(_RemedyCase):
    """Ruling 219: an order that took a stopping exit takes no further repair, so a rework
    remedy authorized on it admits none of ruling 218's acts and the fence holds its tree."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.early = self.book("Implementer")
        self.stop_by_an_exit()
        self.stop("rework")
        self.answer("remedy-authorized")

    def test_the_fence_holds_the_footprint_by_both_arms(self) -> None:
        self.assertIsNotNone(work_package_write_refusal(self.root, "src/stamp.py"))
        self.assertIsNotNone(_work_package_commit_refusal(self.root, ["src/stamp.py"]))
        (fence,) = (fence for fence in fenced_packages(self.root) if fence.order == _IMPORT)
        self.assertIsNone(fence.admits, "the remedy admits no footprint on a stopped order")

    def test_the_remedy_admits_no_performers_dispatch(self) -> None:
        # Restoration is the witness: ruling 218 would admit it, and only ruling 219 refuses.
        self.refused(WorkPackageLedgerError, lambda: self.book("Restoration"))
        # Belt and braces: an Implementer is refused on a stopped order by
        # `_check_not_stopped` whatever the remedy, so this witnesses that check and not
        # ruling 219.
        self.refused(WorkPackageLedgerError, lambda: self.book("Implementer"))

    def test_each_refusal_names_no_answer_that_cannot_succeed(self) -> None:
        dispatch = self.refused(WorkPackageLedgerError, lambda: self.book("Restoration"))
        entry = self.refused(EntryError, lambda: self.entry(self.early))
        write = work_package_write_refusal(self.root, "src/stamp.py")
        assert write is not None
        for act, refusal in (("dispatch", dispatch), ("entry", entry), ("write", write)):
            with self.subTest(act=act):
                self.assert_names_no_answer(refusal)

    def test_the_remedy_admits_no_entry(self) -> None:
        refusal = " ".join(self.refused(EntryError, lambda: self.entry(self.early)).split())
        self.assertIn("took a stopping exit", refusal)

    def test_the_operators_lift_ends_the_stop_the_refusals_name(self) -> None:
        """RP-12 ruling 223: the holding read takes the lift as ending the rework stop."""
        # given: the refusal names the lift
        refusal = self.refused(WorkPackageLedgerError, lambda: self.book("Restoration"))
        self.assert_names_no_answer(refusal)
        # when: the operator lifts it
        lift = UnblockRequest(
            work_package=_STAMP, order=_IMPORT, lift=True, operator_text="lift it", attestor="g0"
        )
        record_work_package_unblock(self.catalog, self.ledger, lift)
        # then: no stop stands on the order; the stopping exit still takes no repair
        self.assertIsNone(standing_stop(self.ledger, _STAMP, _IMPORT))
        self.assertFalse(is_held(self.ledger, _STAMP, _IMPORT))
        self.refused(WorkPackageLedgerError, lambda: self.book("Implementer"))

    def test_an_order_with_no_stopping_exit_is_still_admitted(self) -> None:
        # given: the sibling order, stopped by rework and remedied, took no exit
        self.stop("rework", order=_SIBLING)
        self.answer("remedy-authorized", order=_SIBLING)
        # then: its performer's dispatch is admitted, as ruling 218 reads
        self.assertTrue(self.book("Implementer", order=_SIBLING).startswith("D-"))


class AReworkStopOnAStoppedOrderTakesNoRemedyStep(_RemedyCase):
    """Ruling 219 before the remedy: a stopped order's rework remedy admits nothing, so no
    refusal names the remedy as the step that admits the order's entries or writes."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.early = self.book("Implementer")
        self.stop_by_an_exit()
        self.stop("rework")

    def test_the_entry_refusal_names_the_stopping_exit_not_the_remedy(self) -> None:
        refusal = self.refused(EntryError, lambda: self.entry(self.early))
        self.assert_names_no_answer(refusal)
        self.assertNotIn("admits the stopped order's entries", " ".join(refusal.split()))

    def test_the_dispatch_and_the_write_name_no_answer(self) -> None:
        dispatch = self.refused(WorkPackageLedgerError, lambda: self.book("Restoration"))
        write = work_package_write_refusal(self.root, "src/stamp.py")
        assert write is not None
        for act, refusal in (("dispatch", dispatch), ("write", write)):
            with self.subTest(act=act):
                self.assert_names_no_answer(refusal)

    def test_every_held_act_on_the_order_names_no_answer(self) -> None:
        # given: the class of refusal `hold_refusal` writes, here an order's move
        move = OrderMove.model_validate(
            {"order": _IMPORT, "to_state": "accepted", "evidence": "evt-2"}
        )
        # when
        refusal = self.refused(
            OrderLedgerError, lambda: record_order_transition(self.catalog, self.ledger, move)
        )
        # then
        self.assert_names_no_answer(refusal)


class _TagRemedyCase(_RemedyCase):
    """A tag hung on `RO-0001-import`'s path, its clearance and its clear by a Restoration."""

    restorer: str

    @override
    def setUp(self) -> None:
        super().setUp()
        self.issue = self.seat_tag("TAG-0001-stamp", _IMPORT, _PATH)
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

    def clear(self, found: str = "off") -> object:
        return record_tag_clear(
            self.catalog,
            self.ledger,
            self.issue.tag_id,
            self.restorer,
            found,
            stamped_id=self.restorer,
            mx_session_id=_SESSION,
            read_refutations=lambda _order: {},
        )


class ATagRemedyAdmitsTheRestoration(_TagRemedyCase):
    """Ruling 218: the Restoration dispatch and the clear of a tag on the stopped surface,
    and not the coordinator's clearance, which the clear reuses."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.restorer = self.book("Restoration")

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

    def test_a_repeat_find_under_the_remedy_is_refused_naming_it(self) -> None:
        """Ruling 220: the clear is refused, the tag stays hung and nothing is booked."""
        self.authorize_clearance()
        self.discrepancy(_PATH)
        self.answer("remedy-authorized")
        before = standing_stop(self.ledger, _STAMP, _IMPORT)
        refusal = " ".join(self.refused(TagOutError, lambda: self.clear("on")).split())
        # The find: the tag, the position it was hung in and the one found again.
        for named in (self.issue.tag_id, _PATH, "hung off", "found it on", "again"):
            self.assertIn(named, refusal)
        # The standing stop and its remedy still hold the surface.
        self.assertIn("the tag-discrepancy stop on order RO-0001-import", refusal)
        assert before is not None
        self.assertIn(f"remedy authorized at {before.remedy_since}", refusal)
        self.assertRegex(refusal, r"rulings? [^)]*\b220\b")
        self.assertNotIn("already blocked", refusal)
        self.assertEqual(standing_stop(self.ledger, _STAMP, _IMPORT), before)
        (tag,) = (tag for tag in tag_log(self.ledger) if tag.issue.tag_id == self.issue.tag_id)
        self.assertIsNone(tag.clear, "the tag stays hung")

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


class AStoppingExitOutranksTheReworkRemedyAlone(_TagRemedyCase):
    """Ruling 233, amending 219: on an order that took a stopping exit the rework remedy
    admits nothing, while a tag discrepancy's remedy still admits the Restoration dispatch
    and the clear of the tag the order hung, which acceptance requires (ruling 142)."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.early = self.book("Implementer")
        self.authorize_clearance()
        self.stop_by_an_exit()

    def test_a_rework_remedy_admits_no_dispatch_entry_or_write(self) -> None:
        # given: a rework stop on the terminated order, its remedy authorized
        self.stop("rework")
        self.answer("remedy-authorized")
        # then: no performer's dispatch, no entry and no footprint write by either arm
        self.refused(WorkPackageLedgerError, lambda: self.book("Restoration"))
        self.refused(WorkPackageLedgerError, lambda: self.book("Implementer"))
        self.refused(EntryError, lambda: self.entry(self.early))
        self.assertIsNotNone(work_package_write_refusal(self.root, "src/stamp.py"))
        self.assertIsNotNone(_work_package_commit_refusal(self.root, ["src/stamp.py"]))

    def test_a_tag_remedy_admits_the_restoration_and_the_clear(self) -> None:
        # given: a tag discrepancy on the surface the terminated order is tagged on
        self.discrepancy(_PATH)
        self.answer("remedy-authorized")
        # when: the Restoration is dispatched and clears the tag
        self.restorer = self.book("Restoration")
        cleared = self.clear()
        # then: both are booked, and the tag no longer hangs
        self.assertTrue(self.restorer.startswith("D-"))
        self.assertIsInstance(cleared, TagClearedEvent)
        (tag,) = (tag for tag in tag_log(self.ledger) if tag.issue.tag_id == self.issue.tag_id)
        self.assertIsNotNone(tag.clear, "the stopped order's tag is cleared")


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

    def test_a_merge_commit_reports_the_paths_it_brings_to_its_first_parent(self) -> None:
        self.git("checkout", "-q", "-b", "aside")
        self.commit("docs/aside.md", "Aside.\n")
        self.git("checkout", "-q", "-")
        self.commit("src/main.py", "x = 1\n")
        self.git("merge", "-q", "--no-ff", "aside", "-m", "merge aside")
        merge = self.git("rev-parse", "HEAD")
        read = GitCommitReader(self.root).read(merge)
        assert read is not None
        self.assertEqual(read.paths, ("docs/aside.md",))

    def test_a_repository_git_cannot_read_raises_with_gits_cause(self) -> None:
        # given: a .git file pointing nowhere, which git refuses as no repository (128)
        with TemporaryDirectory() as broken:
            (Path(broken) / ".git").write_text("gitdir: ./missing\n", encoding="utf-8")
            # when / then
            with self.assertRaises(CommitsUnreadableError) as caught:
                GitCommitReader(Path(broken)).read("HEAD")
        # git's own cause is its exit status and the first line of its stderr (ruling
        # 193); the wording after `fatal:` varies by git build, Windows reads the
        # gitfile as "does not point to a valid repository"
        self.assertRegex(str(caught.exception), r"exited 128: fatal: \S")

    def test_a_commit_off_heads_history_is_not_on_head(self) -> None:
        self.git("checkout", "-q", "-b", "aside")
        aside = self.commit("docs/aside.md", "Aside.\n")
        self.git("checkout", "-q", "-")
        read = GitCommitReader(self.root).read(aside)
        assert read is not None
        self.assertFalse(read.on_head)


class AStopsEvidenceNamesTheStop(_HoldCase):
    """Ruling 232: a change order or a departure answers the stop it names by its booking.

    `RP-0001-stamp` holds two orders, each stopped out of its specification, so evidence
    recorded for one order's stop is the test of whether it clears the other's.
    """

    @override
    def setUp(self) -> None:
        super().setUp()
        waiver = Departure(
            id="DEP-1",
            description="Waived.",
            form="waiver",
            duration="permanent",
            clear_by=None,
            req=None,
        )
        packages = tuple(
            wp.model_copy(update={"departures": (waiver,)}) if wp.id == _STAMP else wp
            for wp in self.catalog.work_packages
        )
        self.catalog = self.catalog.model_copy(update={"work_packages": packages})
        self.booked = {order: self._stop(order) for order in (_IMPORT, _SIBLING)}

    def _stop(self, order: str) -> str:
        request = BlockRequest.model_validate(
            {
                "work_package": _STAMP,
                "order": order,
                "reason": "why",
                "next_action": "rule on it",
                "trigger": "out-of-specification",
            }
        )
        record_work_package_block(self.catalog, self.ledger, request, refutations={})
        hold = standing_stop(self.ledger, _STAMP, order)
        self.assertIsNotNone(hold)
        return str(hold.booked_at if hold else "")

    def change(self, rung: str, **fields: object) -> WorkPackageChangedEvent:
        base: dict[str, object] = {
            "work_package": _STAMP,
            "rung": rung,
            "change": "Amended.",
            **OPERATOR_WORDS,
        }
        if rung == "change_order":
            base |= {"superseded": "The old scope.", "work_stopped": True}
        if rung == "departure":
            base["item"] = "DEP-1"
        request = ChangeRequest.model_validate({**base, **fields})
        return record_work_package_change(self.catalog, self.ledger, request)

    def answer(self, order: str, answer: str, **fields: object) -> WorkPackageUnblockedEvent:
        request = UnblockRequest.model_validate(
            {"work_package": _STAMP, "order": order, "answer": answer, **OPERATOR_WORDS, **fields}
        )
        return record_work_package_unblock(self.catalog, self.ledger, request)

    def refused_answer(self, run: tuple[str, str], pins: str, **fields: object) -> str:
        before = _rows(self.path)
        with self.assertRaises(WorkPackageLedgerError) as caught:
            self.answer(*run, **fields)
        self.assertEqual(_rows(self.path), before, "a refusal writes nothing")
        message = " ".join(str(caught.exception).split())
        self.assertIn(pins, message)
        return message

    def test_a_change_order_answers_the_stop_it_names_alone(self) -> None:
        event = self.change("change_order", stop=self.booked[_SIBLING])
        self.assertEqual(event.stop, self.booked[_SIBLING])
        message = self.refused_answer(
            (_IMPORT, "change-order"), f"for the stop booked at {self.booked[_IMPORT]}"
        )
        self.assertIn(f"--rung change_order --stop {self.booked[_IMPORT]}", message)
        self.assertIsNotNone(standing_stop(self.ledger, _STAMP, _IMPORT))
        self.answer(_SIBLING, "change-order")
        self.assertIsNone(standing_stop(self.ledger, _STAMP, _SIBLING))

    def test_a_change_order_naming_no_stop_answers_none(self) -> None:
        # The shape of a row booked before ruling 232: it parses and answers no stop.
        self.assertIsNone(self.change("change_order").stop)
        for order in (_IMPORT, _SIBLING):
            with self.subTest(order):
                self.refused_answer(
                    (order, "change-order"), f"for the stop booked at {self.booked[order]}"
                )

    def test_an_accepted_departure_answers_the_stop_it_names_alone(self) -> None:
        self.change("departure", stop=self.booked[_SIBLING])
        message = self.refused_answer(
            (_IMPORT, "accepted-departure"),
            f"Departure DEP-1 is not recorded for the stop booked at {self.booked[_IMPORT]}",
            departure="DEP-1",
        )
        self.assertIn(f"--item DEP-1 --stop {self.booked[_IMPORT]}", message)
        self.answer(_SIBLING, "accepted-departure", departure="DEP-1")
        self.assertIsNone(standing_stop(self.ledger, _STAMP, _SIBLING))
        self.assertIsNotNone(standing_stop(self.ledger, _STAMP, _IMPORT))

    def test_a_departure_naming_no_stop_answers_none(self) -> None:
        self.change("departure")
        self.refused_answer(
            (_IMPORT, "accepted-departure"),
            "Departure DEP-1 is not recorded for the stop booked at",
            departure="DEP-1",
        )

    def test_a_booking_no_standing_stop_carries_is_refused(self) -> None:
        before = _rows(self.path)
        for rung in ("change_order", "departure"):
            with self.subTest(rung), self.assertRaises(WorkPackageLedgerError) as caught:
                self.change(rung, stop="2000-01-01T00:00:00+00:00")
            message = " ".join(str(caught.exception).split())
            self.assertIn(f"No standing stop on {_STAMP} was booked at 2000-01-01", message)
            self.assertIn(self.booked[_IMPORT], message, "the refusal names the bookings")
        self.assertEqual(_rows(self.path), before, "a refusal writes nothing")

    def test_a_change_in_the_stops_own_clock_tick_answers_it(self) -> None:
        # given a change order naming the sibling's stop, its row stated at the stop's
        # own booking: the write accepted it against the standing stop (ruling 232)
        self.change("change_order", stop=self.booked[_SIBLING])
        lines = self.path.read_text(encoding="utf-8").splitlines()
        row = json.loads(lines[-1])
        self.assertEqual(row["event"], "work_package_changed")
        row["ts"] = self.booked[_SIBLING]
        self.path.write_text("\n".join([*lines[:-1], json.dumps(row)]) + "\n", encoding="utf-8")
        # and a fresh ledger over the file, so no cached row from before the rewrite is read
        self.ledger = Ledger(self.path)
        change = self.ledger.query(event_type="work_package_changed")[-1]
        self.assertEqual(change.ts, self.booked[_SIBLING], "the read sees the same tick")
        # when the stop is answered by that change order
        self.answer(_SIBLING, "change-order")
        # then the change the write accepted is the one the read finds: the stop clears
        self.assertIsNone(standing_stop(self.ledger, _STAMP, _SIBLING))

    def test_a_padded_booking_matches_and_is_stored_stripped(self) -> None:
        # given the sibling's booking with whitespace around it, as a shell may pass it
        booking = self.booked[_SIBLING]
        # when a change order names it
        event = self.change("change_order", stop=f"  {booking}\t")
        # then it answers that stop, and the row names the booking itself
        self.assertEqual(event.stop, booking)
        stored = self.ledger.query(event_type="work_package_changed")[-1]
        self.assertEqual(stored.extra["stop"], booking)

    def test_an_empty_stop_is_refused_with_how_to_read_the_booking(self) -> None:
        before = _rows(self.path)
        for stop in ("", "   "):
            with self.subTest(repr(stop)), self.assertRaises(WorkPackageLedgerError) as caught:
                self.change("change_order", stop=stop)
            message = " ".join(str(caught.exception).split())
            # output-contract: guardrail-feedback-prose, what failed, why, and the next step
            self.assertIn("--stop is empty", message)
            self.assertIn("RP-12 ruling 232", message)
            self.assertIn("uv run gz wp runs", message)
        self.assertEqual(_rows(self.path), before, "a refusal writes nothing")

    def test_a_stop_on_a_rung_that_answers_none_is_refused(self) -> None:
        with self.assertRaises(WorkPackageLedgerError) as caught:
            self.change("attachment", stop=self.booked[_IMPORT])
        self.assertIn("The attachment rung answers no stop", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
