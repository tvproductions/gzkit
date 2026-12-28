"""The catalog's edges, coverage report and BDD alignment: RO-3 tranche 3.

`docs/governance/harbor-ro3-requirements-store.md` § Tranches row 3 and § The
witness: `depends_on` resolving and acyclic, `governed_by` resolving through the
RO-2 seam, `member_of` resolving, `derives_from` naming a live PRD FR or § 7
attribute, the coverage report, and BDD alignment. Rulings of 2026-10-22: a § 7
attribute is `NFR-<slug>` derived from its heading; `depends_on` names a gate as
`gate:<n>` and a boundary as `external:<slug>` from a declared roster; a catalog
REQ's BDD binding is its scenario tag and its `@covers` test. The freeze lock
moved to RO-5.
"""

import contextlib
import io
import json
import textwrap
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override
from unittest.mock import patch

from gzkit.advisory import advisory_lines
from gzkit.governance.trust_audits.catalog import audit_catalog
from gzkit.governance.trust_audits.catalog_edges import (
    bdd_findings,
    coverage_gaps,
    decision_findings,
    edge_findings,
    prd_needs,
    undecided_asrs,
)
from gzkit.ledger import Ledger
from gzkit.ledger_events import adr_created_event, obpi_created_event
from gzkit.models.catalog import Catalog, CatalogReq, Criterion, External, Outcome
from gzkit.traceability import CatalogBindings
from tests.governance.test_catalog import seat_starts
from tests.test_order_ledger import _raised

_PRD = textwrap.dedent(
    """
    # PRD

    ## 6. Functional Requirements

    ### FR-001: Project Initialization

    Initialize a project.

    ### FR-004: Brief Creation

    **Retired 2026-10-18** (§ 19). No standalone brief exists.

    ### FR-005a: OBPI Brief Creation

    Create a brief.

    ## 7. Non-Functional Requirements

    ### Performance

    - fast

    ### Explainability

    - traced

    ## 8. Dependencies

    ### Runtime

    - Python
    """
)

_NEEDS = frozenset({"FR-001", "FR-005a", "NFR-performance", "NFR-explainability"})
_GATES = frozenset({1, 2, 3, 4, 5})


def _outcome(code: str, **fields: object) -> Outcome:
    base: dict[str, object] = {
        "id": f"OUT-{int(code[3:].replace('.', '')):04d}-{code.lower().replace('.', '-')}",
        "code": code,
        "capability": code.partition(".")[0],
        "source": {"door": "operator", "record": "2026-12-18T09:00:00.000000+00:00"},
        "modules": ["src/"],
        "specification": None,
        "statement": "The operator can resume a session.",
        "owner": "g0",
        "user_facing": False,
        "governed_by": [],
        "depends_on": [],
        "feature": None,
        "retired": False,
    }
    return Outcome.model_validate(base | fields)


def _capability(code: str) -> dict[str, object]:
    return {"code": code, "family": code[:3], "name": "H", "scope": "S.", "retired": False}


def _req(req_id: str, member_of: str = "OUT-0011-ses1-1", **fields: object) -> CatalogReq:
    base: dict[str, object] = {
        "id": req_id,
        "specialization": "catalog",
        "member_of": member_of,
        "statement": "Effect, because rationale.",
        "criteria": [Criterion(state_or_input="s", required_outcome="o", evidence="e")],
        "kind": "BEHAVIOR",
        "revision": 1,
        "derives_from": ["FR-001"],
        "applies_to": [],
        "significant": False,
        "decided_by": None,
    }
    return CatalogReq.model_validate(base | fields)


def _catalog(
    outcomes: tuple[Outcome, ...] = (),
    reqs: tuple[CatalogReq, ...] = (),
    externals: tuple[External, ...] = (),
) -> Catalog:
    return Catalog(families=(), outcomes=outcomes, reqs=reqs, externals=externals)


def _edges(catalog: Catalog, governed: frozenset[str] = frozenset()) -> list[str | None]:
    errors = edge_findings(catalog, needs=_NEEDS, gates=_GATES, governs=lambda adr: adr in governed)
    return [error.field for error in errors]


def _messages(catalog: Catalog) -> list[str]:
    """Return every edge finding's message, each ADR taken as governed."""
    errors = edge_findings(catalog, needs=_NEEDS, gates=_GATES, governs=lambda _: True)
    return [error.message for error in errors]


