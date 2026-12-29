"""The landed close: an opened order closes as proceed on landed commits (REQ-0010, GHI #1441).

An opened, never-frozen order closes through Gate 5 as proceed on commits that landed on
main before it was opened, naming the repair REQs they satisfy, once its own final point
has read exactly those commits against exactly those REQs and is signed. An order whose
landed final point is recorded is never frozen. Every refusal writes nothing.
"""

import json
import os
import subprocess
import threading
import unittest
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, override
from unittest import mock

from gzkit import order_ledger
from gzkit.cli import main
from gzkit.events import BaselinedReq
from gzkit.executables import resolve_executable
from gzkit.ledger import Ledger, LedgerEvent
from gzkit.ledger_events import acceptance_recorded_event
from gzkit.models.catalog import RepairReq, load_catalog
from gzkit.mx.git_commits import GitCommitReader
from gzkit.mx.inspection import InspectionError, InspectRequest, record_inspection_dispatch
from gzkit.mx.inspection_points import final_point_id, landed_final, landed_final_recorded
from gzkit.order_ledger import (
    OrderLedgerError,
    OrderMove,
    order_holds,
    order_state,
    record_order_transition,
)
from gzkit.traceability import covers
from gzkit.work_package_ledger import package_held_reqs
from gzkit.work_package_run import BlockRequest, inspector_stop_event
from tests.commands.common import CliRunner, _isolated_git_env, _quick_init
from tests.commands.test_wp_order import _seed_catalog
from tests.governance.test_catalog import seat_starts
from tests.mx.inspected import inspection_receipt
from tests.test_order_ledger import _catalog, _order, _OrderCase, _repair_req

if TYPE_CHECKING:
    from collections.abc import Callable

_REQ = "REQ-0010-landed-close-on-final-point"
_CREDIT = "REQ-0006-landed-close-credit-two"
_ORDER, _OTHER, _PACKAGE = "RO-0001-import", "RO-0002-matcher", "RP-0001-stamp"
_THIRD = "RO-0003-third"
_OLD = "2020-01-01T00:00:00+00:00"
_LATE = "2099-01-01T00:00:00+00:00"
#: How long the first writer, past its checks, waits for the second to pass its own. Unserialized,
#: the second passes at once and ends the wait; serialized, it cannot check until the first has
#: written, so the wait runs out and is the whole cost of the race under the fix (GHI #1451).
_RACE_WINDOW_SECONDS = 0.5


def _git(root: Path, *args: str, date: str = _OLD, author: str | None = None) -> str:
    dates = {"GIT_COMMITTER_DATE": date, "GIT_AUTHOR_DATE": author or date}
    return subprocess.run(  # noqa: S603 — a fixed git argv in the test's own repository
        [resolve_executable("git"), *args],
        cwd=root,
        env=_isolated_git_env({**os.environ, **dates}),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    ).stdout.strip()


def _commit(root: Path, name: str, date: str = _OLD, author: str | None = None) -> str:
    """Commit *name* on the checked-out branch, committed at *date*, authored at *author*.

    Returns:
        The new commit's full id.

    """
    (root / name).write_text(name, encoding="utf-8")
    _git(root, "add", name, date=date)
    _git(root, "commit", "-q", "-m", f"land {name}", date=date, author=author)
    return _git(root, "rev-parse", "HEAD")


def _repo(root: Path) -> dict[str, str]:
    """Build a repository: two old commits on main, one late on main, one old off main.

    Returns:
        The commits by name: ``a`` and ``b`` landed, ``late`` and ``side`` not admissible.

    """
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "fixture@example.invalid")
    _git(root, "config", "user.name", "fixture")
    a = _commit(root, "a.txt")
    b = _commit(root, "b.txt")
    _git(root, "checkout", "-q", "-b", "side")
    side = _commit(root, "side.txt")
    _git(root, "checkout", "-q", "main")
    late = _commit(root, "late.txt", _LATE)
    return {"a": a, "b": b, "side": side, "late": late}


def _req(text: str) -> BaselinedReq:
    req, _, revision = text.partition("@")
    return BaselinedReq(req=req, revision=int(revision))


