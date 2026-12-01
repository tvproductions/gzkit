"""ARB pair reporter: a control's red-green pair (RP-12 rulings 267, 270, 272 and 274).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: a control, code or
model-oriented, is accepted only on the QAI's (I) review of one red-green pair, each
run with a receipt (ruling 267). For a code control the pair is two runs over one
commit (ruling 274):

- the red run is `gz arb red --commit`'s hunk reversion: each production hunk the
  commit added, reverted alone, must fail the commit's own test modules;
- the green run is those test modules passing on the commit's own tree.

Each run writes its own receipt, the red the commit witness's
(`gzkit.arb.red_commit_receipt.v1`), the green an ARB step receipt, and the pair
receipt (`gzkit.arb.pair_receipt.v1`) names the red-witness point, the commit, both
receipts and its verdict: `paired` only when every hunk was killed and the green run
passed. `gz wp inspect --point <red point> --pair-receipt <path>` takes it (ruling
274). A skill's or rule's pair is its declared self-test's receipt, which RP-13 builds
(ruling 270); this module runs code controls alone.

The red run is the caller's, booked as `gz arb red --commit` books it; the green run is
a parameter, so the pair is tested without git or a test runner.
"""

import json
import subprocess
import time
import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field

from gzkit.arb.paths import receipts_root
from gzkit.arb.red_reporter import DEFAULT_MAX_OUTPUT_CHARS
from gzkit.arb.ruff_reporter import _git_context
from gzkit.arb.step_reporter import SCHEMA_ID as STEP_SCHEMA_ID
from gzkit.events import INSPECTION_POINT_PATTERN
from gzkit.red_witness import DEFAULT_TEST_RUNNER, base_tree_worktree, run_tests_on_tree

if TYPE_CHECKING:
    from pathlib import Path

    from gzkit.commit_witness import CommitWitness

PAIR_SCHEMA_ID = "gzkit.arb.pair_receipt.v1"
#: The green run's step name, in the canonical step-name shape (GHI #441).
GREEN_STEP_NAME = "pairgreen"
#: A pair's verdict: both runs as ruling 274 requires, or not.
PairVerdict = Literal["paired", "unpaired"]


class PairReceipt(BaseModel):
    """The pair receipt's fields, as `gz wp inspect --pair-receipt` reads them (ruling 274)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    run_id: str = Field(..., pattern=r"^arb-pair-[0-9a-f]{12}-[a-f0-9]{32}$", description="Id")
    point: str = Field(
        ..., pattern=f"^{INSPECTION_POINT_PATTERN}$", description="The red-witness point"
    )
    commit: str = Field(..., pattern="^[0-9a-f]{40}$", description="The commit both runs read")
    red_receipt: str = Field(..., min_length=1, description="The red run's receipt id")
    red_verdict: str = Field(..., min_length=1, description="The commit witness's verdict")
    green_receipt: str | None = Field(None, description="The green run's receipt id")
    green_exit_status: int | None = Field(None, description="The green run's exit status")
    verdict: PairVerdict = Field(..., description="paired only on a driven red and a green pass")


class GreenRunner(Protocol):
    """The port the green run goes through: the commit's test modules on its own tree."""

    def __call__(self, project_root: Path, commit: str, modules: list[str]) -> tuple[int, str]:
        """Return the run's exit status and its output."""
        ...


def run_green(project_root: Path, commit: str, modules: list[str]) -> tuple[int, str]:
    """Run the commit's own test modules on the commit's own tree (ruling 274).

    Returns:
        The runner's exit status and its stdout followed by its stderr.

    """
    with base_tree_worktree(project_root, commit) as tree:
        return run_tests_on_tree(tree, modules)


def pair_verdict(red_verdict: str, green_exit_status: int | None) -> PairVerdict:
    """Read the pair's verdict: every hunk killed and the green run passing (ruling 274).

    Returns:
        ``paired`` on a ``driven`` red run and a green run that exited 0, else ``unpaired``.

    """
    return "paired" if red_verdict == "driven" and green_exit_status == 0 else "unpaired"


