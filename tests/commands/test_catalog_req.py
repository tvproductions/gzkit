"""``gz catalog req``: a catalog REQ admitted into an admitted outcome.

The operator's rulings of 2026-12-20: `catalog_req_admitted` is the event for adding a REQ;
an outcome may enter `queued` with no REQs; recovery writes exactly what was admitted or stops,
and books nothing twice.
"""

import itertools
import json
import re
import unittest
from pathlib import Path
from typing import override

from gzkit.cli import main
from gzkit.governance.trust_audits.catalog import audit_catalog
from gzkit.traceability import covers
from tests.commands.common import CliRunner, _quick_init
from tests.commands.test_catalog_admit import (
    _CATALOG,
    _EXISTING,
    _LEDGER,
    _RESUME,
    _admission,
    _draft,
    _drop,
    _rows,
    _seed,
    _store,
    _UnwrittenCase,
    only_finishes_added,
)
from tests.commands.test_catalog_edit import _correct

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
        blocker = _CATALOG / "reqs.json.gz.tmp"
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
        blocker = _CATALOG / "reqs.json.gz.tmp"
        blocker.mkdir()
        self.gz("req", "--outcome", "OUT-0001", *_REQ, code=3)
        blocker.rmdir()
        changed = _rows("catalog_req_admitted")[0]["record"] | {"statement": "Another."}
        payload = {"_doc": "Fixture reqs.", "reqs": [changed]}
        (_CATALOG / "reqs.json").write_text(json.dumps(payload), encoding="utf-8")
        # when resume runs, by the short form
        output = self.gz("req", "--resume", "REQ-0001", code=3)
        # then the form is not the admitted one, so it is refused and nothing is overwritten
        # (REQ-0023 criterion 3)
        self.assertIn("differs from its last booked form in statement", output)
        self.assertEqual(_store("reqs"), [changed])


class AlteredReqTests(_UnwrittenCase):
    """REQ-0023 criterion 3: the resume never reports a hand-written substitute as finished."""

    _DIFFERS = "REQ-0001-first differs from its last booked form in kind, statement"

    @covers(_RESUME)
    def test_a_resume_refuses_a_req_admitted_with_its_outcome_and_written_by_hand(self) -> None:
        self.first_by_hand(alone=False)
        for name in (self._FIRST, "REQ-0001"):
            with self.subTest(name=name):
                self.assertIn(self._DIFFERS, self.refused("catalog", "req", "--resume", name))

    @covers(_RESUME)
    def test_a_resume_refuses_a_req_admitted_by_itself_and_written_by_hand(self) -> None:
        self.first_by_hand(alone=True)
        self.assertIn(self._DIFFERS, self.refused("catalog", "req", "--resume", self._FIRST))


