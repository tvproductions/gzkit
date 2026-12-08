"""gz arb CLI — ARB (Agent Self-Reporting) middleware dispatcher.

Wraps QA commands (ruff, ty, unittest, coverage, etc.) and emits validated
JSON receipts for attestation evidence. See `AGENTS.md` § Attestation for the
binding rule contract, `docs/governance/arb-middleware.md` for the middleware
deep-dive, and `src/gzkit/arb/` for the implementation.

@covers REQ-0.25.0-33-01
@covers REQ-0.25.0-33-02
@covers REQ-0.25.0-33-03
@covers REQ-0.25.0-33-05
"""

import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING

from gzkit.arb.advisor import collect_arb_advice, render_arb_advice_text
from gzkit.arb.pair_reporter import run_pair
from gzkit.arb.patterns import collect_patterns, render_patterns_compact, render_patterns_markdown
from gzkit.arb.ruff_reporter import run_ruff_via_arb
from gzkit.arb.step_reporter import DEFAULT_MAX_OUTPUT_CHARS, run_step_via_arb
from gzkit.arb.validator import (
    CANONICAL_STEP_COMMANDS,
    render_validation_text,
    validate_receipts,
)
from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.common import get_project_root
from gzkit.commit_witness import run_commit_witness
from gzkit.mx.inspection_points import is_point_id

if TYPE_CHECKING:
    from gzkit.commit_witness import CommitWitness

_INTERNAL_ERROR = 2
#: Commit-mode verdicts that exit 1: a guard nothing in the fix can fail on.
_FAILING_COMMIT_VERDICTS = frozenset({"undriven", "no-tests"})


def arb_ruff_cmd(
    *,
    paths: list[str] | None = None,
    fix: bool = False,
    quiet: bool = False,
    soft_fail: bool = False,
) -> int:
    """Run ruff via ARB and emit a lint receipt."""
    try:
        exit_status, _ = run_ruff_via_arb(
            paths=paths,
            fix=fix,
            quiet=quiet,
            soft_fail=soft_fail,
        )
    except OSError as exc:
        print(f"arb: internal error: {exc}", file=sys.stderr)
        return _INTERNAL_ERROR
    return exit_status


def _record_commit_witness(witness: CommitWitness, project_root: Path, duration_ms: int) -> str:
    """Write the commit-mode receipt and book it in the ledger; return its id (GHI #1152).

    ``ghi-close`` cites this verdict when it closes a direct fix, so a run that left
    only terminal output left nothing a reader could resolve.

    Returns:
        The receipt id (the receipt file's stem).

    """
    from gzkit.arb.red_reporter import build_red_commit_receipt, write_red_commit_receipt
    from gzkit.ledger import Ledger
    from gzkit.ledger_events import red_commit_receipt_emitted_event

    exit_status = 1 if witness.verdict in _FAILING_COMMIT_VERDICTS else 0
    receipt = build_red_commit_receipt(witness, exit_status=exit_status, duration_ms=duration_ms)
    receipt_id = write_red_commit_receipt(receipt, project_root).stem
    Ledger(project_root / ".gzkit" / "ledger.jsonl").append(
        red_commit_receipt_emitted_event(
            commit=witness.commit,
            receipt_id=receipt_id,
            verdict=witness.verdict,
            exit_status=exit_status,
        )
    )
    return receipt_id


