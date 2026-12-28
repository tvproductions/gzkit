"""Production-callable entrypoints for the qc negative controls (OBPI-0.0.74-16).

Each ``_ep_<claim>`` is the PRODUCTION enforcement path the meta-validator runner
invokes against the violation built by the paired ``_build_<claim>`` fixture in
``_qc_negative_controls.py``. The runner (``enforcement._run_single_claim``) calls
``entrypoint(fixture())`` and decides catch/no-catch from the ONE uniform signal
``bool(result)`` — a non-empty ``list[ValidationError]`` or a non-zero exit-style int
means the violation was caught (PASS); a falsy result means the entrypoint did NOT
catch it (FACADE).

These are direct, named module-level callables resolving into ``src/gzkit/**`` — never
``lambda`` or ``functools.partial`` pre-binding a forcing kwarg (ADR-0.0.74 Boundary
Invariant #7). Each runs the real validator against whatever the fixture built; a clean
fixture would make the entrypoint pass, surfacing the claim as a FACADE.

Split out of ``_qc_negative_controls.py`` for module-size discipline
(`.claude/rules/pythonic.md` § Size Limits).
"""

import contextlib
import http.server
import json
import threading
from pathlib import Path
from typing import TYPE_CHECKING, override

from gzkit.core.validation_rules import ValidationError

if TYPE_CHECKING:
    from collections.abc import Generator, Sequence

    from gzkit.enforcement import EnforcementClaimRecord
    from gzkit.governance.trust_audits.theater_signature_scan import TheaterSignatureFinding


def _command_fails(command: str, root: Path, *, expected_exit: int) -> int:
    """Exit-style signal: 1 only if the command exits with ``expected_exit`` in ``root``.

    ``expected_exit`` is the exit code the tool documents for "I ran, and the
    subject violated the claim". Any OTHER non-zero exit means the tool did not
    reach that verdict — it failed to launch (``returncode -1``), bailed on
    configuration, or crashed. Scoring those as "caught" is what let a negative
    control stay green after its enforcement was deleted entirely: the claim's
    §5 clause (c) obligation is to assert the production path fails *for the
    reason the claim names*, and a bare ``not success`` cannot express that
    (GHI #699 generator #1).

    Returns:
        1 when *command* exits with exactly ``expected_exit`` in *root*; 0 for any other exit code,
        success included.

    """
    from gzkit.quality import run_command  # noqa: PLC0415

    return 1 if run_command(command, cwd=root).returncode == expected_exit else 0


def _gz_command_fails(
    verb: tuple[str, ...],
    root: Path,
    *,
    expected_exit: int,
    expect_output: str | None = None,
) -> int:
    """``_command_fails`` for a gz-owned verb, pinned to the WORKING TREE.

    ``uv run gz <verb>`` resolves ``gz`` from PATH. Under a bare (non-``uv run``)
    invocation that is the installed wheel — observed at ``~/.local/bin/gz`` —
    so gutting ``src/gzkit/`` leaves every gz-backed negative control green. §5
    clause (b) requires the control run the real path in its **production**
    configuration, and the wheel is not the tree under test (GHI #699
    generator #5).

    ``sys.executable -m gzkit`` re-enters the interpreter that already imported
    this module, so the code under test is definitionally the working tree.
    Argv is passed as a sequence — never a shell string — per
    `.claude/rules/cross-platform.md`.

    ``expect_output`` is required wherever the CLI cannot express the difference in
    its exit code. ``GzCliError`` ("gzkit not initialized"), an uncaught exception,
    and a genuine audit finding ALL exit 1 (``core/exceptions.py`` default, mapped in
    ``cli/helpers/exit_codes.py``, plus the generic handler in ``cli/main.py``), so on
    a gz verb ``expected_exit`` alone cannot discriminate. The output substring is the
    only channel that can.

    Returns:
        The ``_command_fails_argv`` signal for ``python -m gzkit <verb>``: 1 on the expected exit
        (and expected output, when given), else 0.

    """
    import sys  # noqa: PLC0415

    return _command_fails_argv(
        [sys.executable, "-m", "gzkit", *verb],
        root,
        expected_exit=expected_exit,
        expect_output=expect_output,
    )


#: Child-environment pins making captured NC output machine-comparable (GHI #793).
#:
#: ``expect_output`` compares a literal against captured stdout, and Rich's
#: highlighter rewrites that text — its number rule wrapped SGR codes INSIDE an
#: identifier (``OBPI-\x1b[1;36m0.0\x1b[0m.…``), so the literal no longer occurred
#: and the control reported FACADE against a check that had caught its violation.
#:
#: ``capture_output=True`` means the child never owns a TTY, so Rich's own
#: is-a-terminal test would normally disable colour by itself. ``FORCE_COLOR``
#: overrides exactly that test, which is why inheriting the parent environment is
#: not safe: the verdict becomes a function of the operator's terminal, green in
#: CI and red on a developer machine. Both pins are needed and neither is
#: redundant — ``FORCE_COLOR`` is honoured for ANY value including the empty
#: string, so it must be UNSET rather than blanked, and ``NO_COLOR`` then states
#: the intent positively for other renderers.
_NC_PRESENTATION_PINS = {"FORCE_COLOR": None, "NO_COLOR": "1"}


def _command_fails_argv(
    argv: list[str],
    root: Path,
    *,
    expected_exit: int,
    expect_output: str | None = None,
) -> int:
    """Sequence-form companion to ``_command_fails`` (same discrimination contract).

    The child runs with colour pinned OFF (``_NC_PRESENTATION_PINS``) so the
    ``expect_output`` channel compares against the text the CLI emits, not
    against a presentation-decorated rendering of it. Pinned here rather than at
    each fixture because the exposure belongs to the channel: only one of the six
    ``expect_output`` controls carries a digit-bearing substring today, and the
    other five survive by phrasing rather than by construction (GHI #793).

    Returns:
        1 when *argv* exits with ``expected_exit`` and, if ``expect_output`` is given, its stdout or
        stderr contains it; otherwise 0.

    """
    from gzkit.quality import run_command  # noqa: PLC0415

    result = run_command(argv, cwd=root, env_overrides=_NC_PRESENTATION_PINS)
    if result.returncode != expected_exit:
        return 0
    if expect_output is not None and expect_output not in (result.stdout + result.stderr):
        return 0
    return 1


# --- subprocess-backed entrypoints -----------------------------------------


def _ep_lint(root: Path) -> int:
    # The Lint step's Ruff verdict is `gz lint`'s, judged against data/ruff_baseline.json
    # (RO-9 tranche 4); the fixture has no baseline, so its planted finding is unheld.
    return _gz_command_fails(("lint",), root, expected_exit=1, expect_output="bad.py:1:8 F401")


def _ep_format(root: Path) -> int:
    return _command_fails("uv run ruff format --check .", root, expected_exit=1)


def _ep_typecheck(root: Path) -> int:
    return _command_fails("uv run ty check .", root, expected_exit=1)


def _ep_module_size(root: Path) -> int:
    """Run the production module-size gate script against the fixture root.

    The script resolves its own project root as ``Path.cwd()``, so pointing the
    subprocess cwd at the fixture is what aims it at the planted violation while
    the script itself stays the real one — never a copy. Resolution goes through
    ``_resolve_chore_dir`` (project-first, package-fallback) rather than a
    literal path, so the control follows the chore wherever it resolves.

    ``expect_output`` is required here for the same reason it is on gz verbs: the
    script exits 3 for a policy breach, but a missing thresholds table also
    raises ``SystemExit`` with a message, and exit code alone cannot tell the
    verdict from the bail-out.

    Returns:
        1 when the gate script exits 3 naming the module as not grandfathered, else 0.

    """
    import sys  # noqa: PLC0415

    from gzkit.commands.chores import _resolve_chore_dir  # noqa: PLC0415

    script = _resolve_chore_dir("module-sloc-cap-radon").path / "check_module_size.py"
    return _command_fails_argv(
        [sys.executable, str(script)],
        root,
        expected_exit=3,
        expect_output="not grandfathered",
    )


def _ep_tautological_debt(root: Path) -> int:
    """Run the production tautological-debt gate script against the fixture root.

    Aimed by subprocess cwd, resolved through ``_resolve_chore_dir``, and pinned
    by ``expect_output`` for the reasons ``_ep_module_size`` gives: exit 1 is the
    missing-registry bail-out, so only the breach text proves the verdict.

    Returns:
        1 when the gate script exits 3 reporting debt above the declining target, else 0.

    """
    import sys  # noqa: PLC0415

    from gzkit.commands.chores import _resolve_chore_dir  # noqa: PLC0415

    script = _resolve_chore_dir("decommission-tautological-tests").path / "check_debt_target.py"
    return _command_fails_argv(
        [sys.executable, str(script)],
        root,
        expected_exit=3,
        expect_output="above the declining target",
    )


def _ep_tautological_debt_admits_waived(root: Path) -> int:
    """Truthy only when the gate ADMITS a waived op: exit 0 with zero debt counted.

    The admit half (GHI #797 precedent); the refuse half is ``tautological-debt``.

    Returns:
        1 when the gate script exits 0 reporting zero outstanding debt, else 0.

    """
    import sys  # noqa: PLC0415

    from gzkit.commands.chores import _resolve_chore_dir  # noqa: PLC0415
    from gzkit.quality import run_command  # noqa: PLC0415

    script = _resolve_chore_dir("decommission-tautological-tests").path / "check_debt_target.py"
    result = run_command([sys.executable, str(script)], cwd=root)
    return 1 if result.returncode == 0 and "debt: 0 outstanding" in result.stdout else 0


