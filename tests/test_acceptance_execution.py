"""Acceptance proof checks use contract literals and the receipts of test runs."""

import json
import tempfile
import unittest
from pathlib import Path
from typing import override
from unittest.mock import patch

from gzkit.acceptance_execution import (
    canonical_obligations,
    input_digest,
    prove,
)
from gzkit.commands.validate_cmd import dispatch_validator_scope

REQ = "REQ-0.1.0-01-01"
SELECTOR = "tests.test_engine.EngineTests.test_double"
BRIEF = """---
id: OBPI-0.1.0-01-engine
parent: ADR-0.1.0-engine
reqs:
- REQ-0.1.0-01-01
---
# Engine
## Objective
Double the input.
## Allowed Paths
- src/engine.py
## Acceptance Criteria
- [ ] REQ-0.1.0-01-01 [BEHAVIOR]: Double two to four.
## Evidence
Historical round one was wrong.
"""
TEST = """import unittest
from src.engine import double

def covers(req):
    return lambda function: function

class EngineTests(unittest.TestCase):
    @covers("REQ-0.1.0-01-01")
    def test_double(self):
        self.assertEqual(double(2), 4)
"""


def unittest_run(selector=SELECTOR, *, passed=True, **fields):
    """Build the ARB receipt of a verbose unittest run, as `gz arb step` writes it."""
    method = selector.rpartition(".")[2]
    tail = f"{method} ({selector}) ... {'ok' if passed else 'FAIL'}\n\n"
    if not passed:
        tail += f"FAIL: {method} ({selector})\nAssertionError: 6 != 4\n\n"
    tail += "Ran 1 test in 0.001s\n\n" + ("OK\n" if passed else "FAILED (failures=1)\n")
    return {
        "schema": "gzkit.arb.step_receipt.v1",
        "run_id": "arb-step-unittest-fixture",
        "exit_status": 0 if passed else 1,
        "step": {"name": "unittest", "command": ["uv", "run", "-m", "unittest", selector, "-v"]},
        "git": {"branch": "main", "commit": "c" * 40, "dirty": False},
        "stdout_tail": "",
        "stderr_tail": tail,
        **fields,
    }


class ExecutionFixture(unittest.TestCase):
    @override
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.brief = self.root / "design/adr/obpis/brief.md"
        self.write("design/adr/obpis/brief.md", BRIEF)
        self.write(
            "design/adr/ADR-0.1.0-engine.md",
            "## Decision\nMultiply by two.\n## Evidence\nOld review.\n",
        )
        self.write("src/__init__.py", "")
        self.write("src/engine.py", "def double(value):\n    return value * 2\n")
        self.write("tests/__init__.py", "")
        self.write("tests/test_engine.py", TEST)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        return path

    def run_proof(self):
        """Record a passing run of the requirement's test."""
        return prove(
            self.root,
            self.brief,
            REQ,
            receipt=unittest_run(),
            dispatch_scope=dispatch_validator_scope,
        )


