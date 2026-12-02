"""The red-green pair `gz arb pair` writes (RP-12 O6 task 4, rulings 267, 270, 272 and 274).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: a code control is accepted on
one red-green pair over the commit that restores it, the red run every hunk killed and
the green run the commit's own tests passing on its own tree (ruling 274). Each run has
its own receipt, and the pair receipt names the point, the commit, both receipts and its
verdict. The red run is handed in; the green run is a fake here.
"""

import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override
from unittest import mock

import jsonschema

from gzkit.arb.pair_reporter import (
    PAIR_SCHEMA_ID,
    pair_receipt_contradictions,
    pair_verdict,
    read_pair_receipt,
    run_pair,
)
from gzkit.commands.arb import arb_pair_cmd
from gzkit.commit_witness import CommitWitness

_COMMIT = "a" * 40
_POINT = "TAG-01-stamp-hook/red"
_SCHEMA = json.loads(
    (
        Path(__file__).resolve().parents[1] / "data" / "schemas" / "arb_pair_receipt.schema.json"
    ).read_text(encoding="utf-8")
)


class _Green:
    """A fake green run: records its call and returns the exit it was given."""

    def __init__(self, exit_status: int) -> None:
        self.exit_status = exit_status
        self.calls: list[tuple[str, list[str]]] = []

    def __call__(self, project_root: Path, commit: str, modules: list[str]) -> tuple[int, str]:
        self.calls.append((commit, modules))
        return self.exit_status, "Ran 2 tests\n\nOK\n"


class PairVerdictTests(unittest.TestCase):
    def test_only_a_driven_red_and_a_passing_green_pair(self) -> None:
        for red, green, expected in (
            ("driven", 0, "paired"),
            ("driven", 1, "unpaired"),
            ("driven", None, "unpaired"),
            ("undriven", 0, "unpaired"),
            ("inconclusive", 0, "unpaired"),
            ("no-tests", None, "unpaired"),
        ):
            with self.subTest(red=red, green=green):
                self.assertEqual(pair_verdict(red, green), expected)


