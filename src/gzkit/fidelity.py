"""Fidelity Assertions model, parser, and gate (ADR-0.0.73, OBPI-0.0.73-03).

``FidelityAssertion`` is a frozen Pydantic model that records one runnable
assertion from an ADR's ``## Fidelity Assertions`` block.  The parser reads
that block from an ADR file and the gate runs each command, filling in the
``observed`` exit code and ``result`` (``"pass"`` or ``"fail"``). Commands run
in a detached worktree at HEAD, never the live checkout (GHI #1156).
"""

import re
import shlex
import subprocess
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from gzkit.core.exceptions import PolicyBreachError
from gzkit.executables import resolve_argv

# ---------------------------------------------------------------------------
# Errors
# ---------------------------------------------------------------------------


class FidelityBlockMissingError(ValueError):
    """An ADR carries no ``## Fidelity Assertions`` block."""

    def __init__(self, adr_path: Path) -> None:
        """Build the message from ``adr_path``."""
        self.adr_path = adr_path
        super().__init__(
            f"No '## Fidelity Assertions' block found in {adr_path}. "
            "Every ADR Decision must carry a runnable Fidelity Assertions block "
            "(ADR-0.0.73 Boundary Invariant #4)."
        )


class FidelityBlockEmptyError(ValueError):
    """An ADR's Fidelity Assertions block has no data rows."""

    def __init__(self, adr_path: Path) -> None:
        """Build the message from ``adr_path``."""
        self.adr_path = adr_path
        super().__init__(
            f"'## Fidelity Assertions' block in {adr_path} contains no data rows. "
            "The table must have at least one claim/command/expected-exit row."
        )


class SelfReferentialFidelityError(PolicyBreachError):
    """A Fidelity Assertions row invokes the fidelity gate that evaluates it (GHI #702)."""

    def __init__(self, adr_path: Path, self_referential: list[FidelityAssertion]) -> None:
        """Build the message from ``adr_path``, ``self_referential``."""
        self.adr_path = adr_path
        rows = "\n".join(f"  - {a.claim!r} (command={a.command!r})" for a in self_referential)
        super().__init__(
            f"Fidelity gate: {len(self_referential)} self-referential assertion(s) "
            f"in {adr_path.name}:\n{rows}\n"
            "A row whose command invokes `gz adr fidelity` asserts the gate that "
            "evaluates it — it cannot fail while being evaluated and exercises no "
            "part of the ADR's thesis (GHI #702). Remove the row; keep only "
            "assertions that run the ADR's delivered surface."
        )


class FidelityAssertionsFailedError(PolicyBreachError):
    """One or more Fidelity Assertions returned an exit code other than expected."""

    def __init__(self, adr_id: str, failed: list[FidelityAssertion]) -> None:
        """Build the message from ``adr_id``, ``failed``."""
        self.adr_id = adr_id
        lines = "\n".join(
            f"  FAIL  {r.claim} (command={r.command!r}, "
            f"expected={r.expected_exit}, observed={r.observed}){failure_hint(r)}"
            for r in failed
        )
        super().__init__(
            f"Fidelity gate: {len(failed)} assertion(s) failed for {adr_id}:\n"
            f"{lines}\n"
            f"Fix the ADR's thesis against the running system, then re-run "
            f"`gz adr fidelity {adr_id}`."
        )


# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------


