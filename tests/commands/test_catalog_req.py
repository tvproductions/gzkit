"""``gz catalog req``: a catalog REQ admitted into an admitted outcome (RP-11 Path 1).

The operator's rulings of 2026-12-20: `catalog_req_admitted` is the event for adding a REQ;
an outcome may enter `queued` with no REQs; recovery writes exactly what was admitted or stops,
and books nothing twice.
"""

import json
import unittest
from pathlib import Path
from typing import override

from gzkit.cli import main
from gzkit.governance.trust_audits.catalog import audit_catalog
from tests.commands.common import CliRunner, _quick_init
from tests.commands.test_catalog_admit import _CATALOG, _EXISTING, _admission, _rows, _seed, _store

_REQ = ["--slug", "books-first", "--statement", "An admission books before it writes."]
_REQ += ["--criterion", "a failed write|the rows stay booked|the ledger", "--kind", "BEHAVIOR"]


class _Case(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.runner = CliRunner()
        self.enterContext(self.runner.isolated_filesystem())
        _quick_init()

    def gz(self, verb: str, *args: str, code: int = 0) -> str:
        result = self.runner.invoke(main, ["catalog", verb, *args])
        self.assertEqual(result.exit_code, code, result.output)
        return " ".join(result.output.split())


class CatalogReqTests(_Case):
    def test_a_req_is_admitted_into_an_outcome_admitted_with_none(self) -> None:
        # given an outcome admitted with no REQ
        _seed()
        self.gz("admit", *_admission())
        # when a REQ is admitted into it by its short form
        self.gz("req", "--outcome", "OUT-0001", *_REQ)
        # then the store holds it at revision 1, a member, booked as admitted; the catalog passes
        (req,) = _store("reqs")
        self.assertEqual((req["id"], req["member_of"]), ("REQ-0001-books-first", "OUT-0001-intake"))
        self.assertEqual(req["revision"], 1)
        (row,) = _rows("catalog_req_admitted")
        self.assertEqual(row["record"], req)
        self.assertEqual(audit_catalog(Path.cwd()), [])

    def test_an_outcome_unheld_exits_1_and_one_never_admitted_exits_3(self) -> None:
        # given an outcome written into the store by hand, never admitted
        _seed(outcomes=[_EXISTING])
        # when a REQ names an outcome the store does not hold
        self.gz("req", "--outcome", "OUT-0009", *_REQ, code=1)
        # when a REQ names the outcome never admitted
        self.gz("req", "--outcome", "OUT-0001", *_REQ, code=3)
        # then nothing is booked or written
        self.assertEqual(_rows("catalog_req_admitted"), [])
        self.assertEqual(_store("reqs"), [])

    def test_a_missing_flag_or_a_mixed_resume_exits_1(self) -> None:
        # given an admitted outcome
        _seed()
        self.gz("admit", *_admission())
        # when a REQ lacks its criterion, or a resume carries a REQ flag
        self.gz("req", "--outcome", "OUT-0001", "--slug", "x", code=1)
        self.gz("req", "--resume", "REQ-0001-x", "--kind", "BEHAVIOR", code=1)
        # then nothing is booked
        self.assertEqual(_rows("catalog_req_admitted"), [])


class CatalogReqRecoveryTests(_Case):
    def test_a_failed_store_write_is_finished_by_resume_and_blocks_new_work(self) -> None:
        # given an admitted outcome and a REQ whose store write fails
        _seed()
        self.gz("admit", *_admission())
        blocker = _CATALOG / "reqs.json.tmp"
        blocker.mkdir()
        output = self.gz("req", "--outcome", "OUT-0001", *_REQ, code=3)
        # then it is booked, not written, and resume is named
        self.assertIn("--resume REQ-0001-books-first", output)
        self.assertEqual(_store("reqs"), [])
        # when another REQ is admitted while it is unfinished
        blocker.rmdir()
        self.gz("req", "--outcome", "OUT-0001", *_REQ, code=3)
        # then it is refused: nothing new is booked
        self.assertEqual(len(_rows("catalog_req_admitted")), 1)
        # when resume runs, twice
        self.gz("req", "--resume", "REQ-0001-books-first")
        self.gz("req", "--resume", "REQ-0001-books-first")
        # then the record is written once, exactly as admitted, and nothing is booked
        self.assertEqual(_store("reqs"), [_rows("catalog_req_admitted")[0]["record"]])
        self.assertEqual(len(_rows("catalog_req_admitted")), 1)
        self.assertEqual(audit_catalog(Path.cwd()), [])

    def test_a_resume_over_a_record_already_standing_writes_nothing(self) -> None:
        # given a REQ whose write failed and whose id was then written by hand
        _seed()
        self.gz("admit", *_admission())
        blocker = _CATALOG / "reqs.json.tmp"
        blocker.mkdir()
        self.gz("req", "--outcome", "OUT-0001", *_REQ, code=3)
        blocker.rmdir()
        changed = _rows("catalog_req_admitted")[0]["record"] | {"statement": "Another."}
        payload = {"_doc": "Fixture reqs.", "reqs": [changed]}
        (_CATALOG / "reqs.json").write_text(json.dumps(payload), encoding="utf-8")
        # when resume runs, by the short form
        output = self.gz("req", "--resume", "REQ-0001", code=0)
        # then the id stands, so the admission is finished and nothing is overwritten
        self.assertIn("finished", output)
        self.assertEqual(_store("reqs"), [changed])


if __name__ == "__main__":
    unittest.main()
