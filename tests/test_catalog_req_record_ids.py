"""The catalog REQ takes the identifier module's form (RP-0002's second task, slice 3).

The requirements model § 13.2 (`docs/governance/ieee/requirements-model.md`) rules the catalog
requirement `REQ-nnnn-<slug>`, its number padded to four digits and its slug frozen at minting,
opening with a letter (W6, W17, W30). The store's one sequence holds both specializations (RP-12
ruling 45), so the repair requirement takes the same form until the FIX line moves it to
`FIX-nnnn-<slug>`, and `gz wp req new` takes the slug as `gz wp order new` does (contract
§ Rulings of 2026-12-08, operator "A"). The bare `REQ-<n>` is refused everywhere a catalog REQ is
read; the legacy `REQ-<semver>-NN-NN` is untouched.
"""

import json
import unittest
from pathlib import Path

from pydantic import ValidationError

from gzkit.acceptance_package import binds_by_mutation
from gzkit.core.id_resolver import IdentityContext, IdResolutionError, resolve
from gzkit.core.models import IdKind
from gzkit.governance.trust_audits.catalog_forward import names_req_or_outcome
from gzkit.models.catalog import REQ_ID_PATTERN, Catalog, CatalogReq, RepairReq
from gzkit.req_store import next_req_id
from gzkit.traceability import _catalog_feature_tags

_ROOT = Path(__file__).resolve().parents[1]
_CRITERION = {"state_or_input": "s", "required_outcome": "o", "evidence": "e"}


def _catalog_req(req_id: str) -> dict[str, object]:
    return {
        "id": req_id,
        "specialization": "catalog",
        "statement": "s",
        "criteria": [_CRITERION],
        "kind": "BEHAVIOR",
        "revision": 1,
        "member_of": "OUT-0011-ses1-1",
        "derives_from": [],
        "applies_to": [],
        "significant": False,
        "decided_by": None,
    }


def _repair_req(req_id: str) -> dict[str, object]:
    return {
        "id": req_id,
        "specialization": "repair",
        "statement": "s",
        "criteria": [_CRITERION],
        "kind": "BEHAVIOR",
        "revision": 1,
        "held_on": "RP-0016-stamp",
        "problem_report": 1183,
    }


def _req_patterns(node: object) -> list[str]:
    """Collect every REQ id pattern a JSON schema declares, at any depth."""
    if isinstance(node, dict):
        found = [node["pattern"]] if str(node.get("pattern", "")).startswith("^REQ-") else []
        return found + [p for value in node.values() for p in _req_patterns(value)]
    if isinstance(node, list):
        return [p for item in node for p in _req_patterns(item)]
    return []


def _catalog(*req_ids: str) -> Catalog:
    reqs = tuple(CatalogReq.model_validate(_catalog_req(req_id)) for req_id in req_ids)
    return Catalog(families=(), outcomes=(), reqs=reqs, work_packages=(), orders=())


class TestARequirementsIdIsTheModules(unittest.TestCase):
    """Both specializations hold `REQ-nnnn-<slug>` and refuse the bare `REQ-<n>` (W17, W30)."""

    def test_each_specialization_takes_the_form(self) -> None:
        self.assertEqual(
            CatalogReq.model_validate(_catalog_req("REQ-0001-stamp")).id, "REQ-0001-stamp"
        )
        self.assertEqual(
            RepairReq.model_validate(_repair_req("REQ-0002-stamp")).id, "REQ-0002-stamp"
        )

    def test_the_bare_and_short_forms_are_refused_as_a_stored_id(self) -> None:
        for refused in ("REQ-1", "REQ-0001", "REQ-1-stamp", "REQ-0001-1stamp"):
            with self.subTest(refused=refused), self.assertRaises(ValidationError):
                CatalogReq.model_validate(_catalog_req(refused))

    def test_a_reference_takes_the_form_too(self) -> None:
        good = {**_repair_req("REQ-0003-c"), "aligns_to": "REQ-0001-a", "supersedes": "REQ-0002-b"}
        self.assertEqual(RepairReq.model_validate(good).aligns_to, "REQ-0001-a")
        for field in ("aligns_to", "supersedes"):
            with self.subTest(field=field), self.assertRaises(ValidationError):
                RepairReq.model_validate({**good, field: "REQ-1"})

    def test_the_committed_schema_holds_the_models_pattern(self) -> None:
        schema = json.loads(
            (_ROOT / "src" / "gzkit" / "schemas" / "catalog_reqs.json").read_text(encoding="utf-8")
        )
        self.assertEqual(set(_req_patterns(schema)), {REQ_ID_PATTERN})


class TestTheStoreMintsTheForm(unittest.TestCase):
    """The next id is `REQ-nnnn-<slug>`, numbered past the store and the ledger (W16, W30)."""

    def test_the_first_requirement_is_one(self) -> None:
        self.assertEqual(next_req_id(_catalog(), set(), "stamp"), "REQ-0001-stamp")

    def test_it_numbers_past_the_store_and_every_booked_id(self) -> None:
        catalog = _catalog("REQ-0001-a", "REQ-0002-b")
        self.assertEqual(next_req_id(catalog, {"REQ-0007-gone"}, "next"), "REQ-0008-next")

    def test_a_slug_the_form_refuses_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            next_req_id(_catalog(), set(), "1stamp")


class TestTheReadersReadTheForm(unittest.TestCase):
    """Every reader of a catalog REQ reads `REQ-nnnn-<slug>` and passes the bare form over."""

    def test_the_resolver_names_a_held_requirement(self) -> None:
        context = IdentityContext(
            graph={},
            renames={},
            brief_parents={},
            req_owners={},
            task_obpis={},
            catalog_members={"REQ-0001-stamp": "SES1.1"},
        )
        resolution = resolve("REQ-0001-stamp", context)
        self.assertEqual((resolution.kind, resolution.state), (IdKind.REQ, "active"))
        with self.assertRaises(IdResolutionError):
            resolve("REQ-1", context)

    def test_a_catalog_requirement_binds_by_mutation(self) -> None:
        self.assertTrue(binds_by_mutation("REQ-0001-stamp"))
        self.assertFalse(binds_by_mutation("REQ-1"))
        self.assertFalse(binds_by_mutation("REQ-0.1.0-01-01"))

    def test_a_scenario_tag_names_its_requirement(self) -> None:
        source = "Feature: f\n  @REQ-0001-stamp @REQ-1\n  Scenario: s\n    Given g\n"
        _, scenarios = _catalog_feature_tags(source)
        self.assertEqual(scenarios, frozenset({"REQ-0001-stamp"}))

    def test_a_delivery_event_names_its_requirement(self) -> None:
        self.assertTrue(names_req_or_outcome({"subject": "REQ-0001-stamp@1"}, frozenset()))
        self.assertFalse(names_req_or_outcome({"subject": "REQ-1@1"}, frozenset()))


if __name__ == "__main__":
    unittest.main()
