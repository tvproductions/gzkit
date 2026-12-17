"""The requirements store, landed empty: RO-3 tranche 1.

`docs/governance/harbor-ro3-requirements-store.md` § Tranches row 1: the three
catalog files with their schemas and models, the family legend seeded, and
`gz validate --catalog` with the structure checks. Done when the files validate,
the scope runs in `gz check`, the legend's eleven families pass and a malformed
entry fails.
"""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override
from unittest.mock import patch

from pydantic import ValidationError as PydanticValidationError

from gzkit.enforcement import _run_single_claim, production_enforcement_registry
from gzkit.governance.trust_audits.catalog import audit_catalog
from gzkit.models.catalog import (
    CATALOG_FILES,
    Capability,
    CatalogReq,
    Family,
    Outcome,
    WorkPackage,
    catalog_json_schemas,
    load_catalog,
)
from gzkit.schemas import load_schema
from tests.test_order_ledger import _raised

if TYPE_CHECKING:
    from gzkit.core.validation_rules import ValidationError

_REPO = Path(__file__).resolve().parents[2]

#: Decision 8.3 of docs/governance/ieee/requirements-model.md, ruled 2026-10-18, its letters
#: recoded to a fixed three (RP-11 ruling 4; the contract's § Rulings of 2026-10-30).
_RULED_BANDS = {
    "product": {"AIR", "SES", "CTL", "MNT", "PKG", "DEC"},
    "common": {"RQW", "GAT", "ATT", "LED", "QUA"},
}


def _family(code: str, band: str = "product") -> dict[str, str]:
    return {"code": code, "band": band, "name": f"family {code}", "scope": "One sentence."}


def _capability(code: str, family: str | None = None, **fields: object) -> dict[str, object]:
    base: dict[str, object] = {
        "code": code,
        "family": family if family is not None else code[:3],
        "name": f"capability {code}",
        "scope": "One sentence.",
        "retired": False,
    }
    return {**base, **fields}


def _outcome(code: str, capability: str | None = None) -> dict[str, object]:
    return {
        "code": code,
        "capability": capability if capability is not None else code.partition(".")[0],
        "statement": "The operator can resume a session.",
        "owner": "g0",
        "user_facing": False,
        "governed_by": [],
        "depends_on": [],
        "feature": None,
        "retired": False,
    }


def _req(req_id: str, member_of: str = "SES1.1") -> dict[str, object]:
    return {
        "id": req_id,
        "specialization": "catalog",
        "member_of": member_of,
        "statement": "Effect, because rationale.",
        "criteria": [
            {
                "state_or_input": "a fresh handoff",
                "required_outcome": "its steps are presented",
                "evidence": "a test id",
            }
        ],
        "kind": "BEHAVIOR",
        "revision": 1,
        "derives_from": ["FR-001"],
        "applies_to": [],
    }


def _wp(wp_id: str, kind: str = "repair", **fields: object) -> dict[str, object]:
    base: dict[str, object] = {
        "id": wp_id,
        "kind": kind,
        "outcome": "SES1.1" if kind == "work" else None,
        "issues": [] if kind == "work" else [1183],
        "lane": None if kind == "work" else "lite",
        "initial_conditions": "NA",
        "procedure": "Task cards one and two.",
        "test_and_inspection": "NA",
        "system_restoration": "NA",
        "oqe": [],
        "alterations": [],
        "departures": [],
    }
    return {**base, **fields}


def _departure(dfs_id: str, duration: str = "temporary", **fields: object) -> dict[str, object]:
    base: dict[str, object] = {
        "id": dfs_id,
        "description": "The closing test cannot run on Windows yet.",
        "form": "waiver",
        "duration": duration,
        "clear_by": "the Windows runner lands" if duration == "temporary" else None,
        "req": None,
    }
    return {**base, **fields}


