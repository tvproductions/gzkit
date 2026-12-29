"""The tag-out log's writers and reducer: RP-0012 tasks 2, 3 and 4.

`docs/governance/RP-0012-contractor-kit.md` § Rulings: the tag-out log is ledger events;
the coordinator issues a tag whose `tag_issued` event carries the whole line item, held
by the open MX session, under check level C or D, on a surface written `<kind>:<name>`
and resolved against today's registries, from one of the ruling's four sources, on an
opened or frozen order of an initiated repair package, one open tag per surface. Its id
is `TAG-nnnn-<slug>`. The repair dispatch hangs it, a stamped call of a live `Repair`
dispatch on the tag's frozen, unblocked order, copying the issue's line item; a hung tag
reads open whatever its order's state. The coordinator authorizes its clearance on a
commenced, unblocked order once the hanging dispatch is over, ended or voided, marking
the repair activity not available. A live `Restoration` dispatch on that order clears it
by its stamped call, never a subagent that claimed the hanging dispatch, recording the
position found; found out of position, it books an order block and the tag stays hung,
and a cleared tag reads closed. Every refusal is proved here against the writers, which
import no `gzkit.cli`. A refusal writes nothing.
"""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override

from gzkit.arb.pair_reporter import PairReceipt
from gzkit.events import (
    BaselinedReq,
    OrderTransitionedEvent,
    TagClearanceAuthorizedEvent,
    TagClearedEvent,
    TagHungEvent,
    TagIssuedEvent,
    WorkPackageBlockedEvent,
    WorkPackageDispatchedEvent,
    parse_typed_event,
)
from gzkit.ledger import Ledger, ledger_row
from gzkit.models.catalog import Catalog, Criterion, Order, RepairReq, WorkPackage
from gzkit.mx.discrepancies import (
    DiscrepancyClear,
    DiscrepancyRecord,
    record_discrepancy,
    record_discrepancy_clear,
)
from gzkit.mx.inspection import InspectRequest, record_inspection_dispatch
from gzkit.mx.tag_out import (
    TagIssue,
    TagOutError,
    next_tag_id,
    open_tags,
    record_tag_clear,
    record_tag_clearance,
    record_tag_hang,
    record_tag_issue,
    tag_log,
)
from gzkit.order_ledger import OrderMove, record_order_transition
from gzkit.work_package_ledger import (
    TransitionRequest,
    WorkPackageLedgerError,
    is_held,
    record_work_package_transition,
)
from gzkit.work_package_run import (
    BlockRequest,
    DispatchRequest,
    UnblockRequest,
    record_dispatch_claim,
    record_dispatch_end,
    record_dispatch_void,
    record_work_package_block,
    record_work_package_dispatch,
    record_work_package_unblock,
)
from tests.mx.inspected import sign_final, sign_points

if TYPE_CHECKING:
    from collections.abc import Callable

_SESSION = "mx-20261117-probe"
_REPAIR = "RP-0001-stamp"
_SPARE = "RP-0003-spare"
_DELIVERY = "WP-0002-build"
_ORDER = "RO-0001-import"
#: A hang's call stamped with the dispatch it names, as the stamp hook would.
_AS_NAMED = "as-named"


class _Registry:
    """A hand-written fake of the `SurfaceRegistry` port: it resolves what it holds.

    It records every call, so a test can see that a refusal raised before the
    registry was asked, and it holds a registry's own spelling beside the name a
    surface is written with.
    """

    def __init__(self, held: dict[tuple[str, str], str]) -> None:
        self.held = held
        self.calls: list[tuple[str, str]] = []

    def resolve(self, kind: str, name: str) -> str | None:
        self.calls.append((kind, name))
        return self.held.get((kind, name))


class _Refutations:
    """A hand-written fake of the refutations reader a clear takes: it records each order asked.

    It returns the counts it holds, or None when it stands for an unreadable history.
    """

    def __init__(self, held: dict[str, int] | None = None, *, unreadable: bool = False) -> None:
        self.held = held or {}
        self.unreadable = unreadable
        self.calls: list[str] = []

    def __call__(self, order: str) -> dict[str, int] | None:
        self.calls.append(order)
        return None if self.unreadable else dict(self.held)


def _registry() -> _Registry:
    return _Registry(
        {
            ("validator", "hexagon-tests"): "hexagon_tests",
            ("check", "module-size"): "Module size",
            ("hook", "stamp-dispatch"): ".claude/hooks/stamp-dispatch.py",
            ("hook", "stamp-dispatch.py"): ".claude/hooks/stamp-dispatch.py",
            ("path", "src/stamp.py"): "src/stamp.py",
        }
    )


def _package(wp_id: str, kind: str = "repair") -> WorkPackage:
    repair = kind == "repair"
    return WorkPackage(
        id=wp_id,
        kind=kind,  # ty: ignore[invalid-argument-type]
        outcome=None if repair else "OUT-0011-ses1-1",
        issues=(1301,) if repair else (),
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


def _order(order_id: str, package: str) -> Order:
    return Order(id=order_id, work_package=package, aliases=(), purpose="Fix.", procedure="NA")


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
        work_packages=(_package(_REPAIR), _package(_DELIVERY, "work"), _package(_SPARE)),
        orders=(
            _order(_ORDER, _REPAIR),
            _order("RO-0002-build", _DELIVERY),
            _order("RO-0003-spare", _SPARE),
        ),
    )


