"""RP-11 Path 1, the ledger side: admission, REQ admission, approval and their recovery reads.

The operator's rulings of 2026-12-20: null to `queued` on the first admission only; an outcome
may enter `queued` with no REQs, approval requiring at least one; `catalog_req_admitted` is the
event for adding a REQ; admission books the authorized outcome and REQ set before either store
is written, so a recovery restores exactly it or stops; the approval is booked before the
`specification` field is written.
"""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override

from gzkit.catalog_ledger import (
    Admission,
    AdmissionGap,
    Approval,
    CatalogLedgerError,
    admission_gaps,
    book_admission,
    book_approval,
    book_req_admission,
    outcome_state,
    record_outcome_transition,
    stale_approvals,
    unapplied_approvals,
)
from gzkit.events import (
    CatalogReqAdmittedEvent,
    OutcomeSpecificationApprovedEvent,
    OutcomeTransitionedEvent,
    parse_typed_event,
)
from gzkit.ledger import Ledger, ledger_row
from gzkit.models.catalog import Catalog, CatalogReq, Criterion, Outcome, OutcomeSource
from tests.test_order_ledger import _raised

if TYPE_CHECKING:
    from collections.abc import Sequence

_OUT = "OUT-0001-intake"
_SPEC = "docs/design/outcomes/OUT-0001-intake.md"


def _outcome(specification: str | None = None) -> Outcome:
    return Outcome(
        id=_OUT,
        code="RQW1.1",
        capability="RQW1",
        source=OutcomeSource(door="operator", record="2026-12-20T09:00:00.000000+00:00"),
        modules=("src/gzkit/commands/catalog.py",),
        specification=specification,
        statement="The operator admits an outcome into the catalog.",
        owner="g0",
        user_facing=True,
        governed_by=(),
        depends_on=(),
        feature=None,
        retired=False,
    )


def _req(number: int, revision: int = 1) -> CatalogReq:
    return CatalogReq(
        id=f"REQ-{number:04d}-intake-{number}",
        specialization="catalog",
        member_of=_OUT,
        statement=f"Obligation {number}.",
        criteria=(Criterion(state_or_input="s", required_outcome="o", evidence="e"),),
        kind="BEHAVIOR",
        revision=revision,
        derives_from=(),
        applies_to=(),
        significant=False,
        decided_by=None,
    )


def _catalog(*reqs: CatalogReq, specification: str | None = None) -> Catalog:
    return Catalog(families=(), outcomes=(_outcome(specification),), reqs=reqs)


def _rows(path: Path) -> list[dict[str, object]]:
    """Read the acts booked, less each save's finish, which `test_catalog_finish` holds."""
    if not path.is_file():
        return []
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    return [row for row in rows if row["event"] != "catalog_write_finished"]