def _arb_red_commit(commit: str, quiet: bool) -> int:
    """Witness every production hunk ``commit`` added against its own tests (GHI #927)."""
    from gzkit.commands.common import get_project_root
    from gzkit.commit_witness import run_commit_witness

    project_root = get_project_root()
    started = time.perf_counter()
    try:
        witness = run_commit_witness(project_root, commit)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"arb red: cannot run commit witness: {exc}", file=sys.stderr)
        return _INTERNAL_ERROR
    duration_ms = int((time.perf_counter() - started) * 1000)
    receipt_id = _record_commit_witness(witness, project_root, duration_ms)
    if not quiet:
        print(
            f"arb red commit={witness.commit[:12]} verdict={witness.verdict} receipt={receipt_id}"
        )
        for hunk in witness.hunks:
            reason = f" ({hunk.reason})" if hunk.reason else ""
            print(f"  {hunk.outcome:<12} {hunk.label}{reason}")
    if witness.verdict == "no-tests":
        print(
            f"RED WITNESS FAILED: {witness.commit[:12]} {witness.detail}. A guard added "
            "without a test that fails when it is removed is protected by nothing "
            "(AGENTS.md § DO IT RIGHT Rule 6). Add a test to the fix that asserts the "
            "guard's behavior.",
            file=sys.stderr,
        )
        return 1
    if witness.verdict == "undriven":
        labels = ", ".join(h.label for h in witness.undriven)
        print(
            f"RED WITNESS FAILED: reverting {labels} left every test in "
            f"{witness.commit[:12]}'s own test modules passing, so no test there can fail "
            "when that guard is removed (GHI #927). Add an assertion that fails without "
            "the hunk, in the same commit's tests.",
            file=sys.stderr,
        )
        return 1
    if witness.verdict == "inconclusive":
        # A void experiment has no hunk rows, so its reason is the witness's detail.
        cause = (
            f"at least one hunk of {witness.commit[:12]} could not be graded (see the "
            "per-hunk reasons)"
            if witness.hunks
            else f"{witness.commit[:12]}: {witness.detail}"
        )
        print(
            f"RED WITNESS INCONCLUSIVE: {cause}. This is a claim about the run, not a "
            "finding about the tests.",
            file=sys.stderr,
        )
    return 0


#: The red-witness point shapes a pair is for (RP-12 rulings 268 and 274).
_RED_POINT_SUFFIX = "/red"
_DECLARED_RED_INFIX = "/red/"


def arb_pair_cmd(*, commit: str, point: str, quiet: bool = False, as_json: bool = False) -> int:
    """Run a code control's red-green pair over one commit (RP-12 rulings 270, 272 and 274).

    The red run is `gz arb red --commit`'s hunk reversion, receipted and booked as that
    verb books it; the green run is the commit's own test modules on its own tree,
    receipted as an ARB step; the pair receipt names the point, the commit, both
    receipts and its verdict, which `gz wp inspect --pair-receipt` takes.

    Returns:
        0 when the pair is paired; 1 when it is not, the point is no red-witness point,
        or it is a skill's or rule's, whose pair is RP-13's self-test receipt; 2 when a
        run cannot be made.

    """
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json, quiet=quiet))
    if not is_point_id(point) or not (
        point.endswith(_RED_POINT_SUFFIX) or _DECLARED_RED_INFIX in point
    ):
        fmt.emit_error(
            f"arb pair: --point {point!r} is no red-witness point; a pair is run for "
            "<TAG-id>/red or <order-id>/red/<kind>:<name> (RP-12 rulings 268 and 274). Run it "
            "for the red point `gz wp inspect` owes, e.g. `uv run gz arb pair --commit <sha> "
            "--point TAG-0001-stamp-hook/red`."
        )
        return 1
    declared_kind = point.partition(_DECLARED_RED_INFIX)[2].partition(":")[0]
    if declared_kind in {"skill", "rule"}:
        fmt.emit_error(
            f"arb pair: --point {point!r} is a {declared_kind}'s red witness, whose pair is "
            "its declared self-test's receipt, which RP-13 builds; `gz arb pair` runs a code "
            "control's pair alone (RP-12 ruling 270). Run it for a validator, check or hook "
            "point, e.g. `uv run gz arb pair --commit HEAD --point TAG-0001-stamp-hook/red`."
        )
        return 1
    project_root = get_project_root()
    started = time.perf_counter()
    try:
        witness = run_commit_witness(project_root, commit)
        red_receipt = _record_commit_witness(
            witness, project_root, int((time.perf_counter() - started) * 1000)
        )
        pair, payload = run_pair(project_root, point, witness, red_receipt)
    except (OSError, RuntimeError, ValueError) as exc:
        fmt.emit_error(f"arb pair: cannot run the pair: {exc}")
        return _INTERNAL_ERROR
    green = "skipped" if pair.green_exit_status is None else f"exit {pair.green_exit_status}"
    fmt.emit(
        payload
        if as_json
        else "\n".join(
            [
                (
                    f"arb pair point={pair.point} commit={pair.commit[:12]} "
                    f"verdict={pair.verdict} receipt={pair.run_id}"
                ),
                f"  red   {pair.red_verdict:<12} {pair.red_receipt}",
                f"  green {green:<12} {pair.green_receipt or 'no test module to run'}",
            ]
        )
    )
    if pair.verdict != "paired":
        recovery = _pair_recovery(pair.red_verdict, pair.green_exit_status)
        fmt.emit_error(
            f"PAIR NOT PAIRED: {pair.point} on {pair.commit[:12]} needs every hunk killed "
            f"(red: {pair.red_verdict}) and the commit's tests passing on its own tree "
            f"(green: {pair.green_exit_status}), so no red-witness inspection can sign it "
            f"(RP-12 rulings 267 and 274). {recovery}"
            f" Then re-run `uv run gz arb pair --commit <sha> --point {pair.point}`."
        )
        return 1
    return 0


