"""Process-level controls for GHI 985, inside disposable projects."""

import io
import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

from behave import given, then, when
from rich.console import Console
from tests.test_acceptance_execution import REQ, SELECTOR, TEST, ExecutionFixture, unittest_run
from tests.test_acceptance_store import OBPI, captured_receipt

from gzkit.acceptance_execution import prove
from gzkit.acceptance_store import (
    acceptance_ledger,
    acceptance_status,
    initialize,
    load_history,
    record_proof,
    record_review,
)
from gzkit.commands.obpi_stages import _run_pipeline_ceremony_stage
from gzkit.commands.validate_cmd import dispatch_validator_scope
from gzkit.pipeline_procedure import seed_stage_procedures


@given("a disposable acceptance project")
def acceptance_project(context):
    fixture = ExecutionFixture()
    fixture.setUp()
    context.add_cleanup(fixture.doCleanups)
    # The runtime refuses stage entry without the served procedures
    # (OBPI-0.35.0-17); a disposable project carries them as `gz init` would.
    seed_stage_procedures(fixture.root)
    fixture.write(".gzkit.json", json.dumps({"paths": {"design_root": "design"}}))
    fixture.brief = fixture.brief.rename(fixture.brief.with_name(f"{OBPI}.md"))
    initialize(fixture.root, OBPI, "implementer-session")
    context.acceptance_fixture = fixture


def _approve(fixture, proof):
    for stage in ("spec", "quality", "adversarial"):
        record_review(fixture.root, OBPI, captured_receipt(proof, stage))


@when("a required finding is repaired and independently closed")
def repaired_finding(context):
    fixture = context.acceptance_fixture
    old = fixture.run_proof()
    assert old.valid, old.evidence
    record_proof(fixture.root, OBPI, old)
    finding = {
        "id": "required-boundary",
        "obligation_id": REQ,
        "kind": "missing-proof",
        "description": "Negative inputs require an independent literal expectation.",
    }
    record_review(fixture.root, OBPI, captured_receipt(old, findings=[finding], verdict="refuted"))
    fixture.write(
        "tests/test_engine.py",
        TEST.replace(
            "self.assertEqual(double(2), 4)",
            "self.assertEqual(double(2), 4)\n        self.assertEqual(double(-2), -4)",
        ),
    )
    proof = fixture.run_proof()
    assert proof.valid, proof.evidence
    record_proof(fixture.root, OBPI, proof)
    _approve(fixture, proof)
    assert not acceptance_status(fixture.root, OBPI, dispatch_scope=dispatch_validator_scope).ready
    closure = {"finding_id": finding["id"], "obligation_id": REQ, "proof_id": proof.id}
    record_review(fixture.root, OBPI, captured_receipt(proof, closures=[closure]))
    context.accepted_proof = proof


@then("equivalent proof reexecution preserves readiness through reload")
def repeated_proof(context):
    fixture = context.acceptance_fixture
    repeated = fixture.run_proof()
    assert repeated.id != context.accepted_proof.id
    assert repeated.claim_digest == context.accepted_proof.claim_digest
    record_proof(fixture.root, OBPI, repeated)
    assert len(load_history(fixture.root, OBPI).proofs) == 3
    status = acceptance_status(fixture.root, OBPI, dispatch_scope=dispatch_validator_scope)
    assert status.ready, status.blockers


@then("the real ceremony requests human attestation")
def ceremony_requests_attestation(context):
    fixture = context.acceptance_fixture
    output = io.StringIO()
    with patch("gzkit.commands.obpi_stages.console", Console(file=output)):
        _run_pipeline_ceremony_stage(
            project_root=fixture.root,
            plans_dir=fixture.root / ".claude/plans",
            obpi_id=OBPI,
            obpi_content=fixture.brief.read_text(),
            resolved_parent="ADR-0.1.0-engine",
            requires_human_attestation=True,
            attestor=None,
            evidence_json=None,
        )
    assert "Human attestation required." in output.getvalue(), output.getvalue()
    assert {event.event for event in acceptance_ledger(fixture.root).read_all()} == {
        "acceptance_recorded"
    }


@then("both CLI entrypoints report ready with successful process exits")
def ready_process_exits(context):
    fixture = context.acceptance_fixture
    entrypoints = ([sys.executable, "-m", "gzkit"], [str(Path(sys.executable).with_name("gz"))])
    for entrypoint in entrypoints:
        for stage in ("stage2", "stage4"):
            result = subprocess.run(  # noqa: S603 — argv this step builds, list form
                [*entrypoint, "obpi", "acceptance", OBPI, "status", "--stage", stage, "--json"],
                cwd=fixture.root,
                capture_output=True,
                text=True,
                check=False,
                timeout=30,
            )
            assert result.returncode == 0, result.stdout + result.stderr
            assert json.loads(result.stdout)["ready"], result.stdout


@when("a failed test run is offered as proof")
def failed_run(context):
    fixture = context.acceptance_fixture
    try:
        prove(
            fixture.root,
            fixture.brief,
            REQ,
            receipt=unittest_run(passed=False),
            dispatch_scope=dispatch_validator_scope,
        )
    except ValueError as refusal:
        context.refusal = str(refusal)
    else:
        raise AssertionError("a failed run was taken as proof")


@then("no proof is recorded and the failed test is named")
def named_failure(context):
    assert load_history(context.acceptance_fixture.root, OBPI).proofs == []
    assert SELECTOR in context.refusal, context.refusal