class _Tree(unittest.TestCase):
    """A temp project with a valid catalog; each test breaks one thing."""

    @override
    def setUp(self) -> None:
        self._tmp = TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "data" / "catalog").mkdir(parents=True)
        self.write("families", [_family("SES"), _family("GAT", "common")])
        self.write("capabilities", [_capability("SES1")])
        self.write("outcomes", [_outcome("SES1.1")])
        self.write("reqs", [_req("REQ-0001-stamp")])
        self.write("externals", [])
        self.write("work_packages", [])
        self.write("orders", [])
        self.write("return_to_service", [])
        # The REQ derives from FR-001, which tranche 3's derives_from check reads
        # from the live PRD under the configured PRD directory.
        prd = self.root / "design" / "prd" / "PRD-FIXTURE-1.0.0.md"
        prd.parent.mkdir(parents=True)
        prd.write_text("## 6. Requirements\n\n### FR-001: Init\n\nInit.\n", encoding="utf-8")

    def write(self, kind: str, entries: list[object]) -> None:
        payload = {"_doc": "Fixture catalog.", kind: entries}
        self.write_raw(kind, json.dumps(payload))

    def write_raw(self, kind: str, text: str) -> None:
        (self.root / "data" / "catalog" / f"{kind}.json").write_text(text, encoding="utf-8")

    def audit(self) -> list[ValidationError]:
        """Run the audit; a crash in place of its findings fails by assertion (RP-12 ruling 100)."""
        found: list[ValidationError] = []
        raised = _raised(lambda: found.extend(audit_catalog(self.root)))
        self.assertIsNone(raised, f"the audit crashed instead of reporting: {raised!r}")
        return found

    def fields(self) -> list[str | None]:
        return [error.field for error in self.audit()]