def _pair_recovery(red_verdict: str, green_exit: int | None) -> str:
    """Name what makes an unpaired commit pair, by its first failing half (rulings 267, 274).

    Returns:
        The recovery for the red run's verdict, else for the green run.

    """
    if red_verdict == "no-tests":
        return (
            "The commit touches no test module, so nothing can fail when its guard is "
            "removed: commit the control's test with the guard."
        )
    if red_verdict == "undriven":
        return (
            "A hunk is reverted with every test still passing: add an assertion that fails "
            "without it, in the commit's own tests."
        )
    if red_verdict == "no-production-hunks":
        return (
            "The commit changes no production code, so it restores no control: pair the "
            "commit that restores it."
        )
    if red_verdict == "inconclusive":
        return "The red run could not grade a hunk, a claim about the run: run it again."
    if green_exit is None:
        return (
            "The green run did not run, the commit carrying no test module of its own: "
            "commit the control's test with it."
        )
    # A green run past the test-run bound is booked as exit 1 too; its receipt says which.
    return (
        f"The commit's tests exit {green_exit} on its own tree, failing or running past the "
        "test-run bound, as its green receipt's output says: make them pass in the commit, "
        "within the bound."
    )


def arb_red_cmd(
    *,
    req: str | None = None,
    commit: str | None = None,
    base: str | None = None,
    obpi: str | None = None,
    quiet: bool = False,
) -> int:
    """Witness a test failing without the code it covers (GHI #642, #927).

    ``--req``: exit 0 means a RED was witnessed (``assertion`` or the weaker
    ``error``); exit 1 means the test PASSED with the production hunks withheld — it
    cannot fail, so it proves nothing. ``--commit``: exit 1 when a hunk the commit
    added survives being reverted, or the commit touches no test module.

    Returns:
        Exit code. 0 when a RED is witnessed, when the witness reports nothing to test, or when
        the verdict is inconclusive (in both modes; inconclusive witnesses nothing either way).
        1 when neither ``--req`` nor ``--commit`` is given, no ``@covers`` test covers the REQ,
        the test passes with production hunks withheld, or the commit's verdict is ``no-tests``
        or ``undriven``. The internal-error code when the base-tree or commit witness cannot run.

    """
    if commit is not None:
        return _arb_red_commit(commit, quiet)
    if req is None:
        print("arb red: pass --req or --commit.", file=sys.stderr)
        return 1
    from gzkit.arb.red_reporter import run_red_via_arb
    from gzkit.commands.common import get_project_root
    from gzkit.ledger import Ledger
    from gzkit.ledger_events import red_receipt_emitted_event
    from gzkit.red_witness import resolve_covering_test_names

    project_root = get_project_root()
    test_names = resolve_covering_test_names(project_root, req)
    if not test_names:
        print(
            f"arb red: no @covers test found for {req}. A BEHAVIOR REQ with no covering "
            "test is a coverage defect, not a falsifiability one — run `uv run gz covers` "
            "and author the covering test first.",
            file=sys.stderr,
        )
        return 1

    try:
        witness, receipt_path = run_red_via_arb(
            project_root=project_root,
            req_id=req,
            test_names=test_names,
            base_commit=base,
            obpi_id=obpi,
        )
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"arb red: cannot run base-tree witness: {exc}", file=sys.stderr)
        return _INTERNAL_ERROR

    Ledger(project_root / ".gzkit" / "ledger.jsonl").append(
        red_receipt_emitted_event(
            req_id=req,
            receipt_id=str(receipt_path.stem),
            failure_class=witness.failure_class,
            base_commit=witness.base_commit,
            base_provenance=witness.base_provenance,
            obpi_id=obpi,
            test_names=witness.test_names,
        )
    )

    if not quiet:
        print(
            f"arb red req={req} base={witness.base_commit[:12]} "
            f"failure_class={witness.failure_class} receipt={receipt_path}"
        )

    if witness.failure_class == "not-applicable":
        # The witness carries its own reason: nothing withheld, or a base run that tested nothing.
        print(witness.output_tail.strip(), file=sys.stderr)
        return 0
    if not witness.is_conclusive:
        print(
            f"RED WITNESS INCONCLUSIVE: {req}'s test failed with an ERROR against the "
            f"RECONSTRUCTED base {witness.base_commit[:12]} (the parent of the commit that "
            "introduced the test). On that tree an error is as likely to be unrelated "
            "drift as the missing implementation, so it witnesses nothing either way — "
            "and counting it would let a hollow test in old code clear this gate. This is "
            "NOT a finding about the test. To get a real verdict, run the witness while "
            "the production change is still in the working tree (GHI #849).",
            file=sys.stderr,
        )
        return 0
    if witness.failure_class == "none":
        print(
            f"RED WITNESS FAILED: {req}'s covering test PASSED against base commit "
            f"{witness.base_commit[:12]} with the production hunks withheld. A test that "
            "passes without its implementation cannot fail when the business logic "
            "changes (AGENTS.md § DO IT RIGHT Rule 6), so it witnesses nothing. Rewrite "
            "the test to assert the REQ's semantics, then re-run `uv run gz arb red "
            f"--req {req}`.",
            file=sys.stderr,
        )
        return 1
    if witness.failure_class == "error" and not quiet:  # working-tree only: see above
        print(
            f"weak RED: {req}'s test failed with an error, not an assertion — it failed "
            "for the wrong reason (usually a not-yet-existing symbol). Recorded as "
            "failure_class=error; never equate this with an assertion RED.",
            file=sys.stderr,
        )
    return 0