class TestPrdNeeds(unittest.TestCase):
    """The live needs are the PRD's unretired FRs and its § 7 attributes."""

    def test_live_frs_and_section_seven_attributes_are_read_from_the_prd(self):
        self.assertEqual(
            prd_needs(_PRD),
            ("FR-001", "FR-005a", "NFR-performance", "NFR-explainability"),
        )

    def test_an_fr_with_no_prose_before_the_next_heading_is_live(self):
        """Only a `**Retired` line retires an FR; an empty body is not one."""
        text = "## 6. FRs\n\n### FR-001: A\n### FR-002: B\n\n## 7. NFRs\n\n### FR-003: C\n"
        self.assertEqual(prd_needs(text), ("FR-001", "FR-002", "FR-003"))

    def test_a_retired_fr_and_a_heading_outside_section_seven_are_not_needs(self):
        needs = prd_needs(_PRD)
        self.assertNotIn("FR-004", needs)
        self.assertNotIn("NFR-runtime", needs)


class TestDependsOn(unittest.TestCase):
    """An outcome's `depends_on` resolves, by declared prefix, and is acyclic."""

    def test_an_outcome_a_gate_and_a_rostered_boundary_resolve(self):
        external = External(slug="github", name="GitHub", scope="Issues and releases.")
        catalog = _catalog(
            (
                _outcome("SES1.1"),
                _outcome("SES2.1", depends_on=["OUT-0011-ses1-1", "gate:5", "external:github"]),
            ),
            externals=(external,),
        )
        self.assertEqual(_edges(catalog), [])

    def test_an_unknown_outcome_gate_or_boundary_fails(self):
        """An outcome is named by its `OUT-` id, so even a held outcome's code resolves nothing."""
        targets = ("OUT-0091-ses9-1", "SES2.1", "gate:6", "gate:x", "external:gitlab", "ADR-0.1.0")
        for target in targets:
            with self.subTest(target=target):
                catalog = _catalog((_outcome("SES1.1", depends_on=[target]), _outcome("SES2.1")))
                self.assertEqual(_edges(catalog), ["depends_on"])

    def test_a_cycle_through_outcomes_fails(self):
        catalog = _catalog(
            (
                _outcome("SES1.1", depends_on=["OUT-0021-ses2-1"]),
                _outcome("SES2.1", depends_on=["OUT-0031-ses3-1"]),
                _outcome("SES3.1", depends_on=["OUT-0011-ses1-1"]),
            )
        )
        messages = _messages(catalog)
        self.assertEqual(len(messages), 1, messages)
        self.assertIn("in a cycle", messages[0])

    def test_a_self_dependency_is_a_cycle(self):
        messages = _messages(_catalog((_outcome("SES1.1", depends_on=["OUT-0011-ses1-1"]),)))
        self.assertEqual(len(messages), 1, messages)
        self.assertIn("in a cycle", messages[0])


class TestGovernedBy(unittest.TestCase):
    """`governed_by` resolves through the RO-2 seam."""

    def test_a_resolving_adr_passes_and_an_unknown_one_fails(self):
        catalog = _catalog((_outcome("SES1.1", governed_by=["ADR-0.1.0"]),))
        self.assertEqual(_edges(catalog, frozenset({"ADR-0.1.0"})), [])
        self.assertEqual(_edges(catalog), ["governed_by"])


class TestMemberOf(unittest.TestCase):
    def test_a_req_in_an_outcome_the_catalog_lacks_fails(self):
        catalog = _catalog(
            (_outcome("SES1.1"),), (_req("REQ-0001-stamp", member_of="OUT-0021-ses2-1"),)
        )
        self.assertEqual(_edges(catalog), ["member_of"])


class TestDerivesFrom(unittest.TestCase):
    def test_a_live_fr_and_a_section_seven_attribute_resolve(self):
        req = _req("REQ-0001-stamp", derives_from=["FR-005a", "NFR-performance"])
        self.assertEqual(_edges(_catalog((_outcome("SES1.1"),), (req,))), [])

    def test_a_retired_or_unknown_need_fails(self):
        for need in ("FR-004", "FR-099", "NFR-runtime"):
            with self.subTest(need=need):
                req = _req("REQ-0001-stamp", derives_from=[need])
                self.assertEqual(_edges(_catalog((_outcome("SES1.1"),), (req,))), ["derives_from"])