class AcceptanceInputTests(ExecutionFixture):
    def test_declared_execution_condition_changes_claim_without_changing_artifact(self):
        """AS-5: only explicitly nominated conditions affect this proof claim."""
        with patch(
            "gzkit.acceptance_execution._behavior_evidence",
            return_value=({"tests": [SELECTOR]}, [SELECTOR]),
        ):
            with patch.dict("os.environ", {"ENGINE_MODE": "one"}):
                first = prove(
                    self.root,
                    self.brief,
                    REQ,
                    environment_keys=("ENGINE_MODE",),
                    dispatch_scope=dispatch_validator_scope,
                )
            with patch.dict("os.environ", {"ENGINE_MODE": "two"}):
                changed = prove(
                    self.root,
                    self.brief,
                    REQ,
                    environment_keys=("ENGINE_MODE",),
                    dispatch_scope=dispatch_validator_scope,
                )
        self.assertEqual(first.input_digest, changed.input_digest)
        self.assertNotEqual(first.claim_digest, changed.claim_digest)
        self.assertEqual(first.environment_keys, ("ENGINE_MODE",))

    def test_producer_claim_ignores_run_timing_but_retains_actual_results(self):
        """AS-4/AS-5: only execution occurrence noise is outside claim identity."""
        from gzkit.acceptance_execution import proof_claim_digest

        payload = {"command": ["uv", "run"], "output": "Ran 1 test in 0.100s\n4 != 6"}
        digest = proof_claim_digest(self.root, payload)
        self.assertEqual(
            digest,
            proof_claim_digest(
                self.root,
                {
                    **payload,
                    "output": "Ran 1 test in 0.999s\n4 != 6",
                },
            ),
        )
        for changed in (
            {**payload, "output": "Ran 1 test in 0.100s\n2 != 9"},
            {**payload, "command": ["another-runner"]},
            {**payload, "conditions": {"FEATURE": "on"}},
        ):
            self.assertNotEqual(digest, proof_claim_digest(self.root, changed))

    def test_obligation_comes_from_contract_not_historical_analysis(self):
        (obligation,) = canonical_obligations(self.root, self.brief)
        self.assertEqual(
            (obligation.id, obligation.kind, obligation.statement),
            (REQ, "BEHAVIOR", "Double two to four."),
        )

    def test_history_changes_preserve_digest_but_contract_changes_invalidate(self):
        before = input_digest(self.root, self.brief)
        self.brief.write_text(
            BRIEF.replace("Historical round one was wrong.", "Fixed historical typo."),
            encoding="utf-8",
        )
        self.assertEqual(input_digest(self.root, self.brief), before)
        self.brief.write_text(
            BRIEF.replace("Double two to four.", "Triple two to six."), encoding="utf-8"
        )
        self.assertNotEqual(input_digest(self.root, self.brief), before)

    def test_a_change_to_code_or_tests_ages_no_proof(self):
        """Operator ruling 2026-12-29: a check is owed again only when what it is of changes."""
        before = input_digest(self.root, self.brief)
        self.write("src/engine.py", "def double(value):\n    return value + value\n")
        self.write("src/another.py", "VALUE = 1\n")
        self.write("tests/test_engine.py", TEST + "\n")
        self.assertEqual(input_digest(self.root, self.brief), before)

    def test_unrelated_environment_does_not_invalidate_the_reviewed_inputs(self):
        """An ambient variable is not a reviewed input (GHI #989).

        The digest answers "were these the reviewed INPUTS" -- the file roster
        and the contract. A reviewer's own process environment is provenance of
        its execution, never identity of what it read. Hashing it made a review
        executed in another process (the mandated tier-1 cross-vendor adversary,
        CI, a second terminal) structurally unimportable: it copies the digest it
        was handed, and the importing process recomputes a different one from an
        unchanged tree.
        """
        with patch.dict("os.environ", {"ACCEPTANCE_TEST_FEATURE": "one"}):
            before = input_digest(self.root, self.brief)
        with patch.dict("os.environ", {"ACCEPTANCE_TEST_FEATURE": "two"}):
            self.assertEqual(input_digest(self.root, self.brief), before)
        with patch.dict("os.environ", {"CI": "true"}):
            self.assertEqual(input_digest(self.root, self.brief), before)

    def test_missing_requirement_declaration_cannot_shrink_obligations(self):
        self.brief.write_text(
            BRIEF.replace("- [ ] REQ-0.1.0-01-01", "- REQ-0.1.0-01-01"), encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "unique parsed requirements"):
            canonical_obligations(self.root, self.brief)

    def test_nonmatching_frontmatter_roster_is_refused(self):
        self.brief.write_text(
            BRIEF.replace("reqs:\n- REQ-0.1.0-01-01", "reqs:\n- REQ-0.1.0-01-02"), encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "roster disagrees"):
            canonical_obligations(self.root, self.brief)

    def test_a_test_that_does_not_cover_the_requirement_is_refused(self):
        other = "tests.test_engine.EngineTests.test_unrelated"
        with self.assertRaisesRegex(ValueError, "must cover"):
            prove(
                self.root,
                self.brief,
                REQ,
                receipt=unittest_run(other),
                dispatch_scope=dispatch_validator_scope,
            )

    def test_parent_contract_change_invalidates_and_history_does_not(self):
        before = input_digest(self.root, self.brief)
        self.write(
            "design/adr/ADR-0.1.0-engine.md",
            "## Decision\nMultiply by two.\n## Evidence\nCorrected review.\n",
        )
        self.assertEqual(input_digest(self.root, self.brief), before)
        self.write("design/adr/ADR-0.1.0-engine.md", "## Decision\nMultiply by three.\n")
        self.assertNotEqual(input_digest(self.root, self.brief), before)