def _request(**fields: object) -> TagIssue:
    return TagIssue.model_validate(
        {
            "slug": "stamp-hook",
            "order": _ORDER,
            "tag_class": "Danger",
            "surface": "hook:stamp-dispatch",
            "position": "off",
            "hazard": "The stamp hook books claims while its generator is rewritten.",
            "removal_procedure": "Re-register the hook in .claude/settings.json and run it once.",
            "source": "order-work",
            "check_level": "C",
            **fields,
        }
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


class _TagCase(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self._dir = TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = Path(self._dir.name) / "ledger.jsonl"
        self.ledger = Ledger(self.path)
        self.catalog = _catalog()
        self.registry = _registry()
        self.initiate(_REPAIR)
        self.move("opened", operator_text="open the import order")

    def initiate(self, package: str) -> None:
        request = TransitionRequest(
            work_package=package, to_state="initiated", evidence="e", operator_text="go"
        )
        record_work_package_transition(self.catalog, self.ledger, request)

    def move(self, to_state: str, order: str = _ORDER, **fields: object) -> None:
        if to_state == "commenced":
            # A hung tag's hanging point is inspected before commencement.
            sign_points(self.ledger, order)
        request = OrderMove.model_validate(
            {"order": order, "to_state": to_state, "evidence": "evt-1", **fields}
        )
        record_order_transition(self.catalog, self.ledger, request)

    def seat_move(self, from_state: str, to_state: str, **fields: object) -> None:
        """Seat an order move past the writer, for an order holding a hung tag.

        The refusal holds acceptance while the order's hung tag is uncleared,
        so a test reading a tag on an order past commencement seats the move by hand.
        """
        seated = OrderTransitionedEvent.model_validate(
            {
                "event": "order_transitioned", "id": _ORDER, "order": _ORDER,
                "work_package": _REPAIR, "from_state": from_state, "to_state": to_state,
                "evidence": "seated", **fields,
            }
        )  # fmt: skip
        self.ledger.append(ledger_row(seated))

    def freeze(self) -> None:
        self.move(
            "frozen",
            baseline=(BaselinedReq(req="REQ-0001-stamp", revision=1),),
            risk_note="The import touches the hook.",
            review_receipt="review-01",
        )

    def issue(self, session: str | None = _SESSION, **fields: object) -> TagIssuedEvent:
        return record_tag_issue(
            self.catalog,
            self.ledger,
            _request(**fields),
            mx_session_id=session,
            registry=self.registry,
        )

    def assert_refused(self, session: str | None = _SESSION, **fields: object) -> str:
        before = _rows(self.path)
        raised = _raised(lambda: self.issue(session, **fields))
        self.assertIsInstance(raised, TagOutError)
        self.assertEqual(_rows(self.path), before)
        return str(raised)


class IssueTests(_TagCase):
    def test_an_issue_books_the_whole_line_item_held_by_the_mx_session(self) -> None:
        """The issue carries the item, the session its mark."""
        returned = self.issue()
        rows = _rows(self.path)
        event = parse_typed_event(rows[-1])
        # The ledger row is the record; the writer's return is that row (GHI #1420).
        self.assertIsInstance(event, TagIssuedEvent)
        assert isinstance(event, TagIssuedEvent)
        self.assertEqual(returned, event)
        self.assertEqual(
            (event.id, event.tag_id, event.order, event.work_package),
            ("TAG-0001-stamp-hook", "TAG-0001-stamp-hook", _ORDER, _REPAIR),
        )
        self.assertEqual(
            (event.tag_class, event.position, event.source, event.check_level),
            ("Danger", "off", "order-work", "C"),
        )
        self.assertEqual(
            (event.surface, event.surface_kind, event.surface_name),
            ("hook:stamp-dispatch", "hook", ".claude/hooks/stamp-dispatch.py"),
        )
        self.assertEqual(event.hazard, _request().hazard)
        self.assertEqual(event.removal_procedure, _request().removal_procedure)
        self.assertEqual(event.mx_session_id, _SESSION)
        self.assertEqual(self.registry.calls, [("hook", "stamp-dispatch")])


class IssueRefusalTests(_TagCase):
    def test_an_issue_with_no_mx_session_open_is_refused(self) -> None:
        """The open MX session holds the tag; with none, no holder."""
        self.assert_refused(session=None)

    def test_an_issue_under_a_level_that_does_not_disconnect_is_refused(self) -> None:
        """Only levels C and D disconnect, so A, B or none is refused."""
        for level in ("A", "B", "", "c"):
            with self.subTest(level=level):
                self.assert_refused(check_level=level)

    def test_a_slug_that_is_not_lowercase_words_joined_by_hyphens_is_refused(self) -> None:
        """The slug ends the id TAG-nnnn-<slug>, as an order's ends RO-nnnn-<slug>."""
        for slug in ("Stamp", "stamp_hook", "", "-stamp", "stamp--hook", "stamp hook"):
            with self.subTest(slug=slug):
                self.assert_refused(slug=slug)

    def test_a_blank_hazard_or_removal_procedure_is_refused(self) -> None:
        """The item names its hazard and a procedure legible to anyone."""
        for field in ("hazard", "removal_procedure"):
            for blank in ("", "   \n"):
                with self.subTest(field=field, blank=blank):
                    self.assert_refused(**{field: blank})

    def test_a_surface_not_written_as_a_known_kind_and_a_name_is_refused(self) -> None:
        """A surface is <kind>:<name>, its kind validator, check, hook or path."""
        for surface in ("stamp-dispatch", "guard:stamp", "Hook:stamp-dispatch", ""):
            with self.subTest(surface=surface):
                self.assert_refused(surface=surface)
                # A surface of no known kind is refused before any registry is asked.
                self.assertEqual(self.registry.calls, [])

    def test_a_surface_the_registry_does_not_resolve_is_refused(self) -> None:
        """An unresolved name would tag nothing, so it is refused."""
        for surface in ("hook:stamp-dispach", "validator:hexagon_tests", "path:", "check:Lint"):
            with self.subTest(surface=surface):
                self.assert_refused(surface=surface)

    def test_an_order_the_catalog_does_not_hold_is_refused(self) -> None:
        """A tag is issued on an order of the store."""
        self.assert_refused(order="RO-0009-absent")

    def test_an_order_of_a_delivery_package_is_refused(self) -> None:
        """A tag isolates a surface for a repair, on a repair order."""
        self.initiate(_DELIVERY)
        self.move("opened", order="RO-0002-build", operator_text="open the build order")
        self.assert_refused(order="RO-0002-build")

    def test_an_order_whose_repair_package_is_not_initiated_is_refused(self) -> None:
        """An order acts only while its repair package is initiated.

        The real writers never open an order in a package not initiated, so the row is
        seated by hand: the gate is the writer's own, fail-closed on a ledger that holds it.
        """
        seated = OrderTransitionedEvent(
            event="order_transitioned",
            id="RO-0003-spare",
            order="RO-0003-spare",
            work_package=_SPARE,
            to_state="opened",
            evidence="seated",
            operator_text="seated",
        )
        self.ledger.append(ledger_row(seated))
        self.assert_refused(order="RO-0003-spare")

    def test_an_order_not_opened_or_frozen_is_refused(self) -> None:
        """A tag is issued on an opened or frozen order, never after."""
        self.initiate(_SPARE)
        with self.subTest(state="not opened"):
            self.assert_refused(order="RO-0003-spare")
        self.move("opened", order="RO-0003-spare", operator_text="open the spare order")
        self.move(
            "closed",
            order="RO-0003-spare",
            decision="terminate",
            attestor="g0",
            attestation_text="terminate it",
        )
        with self.subTest(state="closed"):
            self.assert_refused(order="RO-0003-spare")
        self.freeze()
        self.move("commenced", no_isolation="The test order isolates nothing.")
        with self.subTest(state="commenced"):
            self.assert_refused()

    def test_a_surface_already_carrying_an_open_tag_is_refused(self) -> None:
        """One open tag per surface, compared on the registry's own name."""
        self.issue()
        for surface in ("hook:stamp-dispatch", "hook:stamp-dispatch.py"):
            with self.subTest(surface=surface):
                self.assert_refused(slug="second", surface=surface)

    def test_another_surface_takes_its_own_tag_beside_an_open_one(self) -> None:
        """The hold is per surface, so a second surface is not held by the first."""
        self.issue()
        held: list[TagIssuedEvent] = []
        self.assertIsNone(
            _raised(lambda: held.append(self.issue(slug="second", surface="path:src/stamp.py")))
        )
        self.assertEqual(
            [tag.issue.tag_id for tag in open_tags(self.ledger)],
            ["TAG-0001-stamp-hook", held[0].tag_id],
        )


class TagLogTests(_TagCase):
    def test_a_tag_reads_closed_once_its_order_has_closed(self) -> None:
        """A closed order's unhung tag leaves the open log and frees its surface."""
        self.initiate(_SPARE)
        self.move("opened", order="RO-0003-spare", operator_text="open the spare order")
        first = self.issue(order="RO-0003-spare")
        self.assertEqual([tag.issue.tag_id for tag in open_tags(self.ledger)], [first.tag_id])
        self.move(
            "closed",
            order="RO-0003-spare",
            decision="terminate",
            attestor="g0",
            attestation_text="terminate it",
        )
        self.assertEqual(open_tags(self.ledger), [])
        self.freeze()
        second = self.issue(slug="again")
        log = {tag.issue.tag_id: tag.is_open for tag in tag_log(self.ledger)}
        self.assertEqual(log, {first.tag_id: False, second.tag_id: True})
        self.assertEqual(second.tag_id, "TAG-0002-again")

    def test_the_next_id_is_numbered_past_every_tag_the_ledger_books(self) -> None:
        """One series read from the ledger, by number, never reused past a gap.

        TAG-99 against TAG-100 is the case a lexicographic maximum gets wrong
        (`AGENTS.md`: versioned identifiers are ordered semantically).
        """
        self.issue()
        far = self.issue(slug="far", surface="path:src/stamp.py")
        for number in ("99", "100"):
            tag_id = f"TAG-{number}-far"
            self.ledger.append(ledger_row(far.model_copy(update={"id": tag_id, "tag_id": tag_id})))
        self.assertEqual(next_tag_id(self.ledger, "next"), "TAG-0101-next")

    def test_a_voided_tags_number_is_never_reissued(self) -> None:
        """The series reads past every number the history names, a void included."""
        voided = self.issue()
        (subject,) = [row for row in _rows(self.path) if row.get("id") == voided.tag_id]
        void = {
            "schema": "gzkit.ledger.v1", "event": "ledger_event_corrected",
            "id": voided.tag_id, "ts": "2099-01-01T00:00:00+00:00",
            "subject_event": "tag_issued", "subject_id": voided.tag_id,
            "subject_ts": subject["ts"], "disposition": "void", "cause": "agent-error",
            "attestor": "g0", "reason": "issued in error",
        }  # fmt: skip
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(void) + "\n")
        self.ledger = Ledger(self.path)
        self.assertEqual(tag_log(self.ledger), [])
        self.assertEqual(self.issue(slug="again").tag_id, "TAG-0002-again")

    def test_a_malformed_issue_row_is_refused_with_its_void_not_a_crash(self) -> None:
        """The log is ledger events; a row it cannot read stops it, named."""
        self.issue()
        row = {"schema": "gzkit.ledger.v1", "event": "tag_issued", "id": "TAG-7-bad"}
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({**row, "ts": "2026-11-17T00:00:00+00:00"}) + "\n")
        raised = _raised(lambda: tag_log(self.ledger))
        self.assertIsInstance(raised, TagOutError)
        self.assertIn("TAG-7-bad", str(raised))
        self.assertIn("uv run gz ledger correct", str(raised))


