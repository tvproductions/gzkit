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
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, Literal, get_args, override
from unittest import mock

from gzkit.cli.parser_wp import STOP_TRIGGERS
from gzkit.commands.wp import wp_block_cmd
from gzkit.core.exceptions import PolicyBreachError
from gzkit.events import (
    STOP_ROUTES,
    BaselinedReq,
    DispatchEndedEvent,
    EntryBookedEvent,
    StopTrigger,
    TagIssuedEvent,
    WorkPackageBlockedEvent,
    WorkPackageChangedEvent,
    WorkPackageDispatchedEvent,
    WorkPackageUnblockedEvent,
    stop_route,
    stop_trigger,
)
from gzkit.ledger import Ledger, ledger_row
from gzkit.models.catalog import Catalog, Criterion, Order, RepairReq, WorkPackage
from gzkit.order_ledger import OrderMove, record_order_transition
from gzkit.work_package_ledger import (
    TransitionRequest,
    WorkPackageLedgerError,
    record_work_package_transition,
    standing_stop,
)
from gzkit.work_package_run import (
    COORDINATOR_TRIGGERS,
    PERFORMER_TRIGGERS,
    BlockRequest,
    CommitRead,
    DispatchRequest,
    UnblockRequest,
    record_dispatch_void,
    record_work_package_block,
    record_work_package_dispatch,
    record_work_package_unblock,
)

if TYPE_CHECKING:
    from gzkit.mx.git_commits import CommitsUnreadableError