class _LandedCase(_OrderCase):
    """An opened order in a repository whose main holds the landed commits."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.root = Path(self._dir.name) / "repo"
        self.root.mkdir()
        self.sha = _repo(self.root)
        newer = _repair_req("REQ-0005-new", _PACKAGE).model_copy(
            update={"supersedes": "REQ-0004-old"}
        )
        self.catalog = _catalog().model_copy(
            update={
                "reqs": (*_catalog().reqs, _repair_req("REQ-0004-old", _PACKAGE), newer),
            }
        )
        self.reader = GitCommitReader(self.root)
        for order in (_ORDER, _OTHER):
            self.move("opened", order=order, operator_text="open it")

    def mint(self, order: str, commits: tuple[str, ...], reqs: tuple[str, ...]) -> str:
        request = InspectRequest(
            work_package=_PACKAGE,
            order=order,
            point=final_point_id(order),
            model="m",
            root=self.root.as_posix(),
            landed_commits=commits,
            landed_reqs=tuple(map(_req, reqs)),
        )
        minted = record_inspection_dispatch(
            self.catalog, self.ledger, request, input_digest=lambda: "inspected"
        )
        return str(minted.event.dispatch_id)

    def review(self, order: str, dispatch: str, *, verdict: str = "accepted") -> None:
        findings = ({"id": "F1", "kind": "counterexample", "description": "x"},)
        receipt = inspection_receipt(
            verdict=verdict, findings=findings if verdict == "refuted" else ()
        )
        self.ledger.append(
            acceptance_recorded_event(
                order,
                "review",
                receipt,
                check_tier="inspection",
                dispatch_id=dispatch,
                point=final_point_id(order),
            )
        )

    def land(
        self, order: str = _ORDER, commits: tuple[str, ...] = (), reqs: tuple[str, ...] = ()
    ) -> str:
        """Record the order's landed final point and sign it.

        Returns:
            The QAI dispatch that recorded it.

        """
        dispatch = self.mint(order, commits or (self.sha["a"],), reqs or ("REQ-0001-stamp@1",))
        self.review(order, dispatch)
        return dispatch

    def close(self, order: str = _ORDER, **fields: object) -> object:
        return record_order_transition(
            self.catalog, self.ledger, self.close_move(order, **fields), commits=self.reader
        )

    def close_move(self, order: str = _ORDER, **fields: object) -> OrderMove:
        """Build the landed close on commit ``a`` naming REQ-0001-stamp@1, unless *fields* say.

        Returns:
            The move.

        """
        return OrderMove.model_validate(
            {
                "order": order,
                "to_state": "closed",
                "evidence": "gate 5",
                "decision": "proceed",
                "attestor": "g0",
                "attestation_text": "the landed work holds",
                "residual_risk": "none",
                "landed_commits": (self.sha["a"],),
                "landed_reqs": (_req("REQ-0001-stamp@1"),),
                **fields,
            }
        )

    def refused(self, order: str = _ORDER, **fields: object) -> str:
        """Close, assert the refusal, and assert no order_transitioned row was written.

        Returns:
            The refusal's text.

        """
        before = len(self.ledger.query(event_type="order_transitioned"))
        with self.assertRaises(OrderLedgerError) as caught:
            self.close(order, **fields)
        self.assertEqual(len(self.ledger.query(event_type="order_transitioned")), before)
        return " ".join(str(caught.exception).split())


class LandedPointRecordedTests(_LandedCase):
    @covers(_REQ)
    def test_the_signed_point_records_the_commits_and_reqs_given(self) -> None:
        """Criterion 1: the final point of an opened order records the landed scope."""
        # given an opened, never-frozen order and two landed commits on two REQ@revisions
        commits, reqs = (self.sha["a"], self.sha["b"]), ("REQ-0001-stamp@1", "REQ-0002-import@1")
        # when its final point is recorded with them and signed
        self.assertFalse(landed_final_recorded(self.ledger, _ORDER))
        self.land(commits=commits, reqs=reqs)
        # then the signed point records exactly those commits and REQs
        self.assertTrue(landed_final_recorded(self.ledger, _ORDER))
        signed = landed_final(self.ledger, _ORDER)
        self.assertIsNotNone(signed)
        assert signed is not None
        self.assertEqual(signed.commits, commits)
        self.assertEqual(signed.reqs, tuple(map(_req, reqs)))

    @covers(_REQ)
    def test_a_recorded_point_not_yet_reviewed_is_recorded_but_not_signed(self) -> None:
        """Criterion 1 (review note): recorded and signed are two states of the point."""
        # given the landed final point minted but no review imported
        self.mint(_ORDER, (self.sha["a"],), ("REQ-0001-stamp@1",))
        # then it is recorded and not signed
        self.assertTrue(landed_final_recorded(self.ledger, _ORDER))
        self.assertIsNone(landed_final(self.ledger, _ORDER))

    @covers(_REQ)
    def test_a_landed_point_on_a_frozen_order_is_refused(self) -> None:
        """Review note: landed proceeds from opened only, so a frozen order records none."""
        # given an order frozen on its baseline
        self.move("frozen", order=_OTHER, baseline=(_req("REQ-0002-import@1"),),
                  risk_note="r", review_receipt="v")  # fmt: skip
        before = len(self.ledger.query(event_type="work_package_dispatched"))
        # when a landed final point is minted on it
        with self.assertRaises(InspectionError):
            self.mint(_OTHER, (self.sha["a"],), ("REQ-0002-import@1",))
        # then nothing is booked
        self.assertEqual(len(self.ledger.query(event_type="work_package_dispatched")), before)

    @covers(_REQ)
    def test_a_point_with_no_commit_or_no_req_is_refused(self) -> None:
        """Criteria 1 and 7: the point reads at least one commit against at least one REQ."""
        for commits, reqs in (((), ("REQ-0001-stamp@1",)), ((self.sha["a"],), ())):
            with self.subTest(commits=commits, reqs=reqs), self.assertRaises(InspectionError):
                self.mint(_ORDER, commits, reqs)
        self.assertFalse(landed_final_recorded(self.ledger, _ORDER))


class LandedCloseTests(_LandedCase):
    @covers(_REQ)
    def test_the_close_records_exactly_the_commits_and_reqs_passed(self) -> None:
        """Criterion 2: the order closes as proceed, its event naming the landed scope."""
        # given the order's landed final point signed for two commits and two REQs
        commits = (self.sha["a"], self.sha["b"])
        reqs = (_req("REQ-0001-stamp@1"), _req("REQ-0002-import@1"))
        self.land(commits=commits, reqs=("REQ-0001-stamp@1", "REQ-0002-import@1"))
        # when it is closed as proceed on them
        event = self.close(landed_commits=commits, landed_reqs=reqs)
        # then it is closed as proceed and the close event records exactly those
        self.assertEqual(order_state(self.ledger, _ORDER), "closed")
        row = self.ledger.query(event_type="order_transitioned")[-1].extra
        self.assertEqual((row["from_state"], row["decision"]), ("opened", "proceed"))
        self.assertEqual(row["landed_commits"], list(commits))
        self.assertEqual(row["landed_reqs"], [req.model_dump(mode="json") for req in reqs])
        self.assertEqual(getattr(event, "landed_commits", None), commits)

    @covers(_REQ)
    def test_the_close_is_refused_naming_the_final_point_once_per_cause(self) -> None:
        """Criterion 3: unsigned, absent, or signed for other commits or REQs."""
        point = final_point_id(_ORDER)
        # absent: no landed final point at all
        self.assertIn(point, self.refused())
        # unsigned: recorded, not reviewed
        dispatch = self.mint(_ORDER, (self.sha["a"],), ("REQ-0001-stamp@1",))
        self.assertIn(point, self.refused())
        # signed for other commits than those named
        self.review(_ORDER, dispatch)
        self.assertIn(point, self.refused(landed_commits=(self.sha["b"],)))
        # signed for other REQs than those named
        self.assertIn(point, self.refused(landed_reqs=(_req("REQ-0002-import@1"),)))
        # signed for fewer commits than those named
        self.assertIn(point, self.refused(landed_commits=(self.sha["a"], self.sha["b"])))
        self.assertEqual(order_state(self.ledger, _ORDER), "opened")

    @covers(_REQ)
    def test_a_point_signed_with_no_landed_scope_does_not_admit_a_landed_close(self) -> None:
        """Criterion 3: a final signed by a dispatch that read no commits reads absent."""
        self.review(_ORDER, "D-0000000000000000")
        self.assertIn(final_point_id(_ORDER), self.refused())


class LandedPointHoldsFreezeTests(_LandedCase):
    def freeze(self) -> None:
        self.move("frozen", order=_ORDER, baseline=(_req("REQ-0001-stamp@1"),),
                  risk_note="r", review_receipt="v")  # fmt: skip

    def terminate(self) -> None:
        move = OrderMove(
            order=_ORDER,
            to_state="closed",
            evidence="gate 5",
            decision="terminate",
            attestor="g0",
            attestation_text="withdraw it",
        )
        record_order_transition(self.catalog, self.ledger, move)

    def assert_freeze_refused(self) -> None:
        before = len(self.ledger.query(event_type="order_transitioned"))
        with self.assertRaises(OrderLedgerError) as caught:
            self.freeze()
        self.assertIn(final_point_id(_ORDER), str(caught.exception))
        self.assertEqual(len(self.ledger.query(event_type="order_transitioned")), before)
        self.assertEqual(order_state(self.ledger, _ORDER), "opened")

    @covers(_REQ)
    def test_freeze_is_refused_and_terminate_closes_with_the_point_signed(self) -> None:
        """Criterion 4: the point signed; the freeze refused, the order opened, terminate."""
        self.land()
        self.assert_freeze_refused()
        self.terminate()
        self.assertEqual(order_state(self.ledger, _ORDER), "closed")

    @covers(_REQ)
    def test_freeze_is_refused_and_terminate_closes_with_the_point_recorded(self) -> None:
        """Criterion 4: the point recorded, not reviewed; the same."""
        self.mint(_ORDER, (self.sha["a"],), ("REQ-0001-stamp@1",))
        self.assert_freeze_refused()
        self.terminate()
        self.assertEqual(order_state(self.ledger, _ORDER), "closed")


class RefutedLandedPointTests(_LandedCase):
    @covers(_REQ)
    def test_the_stop_refuses_every_close_while_it_stands(self) -> None:
        """Criterion 5: a refuted landed final books the stop; landed and terminate refused."""
        # given a landed final point a QAI review refuted, and the deficiency stop it books
        dispatch = self.mint(_ORDER, (self.sha["a"],), ("REQ-0001-stamp@1",))
        self.review(_ORDER, dispatch, verdict="refuted")
        block = BlockRequest(
            trigger="inspector-deficiency",
            work_package=_PACKAGE,
            order=_ORDER,
            reason="The inspection of the final point is refuted.",
            next_action="buy back",
        )
        stop = inspector_stop_event(
            self.catalog, self.ledger, block, dispatch_id=dispatch, refutations={}
        )
        self.ledger.book(stop)
        # then a landed close is refused and writes nothing
        self.refused()
        # and a terminate is refused and writes nothing
        self.refused(decision="terminate", residual_risk=None, landed_commits=(),
                     landed_reqs=())  # fmt: skip
        self.assertEqual(order_state(self.ledger, _ORDER), "opened")

    @covers(_REQ)
    def test_the_stop_refuses_a_landed_close_its_signed_point_would_admit(self) -> None:
        """Criterion 5, landed half: the stop alone refuses, every landed check passing."""
        # given the order's landed final point signed for exactly the close's commit and REQ
        dispatch = self.land()
        signed = landed_final(self.ledger, _ORDER)
        assert signed is not None
        self.assertEqual((signed.commits, signed.reqs),
                         ((self.sha["a"],), (_req("REQ-0001-stamp@1"),)))  # fmt: skip
        # and an inspector-deficiency stop standing on the order
        block = BlockRequest(
            trigger="inspector-deficiency",
            work_package=_PACKAGE,
            order=_ORDER,
            reason="The inspection of the final point is refuted.",
            next_action="buy back",
        )
        self.ledger.book(
            inspector_stop_event(
                self.catalog, self.ledger, block, dispatch_id=dispatch, refutations={}
            )
        )
        # when it is closed as proceed on that commit and REQ
        refusal = self.refused()
        # then the stop refuses it, nothing is written, and the order stays opened
        self.assertIn("is blocked", refusal)  # output-contract: distinguishes the refusal's cause
        self.assertEqual(order_state(self.ledger, _ORDER), "opened")


class LandedCommitTests(_LandedCase):
    @covers(_REQ)
    def test_an_inadmissible_commit_is_refused_once_per_cause(self) -> None:
        """Criterion 6: off main, committed at or after opening, given twice, named before."""
        causes = {
            "off-main": (self.sha["side"],),
            "late": (self.sha["late"],),
            "given-twice": (self.sha["a"], self.sha["a"]),
        }
        for cause, commits in causes.items():
            with self.subTest(cause=cause):
                # given a fresh opened order, its landed final point signed for the commits
                self.reset_order()
                self.land(commits=commits)
                # when it is closed on them, then the close is refused and writes nothing
                self.refused(landed_commits=commits)

    def tag_main_off_the_branch(self) -> str:
        """Hang a tag named ``main`` on the off-main commit, and land one more on the branch.

        Returns:
            The new commit, reachable from ``refs/heads/main`` and not from the tag.

        """
        only = _commit(self.root, "branch-only.txt")
        _git(self.root, "tag", "main", self.sha["side"])
        return only

    @covers(_REQ)
    def test_a_tag_named_main_does_not_admit_an_off_branch_commit(self) -> None:
        """Terms and criterion 6: main is the branch, so a tag named main is not read."""
        # given a tag named main on a commit the main branch does not reach
        self.tag_main_off_the_branch()
        # when the order's landed close names that commit, its point signed for it
        self.land(commits=(self.sha["side"],))
        # then the close is refused and writes nothing
        self.refused(landed_commits=(self.sha["side"],))
        self.assertEqual(order_state(self.ledger, _ORDER), "opened")

    @covers(_REQ)
    def test_a_tag_named_main_does_not_refuse_a_commit_on_the_branch(self) -> None:
        """Terms and criterion 2: a commit the main branch reaches lands, whatever the tag."""
        # given a tag named main elsewhere, and a commit reachable from the branch alone
        only = self.tag_main_off_the_branch()
        # when the order's landed close names that commit, its point signed for it
        self.land(commits=(only,))
        try:
            self.close(landed_commits=(only,))
        except OrderLedgerError as refusal:
            self.fail(f"a commit on the main branch is refused: {refusal}")
        # then the order closes on it
        self.assertEqual(order_state(self.ledger, _ORDER), "closed")
        row = self.ledger.query(event_type="order_transitioned")[-1].extra
        self.assertEqual(row["landed_commits"], [only])

    def reset_order(self) -> None:
        """Void nothing: a fresh opened order per cause, so each refusal reads alone."""
        self.tearDown()
        self.doCleanups()
        self.setUp()

    @covers(_REQ)
    def test_a_commit_another_orders_landed_close_named_is_refused(self) -> None:
        """Criterion 6: each landed commit closes one order."""
        self.land(order=_OTHER, reqs=("REQ-0002-import@1",))
        self.close(_OTHER, landed_reqs=(_req("REQ-0002-import@1"),))
        self.land()
        self.assertIn(self.sha["a"], self.refused())

    @covers(_REQ)
    def test_the_committer_time_not_the_author_time_is_read(self) -> None:
        """Terms: "committed" is the committer time; the author time is not read."""
        # given a commit authored before the opening and committed after it
        late = _commit(self.root, "rebased.txt", _LATE, author=_OLD)
        # when the order's landed close names it, its point signed for it
        self.land(commits=(late,))
        # then the close is refused and writes nothing
        self.assertIn(late, self.refused(landed_commits=(late,)))
        self.assertEqual(order_state(self.ledger, _ORDER), "opened")

    @covers(_REQ)
    def test_a_commit_authored_after_but_committed_before_the_opening_is_admitted(self) -> None:
        """Terms, the mirror: the committer time before the opening admits the commit."""
        # given a commit committed before the opening and authored after it
        early = _commit(self.root, "early.txt", _OLD, author=_LATE)
        # when the order's landed close names it, its point signed for it
        self.land(commits=(early,))
        try:
            self.close(landed_commits=(early,))
        except OrderLedgerError as refusal:
            self.fail(f"a commit committed before the opening is refused: {refusal}")
        # then the order closes on it
        self.assertEqual(order_state(self.ledger, _ORDER), "closed")
        row = self.ledger.query(event_type="order_transitioned")[-1].extra
        self.assertEqual(row["landed_commits"], [early])

    @covers(_REQ)
    def test_a_commit_committed_at_the_opening_instant_is_refused(self) -> None:
        """Criterion 6: "before" is strict, so the opening instant itself is not before."""
        # given the order opened on a whole second, and a commit committed at that instant
        opened = self.open_on_a_whole_second()
        at = _commit(self.root, "at.txt", opened)
        # when the order's landed close names it, its point signed for it
        self.land(commits=(at,))
        # then the close is refused and writes nothing
        self.assertIn(at, self.refused(landed_commits=(at,)))
        self.assertEqual(order_state(self.ledger, _ORDER), "opened")

    def open_on_a_whole_second(self) -> str:
        """Rewrite the order's opening row onto a whole second, which git can commit at.

        Returns:
            The opening instant, in ISO 8601.

        """
        scratch = Ledger(Path(self._dir.name) / "whole-second.jsonl")
        opened = ""
        for row in self.ledger.read_all():
            copied = row
            if not opened and row.event == "order_transitioned" and row.id == _ORDER:
                opened = datetime.fromisoformat(str(row.ts)).replace(microsecond=0).isoformat()
                copied = row.model_copy(update={"ts": opened})
            scratch.append(copied)
        self.ledger = scratch
        return opened


class LandedReqTests(_LandedCase):
    def assert_req_refused(self, req: str) -> None:
        self.land(reqs=(req,))
        self.refused(landed_reqs=(_req(req),))

    @covers(_REQ)
    def test_no_req_is_refused(self) -> None:
        """Criterion 7: --landed with no --req, refused for that cause before any REQ is read."""
        # given the order's landed final point signed for an admissible commit
        self.land()
        # when it is closed on that commit naming no REQ
        refusal = self.refused(landed_reqs=())
        # then the refusal is the empty-REQ refusal, not the final point's
        self.assertIn(
            "names at least one repair REQ", refusal
        )  # output-contract: distinguishes the refusal's cause
        self.assertNotIn(final_point_id(_ORDER), refusal)

    @covers(_REQ)
    def test_a_req_held_on_another_package_is_refused(self) -> None:
        """Criterion 7: held_on another package."""
        self.assert_req_refused("REQ-0003-other@1")

    @covers(_REQ)
    def test_a_req_not_at_its_current_revision_is_refused(self) -> None:
        """Criterion 7: not at its current revision."""
        self.assert_req_refused("REQ-0001-stamp@2")

    @covers(_REQ)
    def test_a_superseded_req_is_refused(self) -> None:
        """Criterion 7: superseded."""
        self.assert_req_refused("REQ-0004-old@1")

    @covers(_REQ)
    def test_a_req_the_package_holds_is_refused(self) -> None:
        """Criterion 7: the package already holds it, through another order's proceed."""
        self.move("frozen", order=_OTHER, baseline=(_req("REQ-0002-import@1"),),
                  risk_note="r", review_receipt="v")  # fmt: skip
        self.move("commenced", order=_OTHER, no_isolation="none")
        self.move("accepted", order=_OTHER, acceptance_ready=True)
        self.move("closed", order=_OTHER, decision="proceed", attestor="g0",
                  attestation_text="holds", residual_risk="none")  # fmt: skip
        self.assert_req_refused("REQ-0002-import@1")

    @covers(_REQ)
    def test_a_req_in_another_orders_live_frozen_baseline_is_refused(self) -> None:
        """Criterion 7: another order's live frozen baseline names it."""
        self.move("frozen", order=_OTHER, baseline=(_req("REQ-0002-import@1"),),
                  risk_note="r", review_receipt="v")  # fmt: skip
        self.assert_req_refused("REQ-0002-import@1")