class TestCoverageReport(unittest.TestCase):
    """A need no REQ derives from is listed, in the PRD's order."""

    def test_an_empty_catalog_leaves_every_need_uncovered(self):
        needs = prd_needs(_PRD)
        self.assertEqual(coverage_gaps(_catalog(), needs), list(needs))

    def test_a_derived_need_drops_out_of_the_report(self):
        req = _req("REQ-0001-stamp", derives_from=["FR-001", "NFR-performance"])
        gaps = coverage_gaps(_catalog((_outcome("SES1.1"),), (req,)), prd_needs(_PRD))
        self.assertEqual(gaps, ["FR-005a", "NFR-explainability"])


def _bindings(
    *,
    tags: frozenset[str] = frozenset({"SES1.1"}),
    scenarios: frozenset[str] = frozenset({"REQ-0001-stamp"}),
    covered: frozenset[str] = frozenset({"REQ-0001-stamp"}),
) -> CatalogBindings:
    path = "features/resume.feature"
    return CatalogBindings(
        feature_tags={path: tags}, scenario_reqs={path: scenarios}, covered_reqs=covered
    )


class TestBddAlignment(unittest.TestCase):
    """A user-facing outcome's feature carries its code; each BEHAVIOR REQ has both bindings."""

    def _catalog(self, **outcome_fields: object) -> Catalog:
        fields: dict[str, object] = {"user_facing": True, "feature": "features/resume.feature"}
        return _catalog(
            (_outcome("SES1.1", **(fields | outcome_fields)),),
            (_req("REQ-0001-stamp"), _req("REQ-0002-import", kind="SUPPORT")),
        )

    def _fields(self, catalog: Catalog, bindings: CatalogBindings) -> list[str | None]:
        return [error.field for error in bdd_findings(catalog, bindings)]

    def test_an_aligned_outcome_passes(self):
        self.assertEqual(self._fields(self._catalog(), _bindings()), [])

    def test_a_user_facing_outcome_without_a_feature_fails(self):
        self.assertEqual(self._fields(self._catalog(feature=None), _bindings()), ["feature"])

    def test_a_feature_file_that_does_not_exist_or_lacks_the_code_tag_fails(self):
        missing = self._catalog(feature="features/other.feature")
        self.assertEqual(self._fields(missing, _bindings()), ["feature"])
        self.assertEqual(self._fields(self._catalog(), _bindings(tags=frozenset())), ["feature"])

    def test_a_behavior_req_without_its_scenario_tag_or_covers_test_fails(self):
        catalog = self._catalog()
        self.assertEqual(self._fields(catalog, _bindings(scenarios=frozenset())), ["scenario"])
        self.assertEqual(self._fields(catalog, _bindings(covered=frozenset())), ["covers"])

    def test_an_outcome_that_is_not_user_facing_needs_no_feature(self):
        catalog = self._catalog(user_facing=False, feature=None)
        self.assertEqual(self._fields(catalog, _bindings(scenarios=frozenset())), [])


def _decisions(catalog: Catalog, governed: frozenset[str] = frozenset()) -> list[str | None]:
    errors = decision_findings(catalog, governs=lambda adr: adr in governed)
    return [error.field for error in errors]