class MissingRecordTests(_UnwrittenCase):
    """REQ-0023 criterion 7: a resume restores the last booked form, and books nothing."""

    _SECOND, _OTHER = "REQ-0002-second", "OUT-0002-other"

    @override
    def setUp(self) -> None:
        """Admit OUT-0001-intake with two REQs and OUT-0002-other, and edit the first REQ."""
        super().setUp()
        Path("reqs.json").write_text(
            json.dumps([_draft("first"), _draft("second")]), encoding="utf-8"
        )
        self.gz("catalog", "admit", *_admission(reqs="reqs.json"))
        self.gz("catalog", "admit", *_admission("other"))
        self.edit(self._FIRST, "statement", "Clearer.")
        self.edit(self._FIRST, "applies_to", "linux")

    def edit(self, record: str, field: str, value: str) -> None:
        who = ("--editor", "claude-code", "--approver", "g0")
        self.gz("catalog", "edit", record, "--field", field, "--value", value, *who)

    def held(self) -> dict[str, dict[str, object]]:
        return {entry["id"]: entry for kind in ("outcomes", "reqs") for entry in _store(kind)}

    def restored(self, dropped: tuple[str, ...], *resumes: tuple[str, str]) -> None:
        """Drop records by hand, run the resumes, and assert what stood before stands again."""
        stood, ledger = self.held(), _LEDGER.read_bytes()
        _drop(*dropped)
        self.assertEqual(set(stood) - set(self.held()), set(dropped))
        for verb, name in resumes:
            self.assertIn("Restored", self.gz("catalog", verb, "--resume", name))
        self.assertEqual(self.held(), stood)
        only_finishes_added(self, ledger)
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_RESUME)
    def test_a_requirement_never_edited_is_restored_exactly_as_admitted(self) -> None:
        for verb, name in (("req", self._SECOND), ("admit", self._OUT)):
            with self.subTest(verb=verb):
                self.restored((self._SECOND,), (verb, name))
                admitted = {row["req"]: row["record"] for row in _rows("catalog_req_admitted")}
                self.assertEqual(self.held()[self._SECOND], admitted[self._SECOND])

    @covers(_RESUME)
    def test_a_requirement_edited_then_deleted_is_restored_in_its_last_booked_form(self) -> None:
        for verb, name in (("req", self._FIRST), ("admit", self._OUT)):
            with self.subTest(verb=verb):
                self.restored((self._FIRST,), (verb, name))
                first = self.held()[self._FIRST]
                self.assertEqual(
                    (first["statement"], first["applies_to"], first["revision"]),
                    ("Clearer.", ["linux"], 2),
                )

    @covers(_RESUME)
    def test_both_missing_at_once_are_restored_by_one_resume_or_by_each_ones_own(self) -> None:
        both = (self._FIRST, self._SECOND)
        self.restored(both, ("admit", self._OUT))
        for order in (both, both[::-1]):
            with self.subTest(order=order):
                self.restored(both, *(("req", name) for name in order))

    @covers(_RESUME)
    def test_one_admitted_by_itself_edited_then_deleted_is_restored_too(self) -> None:
        self.gz("catalog", "req", "--outcome", self._OUT, *_REQ)
        lone = "REQ-0003-books-first"
        self.edit(lone, "statement", "Clearer.")
        for verb, name in (("req", lone), ("admit", self._OUT)):
            with self.subTest(verb=verb):
                self.restored((lone,), (verb, name))
                self.assertEqual(self.held()[lone]["revision"], 2)

    @covers(_RESUME)
    def test_a_requirement_moved_then_deleted_is_restored_in_the_outcome_it_moved_to(self) -> None:
        self.edit(self._FIRST, "member_of", self._OTHER)
        for verb, name in (("req", self._FIRST), ("admit", self._OUT)):
            with self.subTest(verb=verb):
                self.restored((self._FIRST,), (verb, name))
                self.assertEqual(self.held()[self._FIRST]["member_of"], self._OTHER)

    @covers(_RESUME)
    def test_an_outcome_edited_then_deleted_is_restored_in_its_last_booked_form(self) -> None:
        self.edit(self._OUT, "owner", "the crew")
        self.restored((self._OUT,), ("admit", self._OUT))
        self.assertEqual(self.held()[self._OUT]["owner"], "the crew")
        self.restored((self._OUT, self._FIRST, self._SECOND), ("admit", self._OUT))

    @covers(_RESUME)
    def test_two_outcomes_missing_at_once_are_each_restored_by_their_own_resume(self) -> None:
        self.edit(self._FIRST, "member_of", self._OTHER)
        both = (self._OUT, self._OTHER)
        for order in (both, both[::-1]):
            with self.subTest(order=order):
                self.restored(both, *(("admit", name) for name in order))

    def assert_the_named_resumes_restore(self, *dropped: str) -> None:
        """Drop the records, then run each resume the check names, in the order it names them."""
        stood = self.held()
        _drop(*dropped)
        found = self.gz("validate", "--catalog", code=3)
        # one resume may finish two admissions, and is then named for each
        named = list(dict.fromkeys(re.findall(r"catalog (admit|req) --resume ([\w-]+)", found)))
        self.assertTrue(named)
        self.put_back(stood)
        self.restored(dropped, *named)
        # and in every other order too: none waits on another
        for order in itertools.permutations(named):
            with self.subTest(order=order):
                self.restored(dropped, *order)

    def put_back(self, records: dict[str, dict[str, object]]) -> None:
        """Write *records* as the store's own, in order."""
        for kind, prefix in (("outcomes", "OUT-"), ("reqs", "REQ-")):
            path = _CATALOG / f"{kind}.json"
            payload = json.loads(path.read_text(encoding="utf-8"))
            payload[kind] = [entry for name, entry in records.items() if name.startswith(prefix)]
            path.write_text(json.dumps(payload), encoding="utf-8")

    def third(self) -> str:
        """Admit a third requirement into the other outcome, and move it to the first."""
        self.gz("catalog", "req", "--outcome", self._OTHER, *_REQ)
        third = "REQ-0003-books-first"
        self.edit(third, "member_of", self._OUT)
        return third

    @covers(_RESUME)
    def test_records_missing_together_that_point_at_each_other_are_all_restored(self) -> None:
        """One outcome relies on the other, whose requirement moved to the first."""
        third = self.third()
        self.edit(self._OUT, "depends_on", self._OTHER)
        self.assert_the_named_resumes_restore(self._OUT, self._OTHER, third)

    @covers(_RESUME)
    def test_two_requirements_that_swapped_outcomes_are_restored_with_them(self) -> None:
        third = self.third()
        self.edit(self._FIRST, "member_of", self._OTHER)
        self.assert_the_named_resumes_restore(self._OUT, self._OTHER, self._FIRST, third)

    @covers(_RESUME)
    def test_a_reference_to_what_the_ledger_does_not_hold_is_refused(self) -> None:
        """The outcome each points at was never admitted, once its admission is voided."""
        self.edit(self._OUT, "depends_on", self._OTHER)
        self.edit(self._SECOND, "member_of", self._OTHER)
        _drop(self._OUT, self._OTHER, self._SECOND)
        _correct("outcome_transitioned", self._OTHER, "void")
        for verb, name, named in (
            ("req", self._SECOND, f"{self._SECOND} -> {self._OTHER}"),
            ("admit", self._OUT, f"RQW1.1 -> {self._OTHER}"),
        ):
            with self.subTest(verb=verb):
                self.assertIn(named, self.refused("catalog", verb, "--resume", name))


if __name__ == "__main__":
    unittest.main()