class LandedDecisionAndStateTests(_LandedCase):
    @covers(_REQ)
    def test_a_decision_other_than_proceed_is_refused(self) -> None:
        """Criterion 8: --landed with redirect, pause or terminate."""
        self.land()
        for decision, field in (
            ("redirect", {"superseded_by": _OTHER}),
            ("pause", {"revisit_condition": "later"}),
            ("terminate", {}),
        ):
            with self.subTest(decision=decision):
                self.refused(decision=decision, residual_risk=None, **field)

    def walk_other_to(self, state: str) -> None:
        """Move the other order from opened to *state* through the governed moves."""
        self.move("frozen", order=_OTHER, baseline=(_req("REQ-0002-import@1"),),
                  risk_note="r", review_receipt="v")  # fmt: skip
        if state in {"commenced", "accepted"}:
            self.move("commenced", order=_OTHER, no_isolation="none")
        if state == "accepted":
            self.move("accepted", order=_OTHER, acceptance_ready=True)

    def mint_while_opened(self) -> LedgerEvent:
        """Mint the other order's landed final point on a copy of the ledger while it is opened.

        The verbs refuse minting one on a frozen order, so the point is minted here, for
        exactly the admissible commit and REQ the close names, and booked after the moves.

        Returns:
            The dispatch row that records the point.

        """
        scratch = Ledger(Path(self._dir.name) / "opened-copy.jsonl")
        for row in self.ledger.read_all():
            scratch.append(row)
        self.assertEqual(order_state(scratch, _OTHER), "opened")
        request = InspectRequest(
            work_package=_PACKAGE,
            order=_OTHER,
            point=final_point_id(_OTHER),
            model="m",
            root=self.root.as_posix(),
            landed_commits=(self.sha["a"],),
            landed_reqs=(_req("REQ-0001-stamp@1"),),
        )
        record_inspection_dispatch(self.catalog, scratch, request, input_digest=lambda: "inspected")
        return scratch.query(event_type="work_package_dispatched")[-1]

    @covers(_REQ)
    def test_landed_on_an_accepted_frozen_or_commenced_order_is_refused(self) -> None:
        """Criterion 8 and review note: landed proceeds from opened only."""
        for state in ("frozen", "commenced", "accepted"):
            with self.subTest(state=state):
                # given the other order at that state, its landed final point signed for
                # exactly the admissible commit and REQ the close names
                self.reset_order()
                dispatch = self.mint_while_opened()
                self.walk_other_to(state)
                self.ledger.append(dispatch)
                self.review(_OTHER, str(dispatch.extra["dispatch_id"]))
                signed = landed_final(self.ledger, _OTHER)
                assert signed is not None
                self.assertEqual((signed.commits, signed.reqs),
                                 ((self.sha["a"],), (_req("REQ-0001-stamp@1"),)))  # fmt: skip
                # when it is closed as proceed on them, then the close is refused for its
                # state alone, nothing is written, and the order stays where it was
                refusal = self.refused(_OTHER)
                self.assertEqual(order_state(self.ledger, _OTHER), state)
                # the lifecycle already refuses a close from frozen or commenced; from accepted only
                # the landed close's own state check refuses
                if state == "accepted":
                    self.assertIn("proceeds from opened only", refusal)

    def reset_order(self) -> None:
        """A fresh ledger and repository per state, so each refusal reads alone."""
        self.tearDown()
        self.doCleanups()
        self.setUp()


