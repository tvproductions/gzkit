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
import re
import subprocess
import time
import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, Literal, Protocol, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from gzkit.arb.paths import receipts_root
from gzkit.arb.red_reporter import COMMIT_SCHEMA_ID as RED_COMMIT_SCHEMA_ID
from gzkit.arb.red_reporter import DEFAULT_MAX_OUTPUT_CHARS
from gzkit.arb.ruff_reporter import _git_context
from gzkit.arb.step_reporter import SCHEMA_ID as STEP_SCHEMA_ID
from gzkit.commit_witness import CommitVerdict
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
#: The run ids the pair cites, as `gz arb red --commit` and the green run mint them; an id
#: is a file name under the receipts root, so its grammar also keeps it there.
RED_RECEIPT_PATTERN = r"^arb-red-commit-[0-9a-f]{12}-[0-9a-f]{32}$"
GREEN_RECEIPT_PATTERN = rf"^arb-step-{GREEN_STEP_NAME}-[0-9a-f]{{32}}$"
#: The receipt's own keys around the pair's fields, held by `_PairEnvelope`.
_ENVELOPE_KEYS = frozenset({"schema", "timestamp_utc", "git"})


class PairReceipt(BaseModel):
    """The pair receipt's fields, as `gz wp inspect --pair-receipt` reads them (ruling 274).

    Strict, so a value is taken only in its own type, as the receipt's JSON schema takes it.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    run_id: str = Field(..., pattern=r"^arb-pair-[0-9a-f]{12}-[a-f0-9]{32}$", description="Id")
    point: str = Field(
        ..., pattern=f"^{INSPECTION_POINT_PATTERN}$", description="The red-witness point"
    )
    commit: str = Field(..., pattern="^[0-9a-f]{40}$", description="The commit both runs read")
    red_receipt: str = Field(..., pattern=RED_RECEIPT_PATTERN, description="The red run's id")
    red_verdict: CommitVerdict = Field(..., description="The commit witness's verdict")
    green_receipt: str | None = Field(
        ..., pattern=GREEN_RECEIPT_PATTERN, description="The green run's id, null if none ran"
    )
    green_exit_status: int | None = Field(
        ..., description="The green run's exit status, null if none ran"
    )
    verdict: PairVerdict = Field(..., description="paired only on a driven red and a green pass")

    @model_validator(mode="after")
    def _verdict_is_derived(self) -> Self:
        """Refuse a half-recorded green run, and a verdict the two runs do not derive (274)."""
        if (self.green_receipt is None) != (self.green_exit_status is None):
            msg = (
                "the receipt records the green run by half: a green run that ran has both its "
                "receipt and its exit status, and one that did not has neither (RP-12 ruling 274)"
            )
            raise ValueError(msg)
        derived = pair_verdict(self.red_verdict, self.green_exit_status)
        if self.verdict != derived:
            msg = (
                f"the receipt states {self.verdict!r}, but red {self.red_verdict!r} and green "
                f"exit {self.green_exit_status} derive {derived!r} (RP-12 ruling 274)"
            )
            raise ValueError(msg)
        return self


class _PairEnvelope(BaseModel):
    """The pair receipt's own keys around the pair, held as its JSON schema holds them."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    schema_id: Literal["gzkit.arb.pair_receipt.v1"] = Field(..., alias="schema")
    timestamp_utc: str = Field(..., min_length=1, description="When the pair ran, UTC")
    git: dict[str, Any] = Field(..., description="The checkout that ran the pair")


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


def _green_receipt(
    commit: str, modules: list[str], exit_status: int, output: str, duration_ms: int
) -> dict:
    """Render the green run as an ARB step receipt.

    Its git context is the tree the run read, the commit's own in a clean throwaway
    worktree, so the receipt names the commit it tested (ruling 274).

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
        "git": {"commit": commit, "branch": None, "dirty": False},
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

    Raises:
        ValueError: *red_receipt* is not a red commit run's id; refused before the green
            run, so no green receipt is left without its pair.

    """
    if re.fullmatch(RED_RECEIPT_PATTERN, red_receipt) is None:
        msg = (
            f"the red receipt id {red_receipt!r} is not a `gz arb red --commit` run's id "
            f"({RED_RECEIPT_PATTERN}); pass the id `gz arb red --commit` wrote (RP-12 ruling 274)"
        )
        raise ValueError(msg)
    green_receipt: str | None = None
    green_exit: int | None = None
    if witness.test_modules:
        started = time.perf_counter()
        try:
            green_exit, output = green(project_root, witness.commit, witness.test_modules)
        except subprocess.TimeoutExpired:
            green_exit, output = 1, "the green run passed the red witness's test-run bound"
        duration_ms = int((time.perf_counter() - started) * 1000)
        payload = _green_receipt(
            witness.commit, witness.test_modules, green_exit, output, duration_ms
        )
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
    _PairEnvelope.model_validate({k: v for k, v in payload.items() if k in _ENVELOPE_KEYS})
    fields = {k: v for k, v in payload.items() if k not in _ENVELOPE_KEYS}
    return PairReceipt.model_validate(fields)