_REPAIR = "RP-0001-stamp"
_DELIVERY = "WP-0002-deliver"
_ORDER = "RO-0001-import"
#: Ruling 207's five, written out from its words: an unclear procedure, rework inside
#: scope, a result outside its specification, a deletion, history-rewrite or force-push,
#: and a change of scope.
_PERFORMERS_FIVE = (
    "unclear-procedure",
    "rework",
    "out-of-specification",
    "destructive",
    "scope-change",
)
#: Rulings 207 and 209: the coordinator's six, the five and the operator's decision owed.
_COORDINATORS_SIX = (*_PERFORMERS_FIVE, "operator-decision")
#: Each trigger's reach and resolver, written out from ruling 11 and the record's C4, so a
#: stop is compared to the rulings and never to the table the code reads.
_ROUTES_FROM_RULING_11: dict[str, tuple[str, str]] = {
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
        id="REQ-0001-stamp",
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


#: The open MX session the coordinator's answers carry as their mark (RP-12 ruling 214).
SESSION = "mx-session-1"
#: The operator's mark, their words verbatim and who ruled (RP-12 ruling 13).
#: The operator's mark as the request types it, `--operator-text` and `--attestor` (225).
OPERATOR_WORDS: dict[str, str] = {"operator_text": "go on", "attestor": "g0"}
#: The same mark as the event stores it, under the names rows before task 4 carry.
STORED_WORDS: dict[str, str] = {"ruling": "go on", "operator": "g0"}


class FakeCommits:
    """A hand-written `CommitReader`: git's commits as a table, a prefix resolving as git's.

    Each read is recorded, so a test can say git was asked; ``failure`` forces the read
    to raise as a git that cannot be read does (ruling 193).
    """

    def __init__(self, *commits: CommitRead, failure: CommitsUnreadableError | None = None) -> None:
        self.commits = commits
        self.failure = failure
        self.reads: list[str] = []

    def read(self, ref: str) -> CommitRead | None:
        """Read one commit from the table, or raise the forced failure.

        Returns:
            The commit whose id starts with ``ref``, or None; the forced failure, a
            `CommitsUnreadableError`, raises instead.

        """
        self.reads.append(ref)
        if self.failure is not None:
            raise self.failure
        return next((commit for commit in self.commits if commit.sha.startswith(ref)), None)


#: How long after the stop's booking the amending commit is committed, fixed so the
#: comparison never rests on the wall clock moving (ruling 217).
AFTER_THE_STOP = timedelta(minutes=1)


def amending_commit(
    booked_at: str, *, after: timedelta = AFTER_THE_STOP, **fields: object
) -> CommitRead:
    """Compose a commit that amends a procedure, on HEAD, ``after`` the stop's booking (217).

    Returns:
        The commit, any field overridden.

    """
    booked = datetime.fromisoformat(booked_at)
    booked = booked if booked.tzinfo is not None else booked.replace(tzinfo=UTC)
    return CommitRead.model_validate(
        {
            "sha": "ab" * 20,
            "committed_at": (booked + after).isoformat(),
            "on_head": True,
            "paths": ("docs/procedure.md",),
            **fields,
        }
    )


def _seated(ledger: Ledger, event_type: str) -> int:
    return len(ledger.query(event_type=event_type))


def _seat_entry(ledger: Ledger, work_package: str, order: str) -> str:
    """Seat one entry on the order by hand; the entry's own refusals are `test_entries`'s.

    Returns:
        The entry's id.

    """
    entry_id = f"ENT-{90 + _seated(ledger, 'entry_booked'):04d}-rework"
    row = {
        "event": "entry_booked",
        "id": entry_id,
        "entry_id": entry_id,
        "order": order,
        "work_package": work_package,
        "dispatch_id": "D-00000000000000ee",
        "description": "The rework.",
        "before": "fails",
        "after": "passes",
        "witness": "uv run -m unittest tests.test_stamp",
        "mx_session_id": SESSION,
    }
    ledger.append(ledger_row(EntryBookedEvent.model_validate(row)))
    return entry_id


def _seat_tag(ledger: Ledger, work_package: str, order: str, surface: str) -> str:
    """Seat a tag issued on the stopped surface by hand, a tag-out event (rulings 4, 215).

    Returns:
        The tag's id.

    """
    tag_id = f"TAG-{90 + _seated(ledger, 'tag_issued'):04d}-fix"
    kind, _, name = surface.partition(":")
    row = {
        "event": "tag_issued",
        "id": tag_id,
        "tag_id": tag_id,
        "order": order,
        "work_package": work_package,
        "tag_class": "Danger",
        "surface": surface,
        "surface_kind": kind,
        "surface_name": name,
        "position": "off",
        "hazard": "The surface is restored.",
        "removal_procedure": "Restore it and rerun its test.",
        "source": "order-work",
        "check_level": "C",
        "mx_session_id": SESSION,
    }
    ledger.append(ledger_row(TagIssuedEvent.model_validate(row)))
    return tag_id


def seat_change_order(ledger: Ledger, work_package: str, stop: str | None) -> None:
    """Seat a change order on the package by hand; `gz wp change`'s refusals are its own.

    ``stop`` is the booking of the stop it answers (RP-12 ruling 232); None seats the shape
    of a row booked before that ruling, which answers no stop.
    """
    row = {
        "event": "work_package_changed",
        "id": work_package,
        "work_package": work_package,
        "rung": "change_order",
        "approver": "operator",
        "change": "The scope is amended.",
        "work_stopped": True,
        "stop": stop,
    }
    ledger.append(ledger_row(WorkPackageChangedEvent.model_validate(row)))


def decision_owed(work_package: str, order: str | None = None) -> dict[str, object]:
    """Compose the operator's decision owed that holds a blocked fence (rulings 206, 210).

    Returns:
        The hold's fields, its reach and resolver read from the trigger's route.

    """
    reach, resolver = stop_route("operator-decision", order)
    return {
        "work_package": work_package,
        "order": order,
        "trigger": "operator-decision",
        "reach": reach,
        "resolver": resolver,
        "booked_at": "2026-11-28T00:00:00+00:00",
    }


def answer_stop(
    catalog: Catalog,
    ledger: Ledger,
    work_package: str,
    order: str | None,
    answer: str,
    *,
    commits: FakeCommits | None = None,
    **fields: object,
) -> WorkPackageUnblockedEvent:
    """Answer the stop on a run, its resolver's mark read from the stop (rulings 13, 214).

    Returns:
        The unblock booked.

    """
    hold = standing_stop(ledger, work_package, order)
    words = OPERATOR_WORDS if hold is not None and hold.resolver == "operator" else {}
    request = UnblockRequest.model_validate(
        {"work_package": work_package, "order": order, "answer": answer, **words, **fields}
    )
    return record_work_package_unblock(
        catalog, ledger, request, mx_session_id=SESSION, commits=commits
    )


def clear_stop(
    catalog: Catalog, ledger: Ledger, work_package: str, order: str | None
) -> WorkPackageUnblockedEvent:
    """Clear the stop on a run with the answers its trigger takes, its evidence seated.

    Rework and a tag discrepancy are authorized, then cleared on the evidence booked
    since (ruling 215); an unclear procedure takes a pen-and-ink change (ruling 217); a
    result outside its specification and a change of scope a change order; every other
    the operator's ruling (ruling 13).

    Returns:
        The clearing unblock.

    Raises:
        AssertionError: No stop stands on the run.

    """
    hold = standing_stop(ledger, work_package, order)
    if hold is None:
        msg = f"No stop stands on {order or work_package}."
        raise AssertionError(msg)
    run = (catalog, ledger, work_package, order)
    if hold.trigger in {"rework", "tag-discrepancy"}:
        answer_stop(*run, "remedy-authorized")
        if hold.trigger == "rework":
            entry = _seat_entry(ledger, work_package, str(order))
            return answer_stop(*run, "rework-done", entries=(entry,))
        tag = _seat_tag(ledger, work_package, str(order), str(hold.surface))
        return answer_stop(*run, "tag-corrected", tags=(tag,))
    if hold.trigger == "unclear-procedure":
        commit = amending_commit(hold.booked_at)
        return answer_stop(*run, "pen-and-ink", commit=commit.sha, commits=FakeCommits(commit))
    if hold.trigger in {"out-of-specification", "scope-change"}:
        seat_change_order(ledger, work_package, hold.booked_at)
        return answer_stop(*run, "change-order")
    return answer_stop(*run, "operator-ruling")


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
                    "baseline": (BaselinedReq(req="REQ-0001-stamp", revision=1),),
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
            req="REQ-0001-stamp",
            root=Path(self._dir.name).resolve().as_posix(),
            order=_ORDER,
        )
        return str(record_work_package_dispatch(self.catalog, self.ledger, request).dispatch_id)

    def clear_stop(self) -> WorkPackageUnblockedEvent:
        """Clear the order's stop with the answers its trigger takes (`clear_stop`).

        Returns:
            The clearing unblock.

        """
        return clear_stop(self.catalog, self.ledger, _REPAIR, _ORDER)

    def seat_dispatch(self, *, work_package: str = _REPAIR, order: str | None = _ORDER) -> str:
        """Seat a live Implementer dispatch row by hand, on a package or order no writer books.

        Returns:
            The seated dispatch's id.

        """
        dispatch_id = f"D-{len(_rows(self.path)):016x}"
        row = {
            "event": "work_package_dispatched",
            "id": work_package,
            "work_package": work_package,
            "role": "Implementer",
            "model": "opus",
            "subject": order or work_package,
            "dispatch_id": dispatch_id,
            "intended_root": Path(self._dir.name).resolve().as_posix(),
            "order": order,
        }
        self.ledger.append(ledger_row(WorkPackageDispatchedEvent.model_validate(row)))
        return dispatch_id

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
        self.assertEqual(STOP_TRIGGERS, get_args(StopTrigger))

    def test_routes_follow_ruling_11_and_the_records_c4(self) -> None:
        self.assertEqual(STOP_ROUTES, _ROUTES_FROM_RULING_11)

    def test_who_raises_which_trigger_follows_rulings_207_and_209(self) -> None:
        self.assertEqual(PERFORMER_TRIGGERS, frozenset(_PERFORMERS_FIVE))
        self.assertEqual(COORDINATOR_TRIGGERS, frozenset(_COORDINATORS_SIX))

    def test_a_block_before_ruling_206_reads_as_the_operators_decision(self) -> None:
        self.assertEqual(stop_trigger({"event": "work_package_blocked"}), "operator-decision")
        self.assertEqual(stop_trigger({"trigger": "rework"}), "rework")