def arb_step_cmd(
    *,
    name: str,
    argv: list[str],
    quiet: bool = False,
    soft_fail: bool = False,
    max_output_chars: int | None = None,
) -> int:
    """Run an arbitrary command via ARB and emit a step receipt."""
    try:
        exit_status, _ = run_step_via_arb(
            name=name,
            cmd=argv,
            quiet=quiet,
            soft_fail=soft_fail,
            max_output_chars=(
                DEFAULT_MAX_OUTPUT_CHARS if max_output_chars is None else max_output_chars
            ),
        )
    except ValueError as exc:
        print(f"arb: invalid step invocation: {exc}", file=sys.stderr)
        return _INTERNAL_ERROR
    except OSError as exc:
        print(f"arb: internal error: {exc}", file=sys.stderr)
        return _INTERNAL_ERROR
    return exit_status


def arb_ty_cmd(*, argv: list[str], quiet: bool = False) -> int:
    """Run the locked ty (`uv run ty`) via ARB step wrapper (RO-9 tranche 2)."""
    return arb_step_cmd(name="ty", argv=["uv", "run", "ty", *argv], quiet=quiet)


def arb_typecheck_cmd(*, quiet: bool = False) -> int:
    """Run the canonical ``gz typecheck`` command via ARB step wrapper.

    This is the Heavy-lane attestation receipt form for type checks: it wraps
    the exact command ``gz typecheck`` (and therefore ``gz closeout``) runs,
    so ARB receipts cannot claim "types clean" against a scope that diverges
    from the governance gate. See GHI #199.

    The argv is READ from ``CANONICAL_STEP_COMMANDS`` for the same reason
    ``quality.run_typecheck`` reads it: a third hand-spelled copy of the command
    is a third place the #199 divergence can re-enter.

    Returns:
        The exit code of the wrapped ``gz typecheck`` step.

    """
    return arb_step_cmd(
        name="typecheck", argv=list(CANONICAL_STEP_COMMANDS["typecheck"]), quiet=quiet
    )


def arb_coverage_cmd(*, argv: list[str], quiet: bool = False) -> int:
    """Run coverage via ARB step wrapper.

    With no arguments this is the canonical full-suite coverage run, READ from
    ``CANONICAL_STEP_COMMANDS`` exactly as ``arb_typecheck_cmd`` reads its entry
    (GHI #1027): the canonical argv is the parallel runner, which ``coverage
    <args>`` cannot spell, so without this form the verb named ``coverage`` could
    only emit receipts ``gz arb validate`` rejects. With arguments it forwards to
    coverage.py as before (``gz arb coverage report --fail-under=40``).

    Returns:
        The exit code of the wrapped coverage step.

    """
    if not argv:
        return arb_step_cmd(
            name="coverage", argv=list(CANONICAL_STEP_COMMANDS["coverage"]), quiet=quiet
        )
    return arb_step_cmd(name="coverage", argv=["uv", "run", "coverage", *argv], quiet=quiet)