class RefusalProseOutputContract(_TagCase):
    """Every refusal names what failed, the ruling it breaks and a next step."""

    def test_the_no_session_refusal_cites_its_rulings_and_the_way_to_open_one(self) -> None:
        # output-contract: guardrail-feedback-prose's three parts are the refusal's contract
        text = self.assert_refused(session=None)
        self.assertIn("No MX session is open", text)
        self.assertIn("id is the coordinator's mark on the issue", text)
        self.assertIn("`uv run gz mx enter`", text)

    def test_the_unknown_order_refusal_cites_the_store_and_the_issuable_states(self) -> None:
        # output-contract: the refusal's cited rulings are its contract (guardrail-feedback-prose)
        text = self.assert_refused(order="RO-0009-absent")
        self.assertIn("not in data/catalog/orders.json", text)
        self.assertIn("an order the store holds, opened or frozen", text)
        self.assertIn("`uv run gz wp order new`", text)

    def test_an_unresolved_hook_refusal_names_the_qualified_forms(self) -> None:
        # output-contract: the refusal's next step is its contract (guardrail-feedback-prose)
        text = self.assert_refused(surface="hook:nothing-registered")
        self.assertIn("one tag-out per surface could not be compared", text)
        self.assertIn("`hook:settings:<script>` or `hook:pre-commit:<id>`", text)

    def test_the_one_open_tag_refusal_names_the_log_to_read(self) -> None:
        # output-contract: the refusal's next step is its contract (guardrail-feedback-prose)
        self.issue()
        text = self.assert_refused(slug="second")
        self.assertIn("already carries open tag TAG-0001-stamp-hook", text)
        self.assertIn("a surface carries one tag-out at a time", text)
        self.assertIn("`uv run gz wp tag show`", text)


class _HangCase(_TagCase):
    """A tag issued on the opened order, the order frozen, a Repair dispatch booked on it."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.tag = self.issue()
        self.freeze()
        self.dispatch = self.book("Repair")

    def book(self, role: str, order: str = _ORDER, package: str = _REPAIR) -> str:
        request = DispatchRequest(
            work_package=package,
            role=role,
            model="opus",
            root=Path(self._dir.name).resolve().as_posix(),
            order=order,
        )
        return str(record_work_package_dispatch(self.catalog, self.ledger, request).dispatch_id)

    def seat_dispatch(self, role: str, order: str, package: str = _REPAIR) -> str:
        """Seat a dispatch row by hand, the gate under test the hang writer's own.

        The dispatch writer books no Repair dispatch off a frozen order and no other
        role on one, so a row the hang must refuse is seated directly.

        Returns:
            The seated dispatch's id.

        """
        dispatch_id = f"D-{len(_rows(self.path)):016x}"
        seated = WorkPackageDispatchedEvent.model_validate(
            {
                "event": "work_package_dispatched",
                "id": package,
                "work_package": package,
                "role": role,
                "model": "opus",
                "subject": order,
                "dispatch_id": dispatch_id,
                "intended_root": Path(self._dir.name).resolve().as_posix(),
                "order": order,
            }
        )
        self.ledger.append(ledger_row(seated))
        return dispatch_id

    def hang(
        self,
        tag_id: str | None = None,
        dispatch_id: str | None = None,
        *,
        stamped: str | None = _AS_NAMED,
        session: str | None = _SESSION,
    ) -> TagHungEvent:
        dispatch_id = dispatch_id or self.dispatch
        return record_tag_hang(
            self.ledger,
            tag_id or self.tag.tag_id,
            dispatch_id,
            stamped_id=dispatch_id if stamped == _AS_NAMED else stamped,
            mx_session_id=session,
        )

    def assert_hang_refused(self, failed: str, act: Callable[[], object] | None = None) -> str:
        """Assert the hang is refused by the check named, and nothing is written.

        ``failed`` is a fragment of the refusal's what-failed part, so a test cannot pass
        on an earlier check's refusal.

        Returns:
            The refusal's text.

        """
        # output-contract: the refusal's what-failed part names the check that refused
        before = _rows(self.path)
        raised = _raised(act or self.hang)
        self.assertIsInstance(raised, TagOutError)
        self.assertIn(failed, str(raised))
        self.assertEqual(_rows(self.path), before)
        return str(raised)


class HangTests(_HangCase):
    def test_a_hang_copies_the_issue_and_records_its_dispatch_and_holder(self) -> None:
        """The hang adds its dispatch, copies the item, names its holder."""
        holder = "mx-20261118-relief"
        returned = self.hang(session=holder)
        event = parse_typed_event(_rows(self.path)[-1])
        self.assertIsInstance(event, TagHungEvent)
        assert isinstance(event, TagHungEvent)
        # The writer's return is the row, the ts the ledger committed included (GHI #1420).
        self.assertEqual(returned, event)
        self.assertEqual(
            (event.id, event.tag_id, event.dispatch_id),
            (self.tag.tag_id, self.tag.tag_id, self.dispatch),
        )
        copied = (
            "order",
            "work_package",
            "tag_class",
            "surface",
            "surface_kind",
            "surface_name",
            "position",
            "hazard",
            "removal_procedure",
            "source",
            "check_level",
        )
        for field in copied:
            with self.subTest(field=field):
                self.assertEqual(getattr(event, field), getattr(self.tag, field))
        # The issue's mark is carried; the open session at the hang is the holder.
        self.assertEqual(event.issued_by_session, _SESSION)
        self.assertEqual(event.mx_session_id, holder)


class HangRefusalTests(_HangCase):
    def test_a_hang_with_no_mx_session_open_is_refused(self) -> None:
        """The open MX session holds the hung tag; with none, no holder."""
        for session in (None, "", "  "):
            with self.subTest(session=session):
                self.assert_hang_refused(
                    "No MX session is open", lambda session=session: self.hang(session=session)
                )

    def test_a_hang_not_stamped_with_the_dispatch_it_names_is_refused(self) -> None:
        """A hang is the stamped call of the Repair dispatch it names."""
        other = self.book("Repair")
        for stamped in (None, other):
            with self.subTest(stamped=stamped):
                self.assert_hang_refused(
                    "a hang is the stamped call", lambda stamped=stamped: self.hang(stamped=stamped)
                )

    def test_the_stamp_refusal_names_a_step_other_than_the_failed_call(self) -> None:
        """The refusal's next step is one that can succeed, never the same call."""
        failed = f"--dispatch {self.dispatch}`"
        with self.subTest(stamped="none"):
            refusal = self.assert_hang_refused(
                "a hang is the stamped call", lambda: self.hang(stamped=None)
            )
            self.assertNotIn(failed, refusal)
            self.assertIn("--role Repair", refusal)
            self.assertIn("This call is not stamped with a dispatch id", refusal)
        other = self.book("Repair")
        with self.subTest(stamped="another dispatch"):
            refusal = self.assert_hang_refused(
                "a hang is the stamped call", lambda: self.hang(stamped=other)
            )
            self.assertNotIn(failed, refusal)
            self.assertIn(f"--dispatch {other}`", refusal)

    def test_a_tag_the_ledger_does_not_hold_is_refused(self) -> None:
        """A hang cites an issue; with none there is nothing to copy."""
        self.assert_hang_refused(
            "is not issued in the ledger", lambda: self.hang(tag_id="TAG-0009-absent")
        )

    def test_a_tag_already_hung_is_refused(self) -> None:
        """A tag is hung once, by the repair dispatch citing its issue."""
        self.hang()
        with self.subTest(by="the same dispatch"):
            self.assert_hang_refused("is already hung")
        other = self.book("Repair")
        with self.subTest(by="another Repair dispatch"):
            self.assert_hang_refused("is already hung", lambda: self.hang(dispatch_id=other))

    def test_a_tag_not_open_is_refused(self) -> None:
        """An unhung tag on a closed order reads closed; it is hung no more.

        An order closes from opened only as a terminate, where no Repair dispatch is
        booked, so the spare order's dispatch is seated by hand.
        """
        self.initiate(_SPARE)
        self.move("opened", order="RO-0003-spare", operator_text="open the spare order")
        spare = self.issue(slug="spare", order="RO-0003-spare", surface="path:src/stamp.py")
        self.move(
            "closed",
            order="RO-0003-spare",
            decision="terminate",
            attestor="g0",
            attestation_text="terminate it",
        )
        seated = self.seat_dispatch("Repair", "RO-0003-spare", package=_SPARE)
        self.assert_hang_refused(
            "is not open", lambda: self.hang(tag_id=spare.tag_id, dispatch_id=seated)
        )

    def test_a_dispatch_the_ledger_does_not_hold_live_is_refused(self) -> None:
        """A hang names a booked dispatch, never a voided one."""
        with self.subTest(dispatch="none booked"):
            self.assert_hang_refused(
                "is not a live dispatch", lambda: self.hang(dispatch_id="D-00000000000000ff")
            )
        record_dispatch_void(self.ledger, _REPAIR, self.dispatch, "abandoned")
        with self.subTest(dispatch="voided"):
            self.assert_hang_refused("is not a live dispatch")

    def test_a_dispatch_whose_subagent_has_ended_is_refused(self) -> None:
        """An ended dispatch is not live, as the hang row says."""
        record_dispatch_end(self.ledger, self.dispatch, "a-repair")
        refusal = self.assert_hang_refused("is not a live dispatch")
        self.assertIn("(ended)", refusal)

    def test_a_dispatch_whose_role_is_not_repair_is_refused(self) -> None:
        """A hang requires a Repair dispatch, the craftsman's position."""
        seated = {role: self.seat_dispatch(role, _ORDER) for role in ("Restoration", "Implementer")}
        for role, dispatch_id in seated.items():
            with self.subTest(role=role):
                self.assert_hang_refused(
                    "a tag is hung by a Repair dispatch",
                    lambda d=dispatch_id: self.hang(dispatch_id=d),
                )

    def test_a_repair_dispatch_on_another_order_is_refused(self) -> None:
        """A Repair dispatch is bound to its order and hangs that order's tags."""
        seated = self.seat_dispatch("Repair", "RO-0003-spare")
        self.assert_hang_refused("is bound to", lambda: self.hang(dispatch_id=seated))

    def test_a_tag_whose_order_is_not_frozen_is_refused(self) -> None:
        """The hang belongs to a frozen order; after commencement it is refused.

        Commencement now waits on every tag being hung, so an order commenced
        over an unhung tag is seated by hand: the gate is the hang writer's own.
        """
        seated = OrderTransitionedEvent(
            event="order_transitioned",
            id=_ORDER,
            order=_ORDER,
            work_package=_REPAIR,
            from_state="frozen",
            to_state="commenced",
            evidence="seated",
        )
        self.ledger.append(ledger_row(seated))
        self.assert_hang_refused("a tag is hung on a frozen order")

    def test_a_tag_whose_order_was_never_frozen_is_refused(self) -> None:
        """A tag issued on an opened order waits for the freeze.

        The dispatch writer books no Repair dispatch off a frozen order, so the spare
        order's dispatch is seated by hand.
        """
        self.initiate(_SPARE)
        self.move("opened", order="RO-0003-spare", operator_text="open the spare order")
        spare = self.issue(slug="spare", order="RO-0003-spare", surface="path:src/stamp.py")
        seated = self.seat_dispatch("Repair", "RO-0003-spare", package=_SPARE)
        refusal = self.assert_hang_refused(
            "a tag is hung on a frozen order",
            lambda: self.hang(tag_id=spare.tag_id, dispatch_id=seated),
        )
        self.assertIn("Order RO-0003-spare is opened", refusal)

    def test_a_tag_whose_order_is_blocked_is_refused(self) -> None:
        """A blocked order's acts are held, the hang among them."""
        request = BlockRequest(
            trigger="operator-decision",
            work_package=_REPAIR,
            reason="stuck",
            next_action="rule on it",
            order=_ORDER,
        )
        record_work_package_block(self.catalog, self.ledger, request, refutations={})
        self.assert_hang_refused("is blocked on the operator")