class TestModels(unittest.TestCase):
    """Each entry is a frozen model that refuses a shape the spec does not allow."""

    def test_a_family_code_is_three_capital_letters(self):
        """RP-11 ruling 4: family codes are a fixed three letters."""
        # given
        refused = ("H", "SE", "SESS", "ses", "S1S", "")
        # when
        family = Family.model_validate(_family("SES"))
        # then
        self.assertEqual(family.code, "SES")
        for code in refused:
            with self.subTest(code=code), self.assertRaises(PydanticValidationError):
                Family.model_validate(_family(code))

    def test_a_family_band_is_product_or_common(self):
        with self.assertRaises(PydanticValidationError):
            Family.model_validate(_family("SES", "other"))

    def test_an_outcome_code_is_a_family_code_a_capability_and_one_dotted_part(self):
        """RP-11 rulings 3 and 4: exactly three catalog levels, `SES1.4`."""
        # given
        admitted = ("SES1.4", "AIR12.3", "QUA1.10")
        refused = (
            "SES1", "SES1.4.2", "H1.4", "SESS1.4", "SES", "ses1.4",
            "SES01.4", "SES1.04", "SES1.", "SES.4", "SES1.0", "SES0.1",
        )  # fmt: skip
        # when
        codes = [Outcome.model_validate(_outcome(code)).code for code in admitted]
        # then
        self.assertEqual(codes, list(admitted))
        for code in refused:
            with self.subTest(code=code), self.assertRaises(PydanticValidationError):
                Outcome.model_validate(_outcome(code))

    def test_a_capability_code_is_a_family_code_and_a_number(self):
        """Requirements model § 13.2: a capability is its family and a number, `SES1`."""
        # given
        admitted = ("SES1", "AIR12", "QUA10")
        refused = ("SES", "SES1.4", "SES0", "SES01", "ses1", "SESS1", "S1", "")
        # when
        codes = [Capability.model_validate(_capability(code, "SES")).code for code in admitted]
        # then
        self.assertEqual(codes, list(admitted))
        for code in refused:
            with self.subTest(code=code), self.assertRaises(PydanticValidationError):
                Capability.model_validate(_capability(code, "SES"))

    def test_a_capability_names_its_family_in_a_field_and_carries_no_work(self):
        """W3: the parent is a field; § Rulings of 2026-10-29: a capability carries no work."""
        # given
        record = _capability("SES1")
        # when
        capability = Capability.model_validate(record)
        # then
        self.assertEqual((capability.family, capability.retired), ("SES", False))
        for field in ("family", "name", "scope", "retired"):
            with self.subTest(missing=field), self.assertRaises(PydanticValidationError):
                Capability.model_validate({k: v for k, v in record.items() if k != field})
        for field, value in (("family", "SE"), ("name", ""), ("scope", "")):
            with self.subTest(bad=field), self.assertRaises(PydanticValidationError):
                Capability.model_validate({**record, field: value})
        with self.assertRaises(PydanticValidationError):
            Capability.model_validate({**record, "outcomes": ["SES1.1"]})

    def test_an_outcome_names_its_capability_in_a_field(self):
        """W3: the outcome carries `capability`, a capability code."""
        # given
        record = _outcome("SES1.1")
        # when
        outcome = Outcome.model_validate(record)
        # then
        self.assertEqual(outcome.capability, "SES1")
        with self.assertRaises(PydanticValidationError):
            Outcome.model_validate({k: v for k, v in record.items() if k != "capability"})
        for value in ("SES", "SES1.1", "ses1"):
            with self.subTest(capability=value), self.assertRaises(PydanticValidationError):
                Outcome.model_validate({**record, "capability": value})

    def test_a_req_id_is_the_area_free_sequential_grammar(self):
        req_id = "REQ-0012-import-name"
        self.assertEqual(CatalogReq.model_validate(_req(req_id)).id, req_id)
        for req_id in (
            "REQ-12",
            "REQ-0012",
            "REQ-12-import",
            "REQ-0012-1import",
            "REQ-0.35.0-01-01",
            "REQ-H1-1",
            "req-0012-import",
        ):
            with self.subTest(req_id=req_id), self.assertRaises(PydanticValidationError):
                CatalogReq.model_validate(_req(req_id))

    def test_a_req_carries_one_kind_of_three(self):
        with self.assertRaises(PydanticValidationError):
            CatalogReq.model_validate({**_req("REQ-0001-stamp"), "kind": "PROSE"})

    def test_a_req_has_at_least_one_criterion_and_a_positive_revision(self):
        with self.assertRaises(PydanticValidationError):
            CatalogReq.model_validate({**_req("REQ-0001-stamp"), "criteria": []})
        with self.assertRaises(PydanticValidationError):
            CatalogReq.model_validate({**_req("REQ-0001-stamp"), "revision": 0})

    def test_a_req_carries_no_proof_and_an_outcome_no_lifecycle_state(self):
        """Proof and delivery status live only in the ledger (decisions 3 and 4)."""
        with self.assertRaises(PydanticValidationError):
            CatalogReq.model_validate({**_req("REQ-0001-stamp"), "verdict": "SATISFIED"})
        with self.assertRaises(PydanticValidationError):
            Outcome.model_validate({**_outcome("SES1.1"), "state": "validated"})

    def test_entries_are_frozen(self):
        family = Family.model_validate(_family("SES"))
        with self.assertRaises(PydanticValidationError):
            family.code = "GAT"  # ty: ignore[invalid-assignment]


class TestSchemas(unittest.TestCase):
    """The committed schemas are the models' projection, so neither drifts alone."""

    def test_each_committed_schema_equals_its_model(self):
        for kind, schema in catalog_json_schemas().items():
            with self.subTest(kind=kind):
                self.assertEqual(load_schema(f"catalog_{kind}"), schema)

    def test_each_kind_is_one_file(self):
        self.assertEqual(set(catalog_json_schemas()), set(CATALOG_FILES))


