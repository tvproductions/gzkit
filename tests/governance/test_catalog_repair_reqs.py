"""The repair requirement beside the catalog requirement: RP-12 O2 task 2.

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings and
`docs/governance/ieee/requirements-model.md` § 12: one base requirement carries
statement, criteria, kind, revision and `supersedes`; the catalog requirement
keeps `member_of`, `derives_from` and `applies_to`; the repair requirement names
its package in `held_on`, its problem report, and may name a design REQ it aligns
to (ruling 45). Both live in `data/catalog/reqs.json`, one `REQ-<n>` sequence.
"""

import json
import unittest
from typing import TYPE_CHECKING, override

from pydantic import TypeAdapter
from pydantic import ValidationError as PydanticValidationError

from gzkit.governance.trust_audits.catalog import booked_req_ids
from gzkit.ledger import Ledger
from gzkit.models.catalog import CatalogReq, RepairReq, Req, load_catalog
from gzkit.req_store import ReqStoreError, stage_repair_req
from tests.governance.test_catalog import _req, _Tree, _wp

if TYPE_CHECKING:
    from collections.abc import Mapping

_REQ = TypeAdapter(Req)


def _repair_req(req_id: str, held_on: str = "RP-0001-x", **fields: object) -> dict[str, object]:
    base: dict[str, object] = {
        "id": req_id,
        "specialization": "repair",
        "held_on": held_on,
        "problem_report": 1183,
        "aligns_to": None,
        "supersedes": None,
        "statement": "The stamp generator is importable by its public name.",
        "criteria": [
            {
                "state_or_input": "the hook module is generated",
                "required_outcome": "it imports a public name",
                "evidence": "the import ratchet test",
            }
        ],
        "kind": "BEHAVIOR",
        "revision": 1,
    }
    return {**base, **fields}


class TestSpecializations(unittest.TestCase):
    """Ruling 45: each REQ is marked as one specialization, and carries only its fields."""

    def test_the_mark_selects_the_specialization(self):
        self.assertIsInstance(_REQ.validate_python(_req("REQ-1")), CatalogReq)
        self.assertIsInstance(_REQ.validate_python(_repair_req("REQ-2")), RepairReq)

    def test_a_req_without_its_mark_is_refused(self):
        unmarked = {key: value for key, value in _req("REQ-1").items() if key != "specialization"}
        with self.assertRaises(PydanticValidationError):
            _REQ.validate_python(unmarked)

    def test_a_repair_req_carries_no_catalog_field(self):
        for field, value in (("member_of", "H1"), ("derives_from", []), ("applies_to", [])):
            with self.subTest(field=field), self.assertRaises(PydanticValidationError):
                _REQ.validate_python({**_repair_req("REQ-2"), field: value})

    def test_a_catalog_req_carries_no_repair_field(self):
        for field, value in (("held_on", "RP-0001-x"), ("problem_report", 1183)):
            with self.subTest(field=field), self.assertRaises(PydanticValidationError):
                _REQ.validate_python({**_req("REQ-1"), field: value})

    def test_either_kind_of_proof_channel_serves_a_repair(self):
        """A docs issue gains an honest SUPPORT kind (the R&D run's decision)."""
        for kind in ("BEHAVIOR", "SUPPORT", "STRUCTURAL-FENCE"):
            with self.subTest(kind=kind):
                self.assertEqual(_REQ.validate_python(_repair_req("REQ-2", kind=kind)).kind, kind)

    def test_supersedes_names_a_req_by_its_id(self):
        with self.assertRaises(PydanticValidationError):
            _REQ.validate_python(_repair_req("REQ-2", supersedes="OBPI-0.1.0-01"))


