"""The run's bound: GHI #1200 on the work-package surface.

`docs/governance/RP-0014-obpi-forward-migration.md`, the runtime counts reworks
against a frozen subject across packages, refuses the cycle past the bound whatever was
ruled, and an unblock at the bound names one exit. The replayed sequences are the
dispatch rows of `OBPI-0.35.0-15-pipeline-run-position`, the run #1200 measured.
"""

import contextlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override
from unittest.mock import patch

from gzkit import ledger as ledger_module
from gzkit.catalog_ledger import successors_of
from gzkit.events import (
    BaselinedReq,
    OutcomeTransitionedEvent,
    RepairReqStartedEvent,
    WorkPackageBlockedEvent,
    WorkPackageDispatchedEvent,
)
from gzkit.ledger import Ledger
from gzkit.models.catalog import (
    Catalog,
    CatalogReq,
    Criterion,
    Departure,
    Outcome,
    OutcomeSource,
    WorkPackage,
)
from gzkit.pipeline_dispatch import MAX_REVIEW_REWORKS
from gzkit.traceability import covers
from gzkit.work_package_ledger import (
    ChangeRequest,
    TransitionRequest,
    WorkPackageLedgerError,
    is_held,
    record_work_package_change,
    record_work_package_transition,
)
from gzkit.work_package_run import (
    BlockRequest,
    DispatchRequest,
    UnblockRequest,
    count_reworks,
    dispatch_line,
    find_dispatch,
    open_unclaimed_dispatches,
    read_dispatch_id,
    record_dispatch_claim,
    record_dispatch_end,
    record_dispatch_void,
    record_work_package_block,
    record_work_package_dispatch,
    record_work_package_unblock,
    run_position,
)
from tests.booked_ts import assert_returns_the_committed_ts
from tests.commands.test_catalog_admit import _CATALOG, _bytes, _drop, _rows
from tests.commands.test_catalog_edit import _OUT, _book, _correct, _LockCase
from tests.commands.test_wp_order_run import _CommencedOrder
from tests.test_order_ledger import _raised

if TYPE_CHECKING:
    from collections.abc import Callable, Generator

_NAMES = {"I": "Implementer", "S": "SpecReviewer", "Q": "QualityReviewer", "D": "SingleDriver"}
#: Task 1 and Task 2 up to the first unblock, as the ledger holds them.
_REPLAY_TASK_1 = "IIISQI"
_REPLAY_TASK_2_BEFORE_THE_REFUSED_DISPATCH = "IISQSISQQSISQ"

_COUNTER_REQ = "REQ-0024-catalog-edit-on-record"
_REOPEN_REQ = "REQ-0026-catalog-reopen-named"
_FINISH_REQ = "REQ-0029-reopen-reads-finish"
_FIRST = "WP-0001-resume"
_REPAIR = "RP-0002-astral"
_SECOND = "WP-0003-again"
_WAIVER = Departure(
    id="DFS-1",
    description="The claim is bounded.",
    form="waiver",
    duration="permanent",
    clear_by=None,
    req="REQ-0001-stamp",
)
_DEVIATION = Departure(
    id="DFS-2",
    description="Requested before the work.",
    form="deviation",
    duration="temporary",
    clear_by="later",
    req="REQ-0002-import",
)
_OTHER_REQ_WAIVER = _WAIVER.model_copy(update={"id": "DFS-3", "req": "REQ-0002-import"})


def _roles(sequence: str) -> list[str]:
    return [_NAMES[letter] for letter in sequence]


def _package(wp_id: str, kind: str = "work") -> WorkPackage:
    delivery = kind == "work"
    return WorkPackage(
        id=wp_id,
        kind=kind,  # ty: ignore[invalid-argument-type]
        outcome="OUT-0011-ses1-1" if delivery else None,
        issues=() if delivery else (1183, 1184),
        lane=None if delivery else "lite",
        initial_conditions="NA",
        procedure="NA",
        test_and_inspection="NA",
        system_restoration="NA",
        oqe=(),
        alterations=(),
        departures=(_WAIVER, _DEVIATION, _OTHER_REQ_WAIVER) if delivery else (),
    )


def _req(req_id: str, revision: int = 2) -> CatalogReq:
    return CatalogReq(
        id=req_id,
        specialization="catalog",
        member_of="OUT-0011-ses1-1",
        statement="A resumed session names its predecessor.",
        criteria=(Criterion(state_or_input="h", required_outcome="n", evidence="t"),),
        kind="BEHAVIOR",
        revision=revision,
        derives_from=("FR-001",),
        applies_to=(),
        significant=False,
        decided_by=None,
    )


