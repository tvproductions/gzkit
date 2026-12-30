"""A catalog save's finish on the ledger: every verb, a failed write and its resume (REQ-0028)."""

import json
from pathlib import Path
from typing import TYPE_CHECKING, Any

from gzkit.catalog_ledger import catalog_writes
from gzkit.ledger import Ledger
from gzkit.traceability import covers
from tests.commands.test_catalog_admit import _CATALOG, _LEDGER, _admission, _drop, _rows
from tests.commands.test_catalog_edit import _FIRST, _OUT, _PACKAGE, _SPEC, _WHO, _EditCase
from tests.test_order_ledger_landed import _commit

if TYPE_CHECKING:
    from collections.abc import Callable

_REQ = "REQ-0028-write-finish-recorded"
_FINISH = "catalog_write_finished"


def _all_rows() -> list[dict[str, Any]]:
    """Read the ledger, less each save's own rows (REQ-0035), which are neither act nor finish."""
    rows = [json.loads(line) for line in _LEDGER.read_text(encoding="utf-8").splitlines() if line]
    return [row for row in rows if not row["event"].startswith("catalog_file_sav")]


class FinishTests(_EditCase):
    """Each verb that writes the outcome or requirement store."""

    def _admit(self) -> tuple[str, ...]:
        return ("catalog", "admit", *_admission("later", reqs=self.drafts("fourth")))

    def _req(self) -> tuple[str, ...]:
        draft = ("--slug", "fourth", "--statement", "It holds.", "--criterion", "s|o|e")
        return ("catalog", "req", "--outcome", _OUT, *draft, "--kind", "BEHAVIOR")

    def _approve(self) -> tuple[str, ...]:
        self.gz("catalog", "transition", _OUT, "--to", "designing", "--operator-text", "Go.")
        named = ("--specification", _SPEC, "--attestor", "g0", "--operator-text", "I approve it.")
        return ("catalog", "approve", _OUT, *named)

    def _edit(self) -> tuple[str, ...]:
        return ("catalog", "edit", _FIRST, "--field", "statement", "--value", "Clearer.", *_WHO)

    def _withdraw(self) -> tuple[str, ...]:
        named = ("--attestor", "g0", "--operator-text", "Drop it.")
        return ("catalog", "withdraw", _OUT, *named)

    def _repair(self) -> tuple[str, ...]:
        self.repair()
        words = ("--slug", "again", "--statement", "It imports.", "--criterion", "s|o|e")
        return (
            "wp",
            "req",
            "new",
            _PACKAGE,
            *words,
            "--kind",
            "BEHAVIOR",
            "--problem-report",
            "1301",
        )

    def verbs(self) -> list[tuple[Callable[[], tuple[str, ...]], str, list[str], tuple[str, ...]]]:
        """Return each verb: its call, the file it writes last, its records and its resume."""
        later, fourth = "OUT-0003-later", "REQ-0004-fourth"
        again = "REQ-0005-again"
        return [
            (self._admit, "reqs", [later, fourth], ("catalog", "admit", "--resume", later)),
            (self._req, "reqs", [fourth], ("catalog", "req", "--resume", fourth)),
            (self._approve, "outcomes", [_OUT], ("catalog", "approve", _OUT, "--resume")),
            (self._edit, "reqs", [_FIRST], ("catalog", "edit", _FIRST, "--resume")),
            (self._withdraw, "outcomes", [_OUT], ("catalog", "withdraw", _OUT, "--resume")),
            (self._repair, "reqs", [again], ("wp", "req", "new", _PACKAGE, "--resume", again)),
        ]

    @covers(_REQ)
    def test_every_verb_books_one_finish_after_its_act(self) -> None:
        """Criterion 1."""
        for index in range(len(self.verbs())):
            self.setUp()
            call, _, records, resume = self.verbs()[index]
            with self.subTest(resume=" ".join(resume)):
                # given the verb's call, ready to run
                args = call()
                before = _all_rows()
                # when it books and writes
                self.gz(*args)
                # then its act's rows are followed by one finish naming what it wrote
                *acts, finish = _all_rows()[len(before) :]
                self.assertNotIn(_FINISH, [row["event"] for row in acts])
                self.assertTrue(acts)
                self.assertEqual((finish["event"], finish["records"]), (_FINISH, records))

    @covers(_REQ)
    def test_a_failed_write_books_no_finish_until_its_resume_and_then_one(self) -> None:
        """Criteria 2, 3 and 4."""
        for index in range(len(self.verbs())):
            self.setUp()
            call, store, records, resume = self.verbs()[index]
            with self.subTest(resume=" ".join(resume)):
                # given the verb's file write failing
                args = call()
                before = _all_rows()
                blocker = _CATALOG / f"{store}.json.gz.tmp"
                blocker.mkdir()
                output = self.gz(*args, code=3)
                blocker.rmdir()
                # then the act stands, no finish is booked and the resume is named
                acts = _all_rows()[len(before) :]
                self.assertTrue(acts)
                self.assertNotIn(_FINISH, [row["event"] for row in acts])
                self.assertIn("--resume", output)
                # and the resume books the finish alone, once
                self.gz(*resume)
                (finish,) = _all_rows()[len(before) + len(acts) :]
                self.assertEqual(finish["event"], _FINISH)
                self.assertLessEqual(set(finish["records"]), set(records))
                self.assertIn(records[-1], finish["records"])
                ended = _LEDGER.read_bytes()
                self.gz(*resume)
                self.assertEqual(_LEDGER.read_bytes(), ended)

    @covers(_REQ)
    def test_a_write_that_ended_without_its_finish_is_closed_by_the_resume(self) -> None:
        """Criterion 4: the file was written and the process stopped before the finish."""
        for index in range(len(self.verbs())):
            self.setUp()
            call, _, records, resume = self.verbs()[index]
            with self.subTest(resume=" ".join(resume)):
                self.gz(*call())
                *kept, finish = _LEDGER.read_text(encoding="utf-8").splitlines(keepends=True)
                self.assertIn(_FINISH, finish)
                _LEDGER.write_text("".join(kept), encoding="utf-8")
                self.assertIn("its finish is booked now", self.gz(*resume))
                self.assertEqual(sorted(_rows(_FINISH)[-1]["records"]), sorted(records))
                ended = _LEDGER.read_bytes()
                self.assertNotIn("booked now", self.gz(*resume))
                self.assertEqual(_LEDGER.read_bytes(), ended)

    @covers(_REQ)
    def test_a_renewed_approval_that_changes_no_file_books_its_finish(self) -> None:
        """Criterion 1."""
        self.gz(*self._approve())
        # given a new commit of the same specification file
        _commit(Path.cwd(), _SPEC)
        count = len(_rows(_FINISH))
        self.approve()
        self.assertEqual(len(_rows(_FINISH)), count + 1)
        self.assertEqual(_rows(_FINISH)[-1]["records"], [_OUT])

    @covers(_REQ)
    def test_an_act_before_the_first_finish_reads_as_finished_when_it_was_booked(self) -> None:
        """Criterion 5."""
        # given a ledger whose acts were booked before finishes were
        rows = [row for row in _all_rows() if row["event"] != _FINISH]
        text = "".join(json.dumps(row) + "\n" for row in rows)
        _LEDGER.write_text(text, encoding="utf-8")
        # when one save books the first finish
        self.edit(_FIRST, "statement", "Clearer.")
        # then the old acts read as ended when booked, and none of their rows changed
        writes = catalog_writes(Ledger(_LEDGER))
        old = writes[_OUT][0]
        self.assertEqual(old.ended, old.row.ts)
        self.assertEqual([one.finished is None for one in writes[_FIRST]], [True, False])
        self.assertTrue(_LEDGER.read_text(encoding="utf-8").startswith(text))
        # and a resume of one books nothing
        ended = _LEDGER.read_bytes()
        self.gz("catalog", "admit", "--resume", _OUT)
        self.assertEqual(_LEDGER.read_bytes(), ended)

    @covers(_REQ)
    def test_a_record_restored_after_its_finish_keeps_its_first(self) -> None:
        """Criterion 3: the restore is booked, and the first end stands."""
        first = catalog_writes(Ledger(_LEDGER))[_FIRST][0].ended
        _drop(_FIRST)
        self.gz("catalog", "admit", "--resume", _OUT)
        self.assertEqual(_rows(_FINISH)[-1]["records"], [_FIRST])
        self.assertEqual(catalog_writes(Ledger(Path(_LEDGER)))[_FIRST][0].ended, first)

    @covers(_REQ)
    def test_one_acts_resume_never_finishes_another_acts_failed_write(self) -> None:
        """Criteria 2 and 4: an approval's resume beside an edit the store lacks."""
        # given an approved outcome, and an edit of it whose write failed
        self.gz(*self._approve())
        self.failed_edit(_OUT, "owner", "the crew", store="outcomes")
        count = len(_rows(_FINISH))
        # when the approval is resumed, then nothing is booked and the edit stays unfinished
        self.gz("catalog", "approve", _OUT, "--resume")
        self.assertEqual(len(_rows(_FINISH)), count)
        self.assertIsNone(catalog_writes(Ledger(_LEDGER))[_OUT][-1].ended)
        # and the edit's own resume books it
        self.gz("catalog", "edit", _OUT, "--resume")
        self.assertEqual(len(_rows(_FINISH)), count + 1)
        self.assertIsNotNone(catalog_writes(Ledger(_LEDGER))[_OUT][-1].ended)