class OldPathsUnchangedTests(_LandedCase):
    @covers(_REQ)
    def test_proceed_without_landed_is_refused_and_terminate_closes_as_before(self) -> None:
        """Criterion 9: the ruling refuses the first; the second owes no final point."""
        text = self.refused(landed_commits=(), landed_reqs=())
        self.assertIn("a frozen order closes once it is accepted", text)
        move = OrderMove(
            order=_ORDER,
            to_state="closed",
            evidence="gate 5",
            decision="terminate",
            attestor="g0",
            attestation_text="withdraw it",
        )
        record_order_transition(self.catalog, self.ledger, move)
        self.assertEqual(order_state(self.ledger, _ORDER), "closed")


class _CreditCase(_LandedCase):
    """A third opened order, so one package holds a landed, a proceed and a terminate close."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.catalog = self.catalog.model_copy(
            update={"orders": (*self.catalog.orders, _order(_THIRD))}
        )
        self.move("opened", order=_THIRD, operator_text="open it")

    def landed_close(self, *reqs: str) -> None:
        self.land(reqs=reqs)
        self.close(landed_reqs=tuple(map(_req, reqs)))

    def frozen_close(self, order: str, req: str, decision: str) -> None:
        """Freeze the order on one REQ, walk it to accepted, and close it on the decision."""
        self.move("frozen", order=order, baseline=(_req(req),), risk_note="r",
                  review_receipt="v")  # fmt: skip
        self.move("commenced", order=order, no_isolation="none")
        self.move("accepted", order=order, acceptance_ready=True)
        risk = {"residual_risk": "none"} if decision == "proceed" else {}
        self.move("closed", order=order, decision=decision, attestor="g0",
                  attestation_text="gate 5", **risk)  # fmt: skip


class LandedCloseCreditTests(_CreditCase):
    @covers(_CREDIT)
    def test_a_landed_closes_reqs_are_in_the_packages_held_set(self) -> None:
        """Criterion 1: each REQ@revision a landed close named holds in its package."""
        # given an order closed as proceed on landed commits naming two REQ@revisions
        self.landed_close("REQ-0001-stamp@1", "REQ-0002-import@1")
        # when the package's held set is read
        held = package_held_reqs(self.ledger, _PACKAGE)
        # then each of those REQ@revisions is in it
        self.assertIn("REQ-0001-stamp@1", held)
        self.assertIn("REQ-0002-import@1", held)

    @covers(_CREDIT)
    def test_landed_and_proceed_hold_and_terminate_holds_none(self) -> None:
        """Criterion 2: landed REQs with the proceed's baseline; the terminate adds none."""
        # given a landed close, a frozen order closed as proceed, one closed as terminate
        self.landed_close("REQ-0001-stamp@1")
        self.frozen_close(_OTHER, "REQ-0002-import@1", "proceed")
        self.frozen_close(_THIRD, "REQ-0005-new@1", "terminate")
        # when the package's held set is read
        held = package_held_reqs(self.ledger, _PACKAGE)
        # then it is exactly the landed REQ and the proceed's baseline
        self.assertEqual(set(held), {"REQ-0001-stamp@1", "REQ-0002-import@1"})
        self.assertEqual(len(held), 2)

    @covers(_CREDIT)
    def test_with_no_landed_close_the_held_set_is_the_proceed_baselines(self) -> None:
        """Criterion 3: no landed close, so the held set is as today."""
        # given no landed close: a proceed, a terminate, and an opened order terminated
        self.frozen_close(_OTHER, "REQ-0002-import@1", "proceed")
        self.frozen_close(_THIRD, "REQ-0005-new@1", "terminate")
        terminate = OrderMove(
            order=_ORDER,
            to_state="closed",
            evidence="gate 5",
            decision="terminate",
            attestor="g0",
            attestation_text="stop",
        )
        record_order_transition(self.catalog, self.ledger, terminate)
        # when the package's held set is read
        held = package_held_reqs(self.ledger, _PACKAGE)
        # then it is exactly the proceed-closed frozen order's baseline
        self.assertEqual(held, ("REQ-0002-import@1",))

    @covers(_CREDIT)
    def test_the_landed_order_holds_the_reqs_its_close_named(self) -> None:
        """Statement: the order's own holds read the landed close as the package's do."""
        # given an order closed as proceed on landed commits naming one REQ@revision
        self.landed_close("REQ-0001-stamp@1")
        # when the order's holds are read
        holds = order_holds(self.ledger, _ORDER)
        # then it holds that REQ at that revision
        self.assertEqual(holds, {"REQ-0001-stamp": 1})