class TheStoredStopFitsItsTrigger(unittest.TestCase):
    """Rulings 206 and 207: an old row parses; a stop's fields agree with its trigger."""

    _ROW: ClassVar[dict[str, object]] = {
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
    }

    def test_a_row_booked_before_ruling_206_parses_with_no_trigger(self) -> None:
        event = WorkPackageBlockedEvent.model_validate(self._ROW)
        self.assertIsNone(event.trigger)
        self.assertEqual(stop_trigger(event.model_dump()), "operator-decision")

    def test_a_stop_field_on_a_block_with_no_trigger_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            WorkPackageBlockedEvent.model_validate({**self._ROW, "reach": "order"})

    def test_a_reach_or_resolver_off_the_triggers_route_is_refused(self) -> None:
        for reach, resolver in (("order", "operator"), ("package", "coordinator")):
            with self.subTest(reach=reach, resolver=resolver), self.assertRaises(ValueError):
                WorkPackageBlockedEvent.model_validate(
                    {**self._ROW, "trigger": "rework", "reach": reach, "resolver": resolver}
                )

    def test_a_surface_stop_names_its_surface_and_no_other_does(self) -> None:
        surface = {"trigger": "tag-discrepancy", "reach": "surface", "resolver": "coordinator"}
        with self.assertRaises(ValueError):
            WorkPackageBlockedEvent.model_validate({**self._ROW, **surface})
        order = {"trigger": "rework", "reach": "order", "resolver": "coordinator"}
        with self.assertRaises(ValueError):
            WorkPackageBlockedEvent.model_validate({**self._ROW, **order, "surface": "check:x"})