class TestStructure(_Tree):
    """`audit_catalog`'s tranche-1 structure checks; the edges are tranche 3's tests."""

    def test_a_valid_catalog_passes(self):
        self.assertEqual(audit_catalog(self.root), [])

    def test_the_catalog_loads_as_models(self):
        catalog = load_catalog(self.root)
        self.assertEqual([f.code for f in catalog.families], ["SES", "GAT"])
        self.assertEqual([o.code for o in catalog.outcomes], ["SES1.1"])
        self.assertEqual([r.id for r in catalog.reqs], ["REQ-0001-stamp"])

    def test_a_missing_file_is_a_finding(self):
        (self.root / "data" / "catalog" / "reqs.json").unlink()
        self.assertEqual(self.fields(), ["reqs"])

    def test_malformed_json_is_a_finding(self):
        self.write_raw("outcomes", "{nope")
        self.assertEqual(self.fields(), ["outcomes"])

    def test_a_malformed_entry_fails_against_the_schema(self):
        self.write("families", [_family("SES", "other")])
        errors = audit_catalog(self.root)
        self.assertEqual([e.field for e in errors], ["families"])
        self.assertIn("band", errors[0].message)

    def test_a_finding_names_the_file_the_ruling_and_the_recovery(self):
        """Three-part recovery prose (.gzkit/rules/guardrail-feedback-prose.md)."""
        self.write("families", [_family("SES", "other")])
        (error,) = audit_catalog(self.root)
        self.assertEqual(error.artifact, "data/catalog/families.json")
        self.assertIn("harbor-ro3-requirements-store.md", error.message)
        self.assertIn("uv run gz validate --catalog", error.message)

    def test_a_file_without_its_doc_header_fails(self):
        self.write_raw("reqs", json.dumps({"reqs": []}))
        self.assertEqual(self.fields(), ["reqs"])

    def test_a_duplicate_family_code_fails(self):
        self.write("families", [_family("SES"), _family("SES", "common")])
        self.assertEqual(self.fields(), ["families"])

    def test_a_duplicate_outcome_code_fails(self):
        self.write("outcomes", [_outcome("SES1.1"), _outcome("SES1.1")])
        self.assertEqual(self.fields(), ["outcomes"])

    def test_a_duplicate_req_id_fails(self):
        self.write("reqs", [_req("REQ-0001-stamp"), _req("REQ-0001-stamp")])
        self.assertEqual(self.fields(), ["reqs"])

    def test_a_duplicate_capability_code_fails_a_retired_one_included(self):
        """A retired capability keeps its record, so its code is never minted again."""
        # given
        self.write("capabilities", [_capability("SES1"), _capability("SES1", retired=True)])
        # when
        fields = self.fields()
        # then
        self.assertEqual(fields, ["capabilities"])

    def test_a_capability_in_a_family_the_legend_lacks_fails(self):
        """W3: the family field is held to a family record."""
        # given
        self.write("capabilities", [_capability("SES1"), _capability("ZZZ1")])
        # when
        errors = self.audit()
        # then
        self.assertEqual([e.field for e in errors], ["capabilities"])
        self.assertIn("ZZZ1", errors[0].message)

    def test_a_capability_whose_code_is_not_its_familys_fails(self):
        """W3: the code is held to its parent, so `GAT1` cannot sit in `SES`."""
        # given
        self.write("capabilities", [_capability("SES1"), _capability("GAT1", "SES")])
        # when
        errors = self.audit()
        # then
        self.assertEqual([e.field for e in errors], ["capabilities"])
        self.assertIn("GAT1", errors[0].message)

    def test_an_outcome_under_a_capability_with_no_record_fails(self):
        """RP-11 ruling 7: an outcome under a capability that has no record is refused."""
        # given
        self.write("outcomes", [_outcome("SES1.1"), _outcome("SES2.1")])
        # when
        errors = self.audit()
        # then
        self.assertEqual([e.field for e in errors], ["outcomes"])
        self.assertIn("SES2.1", errors[0].message)
        self.assertIn("SES2", errors[0].message.replace("SES2.1", ""))

    def test_an_outcome_whose_code_is_not_its_capabilitys_fails(self):
        """W3: the code is held to its parent, so `SES1.1` cannot sit in `SES2`, nor
        `SES11.1` in `SES1`: the capability's code is the whole part before the dot."""
        # given
        self.write("capabilities", [_capability("SES1"), _capability("SES2"), _capability("SES11")])
        self.write("outcomes", [_outcome("SES1.1", "SES2"), _outcome("SES11.1", "SES1")])
        # when
        errors = self.audit()
        # then
        self.assertEqual([e.field for e in errors], ["outcomes"])
        self.assertIn("SES1.1, SES11.1", errors[0].message)

    def test_the_family_is_read_through_the_records_never_the_spelling(self):
        """W3 and decision 2: a code's spelling proves nothing. An outcome whose code opens
        with a legend family is still refused when its capability has no record."""
        # given
        self.write("capabilities", [])
        # when
        fields = self.fields()
        # then
        self.assertEqual(fields, ["outcomes"])

    def test_a_retired_outcome_still_holds_its_code(self):
        """A retired code stays in the file so it is never reused."""
        self.write("outcomes", [_outcome("SES1.1"), {**_outcome("SES1.1"), "retired": True}])
        self.assertEqual(self.fields(), ["outcomes"])