class TestRepairReqStore(_Tree):
    """`gz validate --catalog` over the repair requirements in `data/catalog/reqs.json`."""

    @override
    def setUp(self) -> None:
        super().setUp()
        packages: list[object] = [
            _wp("RP-0001-x"),
            _wp("WP-0002-d", "delivery"),
            _wp("RP-0003-y", issues=[7]),
        ]
        self.write("work_packages", packages)

    def test_a_repair_req_held_on_its_repair_package_passes(self):
        self.write("reqs", [_req("REQ-1"), _repair_req("REQ-2", aligns_to="REQ-1")])
        self.assertEqual(self.audit(), [])
        catalog = load_catalog(self.root)
        self.assertEqual([req.id for req in catalog.catalog_reqs()], ["REQ-1"])

    def test_staging_an_id_the_store_holds_is_refused_by_that_id(self):
        """Ruling 48's writer refuses a held id by name; an id is never reused (model § 2)."""
        self.write("reqs", [_req("REQ-1"), _repair_req("REQ-2", aligns_to="REQ-1")])
        catalog = load_catalog(self.root)
        with self.assertRaises(ReqStoreError) as caught:
            stage_repair_req(catalog, RepairReq.model_validate(_repair_req("REQ-2")))
        self.assertFalse(caught.exception.in_store)
        self.assertEqual(len(caught.exception.breaches), 1)
        self.assertIn("REQ-2", caught.exception.breaches[0])
        self.assertIn("never reused", caught.exception.breaches[0])

    def test_held_on_names_a_repair_package_the_catalog_holds(self):
        for held_on in ("RP-0009-gone", "WP-0002-d"):
            with self.subTest(held_on=held_on):
                self.write("reqs", [_req("REQ-1"), _repair_req("REQ-2", held_on)])
                self.assertEqual(self.fields(), ["reqs"])

    def test_a_held_on_breach_names_why_the_package_is_refused(self):
        # output-contract: a breach's what-failed part, RP-12 ruling 101
        for held_on, why in (
            ("RP-0009-gone", "is not in the catalog"),
            ("WP-0002-d", "is a delivery package"),
        ):
            with self.subTest(held_on=held_on):
                self.write("reqs", [_req("REQ-1"), _repair_req("REQ-2", held_on)])
                messages = [error.message for error in self.audit()]
                self.assertEqual(len(messages), 1)
                self.assertIn(f"Repair REQ REQ-2 is held on {held_on}, which {why}.", messages[0])

    def test_the_problem_report_is_an_issue_its_package_carries(self):
        self.write("reqs", [_req("REQ-1"), _repair_req("REQ-2", problem_report=7)])
        errors = self.audit()
        self.assertEqual([e.field for e in errors], ["reqs"])
        self.assertIn("#7", errors[0].message)

    def test_aligns_to_names_a_catalog_req_the_store_holds(self):
        for aligns_to in ("REQ-9", "REQ-3"):
            with self.subTest(aligns_to=aligns_to):
                reqs: list[object] = [_req("REQ-1"), _repair_req("REQ-2", aligns_to=aligns_to)]
                reqs.append(_repair_req("REQ-3"))
                self.write("reqs", reqs)
                self.assertEqual(self.fields(), ["reqs"])

    def test_supersedes_names_another_req_the_store_holds(self):
        for supersedes in ("REQ-9", "REQ-2"):
            with self.subTest(supersedes=supersedes):
                self.write("reqs", [_req("REQ-1"), _repair_req("REQ-2", supersedes=supersedes)])
                self.assertEqual(self.fields(), ["reqs"])
        reqs: list[object] = [_req("REQ-1"), _repair_req("REQ-2"), _repair_req("REQ-3")]
        reqs[2] = _repair_req("REQ-3", supersedes="REQ-2")
        self.write("reqs", reqs)
        self.assertEqual(self.audit(), [])

    def test_a_supersedes_breach_names_its_cause(self):
        # output-contract: a breach's what-failed part, RP-12 ruling 101
        for supersedes, cause in (("REQ-9", "no REQ the store holds"), ("REQ-2", "itself")):
            with self.subTest(supersedes=supersedes):
                self.write("reqs", [_req("REQ-1"), _repair_req("REQ-2", supersedes=supersedes)])
                messages = [error.message for error in self.audit()]
                self.assertEqual(len(messages), 1)
                self.assertIn(f"REQ-2 supersedes {supersedes}, which is {cause}.", messages[0])

    def test_a_supersession_cycle_is_refused(self):
        """Ruling 87: a chain ends at a REQ nothing supersedes, so no chain cycles."""
        self.write(
            "reqs",
            [
                _req("REQ-1"),
                _repair_req("REQ-2", supersedes="REQ-3"),
                _repair_req("REQ-3", supersedes="REQ-2"),
            ],
        )
        errors = self.audit()
        self.assertEqual([e.field for e in errors], ["reqs"])
        self.assertIn("cycle", errors[0].message)

    def test_a_repair_req_never_supersedes_a_catalog_req(self):
        """Ruling 50: superseding a catalog REQ is a remodel, the catalog's path."""
        self.write("reqs", [_req("REQ-1"), _repair_req("REQ-2", supersedes="REQ-1")])
        errors = self.audit()
        self.assertEqual([e.field for e in errors], ["reqs"])
        self.assertIn("ruling 50", errors[0].message)

    def test_a_req_the_ledger_names_stays_in_the_store(self):
        """An id is never reused (requirements model § 2), so a booked REQ keeps its record."""
        row = {
            "schema": "gzkit.ledger.v1",
            "event": "req_proof_recorded",
            "id": "REQ-7",
            "ts": "2026-11-05T08:00:00+00:00",
            "req": "REQ-7",
            "revision": 1,
            "commit": "abc1234",
            "verdict": "SATISFIED",
            "evidence": "e",
        }
        ledger = self.root / ".gzkit" / "ledger.jsonl"
        ledger.parent.mkdir(exist_ok=True)
        ledger.write_text(json.dumps(row) + "\n", encoding="utf-8")
        errors = self.audit()
        self.assertEqual([e.field for e in errors], ["reqs"])
        self.assertIn("REQ-7", errors[0].message)
        self.write("reqs", [_req("REQ-1"), _repair_req("REQ-7")])
        self.assertEqual(self.audit(), [])

    def _booked(self, *rows: Mapping[str, object]) -> set[str]:
        ledger = self.root / ".gzkit" / "ledger.jsonl"
        ledger.parent.mkdir(exist_ok=True)
        base = {"schema": "gzkit.ledger.v1", "ts": "2026-11-05T08:00:00+00:00"}
        text = "".join(json.dumps({**base, **row}) + "\n" for row in rows)
        ledger.write_text(text, encoding="utf-8")
        return booked_req_ids(Ledger(ledger))

    def test_a_dispatch_and_an_unblock_each_book_the_req_they_name(self):
        """A REQ the run names only by a dispatch subject or an unblock is booked all the same."""
        dispatch = {
            "event": "work_package_dispatched", "id": "RP-0001-x",
            "work_package": "RP-0001-x", "subject": "REQ-7@1",
        }  # fmt: skip
        unblock = {
            "event": "work_package_unblocked", "id": "RP-0001-x",
            "work_package": "RP-0001-x", "req": "REQ-8",
        }  # fmt: skip
        self.assertEqual(self._booked(dispatch), {"REQ-7"})
        self.assertEqual(self._booked(unblock), {"REQ-8"})
        self.assertEqual(self._booked(dispatch, unblock), {"REQ-7", "REQ-8"})

    def test_an_id_outside_the_catalog_grammar_is_not_booked(self):
        """Only `REQ-<n>` ids are catalog REQs; a legacy id is not one the store must hold."""
        proof = {
            "event": "req_proof_recorded", "id": "REQ-0.0.1-01-01", "req": "REQ-0.0.1-01-01",
            "revision": 1, "commit": "abc1234", "verdict": "SATISFIED", "evidence": "e",
        }  # fmt: skip
        self.assertEqual(self._booked(proof), set())

    def test_one_sequence_across_both_specializations(self):
        self.write("reqs", [_req("REQ-1"), _repair_req("REQ-1")])
        self.assertEqual(self.fields(), ["reqs"])

    def test_the_catalog_edge_checks_read_catalog_reqs_only(self):
        """A repair REQ has no outcome, so `member_of` and `derives_from` never read it."""
        self.write("reqs", [_req("REQ-1"), _repair_req("REQ-2")])
        self.assertEqual(self.audit(), [])


if __name__ == "__main__":
    unittest.main()