def _project_local_script(slug: str, script_name: str) -> Path:
    from gzkit.quality import source_checkout_chore_script  # noqa: PLC0415

    script = source_checkout_chore_script(slug, script_name)
    if script is None:
        msg = f"projectLocal chore script {slug}/{script_name} is not in this install"
        raise FileNotFoundError(msg)
    return script


def _ep_validator_reachability(root: Path) -> int:
    """Run the production reachability ratchet against the fixture root (GHI #1063).

    Aimed by subprocess cwd and pinned by ``expect_output`` for the reasons
    ``_ep_module_size`` gives: exit 2 is the not-a-project-root bail-out and a
    missing baseline raises ``SystemExit`` with exit 1, so only the breach text
    proves the verdict.

    Returns:
        1 when the ratchet exits 3 reporting a scope that entered the ungated set, else 0.

    """
    import sys  # noqa: PLC0415

    script = _project_local_script(
        "control-surface-validator-reachability", "check_reachability.py"
    )
    return _command_fails_argv(
        [sys.executable, str(script)],
        root,
        expected_exit=3,
        expect_output="entered the ungated set",
    )


def _ep_validator_reachability_admits_disclosed(root: Path) -> int:
    """Truthy only when the ratchet ADMITS ungated scopes its baseline discloses.

    The admit half (GHI #797 precedent); the refuse half is ``validator-reachability``.

    Returns:
        1 when the ratchet exits 0 reporting that it holds, else 0.

    """
    import sys  # noqa: PLC0415

    from gzkit.quality import run_command  # noqa: PLC0415

    script = _project_local_script(
        "control-surface-validator-reachability", "check_reachability.py"
    )
    result = run_command([sys.executable, str(script)], cwd=root)
    return 1 if result.returncode == 0 and "ratchet holds" in result.stdout else 0


def _ep_ledger_vocabulary_inertness(root: Path) -> int:
    """Run the production ledger-inertness ratchet against the fixture root (GHI #1063).

    Pinned by ``expect_output``: exit 1 is also a missing-baseline ``SystemExit``,
    so only the breach text proves the verdict.

    Returns:
        1 when the ratchet exits 3 with the no-live-occurrence breach text, else 0.

    """
    import sys  # noqa: PLC0415

    script = _project_local_script("ledger-vocabulary-inertness", "check_ledger_inertness.py")
    return _command_fails_argv(
        [sys.executable, str(script)],
        root,
        expected_exit=3,
        expect_output="have no live occurrence, disclosure, or verified isolated producer",
    )


def _ep_ledger_vocabulary_inertness_admits_disclosed(root: Path) -> int:
    """Truthy only when the ratchet ADMITS a never-fired type its baseline discloses.

    The admit half (GHI #797 precedent); the refuse half is
    ``ledger-vocabulary-inertness``.

    Returns:
        1 when the ratchet exits 0 reporting that the disclosure holds, else 0.

    """
    import sys  # noqa: PLC0415

    from gzkit.quality import run_command  # noqa: PLC0415

    script = _project_local_script("ledger-vocabulary-inertness", "check_ledger_inertness.py")
    result = run_command([sys.executable, str(script)], cwd=root)
    return 1 if result.returncode == 0 and "disclosure holds" in result.stdout else 0


def _ep_test(root: Path) -> int:
    return _command_fails("uv run -m unittest discover tests", root, expected_exit=1)


def _ep_docs_build(root: Path) -> int:
    """Drive the production ``run_mkdocs`` path and require the RIGHT failure.

    A bare exit-1 check would be satisfied by mkdocs failing to launch at all,
    which is the mis-scoring GHI #699 named on the behave control. Both markers
    are asserted instead: mkdocs must name the unresolvable nav target (proving
    it parsed the config and walked the nav) AND report the strict-mode abort
    (proving ``--strict`` is what promoted the warning to a failure). Drop
    ``--strict`` from the command and this control goes red, which is the point.

    Returns:
        1 when mkdocs fails with exit 1 naming both the missing nav target and the strict-mode
        abort; 0 otherwise.

    """
    from gzkit.quality import run_mkdocs  # noqa: PLC0415 — production path under test

    result = run_mkdocs(root)
    if result.success or result.returncode != 1:
        return 0
    output = f"{result.stdout}\n{result.stderr}"
    return int("absent-page.md" in output and "strict mode" in output)


def _ep_docs_build_validation_floor(root: Path) -> int:
    """Require the production ``run_mkdocs`` to refuse a downgraded validation config.

    Exit 3 alone would not distinguish the floor from any other refusal, so every
    key in ``MKDOCS_VALIDATION_FLOOR`` must be named — the fixture downgrades all
    of them through the shorthand, and a floor that dropped a key goes red here.

    Returns:
        1 when ``run_mkdocs`` refuses with exit 3 and its stderr names every floored validation key;
        0 otherwise.

    """
    from gzkit.quality import MKDOCS_VALIDATION_FLOOR, run_mkdocs  # noqa: PLC0415

    result = run_mkdocs(root)
    if result.success or result.returncode != 3:
        return 0
    return int(all(f"validation.{key}" in result.stderr for key in MKDOCS_VALIDATION_FLOOR))


def _ep_guard_canary_sweep(root: Path) -> int:
    """Run the `Guard canary sweep` step itself against the fixture root (GHI #1191).

    The step function is the gate, so the control calls it rather than restating
    its command. Exit 3 alone could be another refusal, so the verdict is pinned
    to the survived-mutant text.

    Returns:
        1 when the sweep exits 3 reporting the survived mutant, else 0.

    """
    from gzkit.quality import run_guard_canary_sweep_audit  # noqa: PLC0415

    result = run_guard_canary_sweep_audit(root)
    caught = result.returncode == 3 and "was not killed (outcome: survived" in result.stdout
    return 1 if caught else 0


_OSV_MODIFIED = "2026-01-01T00:00:00Z"


def _osv_handler(vuln_ids: Sequence[str]) -> type[http.server.BaseHTTPRequestHandler]:
    """Answer OSV's two calls: ``/v1/querybatch`` lists the ids, ``/v1/vulns/<id>`` describes one.

    Returns:
        A request handler class serving ``vuln_ids`` for every query.

    """
    batch = json.dumps(
        {"results": [{"vulns": [{"id": v, "modified": _OSV_MODIFIED} for v in vuln_ids]}]}
    ).encode("utf-8")

    class _Handler(http.server.BaseHTTPRequestHandler):
        def _answer(self) -> None:
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            if self.path.endswith("/querybatch"):
                body = batch
            else:
                vuln_id = self.path.rsplit("/", 1)[-1]
                record = {"id": vuln_id, "summary": "planted", "modified": _OSV_MODIFIED}
                body = json.dumps(record).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)

        do_GET = _answer  # noqa: N815 — the name http.server dispatches to
        do_POST = _answer  # noqa: N815 — the name http.server dispatches to

        @override
        def log_message(self, format: str, *args: object) -> None:
            """Keep the stub silent; its requests are not the run's output."""

    return _Handler


@contextlib.contextmanager
def osv_stub(vuln_ids: Sequence[str]) -> Generator[str]:
    """Serve an OSV-shaped service on localhost reporting ``vuln_ids`` for every query.

    Yields:
        The stub's base URL, for `run_supply_chain_audit`'s ``service_url``.

    """
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _osv_handler(vuln_ids))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


#: The advisory the stub reports; the admit-half fixture names it in its ignore list.
NC_ADVISORY = "GHSA-nc00-0000-0000"


def _ep_supply_chain_audit(root: Path) -> int:
    """Run the `Supply chain audit` step against the fixture lock and a stub advisory.

    Exit 1 alone could be uv refusing a stale lock, so the verdict is pinned to the
    planted advisory's id appearing in the audit's report.

    Returns:
        1 when the step caught the planted advisory, else 0.

    """
    from gzkit.quality import run_supply_chain_audit  # noqa: PLC0415 — production path under test

    with osv_stub([NC_ADVISORY]) as url:
        result = run_supply_chain_audit(root, service_url=url)
    return int(result.returncode == 1 and NC_ADVISORY in result.stdout)


def _ep_supply_chain_audit_admits_ignored(root: Path) -> int:
    """Truthy only when the step ADMITS an advisory the project's ignore list names.

    Returns:
        1 when the step passed over the ignored advisory, else 0.

    """
    from gzkit.quality import run_supply_chain_audit  # noqa: PLC0415 — production path under test

    with osv_stub([NC_ADVISORY]) as url:
        result = run_supply_chain_audit(root, service_url=url)
    return int(result.success)


def _ep_behave(root: Path) -> int:
    """Run behave from THIS interpreter, so the installed behave is the one used.

    ``uv run -m behave`` in a scratch dir resolves an ephemeral environment with no
    behave at all, exiting 1 on ``ModuleNotFoundError`` — a launch failure scored
    as a caught violation (GHI #699).

    Returns:
        1 when behave exits 1 with the planted failure message in its output, else 0.

    """
    import sys  # noqa: PLC0415

    return _command_fails_argv(
        [sys.executable, "-m", "behave"],
        root,
        expected_exit=1,
        expect_output="planted negative-control failure",
    )