class TestWorkPackages(_Tree):
    """RO-5 tranche 1: the work-package store's structure (rulings 1, 2, 4 and 6, amendment 4)."""

    def test_a_repair_and_a_delivery_package_pass(self):
        self.write(
            "work_packages",
            [_wp("RP-0001-astral"), _wp("WP-0002-resume", "work")],
        )
        self.assertEqual(audit_catalog(self.root), [])
        catalog = load_catalog(self.root)
        self.assertEqual([wp.kind for wp in catalog.work_packages], ["repair", "work"])

    def test_the_id_is_one_series_never_the_kinds_spelling(self):
        for wp_id in ("RO-9", "WP-1-x", "WP-01", "WP-01-Astral", "wp-01-astral"):
            with self.subTest(wp_id=wp_id), self.assertRaises(PydanticValidationError):
                WorkPackage.model_validate(_wp(wp_id))

    def test_a_package_carries_no_lifecycle_state(self):
        """State lives only in the ledger (RO-5 ruling 5)."""
        with self.assertRaises(PydanticValidationError):
            WorkPackage.model_validate({**_wp("RP-0001-x"), "state": "frozen"})

    def test_an_id_or_its_number_is_never_reused(self):
        for second in ("RP-0001-astral", "RP-0001-other"):
            with self.subTest(second=second):
                self.write("work_packages", [_wp("RP-0001-astral"), _wp(second, issues=[7])])
                self.assertEqual(self.fields(), ["work_packages"])

    def test_a_delivery_package_names_its_outcome_and_holds_no_lane_or_issue(self):
        for fields in ({"outcome": None}, {"lane": "heavy"}, {"issues": [12]}):
            with self.subTest(fields=fields):
                self.write("work_packages", [_wp("WP-0001-x", "work", **fields)])
                self.assertEqual(self.fields(), ["work_packages"])

    def test_a_repair_package_names_its_issues_and_stores_its_lane(self):
        for fields in ({"issues": []}, {"lane": None}, {"outcome": "SES1.1"}):
            with self.subTest(fields=fields):
                self.write("work_packages", [{**_wp("RP-0001-x"), **fields}])
                self.assertEqual(self.fields(), ["work_packages"])

    def hold_without_issues(self, *ids: str) -> None:
        payload = {"_doc": "Fixture baseline.", "packages": list(ids)}
        path = self.root / "data" / "held_package_issue_baseline.json"
        path.write_text(json.dumps(payload), encoding="utf-8")

    def test_a_held_package_the_baseline_lists_may_carry_no_issue_yet(self):
        """The minting's act 3 (operator, 2026-12-09, "A"): issues arrive at act 5."""
        self.hold_without_issues("RP-0000-drydock")
        self.write("work_packages", [_wp("RP-0000-drydock", issues=[])])
        self.assertEqual(self.fields(), [])

    def test_a_held_package_the_baseline_does_not_list_still_names_an_issue(self):
        self.hold_without_issues("RP-0001-cut-measurement")
        self.write("work_packages", [_wp("RP-0000-drydock", issues=[])])
        errors = self.audit()
        self.assertEqual([e.field for e in errors], ["work_packages"])
        self.assertIn("names no issue", errors[0].message)

    def test_the_baseline_lists_held_numbers_only(self):
        self.hold_without_issues("RP-0016-later")
        self.write("work_packages", [_wp("RP-0016-later", issues=[])])
        messages = [e.message for e in self.audit() if e.field == "work_packages"]
        self.assertTrue(any("RP-0016-later" in m and "held" in m for m in messages), messages)
        self.assertTrue(any("names no issue" in m for m in messages), messages)

    def test_a_listed_package_that_carries_an_issue_is_a_dead_row(self):
        self.hold_without_issues("RP-0000-drydock")
        self.write("work_packages", [_wp("RP-0000-drydock", issues=[7])])
        messages = [e.message for e in self.audit() if e.field == "work_packages"]
        self.assertTrue(any("RP-0000-drydock" in m and "carries" in m for m in messages), messages)

    def test_a_delivery_package_names_an_outcome_the_catalog_holds(self):
        self.write("work_packages", [_wp("WP-0001-x", "work", outcome="SES9.1")])
        errors = audit_catalog(self.root)
        self.assertEqual([e.field for e in errors], ["work_packages"])
        self.assertIn("SES9.1", errors[0].message)

    def test_each_issue_belongs_to_one_repair_package(self):
        self.write("work_packages", [_wp("RP-0001-a"), _wp("RP-0002-b")])
        errors = audit_catalog(self.root)
        self.assertEqual([e.field for e in errors], ["work_packages"])
        self.assertIn("#1183", errors[0].message)
        self.assertIn("RO-5 ruling 2", errors[0].message)

    def test_an_old_name_resolves_to_one_package(self):
        """The held package keys RP-0009, so a record minted there would share its old names.

        § 13.3: `WP-01-astral-toolchain` becomes `RP-0009-astral-toolchain`, and `RO-9`,
        `WP-01` and `WP-0001` resolve to it; a second record keying `RP-0009` would make each
        of them name two packages (GHI #1302).
        """
        self.write(
            "work_packages",
            [_wp("WP-01-astral-toolchain"), _wp("RP-0009-other", issues=[7])],
        )
        self.assertEqual(self.fields(), ["work_packages"])

    def test_a_temporary_departure_has_a_clear_by_condition_and_a_permanent_one_none(self):
        for departure in (
            _departure("DFS-1", clear_by=None),
            _departure("DFS-1", "permanent", clear_by="never"),
        ):
            with self.subTest(departure=departure):
                self.write("work_packages", [_wp("RP-0001-x", departures=[departure])])
                self.assertEqual(self.fields(), ["work_packages"])

    def test_a_departure_on_a_req_names_one_the_catalog_holds(self):
        self.write(
            "work_packages",
            [_wp("RP-0001-x", departures=[_departure("DFS-1", req="REQ-0001-stamp")])],
        )
        self.assertEqual(audit_catalog(self.root), [])
        self.write(
            "work_packages",
            [_wp("RP-0001-x", departures=[_departure("DFS-1", req="REQ-0002-import")])],
        )
        self.assertEqual(self.fields(), ["work_packages"])

    def test_alteration_and_departure_ids_are_unique_within_their_package(self):
        alteration = {"id": "ALT-1", "description": "Rekey.", "configuration_change": "replaced"}
        for fields in (
            {"alterations": [alteration, alteration]},
            {"departures": [_departure("DFS-1"), _departure("DFS-1")]},
        ):
            with self.subTest(fields=fields):
                self.write("work_packages", [{**_wp("RP-0001-x"), **fields}])
                self.assertEqual(self.fields(), ["work_packages"])

    def test_a_section_left_empty_fails_where_na_passes(self):
        self.write("work_packages", [_wp("RP-0001-x", system_restoration="")])
        self.assertEqual(self.fields(), ["work_packages"])

    def test_a_package_the_ledger_has_booked_stays_in_the_store(self):
        """An id the ledger names is never reused, so its record is never dropped."""
        row = {
            "schema": "gzkit.ledger.v1",
            "event": "work_package_transitioned",
            "id": "RP-0007-gone",
            "ts": "2026-10-28T08:00:00+00:00",
            "work_package": "RP-0007-gone",
            "to_state": "initiated",
            "evidence": "evt-1",
            "operator_text": "start",
        }
        ledger = self.root / ".gzkit" / "ledger.jsonl"
        ledger.parent.mkdir(exist_ok=True)
        ledger.write_text(json.dumps(row) + "\n", encoding="utf-8")
        errors = audit_catalog(self.root)
        self.assertEqual([e.field for e in errors], ["work_packages"])
        self.assertIn("RP-0007-gone", errors[0].message)
        self.write("work_packages", [_wp("RP-0007-gone")])
        self.assertEqual(audit_catalog(self.root), [])


