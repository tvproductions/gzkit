"""One consolidated closing review on a drydock order (operator, 2026-12-23).

`docs/governance/harbor-pilotage-candidate-2026-10-15.md` § Division of labor: for the
remaining drydock paths one independent review at an order's end covers specification,
quality and adversarial evidence. An order outside that drydock keeps the three reviews.
"""

import json
import unittest
import uuid
from pathlib import Path
from typing import TYPE_CHECKING, override
from unittest import mock

from gzkit.acceptance import Proof
from gzkit.acceptance_context import acceptance_review_frame, build_review_context
from gzkit.acceptance_errors import ClosingReviewCoverageError, ClosingReviewTruncatedError
from gzkit.acceptance_execution import canonical_obligations, input_digest
from gzkit.acceptance_store import (
    acceptance_status,
    load_history,
    record_human_review,
    record_proof,
    record_review,
    resolve_brief,
)
from gzkit.commands.validate_cmd import dispatch_validator_scope
from gzkit.ledger import Ledger, LedgerEvent
from gzkit.mx import marker
from gzkit.mx.closing_review import RULED_RTS
from tests.commands.test_wp_acceptance import _receipt
from tests.commands.test_wp_order import _OrderCase
from tests.commands.test_wp_order_acceptance import _FOOTPRINT, _OrderAcceptance, _under
from tests.commands.test_wp_order_run import _ORDER, _PACKAGE

if TYPE_CHECKING:
    from gzkit.acceptance import Readiness

_REQ = "REQ-0001-stamp"
_SESSION = "session-1"