def _ep_skill_audit(root: Path) -> int:
    return _gz_command_fails(
        ("skill", "audit"),
        root,
        expected_exit=1,
        expect_output="SKA-REQUIRED-FIELD-MISSING",
    )


def _ep_parity_check(root: Path) -> int:
    return _gz_command_fails(
        ("parity", "check"),
        root,
        expected_exit=1,
        expect_output="required parity surface missing",
    )


def _ep_readiness_audit(root: Path) -> int:
    """Require EXACTLY ONE required-surface failure, naming the planted omission.

    Every other gz-backed control can pin a distinctive message, but readiness
    fails every check identically on an empty project — the issue string for a
    missing file and for a file lacking its markers is the same literal. So a
    substring match cannot separate "one planted omission" from "nothing exists",
    and the discriminator has to be the COUNT (GHI #699).

    Reads `--json` rather than the rendered table: grading a control on table
    geometry would be the `shape-graded-not-substance` signature this tree's own
    theater scanner names.

    Returns:
        1 when the audit exits 1 with exactly one required-surface failure and it names
        ``CLAUDE.md``; 0 otherwise, including unparseable JSON output.

    """
    import json  # noqa: PLC0415
    import sys  # noqa: PLC0415

    from gzkit.quality import run_command  # noqa: PLC0415

    result = run_command([sys.executable, "-m", "gzkit", "readiness", "audit", "--json"], cwd=root)
    if result.returncode != 1:
        return 0
    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError:
        return 0
    failures = report.get("required_failures") or []
    if len(failures) != 1:
        return 0
    return 1 if failures[0].get("path") == "CLAUDE.md" else 0


def _ep_cli_audit(root: Path) -> int:
    return _gz_command_fails(
        ("cli", "audit"),
        root,
        expected_exit=1,
        expect_output="expected heading `# gz demo`",
    )


def _ep_preflight(root: Path) -> int:
    return _gz_command_fails(
        ("preflight",),
        root,
        expected_exit=1,
        expect_output="OBPI-0.0.1-01-demo",
    )


# --- validator-backed entrypoints ------------------------------------------


def _ep_unscoped_rules(root: Path) -> int:
    from gzkit.validators.unscoped_rules import run_unscoped_rules  # noqa: PLC0415

    return 1 if run_unscoped_rules(root).exit_code == 3 else 0


def _ep_doc_code_citations(root: Path) -> list[ValidationError]:
    """Return findings for the two citations that MUST fire, and no others.

    The fixture plants the same unresolvable path inside a fenced block and
    under a skip marker. An unfiltered control would pass on an arm that had
    stopped honouring either exemption, which is the property this control
    exists to witness -- so a finding against those decoys is a control
    FAILURE, not a pass, and is surfaced by returning them unfiltered.

    Returns:
        Every finding ``audit_doc_code_citations`` reports for *root*, unfiltered.

    """
    from gzkit.governance.trust_audits.cli import audit_doc_code_citations  # noqa: PLC0415

    return audit_doc_code_citations(root)


def _ep_doc_code_citations_admits_exempted(root: Path) -> int:
    """Truthy only when the gate ADMITS every exempted citation.

    The admit half (GHI #797 precedent). A gate that refused a marked or fenced
    citation would make the exemption unusable and silently re-flag the dated
    records, corrective prose and unexecuted specs the marker exists for; the
    refuse half is proven at every member by ``doc-code-citations``.

    Returns:
        1 when the audit reports no finding for *root*, else 0.

    """
    from gzkit.governance.trust_audits.cli import audit_doc_code_citations  # noqa: PLC0415

    return 0 if audit_doc_code_citations(root) else 1


def _ep_wheel_path_literals(root: Path) -> list[ValidationError]:
    """Return findings for the WHEEL-SHIPPED doc only.

    The fixture plants the same literal in an unshipped ``docs/`` file. An
    unfiltered control would pass on a scan that ignored the include block
    entirely, which is the one property this control exists to witness.

    Returns:
        The wheel-path-literal findings whose artifact is a ``SKILL.md``; empty when none fired.

    """
    from gzkit.governance.trust_audits.wheel_path_literals import (  # noqa: PLC0415
        audit_wheel_path_literals,
    )

    return [e for e in audit_wheel_path_literals(root) if "SKILL.md" in e.artifact]


def _ep_model_class_only(root: Path) -> list[ValidationError]:
    """Return the findings only when every canon root is caught and the record is not.

    A scope that dropped a root, or that also flagged the handoff record, reports
    no catch, so the control fails on either narrowing or over-reach (GHI #1284).

    Returns:
        Every finding when exactly the three canon roots fired, otherwise nothing.

    """
    from gzkit.governance.trust_audits.model_class import (  # noqa: PLC0415
        audit_model_class_only,
    )

    errors = audit_model_class_only(root)
    caught = {e.artifact.split("/")[1] for e in errors}
    if caught != {"rules", "skills", "agents"}:
        return []
    return errors


#: The roots and root files the size-limit control plants, spelled here rather than
#: read from the audit, so a scope that dropped one fails the control (GHI #1370, #1367).
_SIZE_LIMIT_ROOTS = frozenset(
    {
        ".gzkit/skills",
        ".gzkit/rules",
        ".gzkit/personas",
        ".gzkit/agents",
        ".gzkit/templates",
        ".gzkit/chores/x",
        ".gzkit/corpus",
        "docs/user",
        "docs/governance",
        "src/gzkit",
        "AGENTS.md",
        "CLAUDE.md",
        "README.md",
    }
)


def _ep_size_limit_citations(root: Path) -> list[ValidationError]:
    """Return the findings only when every planted root fires and no decoy does.

    Each root holds one restated limit in its own phrasing; the decoys are anchored
    history, dated records, a chore proof, a pool ADR and the threshold authority. A
    scope that dropped a root or a phrasing, read line by line, loosened or lost the
    history allowance, or read a decoy reports no catch (GHI #1370, #1367).

    Returns:
        Every finding when exactly the planted roots fired, otherwise nothing.

    """
    from gzkit.governance.trust_audits.size_limit_citations import (  # noqa: PLC0415
        audit_size_limit_citations,
    )

    errors = audit_size_limit_citations(root)
    files = {e.artifact.rsplit(":", 1)[0] for e in errors}
    caught = {rel.rsplit("/", 1)[0] if "/" in rel else rel for rel in files}
    if caught != _SIZE_LIMIT_ROOTS or len(errors) != len(_SIZE_LIMIT_ROOTS):
        return []
    return errors


#: The roots and root files the dependency-currency control plants, spelled here
#: rather than read from the audit, so a scope that dropped one fails (GHI #1370).
_CURRENCY_PLANTS = frozenset(
    {
        ".gzkit/skills",
        ".gzkit/rules",
        ".gzkit/personas",
        ".gzkit/agents",
        ".gzkit/templates",
        ".gzkit/chores",
        ".gzkit/corpus",
        "docs",
        "src/gzkit",
        "data",
        "scripts",
        "features",
        "AGENTS.md",
        "CLAUDE.md",
        "README.md",
    }
)


def _ep_dependency_currency_citations(root: Path) -> list[ValidationError]:
    """Return the findings only when every planted root fires and no decoy does.

    The decoys are the chore stating its own grade, a dated R&D record and a chore
    proof; a scope that dropped a root, read a record or read the authority reports
    no catch (GHI #1370).

    Returns:
        Every finding when exactly the planted roots fired, otherwise nothing.

    """
    from gzkit.governance.trust_audits.dependency_currency_citations import (  # noqa: PLC0415
        audit_dependency_currency_citations,
    )

    errors = audit_dependency_currency_citations(root)
    caught = {e.artifact.rsplit("/", 1)[0] for e in errors}
    if caught != _CURRENCY_PLANTS or len(errors) != len(_CURRENCY_PLANTS):
        return []
    return errors


def _ep_tidy_verdict_citations(root: Path) -> list[ValidationError]:
    """Return the findings only when every planted root fires and no decoy does.

    The plants are the dependency-currency control's roots, which the tidy fence
    reads too; the decoys are the two dated-record trees, a chore proof and a
    sentence stating the contract (GHI #1370).

    Returns:
        Every finding when exactly the planted roots fired, otherwise nothing.

    """
    from gzkit.governance.trust_audits.tidy_verdict_citations import (  # noqa: PLC0415
        audit_tidy_verdict_citations,
    )

    errors = audit_tidy_verdict_citations(root)
    caught = {e.artifact.rsplit("/", 1)[0] for e in errors}
    if caught != _CURRENCY_PLANTS or len(errors) != len(_CURRENCY_PLANTS):
        return []
    return errors


#: The roots and root files the moved-fact control plants, spelled here rather than
#: read from the audit, so a scope that dropped one fails the control (GHI #1370).
_MOVED_FACT_PLANTS = frozenset(
    {
        ".gzkit/skills",
        ".gzkit/rules",
        ".gzkit/templates",
        ".gzkit/agents",
        ".gzkit/personas",
        "src/gzkit",
        "docs/user",
        "AGENTS.md",
        "CLAUDE.md",
        "README.md",
    }
)