class _Case(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self._dir = TemporaryDirectory()
        self.path = Path(self._dir.name) / "ledger.jsonl"
        self.ledger = Ledger(self.path)

    @override
    def tearDown(self) -> None:
        self._dir.cleanup()

    def admit(self, *reqs: CatalogReq, then: object = None) -> Sequence[object]:
        return book_admission(
            self.ledger,
            lambda _reading: Admission(_outcome(), reqs, "the operator's word"),
            then=then or (lambda _admission: None),  # ty: ignore[invalid-argument-type]
        )

    def approve(
        self, catalog: Catalog, words: str = "approved", commit: str = "abc1234"
    ) -> Sequence[object]:
        asked = Approval(catalog, _OUT, _SPEC, commit, "g0", words)
        return book_approval(self.ledger, lambda _reading: asked, then=lambda _asked: None)


class BookCheckedActTests(_Case):
    """One act's rows land as one write, and the step after runs with them booked."""

    def test_a_failing_step_after_leaves_the_rows_booked(self) -> None:
        # given a step after the booking that fails
        def fail(_admission: Admission) -> None:
            msg = "disk full"
            raise OSError(msg)

        # when an admission of one REQ is booked with it
        raised = _raised(lambda: self.admit(_req(1), then=fail))
        # then the failure propagates and both rows stay booked
        self.assertIsInstance(raised, OSError)
        self.assertEqual(
            [row["event"] for row in _rows(self.path)],
            ["outcome_transitioned", "catalog_req_admitted"],
        )

    def test_a_refused_composition_books_nothing_and_runs_no_step(self) -> None:
        # given an outcome already admitted
        self.admit()
        ran: list[object] = []
        # when it is admitted again
        raised = _raised(lambda: self.admit(then=ran.append))
        # then it is refused, nothing more is booked and the step never runs
        self.assertIsInstance(raised, CatalogLedgerError)
        self.assertEqual(len(_rows(self.path)), 1)
        self.assertEqual(ran, [])


class AdmissionTests(_Case):
    def test_the_intake_carries_the_record_and_the_authorized_req_set(self) -> None:
        # given an outcome with two REQs
        # when it is admitted
        booked = self.admit(_req(1), _req(2))
        # then the intake moves null to queued carrying the record and the REQ ids
        intake, *admitted = (parse_typed_event(row) for row in _rows(self.path))
        assert isinstance(intake, OutcomeTransitionedEvent)
        self.assertEqual((intake.from_state, intake.to_state), (None, "queued"))
        self.assertEqual(intake.record, _outcome().model_dump(mode="json"))
        self.assertEqual(intake.reqs, ("REQ-0001-intake-1", "REQ-0002-intake-2"))
        self.assertTrue(all(isinstance(event, CatalogReqAdmittedEvent) for event in admitted))
        self.assertEqual(len(booked), 3)
        self.assertEqual(outcome_state(self.ledger, _OUT), ("queued", None))

    def test_an_outcome_is_admitted_with_no_req_as_an_explicit_empty_set(self) -> None:
        # given an outcome with no REQ
        # when it is admitted
        self.admit()
        # then the intake names an empty REQ set, not an absent one
        (row,) = _rows(self.path)
        self.assertEqual(row["reqs"], [])

    def test_a_second_intake_is_refused(self) -> None:
        # given an admitted outcome
        self.admit()
        # when it is admitted again
        raised = _raised(self.admit)
        # then the second intake is refused
        self.assertIsInstance(raised, CatalogLedgerError)
        self.assertEqual(len(_rows(self.path)), 1)

    def test_a_req_of_another_outcome_is_refused(self) -> None:
        # given a REQ that belongs to another outcome
        stray = _req(1).model_copy(update={"member_of": "OUT-0002-other"})
        # when it is admitted with this outcome
        raised = _raised(lambda: self.admit(stray))
        # then the admission is refused
        self.assertIsInstance(raised, CatalogLedgerError)
        self.assertEqual(_rows(self.path), [])

    def test_the_intake_shape_is_held_by_the_event_model(self) -> None:
        base = {
            "event": "outcome_transitioned",
            "id": _OUT,
            "outcome": _OUT,
            "evidence": "e",
        }
        for shape in (
            {"from_state": None, "to_state": "designing", "record": {"id": _OUT}, "reqs": []},
            {"from_state": None, "to_state": "queued"},
            {"from_state": "queued", "to_state": "designing", "record": {"id": _OUT}},
            {"from_state": None, "to_state": "queued", "record": {"id": "OUT-0009-x"}, "reqs": []},
        ):
            with self.subTest(shape=shape):
                # given an intake shape the rulings refuse
                # when the event model reads it
                raised = _raised(lambda shape=shape: parse_typed_event({**base, **shape}))
                # then it is refused
                self.assertIsInstance(raised, ValueError)


class ReqAdmissionTests(_Case):
    def admit_req(self, req: CatalogReq) -> Sequence[object]:
        return book_req_admission(self.ledger, lambda _reading: req, then=lambda _req: None)

    def test_a_req_is_admitted_into_an_admitted_outcome(self) -> None:
        # given an outcome admitted with no REQ
        self.admit()
        # when a REQ is admitted into it
        self.admit_req(_req(1))
        # then its admission carries its record
        event = parse_typed_event(_rows(self.path)[-1])
        assert isinstance(event, CatalogReqAdmittedEvent)
        self.assertEqual(event.record, _req(1).model_dump(mode="json"))

    def test_a_req_without_an_admitted_outcome_or_admitted_twice_is_refused(self) -> None:
        # given no admitted outcome
        # when a REQ is admitted
        orphan = _raised(lambda: self.admit_req(_req(1)))
        # then it is refused
        self.assertIsInstance(orphan, CatalogLedgerError)
        # given the outcome admitted with the REQ
        self.admit(_req(1))
        # when the REQ is admitted again
        twice = _raised(lambda: self.admit_req(_req(1)))
        # then it is refused
        self.assertIsInstance(twice, CatalogLedgerError)
        self.assertEqual(len(_rows(self.path)), 2)


class ApprovalTests(_Case):
    def designing(self, *reqs: CatalogReq) -> Catalog:
        self.admit(*reqs)
        catalog = _catalog(*reqs)
        record_outcome_transition(catalog, self.ledger, _OUT, "designing", evidence="e")
        return catalog

    def test_a_first_approval_books_the_approval_and_the_move_citing_it(self) -> None:
        # given a designing outcome with one REQ
        catalog = self.designing(_req(1, revision=2))
        # when its specification is approved
        self.approve(catalog, words="I approve it")
        # then the approval records the REQ set and words, and the move into specified cites it
        approval, move = (parse_typed_event(row) for row in _rows(self.path)[-2:])
        assert isinstance(approval, OutcomeSpecificationApprovedEvent)
        assert isinstance(move, OutcomeTransitionedEvent)
        self.assertEqual(approval.reqs, ("REQ-0001-intake-1@2",))
        self.assertEqual(approval.operator_text, "I approve it")
        self.assertEqual((move.from_state, move.to_state), ("designing", "specified"))
        self.assertIn("outcome_specification_approved", move.evidence)

    def test_a_renewal_books_the_approval_alone(self) -> None:
        # given a specified outcome whose REQ set then grows
        catalog = self.designing(_req(1))
        self.approve(catalog)
        grown = _catalog(_req(1), _req(2))
        # when it is approved again
        booked = self.approve(grown, commit="def5678")
        # then only the approval is booked and the state stays specified
        self.assertEqual(len(booked), 1)
        self.assertIsInstance(booked[0], OutcomeSpecificationApprovedEvent)
        self.assertEqual(outcome_state(self.ledger, _OUT), ("specified", None))

    def test_an_approval_needs_a_req_words_a_designing_state_and_a_change(self) -> None:
        # given a designing outcome with no REQ
        bare = self.designing()
        # when it is approved
        no_req = _raised(lambda: self.approve(bare))
        # then it is refused: approval needs at least one REQ (2026-12-20)
        self.assertIsInstance(no_req, CatalogLedgerError)
        catalog = _catalog(_req(1))
        # when it is approved with empty words
        no_words = _raised(lambda: self.approve(catalog, words=" "))
        # then it is refused
        self.assertIsInstance(no_words, CatalogLedgerError)
        # when it is approved, then approved again unchanged
        self.approve(catalog)
        repeat = _raised(lambda: self.approve(catalog))
        # then the repeat is refused
        self.assertIsInstance(repeat, CatalogLedgerError)

    def test_a_queued_outcome_is_not_approved(self) -> None:
        # given a queued outcome with a REQ
        self.admit(_req(1))
        # when it is approved
        raised = _raised(lambda: self.approve(_catalog(_req(1))))
        # then it is refused
        self.assertIsInstance(raised, CatalogLedgerError)


class RecoveryReadTests(_Case):
    def test_a_finished_admission_has_no_gap(self) -> None:
        # given an admission whose store holds its records
        self.admit(_req(1))
        # when the gaps are read
        gaps = admission_gaps(_catalog(_req(1)), self.ledger)
        # then there is none
        self.assertEqual(gaps, [])

    def test_an_unfinished_admission_names_what_the_store_lacks(self) -> None:
        # given an admission of two REQs whose store holds only the outcome
        self.admit(_req(1), _req(2))
        # when the gaps are read
        gaps = admission_gaps(_catalog(), self.ledger)
        # then the two REQs are missing
        self.assertEqual(
            gaps, [AdmissionGap(_OUT, ("REQ-0001-intake-1", "REQ-0002-intake-2"), (), ())]
        )

    def test_a_record_held_otherwise_while_unfinished_is_divergent(self) -> None:
        # given an admission of two REQs, one missing and the other changed by hand
        self.admit(_req(1), _req(2))
        changed = _req(1).model_copy(update={"statement": "Another obligation."})
        # when the gaps are read
        gaps = admission_gaps(_catalog(changed), self.ledger)
        # then the admission is unfinished: one missing, one divergent
        self.assertEqual(
            gaps, [AdmissionGap(_OUT, ("REQ-0002-intake-2",), ("REQ-0001-intake-1",), ())]
        )

    def test_edits_after_a_finished_admission_are_no_gap(self) -> None:
        """The Path 1 review: record content after admission belongs to the edit rules."""
        # given a finished admission whose REQ is then revised and decided, and whose
        # outcome takes another module and its approved specification
        self.admit(_req(1))
        revised = _req(1, revision=2).model_copy(update={"decided_by": "ADR-0001-x"})
        outcome = _outcome(_SPEC).model_copy(update={"modules": ("src/", "docs/")})
        catalog = Catalog(families=(), outcomes=(outcome,), reqs=(revised,))
        # when the gaps are read
        gaps = admission_gaps(catalog, self.ledger)
        # then none is reported
        self.assertEqual(gaps, [])

    def test_an_authorized_req_with_no_admitted_record_is_unestablished(self) -> None:
        # given an intake naming a REQ the ledger holds no admitted record of
        intake = parse_typed_event(
            {
                "event": "outcome_transitioned",
                "id": _OUT,
                "outcome": _OUT,
                "to_state": "queued",
                "evidence": "e",
                "record": _outcome().model_dump(mode="json"),
                "reqs": ["REQ-0001-intake-1"],
            }
        )
        self.ledger.append_many([ledger_row(intake)])
        # when the gaps are read
        gaps = admission_gaps(_catalog(), self.ledger)
        # then the REQ is unestablished, not presumed absent
        self.assertEqual(gaps[0].unestablished, ("REQ-0001-intake-1",))

    def test_an_approved_outcome_whose_field_is_written_has_no_admission_gap(self) -> None:
        # given an admitted outcome whose specification field the approval then wrote
        self.admit(_req(1))
        # when the gaps are read against the store holding the written field
        gaps = admission_gaps(_catalog(_req(1), specification=_SPEC), self.ledger)
        # then the field governed by the approval is no divergence from the admission
        self.assertEqual(gaps, [])

    def test_an_approval_not_applied_and_a_stale_one_are_named(self) -> None:
        # given an approved outcome whose field was never written
        self.admit(_req(1))
        catalog = _catalog(_req(1))
        record_outcome_transition(catalog, self.ledger, _OUT, "designing", evidence="e")
        self.approve(catalog)
        # when the approvals are read against the store
        unapplied = unapplied_approvals(catalog, self.ledger)
        applied = unapplied_approvals(_catalog(_req(1), specification=_SPEC), self.ledger)
        stale = stale_approvals(_catalog(_req(1), _req(2), specification=_SPEC), self.ledger)
        # then the field is unapplied until written, and a grown REQ set is stale
        self.assertEqual(unapplied, [_OUT])
        self.assertEqual(applied, [])
        self.assertEqual(stale, [_OUT])


if __name__ == "__main__":
    unittest.main()