class LandedHeldFreezeTests(_CreditCase):
    @covers(_CREDIT)
    def test_a_freeze_on_a_req_a_landed_close_holds_is_refused(self) -> None:
        """Criterion 4: refused as a freeze on a held REQ is today, and nothing is written."""
        # given a landed close holding REQ-0001-stamp@1 in the package
        self.landed_close("REQ-0001-stamp@1")
        before = self.path.read_bytes()
        # when a later order freezes on that REQ@revision
        with self.assertRaises(OrderLedgerError) as caught:
            self.move("frozen", order=_OTHER, baseline=(_req("REQ-0001-stamp@1"),),
                      risk_note="r", review_receipt="v")  # fmt: skip
        # then the held-REQ refusal is raised and the ledger is byte-for-byte unchanged
        text = " ".join(str(caught.exception).split())
        self.assertIn("REQ-0001-stamp at revision 1 is held", text)
        self.assertIn("at that revision", text)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(order_state(self.ledger, _OTHER), "opened")


class LandedCloseCliTests(unittest.TestCase):
    """`gz wp order close --landed --req` through the CLI, git read in the project's root."""

    @override
    def setUp(self) -> None:
        self.runner = CliRunner()
        self.enterContext(self.runner.isolated_filesystem())
        _quick_init()
        _seed_catalog()
        req = _repair_req("REQ-0001-stamp", _PACKAGE).model_dump(mode="json", exclude_none=True)
        store = Path("data") / "catalog" / "reqs.json"
        store.write_text(json.dumps({"_doc": "Fixture.", "reqs": [req]}), encoding="utf-8")
        RepairReq.model_validate(req)
        seat_starts(Path.cwd())
        self.sha = _repo(Path.cwd())
        for args in (
            ["wp", "initiate", _PACKAGE, "--operator-text", "open it"],
            ["wp", "order", "new", _PACKAGE, "--slug", "import", "--purpose", "P.",
             "--operator-text", "open it"],
        ):  # fmt: skip
            result = self.runner.invoke(main, args)
            self.assertEqual(result.exit_code, 0, result.output)

    def close(self, *extra: str) -> tuple[int, str]:
        result = self.runner.invoke(
            main,
            ["wp", "order", "close", _ORDER, "--decision", "proceed", "--attestor", "g0",
             "--attestation-text", "the landed work holds", "--residual-risk", "none",
             "--evidence", "gate 5", *extra],
        )  # fmt: skip
        return result.exit_code, " ".join(result.output.split())

    @covers(_REQ)
    def test_the_verb_closes_on_the_signed_point_and_books_the_landed_scope(self) -> None:
        """Criteria 2 and 3 through the verb: refused before the point, closed after."""
        flags = ("--landed", self.sha["a"], "--req", "REQ-0001-stamp@1")
        code, output = self.close(*flags)
        self.assertEqual(code, 3, output)
        self.assertIn(final_point_id(_ORDER), output)
        ledger = Ledger(Path(".gzkit") / "ledger.jsonl")
        request = InspectRequest(
            work_package=_PACKAGE, order=_ORDER, point=final_point_id(_ORDER), model="m",
            root=Path.cwd().as_posix(), landed_commits=(self.sha["a"],),
            landed_reqs=(_req("REQ-0001-stamp@1"),),
        )  # fmt: skip
        minted = record_inspection_dispatch(
            load_catalog(Path.cwd()), ledger, request, input_digest=lambda: "inspected"
        )
        ledger.append(
            acceptance_recorded_event(
                _ORDER, "review", inspection_receipt(), check_tier="inspection",
                dispatch_id=str(minted.event.dispatch_id), point=final_point_id(_ORDER),
            )
        )  # fmt: skip
        code, output = self.close(*flags)
        self.assertEqual((code, output), (0, f"{_ORDER}: opened -> closed"))
        row = ledger.query(event_type="order_transitioned")[-1].extra
        self.assertEqual(row["landed_commits"], [self.sha["a"]])
        self.assertEqual(row["landed_reqs"], [{"req": "REQ-0001-stamp", "revision": 1}])


