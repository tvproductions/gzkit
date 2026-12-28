"""Negative-control fixtures + ``@enforces`` registrations for bound QC steps.

ADR-0.0.73 (OBPI-0.0.73-02) introduced these negative controls; ADR-0.0.74
(OBPI-0.0.74-16) re-authored them onto the single ``@enforces`` enforcement-claim
surface so the qc_binding audit and the meta-validator runner share ONE engine
(Boundary Invariant #6 — no second negative-control framework).

Each claim is split into:

* ``_build_<claim>() -> Path`` — builds the known violation in a fresh directory
  inside the runner-owned workspace and returns its path. The runner owns and
  removes that workspace after the entrypoint runs.
* ``_ep_<claim>`` (in ``_qc_nc_entrypoints.py``) — the production enforcement path the
  runner invokes as ``entrypoint(fixture())``.

Genuineness is structural (Boundary Invariant #7): the fixture NEVER calls the
validator; only the runner does, via ``entrypoint(fixture())``. The two formerly
forced controls (``rendition-freshness``, ``rendition-floor-coherence``) are now
UN-FORCED — their entrypoints pass no ``fail_closed=True`` (D1 — genuineness is
absolute).
"""

import base64
import hashlib
import json
import subprocess
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from gzkit.acceptance import REVIEW_SCHEMA
from gzkit.core.domain.identifiers import DispatchId, OutRecordId, kind_table
from gzkit.enforcement import create_fixture_tempdir, enforces, get_enforcement_registry
from gzkit.events import TagHungEvent, TagIssuedEvent
from gzkit.executables import resolve_executable
from gzkit.ledger import Ledger, LedgerEvent, ledger_row
from gzkit.ledger_events import acceptance_recorded_event

from . import _qc_nc_composite as _cx
from . import _qc_nc_corpus as _cr
from . import _qc_nc_entrypoints as _ep
from . import _qc_nc_evaluation as _ev
from . import _qc_nc_gate_enrollment as _ge
from . import _qc_nc_hooks as _hk
from . import _qc_nc_one_home as _oh
from . import _qc_nc_population as _pc
from ._qc_claim_delegations import QC_CLAIM_DELEGATIONS
from ._qc_claim_exemptions import QC_CLAIM_EXEMPTS
from ._qc_claim_populations import QC_CLAIM_POPULATIONS
from ._qc_nc_entrypoints import (
    _REPLAY_PLANT_SLUG,
    _ep_agents_md_numbering_citations,
    _ep_astral_discipline_deferred_annotations,
    _ep_campaign_credit_citations,
    _ep_canon_relative_links,
    _ep_catalog_booked_form,
    _ep_catalog_lock,
    _ep_catalog_orders,
    _ep_catalog_outcome_identity,
    _ep_catalog_outcome_sources,
    _ep_catalog_parentage,
    _ep_catalog_repair_reqs,
    _ep_catalog_work_packages,
    _ep_dependency_currency_citations,
    _ep_handoff_turnover_replay,
    _ep_harness_session_single_source,
    _ep_hexagon_dependencies,
    _ep_hexagon_dependencies_admits_baselined,
    _ep_hexagon_tests,
    _ep_hexagon_tests_admits_baselined,
    _ep_mode_contract_accepted,
    _ep_model_class_only,
    _ep_moved_fact_citations,
    _ep_related_skill_citations,
    _ep_size_limit_citations,
    _ep_supply_chain_audit,
    _ep_supply_chain_audit_admits_ignored,
    _ep_tidy_verdict_citations,
    _ep_ty_strictness,
)

if TYPE_CHECKING:
    from gzkit.enforcement import EnforcementClaimRecord

# ---------------------------------------------------------------------------
# Fixture helpers
# ---------------------------------------------------------------------------


def _mkroot(slug: str) -> Path:
    """Return a fresh directory owned by the active enforcement runner."""
    return create_fixture_tempdir(prefix=f"gzkit-qc-nc-{slug}-")


#: Audit SUBJECT, not a resource path (GHI #938). `.github/skills` appears in
#: this module only as a member of the mirror roster a negative control writes
#: fixtures across, inside a temporary tree — never a location in this
#: repository. The literal names the population under test. `.github/workflows/ci.yml`
#: is likewise only the `file` key of the RO-9 control's baselined violation, a
#: subject the fixture's baseline names, never a path this module opens.
_AUDIT_SUBJECT_LITERALS: tuple[str, ...] = (".github/skills", ".github/workflows/ci.yml")


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # LF on every host: fixtures plant byte-measured artifacts (rendition spans,
    # ownership floors), and Windows text mode would add a CR per line.
    path.write_text(content, encoding="utf-8", newline="\n")


def _write_jsonl(path: Path, records: list[dict[str, object]]) -> None:
    _write(path, "\n".join(json.dumps(record) for record in records) + "\n")


def _minimal_pyproject(root: Path) -> None:
    _write(root / "pyproject.toml", "[project]\nname = 'gzkit-qc-nc'\nversion = '0.0.0'\n")


def _build_empty(slug: str = "empty") -> Path:
    """Violation-by-absence: an empty project where the validator flags a missing artifact.

    DEPRECATED as a violation fixture (GHI #699 generator #2). A bare directory
    violates every claim at once, so the finding it produces is the validator's
    "missing artifact" branch — never the branch the claim actually names. Each
    remaining caller is being replaced by a minimal VALID project carrying exactly
    one planted violation; do not add new callers.

    Returns:
        Path of a fresh, empty fixture directory named after *slug*.

    """
    return _mkroot(slug)


def _build_cli_audit() -> Path:
    """Build a valid doc-coverage manifest whose one command has a mismatched manpage heading.

    `.gzkit.json` clears `ensure_initialized`; the manifest, index, and README Quick
    Start are all well-formed. The single violation is the manpage's H1 naming a
    different command. Without the manifest the command raises an uncaught
    FileNotFoundError, which also exits 1 — so the old empty fixture scored a crash
    as enforcement (GHI #699).

    Returns:
        Path of the fixture project root carrying the mismatched manpage heading.

    """
    root = _mkroot("cli-audit")
    _write(root / ".gzkit.json", "{}\n")
    _write(
        root / "config" / "doc-coverage.json",
        json.dumps(
            {
                "version": "1.0.0",
                "description": "NC fixture manifest",
                "commands": {
                    "demo": {
                        "surfaces": {
                            "manpage": True,
                            "index_entry": True,
                            "operator_runbook": False,
                            "governance_runbook": False,
                            "docstring": False,
                        },
                        "governance_relevant": False,
                    }
                },
            },
            indent=2,
        )
        + "\n",
    )
    from gzkit.doc_coverage.manifest import MANPAGE_DIR, MANPAGE_INDEX  # noqa: PLC0415

    _write(root / MANPAGE_INDEX, "# Index\n\n- [demo](demo.md)\n")
    # The violation: the manpage documents a different command than it is named for.
    _write(root / MANPAGE_DIR / "demo.md", "# gz wrong-name\n")
    # A registered verb — `gz --help` is rejected by the Quick Start validator and
    # would add a second finding, defeating the one-violation isolation.
    _write(root / "README.md", "## Quick Start\n\n```bash\nuv run gz init\n```\n")
    return root


def _build_skill_audit() -> Path:
    """Build a mirrored skill whose SKILL.md omits the required `owner` field.

    All four mirror roots carry byte-identical copies so mirror drift does not add a
    second finding, and the canonical root is non-empty so the CANONICAL-ROOT-EMPTY
    branch does not fire. The one violation is the missing required field.

    Returns:
        Path of the fixture project root whose mirrored SKILL.md lacks `owner`.

    """
    root = _mkroot("skill-audit")
    _write(root / ".gzkit.json", "{}\n")
    # Computed, not hardcoded: a literal date would silently drift past the
    # staleness window and add a second finding, re-degenerating the fixture.
    reviewed = datetime.now(tz=UTC).date().isoformat()
    skill = (
        "---\n"
        "name: demo-skill\n"
        "description: Demo skill for the negative control.\n"
        "lifecycle_state: active\n"
        f"last_reviewed: {reviewed}\n"
        "metadata:\n"
        "  skill-version: 0.1.0\n"
        # The violation: no `owner:` key.
        "---\n\n"
        "# demo-skill\n"
    )
    for mirror in (".gzkit/skills", ".agents/skills", ".claude/skills", ".github/skills"):
        _write(root / mirror / "demo-skill" / "SKILL.md", skill)
    return root


def _build_readiness_audit() -> Path:
    """Every REQUIRED readiness surface present except one.

    `required_failures` is evaluated independently of the score and eval conjuncts,
    so omitting exactly one required surface isolates that check: the required list
    has a single entry naming CLAUDE.md. An empty project failed all six at once
    and proved only that *something* was missing (GHI #699).

    Returns:
        Path of the fixture project root missing exactly one required readiness surface.

    """
    root = _mkroot("readiness-audit")
    _write(root / "AGENTS.md", "# Agents\n")
    # The violation: CLAUDE.md — the one required surface deliberately absent.
    _write(root / ".github" / "discovery-index.json", "{}\n")
    _write(root / "docs" / "user" / "reference" / "agent-input-disciplines.md", "# Disciplines\n")
    _write(
        root / "src" / "gzkit" / "templates" / "obpi.md",
        "## Objective\n\n## Allowed Paths\n\n## Denied Paths\n\n## Discovery Checklist\n",
    )
    return root


def _build_session_green_gate() -> Path:
    """Plant a pre-push hook whose entry is `gz check-config-paths`, not `gz check`.

    The claim is token-adjacency: a hook naming a *different* verb that merely starts
    with "gz check" does not run the session green gate. An absent config file proves
    only the existence branch and leaves that logic uncovered.

    Returns:
        Path of the fixture project root carrying the miswired pre-push hook.

    """
    root = _mkroot("session-green-gate")
    _write(
        root / ".pre-commit-config.yaml",
        "repos:\n"
        "  - repo: local\n"
        "    hooks:\n"
        "      - id: gz-check\n"
        "        name: gz check\n"
        "        entry: gz check-config-paths\n"
        "        language: system\n"
        "        stages: [pre-push]\n",
    )
    return root


def _build_orientation_freshness() -> Path:
    """Wire both SessionStart hooks correctly, then omit one required section heading.

    Everything the audit checks except the heading set is satisfied, so the single
    finding is the heading regression (GHI #338) rather than three missing-file
    findings that never reach the heading or collector-wiring checks.

    The Codex config MUST use the native matcher-group shape — ``matcher`` plus a
    ``hooks`` list of ``type: command`` handlers — whose matchers cover every entry
    in ``_CODEX_START_SOURCES``. ``_codex_session_start_command_strings`` discards
    obsolete flat command arrays wholesale, so the older shape plants a second
    "does not invoke" finding and the fixture stops being minimal-valid.

    Returns:
        Path of the fixture project root whose orientation output omits one required heading.

    """
    root = _mkroot("orientation")
    _write(
        root / ".claude" / "settings.json",
        json.dumps(
            {
                "hooks": {
                    "SessionStart": [
                        {
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": "uv run python scripts/session_orientation.py",
                                }
                            ]
                        }
                    ]
                }
            }
        ),
    )
    _write(
        root / ".codex" / "hooks.json",
        json.dumps(
            {
                "hooks": {
                    "SessionStart": [
                        {
                            "matcher": "*",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": (
                                        'uv run --cache-dir "$(git rev-parse --show-toplevel)'
                                        '/.gzkit/cache/uv" python scripts/session_orientation.py'
                                    ),
                                }
                            ],
                        }
                    ]
                }
            }
        ),
    )
    _write(
        root / "scripts" / "session_orientation.py",
        '"""Orientation stub."""\n\n'
        # The violation: "Git remote state" is absent from the heading set.
        'SECTION_HEADINGS = ("Repo state",)\n\n\n'
        "def collect_remote_state() -> dict:\n"
        '    """Collect remote state."""\n'
        "    return {}\n\n\n"
        "def collect_state() -> dict:\n"
        '    """Collect state."""\n'
        "    return collect_remote_state()\n",
    )
    return root


def _build_complexity_thresholds() -> Path:
    """Ship the real threshold table with one canonical metric's bands removed.

    Exercises the loader, the Pydantic contract, and the canonical-metric coverage
    check. An absent data file short-circuits before any of the three.

    Returns:
        Path of the fixture project root whose threshold table lacks one metric's bands.

    """
    root = _mkroot("complexity-thresholds")
    import importlib.resources  # noqa: PLC0415

    source = importlib.resources.files("gzkit.rules").joinpath("complexity-thresholds.json")
    table = json.loads(source.read_text(encoding="utf-8"))
    table["bands"] = [b for b in table.get("bands", []) if b.get("metric") != "cohesion_lcom4"]
    _write(
        root / ".gzkit" / "rules" / "complexity-thresholds.json",
        json.dumps(table, indent=2) + "\n",
    )
    return root


def _build_line_endings() -> Path:
    """Present a .gitattributes whose directive is too weak to normalize line endings.

    `*.py text` exists but does not pin `eol=lf`, so the audit must flag the weak
    directive — a branch an absent file never reaches.

    Returns:
        Path of the fixture project root carrying the weak `.gitattributes` directive.

    """
    root = _mkroot("line-endings")
    _write(root / ".gitattributes", "*.py text\n")
    return root


def _build_authorship_policy() -> Path:
    """Declare an authorship policy that no git identity can satisfy.

    An absent `.gzkit.json` proves only that the scope no-ops for adopters who
    declare nothing — the branch this audit is FOR is a policy that binds. The
    suffix uses the reserved `.invalid` TLD (RFC 2606) so the control fires
    identically on every machine, whatever `user.email` that machine resolves —
    including one whose global config already satisfies gzkit's real policy.

    Returns:
        Path of the fixture project root declaring the unsatisfiable authorship policy.

    """
    root = _mkroot("authorship-policy")
    _write(
        root / ".gzkit.json",
        json.dumps({"authorship": {"required_email_suffix": "@qc-negative-control.invalid"}}),
    )
    return root


def _build_smoke_tier() -> Path:
    """Present a `tests/` tree that exists but declares no smoke member.

    An absent `tests/` proves only that the path is checked. The branch that
    matters is a populated project whose smoke tier is EMPTY — the
    green-by-emptiness case, where a budget gate passes because it measured
    nothing.

    Returns:
        Path of the fixture project root whose opted-in smoke tier is empty.

    """
    root = _mkroot("smoke-tier")
    _write(root / "tests" / "test_ordinary.py", "def test_nothing():\n    pass\n")
    # The project must OPT IN, or the empty tier is a passing advisory for
    # adopters rather than a breach — which would make this control vacuous.
    _write(root / ".gzkit.json", json.dumps({"smoke": {"required": True}}))
    return root


def _build_dispatch_absorption_marker() -> Path:
    """Present the pool ADR WITHOUT its absorption marker.

    The claim is that the ADR records `absorbed_into: ADR-0.0.73`. A missing file
    proves only that the path is checked, never that the marker is.

    Returns:
        Path of the fixture project root whose pool ADR lacks the absorption marker.

    """
    root = _mkroot("dispatch-absorption-marker")
    pool = root / "docs" / "design" / "adr" / "pool"
    _write(
        pool / "ADR-pool.obpi-pipeline-dispatch-attestation.md",
        "---\nid: ADR-pool.obpi-pipeline-dispatch-attestation\n---\n\n"
        "# OBPI pipeline dispatch attestation\n",
    )
    return root


# ---------------------------------------------------------------------------
# Per-claim violation fixtures
# ---------------------------------------------------------------------------


def _build_lint() -> Path:
    root = _mkroot("lint")
    _minimal_pyproject(root)
    _write(root / "bad.py", "import sys\n")
    return root


def _build_format() -> Path:
    root = _mkroot("format")
    _minimal_pyproject(root)
    _write(root / "bad.py", "x = [1,\n2]\n")
    return root


def _build_module_size() -> Path:
    """Violation: a module over the block band with no grandfather entry.

    The band is planted at 3 rather than the corpus p95 so the fixture module
    can be six lines instead of a thousand — the gate reads its threshold from
    the table, so a small table exercises the same code path a large one does.
    Omitting ``data/module_size_grandfather.json`` leaves the listed set empty,
    which isolates the "over the band and NOT listed" direction; the other three
    directions are driven by the gate's own ``--self-test``.

    Returns:
        Path of the fixture project root carrying the oversized, ungrandfathered module.

    """
    root = _mkroot("module-size")
    _write(
        root / ".gzkit" / "rules" / "complexity-thresholds.json",
        json.dumps(
            {
                "bands": [
                    {
                        "metric": "lizard_file_nloc",
                        "trigger_semantic": "block",
                        "absolute_number": 3,
                    }
                ]
            }
        ),
    )
    _write(root / "src" / "big.py", "".join(f"x{i} = {i}\n" for i in range(6)))
    return root


def _build_tautological_debt() -> Path:
    """Violation: one outstanding tautological op against a zero ceiling (GHI #808).

    A zero ``start_count`` and zero decline pin the ceiling at 0 on every date,
    so the verdict does not decay with the calendar; one planted filesystem read
    co-occurring with an assertion is debt the ceiling cannot hold. The empty
    waiver registry is written because the gate reads it through the registry
    seam, which treats a missing registry as a tree defect.

    Returns:
        Path of the fixture project root carrying one tautological op over a zero ceiling.

    """
    root = _mkroot("tautological-debt")
    _write(
        root / "data" / "tautological_test_debt_target.json",
        json.dumps({"start_date": "2026-01-01", "start_count": 0, "decline_per_month": 0}),
    )
    _write(root / "data" / "tautological_test_waivers.json", json.dumps({"file_waivers": {}}))
    _write(
        root / "tests" / "test_planted.py",
        "from pathlib import Path\n\n\ndef test_reads_file():\n"
        '    text = Path("README.md").read_text()\n    assert "x" in text\n',
    )
    return root


def _build_tautological_debt_waived() -> Path:
    """Plant the same op under a zero ceiling, discharged by a same-file waiver slot.

    The admit half (GHI #797 precedent): a gate that stopped honouring waiver slots
    would count the op as debt and breach, and this control would fail. The refuse
    half is ``tautological-debt``.

    Returns:
        Path of the fixture project root whose tautological op is waived.

    """
    root = _build_tautological_debt()
    _write(
        root / "data" / "tautological_test_waivers.json",
        json.dumps({"file_waivers": {"tests/test_planted.py": ["fixture-rationale"]}}),
    )
    return root


def _build_validator_reachability() -> Path:
    """Violation: every runnable scope is ungated against an empty baseline (GHI #1063).

    The fixture carries no ``gz check`` registry, hook, CI workflow or pre-commit
    entry, so no scope has a gating caller, and the shrink-only baseline discloses
    none of them: the ungated set has grown past its baseline, the ratchet's own
    breach. ``pyproject.toml`` is planted because the script refuses a non-root.

    Returns:
        Path of the fixture project root with ungated scopes and an empty baseline.

    """
    root = _mkroot("validator-reachability")
    _minimal_pyproject(root)
    _write(
        root / "data" / "validator_reachability_grandfather.json",
        json.dumps({"schema_version": 1, "ungated_scopes": []}),
    )
    return root


def _build_validator_reachability_disclosed() -> Path:
    """Plant the same ungated tree, with every runnable scope disclosed in the baseline.

    The admit half (GHI #797 precedent): a ratchet that stopped honouring its
    baseline would breach here and this control would fail. The scope list is the
    ratchet's own ``runnable_scopes()`` over the live parser: an admit control asks
    whether a disclosed scope is admitted, so it discloses exactly what is tiered.

    Returns:
        Path of the fixture project root whose ungated scopes are all disclosed in the baseline.

    """
    import importlib.util  # noqa: PLC0415

    root = _build_validator_reachability()
    from gzkit.quality import source_checkout_chore_script  # noqa: PLC0415

    script = source_checkout_chore_script(
        "control-surface-validator-reachability", "check_reachability.py"
    )
    spec = importlib.util.spec_from_file_location("_nc_reachability_ratchet", script or "")
    if spec is None or spec.loader is None:
        msg = "reachability ratchet script is not in this install"
        raise FileNotFoundError(msg)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    flags = module.runnable_scopes()
    _write(
        root / "data" / "validator_reachability_grandfather.json",
        json.dumps({"schema_version": 1, "ungated_scopes": flags}),
    )
    return root