def _ep_moved_fact_citations(root: Path) -> list[ValidationError]:
    """Return the findings only when every planted root fires and no decoy does.

    The decoys are a dated lineage line, a chore proof, the governance routing doc
    and a `.j2` template; a scope that dropped a root, lost the dated admission or
    read a record reports no catch (GHI #1370).

    Returns:
        Every finding when exactly the planted roots fired, otherwise nothing.

    """
    from gzkit.governance.trust_audits.moved_fact_citations import (  # noqa: PLC0415
        audit_moved_fact_citations,
    )

    errors = audit_moved_fact_citations(root)
    caught = {e.artifact.rsplit("/", 1)[0] for e in errors}
    if caught != _MOVED_FACT_PLANTS or len(errors) != len(_MOVED_FACT_PLANTS):
        return []
    return errors


#: The roots and root files the numbering control plants, spelled here rather than
#: read from the audit, so a scope that dropped one fails the control (GHI #1370).
_NUMBERING_PLANTS = frozenset(
    {
        ".gzkit/skills",
        ".gzkit/rules",
        ".gzkit/agents",
        ".gzkit/personas",
        ".gzkit/chores",
        "src/gzkit",
        "docs/user",
        "AGENTS.md",
        "CLAUDE.md",
        "README.md",
        ".gitattributes",
    }
)


def _ep_agents_md_numbering_citations(root: Path) -> list[ValidationError]:
    """Return the findings only when every planted root fires and no decoy does.

    The decoys are a templates tree, a chore proof, the handoff parser read by name
    and a dated line; a scope that dropped a root or read a decoy reports no catch
    (GHI #1370).

    Returns:
        Every finding when exactly the planted roots fired, otherwise nothing.

    """
    from gzkit.governance.trust_audits.agents_md_numbering_citations import (  # noqa: PLC0415
        audit_agents_md_numbering_citations,
    )

    errors = audit_agents_md_numbering_citations(root)
    caught = {e.artifact.rsplit("/", 1)[0] for e in errors}
    if caught != _NUMBERING_PLANTS or len(errors) != len(_NUMBERING_PLANTS):
        return []
    return errors


#: The roots and root files the campaign-credit control plants, spelled here rather
#: than read from the audit, so a scope that dropped one fails the control (GHI #1370).
_CAMPAIGN_PLANTS = frozenset(
    {
        ".gzkit/skills",
        ".gzkit/rules",
        ".gzkit/templates",
        ".gzkit/agents",
        ".gzkit/personas",
        ".gzkit/chores",
        "src/gzkit",
        "scripts",
        "data",
        "docs/user",
        "docs/governance",
        "AGENTS.md",
        "CLAUDE.md",
        "README.md",
    }
)


def _ep_campaign_credit_citations(root: Path) -> list[ValidationError]:
    """Return the findings only when every planted root fires and no decoy does.

    The decoys are a dated plan, a dated audit directory, the rule version history
    and a chore proof; a scope that dropped a root or read a record reports no
    catch (GHI #1370).

    Returns:
        Every finding when exactly the planted roots fired, otherwise nothing.

    """
    from gzkit.governance.trust_audits.campaign_credit_citations import (  # noqa: PLC0415
        audit_campaign_credit_citations,
    )

    errors = audit_campaign_credit_citations(root)
    caught = {e.artifact.rsplit("/", 1)[0] for e in errors}
    if caught != _CAMPAIGN_PLANTS or len(errors) != len(_CAMPAIGN_PLANTS):
        return []
    return errors


#: The roots the harness-session control plants, spelled here rather than read from
#: the audit, so a scope that dropped one fails the control (GHI #1370).
_HARNESS_PLANTS = frozenset(
    {"src/gzkit", "scripts", ".gzkit/skills", ".gzkit/chores", ".gzkit/hooks", ".claude/hooks"}
)


def _ep_harness_session_single_source(root: Path) -> list[ValidationError]:
    """Return the findings only when every planted root fires and no decoy does.

    The decoys are the home module, a Markdown file and a ``__pycache__`` copy; a
    scope that dropped a root or read a decoy reports no catch (GHI #1370).

    Returns:
        Every finding when exactly the planted roots fired, otherwise nothing.

    """
    from gzkit.governance.trust_audits.harness_session_single_source import (  # noqa: PLC0415
        audit_harness_session_single_source,
    )

    errors = audit_harness_session_single_source(root)
    caught = {e.artifact.split(":")[0].rsplit("/", 1)[0] for e in errors}
    if caught != _HARNESS_PLANTS or len(errors) != len(_HARNESS_PLANTS):
        return []
    return errors


#: The roots the related-skills control plants, spelled here rather than read from
#: the audit, so a scope that dropped one fails the control (GHI #1370).
_RELATED_SKILL_PLANTS = (".gzkit/skills/", "src/gzkit/templates/skills/")


def _ep_related_skill_citations(root: Path) -> list[ValidationError]:
    """Return the findings only when each planted root fires once and no decoy does.

    The decoys are a live Related Skills entry and the retired name mentioned outside
    the section; a scope that dropped a root, or read past the section, reports no
    catch (GHI #1370).

    Returns:
        Every finding when exactly the planted skills fired, otherwise nothing.

    """
    from gzkit.governance.trust_audits.related_skill_citations import (  # noqa: PLC0415
        audit_related_skill_citations,
    )

    errors = audit_related_skill_citations(root)
    caught = sorted(
        prefix for e in errors for prefix in _RELATED_SKILL_PLANTS if e.artifact.startswith(prefix)
    )
    if caught != sorted(_RELATED_SKILL_PLANTS) or len(errors) != len(_RELATED_SKILL_PLANTS):
        return []
    return errors


#: The roots the canon-link control plants, spelled here rather than read from the
#: audit, so a scope that dropped one fails the control (GHI #1370).
_CANON_LINK_PLANTS = frozenset(
    {".gzkit/skills", ".gzkit/rules", ".gzkit/chores", ".gzkit/personas", ".gzkit/agents"}
)


def _ep_canon_relative_links(root: Path) -> list[ValidationError]:
    """Return the findings only when every planted root fires once and no decoy does.

    The decoys are a link that resolves, a generated ``AGENTS.md`` and a chore
    proof; a scope that dropped a root or read a decoy reports no catch (GHI #1370).

    Returns:
        Every finding when exactly the planted roots fired, otherwise nothing.

    """
    from gzkit.governance.trust_audits.canon_relative_links import (  # noqa: PLC0415
        audit_canon_relative_links,
    )

    errors = audit_canon_relative_links(root)
    caught = {"/".join(e.artifact.split("/")[:2]) for e in errors}
    if caught != _CANON_LINK_PLANTS or len(errors) != len(_CANON_LINK_PLANTS):
        return []
    return errors


#: The rows the Mode Contract control plants and the decoys it writes beside them,
#: spelled here rather than read from the builder, so a scope that let a plant pass or
#: refused a decoy fails the control (RP-12 ruling 275).
_MODE_CONTRACT_PLANTS = frozenset({"P1", "P2", "P3", "P4", "P5", "P6"})
_MODE_CONTRACT_DECOYS = frozenset({"D1", "D2", "D3"})


def _ep_ty_strictness(root: Path) -> list[ValidationError]:
    """Return the findings only when the planted rule and option fire and the decoy does not.

    The fixture's inventory tracks no rule, so the installed ty's ``unsound-return`` is
    refused; ``strict-equality-semantics`` is off with no issue; the decoy option
    ``strict-generic-narrowing`` is off and tracked, and must stay silent (GHI #1332).

    Returns:
        Every finding when the plants fired and the decoy did not, otherwise nothing.

    """
    from gzkit.governance.trust_audits.ty_strictness import (  # noqa: PLC0415
        audit_ty_strictness,
    )

    errors = audit_ty_strictness(root)
    messages = [e.message for e in errors]
    planted = (
        "ty-rule-off-untracked: ty ships `unsound-return` off",
        "ty-option-off-untracked: `strict-equality-semantics`",
    )
    caught = all(any(plant in m for m in messages) for plant in planted)
    if not caught or any("strict-generic-narrowing" in m for m in messages):
        return []
    return errors


def _ep_mode_contract_accepted(root: Path) -> list[ValidationError]:
    """Return the findings only when every planted row fires once and no decoy does.

    The plants are a hand-typed accepted on a row naming no point, an accepted on an
    unsigned red point, a point outside the red-point grammar, a point on an order
    that is not the dock-trial order, a hand-typed accepted without outer pipes and
    ``not yet`` on a signed point; the decoys read ``not yet`` with no point and with an
    unsigned one on the dock-trial order, and ``accepted`` on a signed one (rulings 275
    and 276).

    Returns:
        Every finding when exactly the planted rows fired, otherwise nothing.

    """
    from gzkit.governance.trust_audits.mode_contract_accepted import (  # noqa: PLC0415
        audit_mode_contract_accepted,
    )

    errors = audit_mode_contract_accepted(root)
    names = _MODE_CONTRACT_PLANTS | _MODE_CONTRACT_DECOYS
    caught = {name for name in names for e in errors if f"row '{name}'" in e.message}
    if caught != _MODE_CONTRACT_PLANTS or len(errors) != len(_MODE_CONTRACT_PLANTS):
        return []
    return errors