def _write(receipt: dict[str, object], project_root: Path) -> str:
    """Write a receipt under the project's receipts root.

    Returns:
        The receipt's id, its run id.

    """
    path = receipts_root(project_root=project_root) / f"{receipt['run_id']}.json"
    # Trailing newline keeps end-of-file-fixer from rewriting receipts every commit.
    path.write_text(json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n", "utf-8")
    return str(receipt["run_id"])


def _green_receipt(modules: list[str], exit_status: int, output: str, duration_ms: int) -> dict:
    """Render the green run as an ARB step receipt.

    Returns:
        The receipt payload.

    """
    truncated = len(output) > DEFAULT_MAX_OUTPUT_CHARS
    return {
        "schema": STEP_SCHEMA_ID,
        "step": {
            "name": GREEN_STEP_NAME,
            "command": [*DEFAULT_TEST_RUNNER, "-v", *modules],
        },
        "run_id": f"arb-step-{GREEN_STEP_NAME}-{uuid.uuid4().hex}",
        "timestamp_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git": _git_context(),
        "exit_status": exit_status,
        "duration_ms": duration_ms,
        "stdout_tail": output[-DEFAULT_MAX_OUTPUT_CHARS:] if truncated else output,
        "stderr_tail": "",
        "stdout_truncated": truncated,
        "stderr_truncated": False,
    }


def run_pair(
    project_root: Path,
    point: str,
    witness: CommitWitness,
    red_receipt: str,
    *,
    green: GreenRunner = run_green,
) -> tuple[PairReceipt, dict[str, object]]:
    """Run the green half on the red run's commit and write the green and pair receipts.

    The red run is the caller's, booked as `gz arb red --commit` books it; the green
    run is skipped when the commit touches no test module, leaving the pair unpaired.

    Returns:
        The pair receipt and its payload, as written.

    """
    green_receipt: str | None = None
    green_exit: int | None = None
    if witness.test_modules:
        started = time.perf_counter()
        try:
            green_exit, output = green(project_root, witness.commit, witness.test_modules)
        except subprocess.TimeoutExpired:
            green_exit, output = 1, "the green run passed the red witness's test-run bound"
        duration_ms = int((time.perf_counter() - started) * 1000)
        payload = _green_receipt(witness.test_modules, green_exit, output, duration_ms)
        green_receipt = _write(payload, project_root)
    pair = PairReceipt(
        run_id=f"arb-pair-{witness.commit[:12]}-{uuid.uuid4().hex}",
        point=point,
        commit=witness.commit,
        red_receipt=red_receipt,
        red_verdict=witness.verdict,
        green_receipt=green_receipt,
        green_exit_status=green_exit,
        verdict=pair_verdict(witness.verdict, green_exit),
    )
    payload = {
        "schema": PAIR_SCHEMA_ID,
        "timestamp_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git": _git_context(),
        **pair.model_dump(),
    }
    _write(payload, project_root)
    return pair, payload


def read_pair_receipt(payload: object) -> PairReceipt:
    """Read a pair receipt's payload, refusing another schema (ruling 274).

    Returns:
        The pair receipt.

    Raises:
        ValueError: The payload is not a pair receipt, or its fields do not validate.

    """
    if not isinstance(payload, dict) or payload.get("schema") != PAIR_SCHEMA_ID:
        msg = f"not a pair receipt: its schema is not {PAIR_SCHEMA_ID}"
        raise ValueError(msg)
    fields = {k: v for k, v in payload.items() if k not in {"schema", "timestamp_utc", "git"}}
    return PairReceipt.model_validate(fields)


__all__ = [
    "GREEN_STEP_NAME",
    "PAIR_SCHEMA_ID",
    "GreenRunner",
    "PairReceipt",
    "PairVerdict",
    "pair_verdict",
    "read_pair_receipt",
    "run_green",
    "run_pair",
]
