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
from gzkit.models.catalog import DeliveryEventsFile
from gzkit.work_package_ledger import package_rows, work_package_state

_HELD = "WP-01-astral-toolchain"
_RECORD = "RP-0009-astral-toolchain"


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
    with path.open("w", encoding="utf-8") as stream:
        for row in rows:
            full = {"schema": "gzkit.ledger.v1", "id": _HELD, "work_package": _HELD, **row}
            stream.write(json.dumps(full) + "\n")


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


class TestTheStoreKeepsTheBookedPackage(unittest.TestCase):
    def test_rows_naming_the_held_id_are_not_a_lost_record(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            catalog = root / "data" / "catalog"
            catalog.mkdir(parents=True)
            record = {
                "id": _RECORD, "kind": "repair", "outcome": None, "issues": [1183, 1184],
                "lane": "heavy", "initial_conditions": "NA", "procedure": "NA",
                "test_and_inspection": "NA", "system_restoration": "NA", "oqe": [],
                "alterations": [], "departures": [],
            }  # fmt: skip
            for kind, entries in (
                ("families", []), ("outcomes", []), ("reqs", []), ("externals", []),
                ("work_packages", [record]), ("orders", []),
            ):  # fmt: skip
                text = json.dumps({"_doc": "Fixture.", kind: entries})
                (catalog / f"{kind}.json").write_text(text, encoding="utf-8")
            (root / ".gzkit").mkdir()
            _rows(root / ".gzkit" / "ledger.jsonl")
            lost = [e.message for e in audit_catalog(root) if "no record" in e.message]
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
