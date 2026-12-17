"""A re-identified package keeps its ledger: rows naming its held id are its own.

The minting's act 3 re-identifies `WP-01-astral-toolchain` as `RP-0009-astral-toolchain`
(requirements model § 13.3; contract § Rulings of 2026-12-09). The spent ledger is never
rewritten, so its readers match a row's package by the identifier module's key, the one the
old names already resolve through (operator, 2026-12-09, verbatim "A").
"""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override

from gzkit.core.domain.identifiers import same_package
from gzkit.governance.trust_audits.catalog import audit_catalog
from gzkit.governance.trust_audits.catalog_forward import forward_rule_reading
from gzkit.ledger import Ledger
from gzkit.models.catalog import Catalog, DeliveryEventsFile, WorkPackage
from gzkit.order_ledger import approved_alterations
from gzkit.work_package_ledger import (
    footprint_sealed,
    open_issues,
    package_held_reqs,
    package_order_moves,
    package_rows,
    work_package_state,
)
from gzkit.work_package_run import package_history

_HELD = "WP-01-astral-toolchain"
_RECORD = "RP-0009-astral-toolchain"
_ORDER = "RO-0001-held"


def _rows(path: Path) -> None:
    moves = ("initiated", "frozen", "commenced", "accepted", "closed")
    rows: list[dict[str, object]] = [
        {
            "event": "work_package_transitioned",
            "to_state": state,
            "ts": f"2026-10-2{n}T00:00:00+00:00",
        }
        for n, state in enumerate(moves)
    ]
    rows += [
        {"event": "work_package_issue_closed", "issue": issue, "ts": f"2026-10-3{n}T00:00:00+00:00"}
        for n, issue in enumerate((1183, 1184))
    ]
    order: dict[str, object] = {"id": _ORDER, "order": _ORDER}
    rows += [
        {**order, "event": "order_transitioned", "to_state": "frozen",
         "ts": "2026-11-01T00:00:00+00:00", "baseline": [{"req": "REQ-0001-a", "revision": 1}],
         "approved_alterations": ["ALT-1"]},
        {**order, "event": "order_transitioned", "to_state": "closed", "decision": "proceed",
         "ts": "2026-11-02T00:00:00+00:00"},
    ]  # fmt: skip
    with path.open("w", encoding="utf-8") as stream:
        for row in rows:
            full = {"schema": "gzkit.ledger.v1", "id": _HELD, "work_package": _HELD, **row}
            stream.write(json.dumps(full) + "\n")


def _record() -> dict[str, object]:
    return {
        "id": _RECORD, "kind": "repair", "outcome": None, "issues": [1183, 1184],
        "lane": "heavy", "initial_conditions": "NA", "procedure": "NA",
        "test_and_inspection": "NA", "system_restoration": "NA", "oqe": [],
        "alterations": [], "departures": [],
    }  # fmt: skip


class TestTheKeyIsThePackagesNumber(unittest.TestCase):
    def test_the_held_id_and_its_record_name_one_package(self) -> None:
        self.assertTrue(same_package(_HELD, _RECORD))

    def test_two_numbers_name_two_packages(self) -> None:
        self.assertFalse(same_package("RP-0001-cut-measurement", _RECORD))
        self.assertFalse(same_package("WP-0009-other", _RECORD))

    def test_a_value_that_names_no_package_matches_only_itself(self) -> None:
        self.assertFalse(same_package(None, _RECORD))
        self.assertFalse(same_package("not-a-package", _RECORD))
        self.assertTrue(same_package("not-a-package", "not-a-package"))


class TestTheRecordReadsItsHeldRows(unittest.TestCase):
    @override
    def setUp(self) -> None:
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "ledger.jsonl"
        _rows(self.path)
        self.ledger = Ledger(self.path)

    def test_its_state_is_the_held_ids_last_move(self) -> None:
        self.assertEqual(work_package_state(self.ledger, _RECORD), "closed")

    def test_its_issue_closes_are_its_own(self) -> None:
        closes = package_rows(self.ledger, "work_package_issue_closed", _RECORD)
        self.assertEqual([row.extra["issue"] for row in closes], [1183, 1184])

    def test_its_open_issues_count_the_held_ids_closes(self) -> None:
        record = WorkPackage.model_validate({**_record(), "issues": [1183, 1184, 1185]})
        catalog = Catalog(families=(), outcomes=(), reqs=(), work_packages=(record,), orders=())
        self.assertEqual(open_issues(catalog, self.ledger, _RECORD), (1185,))

    def test_its_footprint_is_sealed_by_the_held_ids_freeze(self) -> None:
        self.assertTrue(footprint_sealed(self.ledger, _RECORD))

    def test_its_orders_and_what_they_hold_are_its_own(self) -> None:
        self.assertEqual(list(package_order_moves(self.ledger, _RECORD)), [_ORDER])
        self.assertEqual(package_held_reqs(self.ledger, _RECORD), ("REQ-0001-a@1",))
        self.assertEqual(approved_alterations(self.ledger, _RECORD), {"ALT-1"})

    def test_its_run_history_is_the_held_ids(self) -> None:
        moves = [
            r
            for r in package_history(self.ledger, _RECORD)
            if r.event == "work_package_transitioned"
        ]
        self.assertEqual(len(moves), 5)


class TestTheStoreKeepsTheBookedPackage(unittest.TestCase):
    def test_rows_naming_the_held_id_are_not_a_lost_record(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            catalog = root / "data" / "catalog"
            catalog.mkdir(parents=True)
            record = _record()
            for kind, entries in (
                ("families", []), ("capabilities", []), ("outcomes", []), ("reqs", []),
                ("externals", []),
                ("work_packages", [record]), ("orders", []), ("return_to_service", []),
            ):  # fmt: skip
                text = json.dumps({"_doc": "Fixture.", kind: entries})
                (catalog / f"{kind}.json").write_text(text, encoding="utf-8")
            (root / ".gzkit").mkdir()
            _rows(root / ".gzkit" / "ledger.jsonl")
            lost = [e.message for e in audit_catalog(root) if e.message.startswith("Work packages")]
        self.assertEqual(lost, [])


class TestTheForwardRuleNamesTheRecord(unittest.TestCase):
    def test_an_event_naming_the_held_id_names_the_stored_record(self) -> None:
        registry = DeliveryEventsFile.model_validate(
            {"_doc": "F.", "cutover": "2026-10-22T12:00:00+00:00", "event_types": ["task_started"]}
        )
        row = {
            "schema": "gzkit.ledger.v1", "event": "task_started", "id": "TASK-x",
            "ts": "2026-10-23T00:00:00+00:00", "work_package": _HELD,
        }  # fmt: skip
        reading = forward_rule_reading([row], registry, frozenset(), frozenset({_RECORD}))
        self.assertEqual((reading.read, reading.unnamed), (1, {}))


if __name__ == "__main__":
    unittest.main()
