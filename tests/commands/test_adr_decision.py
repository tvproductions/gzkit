"""``gz adr new|revise|approve|retire|show``: the classic ADR (operator, 2026-12-22).

The classic ADR rulings of 2026-11-08: one decision per record, an edition made Current only
by the operator's approval of that identified, committed edition; retirement records its
reason and replacement; a different choice is a new ADR. The ledger is the record and the
edition's frontmatter mirrors it, written after the booking.
"""

import json
import subprocess
import unittest
from pathlib import Path
from typing import Any, override

from gzkit.cli import main
from gzkit.models.decision import read_editions
from tests.commands.common import CliRunner, _init_git_repo, _isolated_git_env, _quick_init

_LEDGER = Path(".gzkit/ledger.jsonl")
_FIRST = "docs/design/decisions/ADR-0001-001-ledger-first.md"


def _git(*args: str) -> str:
    return subprocess.run(  # noqa: S603 -- git argv this test builds
        ["git", *args],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=_isolated_git_env(),
    ).stdout.strip()


def _rows(event: str) -> list[dict[str, Any]]:
    lines = _LEDGER.read_text(encoding="utf-8").splitlines()
    return [row for row in map(json.loads, filter(None, lines)) if row.get("event") == event]


def _fields(path: str) -> dict[str, str]:
    (edition,) = [e for e in read_editions(Path.cwd()) if e.path == path]
    return edition.fields