class TheCoordinatorBooksAStop(_StopCase):
    """Ruling 207: the coordinator's unstamped call names the order or package."""

    def test_each_of_its_six_records_its_routed_reach_and_resolver(self) -> None:
        for trigger in _COORDINATORS_SIX:
            with self.subTest(trigger=trigger):
                event = self.stop(trigger, order=_ORDER)
                self.assertEqual(event.trigger, trigger)
                expected = _ROUTES_FROM_RULING_11[trigger]
                self.assertEqual((event.reach, event.resolver), expected)
                self.assertEqual(event.order, _ORDER)
                self.assertIsNone(event.dispatch_id)
                self.clear_stop()

    def test_an_empty_stamp_is_the_coordinators_call(self) -> None:
        event = self.stop("rework", stamped_id="", order=_ORDER)
        self.assertIsNone(event.dispatch_id)

    def test_a_subagents_call_stamped_with_no_dispatch_is_refused_before_any_read(self) -> None:
        request: dict[str, str | None] = {
            "work_package": _REPAIR,
            "trigger": "rework",
            "reason": "r",
            "next_action": "n",
        }
        with self.assertRaises(PolicyBreachError) as caught:
            wp_block_cmd(
                request=request, called_by_subagent=True, stamped_dispatch_id=None, as_json=False
            )
        self.assertIn("stamped with no dispatch id", str(caught.exception))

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

    def test_an_inspectors_deficiency_is_booked_by_the_import_alone(self) -> None:
        """Ruling 252: `gz wp block` books it from no caller; the refusal names the import."""
        self.assertIn("review --receipt", self.refused("inspector-deficiency", order=_ORDER))

    def test_a_performer_cannot_book_the_unbuilt_triggers_either(self) -> None:
        for trigger, order in (("surveillance-hold", "O8"), ("inspector-deficiency", "import")):
            with self.subTest(trigger=trigger):
                message = self.refused(trigger, stamped_id=self.dispatch, dispatch=self.dispatch)
                self.assertIn(order, message)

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

    def test_the_surface_is_stored_trimmed(self) -> None:
        event = self.stop(
            "tag-discrepancy", by_tag_clear=True, order=_ORDER, surface=" check:module-size "
        )
        self.assertEqual(event.surface, "check:module-size")

    def test_the_clear_books_no_other_trigger(self) -> None:
        message = self.refused(
            "operator-decision", by_tag_clear=True, order=_ORDER, surface="check:module-size"
        )
        self.assertIn("tag clear", message)

    def test_the_clears_stop_names_its_surface(self) -> None:
        for surface in (None, "   "):
            with self.subTest(surface=surface):
                message = self.refused(
                    "tag-discrepancy", by_tag_clear=True, order=_ORDER, surface=surface
                )
                self.assertIn("names the surface", message)