class HungTagLogTests(_HangCase):
    def close_the_order(self) -> None:
        self.move("commenced")
        self.seat_move("commenced", "accepted", acceptance_ready=True)
        self.seat_move(
            "accepted", "closed", decision="terminate", attestor="g0",
            attestation_text="terminate it",
        )  # fmt: skip

    def test_a_hung_tag_reads_open_after_its_order_closes(self) -> None:
        """A hung tag stays open until cleared, whatever its order's state."""
        hung = self.hang()
        self.close_the_order()
        (tag,) = tag_log(self.ledger)
        self.assertTrue(tag.is_open)
        assert tag.hang is not None
        self.assertEqual((tag.hang.tag_id, tag.hang.dispatch_id), (hung.tag_id, hung.dispatch_id))
        self.assertEqual([t.issue.tag_id for t in open_tags(self.ledger)], [self.tag.tag_id])

    def test_an_unhung_tag_keeps_ruling_122s_reading(self) -> None:
        """An unhung tag reads open until its order closes, hang None."""
        (tag,) = tag_log(self.ledger)
        self.assertEqual((tag.is_open, tag.hang), (True, None))

    def test_a_closed_orders_hung_tag_still_holds_its_surface(self) -> None:
        """Until cleared, a hung tag refuses a new issue on its surface."""
        self.hang()
        self.close_the_order()
        self.initiate(_SPARE)
        self.move("opened", order="RO-0003-spare", operator_text="open the spare order")
        text = self.assert_refused(slug="second", order="RO-0003-spare")
        # output-contract: the refusal says why the surface is still held
        self.assertIn(f"It is hung, by dispatch {self.dispatch}", text)
        self.assertIn("until it is cleared", text)

    def test_a_malformed_hang_row_is_refused_with_its_void_not_a_crash(self) -> None:
        """The log is ledger events; a hang row it cannot read stops it, named."""
        row = {"schema": "gzkit.ledger.v1", "event": "tag_hung", "id": "TAG-7-bad"}
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({**row, "ts": "2026-11-17T00:00:00+00:00"}) + "\n")
        raised = _raised(lambda: tag_log(self.ledger))
        # output-contract: the refusal names the row's event and the void that recovers it
        self.assertIsInstance(raised, TagOutError)
        self.assertIn("ledger's tag_hung row 'TAG-7-bad'", str(raised))
        self.assertIn("--subject-event tag_hung --subject-id TAG-7-bad", str(raised))


