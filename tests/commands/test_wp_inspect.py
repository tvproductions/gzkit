"""`gz wp inspect` and the inspection before commencement, through the CLI (RP-12 O6 task 2).

A tag hung on a frozen order owes its hanging point (ruling 242); `gz wp inspect` mints
the QAI dispatch and prints its brief (rulings 236, 245 and 246); the frozen order's
acceptance admits the inspection alone (ruling 248), and the signed point lets the order
commence (ruling 243).
"""

import json
import unittest
from pathlib import Path
from typing import override

from gzkit.acceptance import Proof
from gzkit.acceptance_errors import AcceptanceBeforeCommencementError
from gzkit.acceptance_store import record_human_review, record_proof, record_review
from gzkit.cli import main
from gzkit.commands.validate_cmd import dispatch_validator_scope
from tests.commands.test_wp_acceptance import _receipt
from tests.commands.test_wp_order_acceptance import _under
from tests.commands.test_wp_tag import _HungTagCase
from tests.mx.inspected import inspection_receipt
from tests.test_order_ledger import _raised

_PACKAGE, _ORDER, _TAG = "RP-0001-stamp", "RO-0001-import", "TAG-0001-stamp-hook"
_POINT = f"{_TAG}/hang"


class _FrozenHungCase(_HungTagCase):
    """The tag hung on the frozen order by its Repair dispatch's stamped call."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.stamp_as(self.dispatch)
        self.assertEqual(self.hang(_TAG, "--dispatch", self.dispatch)[0], 0)
        self.unstamp()

    def wp(self, *args: str, code: int = 0) -> str:
        result = self.runner.invoke(main, ["wp", *args])
        self.assertEqual(result.exit_code, code, result.output)
        return result.output

    def inspect(self, *extra: str, code: int = 0) -> str:
        words = ("--order", _ORDER, "--point", _POINT, "--model", "m", *extra)
        return self.wp("inspect", _PACKAGE, *words, code=code)

    def rows(self, event: str) -> list[dict[str, object]]:
        lines = (Path(".gzkit") / "ledger.jsonl").read_text(encoding="utf-8").splitlines()
        return [row for row in map(json.loads, lines) if row["event"] == event]


class InspectCli(_FrozenHungCase):
    def test_the_verb_books_the_qai_dispatch_and_prints_its_brief(self) -> None:
        payload = json.loads(self.inspect("--json"))
        booked = self.rows("work_package_dispatched")[-1]
        self.assertEqual((booked["role"], booked["subject"]), ("QAI", _POINT))
        self.assertEqual(payload["dispatch_id"], booked["dispatch_id"])
        self.assertTrue(payload["brief"].startswith(f"GZKIT-DISPATCH: {booked['dispatch_id']}"))

    def test_a_point_not_owed_exits_3_and_books_nothing(self) -> None:
        before = len(self.rows("work_package_dispatched"))
        self.wp("inspect", _PACKAGE, "--order", _ORDER, "--point", f"{_TAG}/clear",
                "--model", "m", code=3)  # fmt: skip
        self.assertEqual(len(self.rows("work_package_dispatched")), before)

    def test_an_unreadable_pair_receipt_exits_1_and_books_nothing(self) -> None:
        """Ruling 274: the command reads the pair from disk before the writer (O6 finding 19)."""
        # given a --pair-receipt naming no file
        before = len(self.rows("work_package_dispatched"))
        # when the verb is run with it
        output = self.inspect("--pair-receipt", "no-such-pair.json", code=1)
        # then it is refused as no readable pair receipt, and nothing is booked
        self.assertIn("is no readable pair receipt", " ".join(output.split()))
        self.assertEqual(len(self.rows("work_package_dispatched")), before)

    def test_a_pair_receipt_its_runs_contradict_exits_1_and_books_nothing(self) -> None:
        """Ruling 274: a pair is believed only where its runs' receipts agree (finding 19)."""
        # given a well-formed pair receipt whose red and green receipts were never written
        pair = {
            "schema": "gzkit.arb.pair_receipt.v1", "timestamp_utc": "2026-12-03T00:00:00Z",
            "git": {"commit": "a" * 40, "branch": None, "dirty": False},
            "run_id": f"arb-pair-{'a' * 12}-{'b' * 32}", "point": f"{_TAG}/red",
            "commit": "a" * 40, "red_receipt": f"arb-red-commit-{'a' * 12}-{'0' * 32}",
            "red_verdict": "driven", "green_receipt": f"arb-step-pairgreen-{'0' * 32}",
            "green_exit_status": 0, "verdict": "paired",
        }  # fmt: skip
        Path("pair.json").write_text(json.dumps(pair), encoding="utf-8")
        before = len(self.rows("work_package_dispatched"))
        # when the verb is run with it
        output = self.inspect("--pair-receipt", "pair.json", code=1)
        # then it is refused as contradicted by its runs, and nothing is booked
        self.assertIn("is contradicted by its runs", " ".join(output.split()))
        self.assertEqual(len(self.rows("work_package_dispatched")), before)

    def test_the_point_and_model_are_required(self) -> None:
        self.wp("inspect", _PACKAGE, "--order", _ORDER, "--model", "m", code=2)


class InspectionBeforeCommencement(_FrozenHungCase):
    @override
    def setUp(self) -> None:
        super().setUp()
        self.wp("acceptance", _ORDER, "init", "--author", "implementer-session")

    def import_inspection(self) -> object:
        payload = json.loads(self.inspect("--json"))
        envelope = json.loads(
            next(line for line in payload["brief"].splitlines() if line.startswith("{"))
        )
        receipt = _under(inspection_receipt(envelope["input_digest"]), payload["dispatch_id"])
        return _raised(lambda: record_review(Path.cwd(), _ORDER, receipt))

    def test_commencement_is_refused_until_the_hanging_point_is_inspected(self) -> None:
        """Ruling 243: the refusal names the point and the verb that mints its inspection."""
        output = " ".join(self.wp("order", "commence", _ORDER, "--evidence", "E", code=3).split())
        self.assertIn(_POINT, output)
        self.assertIn("gz wp inspect", output)

    def test_the_frozen_orders_inspection_signs_the_point_and_it_commences(self) -> None:
        """Rulings 243 and 248: the inspection is imported before the work, then it commences."""
        self.assertIsNone(self.import_inspection())
        booked = self.rows("acceptance_recorded")[-1]
        self.assertEqual((booked["check_tier"], booked["point"]), ("inspection", _POINT))
        self.wp("order", "commence", _ORDER, "--evidence", "E")

    def test_the_frozen_orders_acceptance_refuses_a_proof_and_a_second_person_review(self) -> None:
        """Ruling 248: a proof, a second-person review and a human review wait on commencement."""
        proof = Proof.model_construct(obligation_id="REQ-0001-stamp", input_digest="d", id="p-1")
        self.assertIsInstance(
            _raised(lambda: record_proof(Path.cwd(), _ORDER, proof)),
            AcceptanceBeforeCommencementError,
        )
        review = _receipt(proof, "spec", verdict="accepted")
        self.assertIsInstance(
            _raised(lambda: record_review(Path.cwd(), _ORDER, review)),
            AcceptanceBeforeCommencementError,
        )
        human = _raised(
            lambda: record_human_review(
                Path.cwd(),
                _ORDER,
                attestor="g0",
                ruling="r",
                dispatch_scope=dispatch_validator_scope,
            )
        )
        self.assertIsInstance(human, AcceptanceBeforeCommencementError)
        self.assertEqual(
            [row["record_type"] for row in self.rows("acceptance_recorded")], ["contract"]
        )


if __name__ == "__main__":
    unittest.main()