class APerformerStopsItsOwnOrder(_StopCase):
    """Ruling 207: a live performer's stamped call, its order read from its dispatch."""

    def test_each_of_its_five_lands_on_the_dispatchs_order_and_names_it(self) -> None:
        for trigger in _PERFORMERS_FIVE:
            with self.subTest(trigger=trigger):
                event = self.stop(trigger, stamped_id=self.dispatch, dispatch=self.dispatch)
                self.assertEqual(event.order, _ORDER)
                self.assertEqual(event.dispatch_id, self.dispatch)
                expected = _ROUTES_FROM_RULING_11[trigger]
                self.assertEqual((event.reach, event.resolver), expected)
                self.clear_stop()

    def test_a_scope_change_holds_the_package(self) -> None:
        event = self.stop("scope-change", stamped_id=self.dispatch, dispatch=self.dispatch)
        self.assertEqual((event.reach, event.resolver), ("package", "operator"))

    def refutations_read_for(self, *, dispatch: str | None, order: str | None) -> str:
        """Run the verb on a rework stop and say whose refutations it read.

        Returns:
            The id the verb asked the acceptance runtime to count.

        """
        context = (Path(self._dir.name), self.catalog, self.ledger)
        with (
            mock.patch("gzkit.commands.wp._context", return_value=context),
            mock.patch("gzkit.commands.wp._read_refutations", return_value=({}, "why")) as read,
        ):
            wp_block_cmd(
                request={
                    "work_package": _REPAIR,
                    "trigger": "rework",
                    "reason": "why",
                    "next_action": "n",
                    "dispatch": dispatch,
                    "order": order,
                },
                called_by_subagent=dispatch is not None,
                stamped_dispatch_id=dispatch,
                as_json=True,
            )
        return str(read.call_args.args[1])

    def test_the_verb_counts_a_performers_stop_on_its_dispatchs_order(self) -> None:
        self.assertEqual(self.refutations_read_for(dispatch=self.dispatch, order=None), _ORDER)

    def test_the_verb_counts_the_coordinators_stop_on_the_order_it_names(self) -> None:
        self.assertEqual(self.refutations_read_for(dispatch=None, order=_ORDER), _ORDER)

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

    def test_an_ended_dispatch_is_refused(self) -> None:
        ended = DispatchEndedEvent.model_validate(
            {
                "event": "dispatch_ended",
                "id": self.dispatch,
                "dispatch_id": self.dispatch,
                "agent_id": "agent-1",
            }
        )
        self.ledger.append(ledger_row(ended))
        message = self.refused("rework", stamped_id=self.dispatch, dispatch=self.dispatch)
        self.assertIn("not a live dispatch", message)

    def test_a_reviewer_does_not_stop_the_work(self) -> None:
        reviewer = self.book("SpecReviewer")
        self.refused("rework", stamped_id=reviewer, dispatch=reviewer)

    def test_a_dispatch_on_another_package_or_on_no_order_is_refused(self) -> None:
        for dispatch in (
            self.seat_dispatch(work_package="RP-0009-other", order="RO-0009-other"),
            self.seat_dispatch(order=None),
        ):
            with self.subTest(dispatch=dispatch):
                message = self.refused("rework", stamped_id=dispatch, dispatch=dispatch)
                self.assertIn("performing maintenance on one of its orders", message)


if __name__ == "__main__":
    unittest.main()