class _ClearanceCase(_HangCase):
    """The tag hung, the order commenced, the hanging dispatch's subagent ended."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.hang()
        self.move("commenced")
        record_dispatch_end(self.ledger, self.dispatch, "a-repair")

    def authorize(
        self, tag_id: str | None = None, *, session: str | None = _SESSION
    ) -> TagClearanceAuthorizedEvent:
        return record_tag_clearance(self.ledger, tag_id or self.tag.tag_id, mx_session_id=session)

    def authorized(self) -> TagClearanceAuthorizedEvent:
        """Authorize the clearance, asserting it is not refused.

        Returns:
            The clearance booked.

        """
        held: list[TagClearanceAuthorizedEvent] = []
        self.assertIsNone(_raised(lambda: held.append(self.authorize())))
        return held[0]

    def assert_clearance_refused(self, failed: str, act: Callable[[], object] | None = None) -> str:
        """Assert the clearance is refused by the check named, and nothing is written.

        Returns:
            The refusal's text.

        """
        # output-contract: the refusal's what-failed part names the check that refused
        before = _rows(self.path)
        raised = _raised(act or self.authorize)
        self.assertIsInstance(raised, TagOutError)
        self.assertIn(failed, str(raised))
        self.assertEqual(_rows(self.path), before)
        return str(raised)


class ClearanceTests(_ClearanceCase):
    def test_a_clearance_marks_the_repair_activity_not_available(self) -> None:
        """Derived from the dispatch's end, the session the mark."""
        returned = self.authorized()
        event = parse_typed_event(_rows(self.path)[-1])
        self.assertIsInstance(event, TagClearanceAuthorizedEvent)
        assert isinstance(event, TagClearanceAuthorizedEvent)
        self.assertEqual(returned, event)  # the row, its committed ts included (GHI #1420)
        self.assertEqual(
            (event.tag_id, event.order, event.work_package, event.hanging_dispatch_id),
            (self.tag.tag_id, _ORDER, _REPAIR, self.dispatch),
        )
        self.assertEqual(
            (event.repair_activity, event.hanging_dispatch_over), ("not-available", "ended")
        )
        self.assertEqual(event.mx_session_id, _SESSION)

    def test_a_clearance_is_still_open_until_its_clear(self) -> None:
        """The clearance is recorded on the tag, which stays hung and open."""
        cleared = self.authorized()
        (tag,) = tag_log(self.ledger)
        self.assertTrue(tag.is_open)
        assert tag.clearance is not None
        self.assertEqual(tag.clearance, cleared)  # the row, its committed ts included (GHI #1420)


class _UnendedCase(_HangCase):
    """The tag hung and the order commenced; the hanging dispatch neither ended nor voided."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.hang()
        self.move("commenced")

    def authorize(self) -> TagClearanceAuthorizedEvent:
        return record_tag_clearance(self.ledger, self.tag.tag_id, mx_session_id=_SESSION)


class UnendedDispatchTests(_UnendedCase):
    def test_a_voided_hanging_dispatch_reads_over_by_its_void(self) -> None:
        """A dispatch killed by TaskStop ends by its void, and the clearance says so."""
        record_dispatch_void(self.ledger, _REPAIR, self.dispatch, "killed by TaskStop")
        held: list[TagClearanceAuthorizedEvent] = []
        self.assertIsNone(_raised(lambda: held.append(self.authorize())))
        event = held[0]
        self.assertEqual(
            (event.hanging_dispatch_id, event.hanging_dispatch_over, event.repair_activity),
            (self.dispatch, "voided", "not-available"),
        )

    def test_a_live_hanging_dispatch_refuses_the_clearance(self) -> None:
        """A live dispatch's concurrence is not recorded, so it is refused."""
        before = _rows(self.path)
        raised = _raised(self.authorize)
        self.assertIsInstance(raised, TagOutError)
        # output-contract: the refusal names the live dispatch and both routes to its end
        self.assertIn(
            f"Dispatch {self.dispatch}, which hung {self.tag.tag_id}, is still live", str(raised)
        )
        self.assertIn(f"--void {self.dispatch}", str(raised))
        self.assertEqual(_rows(self.path), before)


class ClearanceRefusalTests(_ClearanceCase):
    def test_a_clearance_with_no_mx_session_open_is_refused(self) -> None:
        """The open MX session is the coordinator's mark; with none, none."""
        for session in (None, "", "  "):
            with self.subTest(session=session):
                self.assert_clearance_refused(
                    "No MX session is open", lambda s=session: self.authorize(session=s)
                )

    def test_a_tag_the_ledger_does_not_hold_is_refused(self) -> None:
        self.assert_clearance_refused(
            "is not issued in the ledger", lambda: self.authorize("TAG-0009-absent")
        )

    def test_a_clearance_already_authorized_is_refused(self) -> None:
        """A tag's clearance is authorized once."""
        self.authorize()
        self.assert_clearance_refused("clearance is already authorized")

    def test_an_order_not_commenced_is_refused(self) -> None:
        """A clearance is authorized where the Restoration dispatch works."""
        self.seat_move("commenced", "accepted", acceptance_ready=True)
        self.assert_clearance_refused("a tag's clearance is authorized on a commenced order")

    def test_a_blocked_order_is_refused(self) -> None:
        """A blocked order's acts are held, its clearances among them."""
        request = BlockRequest(
            trigger="operator-decision",
            work_package=_REPAIR,
            reason="stuck",
            next_action="rule on it",
            order=_ORDER,
        )
        record_work_package_block(self.catalog, self.ledger, request, refutations={})
        self.assert_clearance_refused("is blocked on the operator")


class _NoWitnesses:
    """A clear's witnesses for a clear that cites only a tag: nothing outside the ledger."""

    min_occurrences = 3
    separation_hours = 24.0

    def issue_state(self, number: int) -> str | None:
        message = f"a tag clear asks gh nothing, yet #{number} was asked"
        raise AssertionError(message)

    def resolve_cite(self, cite: str) -> None:
        message = f"a tag clear resolves no citation, yet {cite} was asked"
        raise AssertionError(message)