class _ReceiptsCase(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.receipts = self.root / "receipts"
        self.enterContext(
            mock.patch.dict(os.environ, {"GZKIT_ARB_RECEIPTS_ROOT": self.receipts.as_posix()})
        )

    def receipt(self, run_id: str) -> dict[str, object]:
        return json.loads((self.receipts / f"{run_id}.json").read_text(encoding="utf-8"))


class RunPairTests(_ReceiptsCase):
    def test_a_driven_commit_whose_tests_pass_writes_a_paired_receipt(self) -> None:
        witness = CommitWitness(commit=_COMMIT, test_modules=["tests.test_x"], verdict="driven")
        green = _Green(0)
        pair, payload = run_pair(self.root, _POINT, witness, "arb-red-commit-r", green=green)
        self.assertEqual(pair.verdict, "paired")
        self.assertEqual(green.calls, [(_COMMIT, ["tests.test_x"])])
        written = self.receipt(pair.run_id)
        self.assertEqual(written, payload)
        self.assertEqual(
            (written["schema"], written["point"], written["red_receipt"]),
            (PAIR_SCHEMA_ID, _POINT, "arb-red-commit-r"),
        )
        green_receipt = self.receipt(str(pair.green_receipt))
        self.assertEqual(green_receipt["exit_status"], 0)

    def test_a_failing_green_run_leaves_the_pair_unpaired(self) -> None:
        witness = CommitWitness(commit=_COMMIT, test_modules=["tests.test_x"], verdict="driven")
        pair, _ = run_pair(self.root, _POINT, witness, "arb-red-commit-r", green=_Green(1))
        self.assertEqual((pair.verdict, pair.green_exit_status), ("unpaired", 1))

    def test_a_commit_touching_no_test_module_runs_no_green(self) -> None:
        witness = CommitWitness(commit=_COMMIT, verdict="no-tests")
        green = _Green(0)
        pair, _ = run_pair(self.root, _POINT, witness, "arb-red-commit-r", green=green)
        self.assertEqual(green.calls, [])
        self.assertEqual((pair.verdict, pair.green_receipt), ("unpaired", None))


class ReadPairReceiptTests(_ReceiptsCase):
    def test_a_written_receipt_reads_back(self) -> None:
        witness = CommitWitness(commit=_COMMIT, test_modules=["tests.test_x"], verdict="driven")
        pair, payload = run_pair(self.root, _POINT, witness, "arb-red-commit-r", green=_Green(0))
        self.assertEqual(read_pair_receipt(payload), pair)

    def test_another_schema_is_refused(self) -> None:
        for payload in ({"schema": "gzkit.arb.step_receipt.v1"}, [], None):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                read_pair_receipt(payload)


class PairReceiptTrustTests(_ReceiptsCase):
    """Ruling 274: a pair receipt is believed only where its runs' receipts agree with it."""

    def written(self, red_verdict: str = "driven", green: int = 0) -> dict[str, object]:
        witness = CommitWitness(commit=_COMMIT, test_modules=["tests.test_x"], verdict="driven")
        red = {
            "schema": "gzkit.arb.red_commit_receipt.v1",
            "run_id": "arb-red-commit-r",
            "commit": _COMMIT,
            "verdict": red_verdict,
        }
        self.receipts.mkdir(parents=True, exist_ok=True)
        (self.receipts / "arb-red-commit-r.json").write_text(json.dumps(red), "utf-8")
        _, payload = run_pair(self.root, _POINT, witness, "arb-red-commit-r", green=_Green(green))
        return payload

    def test_a_stated_verdict_its_runs_do_not_derive_is_refused(self) -> None:
        payload = {**self.written(), "red_verdict": "undriven"}
        with self.assertRaises(ValueError):
            read_pair_receipt(payload)

    def test_a_red_verdict_outside_the_witness_set_is_refused(self) -> None:
        payload = {**self.written(), "red_verdict": "killed-mostly", "verdict": "unpaired"}
        with self.assertRaises(ValueError):
            read_pair_receipt(payload)

    def test_a_green_run_half_recorded_is_refused(self) -> None:
        # given a status with no receipt (verdict still derived) and a receipt with no status
        no_receipt = {**self.written(), "green_receipt": None}
        no_status = {**self.written(), "green_exit_status": None, "verdict": "unpaired"}
        for payload in (no_receipt, no_status):
            with self.subTest(green_receipt=payload["green_receipt"]):
                # when the receipt is read, and checked against its schema
                # then both refuse it: a green run is recorded whole or not at all
                with self.assertRaises(ValueError):
                    read_pair_receipt(payload)
                with self.assertRaises(jsonschema.ValidationError):
                    jsonschema.validate(payload, _SCHEMA)

    def test_a_green_run_recorded_whole_or_not_at_all_is_admitted(self) -> None:
        # given a pair whose green ran and one whose commit touched no test module
        ran = self.written()
        witness = CommitWitness(commit=_COMMIT, verdict="no-tests")
        _, skipped = run_pair(self.root, _POINT, witness, "arb-red-commit-r", green=_Green(0))
        for payload in (ran, skipped):
            with self.subTest(green_receipt=payload["green_receipt"]):
                # when each is read and checked against its schema
                pair = read_pair_receipt(payload)
                jsonschema.validate(payload, _SCHEMA)
                # then each reads back with its green fields as written
                self.assertEqual(pair.green_receipt, payload["green_receipt"])

    def test_a_pair_whose_receipts_agree_has_no_contradiction(self) -> None:
        pair = read_pair_receipt(self.written())
        self.assertEqual(pair_receipt_contradictions(pair, self.root), [])

    def test_a_missing_or_disagreeing_red_receipt_is_a_contradiction(self) -> None:
        pair = read_pair_receipt(self.written(red_verdict="undriven"))
        found = pair_receipt_contradictions(pair, self.root)
        self.assertEqual(len(found), 1)
        self.assertIn("undriven", found[0])
        (self.receipts / "arb-red-commit-r.json").unlink()
        self.assertIn("arb-red-commit-r", pair_receipt_contradictions(pair, self.root)[0])

    def test_a_green_receipt_disagreeing_on_its_exit_is_a_contradiction(self) -> None:
        pair = read_pair_receipt(self.written())
        green = self.receipts / f"{pair.green_receipt}.json"
        payload = json.loads(green.read_text(encoding="utf-8"))
        green.write_text(json.dumps({**payload, "exit_status": 1}), "utf-8")
        found = pair_receipt_contradictions(pair, self.root)
        self.assertEqual(len(found), 1)
        self.assertIn("exit", found[0])


class ArbPairCommandTests(unittest.TestCase):
    def test_a_point_that_is_no_red_witness_exits_1(self) -> None:
        """The refusal comes before any run.

        The runner is patched so a mutant that drops the refusal cannot start a real red
        run of this repository from inside one: that recursion forked hundreds of test
        processes when `gz arb pair` swept this module's own commit (2026-12-02).
        """
        for point in ("TAG-01-stamp-hook/hang", "ORD-01-import/final", "not-a-point"):
            with (
                self.subTest(point=point),
                mock.patch("gzkit.commands.arb.run_commit_witness") as run,
            ):
                self.assertEqual(arb_pair_cmd(commit="HEAD", point=point, quiet=True), 1)
                run.assert_not_called()

    def test_a_skill_or_rule_red_point_exits_1_before_any_run(self) -> None:
        """Ruling 270: a skill's or rule's pair is RP-13's self-test receipt, not a code pair."""
        for point in ("ORD-01-import/red/rule:mx-mode", "ORD-01-import/red/skill:gz-wp"):
            with (
                self.subTest(point=point),
                mock.patch("gzkit.commands.arb.run_commit_witness") as run,
            ):
                self.assertEqual(arb_pair_cmd(commit="HEAD", point=point, quiet=True), 1)
                run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