class TestLiveTree(unittest.TestCase):
    """The repository's own catalog: the legend seeded, no outcome or catalog REQ admitted."""

    def test_the_repository_passes_its_own_scope(self):
        self.assertEqual(audit_catalog(_REPO), [])

    def test_the_legend_is_decision_8_3s_eleven_families_in_their_bands(self):
        families = load_catalog(_REPO).families
        self.assertEqual(len(families), 11)
        by_band: dict[str, set[str]] = {"product": set(), "common": set()}
        for family in families:
            by_band[family.band].add(family.code)
        self.assertEqual(by_band, _RULED_BANDS)

    def test_no_outcome_or_catalog_req_is_authored_before_admission(self):
        """RO-3 ruling 2: outcomes and catalog REQs land empty, and enter only through
        admission (RP-11). Repair REQs are authored on their packages from RP-0012 on
        (GHI #1441), and work packages from RO-5 tranche 5 on (the RO-9 witness); the
        store's rules are read by the scope test above."""
        # given
        root = _REPO
        # when
        catalog = load_catalog(root)
        # then
        self.assertEqual(catalog.outcomes, ())
        self.assertEqual([r.id for r in catalog.reqs if isinstance(r, CatalogReq)], [])

    def test_the_capability_store_lands_empty(self):
        """RP-11 ruling 6: each capability is created when its first real outcome needs it."""
        # given
        root = _REPO
        # when
        catalog = load_catalog(root)
        # then
        self.assertEqual(catalog.capabilities, ())

    def test_each_file_is_a_declared_config_registry(self):
        from gzkit.governance.trust_audits.config_registry import audit_config_registry

        declared = json.loads((_REPO / "data" / "config_registry.json").read_text("utf-8"))
        for kind in CATALOG_FILES:
            with self.subTest(kind=kind):
                self.assertIn(f"catalog/{kind}.json", declared["registries"])
        findings = [e for e in audit_config_registry(_REPO) if "catalog" in e.artifact]
        self.assertEqual(findings, [])