def _catalog(revision: int = 2) -> Catalog:
    outcome = Outcome(
        id="OUT-0011-ses1-1",
        code="SES1.1",
        capability="SES1",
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
    return Catalog(
        families=(),
        outcomes=(outcome,),
        reqs=(_req("REQ-0001-stamp", revision), _req("REQ-0002-import", revision)),
        work_packages=(
            _package(_FIRST),
            _package(_REPAIR, "repair"),
            _package(_SECOND),
        ),
    )


def _count(sequence: str) -> int:
    rows = [("P", "S", role) for role in _roles(sequence)]
    return count_reworks(rows).get("S", 0)


class CountFixCycles(unittest.TestCase):
    """A subject's first dispatch is free; a review arms it; each later one counts."""

    def test_table_on_one_subject(self) -> None:
        for sequence, expected in (
            ("", 0),
            ("III", 0),
            ("SI", 0),  # a review before the first dispatch arms nothing
            ("ISI", 1),
            (_REPLAY_TASK_1, 1),
            (_REPLAY_TASK_2_BEFORE_THE_REFUSED_DISPATCH, MAX_REVIEW_REWORKS),
            (_REPLAY_TASK_2_BEFORE_THE_REFUSED_DISPATCH + "I", MAX_REVIEW_REWORKS + 1),
            ("ISIII", 3),  # the real run's Task 2 at 07:48, 08:05 and 08:43
            ("DDD", 2),
            ("DDDI", 3),  # a declared run keeps its count when it changes role
            ("ISDI", 2),
        ):
            with self.subTest(sequence=sequence):
                self.assertEqual(_count(sequence), expected)

    def test_a_review_of_one_subject_arms_the_subjects_its_package_started(self) -> None:
        rows = [
            ("P", "B", "Implementer"),
            ("P", "A", "SpecReviewer"),
            ("P", "B", "Implementer"),
        ]
        self.assertEqual(count_reworks(rows)["B"], 1)

    def test_it_does_not_arm_a_subject_not_yet_started(self) -> None:
        rows = [
            ("P", "A", "Implementer"),
            ("P", "A", "SpecReviewer"),
            ("P", "B", "Implementer"),
            ("P", "A", "SpecReviewer"),
            ("P", "A", "Implementer"),
        ]
        self.assertEqual(count_reworks(rows), {"A": 1, "B": 0})

    def test_it_does_not_arm_another_packages_subject(self) -> None:
        rows = [
            ("P", "B", "Implementer"),
            ("Q", "A", "SpecReviewer"),
            ("P", "B", "Implementer"),
        ]
        self.assertEqual(count_reworks(rows)["B"], 0)

    def test_a_review_of_the_same_subject_in_another_package_arms_it(self) -> None:
        rows = [
            ("P", "A", "Implementer"),
            ("Q", "A", "SpecReviewer"),
            ("P", "A", "Implementer"),
        ]
        self.assertEqual(count_reworks(rows)["A"], 1)

    def test_a_craftsman_dispatch_arms_no_cycle(self) -> None:
        """A restoration is not a review; nor is a repair dispatch."""
        for role in ("Restoration", "Repair"):
            with self.subTest(role=role):
                rows = [
                    ("P", "REQ-0001-stamp@1", "Implementer"),
                    ("P", "RO-0001-x", role),
                    ("P", "REQ-0001-stamp@1", "Implementer"),
                ]
                self.assertEqual(count_reworks(rows)["REQ-0001-stamp"], 0)

    def test_a_craftsman_dispatch_is_never_counted_as_a_cycle(self) -> None:
        """A repeated craftsman dispatch after a review is no rework."""
        for role in ("Restoration", "Repair"):
            with self.subTest(role=role):
                rows = [
                    ("P", "RO-0001-x", role),
                    ("P", "REQ-0001-stamp@1", "SpecReviewer"),
                    ("P", "RO-0001-x", role),
                ]
                self.assertEqual(count_reworks(rows)["RO-0001-x"], 0)

    def test_the_count_follows_a_subject_into_a_new_package(self) -> None:
        rows = [
            ("P", "A", "Implementer"),
            ("P", "A", "SpecReviewer"),
            ("Q", "A", "Implementer"),
        ]
        self.assertEqual(count_reworks(rows)["A"], 1)


class _Run(unittest.TestCase):
    @override
    def setUp(self) -> None:
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.ledger = Ledger(self.root / "ledger.jsonl")
        self.catalog = _catalog()
        self._commence(_FIRST, ("REQ-0001-stamp", "REQ-0002-import"))
        record_work_package_transition(
            self.catalog,
            self.ledger,
            TransitionRequest(
                work_package=_REPAIR, to_state="initiated", evidence="e", operator_text="go"
            ),
        )

    def _commence(self, package: str, reqs: tuple[str, ...], revision: int = 2) -> None:
        baseline = tuple(BaselinedReq(req=req, revision=revision) for req in reqs)
        moves = (
            TransitionRequest(
                work_package=package, to_state="initiated", evidence="e", operator_text="go"
            ),
            TransitionRequest(
                work_package=package,
                to_state="frozen",
                evidence="e",
                baseline=baseline,
                risk_note="r",
                review_receipt="v",
            ),
            TransitionRequest(work_package=package, to_state="commenced", evidence="e"),
        )
        for move in moves:
            record_work_package_transition(self.catalog, self.ledger, move)

    def _dispatch(
        self,
        role: str,
        package: str = _FIRST,
        *,
        req: str | None = "REQ-0001-stamp",
        reason: str | None = None,
    ) -> WorkPackageDispatchedEvent:
        request = DispatchRequest(
            work_package=package,
            role=role,
            model="m",
            req=req,
            reason=reason,
            root=self.root.as_posix(),
        )
        return record_work_package_dispatch(self.catalog, self.ledger, request)

    def _reach_the_bound(self, package: str = _FIRST, req: str = "REQ-0001-stamp") -> None:
        for role in _roles("ISQISQISQ"):
            self._dispatch(role, package, req=req)

    def _block(self, package: str = _FIRST) -> None:
        record_work_package_block(
            self.catalog,
            self.ledger,
            BlockRequest(
                trigger="operator-decision",
                work_package=package,
                reason="refuted",
                next_action="rule on it",
            ),
            refutations={},
        )

    def _unblock(
        self,
        exit_taken: str | None = None,
        req: str | None = None,
        package: str = _FIRST,
    ) -> None:
        record_work_package_unblock(
            self.catalog,
            self.ledger,
            UnblockRequest(
                work_package=package,
                operator_text="a",
                attestor="g0",
                exit_taken=exit_taken,
                req=req,
            ),
        )

    def _take(self, exit_taken: str, req: str | None = None) -> None:
        """Take an exit; a reopen reports a reopening on record since the block (REQ-0026)."""
        if exit_taken == "reopen":
            self.ledger.book(
                OutcomeTransitionedEvent(
                    event="outcome_transitioned", id="OUT-0011-ses1-1", outcome="OUT-0011-ses1-1",
                    from_state="specified", to_state="designing", evidence="e",
                    reopened=(str(req),), reason="r", attestor="g0", operator_text="Reopen it.",
                )
            )  # fmt: skip
        self._unblock(exit_taken, req)

    def _depart(self, item: str = "DFS-1") -> None:
        record_work_package_change(
            self.catalog,
            self.ledger,
            ChangeRequest(
                work_package=_FIRST,
                rung="departure",
                attestor="g0",
                operator_text="bound it",
                change="bounded",
                item=item,
            ),
        )

    def _rows(self, event_type: str) -> list[dict[str, object]]:
        return [row.extra for row in self.ledger.query(event_type=event_type)]

    def _refused(self, pattern: str, event_type: str, act) -> str:
        booked = len(self._rows(event_type))
        raised = _raised(act)
        self.assertIsInstance(raised, WorkPackageLedgerError)
        self.assertRegex(str(raised), pattern)
        self.assertEqual(len(self._rows(event_type)), booked)
        return str(raised)


class Dispatch(_Run):
    def test_the_cycle_past_the_bound_is_refused_and_books_nothing(self) -> None:
        self._reach_the_bound()
        self._refused("bound", "work_package_dispatched", lambda: self._dispatch("Implementer"))

    def test_another_subject_inside_the_bound_is_unaffected(self) -> None:
        self._reach_the_bound()
        self._dispatch("Implementer", req="REQ-0002-import")

    def test_a_reviewer_may_still_look_at_a_subject_at_the_bound(self) -> None:
        self._reach_the_bound()
        self._dispatch("SpecReviewer")

    def test_repeating_the_implementer_after_a_hold_is_refused(self) -> None:
        for letter in "ISISI":
            self._dispatch(_NAMES[letter])
        self._block()
        self._unblock("hold")
        self._refused("bound", "work_package_dispatched", lambda: self._dispatch("Implementer"))

    def test_no_exit_opens_a_further_repair_cycle_on_the_subject(self) -> None:
        for exit_taken, req in (("hold", None), ("terminate", None), ("reopen", "REQ-0001-stamp")):
            with self.subTest(exit_taken=exit_taken):
                self.setUp()
                self._reach_the_bound()
                self._block()
                self._take(exit_taken, req)
                with self.assertRaises(WorkPackageLedgerError):
                    self._dispatch("Implementer")

    def test_a_departure_carries_the_package_on_but_not_the_subject(self) -> None:
        self._reach_the_bound()
        self._block()
        self._depart()
        self._unblock("departure", "REQ-0001-stamp")
        self._dispatch("Implementer", req="REQ-0002-import")
        self._refused("bound", "work_package_dispatched", lambda: self._dispatch("Implementer"))

    def test_a_stopped_packages_refusal_names_the_package(self) -> None:
        # output-contract: the refusal's what-failed part, the ruling
        self._reach_the_bound()
        self._block()
        self._unblock("terminate", None)
        refusal = self._refused(
            "terminate",
            "work_package_dispatched",
            lambda: self._dispatch("Implementer", req="REQ-0002-import"),
        )
        self.assertEqual(
            refusal,
            f"Work package {_FIRST} took the terminate exit; it takes no further repair and "
            "closes through Gate 5.",
        )

    def test_a_stopping_exit_stops_every_subject_of_the_package(self) -> None:
        for exit_taken, req in (("terminate", None), ("reopen", "REQ-0001-stamp")):
            with self.subTest(exit_taken=exit_taken):
                self.setUp()
                self._reach_the_bound()
                self._block()
                self._take(exit_taken, req)
                self._refused(
                    exit_taken,
                    "work_package_dispatched",
                    lambda: self._dispatch("Implementer", req="REQ-0002-import"),
                )
                held: list[WorkPackageDispatchedEvent] = []
                self.assertIsNone(
                    _raised(
                        lambda held=held: held.append(
                            self._dispatch("SpecReviewer", req="REQ-0002-import")
                        )
                    )
                )
                self.assertEqual(
                    (held[0].role, held[0].subject), ("SpecReviewer", "REQ-0002-import@2")
                )

    def test_a_hold_leaves_the_other_subjects_open(self) -> None:
        self._reach_the_bound()
        self._block()
        self._unblock("hold")
        self._dispatch("Implementer", req="REQ-0002-import")

    def test_separating_reviews_from_fixes_is_bounded(self) -> None:
        for _ in range(MAX_REVIEW_REWORKS + 1):
            self._dispatch("Implementer", req="REQ-0002-import")
            self._dispatch("SpecReviewer", req="REQ-0001-stamp")
        self._refused(
            "bound",
            "work_package_dispatched",
            lambda: self._dispatch("Implementer", req="REQ-0002-import"),
        )

    def test_a_blocked_package_takes_no_dispatch_on_any_subject(self) -> None:
        self._dispatch("Implementer")
        self._block()
        self._refused(
            "blocked",
            "work_package_dispatched",
            lambda: self._dispatch("SpecReviewer", req="REQ-0002-import"),
        )

    def test_work_before_commencement_is_refused(self) -> None:
        record_work_package_transition(
            self.catalog,
            self.ledger,
            TransitionRequest(
                work_package=_SECOND, to_state="initiated", evidence="e", operator_text="go"
            ),
        )
        self._refused(
            "commenced",
            "work_package_dispatched",
            lambda: self._dispatch("Implementer", _SECOND),
        )

    def test_a_dispatch_names_one_held_subject(self) -> None:
        for req, pattern in (("REQ-0009-stray", "baseline"), (None, "names its subject")):
            with self.subTest(req=req):
                request = DispatchRequest(
                    work_package=_FIRST,
                    role="Implementer",
                    model="m",
                    req=req,
                    root=self.root.as_posix(),
                )
                self._refused(
                    pattern,
                    "work_package_dispatched",
                    lambda r=request: record_work_package_dispatch(self.catalog, self.ledger, r),
                )

    def test_a_repair_packages_run_verbs_name_its_order(self) -> None:
        """A repair package's run is its orders', so each verb names one."""
        for event, verb, call in (
            ("work_package_dispatched", "dispatch", lambda: self._dispatch("Implementer", _REPAIR)),
            ("work_package_blocked", "block", lambda: self._block(_REPAIR)),
            ("work_package_unblocked", "unblock", lambda: self._unblock(package=_REPAIR)),
        ):
            with self.subTest(verb=verb):
                self._refused(f"wp {verb} {_REPAIR} --order", event, call)

    def test_the_coordinator_dispatches_no_inspector(self) -> None:
        """`--role QAI` is refused, booking nothing."""
        self._refused(
            "The coordinator dispatches no inspector",
            "work_package_dispatched",
            lambda: self._dispatch("QAI", req=None),
        )
        self._refused(
            "The coordinator dispatches no inspector",
            "work_package_dispatched",
            lambda: self._dispatch("QAI"),
        )

    def test_an_unknown_role_and_an_empty_model_are_refused(self) -> None:
        refusal = self._refused(
            "role", "work_package_dispatched", lambda: self._dispatch("Narrator")
        )
        self.assertNotIn("The coordinator dispatches no inspector", refusal)
        request = DispatchRequest(
            work_package=_FIRST,
            role="Implementer",
            model=" ",
            req="REQ-0001-stamp",
            root=self.root.as_posix(),
        )
        self._refused(
            "model",
            "work_package_dispatched",
            lambda: record_work_package_dispatch(self.catalog, self.ledger, request),
        )


class AcrossPackages(_Run):
    """The count follows the REQ across packages, at every counter (REQ-0024)."""

    def test_a_new_package_at_the_same_revision_starts_where_the_last_stopped(self) -> None:
        self._reach_the_bound()
        self._commence(_SECOND, ("REQ-0001-stamp",))
        self._refused(
            "bound",
            "work_package_dispatched",
            lambda: self._dispatch("Implementer", _SECOND),
        )
        self._block(_SECOND)
        self.assertEqual(self._rows("work_package_blocked")[0]["at_bound"], ["REQ-0001-stamp@2"])

    def test_reviews_booked_in_a_second_package_do_not_escape_the_bound(self) -> None:
        self._commence(_SECOND, ("REQ-0001-stamp",))
        for _ in range(MAX_REVIEW_REWORKS + 1):
            self._dispatch("Implementer")
            self._dispatch("SpecReviewer", _SECOND)
        self._refused("bound", "work_package_dispatched", lambda: self._dispatch("Implementer"))

    @covers(_COUNTER_REQ)
    def test_a_later_freeze_at_a_raised_counter_keeps_the_count(self) -> None:
        """REQ-0024 criterion 10: a raised counter is a clarification and resets no bound."""
        # given a REQ at its limit, whose counter then rises and a later freeze takes it there
        self._reach_the_bound()
        self._block()
        self._take("reopen", "REQ-0001-stamp")
        self.catalog = _catalog(revision=3)
        self._commence(_SECOND, ("REQ-0001-stamp",), revision=3)
        # when the next implementing dispatch is asked for, then it is still refused
        self._refused(
            "bound", "work_package_dispatched", lambda: self._dispatch("Implementer", _SECOND)
        )
        # and the later package's block reads the requirement at its limit
        self._block(_SECOND)
        self.assertEqual(self._rows("work_package_blocked")[-1]["at_bound"], ["REQ-0001-stamp@3"])

    @covers(_COUNTER_REQ)
    def test_a_counter_raised_while_the_run_goes_on_keeps_the_count(self) -> None:
        """REQ-0024 criterion 10: the run in hand goes on at its frozen baseline."""
        # given a REQ at its limit, whose counter rises in the store, by the verb or by hand
        self._reach_the_bound()
        self.catalog = _catalog(revision=3)
        # when the run goes on, then the next implementing dispatch is still refused
        self._refused("bound", "work_package_dispatched", lambda: self._dispatch("Implementer"))

    @covers(_COUNTER_REQ)
    def test_only_a_superseding_requirement_starts_a_clean_count(self) -> None:
        """REQ-0024 criterion 10."""
        # given a REQ at its limit and a requirement that supersedes it
        self._reach_the_bound()
        successor = _req("REQ-0003-again", 1).model_copy(update={"supersedes": "REQ-0001-stamp"})
        self.catalog = self.catalog.model_copy(update={"reqs": (*self.catalog.reqs, successor)})
        self._commence(_SECOND, ("REQ-0003-again",), revision=1)
        # when it is dispatched, then its count starts clean and takes the whole bound
        self._reach_the_bound(_SECOND, "REQ-0003-again")
        rows = self._rows("work_package_dispatched")
        self.assertEqual(rows[-1]["subject"], "REQ-0003-again@1")

    def test_reopen_is_once_per_requirement_across_packages(self) -> None:
        self._reach_the_bound()
        self._block()
        self._take("reopen", "REQ-0001-stamp")
        self.catalog = _catalog(revision=3)
        self._commence(_SECOND, ("REQ-0001-stamp",), revision=3)
        # The count follows the REQ past its raised counter (REQ-0024), so it is at the bound.
        self._block(_SECOND)
        self.assertEqual(self._rows("work_package_blocked")[-1]["reopened"], ["REQ-0001-stamp"])
        self._refused(
            "once",
            "work_package_unblocked",
            lambda: self._unblock("reopen", "REQ-0001-stamp", _SECOND),
        )
        self._unblock("hold", package=_SECOND)


class SingleDriver(_Run):
    def test_delivery_declares_it_and_the_same_bound_applies(self) -> None:
        for _ in range(MAX_REVIEW_REWORKS + 1):
            self._dispatch("SingleDriver", reason="cron, no subagents")
        self._refused(
            "bound",
            "work_package_dispatched",
            lambda: self._dispatch("SingleDriver", reason="cron, no subagents"),
        )

    def test_a_role_switch_does_not_escape_the_bound(self) -> None:
        for _ in range(MAX_REVIEW_REWORKS + 1):
            self._dispatch("SingleDriver", reason="cron, no subagents")
        self._refused("bound", "work_package_dispatched", lambda: self._dispatch("Implementer"))

    def test_the_reason_goes_with_the_declaration_alone(self) -> None:
        self._refused("reason", "work_package_dispatched", lambda: self._dispatch("SingleDriver"))
        self._refused(
            "reason",
            "work_package_dispatched",
            lambda: self._dispatch("Implementer", reason="why"),
        )


class CraftsmanRolesOnADeliveryPackage(_Run):
    """Repair and Restoration are taken only on a repair package's order."""

    def test_either_role_is_refused_on_a_delivery_package_with_or_without_an_order(self) -> None:
        for role in ("Repair", "Restoration"):
            for order in (None, "RO-0001-x"):
                with self.subTest(role=role, order=order):
                    request = DispatchRequest(
                        work_package=_FIRST, role=role, model="m", req=None, order=order,
                        root=self.root.as_posix(),
                    )  # fmt: skip
                    refusal = self._refused(
                        "repair package's order",
                        "work_package_dispatched",
                        lambda r=request: record_work_package_dispatch(
                            self.catalog, self.ledger, r
                        ),
                    )
                    self.assertIn("WP-0001-resume is a work package", refusal)
                    self.assertIn("uv run gz wp", refusal)


class Block(_Run):
    def test_the_block_carries_the_runtimes_facts_for_every_subject(self) -> None:
        self._reach_the_bound()
        self._dispatch("Implementer", req="REQ-0002-import")
        self._block()
        row = self._rows("work_package_blocked")[0]
        self.assertEqual(
            row["reworks"], {"REQ-0001-stamp@2": MAX_REVIEW_REWORKS, "REQ-0002-import@2": 0}
        )
        self.assertEqual(row["bound"], MAX_REVIEW_REWORKS)
        self.assertEqual(row["at_bound"], ["REQ-0001-stamp@2"])
        self.assertEqual(row["exits_used"], [])
        self.assertEqual(row["reopened"], [])

    def test_a_settled_subject_is_not_at_the_bound_again(self) -> None:
        self._reach_the_bound()
        self._block()
        self._unblock("hold")
        self._block()
        row = self._rows("work_package_blocked")[1]
        self.assertEqual(row["at_bound"], [])
        self.assertEqual(row["exits_used"], ["hold"])

    def test_a_second_block_while_blocked_is_refused(self) -> None:
        self._block()
        self._refused("already blocked", "work_package_blocked", self._block)

    def test_an_uninitiated_package_takes_no_block(self) -> None:
        refusal = self._refused(
            "not initiated", "work_package_blocked", lambda: self._block(_SECOND)
        )
        # output-contract: the recovery step is the refusal's contract
        self.assertNotIn("closes through Gate 5", refusal)

    def test_a_closed_package_takes_no_block(self) -> None:
        for move in (
            TransitionRequest(work_package=_FIRST, to_state="accepted", evidence="e"),
            TransitionRequest(
                work_package=_FIRST,
                to_state="closed",
                evidence="e",
                attestor="g0",
                decision="proceed",
                residual_risk="none",
            ),
        ):
            record_work_package_transition(self.catalog, self.ledger, move)
        refusal = self._refused("closed", "work_package_blocked", self._block)
        # output-contract: the recovery step is the refusal's contract
        self.assertNotIn("closes through Gate 5", refusal)

    def test_an_accepted_package_takes_no_block(self) -> None:
        """Final inspection is done; Gate 5's outcomes remain."""
        move = TransitionRequest(work_package=_FIRST, to_state="accepted", evidence="e")
        record_work_package_transition(self.catalog, self.ledger, move)
        refusal = self._refused("accepted", "work_package_blocked", self._block)
        # output-contract: the recovery step is the refusal's contract
        self.assertIn("closes through Gate 5", refusal)

    def test_a_block_holds_the_lifecycle(self) -> None:
        self._block()
        move = TransitionRequest(work_package=_FIRST, to_state="accepted", evidence="e")
        self._refused(
            "blocked",
            "work_package_transitioned",
            lambda: record_work_package_transition(self.catalog, self.ledger, move),
        )
        self._unblock()
        record_work_package_transition(self.catalog, self.ledger, move)


class Unblock(_Run):
    def test_a_block_below_the_bound_clears_on_a_ruling_alone(self) -> None:
        self._dispatch("Implementer")
        self._block()
        self._unblock()
        self._dispatch("SpecReviewer")

    def test_a_later_unrelated_block_clears_on_a_ruling_alone(self) -> None:
        self._reach_the_bound()
        self._block()
        self._unblock("hold")
        self._dispatch("Implementer", req="REQ-0002-import")
        self._block()
        self._unblock()

    def test_another_packages_unblock_leaves_this_package_blocked(self) -> None:
        """A package's block is cleared only by an unblock of that package."""
        self._block()
        self._commence(_SECOND, ("REQ-0001-stamp",))
        self._block(_SECOND)
        self._unblock(package=_SECOND)
        self.assertIsNone(_raised(self._unblock))
        self.assertEqual(len(self._rows("work_package_unblocked")), 2)

    def test_nothing_to_unblock_is_refused_in_three_parts(self) -> None:
        # output-contract: guardrail-feedback-prose's three parts, the ruling
        self.assertEqual(
            self._refused("not blocked", "work_package_unblocked", self._unblock),
            f"Work package {_FIRST} is not blocked; an unblock records the resolver's answer on "
            "an open stop. Read the run's position with "
            "`uv run gz wp runs`.",
        )

    def test_at_the_bound_the_unblock_names_an_exit(self) -> None:
        self._reach_the_bound()
        self._block()
        self._refused("exit", "work_package_unblocked", self._unblock)

    def test_an_exit_below_the_bound_is_refused(self) -> None:
        self._block()
        self._refused(
            "Nothing is at the bound",
            "work_package_unblocked",
            lambda: self._unblock("reopen", "REQ-0001-stamp"),
        )

    def test_an_exit_outside_the_four_is_refused(self) -> None:
        self._reach_the_bound()
        self._block()
        self._refused(
            "another-cycle",
            "work_package_unblocked",
            lambda: self._unblock("another-cycle"),
        )

    def test_reopen_and_departure_name_their_requirement_and_hold_does_not(self) -> None:
        self._reach_the_bound()
        self._block()
        for exit_taken, req in (("reopen", None), ("departure", None), ("hold", "REQ-0001-stamp")):
            with self.subTest(exit_taken=exit_taken):
                self._refused(
                    "REQ",
                    "work_package_unblocked",
                    lambda e=exit_taken, r=req: self._unblock(e, r),
                )

    def test_a_ruling_below_the_bound_names_no_requirement(self) -> None:
        self._block()
        self._refused(
            "REQ", "work_package_unblocked", lambda: self._unblock(None, "REQ-0001-stamp")
        )

    def test_the_requirement_is_the_one_at_the_bound(self) -> None:
        self._reach_the_bound()
        self._block()
        self._refused(
            "not at the bound",
            "work_package_unblocked",
            lambda: self._unblock("reopen", "REQ-0002-import"),
        )

    def test_a_hold_covers_the_subjects_at_the_bound(self) -> None:
        self._reach_the_bound()
        self._reach_the_bound(req="REQ-0002-import")
        self._block()
        self._unblock("hold")
        self.assertEqual(
            self._rows("work_package_unblocked")[0]["covered"],
            ["REQ-0001-stamp@2", "REQ-0002-import@2"],
        )

    def test_a_departure_settles_its_requirement_alone(self) -> None:
        self._reach_the_bound()
        self._reach_the_bound(req="REQ-0002-import")
        self._block()
        self._depart("DFS-1")
        self._unblock("departure", "REQ-0001-stamp")
        self.assertEqual(self._rows("work_package_unblocked")[0]["covered"], ["REQ-0001-stamp@2"])
        self._block()
        row = self._rows("work_package_blocked")[1]
        self.assertEqual(row["at_bound"], ["REQ-0002-import@2"])

    def test_every_exit_stays_reachable_after_a_hold(self) -> None:
        for exit_taken, req in (("terminate", None), ("reopen", "REQ-0001-stamp")):
            with self.subTest(exit_taken=exit_taken):
                self.setUp()
                self._reach_the_bound()
                self._block()
                self._unblock("hold")
                self._block()
                self.assertEqual(
                    self._rows("work_package_blocked")[1]["held"], ["REQ-0001-stamp@2"]
                )
                self._take(exit_taken, req)
                with self.assertRaisesRegex(WorkPackageLedgerError, exit_taken):
                    self._dispatch("Implementer", req="REQ-0002-import")

    def test_a_departure_stays_reachable_after_a_hold(self) -> None:
        self._reach_the_bound()
        self._block()
        self._unblock("hold")
        self._block()
        self._depart("DFS-1")
        self._unblock("departure", "REQ-0001-stamp")
        self._block()
        self.assertEqual(self._rows("work_package_blocked")[2]["held"], [])

    def test_a_held_subject_needs_no_exit_and_takes_no_second_hold(self) -> None:
        self._reach_the_bound()
        self._block()
        self._unblock("hold")
        self._block()
        self._refused("already held", "work_package_unblocked", lambda: self._unblock("hold"))
        self._unblock()

    def test_a_second_hold_covers_only_the_new_subject(self) -> None:
        self._reach_the_bound()
        self._block()
        self._unblock("hold")
        self._reach_the_bound(req="REQ-0002-import")
        self._block()
        self._unblock("hold")
        self.assertEqual(self._rows("work_package_unblocked")[1]["covered"], ["REQ-0002-import@2"])

    def test_terminate_covers_what_a_hold_left_open(self) -> None:
        self._reach_the_bound()
        self._block()
        self._unblock("hold")
        self._block()
        self._unblock("terminate")
        self.assertEqual(self._rows("work_package_unblocked")[1]["covered"], ["REQ-0001-stamp@2"])

    def test_a_departure_rests_on_a_waiver_on_that_requirement_since_the_block(self) -> None:
        self._reach_the_bound()
        self._depart("DFS-1")
        self._block()
        self._depart("DFS-3")
        self._refused(
            "waiver",
            "work_package_unblocked",
            lambda: self._unblock("departure", "REQ-0001-stamp"),
        )
        self._depart("DFS-1")
        self._unblock("departure", "REQ-0001-stamp")

    def test_a_deviation_is_no_departure_exit(self) -> None:
        self._reach_the_bound(req="REQ-0002-import")
        self._block()
        self._depart("DFS-2")
        self._refused(
            "waiver",
            "work_package_unblocked",
            lambda: self._unblock("departure", "REQ-0002-import"),
        )

    def test_an_empty_ruling_is_refused(self) -> None:
        self._block()
        request = UnblockRequest(work_package=_FIRST, operator_text=" ", attestor="g0")
        self._refused(
            "ruling",
            "work_package_unblocked",
            lambda: record_work_package_unblock(self.catalog, self.ledger, request),
        )


class LiftAtTheBound(_Run):
    """The rulings at the rework bound: the lift books no exit."""

    def test_a_lift_at_the_bound_books_no_exit_and_the_bound_still_holds(self) -> None:
        """The lift ends the stop alone; the subject stays at the
        bound, uncovered, and its next cycle is still refused at dispatch."""
        # given: a subject at the bound, escalated to the operator
        self._reach_the_bound()
        self._block()
        (block,) = self._rows("work_package_blocked")
        self.assertTrue(block["at_bound"])
        # when: the operator lifts the stop
        lifted = record_work_package_unblock(
            self.catalog,
            self.ledger,
            UnblockRequest(work_package=_FIRST, lift=True, operator_text="lift it", attestor="g0"),
        )
        # then: no exit is booked and nothing is covered
        self.assertEqual((lifted.exit_taken, lifted.req, lifted.covered), (None, None, ()))
        assert_returns_the_committed_ts(self, self.ledger, lifted)
        self.assertFalse(is_held(self.ledger, _FIRST))
        # and the rework bound still refuses the subject's next cycle
        self._refused("bound", "work_package_dispatched", lambda: self._dispatch("Implementer"))


class RunPosition(_Run):
    """A package's run position is replayed from its own ledger rows."""

    def position(self):
        held = []
        self.assertIsNone(
            _raised(lambda: held.append(run_position(self.catalog, self.ledger, _FIRST)))
        )
        return held[0]

    def test_a_commenced_package_with_no_dispatch_is_in_flight_with_no_subject(self) -> None:
        position = self.position()
        self.assertIsNotNone(position)
        self.assertEqual(
            (
                position.work_package,
                position.kind,
                position.state,
                position.blocked,
                position.subject,
            ),
            (_FIRST, "work", "commenced", False, None),
        )

    def test_the_subject_is_the_last_dispatchs_beneath_a_later_block(self) -> None:
        self._dispatch("Implementer")
        self._block()
        position = self.position()
        self.assertEqual(
            (position.subject, position.event, position.blocked),
            ("REQ-0001-stamp@2", "work_package_blocked", True),
        )


class DispatchRecord(_Run):
    """A position is told by its dispatch record."""

    def test_a_dispatch_is_bound_to_a_minted_id_and_its_intended_root(self) -> None:
        self._dispatch("Implementer")
        self._dispatch("SpecReviewer")
        first, second = self._rows("work_package_dispatched")
        self.assertRegex(str(first["dispatch_id"]), r"^D-[0-9a-f]{16}$")
        self.assertNotEqual(first["dispatch_id"], second["dispatch_id"])
        self.assertEqual(first["intended_root"], self.root.as_posix())
        self.assertEqual((first["role"], first["subject"]), ("Implementer", "REQ-0001-stamp@2"))

    def test_a_claim_and_an_end_return_the_rows_the_ledger_committed(self) -> None:
        """GHI #1420, the hooks' writers return the row, its ts included."""
        # given a dispatch booked on the run
        dispatch_id = self._dispatch("Implementer").dispatch_id
        assert dispatch_id is not None
        # when its subagent claims it and stops
        claimed = record_dispatch_claim(self.ledger, dispatch_id, "a-implementer", "stamp")
        ended = record_dispatch_end(self.ledger, dispatch_id, "a-implementer")
        # then each carries the ts its row committed
        for booked in (claimed, ended):
            assert booked is not None
            assert_returns_the_committed_ts(self, self.ledger, booked)

    def _request(self, root: str) -> DispatchRequest:
        return DispatchRequest(
            work_package=_FIRST, role="SpecReviewer", model="m", req="REQ-0001-stamp", root=root
        )

    def test_an_intended_root_that_is_not_absolute_and_normal_is_refused(self) -> None:
        for root in ("sandbox", "C:x", " ", "/a/../b", "C:/a/../b"):
            with self.subTest(root=root):
                request = self._request(root)
                self._refused(
                    "intended root",
                    "work_package_dispatched",
                    lambda r=request: record_work_package_dispatch(self.catalog, self.ledger, r),
                )

    def test_an_absolute_root_of_either_platform_is_booked_in_one_form(self) -> None:
        for root, booked in (
            ("/a/b/", "/a/b"),
            ("C:/work/x", "C:/work/x"),
            ("C:\\w\\x", "C:/w/x"),
            ("\\\\server\\share", "//server/share"),
            ("//server/share/dir/", "//server/share/dir"),
            ("C:/", "C:/"),
            ("/", "/"),
        ):
            with self.subTest(root=root):
                request = self._request(root)
                held: list[WorkPackageDispatchedEvent] = []
                self.assertIsNone(
                    _raised(
                        lambda r=request, held=held: held.append(
                            record_work_package_dispatch(self.catalog, self.ledger, r)
                        )
                    )
                )
                self.assertEqual(held[0].intended_root, booked)

    def test_a_dispatch_is_found_by_its_id_and_an_unknown_id_finds_none(self) -> None:
        event = self._dispatch("Implementer")
        assert event.dispatch_id is not None
        assert_returns_the_committed_ts(self, self.ledger, event)
        found = find_dispatch(self.ledger, event.dispatch_id)
        assert found is not None
        self.assertEqual(found.intended_root, self.root.as_posix())
        self.assertEqual(found.role, "Implementer")
        self.assertIsNone(found.order)
        self.assertIsNone(find_dispatch(self.ledger, "D-0000000000000000"))

    def test_the_dispatch_line_is_read_back_from_a_prompt(self) -> None:
        event = self._dispatch("Implementer")
        assert event.dispatch_id is not None
        prompt = f"{dispatch_line(event.dispatch_id)}\n\nImplement REQ-1."
        self.assertEqual(read_dispatch_id(prompt), event.dispatch_id)

    def test_a_prompt_with_no_line_or_two_different_lines_names_no_dispatch(self) -> None:
        one, two = "D-" + "a" * 16, "D-" + "b" * 16
        for prompt in (
            "Implement REQ-1.",
            f"{dispatch_line(one)}\n{dispatch_line(two)}",
            "GZKIT-DISPATCH: not-an-id",
        ):
            with self.subTest(prompt=prompt):
                self.assertIsNone(read_dispatch_id(prompt))
        self.assertEqual(read_dispatch_id(f"{dispatch_line(one)}\n{dispatch_line(one)}"), one)


class OldBlockRows(unittest.TestCase):
    """A row booked before the count was renamed still reads."""

    def test_a_row_naming_fix_cycles_reads_as_reworks(self) -> None:
        row = {
            "event": "work_package_blocked", "id": "WP-0001-x", "work_package": "WP-0001-x",
            "reason": "r", "next_operator_action": "n", "fix_cycles": {"REQ-0001-x@1": 2},
            "refutations": {}, "bound": 2, "at_bound": (), "held": (), "exits_used": (),
            "reopened": (),
        }  # fmt: skip
        self.assertEqual(WorkPackageBlockedEvent.model_validate(row).reworks, {"REQ-0001-x@1": 2})


class DispatchVoid(_Run):
    """A dispatch the coordinator abandons is voided, never open."""

    def _booked(self, package: str = _FIRST) -> str:
        event = self._dispatch("Implementer", package)
        assert event.dispatch_id is not None
        return event.dispatch_id

    def _elsewhere(self) -> str:
        """Book a dispatch for another root, so it can be open.

        Returns:
            Its dispatch id.

        """
        request = DispatchRequest(
            work_package=_FIRST,
            role="Implementer",
            model="m",
            req="REQ-0001-stamp",
            root="/elsewhere",
        )
        event = record_work_package_dispatch(self.catalog, self.ledger, request)
        assert event.dispatch_id is not None
        return event.dispatch_id

    def test_a_voided_dispatch_is_no_dispatch_and_never_open(self) -> None:
        dispatch_id = self._elsewhere()
        held: list[list[str]] = []
        self.assertIsNone(
            _raised(
                lambda: held.append(open_unclaimed_dispatches(self.ledger, self.root.as_posix()))
            )
        )
        self.assertEqual(held, [[dispatch_id]])
        event = record_dispatch_void(self.ledger, _FIRST, dispatch_id, "never spawned")
        self.assertEqual((event.dispatch_id, event.reason), (dispatch_id, "never spawned"))
        assert_returns_the_committed_ts(self, self.ledger, event)
        self.assertIsNone(find_dispatch(self.ledger, dispatch_id))
        self.assertEqual(open_unclaimed_dispatches(self.ledger, self.root.as_posix()), [])

    def test_a_void_is_refused_for_an_unknown_a_foreign_or_a_voided_dispatch(self) -> None:
        dispatch_id = self._booked()
        cases = (
            ("D-0000000000000000", _FIRST, "unknown"),
            (dispatch_id, _SECOND, "foreign"),
        )
        for target, package, label in cases:
            with self.subTest(case=label), self.assertRaises(WorkPackageLedgerError):
                record_dispatch_void(self.ledger, package, target, "why")
        record_dispatch_void(self.ledger, _FIRST, dispatch_id, "why")
        with self.assertRaises(WorkPackageLedgerError):
            record_dispatch_void(self.ledger, _FIRST, dispatch_id, "again")
        self.assertEqual(len(self._rows("dispatch_voided")), 1)


if __name__ == "__main__":
    unittest.main()


#: The roles that take a requirement to its limit: a free dispatch and every rework.
_TO_THE_LIMIT = (*("Implementer", "SpecReviewer") * MAX_REVIEW_REWORKS, "Implementer")
_MARK = ("--attestor", "g0", "--operator-text", "The operator's words.")
_ESCALATE = ("--trigger", "operator-decision", "--reason", "R.", "--next-action", "Rule on it.")


@contextlib.contextmanager
def _landing_first(act: Callable[[], None]) -> Generator[list[bool]]:
    """Run *act* once, as the ledger's write lock is first asked for and before it is taken.

    What another writer lands there is seen only by a check that reads inside the lock.

    Yields:
        A list holding True once *act* has run.

    """
    lock = ledger_module.exclusive_file_lock
    landed: list[bool] = []

    @contextlib.contextmanager
    def raced(path: Path) -> Generator[None]:
        if not landed:
            landed.append(True)
            act()
        with lock(path):
            yield

    with patch.object(ledger_module, "exclusive_file_lock", raced):
        yield landed


class CatalogReopenExit(_LockCase):
    """REQ-0026: the exit reports a reopening of the outcome, every act through its verb."""

    _WORK = "WP-0002-build"
    _REQS: ClassVar[tuple[str, str]] = ("REQ-0001-first", "REQ-0002-second")

    @override
    def setUp(self) -> None:
        super().setUp()
        self.work_package()
        self.commence(self._WORK, *self._REQS)

    def commence(self, package: str, *reqs: str) -> None:
        baseline = [part for req in reqs for part in ("--baseline", f"{req}@1")]
        self.gz("wp", "freeze", package, *baseline, *self._FREEZE)
        self.gz("wp", "commence", package, "--evidence", "e")

    def dispatch(self, role: str, req: str, package: str = _WORK, code: int = 0) -> str:
        words = ("--role", role, "--model", "m", "--req", req)
        return self.gz("wp", "dispatch", package, *words, code=code)

    def stop_at_the_limit(self) -> None:
        """Take the first requirement to its limit, and block the package on the operator."""
        for role in _TO_THE_LIMIT:
            self.dispatch(role, self._REQS[0])
        self.assertIn("bound", self.dispatch("Implementer", self._REQS[0], code=3))
        self.gz("wp", "block", self._WORK, *_ESCALATE)

    def reopen(self, req: str) -> None:
        self.gz("catalog", "reopen", "OUT-0001", "--req", req, "--reason", "It is wrong.", *_MARK)

    def take_the_exit(self, code: int = 0) -> str:
        call = ("wp", "unblock", self._WORK, "--exit", "reopen", "--req", self._REQS[0], *_MARK)
        return self.gz(*call, code=code)

    def assert_exit_refused(self) -> None:
        before = _bytes()
        output = self.take_the_exit(code=3)
        self.assertIn(f"gz catalog reopen OUT-0001-intake --req {self._REQS[0]}", output)
        self.assertEqual(_bytes(), before)

    @covers(_REOPEN_REQ)
    def test_the_exit_waits_on_a_reopening_that_names_the_requirement_since_the_stop(
        self,
    ) -> None:
        """Criterion 7."""
        # given a reopening that named it before the stop
        self.reopen(self._REQS[0])
        self.stop_at_the_limit()
        # when the exit is taken, then it is refused, and so it is after another's reopening
        self.assert_exit_refused()
        self.reopen(self._REQS[1])
        self.assert_exit_refused()
        # and once a reopening names it, the exit is accepted
        self.reopen(self._REQS[0])
        self.take_the_exit()
        self.assertEqual(_rows("work_package_unblocked")[-1]["exit_taken"], "reopen")

    @covers(_REOPEN_REQ)
    def test_a_reopening_voided_just_before_the_booking_refuses_the_exit(self) -> None:
        """Criterion 7: the check reads the ledger under the lock the exit is booked in."""
        # given a reopening that names the requirement since the stop
        self.stop_at_the_limit()
        self.reopen(self._REQS[0])
        # when it is voided once the exit is under way, before the exit takes the write lock
        with _landing_first(lambda: _correct("outcome_transitioned", _OUT, "void")) as landed:
            output = self.take_the_exit(code=3)
        # then the exit is refused, and books nothing
        self.assertEqual(landed, [True])
        self.assertIn(f"No reopening naming {self._REQS[0]}", output)
        self.assertEqual(_rows("work_package_unblocked"), [])

    @covers(_REOPEN_REQ)
    def test_after_the_exit_the_requirement_is_at_its_limit_and_its_successor_starts_clean(
        self,
    ) -> None:
        """Criterion 9, for a catalog requirement."""
        # given the exit taken on a reopening, then a new package on the outcome
        self.stop_at_the_limit()
        self.reopen(self._REQS[0])
        self.take_the_exit()
        self.gz(
            "catalog", "req", "--outcome", "OUT-0001", "--slug", "again", "--statement", "Again.",
            "--criterion", "s|o|e", "--kind", "BEHAVIOR", "--supersedes", self._REQS[0],
        )  # fmt: skip
        self.gz("wp", "new", "--kind", "work", "--slug", "again", "--outcome", "OUT-0001-intake")
        self.gz("wp", "initiate", "WP-0003-again", "--operator-text", "open it")
        self.commence("WP-0003-again", self._REQS[0], "REQ-0004-again")
        # when each is dispatched there, then the first is still refused at its limit
        output = self.dispatch("Implementer", self._REQS[0], "WP-0003-again", code=3)
        self.assertIn("bound", output)
        # and the one that supersedes it takes the whole bound
        for role in _TO_THE_LIMIT:
            self.dispatch(role, "REQ-0004-again", "WP-0003-again")


class _RepairExit(_CommencedOrder):
    """A repair requirement taken to its limit, and what puts its successor on record."""

    _REPAIR_REQ = "REQ-0001-stamp"
    _RUN = ("RP-0001-stamp", "--order", "RO-0001-import")

    def stop_at_the_limit(self) -> None:
        for role in _TO_THE_LIMIT:
            words = ("--role", role, "--model", "m", "--req", self._REPAIR_REQ)
            self.wp("dispatch", *self._RUN, *words)
        self.wp("block", *self._RUN, *_ESCALATE)

    def write(self, slug: str, *supersedes: str, code: int = 0) -> None:
        self.wp(
            "req", "new", "RP-0001-stamp", "--slug", slug, "--statement", "It imports.",
            "--criterion", "s|o|e", "--kind", "BEHAVIOR", "--problem-report", "1301", *supersedes,
            code=code,
        )  # fmt: skip

    def take_the_exit(self, code: int = 0) -> str:
        call = ("unblock", *self._RUN, "--exit", "reopen", "--req", self._REPAIR_REQ, *_MARK)
        return self.wp(*call, code=code)

    def assert_exit_refused(self) -> None:
        output = self.take_the_exit(code=3)
        self.assertIn(f"gz wp req new RP-0001-stamp --supersedes {self._REPAIR_REQ}", output)
        self.assertEqual(self.rows("work_package_unblocked"), [])

    _RESUME_IT = ("req", "new", "RP-0001-stamp", "--resume", "REQ-0002-again")

    def fail_to_write(self) -> None:
        """Book REQ-0002-again's start, superseding the requirement, its store write failing."""
        blocker = _CATALOG / "reqs.json.gz.tmp"
        blocker.mkdir()
        self.write("again", "--supersedes", self._REPAIR_REQ, code=3)
        blocker.rmdir()
        self.assertEqual(self.rows("repair_req_started")[-1]["req"], "REQ-0002-again")

    def hold_by_hand(self, **changed: object) -> None:
        """Put REQ-0002-again in the store by hand, its booked record with fields changed."""
        _drop("REQ-0002-again")
        path = _CATALOG / "reqs.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        payload["reqs"].append(self.rows("repair_req_started")[-1]["record"] | changed)
        path.write_text(json.dumps(payload), encoding="utf-8")


class RepairReopenExit(_RepairExit):
    """REQ-0026: a repair requirement has no outcome, so the exit reports its successor."""

    @covers(_REOPEN_REQ)
    def test_the_exit_waits_on_a_requirement_superseding_it_written_since_the_stop(self) -> None:
        """Criterion 8."""
        # given one that superseded it before the stop
        self.write("early", "--supersedes", self._REPAIR_REQ)
        self.stop_at_the_limit()
        # when the exit is taken, then it is refused, and so it is beside one superseding nothing
        self.assert_exit_refused()
        self.write("beside")
        self.assert_exit_refused()
        # and once one written since supersedes it, the exit is accepted
        self.write("again", "--supersedes", self._REPAIR_REQ)
        self.take_the_exit()
        self.assertEqual(self.rows("work_package_unblocked")[-1]["exit_taken"], "reopen")

    @covers(_REOPEN_REQ)
    def test_a_successor_whose_store_write_failed_is_none_written_until_its_resume(self) -> None:
        """Criterion 8: a start is booked before the store holds the requirement."""
        # given a successor whose start is booked and whose store write failed
        self.stop_at_the_limit()
        self.fail_to_write()
        # when the exit is taken, then it is refused, naming the resume, and books nothing
        before = _bytes()
        output = self.take_the_exit(code=3)
        self.assertIn("gz wp req new RP-0001-stamp --resume REQ-0002-again", output)
        self.assertEqual(_bytes(), before)
        # and once the resume wrote it, the exit is accepted
        self.wp(*self._RESUME_IT)
        self.take_the_exit()
        self.assertEqual(self.rows("work_package_unblocked")[-1]["exit_taken"], "reopen")

    @covers(_REOPEN_REQ)
    def test_the_exit_reads_the_catalog_under_the_lock_it_is_booked_in(self) -> None:
        """Criterion 8: a store the successor left after the call began is read as it stands."""
        self.stop_at_the_limit()
        self.write("again", "--supersedes", self._REPAIR_REQ)
        with _landing_first(lambda: _drop("REQ-0002-again")) as landed:
            output = self.take_the_exit(code=3)
        self.assertEqual(landed, [True])
        self.assertIn("--resume REQ-0002-again", output)
        self.assertEqual(self.rows("work_package_unblocked"), [])

    @covers(_REOPEN_REQ)
    def test_a_start_booked_for_a_requirement_already_written_is_none_written_since(self) -> None:
        """Criterion 8: `gz wp req record-start` books what a commit held before."""
        ledger = Ledger(Path(".gzkit") / "ledger.jsonl")
        record = {"id": "REQ-0002-old", "specialization": "repair", "supersedes": self._REPAIR_REQ}
        record["held_on"] = "RP-0001-stamp"
        for commit, written in (("0" * 40, False), (None, True)):
            with self.subTest(commit=commit):
                ledger.book(
                    RepairReqStartedEvent(
                        event="repair_req_started", id="REQ-0002-old", req="REQ-0002-old",
                        record=record, commit=commit,
                    )
                )  # fmt: skip
                self.assertEqual(
                    [one.name for one in successors_of(ledger, self._REPAIR_REQ)],
                    ["REQ-0002-old"] if written else [],
                )

    @covers(_REOPEN_REQ)
    def test_after_the_exit_the_requirement_is_at_its_limit_and_its_successor_starts_clean(
        self,
    ) -> None:
        """Criterion 9, for a repair requirement."""
        # given the exit taken on a requirement that supersedes it
        self.stop_at_the_limit()
        self.write("again", "--supersedes", self._REPAIR_REQ)
        self.take_the_exit()
        # when the order is blocked again, then the count of the first still stands at its limit
        self.wp("block", *self._RUN, *_ESCALATE)
        counted = self.rows("work_package_blocked")[-1]["reworks"]
        self.assertEqual(counted, {f"{self._REPAIR_REQ}@1": MAX_REVIEW_REWORKS})
        # and no order may take it up, while the one that supersedes it takes the whole bound
        order = "RO-0002-again"
        self.new("again")
        bind = ("--risk-note", "R.", "--review-receipt", "v", "--evidence", "e")
        output = self.gz("freeze", order, "--baseline", f"{self._REPAIR_REQ}@1", *bind, code=3)
        self.assertIn("REQ-0002-again", output)
        self.gz("freeze", order, "--baseline", "REQ-0002-again@1", *bind)
        self.gz("commence", order, "--evidence", "e", "--no-isolation", "Edits a doc.")
        for role in _TO_THE_LIMIT:
            words = ("--role", role, "--model", "m", "--req", "REQ-0002-again")
            self.wp("dispatch", "RP-0001-stamp", "--order", order, *words)


class RepairSuccessorWritten(_RepairExit):
    """REQ-0026 criterion 8: which successor is written since the stop, and which is none."""

    @covers(_REOPEN_REQ)
    def test_a_successor_started_before_the_stop_and_written_since_is_accepted(self) -> None:
        """Criterion 8: it is written when the store holds it, not when its start is booked."""
        # given a start whose store write failed before the stop, which says so
        self.fail_to_write()
        self.stop_at_the_limit()
        # when the exit is taken before its resume, then it is refused, naming the resume
        self.assertIn("--resume REQ-0002-again", self.take_the_exit(code=3))
        # and once the resume wrote it, the exit is accepted
        self.wp(*self._RESUME_IT)
        self.take_the_exit()
        self.assertEqual(self.rows("work_package_unblocked")[-1]["exit_taken"], "reopen")

    @covers(_REOPEN_REQ)
    def test_a_successor_finished_before_the_stop_is_none_written_since(self) -> None:
        """Criterion 8: a resume that finished before the stop leaves nothing unwritten."""
        self.fail_to_write()
        self.wp(*self._RESUME_IT)
        self.stop_at_the_limit()
        self.assert_exit_refused()

    @covers(_REOPEN_REQ)
    def test_a_successor_finished_as_the_stop_is_booked_is_none_written_since(self) -> None:
        """Criterion 8: the stop reads the store under the lock it is booked in."""
        self.fail_to_write()
        for role in _TO_THE_LIMIT:
            words = ("--role", role, "--model", "m", "--req", self._REPAIR_REQ)
            self.wp("dispatch", *self._RUN, *words)
        with _landing_first(self.hold_by_hand) as landed:
            self.wp("block", *self._RUN, *_ESCALATE)
        # then the exit is refused until the resume says the write ended
        self.assertEqual(landed, [True])
        self.assertIn("--resume REQ-0002-again", self.take_the_exit(code=3))
        self.assertEqual(self.rows("work_package_unblocked"), [])

    @covers(_REOPEN_REQ)
    def test_a_successor_written_before_the_stop_and_changed_by_hand_is_none_written_since(
        self,
    ) -> None:
        """Criterion 8: a hand edit put right after the stop writes no requirement since it."""
        self.write("again", "--supersedes", self._REPAIR_REQ)
        self.hold_by_hand(statement="Something else.")
        self.stop_at_the_limit()
        self.hold_by_hand()
        self.assert_exit_refused()

    def assert_the_other_form_is_refused_until_it_is_as_booked(self) -> None:
        output = self.take_the_exit(code=3)
        self.assertIn("REQ-0002-again differs from its last booked form in supersedes.", output)
        self.assertIn(f'{{"supersedes": "{self._REPAIR_REQ}"}}: restore it', output)
        self.assertEqual(self.rows("work_package_unblocked"), [])
        # and once the record is as booked, the exit is accepted
        _drop("REQ-0002-again")
        self.wp(*self._RESUME_IT)
        self.take_the_exit()
        self.assertEqual(self.rows("work_package_unblocked")[-1]["exit_taken"], "reopen")

    @covers(_REOPEN_REQ)
    def test_a_record_that_supersedes_nothing_is_no_successor(self) -> None:
        """Criterion 8: the id alone is not enough; the record is read as last booked."""
        # given a start since the stop, and by hand a record of its id that supersedes nothing
        self.stop_at_the_limit()
        self.fail_to_write()
        self.hold_by_hand(supersedes=None)
        # when the exit is taken, then it is refused, naming the record and what differs
        self.assert_the_other_form_is_refused_until_it_is_as_booked()

    @covers(_REOPEN_REQ)
    def test_a_record_that_superseded_nothing_at_the_stop_is_unwritten_there(self) -> None:
        """Criterion 8: the same record held before the stop is no successor written by then."""
        self.fail_to_write()
        self.hold_by_hand(supersedes=None)
        self.stop_at_the_limit()
        self.assert_the_other_form_is_refused_until_it_is_as_booked()

    @covers(_REOPEN_REQ)
    def test_a_successor_edited_since_is_read_in_its_edited_form(self) -> None:
        """Criterion 8: the last booked form is the start as its edits changed it."""
        self.fail_to_write()
        self.stop_at_the_limit()
        self.wp(*self._RESUME_IT)
        # given an edit booked since, whose store write failed
        _book(
            "catalog_edited", "REQ-0002-again", subject="REQ-0002-again", field="statement",
            before="It imports.", after="It imports twice.", editor="c", approver="g0",
        )  # fmt: skip
        # when the exit is taken, then it is refused, naming the edit's own resume
        output = self.take_the_exit(code=3)
        self.assertIn("gz catalog edit REQ-0002-again --resume", output)
        # and once the store holds the edited form, the exit is accepted
        self.hold_by_hand(statement="It imports twice.", revision=2)
        self.take_the_exit()
        self.assertEqual(self.rows("work_package_unblocked")[-1]["exit_taken"], "reopen")

    @covers(_REOPEN_REQ)
    def test_a_voided_start_the_stop_named_is_no_successor(self) -> None:
        """Criterion 8: a voided start never happened, whatever the stop said of it."""
        self.fail_to_write()
        self.stop_at_the_limit()
        self.wp(*self._RESUME_IT)
        _correct("repair_req_started", "REQ-0002-again", "void")
        self.assert_exit_refused()

    @covers(_REOPEN_REQ)
    def test_a_second_stop_says_anew_what_was_unwritten(self) -> None:
        """Criterion 8: the exit is read against the stop it answers, not an earlier one."""
        # given a successor unwritten at the first stop and written before the second
        self.fail_to_write()
        self.stop_at_the_limit()
        self.wp("unblock", *self._RUN, "--exit", "hold", *_MARK)
        self.wp(*self._RESUME_IT)
        self.wp("block", *self._RUN, *_ESCALATE)
        # when the exit is taken on the second, then it was not written since
        output = self.take_the_exit(code=3)
        self.assertIn(f"No requirement superseding {self._REPAIR_REQ}", output)

    @covers(_FINISH_REQ)
    def test_a_stop_lists_no_successor_and_an_old_stops_list_is_not_used(self) -> None:
        """REQ-0029 criterion 7."""
        # given an old successor, and a stop
        self.write("again", "--supersedes", self._REPAIR_REQ)
        self.stop_at_the_limit()
        self.assertEqual(self.rows("work_package_blocked")[-1]["unwritten"], [])
        # when the stop's row lists it as unwritten, as one booked before this change might
        path = Path(".gzkit") / "ledger.jsonl"
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        for row in rows:
            if row["event"] == "work_package_blocked":
                row["unwritten"] = ["REQ-0002-again"]
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        # then the row reads, and the exit is refused all the same
        self.assert_exit_refused()

    def reopened(self) -> None:
        self.take_the_exit()
        self.assertEqual(self.rows("work_package_unblocked")[-1]["exit_taken"], "reopen")

    @covers(_FINISH_REQ)
    def test_one_written_removed_and_restored_around_the_stop_is_refused(self) -> None:
        """REQ-0029 criterion 1 (DSC-0017)."""
        self.write("again", "--supersedes", self._REPAIR_REQ)
        _drop("REQ-0002-again")
        self.stop_at_the_limit()
        self.wp(*self._RESUME_IT)
        self.assert_exit_refused()

    @covers(_FINISH_REQ)
    def test_one_written_before_saves_had_finishes_and_restored_is_refused(self) -> None:
        """REQ-0029 criterion 1, on a ledger from before finishes were booked."""
        # given a successor whose rows are as they were booked then
        self.write("again", "--supersedes", self._REPAIR_REQ)
        path = Path(".gzkit") / "ledger.jsonl"
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        old = [row for row in rows if row["event"] != "catalog_write_finished"]
        for row in old:
            row.pop("finish_follows", None)
        path.write_text("".join(json.dumps(row) + "\n" for row in old), encoding="utf-8")
        # when it is removed, the order stopped and the record restored
        _drop("REQ-0002-again")
        self.stop_at_the_limit()
        self.wp(*self._RESUME_IT)
        # then it is not one written since
        self.assert_exit_refused()

    @covers(_FINISH_REQ)
    def test_one_whose_write_a_resume_finished_after_the_stop_is_taken(self) -> None:
        """REQ-0029 criterion 2, on a ledger with no earlier finish."""
        path = Path(".gzkit") / "ledger.jsonl"
        rows = path.read_text(encoding="utf-8").splitlines(keepends=True)
        kept = [row for row in rows if "catalog_write_finished" not in row]
        path.write_text("".join(kept), encoding="utf-8")
        self.fail_to_write()
        self.assertEqual(self.rows("catalog_write_finished"), [])
        self.stop_at_the_limit()
        self.wp(*self._RESUME_IT)
        self.reopened()

    @covers(_FINISH_REQ)
    def test_one_voided_before_the_stop_and_reinstated_after_it_is_taken(self) -> None:
        """REQ-0029 criterion 3 (DSC-0020)."""
        self.fail_to_write()
        _correct("repair_req_started", "REQ-0002-again", "void")
        self.stop_at_the_limit()
        _correct("repair_req_started", "REQ-0002-again", "reinstated")
        self.wp(*self._RESUME_IT)
        self.reopened()

    @covers(_FINISH_REQ)
    def test_one_held_by_hand_in_another_form_at_the_stop_is_taken_once_corrected(self) -> None:
        """REQ-0029 criterion 4 (DSC-0017), once the ledger holds a finish."""
        self.write("beside")
        blocker = _CATALOG / "reqs.json.gz.tmp"
        blocker.mkdir()
        self.write("late", "--supersedes", self._REPAIR_REQ, code=3)
        blocker.rmdir()
        path = _CATALOG / "reqs.json"

        def by_hand(**changed: object) -> None:
            _drop("REQ-0003-late")
            payload = json.loads(path.read_text(encoding="utf-8"))
            payload["reqs"].append(self.rows("repair_req_started")[-1]["record"] | changed)
            path.write_text(json.dumps(payload), encoding="utf-8")

        by_hand(statement="Something else.")
        self.stop_at_the_limit()
        by_hand()
        # held as booked, its finish is still owed, and the refusal names the resume
        resume = "gz wp req new RP-0001-stamp --resume REQ-0003-late"
        self.assertIn(resume, self.take_the_exit(code=3))
        self.wp("req", "new", "RP-0001-stamp", "--resume", "REQ-0003-late")
        self.reopened()

    @covers(_FINISH_REQ)
    def test_an_old_one_edited_after_the_stop_is_refused(self) -> None:
        """REQ-0029 criterion 5: an edit's finish is not its start's."""
        self.write("again", "--supersedes", self._REPAIR_REQ)
        self.stop_at_the_limit()
        _book(
            "catalog_edited", "REQ-0002-again", subject="REQ-0002-again", field="statement",
            before="It imports.", after="It imports twice.", editor="c", approver="g0",
        )  # fmt: skip
        self.hold_by_hand(statement="It imports twice.", revision=2)
        late = "2099-01-01T00:00:00+00:00"
        _book("catalog_write_finished", "REQ-0002-again", records=["REQ-0002-again"], ts=late)
        self.assert_exit_refused()

    @covers(_FINISH_REQ)
    def test_one_held_as_booked_whose_finish_is_owed_is_refused_naming_the_resume(self) -> None:
        """REQ-0029 criterion 6: the file was written and the finish was not."""
        self.write("beside")
        self.stop_at_the_limit()
        self.write("late", "--supersedes", self._REPAIR_REQ)
        path = Path(".gzkit") / "ledger.jsonl"
        *kept, last = path.read_text(encoding="utf-8").splitlines(keepends=True)
        self.assertIn("catalog_write_finished", last)
        path.write_text("".join(kept), encoding="utf-8")
        output = self.take_the_exit(code=3)
        self.assertIn("no finish for its write", output)
        self.assertIn("gz wp req new RP-0001-stamp --resume REQ-0003-late", output)
        self.wp("req", "new", "RP-0001-stamp", "--resume", "REQ-0003-late")
        self.reopened()