class TestDecidedBy(unittest.TestCase):
    """A catalog REQ carries its significance and the ADR that decides it (§ Rulings of 2026-12-20).

    Operator, 2026-12-20, "A": `significant` and `decided_by` are required; a significant REQ may
    name no ADR yet (an advisory), a deciding ADR on a REQ not marked significant is refused, and
    a supplied ADR resolves through the identity seam.
    """

    def test_both_fields_are_required(self):
        # given a valid REQ's fields
        fields = _req("REQ-0001-stamp").model_dump(mode="json")
        for missing in ("significant", "decided_by"):
            with self.subTest(missing=missing):
                # when the REQ is read without one of them
                raised = _raised(
                    lambda missing=missing: CatalogReq.model_validate(
                        {k: v for k, v in fields.items() if k != missing}
                    )
                )
                # then it is refused
                self.assertIsInstance(raised, ValueError)

    def test_a_significant_req_names_an_adr_the_seam_resolves(self):
        # given a significant REQ naming ADR-0.1.0 as its decider
        catalog = _catalog(reqs=(_req("REQ-0001-stamp", significant=True, decided_by="ADR-0.1.0"),))
        # when the seam resolves that ADR, and when it does not
        resolved, unresolved = _decisions(catalog, frozenset({"ADR-0.1.0"})), _decisions(catalog)
        # then only the unresolved one is a finding
        self.assertEqual((resolved, unresolved), ([], ["decided_by"]))

    def test_a_deciding_adr_on_a_req_not_marked_significant_is_refused(self):
        # given a REQ not marked significant that names a deciding ADR the seam resolves
        catalog = _catalog(reqs=(_req("REQ-0001-stamp", decided_by="ADR-0.1.0"),))
        # when its decisions are checked
        fields = _decisions(catalog, frozenset({"ADR-0.1.0"}))
        # then the deciding ADR is refused
        self.assertEqual(fields, ["decided_by"])

    def test_a_significant_req_awaiting_its_decision_is_listed_not_refused(self):
        # given a significant REQ with no deciding ADR yet, beside a REQ not marked significant
        # and a significant REQ already decided by an ADR the seam resolves
        awaiting = _req("REQ-0001-stamp", significant=True)
        decided = _req("REQ-0003-decided", significant=True, decided_by="ADR-0.1.0")
        catalog = _catalog(reqs=(awaiting, _req("REQ-0002-plain"), decided))
        # when its decisions are checked and the undecided ones listed
        fields = _decisions(catalog, frozenset({"ADR-0.1.0"}))
        undecided = undecided_asrs(catalog)
        # then nothing is refused and only the significant REQ awaiting its decision is listed
        self.assertEqual((fields, undecided), ([], ("REQ-0001-stamp",)))