class PausedCarryTests(_ClearanceCase):
    """A carried tag is cleared on its paused order, the carry's exit."""

    @override
    def setUp(self) -> None:
        super().setUp()
        line = DiscrepancyRecord(
            slug="carry",
            grade="due-by-event",
            source="left-broken",
            description="The surface stays isolated past acceptance.",
            due_by="O9's carry",
            order=_ORDER,
            tag=self.tag.tag_id,
        )
        record_discrepancy(self.catalog, self.ledger, line, stamped_id=None, mx_session_id=_SESSION)
        self.move("accepted", acceptance_ready=True)

    def pause(self) -> None:
        self.move(
            "closed",
            decision="pause",
            attestor="g0",
            attestation_text="pause it",
            revisit_condition="O9's carry",
        )

    def test_a_carried_tag_waits_for_the_pause(self) -> None:
        """Before Gate 5 the order is accepted, not paused, so nothing clears yet."""
        self.assert_clearance_refused("a tag's clearance is authorized on a commenced order")

    def test_the_paused_order_clears_its_carried_tag(self) -> None:
        """The clearance, the Restoration dispatch and the clear all take it."""
        self.pause()
        self.authorized()
        booked: list[str] = []
        self.assertIsNone(_raised(lambda: booked.append(self.book("Restoration"))))
        cleared = record_tag_clear(
            self.catalog,
            self.ledger,
            self.tag.tag_id,
            booked[0],
            "off",
            stamped_id=booked[0],
            mx_session_id=_SESSION,
            read_refutations=_Refutations(),
        )
        self.assertIsInstance(cleared, TagClearedEvent)
        # then the carrying line clears by that clear, and the package closes
        line = record_discrepancy_clear(
            self.ledger,
            DiscrepancyClear(discrepancy="DSC-0001-carry", tag=self.tag.tag_id),
            stamped_id=None,
            mx_session_id=_SESSION,
            witnesses=_NoWitnesses(),
        )
        self.assertEqual(line.tag_id, self.tag.tag_id)
        close = TransitionRequest(
            work_package=_REPAIR, to_state="closed", evidence="e", attestor="g0",
            residual_risk="none", operator_text="close it",
        )  # fmt: skip
        # with every carried tag cleared, the paused order takes no further Restoration
        self.assertIsNotNone(_raised(lambda: self.book("Restoration")))
        # The carried clearing is inspected on its paused order, and the
        # package's close waits on it.
        point = f"{self.tag.tag_id}/clear"
        refused = _raised(lambda: record_work_package_transition(self.catalog, self.ledger, close))
        self.assertIn(point, str(refused))
        request = InspectRequest(
            work_package=_REPAIR,
            order=_ORDER,
            point=point,
            model="opus",
            root=Path(self._dir.name).resolve().as_posix(),
        )
        minted = record_inspection_dispatch(
            self.catalog, self.ledger, request, input_digest=lambda: "d"
        )
        self.assertEqual(minted.event.subject, point)
        sign_points(self.ledger, _ORDER, None)
        # The ruling (O6's inspection, finding 2): the package returns to service on its
        # orders' final inspections, and the paused order's is minted on it.
        final = f"{_ORDER}/final"
        refused = _raised(lambda: record_work_package_transition(self.catalog, self.ledger, close))
        self.assertIn(final, str(refused))
        request = request.model_copy(update={"point": final})
        minted = record_inspection_dispatch(
            self.catalog, self.ledger, request, input_digest=lambda: "d"
        )
        self.assertEqual(minted.event.subject, final)
        sign_final(self.ledger, _ORDER)
        closed = record_work_package_transition(self.catalog, self.ledger, close)
        self.assertEqual(closed.to_state, "closed")

    def test_an_accepted_orders_final_waits_for_its_carried_tags(self) -> None:
        """The final checks every tag cleared, so a carry still hung holds it."""
        # given the order accepted with its carried tag still hung, not yet paused
        request = InspectRequest(
            work_package=_REPAIR,
            order=_ORDER,
            point=f"{_ORDER}/final",
            model="opus",
            root=Path(self._dir.name).resolve().as_posix(),
        )
        before = _rows(self.path)
        # when its final is minted
        refused = _raised(
            lambda: record_inspection_dispatch(
                self.catalog, self.ledger, request, input_digest=lambda: "d"
            )
        )
        # then it is refused until the carried tag clears (spec review finding B)
        self.assertIsInstance(refused, Exception)
        self.assertIn(f"carried tag {self.tag.tag_id} still hangs", str(refused))
        self.assertEqual(_rows(self.path), before)

    def test_a_paused_orders_final_waits_for_its_carried_tags(self) -> None:
        """A final minted while a carried tag hangs would judge nothing."""
        # given the order paused with its carried tag still hung
        self.pause()
        request = InspectRequest(
            work_package=_REPAIR,
            order=_ORDER,
            point=f"{_ORDER}/final",
            model="opus",
            root=Path(self._dir.name).resolve().as_posix(),
        )
        before = _rows(self.path)
        # when its final is minted
        refused = _raised(
            lambda: record_inspection_dispatch(
                self.catalog, self.ledger, request, input_digest=lambda: "d"
            )
        )
        # then it is refused until the carried tag clears, and nothing is booked
        self.assertIsInstance(refused, Exception)
        self.assertIn(f"carried tag {self.tag.tag_id} still hangs", str(refused))
        self.assertEqual(_rows(self.path), before)

    def test_the_paused_orders_carried_control_tag_is_red_witnessed_there(self) -> None:
        """A carried control tag's red witness is inspected on its pause.

        The paused order clears the carried tag, which owes its clearing and,
        on a control surface, its red witness; both are inspected there, or the package
        whose close waits on them never closes (O6 inspection, finding 1).
        """
        # given the carried control tag cleared on its paused order
        self.pause()
        self.authorized()
        restorer = self.book("Restoration")
        record_tag_clear(
            self.catalog, self.ledger, self.tag.tag_id, restorer, "off",
            stamped_id=restorer, mx_session_id=_SESSION, read_refutations=_Refutations(),
        )  # fmt: skip
        red = f"{self.tag.tag_id}/red"
        pair = PairReceipt.model_validate(
            {"run_id": f"arb-pair-{'a' * 12}-{'b' * 32}", "point": red, "commit": "a" * 40,
             "red_receipt": "arb-red-commit-" + "a" * 12 + "-" + "0" * 32,
             "red_verdict": "driven", "green_receipt": "arb-step-pairgreen-" + "0" * 32,
             "green_exit_status": 0, "verdict": "paired"}
        )  # fmt: skip
        request = InspectRequest(
            work_package=_REPAIR,
            order=_ORDER,
            point=red,
            model="opus",
            root=Path(self._dir.name).resolve().as_posix(),
            pair_receipt=pair,
        )
        # when the red witness is minted on the paused order
        minted = _raised(
            lambda: record_inspection_dispatch(
                self.catalog, self.ledger, request, input_digest=lambda: "d"
            )
        )
        # then it is admitted there, as the carried clearing is
        self.assertNotIsInstance(minted, Exception, msg=str(minted))
        self.assertEqual(_rows(self.path)[-1].get("subject"), red)

    def test_a_paused_order_whose_acceptance_carried_nothing_clears_nothing(self) -> None:
        """The ruling admits the tags the acceptance carried, not every tag of a paused order."""
        self.reset_without_carry()
        self.assert_clearance_refused("a tag's clearance is authorized on a commenced order")

    def booked_restoration(self) -> str:
        """Book a Restoration dispatch on the order, asserting it is admitted.

        Returns:
            The dispatch id, or "" after the failed assertion records the refusal.

        """
        booked: list[str] = []
        self.assertIsNone(_raised(lambda: booked.append(self.book("Restoration"))))
        return booked[0] if booked else ""

    def test_the_coordinators_own_block_on_a_paused_order_is_refused(self) -> None:
        """The ruling admits the block an out-of-position find books, and no other block."""
        self.pause()
        request = BlockRequest(
            trigger="operator-decision",
            work_package=_REPAIR,
            reason="stuck",
            next_action="rule on it",
            order=_ORDER,
        )
        raised = _raised(
            lambda: record_work_package_block(self.catalog, self.ledger, request, refutations={})
        )
        self.assertIsInstance(raised, WorkPackageLedgerError)
        # output-contract: the closed-order check refused it, not some earlier check
        self.assertIn(f"Order {_ORDER} is closed; it takes no block", str(raised))

    def test_a_repair_dispatch_does_not_ride_the_exit(self) -> None:
        """The ruling admits the Restoration that clears; a Repair dispatch hangs, never here."""
        self.pause()
        self.assertIsInstance(_raised(lambda: self.book("Repair")), WorkPackageLedgerError)

    def test_an_out_of_position_find_blocks_the_paused_order(self) -> None:
        """A find out of position books its block on the paused order,
        and once the operator rules the block off, the tag clears in position."""
        self.pause()
        self.authorize()
        restorer = self.booked_restoration()

        def clear(found: str, dispatch_id: str) -> object:
            return record_tag_clear(
                self.catalog,
                self.ledger,
                self.tag.tag_id,
                dispatch_id,
                found,
                stamped_id=dispatch_id,
                mx_session_id=_SESSION,
                read_refutations=_Refutations(),
            )

        held: list[object] = []
        self.assertIsNone(_raised(lambda: held.append(clear("advisory", restorer))))
        self.assertIsInstance(held[0], WorkPackageBlockedEvent)
        stop = held[0]
        assert isinstance(stop, WorkPackageBlockedEvent)
        # The clear books the tag discrepancy, its finder the restorer.
        self.assertEqual(
            (stop.trigger, stop.reach, stop.dispatch_id),
            ("tag-discrepancy", "surface", restorer),
        )
        # The coordinator authorizes the remedy, which clears nothing and
        # admits the Restoration dispatch and the clear on the stopped surface.
        remedy = UnblockRequest(work_package=_REPAIR, order=_ORDER, answer="remedy-authorized")
        self.assertIsNone(_raised(lambda: self.answered(remedy)))
        self.assertTrue(is_held(self.ledger, _REPAIR, _ORDER))
        again: list[object] = []
        self.assertIsNone(_raised(lambda: again.append(clear("off", self.booked_restoration()))))
        self.assertIsInstance(again[0], TagClearedEvent)
        corrected = UnblockRequest(
            work_package=_REPAIR, order=_ORDER, answer="tag-corrected", tags=(self.tag.tag_id,)
        )
        self.assertIsNone(_raised(lambda: self.answered(corrected)))
        self.assertFalse(is_held(self.ledger, _REPAIR, _ORDER))

    def answered(self, request: UnblockRequest) -> object:
        """Book the coordinator's answer, its mark the open MX session.

        Returns:
            The unblock booked.

        """
        return record_work_package_unblock(
            self.catalog, self.ledger, request, mx_session_id=_SESSION
        )

    def test_a_paused_orders_find_block_takes_no_exit(self) -> None:
        """The paused order's find block lifts with no exit; a stop is refused."""
        self.pause()
        self.authorize()
        restorer = self.booked_restoration()
        record_tag_clear(
            self.catalog,
            self.ledger,
            self.tag.tag_id,
            restorer,
            "advisory",
            stamped_id=restorer,
            mx_session_id=_SESSION,
            read_refutations=_Refutations(),
        )
        stop = UnblockRequest(
            work_package=_REPAIR,
            order=_ORDER,
            operator_text="stop it",
            attestor="g0",
            exit_taken="terminate",
        )
        raised = _raised(lambda: record_work_package_unblock(self.catalog, self.ledger, stop))
        self.assertIsInstance(raised, WorkPackageLedgerError)
        # output-contract: the refusal cites the ruling and names the answer with no exit
        self.assertIn("a stop on a closed order stops nothing", str(raised))
        self.assertIn("--answer remedy-authorized`", str(raised))
        self.assertTrue(is_held(self.ledger, _REPAIR, _ORDER))
        lift = UnblockRequest(work_package=_REPAIR, order=_ORDER, answer="remedy-authorized")
        self.assertIsNone(
            _raised(
                lambda: record_work_package_unblock(
                    self.catalog, self.ledger, lift, mx_session_id=_SESSION
                )
            )
        )

    def test_a_carry_closed_other_than_as_a_pause_clears_nothing(self) -> None:
        """The ruling admits a paused order alone; a carry seated as closed otherwise is not."""
        _ClearanceCase.setUp(self)
        carried = ({"tag_id": self.tag.tag_id, "discrepancy_id": "DSC-0001-carry"},)
        self.seat_move("commenced", "accepted", acceptance_ready=True, carried=carried)
        self.seat_move("accepted", "closed", decision="terminate", attestor="g0",
                       attestation_text="stop")  # fmt: skip
        self.assert_clearance_refused("a tag's clearance is authorized on a commenced order")

    def reset_without_carry(self) -> None:
        """A fresh ledger: the tag hung, the order seated accepted and paused with no carry."""
        _ClearanceCase.setUp(self)
        self.seat_move("commenced", "accepted", acceptance_ready=True)
        self.seat_move(
            "accepted",
            "closed",
            decision="pause",
            attestor="g0",
            attestation_text="pause it",
            revisit_condition="later",
        )