def _ep_validate_default_scopes(root: Path) -> list[ValidationError]:
    """Run the whole default `gz validate` tier, as the bare invocation does."""
    from gzkit.commands.validate_cmd import _collect_errors  # noqa: PLC0415

    return _collect_errors(root, {})


def _ep_status_writer_coverage(root: Path) -> list[ValidationError]:
    """Return ONLY the planted-bypass findings, never the register's own noise.

    The audit also reports inert register entries, and in a synthetic tree
    EVERY real entry is inert — so an unfiltered control would go green on
    findings that have nothing to do with the bypass it plants. A control that
    can pass on the wrong evidence is not a control.

    Returns:
        The status-writer findings against ``rogue_writer.py`` only; empty when the bypass went
        undetected.

    """
    from gzkit.governance.trust_audits.status_writer_coverage import (  # noqa: PLC0415
        audit_status_writer_coverage,
    )

    return [e for e in audit_status_writer_coverage(root) if "rogue_writer.py" in e.artifact]


def _ep_transcribed_adr_counts(root: Path) -> list[ValidationError]:
    """Return findings for the planted LIVE count only.

    Filtered to the Queue line so the control cannot pass on the historical
    line it also plants — the whole point of planting both is that flagging the
    archive is a failure, not a success.

    Keyed on the planted line's CONTENT (`Draft`, which only the live claim
    carries), never its line number: an offset filter silently empties the
    moment the fixture gains a line, and an empty filter is a control that
    always passes.

    Returns:
        The transcribed-count findings whose message names ``Draft``; empty when the live count went
        undetected.

    """
    from gzkit.governance.trust_audits.transcribed_counts import (  # noqa: PLC0415
        audit_transcribed_counts,
    )

    return [e for e in audit_transcribed_counts(root) if "Draft" in e.message]