class _DrydockOrder(_OrderAcceptance):
    """The fixture's order, its package carried by the open drydock's RTS."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.open_drydock()
        self.init()

    def open_drydock(
        self, *, rts: str = RULED_RTS, carried: str = _PACKAGE, level: str = "drydock"
    ) -> None:
        # RTS-0001's record stays in the store after its drydock closes, so it is always held.
        records = [
            {
                "id": held,
                "why": "The structure is repaired.",
                "specification": {"contract": "docs/contract.md"},
                "packages": [carried],
            }
            for held in sorted({RULED_RTS, rts})
        ]
        Path("data/catalog/return_to_service.json").write_text(
            json.dumps({"_doc": "Fixture.", "return_to_service": records}), encoding="utf-8"
        )
        Ledger(Path(".gzkit/ledger.jsonl")).append(
            LedgerEvent(
                event="mx_session_opened",
                id=_SESSION,
                extra={
                    "session_id": _SESSION,
                    "reason": "repair",
                    "attestor": "g0",
                    "inspection_scope": [],
                    "rts": rts,
                },
            )
        )
        self.mark(rts=rts, level=level)

    def mark(self, **fields: object) -> None:
        payload = {"session_id": _SESSION, "level": "drydock", "rts": RULED_RTS, **fields}
        marker.write(marker.Marker.model_validate(payload), self.root)

    def closing(
        self, proof: Proof, *, covers: tuple[str, ...] = (_REQ,), **receipt: object
    ) -> None:
        """Import one accepted closing review covering *covers*."""
        base = _receipt(proof, "adversarial")
        review = json.loads(str(base["stdout_tail"]).strip("`json\n"))
        review["coverage"] = [
            {
                "obligation_id": req,
                "specification": "Its one criterion, met by src/stamp.py.",
                "quality": "One constant, tested where it is read.",
                "adversarial": "Removed the constant; the named test failed.",
            }
            for req in covers
        ]
        held = {**base, "stdout_tail": json.dumps(review), **receipt}
        record_review(self.root, _ORDER, _under(held, self.reviewer()))

    def status(self) -> Readiness:
        return acceptance_status(self.root, _ORDER, dispatch_scope=dispatch_validator_scope)

    def lacks(self) -> list[str]:
        """Name the review stages the order still lacks."""
        held = " ".join(self.status().blockers)
        return [s for s in ("spec", "quality", "adversarial") if f"accepted {s} review" in held]


class TestADrydockOrderClosesOnOneReview(_DrydockOrder):
    def test_one_accepted_closing_review_makes_the_order_ready(self) -> None:
        self.closing(self.proof())
        self.assertEqual((self.status().ready, self.status().blockers), (True, ()))

    def test_no_review_leaves_the_order_blocked(self) -> None:
        self.proof()
        self.assertIn(f"The nearest receipt leaves out {_REQ}", " ".join(self.status().blockers))

    def test_a_refuted_review_blocks_and_its_finding_stays_open(self) -> None:
        self.review(self.proof())
        status = self.status()
        self.assertFalse(status.ready)
        self.assertEqual(len(status.open_findings), 1)

    def test_a_finding_blocks_after_a_later_covered_approval(self) -> None:
        proof = self.proof()
        self.review(proof)
        self.closing(proof)
        self.assertFalse(self.status().ready)

    def test_an_approval_with_an_uncovered_requirement_is_refused(self) -> None:
        proof = self.proof()
        with self.assertRaises(ClosingReviewCoverageError) as refused:
            self.closing(proof, covers=())
        self.assertEqual(refused.exception.missing, [_REQ])
        self.assertEqual(load_history(self.root, _ORDER).reviews, [])

    def test_a_blank_part_is_refused(self) -> None:
        proof = self.proof()
        base = _receipt(proof, "adversarial")
        review = json.loads(str(base["stdout_tail"]).strip("`json\n"))
        parts = {"specification": "Met.", "quality": " ", "adversarial": "Tried."}
        review["coverage"] = [{"obligation_id": _REQ, **parts}]
        with self.assertRaisesRegex(ValueError, "is blank"):
            record_review(
                self.root,
                _ORDER,
                _under({**base, "stdout_tail": json.dumps(review)}, self.reviewer()),
            )

    def test_a_cut_receipt_is_refused(self) -> None:
        with self.assertRaises(ClosingReviewTruncatedError):
            self.closing(self.proof(), stdout_truncated=True)

    def test_a_long_review_reads_back_whole_from_the_ledger(self) -> None:
        self.closing(self.proof(), stderr_tail="x" * 20_000)
        held = load_history(self.root, _ORDER).reviews[-1]
        self.assertEqual([item.obligation_id for item in held.coverage], [_REQ])
        row = self.rows("acceptance_recorded")[-1]
        self.assertEqual(len(row["payload"]["stderr_tail"]), 20_000)

    def test_stage_two_keeps_its_two_reviews(self) -> None:
        self.closing(self.proof())
        status = acceptance_status(
            self.root, _ORDER, stage="stage2", dispatch_scope=dispatch_validator_scope
        )
        self.assertFalse(status.ready)

    def test_the_brief_asks_for_the_three_parts_of_every_requirement(self) -> None:
        self.proof()
        context = build_review_context(
            self.root, _ORDER, stage="stage4", dispatch_scope=dispatch_validator_scope
        )
        frame = "\n".join(acceptance_review_frame("adversarial", context.model_dump_json()))
        self.assertIn("the order's one closing review", frame)
        plain = context.model_copy(update={"closing_review": False}).model_dump_json()
        self.assertNotIn("one closing review", "\n".join(acceptance_review_frame("spec", plain)))


class TestOneReceiptClosesTheWholeOrder(_DrydockOrder):
    """Two requirements bound: one receipt covers and approves both, or the order waits."""

    _REQS = ("REQ-0001-stamp", "REQ-0002-seal")

    @override
    def setUp(self) -> None:
        _OrderCase.setUp(self)
        self.root = Path.cwd()
        store = Path("data/catalog/work_packages.json")
        held = json.loads(store.read_text(encoding="utf-8"))
        held["work_packages"][0]["modules"] = ["src/stamp.py"]
        store.write_text(json.dumps(held), encoding="utf-8")
        Path("src").mkdir(exist_ok=True)
        Path("src/stamp.py").write_text("STAMP = 1\n", encoding="utf-8")
        for slug in ("stamp", "seal"):
            self.wp("req", "new", _PACKAGE, "--slug", slug, "--statement", "It holds again.",
                    "--criterion", "an import|ok|a test", "--kind", "BEHAVIOR",
                    "--problem-report", "1301")  # fmt: skip
        self.new("import")
        baseline = [word for req in self._REQS for word in ("--baseline", f"{req}@1")]
        self.gz("freeze", _ORDER, *baseline, "--risk-note", "Touches the hook.",
                "--review-receipt", "review-01", "--evidence", "E")  # fmt: skip
        self.gz("commence", _ORDER, "--evidence", "tags", "--no-isolation", "Edits a doc.")
        self.init()

    def prove(self) -> tuple[Proof, ...]:
        """Record a new valid proof of each requirement, superseding any before it."""
        source = resolve_brief(self.root, _ORDER)
        proofs = tuple(
            Proof(
                id=f"proof-{uuid.uuid4().hex}",
                obligation_id=item.id,
                contract_digest=item.contract_digest,
                input_digest=input_digest(self.root, source),
                selectors=("tests.test_x.Case.test_y",),
                evidence='{"fixture":"synthetic"}',
                valid=True,
            )
            for item in canonical_obligations(self.root, source)
        )
        for proof in proofs:
            record_proof(self.root, _ORDER, proof)
        return proofs

    def receipt(self, *proofs: Proof, covered: bool = True, verdict: str = "accepted") -> None:
        """Import one closing review approving *proofs*, each covered unless told otherwise."""
        base = _receipt(proofs[0], "adversarial")
        review = json.loads(str(base["stdout_tail"]).strip("`json\n"))
        ids = [proof.id for proof in proofs]
        reqs = [proof.obligation_id for proof in proofs]
        review.update(obligation_ids=reqs, proof_ids=ids, accepted_proof_ids=ids, verdict=verdict)
        if covered:
            parts = {"specification": "Met.", "quality": "Plain.", "adversarial": "Held."}
            review["coverage"] = [{"obligation_id": req, **parts} for req in reqs]
        held = {**base, "stdout_tail": json.dumps(review)}
        record_review(self.root, _ORDER, _under(held, self.reviewer()))

    def test_two_partial_receipts_never_add_up(self) -> None:
        self.open_drydock()
        stamp, seal = self.prove()
        self.receipt(stamp)
        self.receipt(seal)
        status = self.status()
        self.assertFalse(status.ready)
        self.assertIn("approvals are not added up across receipts", " ".join(status.blockers))
        with mock.patch(_FOOTPRINT, return_value=None):
            self.accept(code=3)

    def test_a_complete_receipt_closes_after_partial_ones(self) -> None:
        self.open_drydock()
        proofs = self.prove()
        self.receipt(proofs[0])
        self.receipt(*proofs)
        self.assertEqual((self.status().ready, self.status().blockers), (True, ()))
        self.assertEqual(len(load_history(self.root, _ORDER).reviews), 2)

    def test_an_older_receipt_with_no_coverage_never_blocks_a_complete_one(self) -> None:
        self.open_drydock()
        proofs = self.prove()
        # As an import before the coverage rule recorded it.
        with mock.patch("gzkit.acceptance_store.refuse_uncovered_closing"):
            self.receipt(*proofs, covered=False)
        self.assertFalse(self.status().ready)
        self.receipt(*proofs)
        self.assertEqual((self.status().ready, self.status().blockers), (True, ()))
        self.assertEqual(len(load_history(self.root, _ORDER).reviews), 2)

    def test_a_finding_in_an_older_receipt_blocks_a_complete_one(self) -> None:
        self.open_drydock()
        proofs = self.prove()
        self.review(proofs[0])
        self.receipt(*proofs)
        status = self.status()
        self.assertEqual((status.ready, len(status.open_findings)), (False, 1))
        self.assertEqual(len(status.blockers), 1)

    def test_a_receipt_on_superseded_proof_closes_nothing(self) -> None:
        self.open_drydock()
        self.receipt(*self.prove())
        self.prove()
        self.assertFalse(self.status().ready)

    def test_a_refuted_receipt_closes_nothing_whatever_it_approves(self) -> None:
        self.open_drydock()
        self.receipt(*self.prove(), verdict="refuted")
        self.assertFalse(self.status().ready)

    def rule(self) -> None:
        """Record the operator's ruling on the findings and proofs as they stand."""
        record_human_review(
            self.root, _ORDER, attestor="g0", ruling="I accept it.",
            dispatch_scope=dispatch_validator_scope,
        )  # fmt: skip

    def test_the_operators_ruling_closes_what_an_independent_review_examined(self) -> None:
        self.open_drydock()
        proofs = self.prove()
        self.review(proofs[0])
        self.receipt(*proofs, verdict="refuted")
        self.assertFalse(self.status().ready)
        self.rule()
        status = self.status()
        self.assertEqual((status.ready, status.blockers, status.open_findings), (True, (), ()))

    def test_the_operators_ruling_holds_on_proof_run_again_after_the_review(self) -> None:
        self.open_drydock()
        self.receipt(*self.prove(), verdict="refuted")
        self.prove()
        self.rule()
        self.assertTrue(self.status().ready)

    def test_the_operators_ruling_stands_in_for_no_review(self) -> None:
        self.open_drydock()
        proofs = self.prove()
        self.rule()
        self.assertFalse(self.status().ready)
        # nor for one that left a requirement out
        self.receipt(proofs[0], verdict="refuted")
        self.rule()
        self.assertFalse(self.status().ready)

    def test_a_ruling_made_before_the_review_closes_nothing(self) -> None:
        self.open_drydock()
        proofs = self.prove()
        self.rule()
        self.receipt(*proofs, verdict="refuted")
        self.assertFalse(self.status().ready)

    def test_the_order_is_accepted_on_the_one_receipt_alone(self) -> None:
        self.open_drydock()
        self.receipt(*self.prove())
        with mock.patch(_FOOTPRINT, return_value=None):
            self.accept()
        self.assertEqual(self.state(), "accepted")
        stages = [review.stage for review in load_history(self.root, _ORDER).reviews]
        self.assertEqual(stages, ["adversarial"])