def _build_ledger_vocabulary_inertness() -> Path:
    """Violation: a declared ledger event type that never fired, undisclosed (GHI #1063).

    The schema declares one type, the ledger is empty and the baseline discloses
    nothing. The type is not one ``probe_producer`` can run in isolation, so no
    fresh-project observation can verify it: the only way out is disclosure.

    Returns:
        Path of the fixture project root with one undisclosed never-fired event type.

    """
    root = _mkroot("ledger-vocabulary-inertness")
    _minimal_pyproject(root)
    _write(
        root / "src" / "gzkit" / "schemas" / "ledger.json",
        json.dumps({"events": {"nc_never_emitted": {"required": [], "properties": {}}}}),
    )
    _write(root / ".gzkit" / "ledger.jsonl", "")
    _write(
        root / "data" / "ledger_vocabulary_grandfather.json",
        json.dumps({"schema_version": 1, "never_fired": []}),
    )
    return root


def _build_ledger_vocabulary_inertness_disclosed() -> Path:
    """Plant the same never-fired type, disclosed by a baseline entry.

    The admit half (GHI #797 precedent); the refuse half is
    ``ledger-vocabulary-inertness``.

    Returns:
        Path of the fixture project root whose never-fired event type is disclosed.

    """
    root = _build_ledger_vocabulary_inertness()
    _write(
        root / "data" / "ledger_vocabulary_grandfather.json",
        json.dumps({"schema_version": 1, "never_fired": ["nc_never_emitted"]}),
    )
    return root


def _build_typecheck() -> Path:
    root = _mkroot("typecheck")
    _minimal_pyproject(root)
    _write(root / "bad.py", "name: str = 1\n")
    return root


def _build_test() -> Path:
    root = _mkroot("test")
    _write(
        root / "tests" / "test_failure.py",
        "import unittest\n\nclass TestFailure(unittest.TestCase):\n    def test_fails(self):\n"
        "        self.assertEqual(1, 2)\n",
    )
    return root


def _build_docs_build() -> Path:
    """Build a docs site whose nav names a page that does not exist.

    A missing nav target is only a WARNING to mkdocs; it fails the build solely
    because ``--strict`` promotes warnings to errors. That makes it the right
    violation for this claim: a control that made mkdocs fail some other way
    (malformed YAML, missing config) would stay green if ``--strict`` were ever
    dropped from the command, which is the exact regression the claim guards.

    This is the shape that shipped broken in this repo — a nav entry pointing at
    a manpage renamed in an earlier pass, green under ``gz check`` until someone
    ran the build by hand (2026-07-26).

    Returns:
        Path of the fixture project root whose mkdocs nav names a missing page.

    """
    root = _mkroot("docs-build")
    _write(root / "docs" / "index.md", "# Home\n")
    _write(
        root / "mkdocs.yml",
        "site_name: gzkit-qc-nc\nnav:\n  - Home: index.md\n  - Missing: absent-page.md\n",
    )
    return root


def _build_docs_build_validation_floor() -> Path:
    """Plant a dead link under a config that downgrades both floored levels (GHI #803).

    ``validation.not_found: ignore`` propagates to nav and links alike, so a strict
    build would stay green over the dead link — the shape that hid 122 dead links in
    this repo. The gate must refuse the config before building.

    Returns:
        Path of the fixture project root whose mkdocs config downgrades the validation floor.

    """
    root = _mkroot("docs-build-validation-floor")
    _write(root / "docs" / "index.md", "# Home\n\n[gone](absent-page.md)\n")
    _write(
        root / "mkdocs.yml",
        "site_name: gzkit-qc-nc\nnav:\n  - Home: index.md\nvalidation:\n  not_found: ignore\n",
    )
    return root


#: The one package the supply-chain fixture locks. The stub OSV service in
#: ``_qc_nc_entrypoints.osv_stub`` answers for whatever the lock names.
_NC_WHEEL_FILES = {
    "ncpkg/__init__.py": "",
    "ncpkg-1.0.dist-info/METADATA": "Metadata-Version: 2.1\nName: ncpkg\nVersion: 1.0\n",
    "ncpkg-1.0.dist-info/WHEEL": (
        "Wheel-Version: 1.0\nGenerator: gzkit-qc-nc\nRoot-Is-Purelib: true\nTag: py3-none-any\n"
    ),
}


def _write_nc_wheel(path: Path) -> None:
    """Write a valid pure-Python wheel, RECORD included, so uv locks and audits it offline."""
    record = []
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as wheel:
        for name, text in _NC_WHEEL_FILES.items():
            data = text.encode("utf-8")
            digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=")
            wheel.writestr(name, data)
            record.append(f"{name},sha256={digest.decode('ascii')},{len(data)}")
        record.append("ncpkg-1.0.dist-info/RECORD,,")
        wheel.writestr("ncpkg-1.0.dist-info/RECORD", "\n".join(record) + "\n")


def _build_supply_chain_audit() -> Path:
    """Violation: a locked package the vulnerability service has an advisory for.

    The lock resolves one local wheel through ``find-links`` with no index, so the
    fixture builds offline; the entrypoint's stub OSV service supplies the
    advisory. A lock missing or stale would fail the audit for a different reason
    (exit 3, or uv's lock check), which the entrypoint does not count as a catch.

    Returns:
        The fixture project root.

    """
    root = _mkroot("supply-chain-audit")
    _write_nc_wheel(root / "wheels" / "ncpkg-1.0-py3-none-any.whl")
    _write(
        root / "pyproject.toml",
        "[project]\nname = 'gzkit-qc-nc'\nversion = '0.0.0'\nrequires-python = '>=3.14'\n"
        "dependencies = ['ncpkg==1.0']\n\n"
        "[tool.uv]\npackage = false\nno-index = true\nfind-links = ['wheels']\n",
    )
    subprocess.run(  # noqa: S603 — fixed argv, executable resolved off PATH
        [resolve_executable("uv"), "lock", "--offline", "--quiet"],
        cwd=root,
        check=True,
        capture_output=True,
    )
    return root


def _build_supply_chain_audit_ignored() -> Path:
    """Admit half: the same lock and advisory, with the advisory in ``[tool.uv.audit] ignore``.

    uv reads the ignore list from the project, so it is a project-controlled admit
    path (ADR-0.0.74 Boundary Invariant #8), exercised here rather than declared away.

    Returns:
        The fixture project root.

    """
    root = _build_supply_chain_audit()
    with (root / "pyproject.toml").open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(f"\n[tool.uv.audit]\nignore = ['{_ep.NC_ADVISORY}']\n")
    return root


_CANARY_NC_GUARD = "def refuses(value):\n    return value < 0\n"


def _build_guard_canary_sweep() -> Path:
    """Violation: a canary whose designated test passes on the mutant (GHI #1191).

    The planted test never calls the guard, so it passes before and after the
    mutation and the mutant survives. The binding hash is the real one for the
    planted guard, so the only thing wrong with this canary is the kill.

    Returns:
        Path of the fixture project root carrying the canary whose test passes on the mutant.

    """
    from gzkit.guard_canary import binding_hash  # noqa: PLC0415

    root = _mkroot("guard-canary-sweep")
    claim, test_id = "nc-planted-claim", "tests.test_planted.TestPlanted.test_never_fails"
    _write(root / "src" / "ncguard" / "__init__.py", "")
    _write(root / "src" / "ncguard" / "checks.py", _CANARY_NC_GUARD)
    _write(root / "tests" / "__init__.py", "")
    _write(
        root / "tests" / "test_planted.py",
        "import unittest\n\n\nclass TestPlanted(unittest.TestCase):\n"
        "    def test_never_fails(self):\n        self.assertTrue(True)\n",
    )
    _write(
        root / "data" / "guard_canaries.json",
        json.dumps(
            {
                "canaries": [
                    {
                        "claim_id": claim,
                        "guard": "ncguard.checks:refuses",
                        "failing_test": test_id,
                        "mutation": {
                            "find": "return value < 0",
                            "replace": "return False",
                            "label": "guard never refuses",
                        },
                        "binding_sha256": binding_hash(_CANARY_NC_GUARD, claim, test_id),
                        "authority": "negative control (GHI #1191)",
                    }
                ]
            }
        ),
    )
    return root


def _build_behave() -> Path:
    """Build a scenario whose step FAILS — not one whose step is merely undefined.

    The bare feature file made behave exit 1 with
    ``ConfigError: No steps directory``: a configuration bail before any scenario
    was evaluated, indistinguishable from a real failure at exit 1 (GHI #699). A
    steps module makes behave run the scenario and fail it on the assertion, which
    is the outcome the claim actually names.

    Returns:
        Path of the fixture project root carrying the failing behave scenario.

    """
    root = _mkroot("behave")
    _write(
        root / "features" / "failing.feature",
        "Feature: failing\n  Scenario: fails\n    Given the step asserts false\n",
    )
    _write(
        root / "features" / "steps" / "demo_steps.py",
        "from behave import given\n\n\n"
        '@given("the step asserts false")\n'
        "def step_impl(context):\n"
        '    raise AssertionError("planted negative-control failure")\n',
    )
    return root


def _build_parity_check() -> Path:
    root = _mkroot("parity-check")
    _write(root / "docs" / "proposals" / "REPORT-TEMPLATE-airlineops-parity.md", "# Bad\n")
    return root


def _build_unscoped_rules() -> Path:
    root = _mkroot("unscoped-rules")
    _write(root / ".gzkit" / "manifest.json", '{"rules": {"unscoped_allowlist": []}}\n')
    _write(root / ".gzkit" / "rules" / "bad.md", '---\npaths: "**"\n---\n# Bad\n')
    return root


def _build_status_writer_coverage() -> Path:
    """Plant a ``status:`` writer that bypasses the single invariant monitor.

    GHI #669 is about a guard whose coverage was ASSERTED rather than
    demonstrated — every writer routed through the monitor by convention, and
    nothing would have noticed the next one that did not. An audit for that
    class which only ever runs on a clean tree would reproduce the defect it
    was built to close, so it ships with a tree it must go red on.

    Returns:
        Path of the fixture project root carrying the monitor-bypassing status writer.

    """
    root = _mkroot("status-writer-coverage")
    _write(
        root / "src" / "gzkit" / "commands" / "rogue_writer.py",
        "def promote_brief(content: str) -> str:\n"
        '    return _upsert_frontmatter_value(content, "status", "Completed")\n',
    )
    return root


def _build_transcribed_adr_counts() -> Path:
    """Plant a live transcribed OBPI count, plus the record that must survive.

    GHI #768's binding constraint is that a remedy must not falsify the
    archive: most of the 135 `N/M` figures under `docs/` are dated records that
    are CORRECT as history. So this control plants both poles — a live claim the
    audit must catch, and a historical one under a declared section that it must
    leave alone. A control planting only the violation would pass just as well
    against an audit that flagged everything, which is the blanket sweep the
    issue forbids.

    Returns:
        Path of the fixture project root carrying the live transcribed count and the dated record.

    """
    root = _mkroot("transcribed-adr-counts")
    _write(
        root / "data" / "transcribed_count_surfaces.json",
        json.dumps(
            {
                "surfaces": [
                    {"path": "docs/governance/live.md", "historical_sections": ["Amendments"]}
                ]
            }
        ),
    )
    _write(
        root / "docs" / "governance" / "live.md",
        "# Campaign\n\n"
        "## Queue\n\n"
        "- [ ] `ADR-0.35.0-canon-entry-corpus-landing` is `Draft` 0/10 landed.\n\n"
        "## 9. Amendments (carried forward)\n\n"
        "- 2026-07-29: `ADR-0.35.0-canon-entry-corpus-landing` read 0/9 landed.\n",
    )
    return root


def _build_obpi_lifecycle_coherence() -> Path:
    """Seed one undisposed OBPI whose parent does not resolve and whose brief is absent.

    Proves the census can fail — a gate that cannot go red on a known-bad tree
    is green-by-emptiness, not evidence (GHI #584).

    Returns:
        Path of the fixture project root carrying the undisposed, orphaned OBPI.

    """
    root = _mkroot("obpi-lifecycle-coherence")
    _write(
        root / ".gzkit" / "ledger.jsonl",
        json.dumps(
            {
                "schema": "gzkit.ledger.v1",
                "event": "obpi_created",
                "id": "OBPI-9.9.9-01-phantom",
                "ts": "2026-01-01T00:00:00+00:00",
                "parent": "ADR-9.9.9-vanished",
            }
        )
        + "\n",
    )
    return root


def _build_adr_status_freshness() -> Path:
    root = _mkroot("adr-status")
    _write(root / "docs" / "governance" / "GovZero" / "adr-status.md", "stale\n")
    _write(
        root
        / "docs"
        / "design"
        / "adr"
        / "foundation"
        / "ADR-0.0.1-example"
        / "ADR-0.0.1-example.md",
        "---\nid: ADR-0.0.1-example\nlane: Lite\nkind: foundation\n---\n# Example\n",
    )
    return root


def _build_pool_interview_schema() -> Path:
    """Violation: a pool interview record carrying the invented nested key.

    Plants the REAL drift shape rather than a degenerate one, per the doctrine
    ``_build_theater_signature_scan`` records: commit ``8b0a2f32`` found exactly
    this ``forcing_functions`` nested key on two committed records, where the
    CLI loader would have rejected it and the pool bucket had no reader to. It
    was repaired by hand with no guard left behind — PASS-on-violation here
    means the audit catches the actual class that shipped (GHI #719).

    Returns:
        Path of the fixture project root whose pool interview record carries the nested key.

    """
    root = _mkroot("pool-interview")
    _write(
        root / "docs" / "design" / "adr" / "pool" / "sample-thing-interview.json",
        json.dumps(
            {
                "id": "ADR-pool.sample-thing",
                "title": "Sample Thing",
                "semver": "pool",
                "lane": "heavy",
                "parent": "ADR-0.8.0",
                "intent": "why",
                "decision": "what",
                "positive_consequences": "good",
                "negative_consequences": "bad",
                "checklist": "steps",
                "alternatives": "rejected",
                "forcing_functions": {"pre_mortem": "the shape 8b0a2f32 repaired"},
            }
        ),
    )
    return root


def _build_advisory_scorecard() -> Path:
    """Violation: a canonical rule absent from the scorecard's Coverage Ledger.

    The rule carries a valid ``<!-- rule-version: -->`` marker (a missing marker
    is `--rule-version-markers`' finding and this scope deliberately skips it, so
    an unmarked fixture would be hollow), and the scorecard mentions the rule's
    filename stem *in prose* without a ledger row. That last detail is the point:
    stem presence was the entire pre-GHI-754 check, so a fixture whose stem was
    absent would pass the old implementation too and prove nothing about the
    proxy having been removed.

    Returns:
        Path of the fixture project root whose scorecard omits one canonical rule.

    """
    root = _mkroot("advisory-scorecard")
    _write(
        root / ".gzkit" / "rules" / "sample-rule.md",
        "<!-- rule-version: 1.2.3 -->\n\n"
        "> **Rule version:** `1.2.3` — fixture.\n\n"
        "## Invariant\n\n**Something binding.**\n",
    )
    _write(
        root / "docs" / "governance" / "advisory-rules-audit.md",
        "# Advisory Rules Audit\n\n"
        "## Coverage Ledger\n\n"
        "| Rule file | Scored at rule-version |\n|---|---|\n\n"
        "### Sample Rule (`.gzkit/rules/sample-rule.md`)\n\n"
        "| # | Rule | Score | Notes |\n|---|------|-------|-------|\n"
        "| 1 | Something binding | **Judgment** | prose only |\n",
    )
    return root


def _build_advisory_scorecard_counts() -> Path:
    """Violation: a Summary roll-up whose counts contradict the rows beneath it.

    The fixture plants **both** poles, because a control that only plants a wrong
    count passes equally well against an audit that flags every scorecard. The
    `Promotable` row is transcribed correctly (1, and one row scores it) and must
    NOT be flagged; the `Mechanical` row claims 9 where the rows show 1.

    One scored row deliberately carries an escaped pipe inside a code span, which
    is what shifted the Score column and silently dropped three real rows from
    the first cut of this count. A fixture without one cannot tell a correct
    parse from a three-row undercount.

    Returns:
        Path of the fixture project root whose scorecard Summary contradicts its rows.

    """
    root = _mkroot("advisory-scorecard-counts")
    _write(
        root / ".gzkit" / "rules" / "sample-rule.md",
        "<!-- rule-version: 1.2.3 -->\n\n"
        "> **Rule version:** `1.2.3` — fixture.\n\n"
        "## Invariant\n\n**Something binding.**\n",
    )
    _write(
        root / "docs" / "governance" / "advisory-rules-audit.md",
        "# Advisory Rules Audit\n\n"
        "## Coverage Ledger\n\n"
        "| Rule file | Scored at rule-version |\n|---|---|\n"
        "| `sample-rule.md` | `1.2.3` |\n\n"
        "## Scorecard\n\n"
        "### Sample Rule (`.gzkit/rules/sample-rule.md`)\n\n"
        "| # | Rule | Score | Notes |\n|---|------|-------|-------|\n"
        "| 1 | Use `str \\| None` not `Optional[str]` | **Mechanical** | ruff UP007 |\n"
        "| 2 | Something tractable | **Promotable** | no reader yet |\n\n"
        "## Summary\n\n"
        "| Score | Rows | % |\n|---|---|---|\n"
        "| **Mechanical** | 9 | 90% |\n"
        "| **Promotable** | 1 | 10% |\n",
    )
    return root


def _build_advisory_scorecard_ruff_reachability() -> Path:
    """Violation: a **Mechanical** row citing a ruff code ruff would not run.

    The fixture plants all three poles, because a control that only plants an
    unreachable citation passes equally well against an audit that flags every
    row naming ruff:

    * Row 1 is **Mechanical** and cites a SELECTED code — must NOT be flagged.
    * Row 2 is **Mechanical** and cites an unselected one — the violation, and
      row 44's exact shape before `S602` was added to the select list.
    * Row 3 is **Judgment** and cites the same unselected code — must NOT be
      flagged. Naming a code you are not claiming to enforce is the honest
      disclosure this whole family exists to produce (`pythonic.md` § Imports
      does it with PLC0415's measured violations); a control without this pole
      cannot tell the score gate from a keyword scan.

    A `pyproject.toml` must be planted: with no readable ruff configuration
    `_ruff_selection` returns None and the arm reports nothing, which would make
    an otherwise-correct fixture a hollow control.

    Returns:
        Path of the fixture project root whose Mechanical row cites an unenabled ruff code.

    """
    root = _mkroot("advisory-scorecard-ruff-reachability")
    _write(
        root / ".gzkit" / "rules" / "sample-rule.md",
        "<!-- rule-version: 1.2.3 -->\n\n"
        "> **Rule version:** `1.2.3` — fixture.\n\n"
        "## Invariant\n\n**Something binding.**\n",
    )
    _write(root / "pyproject.toml", '[tool.ruff.lint]\nselect = ["E", "F", "BLE"]\n')
    _write(
        root / "docs" / "governance" / "advisory-rules-audit.md",
        "# Advisory Rules Audit\n\n"
        "## Coverage Ledger\n\n"
        "| Rule file | Scored at rule-version |\n|---|---|\n"
        "| `sample-rule.md` | `1.2.3` |\n\n"
        "## Scorecard\n\n"
        "### Sample Rule (`.gzkit/rules/sample-rule.md`)\n\n"
        "| # | Rule | Score | Notes |\n|---|------|-------|-------|\n"
        "| 1 | No bare except | **Mechanical** | enforced by ruff BLE001 |\n"
        "| 2 | No shell=True | **Mechanical** | enforced by ruff S602 |\n"
        "| 3 | No lazy imports | **Judgment** | ruff PLC0415 is not enabled |\n",
    )
    return root