class TestAuditOverAProject(unittest.TestCase):
    """`audit_catalog` reads the PRD, the manifest, the ledger, features and tests itself."""

    @override
    def setUp(self) -> None:
        self._tmp = TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "design" / "prd").mkdir(parents=True)
        (self.root / "design" / "prd" / "PRD-TEST-1.0.0.md").write_text(_PRD, encoding="utf-8")
        (self.root / ".gzkit").mkdir()
        manifest = {"gates": {"lite": [1, 2], "heavy": [1, 2, 3, 4, 5]}}
        (self.root / ".gzkit" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        # The fixture outcome's source: the operator's ruling, booked as `gz insights remember
        # --source operator` books it (the contract's § Rulings of 2026-12-18).
        ruling = {"schema": "gzkit.ledger.v1", "event": "insight_recorded", "source": "operator"}
        ruling |= {"id": "2026-12-18T09:00:00.000000+00:00", "ts": "2026-12-18T09:00:01+00:00"}
        (self.root / ".gzkit" / "ledger.jsonl").write_text(json.dumps(ruling) + "\n", "utf-8")
        self.write("families", [{"code": "SES", "band": "product", "name": "H", "scope": "S."}])
        self.write("capabilities", [_capability("SES1")])
        self.write("externals", [])
        self.write("work_packages", [])
        self.write("orders", [])
        self.write("return_to_service", [])
        self.write("outcomes", [_outcome("SES1.1", depends_on=["gate:5"]).model_dump(mode="json")])
        self.write("reqs", [_req("REQ-0001-stamp", kind="SUPPORT").model_dump(mode="json")])

    def write(self, kind: str, entries: list[object]) -> None:
        path = self.root / "data" / "catalog" / f"{kind}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"_doc": "Fixture.", kind: entries}), encoding="utf-8")
        if kind in {"outcomes", "reqs"}:
            seat_starts(self.root)

    def test_a_project_whose_edges_resolve_passes(self):
        self.assertEqual(audit_catalog(self.root), [])

    def test_a_catalog_with_no_user_facing_outcome_reads_no_feature_file(self):
        """Feature bindings are read for user-facing outcomes alone (the BDD scope)."""
        features = self.root / "features"
        features.mkdir()
        (features / "x.feature").write_bytes(b"Feature: \xe9\n")
        found: list[object] = []
        raised = _raised(lambda: found.extend(audit_catalog(self.root)))
        self.assertIsNone(raised, f"the audit read a feature file it does not bind: {raised!r}")
        self.assertEqual(found, [])

    def test_the_audit_reads_the_live_prd_and_the_manifest_gates(self):
        bad = _req("REQ-0001-stamp", kind="SUPPORT", derives_from=["FR-004"]).model_dump(
            mode="json"
        )
        self.write("reqs", [bad])
        self.write("outcomes", [_outcome("SES1.1", depends_on=["gate:9"]).model_dump(mode="json")])
        fields = sorted(str(error.field) for error in audit_catalog(self.root))
        self.assertEqual(fields, ["depends_on", "derives_from"])

    def test_an_adr_the_ledger_does_not_record_fails_governed_by(self):
        outcome = _outcome("SES1.1", governed_by=["ADR-0.1.0"]).model_dump(mode="json")
        self.write("outcomes", [outcome])
        self.assertEqual([e.field for e in audit_catalog(self.root)], ["governed_by"])

    def test_governed_by_resolves_an_adr_the_ledger_records_and_refuses_an_obpi(self):
        from gzkit.ledger import Ledger
        from gzkit.ledger_events import adr_created_event, obpi_created_event

        ledger = Ledger(self.root / ".gzkit" / "ledger.jsonl")
        ledger.append(adr_created_event("ADR-0.1.0-probe", "PRD-TEST-1.0.0", "lite"))
        ledger.append(obpi_created_event("OBPI-0.1.0-01-probe", "ADR-0.1.0-probe"))
        for adr, expected in (("ADR-0.1.0-probe", []), ("OBPI-0.1.0-01-probe", ["governed_by"])):
            with self.subTest(adr=adr):
                outcome = _outcome("SES1.1", governed_by=[adr]).model_dump(mode="json")
                self.write("outcomes", [outcome])
                self.assertEqual([e.field for e in audit_catalog(self.root)], expected)

    def test_decided_by_resolves_an_adr_the_ledger_records_and_refuses_an_obpi(self):
        # given the ledger recording ADR-0.1.0-probe and an OBPI under it
        ledger = Ledger(self.root / ".gzkit" / "ledger.jsonl")
        ledger.append(adr_created_event("ADR-0.1.0-probe", "PRD-TEST-1.0.0", "lite"))
        ledger.append(obpi_created_event("OBPI-0.1.0-01-probe", "ADR-0.1.0-probe"))
        cases = (
            ("ADR-0.1.0-probe", []),
            ("OBPI-0.1.0-01-probe", ["decided_by"]),
            # ADR-shaped but recorded nowhere: only the seam, not the id's spelling, refuses it
            ("ADR-9.9.9-unrecorded", ["decided_by"]),
        )
        for adr, expected in cases:
            with self.subTest(adr=adr):
                req = _req("REQ-0001-stamp", kind="SUPPORT", significant=True, decided_by=adr)
                self.write("reqs", [req.model_dump(mode="json")])
                # when the catalog is audited through the identity seam
                fields = [e.field for e in audit_catalog(self.root)]
                # then only the ADR the seam resolves decides it
                self.assertEqual(fields, expected)

    def test_a_significant_req_with_no_deciding_adr_is_an_advisory(self):
        # output-contract: the ruling (§ Rulings of 2026-12-20) names it an advisory
        # given a significant REQ whose decision is not yet made
        req = _req("REQ-0001-stamp", kind="SUPPORT", significant=True)
        self.write("reqs", [req.model_dump(mode="json")])
        stderr = io.StringIO()
        # when the catalog is audited
        with contextlib.redirect_stderr(stderr):
            findings = audit_catalog(self.root)
        # then nothing is refused and the advisory names the REQ
        lines = [line for line in advisory_lines(stderr.getvalue()) if "catalog-asr" in line]
        self.assertEqual(findings, [])
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("REQ-0001-stamp", lines[0])

    def test_the_coverage_report_lists_only_the_needs_no_req_derives_from(self):
        # output-contract: docs/user/manpages/validate.md, the advisory coverage report
        line = (
            "[advisory] catalog-coverage: 3 of 4 PRD needs have no deriving REQ: FR-005a, "
            "NFR-performance, NFR-explainability"
        )
        for derives_from, expected in ((["FR-001"], [line]), (list(prd_needs(_PRD)), [])):
            with self.subTest(derives_from=derives_from):
                req = _req("REQ-0001-stamp", kind="SUPPORT", derives_from=derives_from)
                self.write("reqs", [req.model_dump(mode="json")])
                stderr = io.StringIO()
                with contextlib.redirect_stderr(stderr):
                    self.assertEqual(audit_catalog(self.root), [])
                self.assertEqual(advisory_lines(stderr.getvalue()), expected)

    def test_depends_on_reads_the_roster_from_the_externals_file(self):
        outcome = _outcome("SES1.1", depends_on=["external:github"]).model_dump(mode="json")
        self.write("outcomes", [outcome])
        self.assertEqual([e.field for e in audit_catalog(self.root)], ["depends_on"])
        self.write("externals", [{"slug": "github", "name": "GitHub", "scope": "Issues."}])
        self.assertEqual(audit_catalog(self.root), [])

    def _user_facing(self, **fields: object) -> None:
        """Write user-facing SES1.1 with one BEHAVIOR REQ, and a feature carrying its code."""
        base: dict[str, object] = {"user_facing": True, "feature": "features/resume.feature"}
        self.write("outcomes", [_outcome("SES1.1", **(base | fields)).model_dump(mode="json")])
        self.write("reqs", [_req("REQ-0001-stamp").model_dump(mode="json")])
        self.feature("")

    def feature(self, tag: str) -> None:
        path = self.root / "features" / "resume.feature"
        path.parent.mkdir(exist_ok=True)
        text = f"@SES1.1\nFeature: Resume\n\n  {tag}\n  Scenario: resumes\n    Given a handoff\n"
        path.write_text(text, encoding="utf-8")

    def book(self, event: str, **fields: object) -> None:
        row = {"schema": "gzkit.ledger.v1", "event": event, "ts": "2026-12-22T09:00:00+00:00"}
        with (self.root / ".gzkit" / "ledger.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row | fields) + "\n")

    def prove(self, verdict: str, *, revision: int = 1) -> None:
        req = "REQ-0001-stamp"
        fields = {"revision": revision, "commit": "0" * 7, "verdict": verdict, "evidence": "e"}
        self.book("req_proof_recorded", id=req, req=req, **fields)

    def move(self, from_state: str, to_state: str) -> None:
        out = "OUT-0011-ses1-1"
        fields = {"from_state": from_state, "to_state": to_state, "evidence": "e"}
        self.book("outcome_transitioned", id=out, outcome=out, **fields)

    def audited(self) -> tuple[list[str | None], list[str]]:
        """Return the audit's finding fields and its BDD advisory lines."""
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            fields = [error.field for error in audit_catalog(self.root)]
        lines = advisory_lines(stderr.getvalue())
        return fields, [line for line in lines if "catalog-bdd" in line]

    def test_an_unproven_req_and_an_unverified_outcome_are_listed_not_refused(self):
        """Decision 10: the proof is owed at SATISFIED and `verified`, never at admission."""
        # given a user-facing outcome with no feature file and an unproven BEHAVIOR REQ
        self._user_facing(feature=None)
        # when the catalog is audited
        fields, advisory = self.audited()
        # then nothing is refused and one advisory names the outcome and the REQ
        self.assertEqual(fields, [])
        self.assertEqual(len(advisory), 1, advisory)
        self.assertIn("SES1.1", advisory[0])
        self.assertIn("REQ-0001-stamp", advisory[0])

    def test_a_satisfied_req_owes_its_scenario_and_its_covers_test(self):
        # given a BEHAVIOR REQ recorded SATISFIED with neither binding
        self._user_facing()
        self.prove("SATISFIED")
        # when each binding is supplied in turn, then the audit refuses only what is missing
        self.assertEqual(self.audited()[0], ["scenario", "covers"])
        self.feature("@REQ-0001-stamp")
        self.assertEqual(self.audited()[0], ["covers"])
        (self.root / "tests").mkdir()
        (self.root / "tests" / "test_resume.py").write_text(
            '@covers("REQ-0001-stamp")\ndef test_resumes():\n    pass\n', encoding="utf-8"
        )
        self.assertEqual(self.audited(), ([], []))

    def test_only_the_newest_verdict_is_satisfied_at_whatever_counter(self):
        """REQ-0024: a raised counter is a clarification, so no reader depends on its value."""
        for label, verdicts in (
            ("a later verdict", [("SATISFIED", 1), ("UNSATISFIED", 1)]),
            ("a later verdict at an earlier counter", [("SATISFIED", 2), ("UNSATISFIED", 1)]),
            ("no proof", [("UNKNOWN", 1)]),
        ):
            with self.subTest(label=label):
                # given a REQ whose newest verdict is not SATISFIED
                self._user_facing()
                for verdict, revision in verdicts:
                    self.prove(verdict, revision=revision)
                # when the catalog is audited, then its bindings are not yet owed
                self.assertEqual(self.audited()[0], [])
        # given its newest verdict SATISFIED at another counter than the store's
        self.prove("SATISFIED", revision=2)
        # when the catalog is audited, then the proof stands and its bindings are owed
        self.assertEqual(self.audited()[0], ["scenario", "covers"])

    def test_a_verified_outcome_owes_its_feature_file_and_every_binding(self):
        # given a verified user-facing outcome whose REQ has no recorded proof
        self._user_facing()
        self.move("reviewed", "verified")
        # when the catalog is audited, then the REQ's bindings are owed
        self.assertEqual(self.audited()[0], ["scenario", "covers"])
        # and with no feature file, the file is owed; blocked from verified, it still is
        self._user_facing(feature=None)
        self.assertEqual(self.audited()[0], ["feature"])
        self.move("verified", "blocked")
        self.assertEqual(self.audited()[0], ["feature"])
        # when it is reopened, then nothing is owed until it is verified again
        self.move("blocked", "designing")
        self.assertEqual(self.audited()[0], [])


class TestNegativeControls(unittest.TestCase):
    """Each check family's control catches every case it plants, for its own reason."""

    _CLAIMS = (
        "requirements-catalog-edges",
        "requirements-catalog-coverage",
        "requirements-catalog-bdd",
    )

    def _builders(self):
        """Return the control builders, writing under a temp dir this test owns."""
        from gzkit.governance.trust_audits import _qc_negative_controls as nc

        tmp = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(nc, "_mkroot", lambda slug: tmp / slug))
        return nc

    def test_each_control_catches_its_fixture(self):
        from gzkit.enforcement import (
            EXEMPTS_NONE,
            _run_single_claim,
            production_enforcement_registry,
        )

        records = {r.claim_id: r for r in production_enforcement_registry()}
        for claim in self._CLAIMS:
            with self.subTest(claim=claim):
                result = _run_single_claim(records[claim])
                self.assertEqual(result.outcome, "PASS", result.message)
                self.assertEqual(records[claim].exempts, EXEMPTS_NONE)
                self.assertIsNotNone(records[claim].population)

    def test_a_control_missing_one_planted_case_reports_no_catch(self):
        """The edges and BDD controls need every case they plant, or nothing is caught."""
        from gzkit.governance.trust_audits import _qc_nc_entrypoints as ep

        nc = self._builders()
        root = nc._build_catalog_edges()
        reqs = root / "data" / "catalog" / "reqs.json"
        payload = json.loads(reqs.read_text(encoding="utf-8"))
        payload["reqs"] = [r for r in payload["reqs"] if r["member_of"] != "OUT-0071-ses7-1"]
        reqs.write_text(json.dumps(payload), encoding="utf-8")
        self.assertEqual(ep._ep_catalog_edges(root), [])

        root = nc._build_catalog_bdd()
        (root / "features" / "h2.feature").write_text(
            "@SES2.1\nFeature: H2\n\n  @REQ-0001-bdd\n  Scenario: s\n    Given g\n",
            encoding="utf-8",
        )
        self.assertEqual(ep._ep_catalog_bdd(root), [])

    def test_the_coverage_control_reports_no_catch_when_a_finding_fires(self):
        from gzkit.governance.trust_audits import _qc_nc_entrypoints as ep

        nc = self._builders()
        root = nc._build_catalog_coverage()
        outcomes = root / "data" / "catalog" / "outcomes.json"
        payload = json.loads(outcomes.read_text(encoding="utf-8"))
        payload["outcomes"][0]["depends_on"] = ["SES9.1"]
        outcomes.write_text(json.dumps(payload), encoding="utf-8")
        self.assertEqual(ep._ep_catalog_coverage(root), [])


if __name__ == "__main__":
    unittest.main()