class TestEveryOtherOrderKeepsTheThreeReviews(_DrydockOrder):
    """Each case accepts one covered closing review; spec and quality stay owed."""

    @override
    def setUp(self) -> None:
        _OrderAcceptance.setUp(self)
        self.init()

    def assert_three_reviews(self) -> None:
        proof = self.proof()
        self.closing(proof)
        self.assertEqual(self.lacks(), ["spec", "quality"])
        for stage in ("spec", "quality"):
            self.review(proof, stage, "accepted")
        self.assertTrue(self.status().ready)

    def test_with_no_drydock_open(self) -> None:
        self.assert_three_reviews()

    def test_in_a_package_the_drydock_does_not_carry(self) -> None:
        self.open_drydock(carried="RP-0003-idle")
        self.assert_three_reviews()

    def test_under_another_drydock(self) -> None:
        self.open_drydock(rts="RTS-0002-next-check")
        self.assert_three_reviews()

    def test_at_the_hangar_level(self) -> None:
        self.open_drydock(level="hangar")
        self.assert_three_reviews()

    def test_while_the_exit_re_runs_the_guards(self) -> None:
        self.open_drydock()
        self.mark(exiting=True)
        self.assert_three_reviews()

    def test_under_a_marker_naming_the_drydock_its_ledger_does_not(self) -> None:
        self.open_drydock(rts="RTS-0002-next-check")
        self.mark(rts=RULED_RTS)
        self.assert_three_reviews()


if __name__ == "__main__":
    unittest.main()
