"""Packages and orders take the identifier module's forms (RP-0002's second task, slice 2).

The requirements model § 13.2 (`docs/governance/ieee/requirements-model.md`) rules the work
package `WP-nnnn-<slug>` and the repair package `RP-nnnn-<slug>`, the work order `WO-` and the
repair order `RO-`, each kind its own sequence, the package's kind agreeing with its prefix (W29,
W30); § 13.3 maps `ORD-<NN>-<slug>` to a `WO-` or `RO-` id by its package's kind and holds
`RP-0000` to `RP-0015` for the drydock's packages and `WP-0001` as `RP-0009`'s alias. Until the
minting, the stores mint § 13.2's forms above every number § 13.3 holds, and the store's reader
alone admits `WP-01-astral-toolchain` (contract § Rulings of 2026-12-07, operator "A").
"""

import re
import unittest
from pathlib import Path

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
        "outcome": "H1" if kind == "delivery" else None,
        "issues": [] if kind == "delivery" else [1183],
        "lane": None if kind == "delivery" else "lite",
        "aliases": [],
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
        delivery = WorkPackage.model_validate(_wp("WP-0002-stamp", kind="delivery"))
        self.assertEqual(delivery.kind, "delivery")

    def test_a_prefix_against_its_kind_is_refused(self) -> None:
        with self.assertRaises(ValidationError):
            WorkPackage.model_validate(_wp("WP-0002-stamp", kind="repair"))
        with self.assertRaises(ValidationError):
            WorkPackage.model_validate(_wp("RP-0016-stamp", kind="delivery"))

    def test_the_two_digit_form_is_refused(self) -> None:
        with self.assertRaises(ValidationError):
            WorkPackage.model_validate(_wp("WP-02-stamp"))


class TestTheStoreReaderAloneAdmitsTheHeldPackage(unittest.TestCase):
    """`WP-01-astral-toolchain` reads from the store until the minting re-identifies it."""

    def test_the_model_refuses_it_outside_the_store_reader(self) -> None:
        with self.assertRaises(ValidationError):
            WorkPackage.model_validate(_wp(_HELD))

    def test_the_store_reader_admits_it(self) -> None:
        ids = [package.id for package in load_catalog(_ROOT).work_packages]
        self.assertIn(_HELD, ids)

    def test_a_held_package_is_still_a_package_id_to_the_verbs(self) -> None:
        self.assertTrue(is_work_package_id(_HELD))
        self.assertTrue(is_work_package_id("RP-0016-stamp"))
        self.assertFalse(is_work_package_id("WP-02-stamp"))


class TestTheStoresMintAboveTheHeldNumbers(unittest.TestCase):
    """Each kind's sequence starts above every number § 13.3 holds (operator, "A")."""

    def test_a_repair_package_starts_at_sixteen_past_the_held_package(self) -> None:
        self.assertEqual(next_id(_catalog(_wp(_HELD)), "stamp", "repair"), "RP-0016-stamp")

    def test_a_work_package_starts_at_two(self) -> None:
        self.assertEqual(next_id(_catalog(), "stamp", "delivery"), "WP-0002-stamp")

    def test_each_kind_numbers_on_from_its_own_highest(self) -> None:
        catalog = _catalog(_wp("RP-0016-a"), _wp("RP-0017-b"), _wp("WP-0002-c", kind="delivery"))
        self.assertEqual(next_id(catalog, "next", "repair"), "RP-0018-next")
        self.assertEqual(next_id(catalog, "next", "delivery"), "WP-0003-next")

    def test_a_repair_order_is_an_ro_numbered_past_the_store_and_the_ledger(self) -> None:
        catalog = _catalog(_wp("RP-0016-a"), orders=(_order("RO-0001-x", "RP-0016-a"),))
        self.assertEqual(next_order_id(catalog, "y", ["RO-0003-z"], "repair"), "RO-0004-y")

    def test_a_work_order_is_a_wo(self) -> None:
        self.assertEqual(next_order_id(_catalog(), "y", [], "delivery"), "WO-0001-y")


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


if __name__ == "__main__":
    unittest.main()