def _build_adr_taxonomy() -> Path:
    """Violation: a `kind: foundation` ADR carrying a feature semver.

    ADR-0.0.17 pins `kind: foundation` to `0.0.x`, so a `0.9.0` foundation is
    the kind/semver incoherence the taxonomy scope exists to refuse. The ADR
    tree must be planted — `audit_adr_taxonomy` returns clean on an absent
    `docs/design/adr/`, which would make an empty fixture a hollow control.

    Returns:
        Path of the fixture project root carrying the foundation ADR with a feature semver.

    """
    root = _mkroot("adr-taxonomy")
    _write(
        root
        / "docs"
        / "design"
        / "adr"
        / "foundation"
        / "ADR-0.9.0-example"
        / "ADR-0.9.0-example.md",
        "---\nid: ADR-0.9.0-example\nlane: Lite\nkind: foundation\nsemver: 0.9.0\n---\n# Example\n",
    )
    return root


def _build_adversarial_validation() -> Path:
    """Violation: a post-cutover heavy completion with no verdict, in a brief with no 4b section.

    Trips BOTH halves of the audit (GHI #676) — a control that exercised only the
    brief scan would leave the ledger-coherence half unproven, which is the half
    the issue was actually about.

    Returns:
        Path of the fixture project root carrying the verdictless heavy completion.

    """
    root = _mkroot("adversarial-validation")
    obpi_id = "OBPI-0.0.1-01-example"
    _write(
        root / "docs" / "design" / "adr" / "foundation" / "ADR-0.0.1-x" / "obpis" / f"{obpi_id}.md",
        f"---\nid: {obpi_id}\nlane: heavy\nstatus: Completed\n---\n\n### Key Proof\n\nran it.\n",
    )
    _write_jsonl(
        root / ".gzkit" / "ledger.jsonl",
        [
            {
                "event": "obpi_receipt_emitted",
                "id": obpi_id,
                "ts": "2030-01-01T00:00:00+00:00",
                "receipt_event": "completed",
            }
        ],
    )
    return root


def _build_red_parity() -> Path:
    """Violation: a completed heavy-lane BEHAVIOR REQ with no RED witness.

    The completion receipt is stamped past the GHI #642 cutover so the brief is in
    scope; no `red_receipt_emitted` event is written, which is the finding.

    Returns:
        Path of the fixture project root carrying the BEHAVIOR REQ with no RED witness.

    """
    root = _mkroot("red-parity")
    obpi_id = "OBPI-0.0.1-01-example"
    _write(
        root / "docs" / "design" / "adr" / "foundation" / "ADR-0.0.1-x" / "obpis" / f"{obpi_id}.md",
        f"---\nid: {obpi_id}\nlane: heavy\nstatus: Completed\n---\n\n"
        "## Acceptance Criteria\n\n"
        "- [x] REQ-0.0.1-01-01 [behavior]: the system does X when Y\n",
    )
    _write_jsonl(
        root / ".gzkit" / "ledger.jsonl",
        [
            {
                "event": "obpi_receipt_emitted",
                "id": obpi_id,
                "ts": "2030-01-01T00:00:00+00:00",
                "receipt_event": "completed",
            }
        ],
    )
    return root


def _build_producer_field_parity() -> Path:
    """Violation: a producer writes a payload field neither contract declares.

    The exact shape GHI #877 missed — ``_book_aborted_exit`` wrote ``aborted``
    on ``airlock_out`` while both contracts were silent. The fixture producer has
    never fired, so no row exists to parse: a committed-row fence is green here by
    construction, which is why this control is bound to the PRODUCER-side audit.

    Returns:
        Path of the fixture project root whose producer writes the undeclared payload field.

    """
    root = _mkroot("producer-field-parity")
    _write(
        root / "src" / "gzkit" / "producer.py",
        "from gzkit.ledger import LedgerEvent\n\n\n"
        "def emit() -> LedgerEvent:\n"
        '    return LedgerEvent(event="airlock_out", id="OBPI-X", '
        'extra={"undeclared_field": True})\n',
    )
    _write(
        root / "src" / "gzkit" / "schemas" / "ledger.json",
        json.dumps({"events": {"airlock_out": {"required": [], "properties": {}}}}),
    )
    return root


def _build_rendition_freshness() -> Path:
    root = _mkroot("rendition-freshness")
    _write(
        root / ".gzkit" / "corpus" / "AGENTS.md.jsonl",
        json.dumps(
            {
                "id": "entry-1",
                "surface": "AGENTS.md",
                "section": "attestation",
                "text": "some corpus content",
                "tier": "compressible",
                "classification": "Judgment",
                "origin": "negative-control",
                "ts": "2026-01-01T00:00:00+00:00",
            }
        )
        + "\n",
    )
    # A committed rendition with NO provenance sidecar over a real corpus: the
    # rendition's derivation from the corpus is unproven, so the gate MUST flag it.
    _write(root / ".gzkit" / "renditions" / "AGENTS.md" / "root.md", "old\n")
    return root


def _build_rendition_floor_coherence() -> Path:
    root = _mkroot("rendition-floor")
    _write(
        root / ".gzkit" / "corpus" / "AGENTS.md.jsonl",
        json.dumps(
            {
                "id": "invariant-entry",
                "surface": "AGENTS.md",
                "section": "attestation",
                "text": "MUST APPEAR VERBATIM",
                "tier": "invariant",
                "classification": "Judgment",
                "origin": "negative-control",
                "ts": "2026-01-01T00:00:00+00:00",
            }
        )
        + "\n",
    )
    # A committed rendition that drops an invariant-tier entry MUST be flagged.
    _write(root / ".gzkit" / "renditions" / "AGENTS.md" / "root.md", "missing\n")
    return root


def _build_rendition_lineage() -> Path:
    """Plant a committed rendition whose OWNED section drifted from the corpus.

    Mirrors `tests/governance/test_rendition_lineage.py`'s drift fixture: a
    genuine two-section surface with a manifest route, a corpus entry, an
    ownership declaration, and a VALID committed lineage sidecar -- but the
    committed owned section holds hand-authored prose the corpus never said.
    A fixture lacking the lineage sidecar would prove nothing: a missing
    committed lineage is disclosed (exit 0, operator ruling 2026-09-11), never
    failed, so the control's only reachable fail-closed path is drift inside a
    WITNESSED owned section.

    Returns:
        Path of the fixture project root whose committed rendition drifted from the corpus.

    """
    from gzkit.content.corpus_store import append_entry  # noqa: PLC0415
    from gzkit.content.lineage import lineage_path  # noqa: PLC0415
    from gzkit.content.models import CorpusEntry  # noqa: PLC0415
    from gzkit.content.ownership import declaration_path, sections_digest  # noqa: PLC0415
    from gzkit.content.rendition_store import rendition_path  # noqa: PLC0415
    from gzkit.governance.events import emit_section_ownership_genesis  # noqa: PLC0415

    root = _mkroot("rendition-lineage")
    surface = "NCSurface.md"
    consumer = "root"
    canon_text = "Canon body line the corpus owns."
    drift_chunk = "## Owned Section\n\nHand-authored prose the corpus never said.\n"
    unowned_chunk = "## Unowned Section\nHand-authored prose nobody claims.\n"
    committed_text = drift_chunk + unowned_chunk

    _write(
        root / "data" / "vendor-manifest.json",
        json.dumps(
            {
                "content_type_routes": {"NCType": [consumer]},
                "content_type_temperatures": {"NCType": {consumer: "lite"}},
                "surface_content_types": {surface: "NCType"},
            }
        ),
    )

    append_entry(
        root,
        surface,
        CorpusEntry(
            id="e-canon",
            surface=surface,
            section="owned-section",
            tier="compressible",
            classification="Ambiguous",
            text=canon_text,
            origin="negative-control",
            ts="2026-01-01T00:00:00+00:00",
        ),
    )

    _write(rendition_path(root, surface, consumer), committed_text)

    sections = {"owned-section": "corpus-owned", "unowned-section": "unowned"}
    digest = sections_digest(sections)
    unowned_floor = len(unowned_chunk.encode("utf-8"))
    event_id = f"section-ownership-genesis-{surface}-{digest[:12]}"
    emit_section_ownership_genesis(root, event_id, surface, digest, unowned_floor)
    _write(
        declaration_path(root, surface),
        json.dumps(
            {
                "surface": surface,
                "sections": sections,
                "unowned_byte_floor": unowned_floor,
                "measured_at": "2026-01-01T00:00:00Z",
                "floor_event_id": event_id,
            }
        ),
    )

    owned_span = len(drift_chunk.encode("utf-8"))
    unowned_span = len(unowned_chunk.encode("utf-8"))
    _write(
        lineage_path(root, surface, consumer),
        json.dumps(
            {
                "owned-section": {
                    "owned": True,
                    "entry_ids": ["e-canon"],
                    "byte_span": [0, owned_span],
                },
                "unowned-section": {
                    "owned": False,
                    "entry_ids": [],
                    "byte_span": [owned_span, owned_span + unowned_span],
                },
            }
        ),
    )
    return root


def _build_doc_code_citations() -> Path:
    """Plant governance prose citing a `src/gzkit/` module that does not exist.

    Three decoys carry the property under control. The SAME unresolvable
    citation is planted inside a fenced block and under a skip marker, so a
    control that simply counted citations would pass on an arm that had stopped
    honouring either exemption. A fourth citation sits in the SIBLING list item
    directly after the marked one: a Markdown list has no blank line between its
    items, so an arm scoping the marker to the next blank line would swallow
    that sibling and the control would catch it (GHI #1083).

    One resolving citation is planted too, so the control cannot pass on an arm
    that flags every `src/gzkit/` string it sees.

    Returns:
        Path of the fixture project root whose prose cites a nonexistent module.

    """
    root = _mkroot("doc-code-citations")
    _write(root / "src" / "gzkit" / "real.py", "")
    _write(
        root / "docs" / "governance" / "runbook.md",
        "# Runbook\n\n"
        "- Implementation: `src/gzkit/absent.py`\n"
        "- Resolves fine: `src/gzkit/real.py`\n"
        "\n"
        "<!-- gz-validate-skip: code-citation -->\n"
        "- Corrected: `src/gzkit/exempt_by_marker.py` is now elsewhere.\n"
        "- Sibling item citing `src/gzkit/sibling_must_fail.py`.\n"
        "\n"
        "```bash\n"
        "cat src/gzkit/inside_fence.py\n"
        "```\n",
    )
    return root


def _build_doc_code_citations_exempted() -> Path:
    """Plant ONLY citations the gate must ADMIT, so the admit path is exercised.

    The admit half of the gate (GHI #797 precedent). Every citation here is
    unresolvable, so a gate that had stopped honouring its escape marker would
    report findings and this control would fail. The refuse half is proven at
    every member by ``doc-code-citations``.

    Both admit surfaces are planted: the skip marker, and a fenced code block.

    Returns:
        Path of the fixture project root carrying only citations the gate must admit.

    """
    root = _mkroot("doc-code-citations-exempted")
    _write(
        root / "docs" / "governance" / "record.md",
        "# Dated record\n\n"
        "<!-- gz-validate-skip: code-citation -->\n"
        "- As it stood in January: `src/gzkit/absent_but_marked.py`\n"
        "\n"
        "```bash\n"
        "cat src/gzkit/absent_in_fence.py\n"
        "```\n",
    )
    return root


def _build_model_class_only() -> Path:
    """Plant a versioned model ID in each canon root, and the same ID in a record.

    The three roots are written here literally rather than read from the audit's
    own ``SCAN_ROOTS``, so a scope that quietly dropped one fails the control. The
    handoff copy is a record of which model did a piece of work and must stay
    unflagged (GHI #1284).

    Returns:
        The fixture project root.

    """
    root = _mkroot("model-class-only")
    _write(root / ".gzkit" / "rules" / "r.md", "`haiku` maps to `claude-haiku-4-5`\n")
    _write(root / ".gzkit" / "skills" / "s" / "SKILL.md", "dispatch claude-opus-5-5\n")
    _write(root / ".gzkit" / "agents" / "a.md", "model: claude-sonnet-5\n")
    _write(root / ".gzkit" / "handoffs" / "h.md", "flown by claude-haiku-4-5\n")
    return root


_HEXAGON_MAP = (
    '[tool.py-gzkit.hexagon]\npackage = "app"\nsource-root = "src"\n'
    'domain = ["app.core.domain"]\ndriving-adapters = ["app.cli"]\n'
)

_HEXAGON_BREACH = "import app.core.domain.record -> app.cli"


def _hexagon_root(slug: str) -> Path:
    """Build a mapped package whose domain imports the driving adapter, plus a decoy.

    The decoy is a domain module importing only stdlib and Pydantic, which the
    rules admit, so a gate that refused it would report a second finding.

    Returns:
        The fixture project root.

    """
    root = _mkroot(slug)
    _write(root / "pyproject.toml", _HEXAGON_MAP)
    for rel in ("app", "app/core", "app/core/domain", "app/cli"):
        _write(root / "src" / rel / "__init__.py", "")
    _write(root / "src" / "app" / "cli" / "main.py", "")
    _write(root / "src" / "app" / "core" / "domain" / "record.py", "from app.cli import main\n")
    _write(root / "src" / "app" / "core" / "domain" / "ok.py", "import json\nimport pydantic\n")
    return root


def _build_hexagon_dependencies() -> Path:
    """Plant a domain module importing the driving adapter (RP-15 tranche 6).

    Returns:
        The fixture project root.

    """
    return _hexagon_root("hexagon-dependencies")


_HEXAGON_TEST_MAP = (
    '[tool.py-gzkit.hexagon]\npackage = "app"\nsource-root = "src"\n'
    'kernel = ["app.kernel"]\ndomain = ["app.core.domain"]\ndriving-adapters = ["app.cli"]\n'
)

_HEXAGON_TEST_OK = (
    "import subprocess\nimport unittest\nfrom unittest.mock import patch\n\n"
    "from app.cli import main\nfrom gzkit.traceability import covers\n\n\n"
    "class TestOk(unittest.TestCase):\n"
    '    @covers("REQ-0001-ok")\n'
    "    def test_ok(self):\n"
    "        # given\n        expected = None\n"
    '        # when\n        with patch.object(subprocess, "run"):\n'
    "            result = main.run()\n"
    "        # then\n        self.assertEqual(result, expected)\n"
)

#: The planted findings: one per gate, an adapter patching a package target and a
#: bare double; the control catches only all five.
HEXAGON_TEST_BREACHES = frozenset(
    {
        "mock tests/test_domain.py -> unittest.mock",
        "mock tests/test_patch.py -> app.cli.main.run",
        "mock tests/test_double.py -> MagicMock()",
        "labels tests/test_cli.py::TestCli.test_cli",
        "covers tests/test_cli.py::TestCli.test_cli",
    }
)


def _hexagon_test_root(slug: str) -> Path:
    """Build a mapped package with planted breaches for every gate, plus decoys.

    The breaches are an inner-region test importing ``unittest.mock``, an adapter
    test patching a package target, and a test method with neither labels nor
    ``@covers``.

    The decoys are a conforming adapter test patching only an outer target, a fake
    adapter's test declaring its exemption with no ``@covers``, and a kernel test
    importing ``unittest.mock``; a gate that refused any of them would report a
    finding outside the planted ones.

    Returns:
        The fixture project root.

    """
    root = _mkroot(slug)
    _write(root / "pyproject.toml", _HEXAGON_TEST_MAP)
    for rel in ("app", "app/kernel", "app/core", "app/core/domain", "app/cli"):
        _write(root / "src" / rel / "__init__.py", "")
    _write(root / "src" / "app" / "cli" / "main.py", "def run():\n    return None\n")
    _write(root / "tests" / "test_ok.py", _HEXAGON_TEST_OK)
    _write(
        root / "tests" / "test_double.py",
        "from unittest.mock import MagicMock\n"
        + _HEXAGON_TEST_OK.replace(
            "        expected = None\n", "        expected = MagicMock()()\n"
        ),
    )
    _write(
        root / "tests" / "test_patch.py",
        _HEXAGON_TEST_OK.replace('patch.object(subprocess, "run")', 'patch("app.cli.main.run")'),
    )
    _write(
        root / "tests" / "test_fake.py",
        "# hexagon-test: fake-adapter\n"
        + _HEXAGON_TEST_OK.replace('    @covers("REQ-0001-ok")\n', ""),
    )
    _write(
        root / "tests" / "test_kernel.py",
        "import unittest\nfrom unittest import mock\n\nfrom app.kernel import bases\n",
    )
    _write(
        root / "tests" / "test_domain.py",
        "import unittest\nfrom unittest import mock\n\nfrom app.core.domain import record\n",
    )
    _write(
        root / "tests" / "test_cli.py",
        "import unittest\n\nfrom app.cli import main\n\n\n"
        "class TestCli(unittest.TestCase):\n"
        "    def test_cli(self):\n        self.assertIsNone(main.run())\n",
    )
    return root


def _build_hexagon_tests() -> Path:
    """Plant one breach per hexagon test gate (RP-7, change order of 2026-11-12).

    Returns:
        The fixture project root.

    """
    return _hexagon_test_root("hexagon-tests")


def _build_hexagon_tests_baselined() -> Path:
    """Hold the same breaches in the shrink-only baseline: the gate MUST admit them.

    The admit half: gzkit's own findings sit in the baseline until its tests are
    rewritten, so a gate that stopped honouring the baseline would hold the tree red.
    The refuse half is proven by ``hexagon-tests``.

    Returns:
        The fixture project root, its breaches held in the baseline.

    """
    root = _hexagon_test_root("hexagon-tests-baselined")
    _write(
        root / "data" / "hexagon_test_baseline.json",
        json.dumps({"findings": sorted(HEXAGON_TEST_BREACHES)}),
    )
    return root


def _build_hexagon_dependencies_baselined() -> Path:
    """Hold the same breach in the shrink-only baseline: the gate MUST admit it.

    The admit half: gzkit's own findings sit in the baseline until its code
    migrates, so a gate that stopped honouring the baseline would hold the tree red.
    The refuse half is proven by ``hexagon-dependencies``.

    Returns:
        The fixture project root, its breach held in the baseline.

    """
    root = _hexagon_root("hexagon-dependencies-baselined")
    _write(
        root / "data" / "hexagon_dependency_baseline.json",
        json.dumps({"findings": [_HEXAGON_BREACH]}),
    )
    return root


def _build_dependency_currency_citations() -> Path:
    """Plant a currency grade in each root and root file, with three decoys.

    Each planted file sits directly under its root, so the entrypoint can name the
    root each finding came from; the roots are written literally. The decoys are
    the chore's own grade, an R&D record and a chore proof, all of which must stay
    silent (GHI #1370).

    Returns:
        The fixture project root.

    """
    # The age is filled in at run time: this module is source the scope reads.
    years = 2
    grade = f"A dependency older than {years} years is stale.\n"
    root = _mkroot("dependency-currency-citations")
    for rel in (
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
    ):
        _write(root / rel / "x.md", grade)
    for rel in ("AGENTS.md", "CLAUDE.md", "README.md"):
        _write(root / rel, grade)
    _write(root / ".gzkit" / "chores" / "dependency-currency" / "CHORE.md", grade)
    _write(root / "docs" / "rnd" / "r.md", grade)
    _write(root / ".gzkit" / "chores" / "c" / "proofs" / "p.md", grade)
    return root