class RecordedTestRunTests(ExecutionFixture):
    """Operator ruling 2026-12-29: gz records a test run; it runs no test and breaks no code."""

    def prove(self, receipt, selectors=None):
        return prove(
            self.root,
            self.brief,
            REQ,
            receipt=receipt,
            selectors=selectors,
            dispatch_scope=dispatch_validator_scope,
        )

    def test_a_passing_run_is_recorded_with_its_tests_and_commit(self):
        proof = self.prove(unittest_run())
        payload = json.loads(proof.evidence)
        self.assertTrue(proof.valid)
        self.assertEqual(proof.selectors, (SELECTOR,))
        self.assertEqual(payload["receipt"], "arb-step-unittest-fixture")
        self.assertEqual(payload["git"]["commit"], "c" * 40)

    def test_recording_runs_nothing(self):
        with patch("subprocess.run") as run, patch("subprocess.Popen") as opened:
            self.assertTrue(self.prove(unittest_run()).valid)
        run.assert_not_called()
        opened.assert_not_called()

    def test_a_failed_run_is_no_proof_and_names_the_failure(self):
        with self.assertRaisesRegex(ValueError, f"these tests failed: {SELECTOR}"):
            self.prove(unittest_run(passed=False))

    def test_a_named_test_that_did_not_run_is_no_proof(self):
        other = "tests.test_engine.EngineTests.test_other"
        with self.assertRaisesRegex(ValueError, f"did not run: {other}"):
            self.prove(unittest_run(), [other])

    def test_no_receipt_is_no_proof_and_says_how_to_get_one(self):
        with self.assertRaisesRegex(ValueError, "gz arb step --name unittest"):
            self.prove(None)

    def test_a_receipt_of_something_else_is_no_proof(self):
        for fields in (
            {"step": {"name": "echo", "command": ["echo", "OK"]}},
            {"stderr_tail": "Ran 1 test in 0.001s\n\nOK\n"},
        ):
            with self.subTest(fields=fields), self.assertRaisesRegex(ValueError, "names its tests"):
                self.prove(unittest_run(**fields))


class ExistingProofChannelTests(ExecutionFixture):
    def test_structural_fence_uses_anchored_parent_resolver_without_mutating(self):
        self.write(".gzkit.json", json.dumps({"paths": {"adrs": "docs/design/adr"}}))
        self.write(
            "docs/design/adr/ADR-0.1.0-engine/ADR-0.1.0-engine.md",
            "## Boundary Invariants\nBI-01: Identity is retained (OBPI-01).\n",
        )
        self.brief.write_text(BRIEF.replace("[BEHAVIOR]", "[STRUCTURAL-FENCE]"), encoding="utf-8")
        proof = prove(self.root, self.brief, REQ, dispatch_scope=dispatch_validator_scope)
        self.assertTrue(proof.valid)
        evidence = json.loads(proof.evidence)
        self.assertEqual(evidence["resolver"], "gzkit.req_kind_fence.resolve_fence_proof")
        self.assertEqual(evidence["result"], "pass")
        self.assertEqual(proof.selectors, ())

    def test_missing_fence_anchor_does_not_generate_valid_proof(self):
        self.brief.write_text(BRIEF.replace("[BEHAVIOR]", "[STRUCTURAL-FENCE]"), encoding="utf-8")
        proof = prove(self.root, self.brief, REQ, dispatch_scope=dispatch_validator_scope)
        self.assertFalse(proof.valid)
        self.assertEqual(json.loads(proof.evidence)["result"], "unproven-fence")

    def test_undeclared_support_witness_is_invalid(self):
        self.brief.write_text(BRIEF.replace("[BEHAVIOR]", "[SUPPORT]"), encoding="utf-8")
        proof = prove(self.root, self.brief, REQ, dispatch_scope=dispatch_validator_scope)
        self.assertFalse(proof.valid)
        self.assertEqual(json.loads(proof.evidence)["result"], "undeclared-support")