class _Race:
    """Two writers past their checks before either writes, the first writing first (Codex round 2).

    Each writer runs on its own thread with its own ``Ledger`` over the one file, as two
    processes would. The pause sits after ``_check_move``, the last of the transition's
    checks, wherever the transition runs them: the first writer, past its checks, waits
    for the second to pass its own; the second, past its checks, waits for the first to
    have written. Unserialized, both pass and both write. Serialized, the second cannot
    check until the first has written, so it reads the first's row and is refused.
    """

    def __init__(self) -> None:
        self.first_checked = threading.Event()
        self.second_checked = threading.Event()
        self.first_done = threading.Event()
        self.refused: dict[str, OrderLedgerError] = {}

    def paused(self, original: Callable[..., None]) -> Callable[..., None]:
        def after_checks(*args: object, **kwargs: object) -> None:
            original(*args, **kwargs)
            if threading.current_thread().name == "first":
                self.first_checked.set()
                self.second_checked.wait(_RACE_WINDOW_SECONDS)
            elif threading.current_thread().name == "second":
                self.second_checked.set()
                self.first_done.wait(_RACE_WINDOW_SECONDS)

        return after_checks

    def run(self, first: Callable[[], object], second: Callable[[], object]) -> None:
        def writer(name: str, act: Callable[[], object]) -> None:
            try:
                act()
            except OrderLedgerError as refusal:
                self.refused[name] = refusal
            finally:
                if name == "first":
                    self.first_done.set()

        paused = self.paused(order_ledger._check_move)
        with mock.patch.object(order_ledger, "_check_move", paused):
            threads = {
                name: threading.Thread(target=writer, args=(name, act), name=name)
                for name, act in (("first", first), ("second", second))
            }
            threads["first"].start()
            self.first_checked.wait(10)
            threads["second"].start()
            for thread in threads.values():
                thread.join(10)