def _build_moved_fact_citations() -> Path:
    """Plant a dropped-criterion restatement in each root and root file, with four decoys.

    Each planted file sits directly under its root and the roots are written
    literally. The decoys are a dated lineage line, a chore proof, the governance
    routing doc (not read) and a `.j2` template (not read), all of which must stay
    silent (GHI #1370).

    Returns:
        The fixture project root.

    """
    # The window is filled in at run time: this module is source the scope reads.
    days = 60
    stale = f"Direct-fix: precedent check (git log --since='{days} days ago') first.\n"
    dated = f"On 2026-04-23 the precedent window was {days} days.\n"
    root = _mkroot("moved-fact-citations")
    for rel in (
        ".gzkit/skills",
        ".gzkit/rules",
        ".gzkit/templates",
        ".gzkit/agents",
        ".gzkit/personas",
        "src/gzkit",
        "docs/user",
    ):
        _write(root / rel / "x.md", stale)
    for rel in ("AGENTS.md", "CLAUDE.md", "README.md"):
        _write(root / rel, stale)
    _write(root / "docs" / "user" / "lineage" / "l.md", dated)
    _write(root / ".gzkit" / "skills" / "s" / "proofs" / "p.md", stale)
    _write(root / "docs" / "governance" / "defect-fix-routing.md", stale)
    _write(root / ".gzkit" / "templates" / "t.j2", stale)
    return root


def _build_tidy_verdict_citations() -> Path:
    """Plant a stale tidy-status claim in each root and root file, with four decoys.

    The decoys are the two dated-record trees, a chore proof and the contract stated
    with "only when", all of which must stay silent (GHI #1370).

    Returns:
        The fixture project root.

    """
    # The zero is filled in at run time: this module is source the scope reads.
    zero = 0
    stale = f"Tidy exits {zero} whatever it reports.\n"
    contract = f"gz tidy exits {zero} only when no breach section has a finding.\n"
    root = _mkroot("tidy-verdict-citations")
    for rel in (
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
    ):
        _write(root / rel / "x.md", stale)
    for rel in ("AGENTS.md", "CLAUDE.md", "README.md"):
        _write(root / rel, stale)
    _write(root / "docs" / "rnd" / "r.md", stale)
    _write(root / "docs" / "releases" / "v.md", stale)
    _write(root / ".gzkit" / "chores" / "c" / "proofs" / "p.md", stale)
    _write(root / "docs" / "contract.md", contract)
    return root


def _build_agents_md_numbering_citations() -> Path:
    """Plant a dropped AGENTS.md number in each root and root file, with four decoys.

    The decoys are a templates tree, a chore proof, `src/gzkit/handoff_api.py`
    (skipped by name) and a dated line, all of which must stay silent (GHI #1370).

    Returns:
        The fixture project root.

    """
    # The rule number is filled in at run time: this module is source the scope reads.
    rule = 9
    stale = f"not resolve it unilaterally (Behavior Rule {rule}).\n"
    root = _mkroot("agents-md-numbering-citations")
    for rel in (
        ".gzkit/skills",
        ".gzkit/rules",
        ".gzkit/agents",
        ".gzkit/personas",
        ".gzkit/chores",
        "src/gzkit",
        "docs/user",
    ):
        _write(root / rel / "x.md", stale)
    for rel in ("AGENTS.md", "CLAUDE.md", "README.md", ".gitattributes"):
        _write(root / rel, stale)
    _write(root / ".gzkit" / "skills" / "templates" / "t.md", stale)
    _write(root / ".gzkit" / "chores" / "c" / "proofs" / "p.md", stale)
    _write(root / "src" / "gzkit" / "handoff_api.py", stale)
    _write(
        root / "docs" / "user" / "dated" / "d.md", f"Until 2026-09 it was Behavior Rule {rule}.\n"
    )
    return root


def _build_campaign_credit_citations() -> Path:
    """Plant a campaign credit to AGENTS.md in each root and root file, with four decoys.

    The decoys are a dated plan, a dated audit directory, the rule version history
    and a chore proof, all of which must stay silent (GHI #1370).

    Returns:
        The fixture project root.

    """
    # The campaign's name is joined at run time: this module is source the scope reads.
    first, last = "Magna", "Carta"
    name = f"{first} {last}"
    stale = f"The active campaign is {name} (`AGENTS.md` § Operator Doctrine) here.\n"
    root = _mkroot("campaign-credit-citations")
    for rel in (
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
    ):
        _write(root / rel / "x.md", stale)
    for rel in ("AGENTS.md", "CLAUDE.md", "README.md"):
        _write(root / rel, stale)
    _write(root / "docs" / "governance" / "build-to-1.0-campaign-2026-06-10.md", stale)
    _write(root / "docs" / "governance" / "audit-2026-09-30" / "a.md", stale)
    _write(root / "docs" / "governance" / "rule-version-history.md", stale)
    _write(root / ".gzkit" / "chores" / "c" / "proofs" / "p.md", stale)
    return root


def _build_harness_session_single_source() -> Path:
    """Plant a quoted harness variable in each root of a gzkit-shaped tree, with decoys.

    The tree carries ``src/gzkit/__init__.py`` and both homes, because the scope reads
    only gzkit's own tree. The decoys are the home module, a Markdown file and a
    ``__pycache__`` copy, all of which must stay silent (GHI #1370).

    Returns:
        The fixture project root.

    """
    # The name is assembled at run time: this module is source the scope reads.
    head, tail = "CLAUDE", "SESSION_ID"
    read = f'os.getenv("{head}_{tail}")\n'
    root = _mkroot("harness-session-single-source")
    _write(root / "src" / "gzkit" / "__init__.py", "")
    _write(root / "src" / "gzkit" / "lock_manager.py", read)
    _write(
        root / "src" / "gzkit" / "governance" / "trust_audits" / "harness_session_single_source.py",
        read,
    )
    for rel in ("src/gzkit", "scripts", ".gzkit/skills", ".gzkit/chores", ".claude/hooks"):
        _write(root / rel / "x.py", read)
    _write(root / ".gzkit" / "hooks" / "pre-commit", read)
    _write(root / "src" / "gzkit" / "notes.md", read)
    _write(root / "scripts" / "__pycache__" / "x.py", read)
    return root


def _build_related_skill_citations() -> Path:
    """Plant a Related Skills entry naming a retired skill in each root, with decoys.

    A live skill and a retired one make the catalog. The decoys are a skill whose entry
    names the live skill, and a skill that mentions the retired name outside its
    Related Skills section; both must stay silent (GHI #1370).

    Returns:
        The fixture project root.

    """

    def skill(state: str, tail: str = "") -> str:
        return f"---\nname: x\nlifecycle_state: {state}\n---\n\n# x\n{tail}"

    root = _mkroot("related-skill-citations")
    _write(root / ".gzkit" / "skills" / "gz-check" / "SKILL.md", skill("active"))
    _write(root / ".gzkit" / "skills" / "lint" / "SKILL.md", skill("retired"))
    stale = skill("active", "\n## Related Skills\n\n- `lint`\n")
    _write(root / ".gzkit" / "skills" / "a" / "SKILL.md", stale)
    _write(root / "src" / "gzkit" / "templates" / "skills" / "b" / "SKILL.md", stale)
    live = skill("active", "\n## Related Skills\n\n- `gz-check`\n")
    _write(root / ".gzkit" / "skills" / "c" / "SKILL.md", live)
    outside = skill("active", "\n## Steps\n\n- `lint` was retired\n")
    _write(root / ".gzkit" / "skills" / "d" / "SKILL.md", outside)
    return root


def _build_canon_relative_links() -> Path:
    """Plant a link one level short in each canon root of a gzkit-shaped tree, with decoys.

    The tree carries ``src/gzkit/__init__.py``, because the scope reads only gzkit's own
    tree. The decoys are a link that resolves, a generated ``AGENTS.md`` and a chore
    proof, all of which must stay silent (GHI #1370).

    Returns:
        The fixture project root.

    """
    short = "[guide](../../docs/guide/x.md)\n"
    root = _mkroot("canon-relative-links")
    _write(root / "src" / "gzkit" / "__init__.py", "")
    _write(root / "docs" / "guide" / "x.md", "")
    for rel in (
        ".gzkit/skills",
        ".gzkit/rules",
        ".gzkit/chores",
        ".gzkit/personas",
        ".gzkit/agents",
    ):
        _write(root / rel / "n" / "x.md", short)
    _write(root / ".gzkit" / "skills" / "ok" / "SKILL.md", "[m](../../../docs/guide/x.md)\n")
    _write(root / ".gzkit" / "skills" / "n" / "AGENTS.md", short)
    _write(root / ".gzkit" / "chores" / "c" / "proofs" / "p.md", short)
    return root


def _build_ty_strictness() -> Path:
    """Plant an untracked off rule and an untracked off option, beside a tracked decoy.

    The tree carries ``src/gzkit/__init__.py``, so the inventory binds, and an inventory
    that tracks no rule, leaves ``strict-equality-semantics`` off with no issue and
    tracks ``strict-generic-narrowing`` (the decoy) under GHI #1332.

    Returns:
        The fixture project root.

    """
    root = _mkroot("astral-discipline-ty-strictness")
    _write(root / "src" / "gzkit" / "__init__.py", "")
    _write(root / "pyproject.toml", '[project]\nname = "probe"\n')
    inventory = {
        "_doc": "control fixture",
        "rules": {},
        "options": {
            "strict-equality-semantics": {"strict": True},
            "strict-generic-narrowing": {"strict": True, "issue": 1332},
        },
        "loosening_options": {},
    }
    _write(root / "data" / "ty_strictness.json", json.dumps(inventory))
    return root


def _build_mode_contract_accepted() -> Path:
    """Plant six refused rows in a § Mode Contract table, beside three decoys.

    The tree carries ``src/gzkit/__init__.py``, because the scope reads only gzkit's own
    tree, ``data/dock_trial_order.json`` naming ``RO-0001-dock`` and a ledger opening it
    and ``RO-0002-other``, signing no point. The plants are a hand-typed accepted on a row
    naming no point (P1), an accepted on an unsigned red point (P2), a point outside the
    red-point grammar (P3), a point on an order that is not the dock-trial order (P4), a
    hand-typed accepted on a row written without its outer pipes (P5) and ``not yet`` on a
    signed point (P6); the decoys read ``not yet`` with no point (D1) and with an unsigned
    red point on the dock-trial order (D2), and ``accepted`` on a signed one (D3), and must
    stay silent (RP-12 rulings 275 and 276). The two signatures are accepted inspections
    with no finding, booked as a QAI's import books them, so a scope refusing every
    ``accepted`` fails the control on D3.

    Returns:
        The fixture project root.

    """
    root = _mkroot("mode-contract-accepted")
    _write(root / "src" / "gzkit" / "__init__.py", "")
    page = (
        "# RP-12\n\n## Mode Contract\n\n"
        "| Control | Self-test | Red point | Accepted |\n"
        "|---|---|---|---|\n"
        "| P1 | t | none | accepted: typed by hand |\n"
        "| P2 | t | `RO-0001-dock/red/validator:x` | accepted |\n"
        "| P3 | t | `TAG-0001-t/hang` | not yet |\n"
        "| P4 | t | `RO-0002-other/red/validator:z` | not yet |\n"
        "P5 | t | none | accepted\n"
        "| P6 | t | `RO-0001-dock/red/check:n` | not yet |\n"
        "| D1 | t | none | not yet: on its pair |\n"
        "| D2 | t | `RO-0001-dock/red/check:y` | not yet |\n"
        "| D3 | t | `RO-0001-dock/red/check:s` | accepted: on its pair |\n"
        "\n## Rulings\n"
    )
    _write(root / "docs" / "governance" / "harbor-ro12-contractor-kit.md", page)
    _write(
        root / "data" / "dock_trial_order.json",
        json.dumps({"_doc": "the dock-trial order", "order": "RO-0001-dock"}),
    )
    _write_jsonl(
        root / ".gzkit" / "ledger.jsonl",
        [
            {
                "event": "order_transitioned",
                "id": order,
                "ts": "2030-01-01T00:00:00+00:00",
                "order": order,
                "work_package": "RP-0001-dock-trial",
                "to_state": "opened",
                "evidence": "opened",
                "operator_text": "open it",
            }
            for order in ("RO-0001-dock", "RO-0002-other")
        ],
    )
    ledger = Ledger(root / ".gzkit" / "ledger.jsonl")
    for at, point in enumerate(("RO-0001-dock/red/check:n", "RO-0001-dock/red/check:s")):
        ledger.append(
            acceptance_recorded_event(
                "RO-0001-dock",
                "review",
                _inspection_receipt(at),
                check_tier="inspection",
                dispatch_id=DispatchId(nonce=f"{at:016x}").text,
                point=point,
            )
        )
    return root


def _inspection_receipt(at: int) -> dict[str, object]:
    """Build the ARB step receipt a QAI's accepted inspection with no finding imports.

    Returns:
        The receipt, its review envelope in its stdout.

    """
    review = {
        "schema": REVIEW_SCHEMA,
        "stage": "inspection",
        "input_digest": "inspected",
        "obligation_ids": [],
        "proof_ids": [],
        "findings": [],
        "reviewer_id": "qai-session",
        "verdict": "accepted",
    }
    return {
        "schema": "gzkit.arb.step_receipt.v1",
        "exit_status": 0,
        "run_id": f"arb-step-review-{at:032x}",
        "step": {"command": ["claude", "-p", "inspect"]},
        "stdout_tail": "```json\n" + json.dumps(review) + "\n```",
        "stderr_tail": "",
    }


def _build_size_limit_citations() -> Path:
    """Plant a restated size limit in each root and root file, with decoys that must pass.

    Each plant sits directly under its root (a chore one level down), so the
    entrypoint can name the root each finding came from. The roots are written
    literally, not read from the audit. The plants vary the phrasing, and the
    governance one wraps across lines, so a scope that lost a shape or read line
    by line misses one. The decoys are anchored history, a conditional "then" that
    must still fire, a dated record, a `harbor-` record, a chore proof, a pool ADR
    (not read, by operator ruling on #1367) and the threshold authority (GHI #1367).

    Returns:
        The fixture project root.

    """
    # The numbers are filled in at run time: this module is source the scope reads,
    # and a literal limit here would be a finding against gzkit itself.
    fn, mod = 50, 600
    phrasings = {
        ".gzkit/skills/x.md": f"Keep functions under {fn} lines.\n",
        ".gzkit/rules/x.md": f"No function longer than {fn} lines.\n",
        ".gzkit/personas/x.md": f"Split any module past {mod} lines.\n",
        ".gzkit/agents/x.md": f"Filter to functions >{fn}, modules >{mod}.\n",
        ".gzkit/templates/x.md": f"Max function length: {fn} lines.\n",
        ".gzkit/chores/x/CHORE.md": f"Keep each function to {fn} lines or fewer.\n",
        ".gzkit/corpus/x.jsonl": f'{{"text": "Keep modules below {mod} lines."}}\n',
        "docs/user/x.md": f"A {mod} LOC module is the ceiling.\n",
        "docs/governance/x.md": f"Keep modules under the\n{mod}-line cap.\n",
        "src/gzkit/x.py": f'"""If a module is over {mod} lines then split it."""\n',
        "AGENTS.md": f"The {mod}-line module cap applies.\n",
        "CLAUDE.md": f"Keep files over {mod} lines out.\n",
        "README.md": f"Keep functions ~{fn}, modules ~{mod}.\n",
    }
    root = _mkroot("size-limit-citations")
    for rel, body in phrasings.items():
        _write(root / rel, body)
    decoy = f"Keep functions under {fn} lines.\n"
    _write(root / "src/gzkit/y.py", f'"""Split under the {mod}-line module cap then in force."""\n')
    dated = f"This module was {mod + 1} lines (over {mod} lines at the time).\n"
    _write(root / ".gzkit/rules/y.md", dated)
    _write(root / "docs/governance/x-2026-01-01.md", decoy)
    _write(root / "docs/governance/harbor-x.md", decoy)
    _write(root / ".gzkit/chores/x/proofs/p.md", decoy)
    _write(root / "docs/design/adr/pool/ADR-pool.x.md", decoy)
    _write(root / ".gzkit/rules/complexity-thresholds.md", decoy)
    return root


def _build_wheel_path_literals() -> Path:
    """Plant a wheel-shipped skill doc naming a path rooted in one user's home.

    The pyproject declares its uv_build wheel itself rather than reusing a
    canned one, because the property under control is that the audit reads
    THAT declaration: a witness scoped by a transcribed glob would pass here
    while missing the next tree added to a real wheel (GHI #900).

    The same literal is also planted OUTSIDE the wheel (under ``docs/`` and in
    an excluded chore's ``proofs/``), so the control cannot pass on a scan that
    simply walks every Markdown file it can find.

    Returns:
        Path of the fixture project root whose shipped skill doc names a home-rooted path.

    """
    root = _mkroot("wheel-path-literals")
    _write(
        root / "pyproject.toml",
        "[project]\nname = 'gzkit-qc-nc'\nversion = '0.0.0'\n\n"
        "[build-system]\nbuild-backend = 'uv_build'\n\n"
        "[tool.uv.build-backend]\n"
        "module-name = 'gzkit'\n"
        "module-root = 'src'\n"
        "wheel-exclude = ['gzkit/chores/*/proofs']\n",
    )
    _write(
        root / "src" / "gzkit" / "chores" / "nc-demo" / "proofs" / "LOG.md",
        "Ran from `/Users/someone/Archive`.\n",
    )
    _write(
        root / "src" / "gzkit" / "skills" / "nc-demo" / "SKILL.md",
        "# NC demo\n\nOpen `/Users/someone/Archive/corpus.zip` before deciding.\n",
    )
    _write(root / "docs" / "not-shipped.md", "Open `/Users/someone/Archive/corpus.zip`.\n")
    return root


def _build_validate_default_scopes() -> Path:
    """Build a canonical rule whose version marker disagrees with its block quote.

    Deliberately the `--rule-version-markers` violation shape: that default-tier
    scope was registered but unreachable from `gz check`, so a real marker
    mismatch survived eight days of green commits (GHI #744). The frontmatter is
    well-formed on purpose — an invalid rule would trip the `surfaces` scope
    instead, and the control must fail for the marker reason, not a parse error.

    Returns:
        Path of the fixture project root whose canonical rule's version marker disagrees.

    """
    root = _mkroot("validate-default-scopes")
    _write(
        root / ".gzkit" / "rules" / "drifted.md",
        "---\n"
        "id: drifted\n"
        "description: Negative-control rule whose version marker disagrees.\n"
        "paths:\n"
        '  - "src/**"\n'
        "---\n\n"
        "<!-- rule-version: 1.0.1 -->\n\n"
        "> **Rule version:** `1.0.0` - drifted on purpose.\n\n"
        "# Drifted\n",
    )
    return root


def _build_invariant_coherence() -> Path:
    root = _mkroot("invariant-coherence")
    # A committed rendition that plays back to a non-empty AGENTS.md, with NO
    # committed AGENTS.md on disk: playback != committed (b"") is genuine drift.
    _write(
        root / ".gzkit" / "renditions" / "AGENTS.md" / "root.md",
        "# Rendered AGENTS.md\n\nPlayback body the committed surface does not carry.\n",
    )
    return root


def _brief_size_brief(slug: str, status: str, reqs: int) -> str:
    """Render a brief carrying ``reqs`` acceptance criteria and nothing else of size."""
    criteria = "".join(
        f"- [ ] REQ-0.0.99-01-{n:02d} [BEHAVIOR]: Given a, when b, then c\n"
        for n in range(1, reqs + 1)
    )
    return (
        "---\n"
        f"id: OBPI-0.0.99-01-{slug}\n"
        "parent: ADR-0.0.99-negative-control\n"
        "lane: Lite\n"
        f"status: {status}\n"
        "---\n\n"
        f"# OBPI-0.0.99-01-{slug}\n\n"
        "## Allowed Paths\n\n- `src/gzkit/alpha.py`\n\n"
        "## Requirements (FAIL-CLOSED)\n\n1. REQUIREMENT: one\n\n"
        f"## Acceptance Criteria\n\n{criteria}\n"
        "## Evidence\n\n- none\n"
    )