class TestDispatch(unittest.TestCase):
    """A scope reachable only behind a remembered flag, or exiting 1, is not a gate."""

    def _invoke(self, band: str):
        from gzkit.cli import main
        from tests.commands.common import CliRunner, _quick_init

        runner = CliRunner()
        with runner.isolated_filesystem():
            _quick_init()
            catalog = Path("data") / "catalog"
            catalog.mkdir(parents=True, exist_ok=True)
            for kind, entries in (
                ("families", [_family("SES", band)]),
                ("capabilities", []),
                ("outcomes", []),
                ("reqs", []),
                ("externals", []),
                ("work_packages", []),
                ("orders", []),
                ("return_to_service", []),
            ):
                text = json.dumps({"_doc": "Fixture catalog.", kind: entries})
                (catalog / f"{kind}.json").write_text(text, encoding="utf-8")
            return runner.invoke(main, ["validate", "--catalog"])

    def test_the_flag_reaches_the_scope_and_a_breach_is_a_policy_breach(self):
        result = self._invoke("other")
        self.assertEqual(result.exit_code, 3, result.output)
        self.assertIn("families", result.output)

    def test_the_flag_passes_a_valid_catalog(self):
        result = self._invoke("product")
        self.assertEqual(result.exit_code, 0, result.output)

    def test_the_audit_is_part_of_the_packages_declared_surface(self):
        from gzkit.governance import trust_audits

        self.assertIn("audit_catalog", trust_audits.__all__)
        self.assertIs(trust_audits.audit_catalog, audit_catalog)

    def test_gz_check_shells_the_scope_as_its_own_bound_step(self):
        from gzkit import quality
        from gzkit.commands.quality import _STEP_GUARD_META, _build_check_steps
        from gzkit.qc_binding import build_qc_registry

        runner = dict(_build_check_steps())["Requirements catalog"]
        with patch.object(quality, "run_command", return_value="ran") as shelled:
            self.assertEqual(runner(_REPO), "ran")
        self.assertEqual(shelled.call_args.args[0], "uv run gz validate --catalog")
        self.assertEqual(_STEP_GUARD_META["Requirements catalog"][0], "requirements-catalog")
        step = {s.name: s for s in build_qc_registry()}["Requirements catalog"]
        self.assertEqual((step.binding, step.subject), ("bound", "data/"))