class FrozenClearanceTests(_HangCase):
    def test_a_tag_not_hung_is_refused(self) -> None:
        """Clearance follows a hang; an unhung tag isolates nothing to clear."""
        before = _rows(self.path)
        raised = _raised(
            lambda: record_tag_clearance(self.ledger, self.tag.tag_id, mx_session_id=_SESSION)
        )
        self.assertIsInstance(raised, TagOutError)
        self.assertIn(f"Tag {self.tag.tag_id} is not hung", str(raised))
        self.assertEqual(_rows(self.path), before)

    def test_a_frozen_orders_hung_tag_is_refused(self) -> None:
        """Before commencement no Restoration dispatch can clear it."""
        self.hang()
        record_dispatch_end(self.ledger, self.dispatch, "a-repair")
        before = _rows(self.path)
        raised = _raised(
            lambda: record_tag_clearance(self.ledger, self.tag.tag_id, mx_session_id=_SESSION)
        )
        self.assertIsInstance(raised, TagOutError)
        self.assertIn("Order RO-0001-import is frozen", str(raised))
        self.assertEqual(_rows(self.path), before)


class _ClearCase(_ClearanceCase):
    """The tag's clearance authorized and a Restoration dispatch booked on the commenced order."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.clearance = self.authorize()
        self.restorer = self.book("Restoration")
        self.reader = _Refutations()

    def clear(
        self,
        found: str = "off",
        dispatch_id: str | None = None,
        *,
        tag_id: str | None = None,
        stamped: str | None = _AS_NAMED,
        session: str | None = _SESSION,
    ) -> TagClearedEvent | WorkPackageBlockedEvent:
        dispatch_id = dispatch_id or self.restorer
        return record_tag_clear(
            self.catalog,
            self.ledger,
            tag_id or self.tag.tag_id,
            dispatch_id,
            found,
            stamped_id=dispatch_id if stamped == _AS_NAMED else stamped,
            mx_session_id=session,
            read_refutations=self.reader,
        )

    def assert_clear_refused(self, failed: str, act: Callable[[], object] | None = None) -> str:
        """Assert the clear is refused by the check named, and nothing is written.

        Returns:
            The refusal's text.

        """
        # output-contract: the refusal's what-failed part names the check that refused
        before = _rows(self.path)
        raised = _raised(act or self.clear)
        self.assertIsInstance(raised, TagOutError)
        self.assertIn(failed, str(raised))
        self.assertEqual(_rows(self.path), before)
        return str(raised)


class ClearTests(_ClearCase):
    def test_a_clear_in_position_books_the_clear_and_the_tag_reads_closed(self) -> None:
        """The clear records its dispatch, the position found, the
        coordinator's authorization and the holder; the cleared tag leaves the open log."""
        returned = self.clear("off")
        event = parse_typed_event(_rows(self.path)[-1])
        self.assertIsInstance(event, TagClearedEvent)
        assert isinstance(event, TagClearedEvent)
        self.assertEqual(returned, event)  # the row, its committed ts included (GHI #1420)
        self.assertEqual(
            (event.tag_id, event.order, event.work_package, event.dispatch_id),
            (self.tag.tag_id, _ORDER, _REPAIR, self.restorer),
        )
        self.assertEqual(
            (event.hanging_dispatch_id, event.position_found, event.authorized_by_session),
            (self.dispatch, "off", _SESSION),
        )
        self.assertEqual(event.mx_session_id, _SESSION)
        (tag,) = tag_log(self.ledger)
        self.assertFalse(tag.is_open)
        self.assertIsNotNone(tag.clear)
        self.assertEqual(open_tags(self.ledger), [])

    def test_a_cleared_tag_frees_its_surface_for_a_new_issue(self) -> None:
        """One tag-out per surface; the clear is how a hung tag lets go."""
        self.clear("off")
        self.initiate(_SPARE)
        self.move("opened", order="RO-0003-spare", operator_text="open the spare order")
        issued = self.issue(slug="stamp-again", order="RO-0003-spare")
        self.assertEqual(issued.surface_name, self.tag.surface_name)


class OutOfPositionTests(_ClearCase):
    def test_a_position_found_other_than_the_hung_one_blocks_the_order(self) -> None:
        """Found `on`, not `off`; the order is blocked, the tag stays hung."""
        returned = self.clear("on")
        rows = _rows(self.path)
        event = parse_typed_event(rows[-1])
        self.assertIsInstance(event, WorkPackageBlockedEvent)
        assert isinstance(event, WorkPackageBlockedEvent)
        self.assertEqual(returned.event, "work_package_blocked")
        self.assertEqual((event.work_package, event.order), (_REPAIR, _ORDER))
        self.assertNotIn("tag_cleared", [row["event"] for row in rows])
        (tag,) = tag_log(self.ledger)
        self.assertTrue(tag.is_open)
        self.assertIsNone(tag.clear)
        # The find's tag discrepancy is the coordinator's to resolve.
        self.assert_clear_refused("is blocked on the coordinator", lambda: self.clear("off"))

    def test_the_block_is_worded_by_the_runtime_from_the_tag_and_both_positions(self) -> None:
        """The reason and the decision owed come from the tag, never the caller."""
        event = self.clear("advisory")
        assert isinstance(event, WorkPackageBlockedEvent)
        # output-contract: the block names the tag, the surface, the hung and found positions
        for named in (
            self.tag.tag_id,
            self.tag.surface,
            "off",
            "advisory",
            "and the discrepancy goes to the Authorizing Officer",
        ):
            self.assertIn(named, event.reason)
        # The remedy is authorized on the order, then the stop cleared on the tag.
        on = f"unblock {_REPAIR} --order {_ORDER}"
        self.assertIn(f"{on} --answer remedy-authorized", event.next_operator_action)
        self.assertIn(
            f"{on} --answer tag-corrected --tag {self.tag.tag_id}", event.next_operator_action
        )

    def test_the_block_carries_the_acceptance_runtimes_refutations(self) -> None:
        """The block's counts are the runtime's, keyed by the order's frozen REQ."""
        event = record_tag_clear(
            self.catalog,
            self.ledger,
            self.tag.tag_id,
            self.restorer,
            "on",
            stamped_id=self.restorer,
            mx_session_id=_SESSION,
            read_refutations=_Refutations({"REQ-0001-stamp": 2}),
        )
        assert isinstance(event, WorkPackageBlockedEvent)
        self.assertEqual(event.refutations, {"REQ-0001-stamp@1": 2})

    def test_an_unreadable_acceptance_history_still_blocks_and_says_so(self) -> None:
        """The stop is booked whether or not the refutations could be read."""
        booked: list[object] = []
        raised = _raised(
            lambda: booked.append(
                record_tag_clear(
                    self.catalog,
                    self.ledger,
                    self.tag.tag_id,
                    self.restorer,
                    "on",
                    stamped_id=self.restorer,
                    mx_session_id=_SESSION,
                    read_refutations=_Refutations(unreadable=True),
                )
            )
        )
        self.assertIsNone(raised)
        (event,) = booked
        assert isinstance(event, WorkPackageBlockedEvent)
        self.assertEqual(event.refutations, {"REQ-0001-stamp@1": 0})
        # output-contract: the reason says the refutations were not counted
        self.assertIn("refutations not counted", event.reason)