def _build_brief_size() -> Path:
    """Build a LIVE brief one REQ past the bound — the gate MUST fire (GHI #1196).

    Two decoys carry the property under control: a TERMINAL brief further past
    the bound, and a live brief exactly AT the bound. Both must stay silent, and
    the entrypoint reports no catch when either fires, so the control fails on an
    arm that measures sealed records or refuses the bound itself. The count is
    read from the declared bound, never written here, so the fixture follows a
    re-ruled bound.

    Returns:
        Path of the fixture project root (five levels above the ``obpis`` directory) holding the
        over-bound live brief and its decoys.

    """
    from gzkit.governance.trust_audits.brief_size import load_bounds  # noqa: PLC0415

    bound = load_bounds()["reqs"]
    obpis = _mkroot("brief-size") / "docs" / "design" / "adr" / "pkg" / "obpis"
    _write(obpis / "OBPI-0.0.99-01-over.md", _brief_size_brief("over", "Draft", bound + 1))
    _write(obpis / "OBPI-0.0.99-01-sealed.md", _brief_size_brief("sealed", "Completed", bound + 9))
    _write(obpis / "OBPI-0.0.99-01-at.md", _brief_size_brief("at", "Draft", bound))
    return obpis.parents[4]


def _build_brief_size_grandfathered() -> Path:
    """Build a live brief past the bound and AT its recorded ceiling — the gate MUST admit it.

    The admit half of the gate (GHI #797 precedent). A gate that stopped
    honouring a recorded ceiling would hold every project with a brief already
    over a bound red at cutover. The refuse half is proven by ``brief-size``.

    Returns:
        Path of the fixture project root holding the over-bound brief at its recorded ceiling.

    """
    from gzkit.governance.trust_audits.brief_size import load_bounds  # noqa: PLC0415

    over = load_bounds()["reqs"] + 2
    root = _mkroot("brief-size-grandfathered")
    _write(
        root / "docs" / "design" / "adr" / "pkg" / "obpis" / "OBPI-0.0.99-01-held.md",
        _brief_size_brief("held", "Draft", over),
    )
    _write(
        root / "data" / "brief_size_grandfather.json",
        json.dumps({"ceilings": {"OBPI-0.0.99-01-held": {"reqs": over}}}),
    )
    return root


def _id_seam_root(slug: str, *, fresh: bool) -> Path:
    """Build a tree with one baselined id-grammar site and, when *fresh*, one new site."""
    root = _mkroot(slug)
    _write(root / ".gzkit" / "ledger.jsonl", "")
    _write(
        root / "src" / "gzkit" / "held.py",
        'import re\n\n\ndef held():\n    return re.compile(r"OBPI-\\d+")\n',
    )
    if fresh:
        _write(
            root / "src" / "gzkit" / "fresh.py",
            'import re\n\n\ndef fresh():\n    return re.compile(r"REQ-\\d+")\n',
        )
    baseline = {
        "_doc": "Negative-control fixture (docs/governance/harbor-ro2-identity-seam.md).",
        "sites": [{"file": "src/gzkit/held.py", "symbol": "held", "kind": "OBPI", "sites": 1}],
    }
    _write(root / "data" / "id_seam_baseline.json", json.dumps(baseline))
    return root


def _astral_root(slug: str, *, fresh: bool, ban: bool = True) -> Path:
    """Build a uv project with one baselined violation and, when *fresh*, one new one.

    Its 3.14 floor bans PEP 563's import unless *ban* is false, the deferred-annotations
    control's new violation.

    Returns:
        Path of the fixture uv project root with the baselined violation, plus the new one when
        *fresh*.

    """
    root = _mkroot(slug)
    banned = (
        '\n[tool.ruff.lint.flake8-tidy-imports.banned-api]\n"__future__.annotations".msg = "3.14"\n'
        if ban
        else ""
    )
    _write(
        root / "pyproject.toml",
        '[project]\nname = "nc"\nversion = "0.1.0"\nrequires-python = ">=3.14"\n'
        'dependencies = []\n\n[build-system]\nrequires = ["uv_build>=0.13.1,<0.14"]\n'
        'build-backend = "uv_build"\n' + banned,
    )
    _write(root / ".python-version", "3.14.8\n")
    steps = "      - run: uv sync --frozen\n"
    if fresh:
        steps += "      - uses: actions/setup-python@v6\n"
    _write(
        root / ".github" / "workflows" / "ci.yml",
        'env:\n  UV_MALWARE_CHECK: "1"\njobs:\n  c:\n    steps:\n' + steps,
    )
    held = {
        "rule": "lock-unchecked",
        "file": ".github/workflows/ci.yml",
        "subject": "uv sync",
        "count": 1,
    }
    baseline = {
        "_doc": "Negative-control fixture (docs/governance/harbor-ro9-astral-toolchain.md).",
        "violations": [held],
    }
    _write(root / "data" / "astral_discipline_baseline.json", json.dumps(baseline))
    return root


def _build_astral_discipline() -> Path:
    """Build a new violation beside a baselined one — the gate MUST fire (RO-9).

    Decoy: the baselined unchecked lock, which must stay silent; the entrypoint
    reports no catch when anything but the new setup-python step fires.

    Returns:
        Path of the fixture project root built by ``_astral_root`` with the fresh violation.

    """
    return _astral_root("astral-discipline", fresh=True)


def _build_astral_discipline_baselined() -> Path:
    """Build only the baselined violation — the gate MUST admit it (the admit half, RO-9)."""
    return _astral_root("astral-discipline-baselined", fresh=False)


def _build_astral_discipline_deferred_annotations() -> Path:
    """Build a 3.14 floor whose Ruff config does not ban PEP 563's import — the gate MUST fire.

    Decoy: the baselined unchecked lock, which must stay silent (scorecard row 23b).

    Returns:
        The fixture project's root.

    """
    return _astral_root("astral-discipline-deferred-annotations", fresh=False, ban=False)


def _build_complexity_ceiling() -> Path:
    """Build a shipped function over the declared ceiling — the gate MUST fire (RO-9 tranche 4).

    Decoy: a function exactly AT the ceiling in its own module, among simple ones, which
    must stay silent (a value equal to the ceiling passes); the entrypoint reports no
    catch when anything in the decoy module fires.

    Returns:
        Path of the fixture project root carrying the over-ceiling function and the at-ceiling
        decoy.

    """
    root = _mkroot("complexity-ceiling")
    _write(
        root / "pyproject.toml",
        '[project]\nname = "nc"\nversion = "0.1.0"\n\n[build-system]\n'
        'requires = ["uv_build>=0.13.1,<0.14"]\nbuild-backend = "uv_build"\n\n'
        '[tool.uv.build-backend]\nmodule-name = "nc"\nmodule-root = "src"\n\n'
        "[tool.ruff.lint.mccabe]\nmax-complexity = 3\n",
    )
    branches = "".join(f"    if x == {i}:\n        return {i}\n" for i in range(3))
    _write(root / "src" / "nc" / "__init__.py", "")
    _write(root / "src" / "nc" / "over.py", f"def over(x):\n{branches}    return -1\n")
    simple = "".join(f"def simple_{i}():\n    return {i}\n" for i in range(3))
    at = "".join(f"    if x == {i}:\n        return {i}\n" for i in range(2))
    _write(root / "src" / "nc" / "decoy.py", f"def at_ceiling(x):\n{at}    return -1\n{simple}")
    return root


def _build_id_seam() -> Path:
    """Build a new id-grammar site beside a baselined one — the gate MUST fire (RO-2).

    Decoy: the baselined site, which must stay silent; the entrypoint reports no
    catch when anything but the new site fires, so a gate that refuses the
    baseline itself fails the control.

    Returns:
        Path of the fixture project root built by ``_id_seam_root`` with the fresh site.

    """
    return _id_seam_root("id-seam", fresh=True)


def _build_id_seam_baselined() -> Path:
    """Build only the baselined site — the gate MUST admit it (the admit half, RO-2)."""
    return _id_seam_root("identity-seam-baselined", fresh=False)


def _build_identifier_kinds() -> Path:
    """Build a requirements model whose § 13.2 states TASK at four digits — the gate MUST fire.

    Every other row is written from the identifier module's own table, so the one drift is
    TASK's width and the entrypoint reports a catch only on it (RP-0002).

    Returns:
        Path of the fixture project root.

    """
    root = _mkroot("identifier-kinds")
    rows = []
    for row in kind_table():
        widths = (4,) if row.kind == "TASK" else row.widths
        forms = ", ".join(f"`{form}`" for form in row.forms)
        width_cell = "; ".join(str(width) for width in widths) or "none"
        rows.append(f"| `{row.kind}` | {forms} | {width_cell} | r | w | ruled |")
    _write(
        root / "docs" / "governance" / "ieee" / "requirements-model.md",
        "# Requirements model\n\n#### 13.2 Identifiers\n\n"
        "| Kind | Form | Minimum width | Record | Where it lives | Ruled by |\n"
        "|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n",
    )
    return root


def _build_mx_hardening() -> Path:
    """Build a ledger-open MX session with no marker — the gate MUST fire (GHI #1257).

    Decoy: a second session that opened and closed, past its lease, which must
    stay silent; the entrypoint reports no catch when anything but the dangling
    finding fires, so a gate that counts closed sessions, or grounds a session
    for its age, fails the control.

    Returns:
        Path of the fixture project root whose ledger opens an MX session with no marker.

    """
    from datetime import UTC, datetime, timedelta  # noqa: PLC0415

    root = _mkroot("mx-hardening")
    now = datetime.now(UTC)
    rows = [
        {
            "event": "mx_session_opened",
            "id": "nc-closed",
            "session_id": "nc-closed",
            "ts": (now - timedelta(days=3)).isoformat(),
            "reason": "nc",
            "attestor": "g0",
        },
        {
            "event": "mx_session_closed",
            "id": "nc-closed",
            "session_id": "nc-closed",
            "ts": (now - timedelta(days=2)).isoformat(),
            "attestor": "g0",
        },
        {
            "event": "mx_session_opened",
            "id": "nc-dangling",
            "session_id": "nc-dangling",
            "ts": (now - timedelta(minutes=5)).isoformat(),
            "reason": "nc",
            "attestor": "g0",
        },
    ]
    _write_jsonl(
        root / ".gzkit" / "ledger.jsonl", [{"schema": "gzkit.ledger.v1", **row} for row in rows]
    )
    return root


def _build_catalog() -> Path:
    """Build a catalog whose legend repeats a family code — the gate MUST fire (RO-3).

    The outcome and REQ files are valid and present, so a finding against either
    is a decoy firing, and the entrypoint reports no catch when one does: a gate
    that refused a well-formed file would otherwise pass on the duplicate.

    Returns:
        Path of the fixture project root (two levels above the catalog directory).

    """
    catalog = _mkroot("catalog") / "data" / "catalog"
    family = {"code": "SES", "band": "product", "name": "Session continuity", "scope": "One."}
    for kind, entries in (
        ("families", [family, family]),
        ("capabilities", []),
        ("outcomes", []),
        ("reqs", []),
        ("externals", []),
        ("work_packages", []),
        ("orders", []),
        ("return_to_service", []),
    ):
        _write(catalog / f"{kind}.json", json.dumps({"_doc": "Negative control.", kind: entries}))
    return catalog.parents[1]


def _catalog_project(
    slug: str, outcomes: list[dict[str, object]], reqs: list[dict[str, object]]
) -> Path:
    """Write a catalog project: one family SES, the files, a two-FR PRD and the gate lanes."""
    root = _mkroot(slug)
    family = {"code": "SES", "band": "product", "name": "Session continuity", "scope": "One."}
    for kind, entries in (
        ("families", [family]),
        ("capabilities", _nc_capabilities(outcomes)),
        ("outcomes", outcomes),
        ("reqs", reqs),
        ("externals", []),
        ("work_packages", []),
        ("orders", []),
        ("return_to_service", []),
    ):
        payload = json.dumps({"_doc": "Negative control.", kind: entries})
        _write(root / "data" / "catalog" / f"{kind}.json", payload)
    _write(
        root / "design" / "prd" / "PRD-NC-1.0.0.md",
        "## 6. Functional Requirements\n\n### FR-001: One\n\nOne.\n\n### FR-002: Two\n\nTwo.\n",
    )
    _write(root / ".gzkit" / "manifest.json", json.dumps({"gates": {"heavy": [1, 2, 3, 4, 5]}}))
    ruling: dict[str, object] = {"schema": "gzkit.ledger.v1", "event": "insight_recorded"}
    ruling |= {"id": _NC_RULING_TS}
    rows = [ruling | {"ts": _NC_RULING_TS, "source": "operator"}, *_nc_starts(outcomes, reqs)]
    _write_jsonl(root / ".gzkit" / "ledger.jsonl", rows)
    return root


def _nc_starts(
    outcomes: list[dict[str, object]], reqs: list[dict[str, object]]
) -> list[dict[str, object]]:
    """Book each record's start as stored, so no control's record reads as hand-written."""
    base: dict[str, object] = {"schema": "gzkit.ledger.v1", "ts": _NC_RULING_TS}
    rows = [
        base
        | {"event": "outcome_transitioned", "id": outcome["id"], "outcome": outcome["id"]}
        | {"to_state": "queued", "evidence": "e", "record": outcome, "reqs": []}
        for outcome in outcomes
    ]
    for req in reqs:
        started = {"id": req["id"], "req": req["id"], "record": req}
        if req["specialization"] == "repair":
            rows.append(base | started | {"event": "repair_req_started"})
        else:
            admitted = {"event": "catalog_req_admitted", "outcome": req["member_of"]}
            rows.append(base | started | admitted)
    return rows


#: The operator's ruling each control's outcomes are admitted on, booked in its ledger.
_NC_RULING_TS = "2026-12-18T09:00:00.000000+00:00"
#: An insight pointer the agent booked, which no outcome may name as the operator's word.
_NC_AGENT_TS = "2026-12-18T09:30:00.000000+00:00"


def _nc_capabilities(outcomes: list[dict[str, object]]) -> list[dict[str, object]]:
    """One SES capability record for each capability the outcomes name (W3)."""
    codes = sorted({str(outcome["capability"]) for outcome in outcomes})
    return [
        {"code": code, "family": "SES", "name": code, "scope": "One.", "retired": False}
        for code in codes
    ]


def _nc_outcome(code: str, **fields: object) -> dict[str, object]:
    number = int("".join(ch for ch in code if ch.isdigit()))
    record = OutRecordId(number=number, slug=code.lower().replace(".", "-"))
    base: dict[str, object] = {
        "id": record.text,
        "code": code,
        "capability": code.partition(".")[0],
        "source": {"door": "operator", "record": _NC_RULING_TS},
        "modules": ["src/"],
        "specification": None,
        "statement": "Negative control.",
        "owner": "g0",
        "user_facing": False,
        "governed_by": [],
        "depends_on": [],
        "feature": None,
        "retired": False,
    }
    return base | fields


def _nc_req(req_id: str, member_of: str, **fields: object) -> dict[str, object]:
    base: dict[str, object] = {
        "id": req_id,
        "specialization": "catalog",
        "member_of": member_of,
        "statement": "Negative control.",
        "criteria": [{"state_or_input": "s", "required_outcome": "o", "evidence": "e"}],
        "kind": "SUPPORT",
        "revision": 1,
        "derives_from": ["FR-001"],
        "applies_to": [],
        "significant": False,
        "decided_by": None,
    }
    return base | fields


def _build_catalog_edges() -> Path:
    """Plant one break per edge check — each MUST fire (RO-3 tranche 3).

    SES1.1 depends on an outcome the catalog lacks and is governed by an ADR nothing
    records; REQ-0001-edge is a member of a missing outcome; REQ-0002-edge derives from no
    live FR.
    SES2.1's dependency on SES1.1 and its gate are valid decoys.

    Returns:
        Path of the catalog fixture project root carrying one break per edge check.

    """
    outcomes = [
        _nc_outcome("SES1.1", depends_on=["OUT-0091-ses9-1"], governed_by=["ADR-9.9.9"]),
        _nc_outcome("SES2.1", depends_on=["OUT-0011-ses1-1", "gate:5"]),
    ]
    reqs = [
        _nc_req("REQ-0001-edge", "OUT-0071-ses7-1"),
        _nc_req("REQ-0002-edge", "OUT-0011-ses1-1", derives_from=["FR-099"]),
    ]
    return _catalog_project("catalog-edges", outcomes, reqs)


def _nc_work_package(wp_id: str, issue: int) -> dict[str, object]:
    return {
        "id": wp_id,
        "kind": "repair",
        "outcome": None,
        "issues": [issue],
        "lane": "lite",
        "initial_conditions": "NA",
        "procedure": "Negative control.",
        "test_and_inspection": "NA",
        "system_restoration": "NA",
        "oqe": [],
        "alterations": [],
        "departures": [],
    }


def _build_catalog_work_packages() -> Path:
    """Plant a work package naming a missing outcome and an issue in two packages (RO-5).

    RP-0004-ok is a valid repair package and SES1.1 a held outcome, so a finding naming
    either is a decoy firing.

    Returns:
        The project root.

    """
    root = _catalog_project("catalog-work-packages", [_nc_outcome("SES1.1")], [])
    delivery = {
        **_nc_work_package("WP-0001-nc", 0),
        "kind": "work",
        "outcome": "OUT-0091-ses9-1",
        "issues": [],
        "lane": None,
    }
    packages = [
        delivery,
        _nc_work_package("RP-0002-a", 7),
        _nc_work_package("RP-0003-b", 7),
        _nc_work_package("RP-0004-ok", 8),
    ]
    payload = json.dumps({"_doc": "Negative control.", "work_packages": packages})
    _write(root / "data" / "catalog" / "work_packages.json", payload)
    return root


def _nc_repair_req(
    req_id: str, held_on: str, problem_report: int, **fields: object
) -> dict[str, object]:
    base: dict[str, object] = {
        "id": req_id,
        "specialization": "repair",
        "held_on": held_on,
        "problem_report": problem_report,
        "aligns_to": None,
        "supersedes": None,
        "statement": "Negative control.",
        "criteria": [{"state_or_input": "s", "required_outcome": "o", "evidence": "e"}],
        "kind": "SUPPORT",
        "revision": 1,
    }
    return base | fields


def _build_catalog_repair_reqs() -> Path:
    """Plant each refusal of a repair REQ once (RP-12 O2, rulings 31, 45 and 50).

    A repair REQ on a work package, one naming an issue its package does not carry,
    one aligned to no catalog REQ, one superseding a REQ the store lacks, and one
    superseding a catalog REQ. REQ-0003-r is a repair REQ on its repair package answering an
    issue it carries, so a finding naming it is a decoy firing.

    Returns:
        The project root.

    """
    reqs = [
        _nc_repair_req("REQ-0001-r", "WP-0001-d", 7),
        _nc_repair_req("REQ-0002-r", "RP-0002-r", 99),
        _nc_repair_req("REQ-0003-r", "RP-0002-r", 7),
        _nc_repair_req("REQ-0004-r", "RP-0002-r", 7, aligns_to="REQ-0009-r"),
        _nc_repair_req("REQ-0005-r", "RP-0002-r", 7, supersedes="REQ-0008-r"),
        _nc_repair_req("REQ-0006-r", "RP-0002-r", 7, supersedes="REQ-0010-c"),
        _nc_req("REQ-0010-c", "OUT-0011-ses1-1"),
    ]
    root = _catalog_project("catalog-repair-reqs", [_nc_outcome("SES1.1")], reqs)
    delivery = {**_nc_work_package("WP-0001-d", 0), "kind": "work", "outcome": "OUT-0011-ses1-1"}
    delivery |= {"issues": [], "lane": None}
    packages = [delivery, _nc_work_package("RP-0002-r", 7)]
    payload = json.dumps({"_doc": "Negative control.", "work_packages": packages})
    _write(root / "data" / "catalog" / "work_packages.json", payload)
    return root