def _receipt(project_root: Path, run_id: str) -> dict | None:
    """Read one receipt from the project's receipts root.

    A name that resolves outside the root reads nothing, whatever file it reaches.

    Returns:
        The receipt's payload, or None when it is outside the root, unreadable or no object.

    """
    root = receipts_root(project_root=project_root).resolve()
    path = (root / f"{run_id}.json").resolve()
    if not path.is_relative_to(root):
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except OSError, UnicodeDecodeError, ValueError:
        return None
    return payload if isinstance(payload, dict) else None


def pair_receipt_contradictions(pair: PairReceipt, project_root: Path) -> list[str]:
    """Read the pair's two run receipts and say where they disagree with it (ruling 274).

    A pair receipt is a claim about two runs; it is believed only where the receipts those
    runs wrote say the same (AGENTS.md DO IT RIGHT #12: a file present witnesses nothing).

    Returns:
        One sentence per disagreement; empty when both receipts agree with the pair.

    """
    found: list[str] = []
    red = _receipt(project_root, pair.red_receipt)
    if red is None:
        found.append(f"its red receipt {pair.red_receipt} is not under the receipts root")
    else:
        found.extend(_red_disagreements(pair, red))
    if pair.green_receipt is not None:
        green = _receipt(project_root, pair.green_receipt)
        if green is None:
            found.append(f"its green receipt {pair.green_receipt} is not under the receipts root")
        else:
            modules = red.get("test_modules") if red is not None else None
            found.extend(_green_disagreements(pair, green, modules))
    return found


def _red_disagreements(pair: PairReceipt, red: dict) -> list[str]:
    """Say where the red receipt is not the `gz arb red --commit` run the pair names.

    Returns:
        One sentence per disagreement.

    """
    if red.get("schema") != RED_COMMIT_SCHEMA_ID:
        return [f"its red receipt {pair.red_receipt} is not a {RED_COMMIT_SCHEMA_ID}"]
    modules = red.get("test_modules")
    if not isinstance(modules, list) or not all(isinstance(m, str) for m in modules):
        return [f"its red receipt {pair.red_receipt} names no list of test modules"]
    if (red.get("commit"), red.get("verdict")) != (pair.commit, pair.red_verdict):
        return [
            (
                f"its red receipt {pair.red_receipt} reads commit {red.get('commit')} verdict "
                f"{red.get('verdict')}, where the pair names {pair.commit} {pair.red_verdict}"
            )
        ]
    return []


def _green_disagreements(pair: PairReceipt, green: dict, modules: object) -> list[str]:
    """Say where the green receipt is not the pair's green run of its commit.

    *modules* are the red run's test modules, which the green run must have run.

    Returns:
        One sentence per disagreement.

    """
    step = green.get("step")
    git = green.get("git")
    name = step.get("name") if isinstance(step, dict) else None
    commit = git.get("commit") if isinstance(git, dict) else None
    if green.get("schema") != STEP_SCHEMA_ID or name != GREEN_STEP_NAME:
        return [
            (
                f"its green receipt {pair.green_receipt} is not a {STEP_SCHEMA_ID} of step "
                f"{GREEN_STEP_NAME}"
            )
        ]
    if commit != pair.commit:
        return [
            (
                f"its green receipt {pair.green_receipt} tested commit {commit}, where the pair "
                f"names {pair.commit}"
            )
        ]
    command = step.get("command") if isinstance(step, dict) else None
    if isinstance(modules, list) and command != [*DEFAULT_TEST_RUNNER, "-v", *modules]:
        return [
            (
                f"its green receipt {pair.green_receipt} ran {command}, not the red run's "
                f"test modules {modules}"
            )
        ]
    exit_status = green.get("exit_status")
    if type(exit_status) is not int or exit_status != pair.green_exit_status:
        return [
            (
                f"its green receipt {pair.green_receipt} reads exit {green.get('exit_status')}, "
                f"where the pair names exit {pair.green_exit_status}"
            )
        ]
    return []


__all__ = [
    "GREEN_STEP_NAME",
    "PAIR_SCHEMA_ID",
    "GreenRunner",
    "PairReceipt",
    "PairVerdict",
    "pair_receipt_contradictions",
    "pair_verdict",
    "read_pair_receipt",
    "run_green",
    "run_pair",
]