class FidelityAssertion(BaseModel):
    """One runnable assertion from an ADR Decision's Fidelity Assertions table.

    Fields
    ------
    adr_id          machine-stable ADR identifier slug
    claim           human-readable description of what this assertion tests
    command         shell command to run (split via shlex before subprocess)
    expected_exit   exit code the command must return for the assertion to pass
    observed        actual exit code recorded after the gate runs (None before)
    result          ``"pass"`` or ``"fail"`` after the gate runs (None before)
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    adr_id: str = Field(..., description="ADR identifier slug")
    claim: str = Field(..., description="Human-readable assertion description")
    command: str = Field(..., description="Command to run (shell=False)")
    expected_exit: int = Field(..., description="Expected exit code")
    observed: int | None = Field(None, description="Observed exit code (set by gate)")
    result: str | None = Field(None, description="'pass' or 'fail' (set by gate)")


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

_FIDELITY_HEADING_RE = re.compile(r"^##\s+Fidelity\s+Assertions\s*$", re.IGNORECASE)
_NEXT_HEADING_RE = re.compile(r"^##\s+")
_TABLE_ROW_RE = re.compile(r"^\s*\|(.+)\|\s*$")
_SEPARATOR_RE = re.compile(r"^\s*\|[-| :]+\|\s*$")


_SELF_REF_VERB = ("gz", "adr", "fidelity")


def is_self_referential_command(command: str) -> bool:
    """Return True when the command invokes the fidelity gate itself (``gz adr fidelity``).

    A fidelity assertion whose command runs the gate that evaluates it is
    tautological: the gate must reach the row to run it, so the row can never be
    red while it is being evaluated (GHI #702). Its subject is the parser, not
    the ADR's thesis — it inflates the witness count without exercising the
    delivered surface (#699's ``copy-vs-self`` theater signature).

    Detection is a contiguous ``gz adr fidelity`` token run anywhere in the
    command (a leading ``uv run`` wrapper is transparent), which is the only
    shape that re-enters the gate. A command we cannot tokenize is not
    self-referential — the gate runner already reports it as unrunnable.

    Returns:
        True when the tokenized command contains the `gz adr fidelity` token run; False otherwise,
        including when it cannot be tokenized.

    """
    try:
        tokens = shlex.split(command)
    except ValueError:
        return False
    run = _SELF_REF_VERB
    return any(tuple(tokens[i : i + len(run)]) == run for i in range(len(tokens) - len(run) + 1))


def _strip_inline_code(cell: str) -> str:
    """Strip surrounding markdown inline-code backticks from a command cell.

    ADR authors naturally wrap a command in ``backticks`` (it renders as code in
    the table). The gate runs the cell via ``shlex.split(command, shell=False)``,
    so a literal backtick makes the first token ```uv`` — not an executable —
    yielding an opaque ``observed=-1`` (GHI #673). Stripping surrounding backticks
    makes the natural authoring form runnable; a bare command is unaffected.

    Returns:
        The cell with surrounding whitespace and backticks removed.

    """
    return cell.strip().strip("`").strip()


def _extract_fidelity_block(text: str) -> list[str]:
    """Return lines between the ## Fidelity Assertions heading and the next H2."""
    lines = text.splitlines()
    in_block = False
    block: list[str] = []
    for line in lines:
        if _FIDELITY_HEADING_RE.match(line):
            in_block = True
            continue
        if in_block:
            if _NEXT_HEADING_RE.match(line):
                break
            block.append(line)
    return block


def parse_fidelity_assertions(adr_path: Path) -> list[FidelityAssertion]:
    """Parse the ``## Fidelity Assertions`` block from an ADR file.

    Returns one ``FidelityAssertion`` per data row in the table.  The
    ``observed`` and ``result`` fields are ``None`` until the gate runs.

    Returns
    -------
    list[FidelityAssertion]
        One assertion per data row whose expected-exit cell parses as an integer, with
        ``observed`` and ``result`` set to None.

    Raises
    ------
    FidelityBlockMissingError
        If the block is absent (a ``ValueError``).
    FidelityBlockEmptyError
        If no data rows are found (a ``ValueError``).
    SelfReferentialFidelityError
        If any row's command is self-referential (GHI #702; a ``PolicyBreachError``).

    """
    text = adr_path.read_text(encoding="utf-8")
    adr_id = adr_path.stem

    block = _extract_fidelity_block(text)
    if not block:
        raise FidelityBlockMissingError(adr_path)

    assertions: list[FidelityAssertion] = []
    header_seen = False
    for line in block:
        if not _TABLE_ROW_RE.match(line):
            continue
        if _SEPARATOR_RE.match(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        if not header_seen:
            header_seen = True
            continue
        claim, command, expected_exit_str = cells[0], cells[1], cells[2]
        try:
            expected_exit = int(expected_exit_str.strip())
        except ValueError:
            continue
        assertions.append(
            FidelityAssertion(
                adr_id=adr_id,
                claim=claim.strip(),
                command=_strip_inline_code(command),
                expected_exit=expected_exit,
                observed=None,
                result=None,
            )
        )

    if not assertions:
        raise FidelityBlockEmptyError(adr_path)

    # Self-referential rows are a policy breach, NOT a structural (ValueError)
    # defect: they parse cleanly. Raise PolicyBreachError (exit 3) so every
    # consumer hard-blocks — the absence handlers in assert_fidelity_for_ceremony
    # and adr_fidelity_cmd catch ValueError only, and must never downgrade a
    # tautological block to a silent "no block" warning (GHI #702).
    self_referential = [a for a in assertions if is_self_referential_command(a.command)]
    if self_referential:
        raise SelfReferentialFidelityError(adr_path, self_referential)
    return assertions


# ---------------------------------------------------------------------------
# Gate
# ---------------------------------------------------------------------------

#: ``observed`` sentinel: the committed-state worktree could not be built, so the
#: command was never run anywhere (GHI #1156). Distinct from ``-1``, which means
#: the command itself could not be executed.
WORKTREE_UNAVAILABLE = -2


def _run_in(assertion: FidelityAssertion, worktree: Path, project_root: Path) -> int:
    """Run one assertion with *worktree* as its cwd; return its exit code.

    ``uv run`` and ``python`` resolve the worktree's ``src`` through the live,
    unsynced venv (``demo_env``, the GHI #1093 Stage-4 Demo environment), so no
    command reaches the live checkout through its cwd or its interpreter.

    Returns:
        The command's exit code, or -1 when it cannot be tokenized or spawned.

    """
    from gzkit.governance.stage4_evidence import demo_env  # noqa: PLC0415

    try:
        proc = subprocess.run(  # noqa: S603 — runs in a disposable worktree
            resolve_argv(shlex.split(assertion.command)),
            cwd=worktree,
            env=demo_env(project_root, worktree),
            capture_output=True,
            check=False,
        )
    except OSError, ValueError:
        return -1
    return proc.returncode


def _restore_head(worktree: Path, head: str) -> bool:
    """Return *worktree* to exactly the commit *head*; report whether it worked.

    A forced detached checkout undoes tracked edits, deletions and a moved HEAD;
    ``clean -ffdx`` removes untracked and ignored files. What the next row sees
    is then the committed tree and nothing a previous row left (GHI #1156).

    Returns:
        True when both the forced checkout and the clean exit 0, otherwise False.

    """
    from gzkit.red_witness import _git  # noqa: PLC0415

    checkout = _git(["checkout", "--force", "--quiet", "--detach", head], worktree)
    if checkout.returncode != 0:
        return False
    return _git(["clean", "-ffdxq"], worktree).returncode == 0


def run_fidelity_gate(
    assertions: list[FidelityAssertion],
    adr_id: str,
    project_root: Path,
) -> list[FidelityAssertion]:
    """Run each assertion against the committed tree and return updated assertions.

    The gate grades the ADR's shipped state, so every command runs in a detached
    worktree at ``project_root``'s HEAD, never in the live checkout: uncommitted
    or untracked files cannot satisfy an assertion, and a command that writes
    cannot mutate the tree, ledger or canon being attested (GHI #1156, operator
    ruling 2026-10-01). When no worktree can be built, or one cannot be restored
    to HEAD, the assertion fails closed with ``observed=WORKTREE_UNAVAILABLE``
    and is never run live.

    One worktree serves the whole run and is restored to HEAD before every row
    after the first, so each row still starts from exactly the committed tree.
    Building a fresh checkout per row cost a full checkout of the repository
    each time: the ADR-0.0.73 self-check took 190 s on windows-latest for seven
    rows (unit-tier profile run 38984988910).

    Each assertion's ``observed`` is set to the subprocess return code and
    ``result`` is ``"pass"`` when ``observed == expected_exit`` else ``"fail"``.
    Pydantic frozen models are immutable; new instances are created via
    ``model_copy(update=...)``.

    Returns:
        A copy of each assertion with `observed` set to its exit code (WORKTREE_UNAVAILABLE when it
        could not be run) and `result` set to "pass" when that equals the expected exit, else
        "fail".

    Raises:
        NestedWitnessError: a witness above this run already witnesses the repository, or
            two witnesses are above it; the refusal is not an unavailable worktree (GHI #1422).

    """
    from gzkit.red_witness import base_tree_worktree, resolve_base_commit  # noqa: PLC0415
    from gzkit.red_witness_errors import NestedWitnessError  # noqa: PLC0415

    observed: list[int] = []
    try:
        head = resolve_base_commit(project_root)
        with base_tree_worktree(project_root, head) as worktree:
            for index, assertion in enumerate(assertions):
                if index and not _restore_head(worktree, head):
                    observed.append(WORKTREE_UNAVAILABLE)
                    continue
                observed.append(_run_in(assertion, worktree, project_root))
    except NestedWitnessError:
        # A refused witness is not an unavailable worktree: its recovery prose reaches
        # the caller rather than an assertion recorded as unrunnable (GHI #1422).
        raise
    except RuntimeError, OSError, subprocess.SubprocessError:
        pass
    observed += [WORKTREE_UNAVAILABLE] * (len(assertions) - len(observed))
    return [
        assertion.model_copy(
            update={
                "observed": code,
                "result": "pass" if code == assertion.expected_exit else "fail",
            }
        )
        for assertion, code in zip(assertions, observed, strict=True)
    ]


def failure_hint(assertion: FidelityAssertion) -> str:
    """Name the cause of a runner sentinel so a failure is actionable (GHI #673, #1156)."""
    if assertion.observed == WORKTREE_UNAVAILABLE:
        return (
            " — not run: no detached worktree at HEAD could be built, and fidelity "
            "assertions never run in the live checkout (GHI #1156)"
        )
    if assertion.observed == -1:
        return (
            " — command could not be executed (not found or unparseable; "
            "check for stray markdown backticks or a shell builtin, "
            "not a real exit-code mismatch)"
        )
    return ""


# ---------------------------------------------------------------------------
# Ceremony gate — the single bound gate both closeout and audit consume
# ---------------------------------------------------------------------------


def assert_fidelity_for_ceremony(
    adr_path: Path, adr_id: str, project_root: Path
) -> list[FidelityAssertion]:
    """Run the ADR's Fidelity Assertions as a ceremony gate (ADR-0.0.73, OBPI-04).

    This is the one bound gate that BOTH the closeout ceremony and the audit
    ceremony invoke, replacing the prose 'Demonstrate Value' step. Parses the
    ADR's ``## Fidelity Assertions`` block and runs each assertion against the
    committed tree at ``project_root``'s HEAD (``run_fidelity_gate``, GHI #1156).

    Absence policy (graceful migration, operator-ratified 2026-06-17): the ADR
    scopes out back-filling fidelity assertions onto already-VALIDATED ADRs (that
    is the forced follow-up sweep). So when an ADR carries NO block, the gate
    emits a loud warning (the absence is flagged, not silently accepted — the
    prose step is still gone) but does NOT block. Hard presence-enforcement stays
    at ADR closeout (Boundary Invariant #4) and the new-ADR template. When a
    block IS present, the gate hard-runs and a failed assertion blocks.

    Returns
    -------
    list[FidelityAssertion]
        The run assertions, all passing, when the gate is green; an empty list when the
        ADR has no Fidelity Assertions block (a warning is emitted).

    Raises
    ------
    FidelityAssertionsFailedError
        when a present block has any failing assertion (observed != expected); a
        ``PolicyBreachError``.

    """
    try:
        assertions = parse_fidelity_assertions(adr_path)
    except ValueError:
        # Warning is a log, not a result — route to stderr so `--json` stdout
        # stays valid JSON (CLI output contract; `.claude/rules/cli.md`).
        from rich.console import Console  # noqa: PLC0415

        Console(stderr=True).print(
            f"[yellow]Fidelity gate (warning):[/yellow] {adr_id} has no "
            "'## Fidelity Assertions' block. The prose 'Demonstrate Value' step "
            "is removed (ADR-0.0.73, OBPI-0.0.73-04); presence is enforced at ADR "
            "closeout (Boundary Invariant #4). Author a block before closeout."
        )
        return []

    results = run_fidelity_gate(assertions, adr_id=adr_id, project_root=project_root)
    failed = [r for r in results if r.result == "fail"]
    if failed:
        raise FidelityAssertionsFailedError(adr_id, failed)
    return results