def _nc_order(order_id: str, work_package: str, aliases: list[str]) -> dict[str, object]:
    return {
        "id": order_id,
        "work_package": work_package,
        "aliases": aliases,
        "purpose": "Negative control.",
        "procedure": "NA",
    }


def _build_catalog_orders() -> Path:
    """Plant an order in a work package and two orders sharing an alias (RP-12 O2).

    RO-0003-ok sits in a repair package and shares its alias with an order of another
    package, which ruling 49 allows, so a finding naming it is a decoy firing.

    Returns:
        The project root.

    """
    root = _catalog_project("catalog-orders", [_nc_outcome("SES1.1")], [])
    delivery = {**_nc_work_package("WP-0001-d", 0), "kind": "work", "outcome": "OUT-0011-ses1-1"}
    delivery |= {"issues": [], "lane": None}
    packages = [delivery, _nc_work_package("RP-0002-r", 7), _nc_work_package("RP-0003-s", 8)]
    payload = json.dumps({"_doc": "Negative control.", "work_packages": packages})
    _write(root / "data" / "catalog" / "work_packages.json", payload)
    orders = [
        _nc_order("RO-0001-nc", "WP-0001-d", []),
        _nc_order("RO-0002-a", "RP-0002-r", ["O1"]),
        _nc_order("RO-0004-b", "RP-0002-r", ["O1"]),
        _nc_order("RO-0003-ok", "RP-0003-s", ["O1"]),
    ]
    _write(
        root / "data" / "catalog" / "orders.json",
        json.dumps({"_doc": "Negative control.", "orders": orders}),
    )
    return root


def _build_catalog_parentage() -> Path:
    """Plant each parent-field breach beside valid records (W3; RP-11 ruling 7).

    ZZZ1 names a family the legend lacks (QQQ, which its code does not open with either), GAT1
    sits in SES, SES3.1 names a capability with no record (XYZ9, nor its own), and SES1.2 sits
    in SES2 and SES11.1 in SES1, a bare prefix of its code. A record breaking one rule is
    reported once, so the orphan and the homeless outcome must not reappear as misfiled or
    astray. SES1 with SES1.1, SES2 and SES11 are valid, so a finding naming any is a decoy.

    Returns:
        The project root.

    """
    outcomes = [
        _nc_outcome("SES1.1"),
        {**_nc_outcome("SES3.1"), "capability": "XYZ9"},
        {**_nc_outcome("SES1.2"), "capability": "SES2"},
        {**_nc_outcome("SES11.1"), "capability": "SES1"},
    ]
    root = _catalog_project("catalog-parentage", outcomes, [])
    capabilities = [
        {"code": code, "family": family, "name": code, "scope": "One.", "retired": False}
        for code, family in (
            ("SES1", "SES"),
            ("SES2", "SES"),
            ("SES11", "SES"),
            ("ZZZ1", "QQQ"),
            ("GAT1", "SES"),
        )
    ]
    _write(
        root / "data" / "catalog" / "capabilities.json",
        json.dumps({"_doc": "Negative control.", "capabilities": capabilities}),
    )
    return root


def _build_catalog_outcome_identity() -> Path:
    """Plant an outcome id reused, its number reused and a module naming no literal path.

    SES1.4 repeats SES1.1's whole id, SES1.2 reuses its number under another slug, and SES1.3
    declares `s*/x.py`, whose glob first segment names no literal path (§ 13.6; RP-11 ruling
    1). A finding on any other field is a decoy firing.

    Returns:
        The project root.

    """
    outcomes = [
        _nc_outcome("SES1.1"),
        _nc_outcome("SES1.2", id="OUT-0011-reused"),
        _nc_outcome("SES1.3", modules=["src/", "s*/x.py"]),
        _nc_outcome("SES1.4", id="OUT-0011-ses1-1"),
    ]
    return _catalog_project("catalog-outcome-identity", outcomes, [])


def _build_catalog_outcome_sources() -> Path:
    """Plant a source out of its door's form, one held nowhere at each door, and no specification.

    SES1.2 names `yesterday` through the operator door, whose record is a timestamp; SES1.3
    names a deferred finding the ledger never booked, SES1.5 an ADR it never booked, SES1.6 a
    run record's decision the file has no heading for, SES1.7 a feature package, which no
    store holds yet, and SES1.8 an insight pointer the agent booked, not the operator; SES1.4
    names a specification no file backs. SES1.1's ruling is booked, so a finding naming it is
    a decoy.

    Returns:
        The project root.

    """
    outcomes = [
        _nc_outcome("SES1.1"),
        _nc_outcome("SES1.2", source={"door": "operator", "record": "yesterday"}),
        _nc_outcome("SES1.3", source={"door": "deferred_finding", "record": "DSC-0009-unbooked"}),
        _nc_outcome("SES1.4", specification="docs/design/outcomes/OUT-0014-missing.md"),
        _nc_outcome("SES1.5", source={"door": "adr", "record": "ADR-0.9.0-unbooked"}),
        _nc_outcome(
            "SES1.6", source={"door": "rnd_disposition", "record": "docs/rnd/nc-run.md#decision-b"}
        ),
        _nc_outcome("SES1.7", source={"door": "feature_package", "record": "FP-0001-nc"}),
        _nc_outcome("SES1.8", source={"door": "operator", "record": _NC_AGENT_TS}),
    ]
    root = _catalog_project("catalog-outcome-sources", outcomes, [])
    _write(root / "docs" / "rnd" / "nc-run.md", "# NC run\n\n## decision · a\n")
    rows: list[dict[str, object]] = [
        {"schema": "gzkit.ledger.v1", "event": "insight_recorded", "id": ts, "ts": ts, "source": by}
        for ts, by in ((_NC_RULING_TS, "operator"), (_NC_AGENT_TS, "agent"))
    ]
    _write_jsonl(root / ".gzkit" / "ledger.jsonl", [*rows, *_nc_starts(outcomes, [])])
    return root


def _build_catalog_coverage() -> Path:
    """Leave FR-002 with no deriving REQ — the coverage report MUST name it (RO-3)."""
    return _catalog_project(
        "catalog-coverage", [_nc_outcome("SES1.1")], [_nc_req("REQ-0001-cov", "OUT-0011-ses1-1")]
    )


def _build_catalog_bdd() -> Path:
    """Plant each BDD alignment break — each MUST fire (RO-3 tranche 3).

    User-facing SES1.1 names no feature; user-facing SES2.1's feature carries @SES2.1, and its
    BEHAVIOR REQ-0001-bdd has neither a tagged scenario nor an `@covers` test. REQ-0002-bdd
    is a SUPPORT REQ under SES2.1, a decoy that needs neither binding. SES1.1 is `verified`
    and REQ-0001-bdd SATISFIED, so each proof is owed (requirements model decision 10).

    Returns:
        Path of the catalog fixture project root carrying the BDD alignment breaks.

    """
    outcomes = [
        _nc_outcome("SES1.1", user_facing=True),
        _nc_outcome("SES2.1", user_facing=True, feature="features/h2.feature"),
    ]
    reqs = [
        _nc_req("REQ-0001-bdd", "OUT-0021-ses2-1", kind="BEHAVIOR"),
        _nc_req("REQ-0002-bdd", "OUT-0021-ses2-1"),
    ]
    root = _catalog_project("catalog-bdd", outcomes, reqs)
    _write(root / "features" / "h2.feature", "@SES2.1\nFeature: H2\n\n  Scenario: s\n    Given g\n")
    row: dict[str, object] = {"schema": "gzkit.ledger.v1", "ts": _NC_RULING_TS}
    moved = {"event": "outcome_transitioned", "id": "OUT-0011-ses1-1", "evidence": "e"}
    moved |= {"outcome": "OUT-0011-ses1-1", "from_state": "reviewed", "to_state": "verified"}
    proven: dict[str, object] = {"event": "req_proof_recorded", "id": "REQ-0001-bdd"}
    proven |= {"req": "REQ-0001-bdd", "revision": 1, "commit": "0" * 7}
    proven |= {"verdict": "SATISFIED", "evidence": "e"}
    ruling = row | {"event": "insight_recorded", "id": _NC_RULING_TS, "source": "operator"}
    booked = [ruling, *_nc_starts(outcomes, reqs), row | moved, row | proven]
    _write_jsonl(root / ".gzkit" / "ledger.jsonl", booked)
    return root