class _Case(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.runner = CliRunner()
        self.enterContext(self.runner.isolated_filesystem())
        _quick_init()
        _init_git_repo(Path.cwd())

    def gz(self, *args: str, code: int = 0) -> str:
        result = self.runner.invoke(main, ["adr", *args])
        self.assertEqual(result.exit_code, code, result.output)
        return " ".join(result.output.split())

    def commit(self) -> None:
        _git("add", "-A")
        _git("commit", "-q", "-m", "edition")

    def new(self, slug: str = "ledger-first") -> None:
        self.gz("new", "--title", "Ledger first", "--slug", slug)

    def approve(self, decision: str = "ADR-0001", code: int = 0) -> str:
        args = ("approve", decision, "--edition", "001", "--attestor", "g0")
        return self.gz(*args, "--operator-text", "approve edition 001", code=code)


class NewTests(_Case):
    def test_a_new_decision_takes_the_next_number_and_starts_proposed(self) -> None:
        # given one decision already on disk
        self.new()
        # when a second is written
        self.new("second-choice")
        # then it is ADR-0002's first edition, proposed, with the classic sections
        (second,) = [e for e in read_editions(Path.cwd()) if e.short == "ADR-0002"]
        self.assertEqual((second.decision, second.edition), ("ADR-0002-second-choice", 1))
        self.assertEqual(second.field("state"), "proposed")
        for section in ("## Scope", "## Context", "## Alternatives", "## Decision and rationale"):
            self.assertIn(section, second.body)

    def test_a_slug_opening_with_a_digit_is_refused_and_writes_nothing(self) -> None:
        # given no decision on disk
        # when one is written with a slug opening with a digit
        self.gz("new", "--title", "Bad", "--slug", "1-bad", code=1)
        # then nothing is written
        self.assertEqual(read_editions(Path.cwd()), [])


class ApproveTests(_Case):
    def test_approval_of_a_committed_edition_makes_it_current_and_mirrors_the_ledger(self) -> None:
        # given a committed first edition
        self.new()
        self.commit()
        # when the operator approves it
        self.approve()
        # then one approval names the edition, its commit and its body's hash, and the
        # edition's frontmatter mirrors it, its approval_ref the booked row's own ts
        (row,) = _rows("adr_edition_approved")
        self.assertEqual((row["id"], row["edition"]), ("ADR-0001-ledger-first", "ADR-0001-001"))
        self.assertEqual(row["commit"], _git("log", "-1", "--format=%H", "--", _FIRST))
        fields = _fields(_FIRST)
        self.assertEqual((fields["state"], fields["approved_by"]), ("Current", "g0"))
        self.assertEqual(fields["approval_ref"], f"adr_edition_approved@{row['ts']}")

    def test_an_uncommitted_edition_is_refused_and_nothing_is_booked(self) -> None:
        # given a first edition never committed
        self.new()
        # when the operator approves it
        self.approve(code=3)
        # then nothing is booked and the edition stays proposed
        self.assertFalse(_LEDGER.is_file() and _rows("adr_edition_approved"))
        self.assertEqual(_fields(_FIRST)["state"], "proposed")

    def test_an_edition_the_decision_lacks_is_refused(self) -> None:
        # given a committed first edition
        self.new()
        self.commit()
        # when edition 002 is approved
        args = ("approve", "ADR-0001", "--edition", "002", "--attestor", "g0")
        self.gz(*args, "--operator-text", "approve", code=1)
        # then nothing is booked
        self.assertFalse(_LEDGER.is_file() and _rows("adr_edition_approved"))

    def test_resume_rewrites_the_mirror_from_the_ledger_and_books_nothing(self) -> None:
        # given an approved edition whose frontmatter was later reset by hand
        self.new()
        self.commit()
        self.approve()
        text = Path(_FIRST).read_text(encoding="utf-8").replace("state: Current", "state: x")
        Path(_FIRST).write_text(text, encoding="utf-8")
        # when the approval is resumed
        self.gz("approve", "ADR-0001", "--resume")
        # then the mirror reads Current again and one approval stands
        self.assertEqual(_fields(_FIRST)["state"], "Current")
        self.assertEqual(len(_rows("adr_edition_approved")), 1)


class RepeatTests(_Case):
    def test_an_approval_identical_to_the_one_in_force_is_refused(self) -> None:
        # given an approved, unchanged first edition
        self.new()
        self.commit()
        self.approve()
        # when the same edition at the same commit is approved again
        self.approve(code=3)
        # then one approval stands
        self.assertEqual(len(_rows("adr_edition_approved")), 1)

    def test_every_edition_mirrors_a_retirement(self) -> None:
        # given an approved decision with a second edition
        self.new()
        self.commit()
        self.approve()
        self.gz("revise", "ADR-0001")
        # when it is retired
        self.gz("retire", "ADR-0001", "--reason", "r", "--attestor", "g0", "--operator-text", "go")
        # then both editions read Retired
        states = {e.reference: e.field("state") for e in read_editions(Path.cwd())}
        self.assertEqual(states, {"ADR-0001-001": "Retired", "ADR-0001-002": "Retired"})


class ReviseTests(_Case):
    def test_a_revision_writes_the_next_edition_with_the_same_body(self) -> None:
        # given an approved first edition
        self.new()
        self.commit()
        self.approve()
        # when it is revised
        self.gz("revise", "ADR-0001")
        # then edition 002 carries the body and the approval, its revision 2
        first, second = read_editions(Path.cwd())
        self.assertEqual((second.edition, second.field("revision")), (2, "2"))
        self.assertEqual(second.body, first.body)
        self.assertEqual(second.field("approved_revision"), "1")


class RetireTests(_Case):
    def test_retirement_records_the_reason_and_replacement_and_blocks_revision(self) -> None:
        # given two decisions on disk
        self.new()
        self.new("second-choice")
        # when the first is retired, replaced by the second
        args = ("retire", "ADR-0001", "--reason", "Superseded.", "--replaced-by", "ADR-0002")
        self.gz(*args, "--attestor", "g0", "--operator-text", "retire it")
        # then the retirement names the replacement's full id, the mirror reads Retired, and
        # the decision takes no new edition
        (row,) = _rows("adr_retired")
        self.assertEqual(row["replaced_by"], "ADR-0002-second-choice")
        self.assertEqual(_fields(_FIRST)["state"], "Retired")
        self.gz("revise", "ADR-0001", code=3)

    def test_a_second_retirement_is_refused(self) -> None:
        # given a retired decision
        self.new()
        retire = ("retire", "ADR-0001", "--reason", "r", "--attestor", "g0")
        self.gz(*retire, "--operator-text", "retire it")
        # when it is retired again
        self.gz(*retire, "--operator-text", "again", code=3)
        # then one retirement stands
        self.assertEqual(len(_rows("adr_retired")), 1)


class ShowTests(_Case):
    def test_show_reads_the_state_from_the_ledger_and_lists_the_editions(self) -> None:
        # given an approved, revised decision
        self.new()
        self.commit()
        self.approve()
        self.gz("revise", "ADR-0001")
        # when it is shown as JSON
        payload = json.loads(self.runner.invoke(main, ["adr", "show", "ADR-0001", "--json"]).output)
        # then the state is Current, edition 001 approved, both editions listed, no ASR
        self.assertEqual(
            (payload["state"], payload["approved_edition"]), ("Current", "ADR-0001-001")
        )
        self.assertEqual(
            [e["edition"] for e in payload["editions"]], ["ADR-0001-001", "ADR-0001-002"]
        )
        self.assertEqual(payload["asrs"], [])

    def test_an_unknown_decision_exits_1(self) -> None:
        # given no decision on disk
        # when ADR-0009 is shown
        # then it exits 1
        self.gz("show", "ADR-0009", code=1)


if __name__ == "__main__":
    unittest.main()