class TestNegativeControl(unittest.TestCase):
    """The refuse control is registered and catches its fixture for its own reason."""

    def test_the_refuse_control_catches_its_fixture(self):
        from gzkit.enforcement import (
            EXEMPTS_NONE,
            _run_single_claim,
            production_enforcement_registry,
        )

        record = {r.claim_id: r for r in production_enforcement_registry()}["requirements-catalog"]
        result = _run_single_claim(record)
        self.assertEqual(result.outcome, "PASS", result.message)
        self.assertEqual(record.exempts, EXEMPTS_NONE)
        self.assertIsNotNone(record.population)

    def test_the_work_package_control_catches_its_fixture(self):
        claims = {r.claim_id: r for r in production_enforcement_registry()}
        result = _run_single_claim(claims["requirements-catalog-work-packages"])
        self.assertEqual(result.outcome, "PASS", result.message)

    def test_the_refuse_entrypoint_reports_no_catch_when_a_decoy_fires(self):
        """A finding against anything but the planted duplicate is a decoy firing."""
        from gzkit.governance.trust_audits import _qc_nc_entrypoints as ep

        with TemporaryDirectory() as tmp:
            catalog = Path(tmp) / "data" / "catalog"
            catalog.mkdir(parents=True)
            for kind, entries in (
                ("families", [_family("SES"), _family("SES")]),
                ("capabilities", []),
                ("outcomes", []),
                ("reqs", []),
                ("externals", []),
                ("work_packages", []),
                ("orders", []),
                ("return_to_service", []),
            ):
                text = json.dumps({"_doc": "Fixture catalog.", kind: entries})
                (catalog / f"{kind}.json").write_text(text, encoding="utf-8")
            caught = ep._ep_catalog(Path(tmp))
            (catalog / "reqs.json").write_text("{nope", encoding="utf-8")
            with_decoy_firing = ep._ep_catalog(Path(tmp))
        self.assertEqual([e.field for e in caught], ["families"])
        self.assertEqual(with_decoy_firing, [])


if __name__ == "__main__":
    unittest.main()