def _ep_adr_status_freshness(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.taxonomy import audit_adr_status_fresh  # noqa: PLC0415

    return audit_adr_status_fresh(root)


def _ep_pool_interview_schema(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.taxonomy import (  # noqa: PLC0415
        audit_pool_interview_schema,
    )

    return audit_pool_interview_schema(root)


def _ep_advisory_scorecard(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.release import audit_advisory_scorecard  # noqa: PLC0415

    return audit_advisory_scorecard(root)


def _ep_adr_taxonomy(root: Path) -> list[ValidationError]:
    from gzkit.governance import trust_audits  # noqa: PLC0415
    from gzkit.governance.trust_audits.taxonomy import (  # noqa: PLC0415
        audit_foundation_closure,
    )

    return trust_audits.audit_adr_taxonomy(root) + audit_foundation_closure(root)


def _ep_obpi_lifecycle_coherence(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.taxonomy import (  # noqa: PLC0415
        audit_obpi_lifecycle_coherence,
    )

    return audit_obpi_lifecycle_coherence(root)


def _ep_adversarial_validation(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.adversarial_validation import (  # noqa: PLC0415
        audit_adversarial_validation,
    )

    return audit_adversarial_validation(root)


def _ep_red_parity(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.red_parity import audit_red_parity  # noqa: PLC0415

    return audit_red_parity(root)


def _ep_producer_field_parity(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.events import audit_producer_fields  # noqa: PLC0415

    return audit_producer_fields(root)


def _ep_rendition_freshness(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.rendition_freshness import (  # noqa: PLC0415
        validate_rendition_freshness,
    )

    return validate_rendition_freshness(root)


def _ep_rendition_floor_coherence(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.rendition_floor_coherence import (  # noqa: PLC0415
        validate_rendition_floor_coherence,
    )

    return validate_rendition_floor_coherence(root)


def _ep_rendition_lineage(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.rendition_lineage import (  # noqa: PLC0415
        validate_rendition_lineage,
    )

    return validate_rendition_lineage(root)


def _ep_corpus_retirement_witness(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.corpus_retirement_witness import (  # noqa: PLC0415
        validate_corpus_retirement_witness,
    )

    return validate_corpus_retirement_witness(root)


def _ep_invariant_coherence(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.invariant_coherence import (  # noqa: PLC0415
        validate_invariant_coherence,
    )

    return validate_invariant_coherence(root)


def _ep_brief_size(root: Path) -> list[ValidationError]:
    """Return the finding against the over brief, and nothing when a decoy fired.

    The runner passes a control on any truthy result that carries the expected
    text, so findings returned unfiltered would let a gate that also measures a
    sealed brief, or refuses the bound itself, pass. A finding against anything
    but the over brief therefore reports no catch, and the control fails.

    Returns:
        The brief-size findings when every one is against the over brief; an empty list when any
        finding names another brief, or none fired.

    """
    from gzkit.governance.trust_audits.brief_size import audit_brief_size  # noqa: PLC0415

    errors = audit_brief_size(root)
    if any("OBPI-0.0.99-01-over" not in error.artifact for error in errors):
        return []
    return errors


def _ep_hexagon_dependencies(root: Path) -> list[ValidationError]:
    """Return the finding against the planted import, and nothing when the decoy fired.

    The decoy domain module imports only stdlib and Pydantic. A gate that refused
    it, or that missed the planted import, reports no catch, so the control fails
    on either over-reach or a narrowed rule (RP-15 tranche 6).

    Returns:
        The findings when exactly the planted module fired; otherwise nothing.

    """
    from gzkit.governance.trust_audits.hexagon_dependencies import (  # noqa: PLC0415
        audit_hexagon_dependencies,
    )

    errors = audit_hexagon_dependencies(root)
    if {error.artifact for error in errors} != {"app.core.domain.record"}:
        return []
    return errors


def _ep_hexagon_dependencies_admits_baselined(root: Path) -> int:
    """Truthy only when the gate ADMITS a finding held in the shrink-only baseline."""
    from gzkit.governance.trust_audits.hexagon_dependencies import (  # noqa: PLC0415
        audit_hexagon_dependencies,
    )

    return 0 if audit_hexagon_dependencies(root) else 1


def _ep_hexagon_tests(root: Path) -> list[ValidationError]:
    """Return the findings when exactly the planted breaches fired.

    A breach per gate, and an adapter patching a package target, are planted beside
    decoys the rules admit. A gate that
    refused a decoy, or missed a planted breach, reports no catch, so the control
    fails on over-reach or on any one gate narrowed (RP-7).

    Returns:
        The findings when exactly the planted breaches fired; otherwise nothing.

    """
    from gzkit.governance.trust_audits._qc_negative_controls import (  # noqa: PLC0415
        HEXAGON_TEST_BREACHES,
    )
    from gzkit.governance.trust_audits.hexagon_tests import audit_hexagon_tests  # noqa: PLC0415

    errors = audit_hexagon_tests(root)
    keys = {error.message.split(": a new hexagon test finding", 1)[0] for error in errors}
    return errors if keys == HEXAGON_TEST_BREACHES else []


def _ep_hexagon_tests_admits_baselined(root: Path) -> int:
    """Truthy only when the gate ADMITS the findings held in the shrink-only baseline."""
    from gzkit.governance.trust_audits.hexagon_tests import audit_hexagon_tests  # noqa: PLC0415

    return 0 if audit_hexagon_tests(root) else 1


def _ep_brief_size_admits_grandfathered(root: Path) -> int:
    """Truthy only when the gate ADMITS a brief at its recorded ceiling."""
    from gzkit.governance.trust_audits.brief_size import audit_brief_size  # noqa: PLC0415

    return 0 if audit_brief_size(root) else 1


def _ep_catalog(root: Path) -> list[ValidationError]:
    """Return the finding against the repeated family, and nothing when a decoy fired.

    The runner passes a control on any truthy result carrying the expected text, so
    a gate that also refused the valid outcome or REQ file would pass unfiltered.

    Returns:
        The catalog findings when every one is on the ``families`` field; an empty list when any
        other field fired, or none did.

    """
    from gzkit.governance.trust_audits.catalog import audit_catalog  # noqa: PLC0415

    errors = audit_catalog(root)
    if any(error.field != "families" for error in errors):
        return []
    return errors


def _ep_catalog_fields(root: Path, planted: set[str]) -> list[ValidationError]:
    """Return the findings only when they are exactly the planted cases, one per check."""
    from gzkit.governance.trust_audits.catalog import audit_catalog  # noqa: PLC0415

    errors = audit_catalog(root)
    return errors if {str(error.field) for error in errors} == planted else []


def _ep_catalog_edges(root: Path) -> list[ValidationError]:
    """Each edge check must fire on its planted break; a missing or extra one is no catch."""
    return _ep_catalog_fields(root, {"depends_on", "governed_by", "member_of", "derives_from"})


def _ep_catalog_work_packages(root: Path) -> list[ValidationError]:
    """Both planted breaches must fire, and the valid package and outcome must not.

    Returns:
        The two findings, or nothing when one is missing or a decoy fired.

    """
    from gzkit.governance.trust_audits.catalog import audit_catalog  # noqa: PLC0415

    errors = audit_catalog(root)
    planted = ("Work package WP-0001-nc ", "Issues #7 ")
    caught = [sum(error.message.startswith(p) for error in errors) for p in planted]
    on_store = all(error.field == "work_packages" for error in errors)
    return errors if caught == [1, 1] and on_store and len(errors) == len(planted) else []


def _ep_catalog_orders(root: Path) -> list[ValidationError]:
    """Both planted order breaches must fire, and the valid order must not.

    Returns:
        The two findings, or nothing when one is missing or a decoy fired.

    """
    from gzkit.governance.trust_audits.catalog import audit_catalog  # noqa: PLC0415

    errors = audit_catalog(root)
    planted = ("Order RO-0001-nc sits in work package", "Aliases O1 name more than one")
    caught = [sum(error.message.startswith(p) for error in errors) for p in planted]
    decoy = any("RP-0003-s" in error.message or "RO-0003-ok" in error.message for error in errors)
    on_store = all(error.field == "orders" for error in errors)
    clean = on_store and not decoy and len(errors) == len(planted)
    return errors if caught == [1, 1] and clean else []


def _ep_catalog_parentage(root: Path) -> list[ValidationError]:
    """All four planted parent-field breaches must fire, and the valid records must not.

    Returns:
        The four findings, or nothing when one is missing or a decoy fired.

    """
    from gzkit.governance.trust_audits.catalog import audit_catalog  # noqa: PLC0415

    errors = audit_catalog(root)
    planted = (
        "Capabilities ZZZ1 name a family",
        "Capabilities GAT1 do not open",
        "Outcomes SES3.1 (capability XYZ9) name a capability",
        "Outcomes SES1.2, SES11.1 do not open",
    )
    caught = [sum(error.message.startswith(p) for error in errors) for p in planted]
    decoy = any("SES1.1" in error.message for error in errors)
    on_store = all(error.field in {"capabilities", "outcomes"} for error in errors)
    clean = on_store and not decoy and len(errors) == len(planted)
    return errors if caught == [1] * len(planted) and clean else []


def _ep_catalog_outcome_identity(root: Path) -> list[ValidationError]:
    """All three planted identity breaches must fire, and the second copy's own form.

    Returns:
        The four findings, or nothing when one is missing or a decoy fired.

    """
    from gzkit.governance.trust_audits.catalog import audit_catalog  # noqa: PLC0415

    errors = audit_catalog(root)
    planted = (
        "Outcome ids OUT-0011-ses1-1 appear more than once",
        "Outcome id numbers OUT-0011 appear more than once",
        "Outcomes SES1.3 ('s*/x.py') declare a module",
        "OUT-0011-ses1-1 differs from its last booked form in",
    )
    caught = [sum(error.message.startswith(p) for error in errors) for p in planted]
    on_store = all(error.field == "outcomes" for error in errors)
    clean = on_store and len(errors) == len(planted)
    return errors if caught == [1] * len(planted) and clean else []


def _ep_catalog_outcome_sources(root: Path) -> list[ValidationError]:
    """All seven planted source and specification breaches must fire, the valid one must not.

    Returns:
        The seven findings, or nothing when one is missing or a decoy fired.

    """
    from gzkit.governance.trust_audits.catalog import audit_catalog  # noqa: PLC0415

    errors = audit_catalog(root)
    planted = (
        "Outcome SES1.2 names 'yesterday' through the operator door, whose record is",
        "Outcome SES1.3 names 'DSC-0009-unbooked' through the deferred_finding door, and no",
        "Outcome SES1.4 names its specification",
        "Outcome SES1.5 names 'ADR-0.9.0-unbooked' through the adr door, and no",
        "Outcome SES1.6 names 'docs/rnd/nc-run.md#decision-b' through the rnd_disposition",
        "Outcome SES1.7 names 'FP-0001-nc' through the feature_package door, and no",
        "Outcome SES1.8 names '2026-12-18T09:30:00.000000+00:00' through the operator door, and",
    )
    caught = [sum(error.message.startswith(p) for error in errors) for p in planted]
    decoy = any("SES1.1" in error.message for error in errors)
    on_store = all(error.field == "outcomes" for error in errors)
    clean = on_store and not decoy and len(errors) == len(planted)
    return errors if caught == [1] * len(planted) and clean else []


def _ep_catalog_booked_form(root: Path) -> list[ValidationError]:
    """All three planted records out of their booked form must fire, and the edited one must not.

    Returns:
        The three findings, or nothing when one is missing or a decoy fired.

    """
    from gzkit.governance.trust_audits.catalog import audit_catalog  # noqa: PLC0415

    errors = audit_catalog(root)
    planted = (
        "OUT-0011-ses1-1 differs from its last booked form in owner",
        "REQ-0001-nc differs from its last booked form in revision",
        "REQ-0002-nc has no start on the ledger",
    )
    caught = [sum(error.message.startswith(p) for error in errors) for p in planted]
    clean = len(errors) == len(planted)
    return errors if caught == [1] * len(planted) and clean else []


def _ep_catalog_lock(root: Path) -> list[ValidationError]:
    """All four planted edits of a locked record must fire, and the two allowed ones must not.

    Returns:
        The four findings, or nothing when one is missing or a decoy fired.

    """
    from gzkit.governance.trust_audits.catalog import audit_catalog  # noqa: PLC0415

    errors = audit_catalog(root)
    planted = (
        "The edit of REQ-0001-nc's applies_to booked at",
        "The edit of REQ-0002-nc's aligns_to booked at",
        "The edit of OUT-0011-ses1-1's statement booked at",
        "The edit of OUT-0012-ses1-2's owner booked at",
    )
    caught = [sum(error.message.startswith(p) for error in errors) for p in planted]
    clean = len(errors) == len(planted)
    return errors if caught == [1] * len(planted) and clean else []


def _ep_catalog_repair_reqs(root: Path) -> list[ValidationError]:
    """All five planted repair-REQ breaches must fire, and the valid one must not.

    Returns:
        The five findings, or nothing when one is missing or a decoy fired.

    """
    from gzkit.governance.trust_audits.catalog import audit_catalog  # noqa: PLC0415

    errors = audit_catalog(root)
    planted = (
        "Repair REQ REQ-0001-r is held on WP-0001-d",
        "Repair REQ REQ-0002-r names problem report #99",
        "Repair REQ REQ-0004-r aligns to REQ-0009-r",
        "REQ-0005-r supersedes REQ-0008-r, which is no REQ",
        "Repair REQ REQ-0006-r supersedes catalog REQ REQ-0010-c",
    )
    caught = [sum(error.message.startswith(p) for error in errors) for p in planted]
    decoy = any("REQ-0003-r" in error.message for error in errors)
    on_store = all(error.field == "reqs" for error in errors)
    clean = on_store and not decoy and len(errors) == len(planted)
    return errors if caught == [1] * len(planted) and clean else []


def _ep_catalog_bdd(root: Path) -> list[ValidationError]:
    """Each BDD alignment check must fire on its planted break, and nothing else."""
    return _ep_catalog_fields(root, {"feature", "scenario", "covers"})


def _ep_catalog_coverage(root: Path) -> list[str]:
    """Return the coverage advisory, and nothing when the audit also found something."""
    import io  # noqa: PLC0415
    from contextlib import redirect_stderr  # noqa: PLC0415

    from gzkit.advisory import advisory_lines  # noqa: PLC0415
    from gzkit.governance.trust_audits.catalog import audit_catalog  # noqa: PLC0415

    stream = io.StringIO()
    with redirect_stderr(stream):
        errors = audit_catalog(root)
    return [] if errors else advisory_lines(stream.getvalue())


def _ep_catalog_forward_rule(root: Path) -> list[ValidationError]:
    """Return the forward rule's finding, and nothing when the audit found anything else."""
    from gzkit.governance.trust_audits.catalog import audit_catalog  # noqa: PLC0415

    errors = audit_catalog(root)
    if any(error.field != "delivery_events" for error in errors):
        return []
    return errors


def _ep_complexity_ceiling(root: Path) -> list[ValidationError]:
    """Return the findings against ``over``, and nothing when the at-ceiling decoy fired."""
    from gzkit.governance.trust_audits.complexity_ceiling import (  # noqa: PLC0415
        audit_complexity_ceiling,
    )

    errors = audit_complexity_ceiling(root)
    if any("decoy.py" in error.artifact for error in errors):
        return []
    return errors


def _ep_astral_discipline(root: Path) -> list[ValidationError]:
    """Return the finding against the new setup-python step, and nothing when the decoy fired."""
    from gzkit.governance.trust_audits.astral_discipline import (  # noqa: PLC0415
        audit_astral_discipline,
    )

    errors = audit_astral_discipline(root)
    if any("setup-python" not in error.artifact for error in errors):
        return []
    return errors


def _ep_astral_discipline_deferred_annotations(root: Path) -> list[ValidationError]:
    """Run the astral gate against the deferred-annotations fixture.

    Returns:
        The finding against the unbanned import, or nothing when the decoy fired.

    """
    from gzkit.governance.trust_audits.astral_discipline import (  # noqa: PLC0415
        audit_astral_discipline,
    )

    errors = audit_astral_discipline(root)
    if any("deferred-annotations-unbanned" not in error.artifact for error in errors):
        return []
    return errors


def _ep_astral_discipline_admits_baselined(root: Path) -> int:
    """Truthy only when the gate ADMITS a violation the baseline holds."""
    from gzkit.governance.trust_audits.astral_discipline import (  # noqa: PLC0415
        audit_astral_discipline,
    )

    return 0 if audit_astral_discipline(root) else 1


def _ep_id_seam(root: Path) -> list[ValidationError]:
    """Return the finding against the new site, and nothing when the baselined one fired."""
    from gzkit.governance.trust_audits.id_seam import audit_id_seam  # noqa: PLC0415

    errors = audit_id_seam(root)
    if any("src/gzkit/fresh.py" not in error.artifact for error in errors):
        return []
    return errors


def _ep_identifier_kinds(root: Path) -> list[ValidationError]:
    """Return the finding against TASK's width, and nothing when any other row fired."""
    from gzkit.governance.trust_audits.identifier_kinds import (  # noqa: PLC0415
        audit_identifier_kinds,
    )

    errors = audit_identifier_kinds(root)
    if any(not error.artifact.endswith("::TASK") for error in errors):
        return []
    return errors


def _ep_one_home_terms(root: Path) -> list[ValidationError]:
    """Return the finding against the planted page, and nothing when any other site fired."""
    from gzkit.governance.trust_audits._qc_nc_one_home import (  # noqa: PLC0415
        PLANTED_RELPATH,
    )
    from gzkit.governance.trust_audits.one_home_terms import (  # noqa: PLC0415
        audit_one_home_terms,
    )

    errors = audit_one_home_terms(root)
    if any(not error.artifact.startswith(f"{PLANTED_RELPATH}::") for error in errors):
        return []
    return errors


def _ep_one_home_terms_admits_baselined(root: Path) -> int:
    """Truthy only when the gate ADMITS a definition the baseline holds."""
    from gzkit.governance.trust_audits.one_home_terms import (  # noqa: PLC0415
        audit_one_home_terms,
    )

    return 0 if audit_one_home_terms(root) else 1


def _ep_id_seam_admits_baselined(root: Path) -> int:
    """Truthy only when the gate ADMITS a site the baseline holds."""
    from gzkit.governance.trust_audits.id_seam import audit_id_seam  # noqa: PLC0415

    return 0 if audit_id_seam(root) else 1


def _ep_mx_hardening(root: Path) -> list[ValidationError]:
    """Return the dangling-state finding, and nothing when any other finding fired.

    The runner passes a control on any truthy result carrying the expected text,
    so an unfiltered return would let a gate that grounds on the lease, or on an
    ordinary open hangar, pass this control too.

    Returns:
        The MX findings when every one is ``mx-dangling-state``; an empty list when any other
        finding fired, or none did.

    """
    from gzkit.governance.trust_audits.mx_hardening import audit_mx_hardening  # noqa: PLC0415

    errors = audit_mx_hardening(root)
    if any("mx-dangling-state" not in error.message for error in errors):
        return []
    return errors


def _ep_brief_structure(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.brief_structure import (  # noqa: PLC0415
        validate_brief_structure,
    )

    return validate_brief_structure(root)


def _ep_session_green_gate(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.session_green_gate import (  # noqa: PLC0415
        audit_session_green_gate,
    )

    return audit_session_green_gate(root)


def _refuse_every_scope(_scope: str, _project_root: Path) -> bool:
    """Report every scope unclean: a dispatcher for a control that dispatches none.

    The closeout-proof fixture holds only a BEHAVIOR REQ, so no SUPPORT scope is ever
    dispatched. Passing the command layer's real dispatcher would make the control load it,
    and the claim would then name it as a gate target, falsely enrolling every gate that
    loads the dispatcher (GHI #1267, item (c)).

    Returns:
        False, for every scope.

    """
    return False


def _ep_closeout_proof(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.closeout_proof import (  # noqa: PLC0415
        validate_closeout_proof,
    )

    return validate_closeout_proof(root, adr_id="ADR-0.0.99", dispatch_scope=_refuse_every_scope)


def _ep_kind_invariance(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.kind_invariance import audit_kind_invariance  # noqa: PLC0415

    return audit_kind_invariance(root)


def _ep_persona_witness(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.persona_witness import (  # noqa: PLC0415
        audit_persona_witness,
    )

    return audit_persona_witness(root)


def _ep_interview_transcripts(root: Path) -> list[ValidationError]:
    from gzkit.commands.validate_briefs import _validate_interviews  # noqa: PLC0415

    return _validate_interviews(root)


def _ep_receipt_shape(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.receipt_shape import audit_receipt_shape  # noqa: PLC0415

    return audit_receipt_shape(root)


def _ep_orientation_freshness(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.orientation import (  # noqa: PLC0415
        audit_orientation_freshness,
    )

    return audit_orientation_freshness(root)


def _ep_insights_shape(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.insights import audit_insights_shape  # noqa: PLC0415

    return audit_insights_shape(root)


def _ep_instructions_files_budget(root: Path) -> list[ValidationError]:
    """Run the scope exactly as `gz validate --instructions-files-budget` composes it.

    Both arms, summed, mirroring ``validate_cmd``. The char-budget arm is
    advisory until 1.0 (operator ruling 2026-08-17) and contributes no findings;
    the delivery witness still fail-closes on survival-declaration drift. Calling
    only the budget arm would have made this control structurally unable to fail.

    Returns:
        The budget-arm findings followed by the surface-delivery-witness findings.

    """
    from gzkit.governance.trust_audits.instructions_files_budget import (  # noqa: PLC0415
        audit_instructions_files_budget,
    )
    from gzkit.governance.trust_audits.surface_delivery_witness import (  # noqa: PLC0415
        audit_surface_delivery_witness,
    )

    return audit_instructions_files_budget(root) + audit_surface_delivery_witness(root)


def _ep_agents_md_map_conformance(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.agents_md_map_conformance import (  # noqa: PLC0415
        audit_agents_md_map_conformance,
    )

    return audit_agents_md_map_conformance(root)


def _ep_complexity_doctrine_links(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.complexity_doctrine_links import (  # noqa: PLC0415
        validate_complexity_doctrine_links,
    )

    return validate_complexity_doctrine_links(root)


def _ep_complexity_thresholds(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.complexity_thresholds import (  # noqa: PLC0415
        validate_complexity_thresholds,
    )

    return validate_complexity_thresholds(root)


def _ep_req_kind_discipline(root: Path) -> list[ValidationError]:
    from gzkit.commands.validate_req_kind import _validate_req_kind_discipline  # noqa: PLC0415

    return _validate_req_kind_discipline(root)


def _ep_tautological_test_audit(root: Path) -> list[ValidationError]:
    from gzkit.tautological_tests import audit_drift  # noqa: PLC0415

    return audit_drift(root)


def _ep_git_fixture_isolation(root: Path) -> int:
    """Run the predicate the suite's fence fails on; one offender under ``tests/`` is a catch."""
    from gzkit.git_spawn_boundary import git_spawns_outside_boundary  # noqa: PLC0415

    return int(bool(git_spawns_outside_boundary(root / "tests")))


def _ep_chore_suppression(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.chores import audit_chore_suppression  # noqa: PLC0415

    return audit_chore_suppression(root)


def _ep_session_green_gate_delivery(root: Path) -> list[ValidationError]:
    """Run the delivery arm and return its blocking AND advisory findings.

    A missing recording hook is advisory by fixed code property, reported on the
    advisory channel rather than returned (GHI #851). Advisory is a severity, never
    silence, so the control reads that channel too: a witness that drops the report
    for a recording hook must fail at that member.

    Returns:
        The delivery arm's blocking findings followed by one ``session_green_gate_advisory`` finding
        per advisory line it emitted.

    """
    import contextlib  # noqa: PLC0415
    import io  # noqa: PLC0415

    from gzkit.advisory import advisory_lines  # noqa: PLC0415
    from gzkit.governance.trust_audits.session_green_gate import (  # noqa: PLC0415
        audit_session_green_gate,
    )

    stream = io.StringIO()
    with contextlib.redirect_stderr(stream):
        errors = audit_session_green_gate(root, check_delivery=True)
    advisories = [
        ValidationError(type="session_green_gate_advisory", artifact="advisory", message=line)
        for line in advisory_lines(stream.getvalue())
    ]
    return [*errors, *advisories]


def _ep_task_envelope_coherence(root: Path) -> list[ValidationError]:
    from gzkit.commands.validate_task_envelope import (  # noqa: PLC0415
        _validate_task_envelope_coherence,
    )

    return _validate_task_envelope_coherence(root)


def _ep_lock_exchange_coupling(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.lock_exchange_coupling import (  # noqa: PLC0415
        validate_lock_exchange_coupling,
    )

    return validate_lock_exchange_coupling(root)


def _ep_handoff_documents(root: Path) -> int:
    from gzkit.quality import run_handoff_document_audit  # noqa: PLC0415

    return 1 if not run_handoff_document_audit(root).success else 0


#: The slug of the replay control's planted handoff, which its builder writes and this
#: entrypoint alone accepts as named.
_REPLAY_PLANT_SLUG = "replay-plant"


def _ep_handoff_turnover_replay(root: Path) -> list[str]:
    """Return the replay's omission only when the plant alone is named, once (ruling 295).

    The plant is the hangar handoff slugged ``_REPLAY_PLANT_SLUG``, whose turnover omits
    the hung tag; the decoys before the hangar, before the tag hung and naming the tag must
    stay silent, and the plant is reported exactly once.

    Returns:
        The failing replay's one omission line when exactly the plant is named, otherwise
        nothing.

    """
    from gzkit.quality import run_handoff_turnover_replay  # noqa: PLC0415

    result = run_handoff_turnover_replay(root)
    lines = [line for line in result.stdout.splitlines() if line.startswith(".gzkit/")]
    plant = f"-{_REPLAY_PLANT_SLUG}.md: "
    if result.success or len(lines) != 1 or plant not in lines[0]:
        return []
    return lines


def _ep_handoff_documents_populated(root: Path) -> list[str]:
    """Production path for the present-but-empty handoff invariant (GHI #698).

    Returns the audit's blocking finding lines (not a bare ``int``) so the
    control can pin the specific ``Empty required section`` reason via
    ``expect`` — an ``int`` return collapses to ``bool`` and ``_render_findings``
    yields ``""``, which no ``expect`` can match.

    Returns:
        The non-blank stdout lines of a failing handoff audit; an empty list when the audit passes.

    """
    from gzkit.quality import run_handoff_document_audit  # noqa: PLC0415

    result = run_handoff_document_audit(root)
    if result.success:
        return []
    return [line for line in result.stdout.splitlines() if line.strip()]


def _ep_surface_fidelity(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits import validate_surface_fidelity  # noqa: PLC0415

    return validate_surface_fidelity(root)


def _ep_line_endings(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.cross_platform import audit_line_endings  # noqa: PLC0415

    return audit_line_endings(root)


def _ep_smoke_tier(root: Path) -> int:
    import io  # noqa: PLC0415
    from contextlib import redirect_stdout  # noqa: PLC0415

    from gzkit.commands.smoke_cmd import smoke_gate  # noqa: PLC0415

    # Swallow the gate's recovery prose: this control EXPECTS the failure, and a
    # passing `gz validate --qc-binding` that prints failure-shaped text is the
    # exact confusion GHI #726 closed one tier over.
    with redirect_stdout(io.StringIO()):
        return smoke_gate(root)


def _ep_authorship_policy(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.authorship import audit_authorship  # noqa: PLC0415

    return audit_authorship(root)


def _ep_dispatch_absorption_marker(root: Path) -> int:
    from gzkit.quality import run_dispatch_absorption_marker_audit  # noqa: PLC0415

    return 1 if not run_dispatch_absorption_marker_audit(root).success else 0


def _ep_fidelity_presence(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.fidelity_presence import (  # noqa: PLC0415
        audit_fidelity_presence,
    )

    return audit_fidelity_presence(root, grandfather=frozenset())


def _ep_config_registry(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.config_registry import (  # noqa: PLC0415
        audit_config_registry,
    )

    return audit_config_registry(root)


def _ep_waiver_ratchet(root: Path) -> list[ValidationError]:
    from gzkit.governance.trust_audits.waiver_ratchet import audit_waiver_ratchet  # noqa: PLC0415

    return audit_waiver_ratchet(root)


def _ep_exemption_controls(root: Path) -> list[ValidationError]:
    """Drive the production exemption-control audit against the fixture root.

    ``declarations`` injects a one-claim population so the control fails for
    THIS claim's own reason -- an undeclared claim absent from the disclosed
    list -- rather than incidentally tripping on the live registry's 75
    claims being absent from a bare fixture. The audit function itself is the
    real one, never a copy.

    Returns:
        The exemption-control findings for the one-claim injected population.

    """
    from gzkit.governance.trust_audits.exemption_controls import (  # noqa: PLC0415
        audit_exemption_controls,
    )

    return audit_exemption_controls(root, declarations={"nc-undeclared-claim": None})


def _ep_population_controls(root: Path) -> list[ValidationError]:
    """Drive the production population inventory against the fixture's disclosed list.

    ``declarations`` is the registry the floor run already populated, on the
    ``_ep_exemption_controls`` precedent: the audit's decision logic is the real one,
    and discovery is not re-run once per member.

    Returns:
        The population-control findings against the live registry's declarations.

    """
    from gzkit.enforcement import get_enforcement_registry  # noqa: PLC0415
    from gzkit.governance.trust_audits.population_controls import (  # noqa: PLC0415
        audit_population_controls,
    )

    declared = {r.claim_id: r.population for r in get_enforcement_registry()}
    return audit_population_controls(root, declarations=declared)


def _ep_population_controls_admits_disclosed(root: Path) -> int:
    """Truthy only when the inventory ADMITS a fully disclosed registry.

    The admit half of the gate (GHI #797 precedent). An audit that refused a
    disclosed claim would turn the shrink-only list into an unsatisfiable gate;
    the refuse half is proven at every member by ``population-controls``.

    Returns:
        1 when the inventory reports no finding for the fully disclosed registry, else 0.

    """
    from gzkit.enforcement import get_enforcement_registry  # noqa: PLC0415
    from gzkit.governance.trust_audits.population_controls import (  # noqa: PLC0415
        audit_population_controls,
    )

    declared = {r.claim_id: r.population for r in get_enforcement_registry()}
    return 0 if audit_population_controls(root, declarations=declared) else 1


def _ep_gate_enrollment(root: Path) -> list[ValidationError]:
    """Drive the production gate-enrollment inventory against the fixture's disclosed list.

    The audit reads the live validate registry and the registry the floor run already
    populated (discovery is not re-run per member), so the control fails at the one
    scope its fixture left undisclosed.

    Returns:
        The gate-enrollment findings for *root* against the registry's claimed functions.

    """
    from gzkit.enforcement import get_enforcement_registry  # noqa: PLC0415
    from gzkit.governance.trust_audits.gate_enrollment import (  # noqa: PLC0415
        audit_gate_enrollment,
        claimed_functions,
    )

    return audit_gate_enrollment(root, claimed=claimed_functions(get_enforcement_registry()))


def _ep_gate_enrollment_admits_disclosed(root: Path) -> int:
    """Truthy only when the inventory ADMITS a fully disclosed scope population.

    The admit half of the gate (GHI #797 precedent): an audit that refused a disclosed
    scope would make the shrink-only list an unsatisfiable gate. The refuse half is
    proven at every member by ``gate-enrollment``.

    Returns:
        1 when the inventory reports no finding for *root*, else 0.

    """
    from gzkit.enforcement import get_enforcement_registry  # noqa: PLC0415
    from gzkit.governance.trust_audits.gate_enrollment import (  # noqa: PLC0415
        audit_gate_enrollment,
        claimed_functions,
    )

    claimed = claimed_functions(get_enforcement_registry())
    return 0 if audit_gate_enrollment(root, claimed=claimed) else 1


def _ep_evaluation_justify_binding(root: Path) -> list[ValidationError]:
    """Drive the production justify-binding gate at the fixture's planted subject."""
    from gzkit.governance.trust_audits._qc_nc_evaluation import SUBJECT  # noqa: PLC0415
    from gzkit.governance.trust_audits.evaluation_justify_binding import (  # noqa: PLC0415
        validate_evaluation_justify_binding,
    )

    return validate_evaluation_justify_binding(SUBJECT, root)


def _ep_evaluation_justify_binding_admits_qualified(root: Path) -> int:
    """Truthy only when the gate ADMITS a walkthrough that answers the evaluation.

    The admit half (GHI #797 precedent). A gate refusing what `gz justify` can
    produce would be unsatisfiable; the refuse half is `evaluation-justify-binding`.

    Returns:
        1 when the binding validator reports nothing for the fixture subject, else 0.

    """
    from gzkit.governance.trust_audits._qc_nc_evaluation import SUBJECT  # noqa: PLC0415
    from gzkit.governance.trust_audits.evaluation_justify_binding import (  # noqa: PLC0415
        validate_evaluation_justify_binding,
    )

    return 0 if validate_evaluation_justify_binding(SUBJECT, root) else 1


def _ep_gate_callers(root: Path) -> list[ValidationError]:
    """Drive the production uncalled-gate audit against the fixture root.

    ``explicit_scopes=[]`` isolates the chore population the fixture plants; the
    audit function itself is the real one, never a copy.

    Returns:
        The uncalled-gate findings for *root*, with no explicit gz-check scopes.

    """
    from gzkit.governance.trust_audits.gate_callers import audit_gate_callers  # noqa: PLC0415

    return audit_gate_callers(root, gz_check_uncalled_scopes=[])


def _ep_enforcement_floor(records: list[EnforcementClaimRecord]) -> int:
    """NC entrypoint for enforcement-floor: meta-validator must detect FACADE claims.

    Returns facade_count + test_bug_count (non-zero = caught the FACADE = PASS for NC).
    If run_meta_validator is gutted to skip FACADE detection, returns 0 = FACADE for NC.

    Returns:
        The meta-validator's facade count plus test-bug count; non-zero means the FACADE was caught.

    """
    from gzkit.enforcement import run_meta_validator  # noqa: PLC0415

    result = run_meta_validator(registry=records, root=None)
    return result.facade_count + result.test_bug_count


def _ep_theater_signature_scan(root: Path) -> list[TheaterSignatureFinding]:
    """NC entrypoint for theater-signature-scan: the analyzer must catch the planted facade.

    Runs the production static analyzer against the planted ``src/gzkit/planted.py``
    violation; a non-empty findings list = caught = PASS. If the detector is gutted, it
    returns [] = FACADE.

    Returns:
        The analyzer's signature findings for the planted module; empty when the detector missed it.

    """
    from gzkit.governance.trust_audits.theater_signature_scan import (  # noqa: PLC0415
        scan_source_for_signatures,
    )

    planted = root / "src" / "gzkit" / "planted.py"
    return scan_source_for_signatures(planted, rel="src/gzkit/planted.py")