class ConcurrentLandedTransitionTests(_CreditCase):
    """A transition's checks and its write are one act under the ledger's write lock."""

    def race(self, first: OrderMove, second: OrderMove) -> tuple[_Race, list[str]]:
        """Race *first* and *second*, each on its own ``Ledger`` over the one file.

        Returns:
            The race, and the lines the two writers appended.

        """
        before = self.path.read_text(encoding="utf-8").splitlines()
        race = _Race()

        def book(move: OrderMove) -> Callable[[], object]:
            return lambda: record_order_transition(
                self.catalog, Ledger(self.path), move, commits=GitCommitReader(self.root)
            )

        race.run(book(first), book(second))
        after = self.path.read_text(encoding="utf-8").splitlines()
        self.assertEqual(after[: len(before)], before)
        return race, after[len(before) :]

    @covers(_REQ)
    def test_two_landed_closes_racing_on_one_commit_book_one(self) -> None:
        """Criterion 6 under concurrency: each landed commit closes one order.

        Given two opened orders whose signed final points read the same commit against
        distinct admissible REQs, when both closes pass their checks before either writes,
        then exactly one close is booked and the other is refused naming the commit.
        """
        # given two signed landed final points on one commit, distinct REQs
        self.land(_ORDER, reqs=("REQ-0001-stamp@1",))
        self.land(_OTHER, reqs=("REQ-0002-import@1",))
        # when both closes race to the write past their checks
        race, written = self.race(
            self.close_move(_ORDER),
            self.close_move(_OTHER, landed_reqs=(_req("REQ-0002-import@1"),)),
        )
        # then the first is booked, the second refused with the reused-commit refusal
        self.assertEqual([json.loads(line)["id"] for line in written], [_ORDER])
        self.assertNotIn("first", race.refused)
        self.assertIn(self.sha["a"], " ".join(str(race.refused["second"]).split()))
        self.assertEqual(order_state(Ledger(self.path), _ORDER), "closed")
        self.assertEqual(order_state(Ledger(self.path), _OTHER), "opened")

    @covers(_CREDIT)
    def test_a_freeze_racing_a_landed_close_on_its_req_is_refused(self) -> None:
        """Criterion 4 under concurrency: a freeze on a REQ a landed close holds is refused.

        Given a signed landed final point on REQ-0001-stamp@1, when its close and another
        order's freeze on that REQ@revision both pass their checks before either writes,
        then only the close is booked and the freeze is refused as a freeze on a held REQ.
        """
        # given a signed landed final point naming REQ-0001-stamp@1
        self.land(_ORDER, reqs=("REQ-0001-stamp@1",))
        freeze = OrderMove.model_validate(
            {
                "order": _OTHER,
                "to_state": "frozen",
                "evidence": "evt-1",
                "baseline": (_req("REQ-0001-stamp@1"),),
                "risk_note": "r",
                "review_receipt": "v",
            }
        )
        # when the landed close and the freeze race to the write past their checks
        race, written = self.race(self.close_move(_ORDER), freeze)
        # then the close alone is booked and the freeze is refused on the held REQ
        self.assertEqual([json.loads(line)["id"] for line in written], [_ORDER])
        self.assertNotIn("first", race.refused)
        refusal = " ".join(str(race.refused["second"]).split())
        self.assertIn("REQ-0001-stamp at revision 1 is held", refusal)
        self.assertIn("REQ-0001-stamp@1", package_held_reqs(Ledger(self.path), _PACKAGE))
        self.assertEqual(order_state(Ledger(self.path), _OTHER), "opened")


if __name__ == "__main__":
    unittest.main()
