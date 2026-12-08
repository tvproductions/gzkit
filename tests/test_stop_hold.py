"""The hold's reach: RP-12 O5 task 2.

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: a stop holds what its
trigger reaches (ruling 11). An unclear procedure, rework inside scope and the like
hold the order they arose on; a tag discrepancy and a surveillance hold also hold the
surface, across every order that touches it; a change of scope holds the package,
which holds the scope. A surface stop holds every live order with a tag issued on the
surface and, for a `path:` surface, every live order whose package's sealed footprint
covers the path; a control surface reaches by its tags alone (ruling 210). A change
of scope booked on its order holds the package through its reach (ruling 209), and a
repair package's run is its orders' (ruling 44). An order's own stop is still lifted
by the unblock on that order alone (ruling 59). Dispatch, the lifecycle moves, the
tag verbs, the entries and both fence arms read one holding record (ruling 12).
"""

import json
import unittest
from itertools import starmap
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override

from gzkit.events import (
    BaselinedReq,
    OrderTransitionedEvent,
    TagHungEvent,
    TagIssuedEvent,
    WorkPackageBlockedEvent,
)
from gzkit.ledger import Ledger, ledger_row
from gzkit.models.catalog import Catalog, Criterion, Order, RepairReq, WorkPackage
from gzkit.mx.entries import EntryBook, EntryError, record_entry_book
from gzkit.mx.tag_out import LINE_ITEM
from gzkit.order_ledger import (
    OrderLedgerError,
    OrderMove,
    holds_paused_carry,
    record_order_transition,
)
from gzkit.work_package_fence import fenced_packages, work_package_write_message
from gzkit.work_package_ledger import (
    TransitionRequest,
    WorkPackageLedgerError,
    block_refusal,
    holds,
    is_held,
    record_work_package_transition,
    standing_stop,
)
from gzkit.work_package_run import (
    BlockRequest,
    DispatchRequest,
    UnblockRequest,
    record_work_package_block,
    record_work_package_dispatch,
    record_work_package_unblock,
)
from tests.test_stop_record import clear_stop

if TYPE_CHECKING:
    from collections.abc import Callable

_STAMP = "RP-0001-stamp"
_OTHER = "RP-0003-other"
_APART = "RP-0004-apart"
_IMPORT = "RO-0001-import"
_SIBLING = "RO-0002-sibling"
_ACROSS = "RO-0003-other"
_DISTANT = "RO-0004-apart"
#: Each order, its package, its REQ and the package's footprint, which its freeze seals.
_ORDERS = (
    (_IMPORT, _STAMP, "REQ-0001-stamp", ("src/stamp.py",)),
    (_SIBLING, _STAMP, "REQ-0002-import", ("src/stamp.py",)),
    (_ACROSS, _OTHER, "REQ-0003-other", ("src/",)),
    (_DISTANT, _APART, "REQ-0004-resume", ("docs/apart.md",)),
)
_PATH = "path:src/stamp.py"
_HOOK = "hook:stamp-hook"
_SESSION = "mx-session-1"


def _package(wp_id: str, modules: tuple[str, ...]) -> WorkPackage:
    return WorkPackage(
        id=wp_id,
        kind="repair",
        outcome=None,
        issues=(1301,),
        lane="lite",
        aliases=(),
        modules=modules,
        initial_conditions="NA",
        procedure="NA",
        test_and_inspection="NA",
        system_restoration="NA",
        oqe=(),
        alterations=(),
        departures=(),
    )


def _req(req_id: str, work_package: str) -> RepairReq:
    return RepairReq(
        id=req_id,
        specialization="repair",
        held_on=work_package,
        problem_report=1301,
        statement="The stamp generator imports again.",
        criteria=(Criterion(state_or_input="an import", required_outcome="ok", evidence="t"),),
        kind="BEHAVIOR",
        revision=1,
    )


def _catalog(footprints: dict[str, tuple[str, ...]] | None = None) -> Catalog:
    packages = {wp: modules for _, wp, _, modules in _ORDERS} | (footprints or {})
    return Catalog(
        families=(),
        outcomes=(),
        reqs=tuple(_req(req, wp) for _, wp, req, _ in _ORDERS),
        work_packages=tuple(starmap(_package, packages.items())),
        orders=tuple(
            Order(id=order, work_package=wp, aliases=(), purpose="Fix.", procedure="NA")
            for order, wp, _, _ in _ORDERS
        ),
    )


