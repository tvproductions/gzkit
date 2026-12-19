"""Packages and orders take the identifier module's forms (RP-0002's second task, slice 2).

The requirements model § 13.2 (`docs/governance/ieee/requirements-model.md`) rules the work
package `WP-nnnn-<slug>` and the repair package `RP-nnnn-<slug>`, the work order `WO-` and the
repair order `RO-`, each kind its own sequence, the package's kind agreeing with its prefix (W29,
W30); § 13.3 maps `ORD-<NN>-<slug>` to a `WO-` or `RO-` id by its package's kind and holds
`RP-0000` to `RP-0015` for the drydock's packages and `WP-0001` as `RP-0009`'s alias. Until the
minting, the stores mint § 13.2's forms above every number § 13.3 holds, and the store's reader
alone admits `WP-01-astral-toolchain` (contract § Rulings of 2026-12-07, operator "A").
"""

import json
import re
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pydantic import ValidationError

from gzkit import events
from gzkit.acceptance_package import is_order_id, is_work_package_id
from gzkit.models.catalog import Catalog, Order, WorkPackage, load_catalog
from gzkit.order_store import next_order_id
from gzkit.work_package_store import next_id

_ROOT = Path(__file__).resolve().parents[1]
_HELD = "WP-01-astral-toolchain"


def _wp(wp_id: str, kind: str = "repair") -> dict[str, object]:
    return {
        "id": wp_id,
        "kind": kind,
        "outcome": "OUT-0011-ses1-1" if kind == "work" else None,
        "issues": [] if kind == "work" else [1183],
        "lane": None if kind == "work" else "lite",
        "initial_conditions": "NA",
        "procedure": "NA",
        "test_and_inspection": "NA",
        "system_restoration": "NA",
        "oqe": [],
        "alterations": [],
        "departures": [],
    }


def _catalog(*packages: dict[str, object], orders: tuple[Order, ...] = ()) -> Catalog:
    held = tuple(
        WorkPackage.model_validate(p, context={"held_legacy_package_ids": {_HELD}})
        for p in packages
    )
    return Catalog(families=(), outcomes=(), reqs=(), work_packages=held, orders=orders)


def _order(order_id: str, package: str) -> Order:
    return Order.model_validate(
        {"id": order_id, "work_package": package, "aliases": [], "purpose": "p", "procedure": "NA"}
    )


class TestAPackagesIdAgreesWithItsKind(unittest.TestCase):
    """`WP-` names a work package and `RP-` a repair package, four digits each (W29, W30)."""

    def test_each_kind_takes_its_own_prefix(self) -> None:
        self.assertEqual(WorkPackage.model_validate(_wp("RP-0016-stamp")).id, "RP-0016-stamp")
        delivery = WorkPackage.model_validate(_wp("WP-0002-stamp", kind="work"))
        self.assertEqual(delivery.kind, "work")

    def test_a_prefix_against_its_kind_is_refused(self) -> None:
        with self.assertRaises(ValidationError):
            WorkPackage.model_validate(_wp("WP-0002-stamp", kind="repair"))
        with self.assertRaises(ValidationError):
            WorkPackage.model_validate(_wp("RP-0016-stamp", kind="work"))

    def test_the_two_digit_form_is_refused(self) -> None:
        with self.assertRaises(ValidationError):
            WorkPackage.model_validate(_wp("WP-02-stamp"))