class ClearReviewTests(_ClearCase):
    def test_a_blocked_orders_refusal_shows_though_the_restorer_has_ended(self) -> None:
        """The order's hold is the cause; a fresh dispatch could not book."""
        self.clear("on")
        record_dispatch_end(self.ledger, self.restorer, "a-restorer")
        refusal = self.assert_clear_refused("is blocked on the coordinator")
        self.assertNotIn("is not a live dispatch", refusal)

    def test_the_refutations_are_read_only_when_a_block_is_booked(self) -> None:
        """The counts are the block's; a clear or a refusal never reads them."""
        self.assert_clear_refused("is not one of", lambda: self.clear("open"))
        self.clear("off")
        self.assertEqual(self.reader.calls, [])

    def test_an_out_of_position_clear_reads_the_refutations_of_its_order(self) -> None:
        """The block's counts are read once, for the tag's order."""
        self.clear("on")
        self.assertEqual(self.reader.calls, [_ORDER])


class ClearRefusalTests(_ClearCase):
    def test_a_clear_with_no_mx_session_open_is_refused(self) -> None:
        """The open MX session holds the tag; with none, no holder."""
        for session in (None, "", "  "):
            with self.subTest(session=session):
                self.assert_clear_refused(
                    "No MX session is open", lambda s=session: self.clear(session=s)
                )

    def test_a_clear_not_stamped_with_the_dispatch_it_names_is_refused(self) -> None:
        """The clear is the named Restoration dispatch's own call."""
        # output-contract: the refusal's what-failed part says which stamp, if any, it read
        unstamped = "This call is not stamped with a dispatch id"
        for stamped, read in ((None, unstamped), ("D-00000000000000ff",
                              "This call is stamped with D-00000000000000ff")):  # fmt: skip
            with self.subTest(stamped=stamped):
                refusal = self.assert_clear_refused(
                    "a clear is the stamped call", lambda s=stamped: self.clear(stamped=s)
                )
                self.assertIn(read, refusal)

    def test_a_position_found_outside_the_ruled_set_is_refused(self) -> None:
        """Off, advisory, recording or on, nothing else."""
        self.assert_clear_refused("is not one of", lambda: self.clear("open"))

    def test_a_tag_the_ledger_does_not_hold_is_refused(self) -> None:
        self.assert_clear_refused(
            "is not issued in the ledger", lambda: self.clear(tag_id="TAG-0009-absent")
        )

    def test_a_tag_already_cleared_is_refused(self) -> None:
        """A tag is cleared once."""
        self.clear()
        self.assert_clear_refused("is already cleared")

    def test_a_voided_or_ended_clearing_dispatch_is_refused(self) -> None:
        """A dispatch over may do nothing."""
        record_dispatch_end(self.ledger, self.restorer, "a-restorer")
        self.assert_clear_refused("is not a live dispatch in the ledger (ended)")
        voided = self.book("Restoration")
        record_dispatch_void(self.ledger, _REPAIR, voided, "never spawned")
        self.assert_clear_refused("is not a live dispatch", lambda: self.clear(dispatch_id=voided))

    def test_a_clearing_dispatch_whose_role_is_not_restoration_is_refused(self) -> None:
        """The restoration position clears."""
        implementer = self.seat_dispatch("Implementer", _ORDER)
        self.assert_clear_refused(
            "a tag is cleared by a Restoration dispatch",
            lambda: self.clear(dispatch_id=implementer),
        )

    def test_a_restoration_dispatch_on_another_order_is_refused(self) -> None:
        """A craftsman dispatch acts on its own order's tags."""
        elsewhere = self.seat_dispatch("Restoration", "RO-0003-spare", _SPARE)
        self.assert_clear_refused(
            "is bound to RO-0003-spare", lambda: self.clear(dispatch_id=elsewhere)
        )

    def test_a_subagent_that_claimed_the_hanging_dispatch_is_refused_the_clear(self) -> None:
        """The subagent that hung the tag never clears it."""
        record_dispatch_claim(self.ledger, self.dispatch, "a-craftsman", "stamp")
        record_dispatch_claim(self.ledger, self.restorer, "a-craftsman", "stamp")
        refusal = self.assert_clear_refused("the one who hung a tag never clears it")
        # output-contract: the refusal names the subagent that claimed both dispatches
        self.assertIn("subagent a-craftsman", refusal)

    def test_distinct_subagents_on_the_two_dispatches_clear(self) -> None:
        """The refusal refuses only a shared claimant."""
        record_dispatch_claim(self.ledger, self.dispatch, "a-craftsman", "stamp")
        record_dispatch_claim(self.ledger, self.restorer, "a-restorer", "stamp")
        held: list[object] = []
        self.assertIsNone(_raised(lambda: held.append(self.clear())))  # the ruling
        self.assertIsInstance(held[0], TagClearedEvent)

    def test_an_order_not_commenced_is_refused(self) -> None:
        """A clear is made where the Restoration dispatch works."""
        self.seat_move("commenced", "accepted", acceptance_ready=True)
        self.assert_clear_refused("a tag's clear is made on a commenced order")

    def test_a_blocked_order_is_refused(self) -> None:
        """A blocked order's acts are held, its clears among them."""
        request = BlockRequest(
            trigger="operator-decision",
            work_package=_REPAIR,
            reason="stuck",
            next_action="rule on it",
            order=_ORDER,
        )
        record_work_package_block(self.catalog, self.ledger, request, refutations={})
        self.assert_clear_refused("is blocked on the operator")


class UnhungClearTests(_HangCase):
    def test_a_tag_not_hung_is_refused_the_clear(self) -> None:
        """A clear follows a hang; an unhung tag isolates nothing to clear."""
        before = _rows(self.path)
        raised = _raised(
            lambda: record_tag_clear(
                self.catalog,
                self.ledger,
                self.tag.tag_id,
                self.dispatch,
                "off",
                stamped_id=self.dispatch,
                mx_session_id=_SESSION,
                read_refutations=_Refutations(),
            )
        )
        self.assertIsInstance(raised, TagOutError)
        self.assertIn(f"Tag {self.tag.tag_id} is not hung", str(raised))
        self.assertEqual(_rows(self.path), before)


class UnauthorizedClearTests(_ClearanceCase):
    def test_a_tag_whose_clearance_is_not_authorized_is_refused(self) -> None:
        """Clearance authorized by the coordinator, then the clear."""
        restorer = self.book("Restoration")
        before = _rows(self.path)
        raised = _raised(
            lambda: record_tag_clear(
                self.catalog,
                self.ledger,
                self.tag.tag_id,
                restorer,
                "off",
                stamped_id=restorer,
                mx_session_id=_SESSION,
                read_refutations=_Refutations(),
            )
        )
        self.assertIsInstance(raised, TagOutError)
        self.assertIn("clearance is not authorized", str(raised))
        self.assertEqual(_rows(self.path), before)


class ClearanceLogTests(_ClearanceCase):
    def test_a_malformed_clearance_row_is_refused_with_its_void_not_a_crash(self) -> None:
        """The log is ledger events; a clearance row it cannot read stops it, named."""
        row = {"schema": "gzkit.ledger.v1", "event": "tag_clearance_authorized", "id": "TAG-7-bad"}
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({**row, "ts": "2026-11-18T00:00:00+00:00"}) + "\n")
        raised = _raised(lambda: tag_log(self.ledger))
        # output-contract: the refusal names the row's event and the void that recovers it
        self.assertIsInstance(raised, TagOutError)
        self.assertIn("ledger's tag_clearance_authorized row 'TAG-7-bad'", str(raised))
