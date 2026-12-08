"""The red-green pair `gz arb pair` writes (RP-12 O6 task 4, rulings 267, 270, 272 and 274).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: a code control is accepted on
one red-green pair over the commit that restores it, the red run every hunk killed and
the green run the commit's own tests passing on its own tree (ruling 274). Each run has
its own receipt, and the pair receipt names the point, the commit, both receipts and its
verdict. The red run is handed in; the green run is a fake here.
"""

import io
import json
import os
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override
from unittest import mock

import jsonschema

from gzkit.arb.pair_reporter import (
    GREEN_RECEIPT_PATTERN,
    PAIR_SCHEMA_ID,
    RED_RECEIPT_PATTERN,
    _receipt,
    pair_receipt_contradictions,
    pair_verdict,
    read_pair_receipt,
    run_pair,
)
from gzkit.commands.arb import _pair_recovery, arb_pair_cmd
from gzkit.commit_witness import CommitWitness
from gzkit.events import INSPECTION_POINT_PATTERN

_COMMIT = "a" * 40
_POINT = "TAG-0001-stamp-hook/red"
_RED = "arb-red-commit-" + "a" * 12 + "-" + "0" * 32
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


class _TimedOutGreen:
    """A fake green run that passes the test-run bound."""

    def __call__(self, project_root: Path, commit: str, modules: list[str]) -> tuple[int, str]:
        raise subprocess.TimeoutExpired(cmd="unittest", timeout=1)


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
        pair, payload = run_pair(self.root, _POINT, witness, _RED, green=green)
        self.assertEqual(pair.verdict, "paired")
        self.assertEqual(green.calls, [(_COMMIT, ["tests.test_x"])])
        written = self.receipt(pair.run_id)
        self.assertEqual(written, payload)
        self.assertEqual(
            (written["schema"], written["point"], written["red_receipt"]),
            (PAIR_SCHEMA_ID, _POINT, _RED),
        )
        green_receipt = self.receipt(str(pair.green_receipt))
        self.assertEqual(green_receipt["exit_status"], 0)

    def test_the_green_receipt_records_the_commit_it_tested(self) -> None:
        # given a driven commit whose tests run green
        witness = CommitWitness(commit=_COMMIT, test_modules=["tests.test_x"], verdict="driven")
        # when the pair runs
        pair, _ = run_pair(self.root, _POINT, witness, _RED, green=_Green(0))
        # then the green receipt names the commit's own tree, clean, not the caller's checkout
        green = self.receipt(str(pair.green_receipt))
        self.assertEqual(green["git"], {"commit": _COMMIT, "branch": None, "dirty": False})

    def test_a_failing_green_run_leaves_the_pair_unpaired(self) -> None:
        witness = CommitWitness(commit=_COMMIT, test_modules=["tests.test_x"], verdict="driven")
        pair, _ = run_pair(self.root, _POINT, witness, _RED, green=_Green(1))
        self.assertEqual((pair.verdict, pair.green_exit_status), ("unpaired", 1))

    def test_a_red_receipt_id_outside_its_grammar_is_refused_before_any_green_run(self) -> None:
        # given a driven commit and a red receipt id that is no red run's
        witness = CommitWitness(commit=_COMMIT, test_modules=["tests.test_x"], verdict="driven")
        green = _Green(0)
        # when the pair is asked to run on it
        with self.assertRaises(ValueError):
            run_pair(self.root, _POINT, witness, "../arb-red-commit-x", green=green)
        # then no green run is made and no receipt is left behind
        self.assertEqual(green.calls, [])
        self.assertFalse(self.receipts.exists() and any(self.receipts.iterdir()))

    def test_a_green_run_past_the_bound_leaves_the_pair_unpaired(self) -> None:
        """The row The red-green pair: both runs under one test-run bound (O6 finding 10)."""
        # given a driven commit whose green run passes the bound
        witness = CommitWitness(commit=_COMMIT, test_modules=["tests.test_x"], verdict="driven")
        # when the pair runs
        pair, _ = run_pair(self.root, _POINT, witness, _RED, green=_TimedOutGreen())
        # then the green run reads failed, its receipt written, and the pair is unpaired
        self.assertEqual((pair.verdict, pair.green_exit_status), ("unpaired", 1))
        self.assertEqual(self.receipt(str(pair.green_receipt))["exit_status"], 1)

    def test_a_commit_touching_no_test_module_runs_no_green(self) -> None:
        witness = CommitWitness(commit=_COMMIT, verdict="no-tests")
        green = _Green(0)
        pair, _ = run_pair(self.root, _POINT, witness, _RED, green=green)
        self.assertEqual(green.calls, [])
        self.assertEqual((pair.verdict, pair.green_receipt), ("unpaired", None))