def arb_validate_cmd(*, limit: int = 50, as_json: bool = False) -> int:
    """Validate recent ARB receipts against their JSON schemas."""
    try:
        result = validate_receipts(limit=limit)
    except OSError as exc:
        print(f"arb: internal error: {exc}", file=sys.stderr)
        return _INTERNAL_ERROR

    if as_json:
        sys.stdout.write(result.model_dump_json(indent=2) + "\n")
    else:
        sys.stdout.write(render_validation_text(result))

    return 1 if result.invalid > 0 else 0


def arb_advise_cmd(*, limit: int = 50, as_json: bool = False) -> int:
    """Summarize recent ARB receipts into actionable recommendations."""
    try:
        advice = collect_arb_advice(limit=limit)
    except OSError as exc:
        print(f"arb: internal error: {exc}", file=sys.stderr)
        return _INTERNAL_ERROR

    if as_json:
        sys.stdout.write(advice.model_dump_json(indent=2) + "\n")
    else:
        sys.stdout.write(render_arb_advice_text(advice))

    return 0


def arb_patterns_cmd(
    *,
    limit: int = 500,
    as_json: bool = False,
    compact: bool = False,
) -> int:
    """Extract recurring anti-patterns from ARB receipts."""
    try:
        report = collect_patterns(limit=limit)
    except OSError as exc:
        print(f"arb: internal error: {exc}", file=sys.stderr)
        return _INTERNAL_ERROR

    if as_json:
        sys.stdout.write(report.model_dump_json(indent=2) + "\n")
    elif compact:
        sys.stdout.write(render_patterns_compact(report))
    else:
        sys.stdout.write(render_patterns_markdown(report))

    return 0


def arb_archive_cmd(
    *,
    older_than: str = "30d",
    dry_run: bool = False,
    as_json: bool = False,
) -> int:
    """Relocate aged, uncited ARB receipts into artifacts/receipts/archive/."""
    from datetime import UTC, datetime

    from gzkit.arb.archive import execute_receipt_archive, plan_receipt_archive
    from gzkit.arb.paths import receipts_root
    from gzkit.cli.helpers.durations import parse_older_than_days

    older_than_days = parse_older_than_days(older_than)
    try:
        root = receipts_root()
        plan = plan_receipt_archive(
            root=root,
            base_path=Path.cwd(),
            older_than_days=older_than_days,
            now=datetime.now(UTC),
        )
        result = None if dry_run else execute_receipt_archive(plan, root=root)
    except OSError as exc:
        print(f"arb: internal error: {exc}", file=sys.stderr)
        return _INTERNAL_ERROR

    payload = result if result is not None else plan
    if as_json:
        sys.stdout.write(payload.model_dump_json(indent=2) + "\n")
        return 0

    header = "Receipt archive plan (dry-run)" if dry_run else "Receipt archive"
    lines = [
        header,
        f"  Root: {root}",
        f"  Older than: {older_than_days}d",
        f"  Eligible: {len(plan.eligible)}",
        f"  Skipped (cited in ledger): {len(plan.skipped_cited)}",
        f"  Skipped (newer than threshold): {len(plan.skipped_recent)}",
        f"  Skipped (undatable): {len(plan.skipped_undatable)}",
        f"  Skipped (name conflict in archive/): {len(plan.skipped_conflict)}",
        f"  Skipped (not ARB-emitted): {len(plan.skipped_foreign)}",
    ]
    if result is None:
        lines.append("  Use without --dry-run to relocate.")
    else:
        lines.append(f"  Moved: {len(result.moved)}")
        if result.skipped_conflict:
            lines.append(f"  Skipped at execution (race): {len(result.skipped_conflict)}")
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


__all__ = [
    "arb_advise_cmd",
    "arb_archive_cmd",
    "arb_coverage_cmd",
    "arb_patterns_cmd",
    "arb_ruff_cmd",
    "arb_step_cmd",
    "arb_ty_cmd",
    "arb_typecheck_cmd",
    "arb_validate_cmd",
]
