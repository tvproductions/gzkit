"""The return to service package's record in the catalog: the minting's act 4, task 1.

Contract § Rulings of 2026-12-10, *Act 4's design*: the record lives in its own catalog
file, `data/catalog/return_to_service.json`, read by the catalog reader and
`gz validate --catalog`, its lifecycle in the ledger alone (decision 1); it holds four
fields, an id `RTS-nnnn-<slug>`, a `why`, a specification that is exactly one of a
contract path or a check level `C` or `D`, and the `WP-` and `RP-` packages it carries,
each resolved against the package store (decision 2). W32 rules the record, one per
opening of the out-of-service flag.
"""

import unittest
from typing import override

from pydantic import ValidationError as PydanticValidationError

from gzkit.models.catalog import ReturnToServicePackage, load_catalog
from gzkit.registries import RegistryError
from tests.governance.test_catalog import _Tree, _wp

_CONTRACT = "docs/governance/contract.md"


def _rts(rts_id: str = "RTS-0001-harbor", **fields: object) -> dict[str, object]:
    base: dict[str, object] = {
        "id": rts_id,
        "why": "The guards cannot govern their own repair.",
        "specification": {"contract": _CONTRACT},
        "packages": ["RP-0001-x"],
    }
    return {**base, **fields}


class TestReturnToServiceModel(unittest.TestCase):
    """Decision 2: the id's grammar, the one specification, the carried ids, and no state."""

    def test_the_id_is_the_sequential_rts_grammar(self):
        self.assertEqual(ReturnToServicePackage.model_validate(_rts()).id, "RTS-0001-harbor")
        for rts_id in ("RTS-1-harbor", "RTS-0001", "RP-0001-harbor", "RTS-0001-Harbor"):
            with self.subTest(rts_id=rts_id), self.assertRaises(PydanticValidationError):
                ReturnToServicePackage.model_validate(_rts(rts_id))

    def test_the_specification_is_a_contract_or_a_check_level_and_never_both(self):
        for specification in ({"contract": _CONTRACT}, {"check": "C"}, {"check": "D"}):
            with self.subTest(specification=specification):
                record = ReturnToServicePackage.model_validate(_rts(specification=specification))
                self.assertEqual(record.specification.model_dump(), specification)
        for specification in (
            {"contract": _CONTRACT, "check": "D"},
            {},
            {"check": "A"},
            {"check": "B"},
            {"contract": ""},
        ):
            with (
                self.subTest(specification=specification),
                self.assertRaises(PydanticValidationError),
            ):
                ReturnToServicePackage.model_validate(_rts(specification=specification))

    def test_the_why_is_never_empty(self):
        with self.assertRaises(PydanticValidationError):
            ReturnToServicePackage.model_validate(_rts(why=""))

    def test_a_carried_id_is_a_work_or_repair_package_id(self):
        record = ReturnToServicePackage.model_validate(
            _rts(packages=["RP-0000-drydock", "WP-0002-kit"])
        )
        self.assertEqual(record.packages, ("RP-0000-drydock", "WP-0002-kit"))
        for carried in ("RTS-0002-other", "RO-0001-a", "RP-12", "O2"):
            with self.subTest(carried=carried), self.assertRaises(PydanticValidationError):
                ReturnToServicePackage.model_validate(_rts(packages=[carried]))

    def test_the_record_carries_no_lifecycle_state(self):
        """Its opening, binding and close are ledger events (decision 1)."""
        for field, value in (("state", "open"), ("session_id", "s"), ("closed", True)):
            with self.subTest(field=field), self.assertRaises(PydanticValidationError):
                ReturnToServicePackage.model_validate({**_rts(), field: value})


class TestReturnToServiceStore(_Tree):
    """`gz validate --catalog` over `data/catalog/return_to_service.json`."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.write("work_packages", [_wp("RP-0001-x"), _wp("WP-0002-d", "work")])
        contract = self.root / _CONTRACT
        contract.parent.mkdir(parents=True)
        contract.write_text("# Contract\n", encoding="utf-8")

    def test_a_record_carrying_held_packages_under_a_readable_contract_passes(self):
        self.write("return_to_service", [_rts(packages=["RP-0001-x", "WP-0002-d"])])
        self.assertEqual(self.fields(), [])
        self.assertEqual(
            [rts.id for rts in load_catalog(self.root).return_to_service], ["RTS-0001-harbor"]
        )

    def test_a_check_level_specification_needs_no_contract(self):
        self.write("return_to_service", [_rts(specification={"check": "C"})])
        self.assertEqual(self.fields(), [])

    def test_a_carried_package_the_store_does_not_hold_is_a_finding(self):
        self.write("return_to_service", [_rts(packages=["RP-0001-x", "RP-0009-gone"])])
        errors = self.audit()
        self.assertEqual([e.field for e in errors], ["return_to_service"])
        self.assertIn("RP-0009-gone", errors[0].message)

    def test_a_package_carried_twice_in_one_record_is_a_finding(self):
        self.write("return_to_service", [_rts(packages=["RP-0001-x", "RP-0001-x"])])
        self.assertEqual(self.fields(), ["return_to_service"])

    def test_two_records_sharing_a_number_is_a_finding(self):
        self.write(
            "return_to_service",
            [_rts("RTS-0001-harbor"), _rts("RTS-0001-other", specification={"check": "D"})],
        )
        self.assertEqual(self.fields(), ["return_to_service"])

    def test_a_contract_that_is_no_readable_file_in_the_project_is_a_finding(self):
        for contract in ("docs/governance/missing.md", "../outside.md", "docs/governance"):
            with self.subTest(contract=contract):
                self.write("return_to_service", [_rts(specification={"contract": contract})])
                self.assertEqual(self.fields(), ["return_to_service"])

    def test_both_specifications_in_the_file_fail_its_committed_schema(self):
        self.write(
            "return_to_service",
            [_rts(specification={"contract": _CONTRACT, "check": "D"})],
        )
        self.assertEqual(self.fields(), ["return_to_service"])

    def test_a_missing_store_is_a_tree_defect_never_an_empty_store(self):
        """GHI #1067: every catalog file is read together."""
        (self.root / "data" / "catalog" / "return_to_service.json").unlink()
        with self.assertRaises(RegistryError):
            load_catalog(self.root)


if __name__ == "__main__":
    unittest.main()