def _rows(path: Path) -> list[dict[str, object]]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


class _HoldCase(unittest.TestCase):
    """Three repair packages initiated, every order commenced with no isolation.

    `RP-0001-stamp` seals `src/stamp.py` and holds two orders, `RP-0003-other` seals all of
    `src/`, and `RP-0004-apart` seals a document alone.
    """

    @override
    def setUp(self) -> None:
        self.seat_packages(_catalog())

    def seat_packages(self, catalog: Catalog) -> None:
        """Initiate the packages and walk every order to commenced, in a fresh project."""
        self._dir = TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.root = Path(self._dir.name)
        (self.root / ".gzkit.json").write_text(
            '{"paths": {"ledger": "ledger.jsonl"}}', encoding="utf-8"
        )
        self.path = self.root / "ledger.jsonl"
        self.ledger = Ledger(self.path)
        self.catalog = catalog
        for wp in (_STAMP, _OTHER, _APART):
            record_work_package_transition(
                self.catalog,
                self.ledger,
                TransitionRequest(
                    work_package=wp, to_state="initiated", evidence="e", operator_text="go"
                ),
            )
        for order, _, req, _ in _ORDERS:
            self.walk(order, req)

    def walk(self, order: str, req: str) -> None:
        for to_state, fields in (
            ("opened", {"operator_text": "open it"}),
            (
                "frozen",
                {
                    "baseline": (BaselinedReq(req=req, revision=1),),
                    "risk_note": "The import touches the hook.",
                    "review_receipt": "review-01",
                },
            ),
            ("commenced", {"no_isolation": "The fix isolates no surface."}),
        ):
            move = OrderMove.model_validate(
                {"order": order, "to_state": to_state, "evidence": "evt-1", **fields}
            )
            record_order_transition(self.catalog, self.ledger, move)

    def seat_tag(
        self, tag_id: str, order: str, surface: str, name: str | None = None
    ) -> TagIssuedEvent:
        """Seat an issued tag by hand: the reach reads the issue.

        An issue's own refusals are `tests/test_tag_out.py`'s.

        Returns:
            The issue seated.

        """
        kind, _, written = surface.partition(":")
        work_package = next(wp for o, wp, _, _ in _ORDERS if o == order)
        event = TagIssuedEvent.model_validate(
            {
                "event": "tag_issued",
                "id": tag_id,
                "tag_id": tag_id,
                "order": order,
                "work_package": work_package,
                "tag_class": "Danger",
                "surface": surface,
                "surface_kind": kind,
                "surface_name": name or written,
                "position": "off",
                "hazard": "The stamp writes a broken import.",
                "removal_procedure": "Restore the import and rerun the stamp test.",
                "source": "order-work",
                "check_level": "C",
                "mx_session_id": _SESSION,
            }
        )
        self.ledger.append(ledger_row(event))
        return event

    def seat_move(self, order: str, to_state: str, **fields: object) -> None:
        """Seat an order's move by hand, for a state its own tests walk to (ruling 187)."""
        work_package = next(wp for o, wp, _, _ in _ORDERS if o == order)
        row = {
            "event": "order_transitioned",
            "id": order,
            "order": order,
            "work_package": work_package,
            "to_state": to_state,
            "evidence": "evt-3",
            **fields,
        }
        self.ledger.append(ledger_row(OrderTransitionedEvent.model_validate(row)))

    def pause_with_a_carried_tag(self, order: str) -> None:
        """Gate 5 pauses the order while a tag its acceptance carried still hangs (187)."""
        issue = self.seat_tag("TAG-0009-carry", order, "path:docs/carry.md")
        hang = {
            **{field: getattr(issue, field) for field in LINE_ITEM},
            "event": "tag_hung",
            "id": issue.tag_id,
            "tag_id": issue.tag_id,
            "dispatch_id": "D-00000000000000aa",
            "issued_by_session": _SESSION,
            "mx_session_id": _SESSION,
        }
        self.ledger.append(ledger_row(TagHungEvent.model_validate(hang)))
        carried = [{"tag_id": issue.tag_id, "discrepancy_id": "DSC-0001-carry"}]
        self.seat_move(order, "accepted", acceptance_ready=True, carried=carried)
        self.seat_move(order, "closed", decision="pause", attestor="g0")

    def stop(
        self, trigger: str, order: str = _IMPORT, work_package: str = _STAMP, **fields: object
    ) -> WorkPackageBlockedEvent:
        request = BlockRequest.model_validate(
            {
                "work_package": work_package,
                "order": order,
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
            by_tag_clear=trigger == "tag-discrepancy",
        )

    def discrepancy(self, surface: str) -> WorkPackageBlockedEvent:
        """The tag clear's out-of-position stop on `RO-0001-import`'s tag (ruling 137)."""
        return self.stop("tag-discrepancy", surface=surface)

    def dispatch(self, order: str) -> str:
        work_package, req = next((wp, r) for o, wp, r, _ in _ORDERS if o == order)
        request = DispatchRequest(
            work_package=work_package,
            role="Implementer",
            model="opus",
            req=req,
            root=self.root.resolve().as_posix(),
            order=order,
        )
        return str(record_work_package_dispatch(self.catalog, self.ledger, request).dispatch_id)

    def unblock(self, order: str = _IMPORT, work_package: str = _STAMP) -> None:
        """Clear the stop standing on the run with the answers its trigger takes (ruling 13)."""
        if standing_stop(self.ledger, work_package, order) is None:
            request = UnblockRequest(
                work_package=work_package, order=order, operator_text="go on", attestor="g0"
            )
            record_work_package_unblock(self.catalog, self.ledger, request)
            return
        clear_stop(self.catalog, self.ledger, work_package, order)

    def refused(self, error: type[Exception], act: Callable[[], object]) -> str:
        before = _rows(self.path)
        with self.assertRaises(error) as caught:
            act()
        self.assertEqual(_rows(self.path), before, "a refusal writes nothing")
        return str(caught.exception)

    def held(self) -> dict[str, bool]:
        return {order: is_held(self.ledger, wp, order) for order, wp, _, _ in _ORDERS}


class PathSurfaceReach(_HoldCase):
    """Ruling 210: a `path:` surface stop holds every order with a tag issued on it and
    every order whose package's sealed footprint covers the path."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.seat_tag("TAG-0001-stamp", _IMPORT, _PATH)
        self.discrepancy(_PATH)

    def test_it_holds_every_order_whose_footprint_covers_the_path(self) -> None:
        # ORD-02 shares the stamp package's seal, ORD-03's package seals all of src/,
        # and ORD-04's package seals a document the path is not.
        self.assertEqual(
            self.held(), {_IMPORT: True, _SIBLING: True, _ACROSS: True, _DISTANT: False}
        )

    def test_a_surface_stop_holds_orders_and_not_a_packages_own_run(self) -> None:
        # Ruling 210 names orders; the package itself moves on a scope change alone.
        self.assertFalse(is_held(self.ledger, _STAMP))
        self.assertIsNone(block_refusal(self.ledger, _STAMP))

    def test_a_held_order_in_another_package_takes_no_dispatch(self) -> None:
        refusal = self.refused(WorkPackageLedgerError, lambda: self.dispatch(_ACROSS))
        self.assertIn(f"Order {_ACROSS} is held by the tag-discrepancy stop on order", refusal)
        self.assertIn(f"{_PATH} across every order that touches it", refusal)
        # The unblock that lifts it is the stop's own run's, never the held order's.
        self.assertIn(f"`uv run gz wp unblock {_STAMP} --order {_IMPORT} ", refusal)

    def test_a_held_order_does_not_move(self) -> None:
        move = OrderMove.model_validate(
            {"order": _SIBLING, "to_state": "accepted", "evidence": "evt-2"}
        )
        refusal = self.refused(
            OrderLedgerError, lambda: record_order_transition(self.catalog, self.ledger, move)
        )
        self.assertIn(f"Order {_SIBLING} is held by the tag-discrepancy stop", refusal)

    def test_a_held_order_books_no_entry(self) -> None:
        self.unblock()
        dispatch = self.dispatch(_SIBLING)
        self.discrepancy(_PATH)
        book = EntryBook(
            slug="stamp-import",
            dispatch=dispatch,
            description="The stamp imports again.",
            before="fails",
            after="passes",
            witness="uv run -m unittest tests.test_stamp",
        )
        refusal = self.refused(
            EntryError,
            lambda: record_entry_book(
                self.ledger, book, stamped_id=dispatch, mx_session_id=_SESSION
            ),
        )
        self.assertIn(f"Order {_SIBLING} is held by", refusal)

    def test_every_held_commenced_order_holds_the_fence(self) -> None:
        fenced = {
            (fence.order, fence.reason)
            for fence in fenced_packages(self.root)
            if fence.order is not None
        }
        self.assertEqual(
            fenced, {(_IMPORT, "blocked"), (_SIBLING, "blocked"), (_ACROSS, "blocked")}
        )

    def test_the_unblock_on_the_stops_own_order_lifts_every_hold(self) -> None:
        self.unblock()
        self.assertEqual(set(self.held().values()), {False})
        self.assertTrue(self.dispatch(_ACROSS).startswith("D-"))

    def test_a_held_order_has_no_stop_of_its_own_to_unblock(self) -> None:
        # Ruling 59: an unblock lifts the stop standing on its own run.
        refusal = self.refused(
            WorkPackageLedgerError, lambda: self.unblock(_ACROSS, work_package=_OTHER)
        )
        self.assertIn(f"Order {_ACROSS} is not blocked", refusal)
        self.assertTrue(is_held(self.ledger, _OTHER, _ACROSS))

    def test_the_holds_name_the_held_orders_own_stop_first(self) -> None:
        self.stop("rework", order=_ACROSS, work_package=_OTHER)
        held = holds(self.ledger, _OTHER, _ACROSS)
        self.assertEqual(
            [(hold.order, hold.trigger) for hold in held],
            [(_ACROSS, "rework"), (_IMPORT, "tag-discrepancy")],
        )


class DirectorySurfaceReach(_HoldCase):
    """Ruling 231: a `path:` surface holds every live order whose footprint covers the
    path or holds an entry at or under it, so a directory reaches the files inside it."""

    def stop_on(self, surface: str) -> None:
        self.seat_tag("TAG-0001-dir", _IMPORT, surface)
        self.discrepancy(surface)

    def test_a_directory_surface_holds_the_orders_working_inside_it(self) -> None:
        # given a stop on `src`, a directory: ORD-02's seal is a file inside it, ORD-03's
        # covers it, and ORD-04's is a document outside it
        self.stop_on("path:src")
        # when / then
        self.assertEqual(
            self.held(), {_IMPORT: True, _SIBLING: True, _ACROSS: True, _DISTANT: False}
        )

    def test_a_directory_surface_reaches_a_document_inside_it_alone(self) -> None:
        # given a stop on `docs/`, written with its trailing slash: only ORD-04's seal is inside
        self.stop_on("path:docs/")
        # when / then the stop's own order is held, and of the others ORD-04 alone
        self.assertEqual(
            self.held(), {_IMPORT: True, _SIBLING: False, _ACROSS: False, _DISTANT: True}
        )

    def test_a_directory_surface_reaches_a_glob_whose_literal_prefix_meets_it(self) -> None:
        # given a stop on `src/gzkit/sub` and RP-0003-other's footprint one glob or path
        # entry each time; a glob's literal prefix runs to its first wildcard segment
        for entry, reached in (
            ("src/**/*.py", True),  # prefix `src`, above the surface
            ("**/*.py", True),  # no literal prefix: above every surface
            ("src/gzkit/sub/*.py", True),  # prefix at the surface
            ("src/gzkit/sub/deep/**/*.py", True),  # prefix below it
            ("./src/gzkit/sub/a.py", True),  # a leading `./` is the same path
            ("docs/**/*.md", False),  # prefix beside it
            ("src/gzkit/subway/*.py", False),  # a name prefix, not a directory
            ("src/gzkit/sub*/*.py", True),  # wildcard in a segment: prefix `src/gzkit`
        ):
            with self.subTest(entry):
                self.seat_packages(_catalog({_OTHER: (entry,)}))
                # when
                self.stop_on("path:src/gzkit/sub")
                # then
                self.assertEqual(self.held()[_ACROSS], reached)

    def test_a_leading_dot_slash_on_the_surface_is_the_same_path(self) -> None:
        # given a stop on `./src/gzkit/sub` and a footprint entry inside `src/gzkit/sub`
        self.seat_packages(_catalog({_OTHER: ("src/gzkit/sub/a.py",)}))
        # when
        self.stop_on("path:./src/gzkit/sub")
        # then
        self.assertTrue(self.held()[_ACROSS])

    def test_a_name_prefix_is_not_a_directory(self) -> None:
        # given a stop on `docs/apar`, a prefix of ORD-04's `docs/apart.md` but no directory
        self.stop_on("path:docs/apar")
        # when / then nothing outside the stop's own order is reached
        self.assertEqual(
            self.held(), {_IMPORT: True, _SIBLING: False, _ACROSS: False, _DISTANT: False}
        )


class ControlSurfaceReach(_HoldCase):
    """Ruling 210: a control surface reaches by its tags alone until RP-13's MEL."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.seat_tag("TAG-0001-hook", _IMPORT, _HOOK)
        # Another spelling of the same surface: tags compare on the registry's name
        # (rulings 122 and 123), so the sibling's tag is on the stopped surface too.
        self.seat_tag("TAG-0002-hook", _SIBLING, "hook:Stamp-Hook", name="stamp-hook")
        self.discrepancy(_HOOK)

    def test_it_holds_the_orders_tagged_on_it_and_no_footprint(self) -> None:
        # ORD-03's package seals all of src/, which a control surface does not read.
        self.assertEqual(
            self.held(), {_IMPORT: True, _SIBLING: True, _ACROSS: False, _DISTANT: False}
        )


class PackageReach(_HoldCase):
    """Rulings 11, 44 and 209: a change of scope booked on its order holds the package,
    and the package's run is its orders'."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.stop("scope-change")

    def test_it_holds_the_package_and_every_order_in_it(self) -> None:
        self.assertTrue(is_held(self.ledger, _STAMP))
        self.assertEqual(
            self.held(), {_IMPORT: True, _SIBLING: True, _ACROSS: False, _DISTANT: False}
        )

    def test_the_package_does_not_move(self) -> None:
        refusal = block_refusal(self.ledger, _STAMP)
        self.assertIsNotNone(refusal)
        self.assertIn(f"Work package {_STAMP} is held by the scope-change stop", str(refusal))
        self.assertIn(f"{_STAMP} and every order in it", str(refusal))

    def test_the_package_holds_the_fence(self) -> None:
        fenced = {(fence.work_package, fence.order) for fence in fenced_packages(self.root)}
        self.assertIn((_STAMP, None), fenced)
        self.assertIn((_STAMP, _SIBLING), fenced)

    def test_an_order_held_by_its_own_stop_and_the_package_is_told_of_both(self) -> None:
        self.stop("rework", order=_SIBLING)
        refusal = self.refused(WorkPackageLedgerError, lambda: self.dispatch(_SIBLING))
        self.assertIn(f"`uv run gz wp unblock {_STAMP} --order {_SIBLING} ", refusal)
        self.assertIn("also held by the scope-change stop on order", refusal)
        self.assertIn(f"`uv run gz wp unblock {_STAMP} --order {_IMPORT} ", refusal)

    def test_a_sibling_order_takes_no_dispatch(self) -> None:
        refusal = self.refused(WorkPackageLedgerError, lambda: self.dispatch(_SIBLING))
        self.assertIn(f"`uv run gz wp unblock {_STAMP} --order {_IMPORT} ", refusal)


class OrderReach(_HoldCase):
    """Rulings 11 and 59: a stop whose reach is its order holds that order alone."""

    def test_it_holds_its_order_and_nothing_else(self) -> None:
        self.seat_tag("TAG-0001-stamp", _IMPORT, _PATH)
        self.stop("rework")
        self.assertFalse(is_held(self.ledger, _STAMP))
        self.assertEqual(
            self.held(), {_IMPORT: True, _SIBLING: False, _ACROSS: False, _DISTANT: False}
        )

    def test_a_block_before_ruling_206_holds_its_order_alone(self) -> None:
        # A block with no trigger reads as the operator's decision owed (ruling 206).
        row = {
            "event": "work_package_blocked",
            "id": _IMPORT,
            "work_package": _STAMP,
            "order": _IMPORT,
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
        self.ledger.append(ledger_row(WorkPackageBlockedEvent.model_validate(row)))
        self.assertEqual(
            self.held(), {_IMPORT: True, _SIBLING: False, _ACROSS: False, _DISTANT: False}
        )


class ReachedRunRecovery(_HoldCase):
    """Rulings 59 and 210: a run held from another run is told to unblock that run, the
    only unblock that lifts it, and a run held twice is told of both stops."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.seat_tag("TAG-0001-stamp", _IMPORT, _PATH)
        self.discrepancy(_PATH)

    def fence_message(self, work_package: str, order: str | None) -> str:
        """Render the write hook's refusal for one fenced run.

        Returns:
            The refusal a production write there reads.

        """
        fence = next(
            fence
            for fence in fenced_packages(self.root)
            if (fence.work_package, fence.order) == (work_package, order)
        )
        return work_package_write_message(fence, "src/stamp.py")

    def test_the_fence_names_the_unblock_on_the_stops_own_order(self) -> None:
        message = self.fence_message(_OTHER, _ACROSS)
        self.assertIn(f"`uv run gz wp unblock {_STAMP} --order {_IMPORT} ", message)
        self.assertNotIn(f"gz wp unblock {_OTHER}", message)

    def test_a_package_held_from_its_order_is_told_to_unblock_the_order(self) -> None:
        self.unblock()
        self.stop("scope-change")
        message = self.fence_message(_STAMP, None)
        self.assertIn(f"`uv run gz wp unblock {_STAMP} --order {_IMPORT} ", message)
        self.assertNotIn(f"`uv run gz wp unblock {_STAMP} --answer", message)

    def test_the_fence_tells_a_run_held_twice_of_both_stops(self) -> None:
        self.stop("rework", order=_ACROSS, work_package=_OTHER)
        message = self.fence_message(_OTHER, _ACROSS)
        self.assertIn(f"`uv run gz wp unblock {_OTHER} --order {_ACROSS} ", message)
        self.assertIn("also held by the tag-discrepancy stop on order", message)
        self.assertIn(f"`uv run gz wp unblock {_STAMP} --order {_IMPORT} ", message)

    def test_a_run_held_twice_is_told_of_both_stops(self) -> None:
        self.stop("rework", order=_ACROSS, work_package=_OTHER)
        refusal = self.refused(WorkPackageLedgerError, lambda: self.dispatch(_ACROSS))
        # Its own stop's unblock first, then the stop reaching it from ORD-01.
        self.assertIn(f"`uv run gz wp unblock {_OTHER} --order {_ACROSS} ", refusal)
        self.assertIn("also held by the tag-discrepancy stop on order", refusal)
        self.assertIn(f"`uv run gz wp unblock {_STAMP} --order {_IMPORT} ", refusal)


class UnparsableRow(_HoldCase):
    """Ruling 212: a tag row the holding read cannot parse holds the tree, and the fence
    names the read's own repair, the void that recovers the row."""

    def test_the_fence_holds_the_tree_and_names_the_void(self) -> None:
        self.seat_tag("TAG-0001-stamp", _IMPORT, _PATH)
        self.discrepancy(_PATH)
        row = {"schema": "gzkit.ledger.v1", "event": "tag_issued", "id": "TAG-7-bad"}
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({**row, "ts": "2026-11-28T00:00:00+00:00"}) + "\n")
        (fence,) = fenced_packages(self.root)
        self.assertEqual(fence.reason, "unreadable")
        message = work_package_write_message(fence, "docs/any.md")
        self.assertIn("TAG-7-bad", message)
        self.assertIn("uv run gz ledger correct --subject-event tag_issued", message)
        self.assertIn("--disposition void", message)


class LiveOrders(_HoldCase):
    """Ruling 211: a surface stop holds the live orders it touches, every order not
    closed and one Gate 5 paused while a tag its acceptance carried still hangs."""

    def test_a_paused_order_still_clearing_its_carried_tag_is_held(self) -> None:
        self.pause_with_a_carried_tag(_ACROSS)
        self.assertTrue(holds_paused_carry(self.ledger, _ACROSS), "the fixture pauses it")
        self.seat_tag("TAG-0001-stamp", _IMPORT, _PATH)
        self.discrepancy(_PATH)
        self.assertTrue(is_held(self.ledger, _OTHER, _ACROSS))

    def test_an_order_closed_otherwise_is_not_held(self) -> None:
        self.seat_move(_ACROSS, "accepted", acceptance_ready=True)
        self.seat_move(_ACROSS, "closed", decision="proceed", attestor="g0")
        self.seat_tag("TAG-0001-stamp", _IMPORT, _PATH)
        self.discrepancy(_PATH)
        self.assertFalse(is_held(self.ledger, _OTHER, _ACROSS))
        self.assertTrue(is_held(self.ledger, _STAMP, _SIBLING), "a live order is still held")


if __name__ == "__main__":
    unittest.main()