def _build_catalog_booked_form() -> Path:
    """Plant a stored record out of its last booked form in each way there is (REQ-0024).

    SES1.1's owner and REQ-0001-nc's counter are changed by hand, and REQ-0002-nc has no start on
    the ledger. SES1.2 was edited on the record, so a finding naming it is a decoy firing.

    Returns:
        The project root.

    """
    outcomes = [_nc_outcome("SES1.1"), _nc_outcome("SES1.2")]
    reqs = [_nc_req("REQ-0001-nc", "OUT-0011-ses1-1"), _nc_req("REQ-0002-nc", "OUT-0011-ses1-1")]
    root = _catalog_project("catalog-booked-form", outcomes, [reqs[0]])
    edited: dict[str, object] = {"schema": "gzkit.ledger.v1", "event": "catalog_edited"}
    edited |= {"id": "OUT-0012-ses1-2", "subject": "OUT-0012-ses1-2", "ts": _NC_RULING_TS}
    edited |= {"field": "owner", "before": "g0", "after": "crew", "editor": "e", "approver": "a"}
    with (root / ".gzkit" / "ledger.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(edited) + "\n")
    held: dict[str, list[dict[str, object]]] = {
        "outcomes": [outcomes[0] | {"owner": "by hand"}, outcomes[1] | {"owner": "crew"}],
        "reqs": [reqs[0] | {"revision": 2}, reqs[1]],
    }
    for kind, entries in held.items():
        payload = json.dumps({"_doc": "Negative control.", kind: entries})
        _write(root / "data" / "catalog" / f"{kind}.json", payload)
    return root


def _build_catalog_lock() -> Path:
    """Plant a booked edit of each kind of record its lock refused (REQ-0025).

    An order froze REQ-0001-nc and REQ-0002-nc, a repair REQ, and closed; each is then edited, as
    is the statement of their outcome SES1.1. SES1.2 is withdrawn and its owner then edited.
    SES1.1's owner, and REQ-0003-nc before the freeze that binds it, were edited as the lock
    allows, so a finding naming either edit is a decoy firing.

    Returns:
        The project root.

    """
    outcomes = [_nc_outcome("SES1.1"), _nc_outcome("SES1.2")]
    reqs = [
        _nc_req("REQ-0001-nc", "OUT-0011-ses1-1"),
        _nc_repair_req("REQ-0002-nc", "RP-0001-nc", 7),
        _nc_req("REQ-0003-nc", "OUT-0011-ses1-1"),
    ]
    root = _catalog_project("catalog-lock", outcomes, reqs)
    package = {"_doc": "Negative control.", "work_packages": [_nc_work_package("RP-0001-nc", 7)]}
    _write(root / "data" / "catalog" / "work_packages.json", json.dumps(package))
    order = {"_doc": "Negative control.", "orders": [_nc_order("RO-0001-nc", "RP-0001-nc", [])]}
    _write(root / "data" / "catalog" / "orders.json", json.dumps(order))
    base: dict[str, object] = {"schema": "gzkit.ledger.v1", "ts": _NC_RULING_TS}

    def edited(subject: str, field: str, after: object) -> dict[str, object]:
        row = base | {"event": "catalog_edited", "id": subject, "subject": subject}
        return row | {"field": field, "after": after, "editor": "e", "approver": "a"}

    moved = base | {"event": "order_transitioned", "id": "RO-0001-nc", "order": "RO-0001-nc"}
    moved |= {"work_package": "RP-0001-nc", "evidence": "e"}
    baseline = [{"req": req["id"], "revision": 1} for req in reqs]
    withdrawn = base | {"event": "outcome_transitioned", "id": "OUT-0012-ses1-2"}
    withdrawn |= {"outcome": "OUT-0012-ses1-2", "to_state": "withdrawn", "evidence": "e"}
    rows = [
        edited("REQ-0003-nc", "applies_to", ["linux"]),
        moved | {"to_state": "frozen", "baseline": baseline},
        moved | {"to_state": "closed", "decision": "proceed"},
        edited("REQ-0001-nc", "applies_to", ["linux"]),
        edited("REQ-0002-nc", "aligns_to", "REQ-0001-nc"),
        edited("OUT-0011-ses1-1", "statement", "Moved after the shot."),
        edited("OUT-0011-ses1-1", "owner", "crew"),
        withdrawn,
        edited("OUT-0012-ses1-2", "owner", "crew"),
    ]
    with (root / ".gzkit" / "ledger.jsonl").open("a", encoding="utf-8") as handle:
        handle.write("".join(json.dumps(row) + "\n" for row in rows))
    held: dict[str, list[dict[str, object]]] = {
        "outcomes": [
            outcomes[0] | {"statement": "Moved after the shot.", "owner": "crew"},
            outcomes[1] | {"owner": "crew", "retired": True},
        ],
        "reqs": [
            reqs[0] | {"applies_to": ["linux"]},
            reqs[1] | {"aligns_to": "REQ-0001-nc"},
            reqs[2] | {"applies_to": ["linux"]},
        ],
    }
    for kind, entries in held.items():
        payload = json.dumps({"_doc": "Negative control.", kind: entries})
        _write(root / "data" / "catalog" / f"{kind}.json", payload)
    return root


def _build_catalog_forward_rule() -> Path:
    """Plant one unnamed delivery event after the cutover — it MUST be refused (RO-3 t4).

    Decoys the rule must not count: an unnamed event before the cutover (never
    read), a named event after it, an event naming an OBPI after it (frozen
    legacy, RO-5 tranche 4), and an unlisted type after it.

    Returns:
        Path of the fixture project root carrying the unnamed post-cutover delivery event.

    """
    root = _catalog_project("catalog-forward-rule", [], [])
    registry = {
        "_doc": "Negative control.",
        "cutover": "2026-01-01T00:00:00+00:00",
        "event_types": ["task_started", "acceptance_recorded"],
    }
    _write(root / "data" / "catalog" / "delivery_events.json", json.dumps(registry))
    base = {"schema": "gzkit.ledger.v1", "id": "TASK-0.1.0-01-01-01"}
    _write_jsonl(
        root / ".gzkit" / "ledger.jsonl",
        [
            base | {"event": "task_started", "ts": "2025-12-31T00:00:00+00:00"},
            base | {"event": "task_started", "ts": "2026-01-02T00:00:00+00:00"},
            base
            | {
                "event": "acceptance_recorded",
                "ts": "2026-01-02T00:00:00+00:00",
                "req_id": "REQ-0.1.0-01-01",
            },
            base
            | {
                "event": "task_started",
                "ts": "2026-01-02T00:00:00+00:00",
                "obpi_id": "OBPI-0.1.0-01",
            },
            base | {"event": "insight_recorded", "ts": "2026-01-02T00:00:00+00:00"},
        ],
    )
    return root


def _build_brief_structure() -> Path:
    """Build a LIVE brief with no structured frontmatter — the gate MUST fire (GHI #615).

    Status is `Draft`, so the terminal-status exemption cannot swallow it: this
    fixture fails only if the scope has stopped enforcing `BriefStructure` on the
    live corpus, which is the exact regression the flip exists to prevent.

    Returns:
        Path of the fixture project root carrying the live brief with no structured frontmatter.

    """
    root = _mkroot("brief-structure")
    _write(
        root / "docs" / "design" / "adr" / "pkg" / "obpis" / "OBPI-0.0.99-01-legacy.md",
        "---\n"
        "id: OBPI-0.0.99-01-legacy\n"
        "parent: ADR-0.0.99-negative-control\n"
        "lane: Lite\n"
        "status: Draft\n"
        "---\n\n"
        "# OBPI-0.0.99-01-legacy: No structured frontmatter\n\n"
        "## Allowed Paths\n\n"
        "- `src/gzkit/alpha.py`\n",
    )
    return root


def _build_closeout_proof() -> Path:
    root = _mkroot("closeout-proof")
    _write(
        root / ".gzkit" / "ceremonies" / "ADR-0.0.99.ceremony.json",
        json.dumps(
            {
                "adr_id": "ADR-0.0.99",
                "started_at": "2026-06-16T00:00:00+00:00",
                "updated_at": "2026-06-16T00:00:00+00:00",
                "completed_at": None,
            }
        )
        + "\n",
    )
    _write(
        root
        / "docs"
        / "design"
        / "adr"
        / "foundation"
        / "ADR-0.0.99"
        / "obpis"
        / "OBPI-0.0.99-01-closeout.md",
        "---\nid: OBPI-0.0.99-01-closeout\nparent: ADR-0.0.99\n---\n"
        "# Brief\n\n## Acceptance Criteria\n\n"
        "- [ ] REQ-0.0.99-01-01 [BEHAVIOR]: must have a covering test\n",
    )
    return root


def _build_kind_invariance() -> Path:
    root = _mkroot("kind-invariance")
    _write(
        root
        / "docs"
        / "design"
        / "adr"
        / "foundation"
        / "ADR-0.0.1-missing"
        / "ADR-0.0.1-missing.md",
        "# ADR-0.0.1 Missing\n",
    )
    return root


def _build_persona_witness() -> Path:
    """ADR whose Persona body is unsubstituted `{persona}` template residue.

    The fixture uses the token shape rather than an absent section on purpose:
    absence was always catchable in principle, whereas residue is what actually
    shipped past Gate 5 forty-four times, because `SafeDict.__missing__` renders
    an omitted template variable as its own literal token and no substance test
    recognised braces as scaffolding (GHI #741). A negative control that only
    proved the easy half would leave the real failure mode unwitnessed.

    Returns:
        Path of the fixture project root carrying the ADR with unsubstituted persona residue.

    """
    root = _mkroot("persona-witness")
    _write(
        root
        / "docs"
        / "design"
        / "adr"
        / "pre-release"
        / "ADR-0.1.0-residue"
        / "ADR-0.1.0-residue.md",
        "---\nid: ADR-0.1.0-residue\nkind: feature\nlane: lite\n---\n"
        "# ADR-0.1.0: Residue\n\n## Persona\n\n{persona}\n\n## Intent\n\nX.\n",
    )
    return root


def _build_interview_transcripts() -> Path:
    root = _mkroot("interviews")
    adr_dir = root / "docs" / "design" / "adr" / "foundation" / "ADR-0.0.88-no-transcript"
    _write(
        adr_dir / "ADR-0.0.88-no-transcript.md",
        "---\nid: ADR-0.0.88-no-transcript\nkind: foundation\nlane: Lite\n---\n"
        "# ADR-0.0.88\n\n## Decision\n\nNo embedded transcript here.\n",
    )
    _write(
        adr_dir / "obpis" / "OBPI-0.0.88-01-demo.md",
        "---\nid: OBPI-0.0.88-01-demo\nparent: ADR-0.0.88-no-transcript\n---\n# Brief\n",
    )
    return root


def _build_receipt_shape() -> Path:
    root = _mkroot("receipt-shape")
    _write(
        root
        / "docs"
        / "design"
        / "adr"
        / "foundation"
        / "ADR-0.0.36-attestation"
        / "ADR-0.0.36-attestation.md",
        "---\ndate: 2026-01-01\n---\n# ADR-0.0.36\n",
    )
    _write_jsonl(
        root / ".gzkit" / "ledger.jsonl",
        [
            {
                "event": "obpi_receipt_emitted",
                "id": "receipt-bad",
                "ts": "2026-01-02T00:00:00+00:00",
                "attestor": "agent:auto",
                "evidence": {
                    "attestation_requirement": "optional",
                    "obpi_completion": "completed",
                },
            }
        ],
    )
    return root


def _build_insights_shape() -> Path:
    root = _mkroot("insights-shape")
    _write(root / ".gzkit" / "insights" / "agent-insights.jsonl", "{not-json}\n")
    return root


def _build_instructions_files_budget() -> Path:
    """Trip the scope's surviving fail-closed arm: survival-declaration drift.

    Repointed 2026-08-17. The char-budget arm is advisory under the operator's
    stay-until-1.0 ruling and returns no findings, so the previous fixture (a
    3-char AGENTS.md budget) asserted enforcement that no longer happens — worse
    than no control, because it reports a scope as witnessed while it is blind.
    The scope still fail-closes through ``audit_surface_delivery_witness`` on a
    malformed survival declaration, and that is what this control now mutates.

    Returns:
        Path of the fixture project root carrying the malformed survival declaration.

    """
    root = _mkroot("instr-budget")
    _write(root / "data" / "agents_md_survival_declaration.json", '{"surfaces": "not-a-mapping"}\n')
    return root


def _build_agents_md_map_conformance() -> Path:
    root = _mkroot("agents-md-map")
    _write(root / "src" / "gzkit" / "templates" / "agents.md", "## Worked example\nbad\n")
    return root


def _build_complexity_doctrine_links() -> Path:
    root = _mkroot("complexity-links")
    _write(
        root / ".gzkit" / "rules" / "complexity-doctrine.md",
        "See docs/governance/complexity/distilled-characteristics-missing.md "
        "§ nope (corpus revision 1).\n",
    )
    return root


def _build_req_kind_discipline() -> Path:
    root = _mkroot("req-kind")
    _write(
        root
        / "docs"
        / "design"
        / "adr"
        / "foundation"
        / "ADR-0.0.1-parent"
        / "obpis"
        / "OBPI-0.0.1-01-demo.md",
        "---\nid: OBPI-0.0.1-01-demo\nparent: ADR-0.0.1-parent\n---\n"
        "# Brief\n\n## Allowed Paths\n\n- `src/demo.py`\n\n## Acceptance Criteria\n\n"
        "- [ ] REQ-0.0.1-01-01 [BEHAVIOR]: must be tested\n",
    )
    return root


def _build_tautological_test_audit() -> Path:
    root = _mkroot("tautological")
    _write(
        root / "tests" / "test_bad.py",
        "import unittest\n\nclass TestBad(unittest.TestCase):\n    def test_bad(self):\n"
        "        open('x.txt').read()\n        self.assertTrue(True)\n",
    )
    return root


def _build_git_fixture_isolation() -> Path:
    """Plant one test that spawns ``git`` with the inherited environment (GHI #977).

    The same file also carries a spawn INSIDE the boundary and a non-git spawn
    with no ``env`` at all, so the control fails for the planted reason — an
    unguarded ``git`` argv — and not for any spawn lacking ``env``.

    Returns:
        Path of the fixture project root carrying the test that spawns git with the inherited env.

    """
    root = _mkroot("git-fixture-isolation")
    _write(
        root / "tests" / "test_fixture.py",
        "import subprocess\n\n"
        "def _isolated_git_env():\n    return {}\n\n"
        "def guarded(tmp):\n"
        '    subprocess.run(["git", "init"], cwd=tmp, env=_isolated_git_env())\n\n'
        "def other(tmp):\n"
        '    subprocess.run(["uv", "--version"], cwd=tmp)\n\n'
        "def unguarded(tmp):\n"
        '    subprocess.run(["git", "init"], cwd=tmp)\n',
    )
    return root


def _build_chore_suppression() -> Path:
    """Plant a chore whose criterion forces a passing exit (GHI #999 step 6).

    The chore also carries an honest criterion and a workflow report capture
    ending ``|| true``, so the control fails for the planted reason — the
    exit-forcing flag — and not for any command or ``||`` in the chore.

    Returns:
        Path of the fixture project root carrying the chore whose criterion forces a pass.

    """
    root = _mkroot("chore-suppression")
    chore = root / ".gzkit" / "chores" / "demo"
    _write(root / ".gzkit.json", "{}")
    _write(
        root / ".gzkit" / "chores" / "registry.json",
        json.dumps({"chores": [{"slug": "demo", "path": ".gzkit/chores/demo"}]}),
    )
    _write(
        chore / "CHORE.md",
        "# Demo\n\n## Workflow\n\n### 1. Scan — observe\n\n"
        "```bash\nuvx xenon src/ > proofs/xenon.txt 2>&1 || true\n```\n",
    )
    criteria = [
        {"type": "exitCodeEquals", "command": "uv run ruff check .", "expected": 0},
        {"type": "exitCodeEquals", "command": "uv run ruff check --exit-zero .", "expected": 0},
    ]
    _write(chore / "acceptance.json", json.dumps({"criteria": criteria}))
    return root


def _build_task_envelope_coherence() -> Path:
    root = _mkroot("task-envelope")
    _write_jsonl(
        root / ".gzkit" / "ledger.jsonl",
        [
            {
                "event": "task_started",
                "ts": "2026-06-01T00:00:00+00:00",
                "obpi_id": "OBPI-0.0.1-01",
                "task_id": "TASK-0.0.1-01-01-01",
            },
            # A worklog event under an active TASK with no task_id, which
            # signature (a) must flag. Was `artifact_edited` until GHI #947
            # removed that type from `_TASK_WORKLOG_TYPES` (its producers carry
            # no `task_id` parameter, so gating it could only fail forever);
            # `gate_checked` is still gated and carries one, so this control
            # keeps proving the gate has teeth.
            {
                "event": "gate_checked",
                "ts": "2026-06-01T00:00:01+00:00",
                "obpi_id": "OBPI-0.0.1-01",
            },
        ],
    )
    return root


def _build_lock_exchange_coupling() -> Path:
    root = _mkroot("lock-exchange")
    _write_jsonl(
        root / ".gzkit" / "ledger.jsonl",
        [
            {
                "event": "obpi_receipt_emitted",
                "id": "OBPI-0.0.41-03-cutover",
                "ts": "2026-06-01T00:00:00+00:00",
            },
            {
                "event": "obpi_lock_released",
                "id": "OBPI-0.0.1-01-demo",
                "ts": "2026-06-01T00:00:01+00:00",
                "agent": "agent-a",
            },
        ],
    )
    return root


def _build_handoff_documents() -> Path:
    root = _mkroot("handoff-docs")
    _write(
        root / ".gzkit" / "handoffs" / "bad.md",
        "---\n"
        "mode: CREATE\n"
        "adr_id: ADR-0.0.72\n"
        "branch: main\n"
        "timestamp: '2026-06-16T00:00:00+00:00'\n"
        "agent: agent:test\n"
        "---\n"
        "## Current State Summary\n\n"
        "This malformed post-cutover handoff is missing required sections.\n",
    )
    return root


#: The replay control's tag and the hangar's session; the plant's slug comes from the
#: entrypoint, so the builder and the entrypoint cannot drift apart.
_REPLAY_TAG = "TAG-0001-nc"
_REPLAY_SESSION = "mx-nc"


def _replay_handoff(root: Path, minute: int, turnover: str | None, slug: str = "") -> None:
    """Write a valid hangar handoff at *minute*, its § Shift Turnover naming *turnover*."""
    stamp = f"20300101T00{minute:02d}00Z"
    body = "".join(
        f"## {heading}\n\nThe replay control's handoff at minute {minute}.\n\n"
        for heading in (
            "Current State Summary",
            "Important Context",
            "Decisions Made",
            "Immediate Next Steps",
            "Pending Work / Open Loops",
            "Verification Checklist",
            "Evidence / Artifacts",
        )
    )
    if turnover is not None:
        body += (
            "## Shift Turnover\n\nComposed from the ledger.\n\n"
            f"Tags hung and not cleared:\n{turnover}\n"
        )
    _write(
        root / ".gzkit" / "handoffs" / f"{stamp}-{slug or f'replay-{minute}'}.md",
        "---\nmode: CREATE\nadr_id: null\nbranch: main\n"
        f"timestamp: '2030-01-01T00:{minute:02d}:00Z'\nagent: agent:test\n---\n\n{body}",
    )


def _build_handoff_turnover_replay() -> Path:
    """Build a ledger with a tag hung inside an open hangar, and four handoffs about it.

    The hangar opens at minute 2 and ``TAG-0001-nc`` hangs at minute 4. The plant is a
    hangar handoff at minute 10 whose turnover omits the hung tag (P1); the decoys are a
    handoff at minute 1, before the hangar opened (D1), one at minute 3, in the hangar
    before the tag hung (D2), and one at minute 11 naming the tag (D3), and must stay
    silent (RP-12 rulings 19, 289 and 295). A replay refusing every hangar handoff fails
    the control on D2 and D3; one judging none fails it on P1.

    Returns:
        The fixture project root.

    """
    root = _mkroot("handoff-turnover-replay")
    item = {
        "id": _REPLAY_TAG,
        "tag_id": _REPLAY_TAG,
        "order": "RO-0001-nc",
        "work_package": "RP-0001-nc",
        "tag_class": "Danger",
        "surface_kind": "path",
        "surface": "path:src/nc.py",
        "surface_name": "src/nc.py",
        "position": "off",
        "hazard": "The control's surface is rewritten.",
        "removal_procedure": "Restore it.",
        "source": "order-work",
        "check_level": "C",
        "mx_session_id": _REPLAY_SESSION,
    }
    ledger = Ledger(root / ".gzkit" / "ledger.jsonl")
    ledger.path.parent.mkdir(parents=True, exist_ok=True)
    at = "2030-01-01T00:{:02d}:00+00:00".format
    hung = {**item, "event": "tag_hung", "dispatch_id": "D-00000000000000aa"}
    ledger.append(
        LedgerEvent.model_validate(
            {"event": "mx_session_opened", "id": _REPLAY_SESSION, "ts": at(2)}
            | {"session_id": _REPLAY_SESSION}
        )
    )
    ledger.append(
        ledger_row(TagIssuedEvent.model_validate({**item, "event": "tag_issued", "ts": at(3)}))
    )
    ledger.append(
        ledger_row(
            TagHungEvent.model_validate({**hung, "issued_by_session": _REPLAY_SESSION, "ts": at(4)})
        )
    )
    _replay_handoff(root, 1, None)
    _replay_handoff(root, 3, None)
    _replay_handoff(root, 10, "- none", _REPLAY_PLANT_SLUG)
    _replay_handoff(root, 11, f"- `{_REPLAY_TAG}` hung on src/nc.py")
    return root


def _build_preflight() -> Path:
    """Build a stale pipeline marker in an INITIALIZED project.

    The marker was always planted, but without `.gzkit.json` the command bailed at
    `ensure_initialized` with "gzkit not initialized" — exit 1, same as a real
    finding, so the marker was never inspected (GHI #699).

    Returns:
        Path of the initialized fixture project root carrying the stale pipeline marker.

    """
    root = _mkroot("preflight")
    _write(root / ".gzkit.json", "{}\n")
    _write(root / ".gzkit" / "ledger.jsonl", "")
    marker = {
        "obpi_id": "OBPI-0.0.1-01-demo",
        "updated_at": "2000-01-01T00:00:00+00:00",
    }
    _write(
        root / ".claude" / "plans" / ".pipeline-active-OBPI-0.0.1-01-demo.json",
        json.dumps(marker) + "\n",
    )
    return root


def _build_surface_fidelity() -> Path:
    root = _mkroot("surface-fidelity")
    _write(root / "AGENTS.md", "> See [missing](docs/missing.md#required-section)\n")
    return root


def _build_fidelity_presence() -> Path:
    root = _mkroot("fidelity-presence")
    _write(
        root
        / "docs"
        / "design"
        / "adr"
        / "foundation"
        / "ADR-0.0.1-blockless"
        / "ADR-0.0.1-blockless.md",
        "---\nid: ADR-0.0.1-blockless\nkind: foundation\nlane: Lite\n---\n"
        "# ADR-0.0.1-blockless\n\n## Decision\n\nNo Fidelity Assertions block here.\n",
    )
    return root


def _build_waiver_ratchet() -> Path:
    root = _mkroot("waiver-ratchet")
    # A surface grown past its committed shrink-ratchet baseline: the audit MUST flag it.
    _write(
        root / "data" / "waiver_ratchet_registry.json",
        '{"surfaces":[{"data_file":"data/bad_waivers.json",'
        '"mechanism":"shrink-ratchet","entries_path":"waivers","baseline_count":0}]}',
    )
    _write(root / "data" / "bad_waivers.json", '{"waivers":["grew","past","baseline"]}')
    return root


def _build_config_registry() -> Path:
    root = _mkroot("config-registry")
    # A registry on disk that NO registry declares: neither config_registry.json
    # nor the waiver-ratchet globs claim it, so it is the silent bypass the gate
    # exists to catch. The declared entry is planted valid and self-consistent so
    # the fixture fails for the undeclared-surface reason and not for a phantom
    # or an unverified owner -- failing for the wrong reason would prove nothing
    # about THIS claim.
    _write(
        root / "data" / "config_registry.json",
        '{"registries":{"config_registry.json":{"owner":"m.py","kind":"code","purpose":"self"}}}',
    )
    _write(root / "src" / "m.py", "# reads config_registry.json\n")
    _write(root / "data" / "undeclared_thresholds.json", "{}")
    return root


def _build_exemption_controls() -> Path:
    root = _mkroot("exemption-controls")
    # An EMPTY disclosed-list against a claim that has declared nothing: the
    # audit MUST flag it. Planting the list is what makes the fixture a
    # violation of THIS claim rather than of the audit's unreadable-evidence
    # arm -- a missing file would fail for the wrong reason and prove nothing
    # about the undeclared-claim rule.
    _write(root / "data" / "exemption_control_grandfather.json", '{"accepted_claims":[]}')
    return root


def _build_gate_callers() -> Path:
    root = _mkroot("gate-callers")
    # A chore shipping a gate script that no automatic surface invokes, and an
    # EMPTY accepted-list: the audit MUST flag it. The chore population is used
    # rather than the validate-scope population so the control fails for THIS
    # claim's own reason -- an uncalled gate -- instead of incidentally tripping
    # on the live registry's 75 explicit scopes being absent from a bare fixture.
    _write(root / "data" / "uncalled_gate_grandfather.json", '{"accepted_gates":[]}')
    _write(root / ".gzkit" / "chores" / "orphan-gate" / "check_thing.py", "# gate script\n")
    _write(root / "src" / "gzkit" / "quality.py", "# no caller here\n")
    return root


def _nc_facade_ep(_v: object) -> int:
    """FACADE entrypoint for enforcement-floor NC probe — always returns 0 (does not catch)."""
    return 0


def _nc_probe_fixture() -> None:
    """Inert fixture for the enforcement-floor NC probe."""
    return


def _build_enforcement_floor() -> list[EnforcementClaimRecord]:
    """Build a synthetic registry with one FACADE claim for the enforcement-floor NC.

    The meta-validator must detect the FACADE (facade_count > 0 = PASS for this NC).
    If run_meta_validator is gutted to skip FACADE detection, the entrypoint returns 0 = FACADE.

    Returns:
        A one-element list holding the FACADE ``EnforcementClaimRecord`` ``nc-probe``.

    """
    from gzkit.enforcement import EnforcementClaimRecord  # noqa: PLC0415

    return [
        EnforcementClaimRecord(
            claim_id="nc-probe",
            fixture=_nc_probe_fixture,
            entrypoint=_nc_facade_ep,
            source_fn="_qc_negative_controls._nc_facade_ep",
            source_file=None,
            source_line=None,
        )
    ]


def _build_theater_signature_scan() -> Path:
    """Violation: a content-named validator that reads mtime instead of content.

    Plants the REAL facade shape (the repudiated ``rendition_freshness`` mtime
    tautology), not a degenerate one — so PASS-on-violation means the analyzer
    catches the actual pattern class, not a synthetic stand-in (GHI #657).

    Returns:
        Path of the fixture project root carrying the planted mtime-reading validator.

    """
    root = _mkroot("theater-sig")
    _write(
        root / "src" / "gzkit" / "planted.py",
        "def verify_content_freshness(p):\n    return p.stat().st_mtime\n",
    )
    return root


# ---------------------------------------------------------------------------
# Claim registration table — (claim_id, fixture, production entrypoint)
# ---------------------------------------------------------------------------

# Each tuple registers one enforcement claim through the single @enforces primitive
# (Boundary Invariant #6). "qc-binding" is registered separately in qc_binding.py
# (its entrypoint is the theater-signature detector that lives there).
_QC_NEGATIVE_CONTROL_TABLE: tuple[tuple[Any, ...], ...] = (
    ("lint", _build_lint, _ep._ep_lint),
    ("format", _build_format, _ep._ep_format),
    ("typecheck", _build_typecheck, _ep._ep_typecheck),
    ("module-size", _build_module_size, _ep._ep_module_size),
    ("tautological-debt", _build_tautological_debt, _ep._ep_tautological_debt),
    (
        "tautological-debt-waived",
        _build_tautological_debt_waived,
        _ep._ep_tautological_debt_admits_waived,
    ),
    ("test", _build_test, _ep._ep_test),
    ("behave", _build_behave, _ep._ep_behave),
    ("guard-canary-sweep", _build_guard_canary_sweep, _ep._ep_guard_canary_sweep),
    ("supply-chain-audit", _build_supply_chain_audit, _ep_supply_chain_audit),
    (
        "supply-chain-audit-ignored",
        _build_supply_chain_audit_ignored,
        _ep_supply_chain_audit_admits_ignored,
    ),
    ("docs-build", _build_docs_build, _ep._ep_docs_build),
    (
        "docs-build-validation-floor",
        _build_docs_build_validation_floor,
        _ep._ep_docs_build_validation_floor,
    ),
    ("skill-audit", _build_skill_audit, _ep._ep_skill_audit),
    ("parity-check", _build_parity_check, _ep._ep_parity_check),
    ("readiness-audit", _build_readiness_audit, _ep._ep_readiness_audit),
    ("cli-audit", _build_cli_audit, _ep._ep_cli_audit),
    ("unscoped-rules", _build_unscoped_rules, _ep._ep_unscoped_rules),
    ("adr-status-freshness", _build_adr_status_freshness, _ep._ep_adr_status_freshness),
    (
        "pool-interview-schema",
        _build_pool_interview_schema,
        _ep._ep_pool_interview_schema,
        "forcing_functions",
    ),
    ("advisory-scorecard-coverage", _build_advisory_scorecard, _ep._ep_advisory_scorecard),
    (
        "advisory-scorecard-summary-drift",
        _build_advisory_scorecard_counts,
        _ep._ep_advisory_scorecard,
        "Mechanical says 9, rows show 1",
    ),
    (
        "advisory-scorecard-ruff-reachability",
        _build_advisory_scorecard_ruff_reachability,
        _ep._ep_advisory_scorecard,
        "row 2 is scored **Mechanical** and cites ruff S602",
    ),
    (
        "wheel-path-literals",
        _build_wheel_path_literals,
        _ep._ep_wheel_path_literals,
        "ships an instruction naming",
    ),
    (
        "model-class-only",
        _build_model_class_only,
        _ep_model_class_only,
        "Versioned model ID",
    ),
    (
        "dependency-currency-citations",
        _build_dependency_currency_citations,
        _ep_dependency_currency_citations,
        "states a dependency age as a currency grade",
    ),
    (
        "moved-fact-citations",
        _build_moved_fact_citations,
        _ep_moved_fact_citations,
        "restates a fact the 2026-09-17 AGENTS.md rewrite moved or dropped",
    ),
    (
        "tidy-verdict-citations",
        _build_tidy_verdict_citations,
        _ep_tidy_verdict_citations,
        "says gz tidy's exit status ignores its findings",
    ),
    (
        "agents-md-numbering-citations",
        _build_agents_md_numbering_citations,
        _ep_agents_md_numbering_citations,
        "cites AGENTS.md numbering the 2026-09-17 rewrite dropped",
    ),
    (
        "campaign-credit-citations",
        _build_campaign_credit_citations,
        _ep_campaign_credit_citations,
        "credits AGENTS.md with naming or ruling the campaign",
    ),
    (
        "harness-session-single-source",
        _build_harness_session_single_source,
        _ep_harness_session_single_source,
        "holds a quoted harness identity or session variable",
    ),
    (
        "related-skill-citations",
        _build_related_skill_citations,
        _ep_related_skill_citations,
        "which is not a live skill",
    ),
    (
        "canon-relative-links",
        _build_canon_relative_links,
        _ep_canon_relative_links,
        "which does not resolve from the linking file's directory",
    ),
    (
        "astral-discipline-ty-strictness",
        _build_ty_strictness,
        _ep_ty_strictness,
        "ty-rule-off-untracked",
    ),
    (
        "mode-contract-accepted",
        _build_mode_contract_accepted,
        _ep_mode_contract_accepted,
        "Write the cell the ledger derives",
    ),
    (
        "size-limit-citations",
        _build_size_limit_citations,
        _ep_size_limit_citations,
        "states a function or module size limit",
    ),
    (
        "hexagon-dependencies",
        _build_hexagon_dependencies,
        _ep_hexagon_dependencies,
        _HEXAGON_BREACH,
    ),
    (
        "hexagon-tests",
        _build_hexagon_tests,
        _ep_hexagon_tests,
        "covers tests/test_cli.py::TestCli.test_cli",
    ),
    (
        "doc-code-citations",
        _build_doc_code_citations,
        _ep._ep_doc_code_citations,
        "does not exist",
    ),
    # Admit half: the escape marker and the fenced block, exercised at a tree
    # where every citation is unresolvable (GHI #1083).
    (
        "doc-code-citations-exempted",
        _build_doc_code_citations_exempted,
        _ep._ep_doc_code_citations_admits_exempted,
    ),
    (
        "validate-default-scopes",
        _build_validate_default_scopes,
        _ep._ep_validate_default_scopes,
        "marker=1.0.1 disagrees with block quote=1.0.0",
    ),
    (
        "status-writer-coverage",
        _build_status_writer_coverage,
        _ep._ep_status_writer_coverage,
    ),
    (
        "transcribed-adr-counts",
        _build_transcribed_adr_counts,
        _ep._ep_transcribed_adr_counts,
    ),
    (
        "obpi-lifecycle-coherence",
        _build_obpi_lifecycle_coherence,
        _ep._ep_obpi_lifecycle_coherence,
    ),
    ("adr-taxonomy", _build_adr_taxonomy, _ep._ep_adr_taxonomy),
    ("adversarial-validation", _build_adversarial_validation, _ep._ep_adversarial_validation),
    ("red-parity", _build_red_parity, _ep._ep_red_parity),
    ("producer-field-parity", _build_producer_field_parity, _ep._ep_producer_field_parity),
    ("rendition-freshness", _build_rendition_freshness, _ep._ep_rendition_freshness),
    (
        "rendition-floor-coherence",
        _build_rendition_floor_coherence,
        _ep._ep_rendition_floor_coherence,
    ),
    (
        "rendition-lineage",
        _build_rendition_lineage,
        _ep._ep_rendition_lineage,
        "corpus-owned, but its committed bytes differ",
    ),
    ("invariant-coherence", _build_invariant_coherence, _ep._ep_invariant_coherence),
    ("corpus-retirement-witness", _cr.build_retirement_witness, _ep._ep_corpus_retirement_witness),
    ("brief-structure", _build_brief_structure, _ep._ep_brief_structure),
    ("mx-hardening", _build_mx_hardening, _ep._ep_mx_hardening, "mx-dangling-state"),
    (
        "identity-seam",
        _build_id_seam,
        _ep._ep_id_seam,
        "id-grammar site(s) outside the identity seam",
    ),
    # Admit half: a baselined site, which the shrink-ratchet holds (drydock RO-2).
    ("identity-seam-baselined", _build_id_seam_baselined, _ep._ep_id_seam_admits_baselined),
    (
        "identifier-kinds",
        _build_identifier_kinds,
        _ep._ep_identifier_kinds,  # noqa: SLF001 - the sibling entrypoint module, as every row
        "minimum widths",
    ),
    # A definition of every § 13.1 level and record and every § 13.2 form, each planted in a
    # live page the baseline does not hold (RP-0002, the one-home witness's term half).
    (
        "one-home-terms",
        _oh.build_defined_member,
        _ep._ep_one_home_terms,  # noqa: SLF001 - the sibling entrypoint module, as every row
        "does not hold",
    ),
    # Admit half: a definition the baseline holds, which the shrink-ratchet admits.
    (
        "one-home-terms-baselined",
        _oh.build_baselined_definition,
        _ep._ep_one_home_terms_admits_baselined,  # noqa: SLF001 - the sibling entrypoint module
    ),
    (
        "complexity-ceiling",
        _build_complexity_ceiling,
        _ep._ep_complexity_ceiling,
        "over: cyclomatic 4 > 3",
    ),
    (
        "astral-discipline",
        _build_astral_discipline,
        _ep._ep_astral_discipline,
        "new setup-python violation",
    ),
    # Admit half: a baselined violation, which the shrink-ratchet holds (drydock RO-9).
    (
        "astral-discipline-baselined",
        _build_astral_discipline_baselined,
        _ep._ep_astral_discipline_admits_baselined,
    ),
    # A 3.14 floor's Ruff config must ban PEP 563's import (scorecard row 23b).
    (
        "astral-discipline-deferred-annotations",
        _build_astral_discipline_deferred_annotations,
        _ep_astral_discipline_deferred_annotations,
        "new deferred-annotations-unbanned violation",
    ),
    ("brief-size", _build_brief_size, _ep._ep_brief_size, "OBPI-0.0.99-01-over measures"),
    (
        "requirements-catalog",
        _build_catalog,
        _ep._ep_catalog,
        "Family codes SES appear more than once",
    ),
    (
        "requirements-catalog-edges",
        _build_catalog_edges,
        _ep._ep_catalog_edges,
        "depends_on names nothing it may: SES1.1 -> OUT-0091-ses9-1",
    ),
    (
        "requirements-catalog-coverage",
        _build_catalog_coverage,
        _ep._ep_catalog_coverage,
        "1 of 2 PRD needs have no deriving REQ: FR-002",
    ),
    (
        "requirements-catalog-forward-rule",
        _build_catalog_forward_rule,
        _ep._ep_catalog_forward_rule,
        "1 of 3 delivery events since 2026-01-01T00:00:00+00:00 name no REQ, outcome or "
        "work package and no OBPI or ADR (task_started 1)",
    ),
    (
        "requirements-catalog-work-packages",
        _build_catalog_work_packages,
        _ep_catalog_work_packages,
        (
            "Work package WP-0001-nc (work) names outcome OUT-0091-ses9-1, which the catalog "
            "does not hold"
        ),
    ),
    (
        "requirements-catalog-repair-reqs",
        _build_catalog_repair_reqs,
        _ep_catalog_repair_reqs,
        "Repair REQ REQ-0001-r is held on WP-0001-d, which is a work package",
    ),
    (
        "requirements-catalog-orders",
        _build_catalog_orders,
        _ep_catalog_orders,
        "Order RO-0001-nc sits in work package WP-0001-d",
    ),
    (
        "requirements-catalog-parentage",
        _build_catalog_parentage,
        _ep_catalog_parentage,
        "Outcomes SES3.1 (capability XYZ9) name a capability",
    ),
    (
        "requirements-catalog-outcome-identity",
        _build_catalog_outcome_identity,
        _ep_catalog_outcome_identity,
        "Outcome id numbers OUT-0011 appear more than once",
    ),
    (
        "requirements-catalog-outcome-sources",
        _build_catalog_outcome_sources,
        _ep_catalog_outcome_sources,
        "Outcome SES1.3 names 'DSC-0009-unbooked'",
    ),
    (
        "requirements-catalog-booked-form",
        _build_catalog_booked_form,
        _ep_catalog_booked_form,
        "OUT-0011-ses1-1 differs from its last booked form in owner",
    ),
    (
        "requirements-catalog-lock",
        _build_catalog_lock,
        _ep_catalog_lock,
        "The edit of REQ-0001-nc's applies_to booked at",
    ),
    (
        "requirements-catalog-bdd",
        _build_catalog_bdd,
        _ep._ep_catalog_bdd,
        "BEHAVIOR REQs REQ-0001-bdd of SES2.1 have no @covers test",
    ),
    # Admit half: a recorded ceiling, exercised at a brief past the bound (GHI #1196).
    (
        "brief-size-grandfathered",
        _build_brief_size_grandfathered,
        _ep._ep_brief_size_admits_grandfathered,
    ),
    # Admit half: a finding held in the shrink-only baseline (RP-15 tranche 6).
    (
        "hexagon-dependencies-baselined",
        _build_hexagon_dependencies_baselined,
        _ep_hexagon_dependencies_admits_baselined,
    ),
    # Admit half: findings held in the shrink-only baseline (RP-7).
    (
        "hexagon-tests-baselined",
        _build_hexagon_tests_baselined,
        _ep_hexagon_tests_admits_baselined,
    ),
    (
        "session-green-gate",
        _build_session_green_gate,
        _ep._ep_session_green_gate,
        "No stages: [pre-push] hook running 'gz check' declared",
    ),
    # The delivery arm's own control, proven at every declared hook type (GHI #851,
    # GHI #1007); the claim above plants a declaration defect and never reaches it.
    (
        "session-green-gate-delivery",
        _hk.build_undelivered_hook,
        _ep._ep_session_green_gate_delivery,
        "is not delivered",
    ),
    ("closeout-proof", _build_closeout_proof, _ep._ep_closeout_proof),
    ("kind-invariance", _build_kind_invariance, _ep._ep_kind_invariance),
    ("persona-witness", _build_persona_witness, _ep._ep_persona_witness),
    ("interview-transcripts", _build_interview_transcripts, _ep._ep_interview_transcripts),
    ("receipt-shape", _build_receipt_shape, _ep._ep_receipt_shape),
    (
        "orientation-freshness",
        _build_orientation_freshness,
        _ep._ep_orientation_freshness,
        "SECTION_HEADINGS does not contain `Git remote state`",
    ),
    ("insights-shape", _build_insights_shape, _ep._ep_insights_shape),
    (
        "instructions-files-budget",
        _build_instructions_files_budget,
        _ep._ep_instructions_files_budget,
    ),
    (
        "agents-md-map-conformance",
        _build_agents_md_map_conformance,
        _ep._ep_agents_md_map_conformance,
    ),
    (
        "complexity-doctrine-links",
        _build_complexity_doctrine_links,
        _ep._ep_complexity_doctrine_links,
    ),
    (
        "complexity-thresholds",
        _build_complexity_thresholds,
        _ep._ep_complexity_thresholds,
        "missing per-metric bands for canonical metric(s): cohesion_lcom4",
    ),
    ("req-kind-discipline", _build_req_kind_discipline, _ep._ep_req_kind_discipline),
    ("tautological-test-audit", _build_tautological_test_audit, _ep._ep_tautological_test_audit),
    ("git-fixture-isolation", _build_git_fixture_isolation, _ep._ep_git_fixture_isolation),
    ("chore-suppression", _build_chore_suppression, _ep._ep_chore_suppression),
    ("task-envelope-coherence", _build_task_envelope_coherence, _ep._ep_task_envelope_coherence),
    ("lock-exchange-coupling", _build_lock_exchange_coupling, _ep._ep_lock_exchange_coupling),
    ("handoff-documents", _build_handoff_documents, _ep._ep_handoff_documents),
    (
        "handoff-turnover-replay",
        _build_handoff_turnover_replay,
        _ep_handoff_turnover_replay,
        "is not in its Shift Turnover",
    ),
    ("preflight", _build_preflight, _ep._ep_preflight),
    ("surface-fidelity", _build_surface_fidelity, _ep._ep_surface_fidelity),
    (
        "line-endings",
        _build_line_endings,
        _ep._ep_line_endings,
        "lacks the `* text=auto eol=lf` LF-normalization directive",
    ),
    (
        "authorship-policy",
        _build_authorship_policy,
        _ep._ep_authorship_policy,
        "Commit authorship policy requires the commit author address to end",
    ),
    ("smoke-tier", _build_smoke_tier, _ep._ep_smoke_tier),
    (
        "dispatch-absorption-marker",
        _build_dispatch_absorption_marker,
        _ep._ep_dispatch_absorption_marker,
    ),
    ("fidelity-presence", _build_fidelity_presence, _ep._ep_fidelity_presence),
    ("waiver-ratchet", _build_waiver_ratchet, _ep._ep_waiver_ratchet),
    ("config-registry", _build_config_registry, _ep._ep_config_registry),
    ("gate-callers", _build_gate_callers, _ep._ep_gate_callers),
    ("exemption-controls", _build_exemption_controls, _ep._ep_exemption_controls),
    # Refuse half proven at every undeclared claim; admit half as its own claim (GHI #1007).
    (
        "population-controls",
        _pc.build_undisclosed_claim,
        _ep._ep_population_controls,
        "has not declared whether it ranges over",
    ),
    (
        "population-controls-disclosed",
        _pc.build_fully_disclosed,
        _ep._ep_population_controls_admits_disclosed,
    ),
    # Refuse half proven at every disclosed scope; admit half as its own claim (GHI #1155).
    (
        "gate-enrollment",
        _ge.build_undisclosed_scope,
        _ep._ep_gate_enrollment,
        "is named by no enforcement claim",
    ),
    (
        "gate-enrollment-disclosed",
        _ge.build_fully_disclosed,
        _ep._ep_gate_enrollment_admits_disclosed,
    ),
    # Refuse half plants every present-but-false form of evidence; admit half plants
    # a walkthrough the real producer writes (GHI #996).
    (
        "evaluation-justify-binding",
        _ev.build_present_but_false_evidence,
        _ep._ep_evaluation_justify_binding,
        "; refused: ",
    ),
    (
        "evaluation-justify-binding-qualified",
        _ev.build_qualifying_walkthrough,
        _ep._ep_evaluation_justify_binding_admits_qualified,
    ),
    ("enforcement-floor", _build_enforcement_floor, _ep._ep_enforcement_floor),
    (
        "theater-signature-scan",
        _build_theater_signature_scan,
        _ep._ep_theater_signature_scan,
    ),
    # --- composite-claim decomposition (GHI #699 generator #4) -------------
    # Same production entrypoint as the parent claim; each row plants ONE of the
    # invariants the parent's single fixture never reached, pinned by `expect`.
    (
        "surface-fidelity-bullet-retention",
        _cx.build_bullet_retention,
        _ep._ep_surface_fidelity,
        "Bullet-retention violation: invariant-tier",
    ),
    (
        "surface-fidelity-surface-weight",
        _cx.build_surface_weight,
        _ep._ep_surface_fidelity,
        "Surface weight in red band",
    ),
    (
        "task-envelope-subdivision",
        _cx.build_task_envelope_subdivision,
        _ep._ep_task_envelope_coherence,
        "closed with only seq=01 TASKs",
    ),
    (
        "task-envelope-layer-drift",
        _cx.build_task_envelope_layer_drift,
        _ep._ep_task_envelope_coherence,
        "Signature (c): layer-drift across discovery channels",
    ),
    (
        "task-envelope-obpi-divergence",
        _cx.build_task_envelope_obpi_divergence,
        _ep._ep_task_envelope_coherence,
        "carries divergent obpi_id across lifecycle events",
    ),
    (
        "waiver-ratchet-closed-set-lock",
        _cx.build_waiver_closed_set_lock,
        _ep._ep_waiver_ratchet,
        "entries lack a non-empty 'added_under'",
    ),
    (
        "waiver-ratchet-dated-cutover",
        _cx.build_waiver_dated_cutover,
        _ep._ep_waiver_ratchet,
        "which is in the future (",
    ),
    (
        "waiver-ratchet-silent-bypass",
        _cx.build_waiver_silent_bypass,
        _ep._ep_waiver_ratchet,
        "exists on disk but is not declared in data/waiver_ratchet_registry.json",
    ),
    # handoff-documents composite: the parent fixture plants missing-sections;
    # this sibling plants the present-but-empty invariant validate_sections_populated
    # enforces, pinned so a missing-section failure cannot stand in for it (GHI #698).
    (
        "handoff-documents-populated-sections",
        _cx.build_handoff_populated_sections,
        _ep._ep_handoff_documents_populated,
        "Empty required section",
    ),
)


def _optional_project_local_controls() -> tuple[tuple[Any, ...], ...]:
    """Return the projectLocal ratchet controls, present only where the install has them.

    The ``Validator reachability`` and ``Ledger vocabulary inertness`` steps run
    chore scripts the wheel withholds (GHI #1114); in a project without them the
    step skips, so there is no gate to prove and no claim is made. Where the gzkit
    checkout carries the scripts, both halves of each gate are proven (GHI #1063).

    Returns:
        The four (claim id, fixture, entrypoint) control rows for the two ratchet gates, or an empty
        tuple when the project-local ratchet scripts are not installed.

    """
    from gzkit.quality import project_local_ratchets_installed  # noqa: PLC0415

    if not project_local_ratchets_installed():
        return ()
    return (
        (
            "validator-reachability",
            _build_validator_reachability,
            _ep._ep_validator_reachability,
        ),
        (
            "validator-reachability-disclosed",
            _build_validator_reachability_disclosed,
            _ep._ep_validator_reachability_admits_disclosed,
        ),
        (
            "ledger-vocabulary-inertness",
            _build_ledger_vocabulary_inertness,
            _ep._ep_ledger_vocabulary_inertness,
        ),
        (
            "ledger-vocabulary-inertness-disclosed",
            _build_ledger_vocabulary_inertness_disclosed,
            _ep._ep_ledger_vocabulary_inertness_admits_disclosed,
        ),
    )


_QC_NEGATIVE_CONTROL_TABLE += _optional_project_local_controls()

# The known-claims set the @enforces decorator validates against at decoration time.
# Includes every NC id above + "qc-binding" (registered in qc_binding.py). Defined
# BEFORE the registration loop so the re-entrant _load_known_claims() lookup resolves.
_KNOWN_QC_CLAIM_IDS: frozenset[str] = frozenset(
    {entry[0] for entry in _QC_NEGATIVE_CONTROL_TABLE} | {"qc-binding"}
)


def _register_marker() -> None:
    """Inert carrier for @enforces registration (the fixture/entrypoint are the contract)."""


def register_qc_negative_controls() -> None:
    """Register the qc negative-control claims via the @enforces primitive (idempotent).

    Called at import time and re-callable after ``reset_enforcement_registry()`` so the
    production claims survive test resets. Skips any claim already registered.
    """
    existing = {r.claim_id for r in get_enforcement_registry()}
    for entry in _QC_NEGATIVE_CONTROL_TABLE:
        claim_id, fixture, entrypoint = entry[0], entry[1], entry[2]
        expect = entry[3] if len(entry) > 3 else None
        if claim_id in existing:
            continue
        enforces(
            claim_id,
            fixture,
            entrypoint,
            expect,
            exempts=QC_CLAIM_EXEMPTS.get(claim_id),
            population=QC_CLAIM_POPULATIONS.get(claim_id),
            delegates_to=QC_CLAIM_DELEGATIONS.get(claim_id),
        )(_register_marker)


register_qc_negative_controls()