class TestTheStoreReaderAloneAdmitsTheHeldPackage(unittest.TestCase):
    """`WP-01-astral-toolchain` stays a package name the store reader admits.

    The minting's act 3 re-identified the record as `RP-0009-astral-toolchain` (contract
    § Rulings of 2026-12-09); ledger rows and verb inputs still name the held id.
    """

    def test_the_model_refuses_it_outside_the_store_reader(self) -> None:
        with self.assertRaises(ValidationError):
            WorkPackage.model_validate(_wp(_HELD))

    def test_the_store_reader_admits_it(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            shutil.copytree(_ROOT / "data" / "catalog", root / "data" / "catalog")
            path = root / "data" / "catalog" / "work_packages.json"
            store = json.loads(path.read_text(encoding="utf-8"))
            store["work_packages"] = [{**store["work_packages"][0], "id": _HELD}]
            path.write_text(json.dumps(store), encoding="utf-8")
            ids = [package.id for package in load_catalog(root).work_packages]
        self.assertEqual(ids, [_HELD])

    def test_the_live_store_holds_the_re_identified_record(self) -> None:
        ids = [package.id for package in load_catalog(_ROOT).work_packages]
        self.assertIn("RP-0009-astral-toolchain", ids)
        self.assertNotIn(_HELD, ids)

    def test_a_held_package_is_still_a_package_id_to_the_verbs(self) -> None:
        self.assertTrue(is_work_package_id(_HELD))
        self.assertTrue(is_work_package_id("RP-0016-stamp"))
        self.assertFalse(is_work_package_id("WP-02-stamp"))


class TestTheStoresMintAboveTheHeldNumbers(unittest.TestCase):
    """Each kind's sequence starts above every number § 13.3 holds (operator, "A")."""

    def test_a_repair_package_starts_at_sixteen_past_the_held_package(self) -> None:
        self.assertEqual(next_id(_catalog(_wp(_HELD)), "stamp", "repair", ()), "RP-0016-stamp")

    def test_a_work_package_starts_at_two(self) -> None:
        self.assertEqual(next_id(_catalog(), "stamp", "work", ()), "WP-0002-stamp")

    def test_each_kind_numbers_on_from_its_own_highest(self) -> None:
        catalog = _catalog(_wp("RP-0016-a"), _wp("RP-0017-b"), _wp("WP-0002-c", kind="work"))
        self.assertEqual(next_id(catalog, "next", "repair", ()), "RP-0018-next")
        self.assertEqual(next_id(catalog, "next", "work", ()), "WP-0003-next")

    def test_a_repair_order_is_an_ro_numbered_past_the_store_and_the_ledger(self) -> None:
        catalog = _catalog(_wp("RP-0016-a"), orders=(_order("RO-0001-x", "RP-0016-a"),))
        self.assertEqual(next_order_id(catalog, "y", ["RO-0003-z"], "repair"), "RO-0004-y")

    def test_a_work_order_is_a_wo(self) -> None:
        self.assertEqual(next_order_id(_catalog(), "y", [], "work"), "WO-0001-y")


class TestAnOrdersIdIsTheModules(unittest.TestCase):
    """`ORD-<NN>-<slug>` becomes a `WO-` or `RO-` id (§ 13.3)."""

    def test_the_order_forms(self) -> None:
        self.assertTrue(is_order_id("RO-0001-import"))
        self.assertTrue(is_order_id("WO-0001-import"))
        self.assertFalse(is_order_id("ORD-01-import"))
        with self.assertRaises(ValidationError):
            _order("ORD-01-import", "RP-0016-a")

    def test_an_inspection_point_names_an_ro_or_wo(self) -> None:
        pattern = events.INSPECTION_POINT_PATTERN
        self.assertIsNotNone(re.fullmatch(pattern, "RO-0001-import/final"))
        self.assertIsNone(re.fullmatch(pattern, "ORD-01-import/final"))


class TestTheStoreFindsARecordByAnyOfItsNames(unittest.TestCase):
    """Old names resolve to their record through the identifier module (§ 13.3; GHI #1302)."""

    def test_every_name_of_the_astral_package_finds_the_held_record(self) -> None:
        catalog = _catalog(_wp(_HELD), _wp("RP-0016-astral"))
        for name in ("RO-9", "RP-9", "RP-0009", "RP-0009-astral-toolchain", "WP-01", "WP-0001"):
            with self.subTest(name=name):
                found = catalog.package_named(name)
                self.assertIsNotNone(found)
                assert found is not None
                self.assertEqual(found.id, _HELD)

    def test_a_package_is_found_by_its_id_and_short_form(self) -> None:
        catalog = _catalog(_wp(_HELD), _wp("RP-0016-astral"))
        for name in ("RP-0016-astral", "RP-0016"):
            with self.subTest(name=name):
                found = catalog.package_named(name)
                assert found is not None
                self.assertEqual(found.id, "RP-0016-astral")

    def test_a_name_no_record_answers_finds_nothing(self) -> None:
        catalog = _catalog(_wp(_HELD))
        for name in ("RP-2", "RP-16", "RO-0009", "WP-0002", "no-such"):
            with self.subTest(name=name):
                self.assertIsNone(catalog.package_named(name))

    def test_a_legacy_order_id_finds_its_order_in_either_kind(self) -> None:
        orders = (
            _order("RO-0003-seam", "RP-0016-a"),
            _order("WO-0004-resume", "WP-0002-b"),
        )
        catalog = _catalog(_wp("RP-0016-a"), _wp("WP-0002-b", kind="work"), orders=orders)
        for name, expected in (
            ("ORD-03-seam", "RO-0003-seam"),
            ("ORD-04-resume", "WO-0004-resume"),
            ("ORD-04", "WO-0004-resume"),
            ("RO-0003", "RO-0003-seam"),
            ("WO-0004-resume", "WO-0004-resume"),
        ):
            with self.subTest(name=name):
                found = catalog.order_named(name)
                assert found is not None
                self.assertEqual(found.id, expected)

    def test_every_field_that_names_a_package_or_order_reads_to_its_stored_id(self) -> None:
        """A redirect's successor, a supplement and an inspection point name records too.

        GHI #1302's review (2026-12-08) found `--superseded-by` matched by exact id; the class
        is every field a `gz wp` verb carries that names a package or an order.
        """
        orders = (_order("RO-0003-seam", "RP-0016-a"), _order("RO-0004-next", "RP-0016-a"))
        catalog = _catalog(_wp(_HELD), _wp("RP-0016-a"), orders=orders)
        resolved = catalog.stored_ids(
            {
                "work_package": "RO-9",
                "order": "ORD-03-seam",
                "superseded_by": "RO-0004",
                "supplement": "RP-0016",
                "point": "ORD-03-seam/final",
            }
        )
        self.assertEqual(
            resolved,
            {
                "work_package": _HELD,
                "order": "RO-0003-seam",
                "superseded_by": "RO-0004-next",
                "supplement": "RP-0016-a",
                "point": "RO-0003-seam/final",
            },
        )

    def test_a_point_on_a_tag_or_a_name_no_record_answers_is_left_as_given(self) -> None:
        catalog = _catalog(_wp("RP-0016-a"), orders=(_order("RO-0003-seam", "RP-0016-a"),))
        fields = {"point": "TAG-0001-hook/clear", "superseded_by": "RO-0099", "order": None}
        self.assertEqual(catalog.stored_ids(fields), fields)
        red = catalog.stored_ids({"point": "RO-0003/red/unit:tests.test_x"})
        self.assertEqual(red["point"], "RO-0003-seam/red/unit:tests.test_x")

    def test_a_legacy_order_short_form_two_orders_share_finds_neither(self) -> None:
        orders = (_order("RO-0003-seam", "RP-0016-a"), _order("WO-0003-resume", "WP-0002-b"))
        catalog = _catalog(_wp("RP-0016-a"), _wp("WP-0002-b", kind="work"), orders=orders)
        self.assertIsNone(catalog.order_named("ORD-03"))
        found = catalog.order_named("ORD-03-resume")
        assert found is not None
        self.assertEqual(found.id, "WO-0003-resume")


if __name__ == "__main__":
    unittest.main()