class ReadPairReceiptTests(_ReceiptsCase):
    def test_a_written_receipt_reads_back(self) -> None:
        witness = CommitWitness(commit=_COMMIT, test_modules=["tests.test_x"], verdict="driven")
        pair, payload = run_pair(self.root, _POINT, witness, _RED, green=_Green(0))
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
            "run_id": _RED,
            "commit": _COMMIT,
            "verdict": red_verdict,
            "test_modules": ["tests.test_x"],
        }
        self.receipts.mkdir(parents=True, exist_ok=True)
        (self.receipts / f"{_RED}.json").write_text(json.dumps(red), "utf-8")
        _, payload = run_pair(self.root, _POINT, witness, _RED, green=_Green(green))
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
        _, skipped = run_pair(self.root, _POINT, witness, _RED, green=_Green(0))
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
        (self.receipts / f"{_RED}.json").unlink()
        self.assertIn(_RED, pair_receipt_contradictions(pair, self.root)[0])

    def _rewrite(self, run_id: object, change: dict[str, object] | None) -> None:
        """Rewrite a written receipt: merge *change* into it, or replace it with a bare exit."""
        path = self.receipts / f"{run_id}.json"
        body = {"exit_status": 0} if change is None else {**self.receipt(str(run_id)), **change}
        path.write_text(json.dumps(body), encoding="utf-8")

    def test_a_green_receipt_from_another_commit_is_a_contradiction(self) -> None:
        # given a pair whose green receipt records a passing run of another commit
        payload = self.written()
        self._rewrite(payload["green_receipt"], {"git": {"commit": "b" * 40, "dirty": False}})
        # when the pair is cross-checked against its receipts
        found = pair_receipt_contradictions(read_pair_receipt(payload), self.root)
        # then the green receipt is not believed
        self.assertEqual(len(found), 1)
        self.assertIn("b" * 40, found[0])

    def test_a_green_receipt_that_is_no_pair_green_step_is_a_contradiction(self) -> None:
        # given a green receipt replaced by a bare exit status, and one from another step
        bare, other_step = self.written(), self.written()
        self._rewrite(bare["green_receipt"], None)
        self._rewrite(other_step["green_receipt"], {"step": {"name": "lint", "command": ["x"]}})
        for payload in (bare, other_step):
            with self.subTest(green_receipt=payload["green_receipt"]):
                # when the pair is cross-checked against its receipts
                found = pair_receipt_contradictions(read_pair_receipt(payload), self.root)
                # then the green receipt is not believed
                self.assertEqual(len(found), 1)

    def test_a_red_receipt_of_another_schema_is_a_contradiction(self) -> None:
        # given a red receipt naming the pair's commit and verdict under another schema
        payload = self.written()
        self._rewrite(payload["red_receipt"], {"schema": "gzkit.arb.red_receipt.v1"})
        # when the pair is cross-checked against its receipts
        found = pair_receipt_contradictions(read_pair_receipt(payload), self.root)
        # then the red receipt is not believed
        self.assertEqual(len(found), 1)

    def test_the_reader_and_the_schema_agree_on_every_shape(self) -> None:
        # given receipts the runs derive and receipts they do not, each held by one rule
        ran = self.written()
        shapes = {
            "whole": (ran, True),
            "exit as text": ({**ran, "green_exit_status": "0"}, False),
            "exit as bool": ({**ran, "green_exit_status": False}, False),
            "empty red receipt": ({**ran, "red_receipt": ""}, False),
            "point outside grammar": ({**ran, "point": "TAG-0001-x/hung"}, False),
            "paired on undriven": ({**ran, "red_verdict": "undriven"}, False),
            "unpaired on a pair": ({**ran, "verdict": "unpaired"}, False),
            "paired on a failing green": ({**ran, "green_exit_status": 1}, False),
            "no git": ({k: v for k, v in ran.items() if k != "git"}, False),
            "git as text": ({**ran, "git": "x"}, False),
            "no timestamp": ({k: v for k, v in ran.items() if k != "timestamp_utc"}, False),
            "no green keys": (
                {
                    **{k: v for k, v in ran.items() if not k.startswith("green_")},
                    "verdict": "unpaired",
                },
                False,
            ),
            "red receipt outside the root": ({**ran, "red_receipt": "../x"}, False),
            "red receipt of another kind": ({**ran, "red_receipt": "arb-step-x"}, False),
            "green receipt of another kind": ({**ran, "green_receipt": "arb-red-x"}, False),
            "commit with a trailing newline": ({**ran, "commit": _COMMIT + "\n"}, False),
            "point with a trailing newline": ({**ran, "point": _POINT + "\n"}, False),
        }
        for name, (payload, admitted) in shapes.items():
            with self.subTest(shape=name):
                # when the reader and the schema each judge it
                try:
                    read_pair_receipt(payload)
                    reader = True
                except ValueError:
                    reader = False
                schema = jsonschema.Draft202012Validator(_SCHEMA).is_valid(payload)
                # then both admit it or both refuse it, as the shape requires
                self.assertEqual((reader, schema), (admitted, admitted))

    def test_an_integral_float_exit_is_refused_by_the_reader(self) -> None:
        # given a green exit written as 0.0, which JSON Schema 2020-12 counts an integer
        payload = {**self.written(), "green_exit_status": 0.0}
        # when the reader and the schema judge it
        # then the schema, by its own definition of integer, admits it, and the reader,
        # the one that believes a pair, refuses it
        self.assertTrue(jsonschema.Draft202012Validator(_SCHEMA).is_valid(payload))
        with self.assertRaises(ValueError):
            read_pair_receipt(payload)

    def test_a_green_exit_of_another_type_is_a_contradiction(self) -> None:
        # given a green receipt whose exit is false where the pair names 0
        payload = self.written()
        self._rewrite(payload["green_receipt"], {"exit_status": False})
        # when the pair is cross-checked against its receipts
        found = pair_receipt_contradictions(read_pair_receipt(payload), self.root)
        # then the green receipt is not believed
        self.assertEqual(len(found), 1)

    def test_a_green_run_of_other_modules_is_a_contradiction(self) -> None:
        # given a green receipt of the pair's commit that ran modules the red run did not
        payload = self.written()
        step = self.receipt(str(payload["green_receipt"]))["step"]
        assert isinstance(step, dict)
        command = [*step["command"][:-1], "tests.test_other"]
        self._rewrite(payload["green_receipt"], {"step": {**step, "command": command}})
        # when the pair is cross-checked against its receipts
        found = pair_receipt_contradictions(read_pair_receipt(payload), self.root)
        # then the green receipt is not believed
        self.assertEqual(len(found), 1)
        self.assertIn("tests.test_other", found[0])

    def test_a_receipt_outside_the_receipts_root_is_never_read(self) -> None:
        # given a receipt file beside the receipts root, named by a path that climbs out
        self.receipts.mkdir(parents=True, exist_ok=True)
        (self.root / "x.json").write_text(json.dumps({"exit_status": 0}), encoding="utf-8")
        # when it is read by that name
        found = _receipt(self.root, "../x")
        # then nothing is read
        self.assertIsNone(found)

    def test_the_schema_holds_the_reader_s_grammars(self) -> None:
        # given the grammars the reader holds a point and the two run ids to
        grammars = {
            "point": f"^{INSPECTION_POINT_PATTERN}$",
            "red_receipt": RED_RECEIPT_PATTERN,
            "green_receipt": GREEN_RECEIPT_PATTERN,
        }
        for field, grammar in grammars.items():
            with self.subTest(field=field):
                # when the schema's pattern for the field is read
                pattern = _SCHEMA["properties"][field]["pattern"]
                # then they are one grammar
                self.assertEqual(pattern, grammar)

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
        for point in ("TAG-0001-stamp-hook/hang", "RO-0001-import/final", "not-a-point"):
            with (
                self.subTest(point=point),
                mock.patch("gzkit.commands.arb.run_commit_witness") as run,
            ):
                self.assertEqual(arb_pair_cmd(commit="HEAD", point=point, quiet=True), 1)
                run.assert_not_called()

    def test_the_command_pairs_on_the_red_run_it_booked(self) -> None:
        """The command's own red receipt id reaches the pair, and the pair agrees with it.

        The witness is patched, so no red run of this repository starts from inside one,
        and the project root is a temporary tree, so its ledger takes the booking.
        """
        # given a commit touching no test module, witnessed without a run
        witness = CommitWitness(commit=_COMMIT, verdict="no-tests")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".gzkit").mkdir()
            receipts = root / "receipts"
            with (
                mock.patch.dict(os.environ, {"GZKIT_ARB_RECEIPTS_ROOT": receipts.as_posix()}),
                mock.patch("gzkit.commands.arb.get_project_root", return_value=root),
                mock.patch("gzkit.commands.arb.run_commit_witness", return_value=witness),
            ):
                # when the pair command runs for the point
                exit_code = arb_pair_cmd(commit="HEAD", point=_POINT, quiet=True)
                written = [json.loads(p.read_text("utf-8")) for p in receipts.glob("arb-pair-*")]
                pair = read_pair_receipt(written[0])
                found = pair_receipt_contradictions(pair, root)
                red_written = (receipts / f"{pair.red_receipt}.json").is_file()
        # then the pair is unpaired, cites the red receipt the command wrote, and agrees
        # with it, no green having run
        self.assertEqual(exit_code, 1)
        self.assertEqual((pair.verdict, pair.green_receipt), ("unpaired", None))
        self.assertTrue(red_written)
        self.assertEqual(found, [])

    def test_each_refusal_names_a_runnable_recovery(self) -> None:
        """The guardrail-feedback rule: what failed, why, and the call that recovers (finding 9)."""
        # output-contract: each refusal's recovery names the runnable call
        # given a point that is no red witness, and an unpaired commit touching no test module
        witness = CommitWitness(commit=_COMMIT, verdict="no-tests")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".gzkit").mkdir()
            with (
                mock.patch.dict(os.environ, {"GZKIT_ARB_RECEIPTS_ROOT": (root / "r").as_posix()}),
                mock.patch("gzkit.commands.arb.get_project_root", return_value=root),
                mock.patch("gzkit.commands.arb.run_commit_witness", return_value=witness),
                mock.patch("sys.stderr", new_callable=io.StringIO) as stderr,
            ):
                # when each runs
                arb_pair_cmd(commit="HEAD", point="TAG-0001-stamp-hook/hang", quiet=True)
                arb_pair_cmd(commit="HEAD", point=_POINT, quiet=True)
        # then each refusal ends on the call to re-run
        refusals = [line for line in stderr.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(refusals), 2)
        for refusal in refusals:
            with self.subTest(refusal=refusal[:40]):
                self.assertIn("uv run gz arb pair --commit", refusal)
        self.assertIn("touches no test module", refusals[1])

    def test_each_red_verdict_and_a_failing_green_name_their_own_recovery(self) -> None:
        """Finding 9: an unpaired pair's recovery is its first failing half's, never another's."""
        for red, green, names in (
            ("no-tests", None, "touches no test module"),
            ("no-production-hunks", None, "changes no production code"),
            ("undriven", 0, "add an assertion that fails without it"),
            ("inconclusive", None, "run it again"),
            ("driven", 1, "running past the test-run bound"),
            ("driven", None, "The green run did not run"),
        ):
            with self.subTest(red=red):
                self.assertIn(names, _pair_recovery(red, green))

    def test_a_skill_or_rule_red_point_exits_1_before_any_run(self) -> None:
        """Ruling 270: a skill's or rule's pair is RP-13's self-test receipt, not a code pair."""
        for point in ("RO-0001-import/red/rule:mx-mode", "RO-0001-import/red/skill:gz-wp"):
            with (
                self.subTest(point=point),
                mock.patch("gzkit.commands.arb.run_commit_witness") as run,
            ):
                self.assertEqual(arb_pair_cmd(commit="HEAD", point=point, quiet=True), 1)
                run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
