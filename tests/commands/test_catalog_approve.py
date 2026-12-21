"""``gz catalog approve``: the operator's approval of an outcome's specification (RP-11 Path 1).

Requirements model § 13.6 correction 2 and the event's shape ruled 2026-12-17: the ledger
records the approved document's commit and the exact REQ set, at least one (operator,
2026-12-20); the first approval moves `designing` into `specified`, a renewal books the
approval alone; the approval is booked before the `specification` field, and `--resume` writes
the field from it, booking nothing (operator, 2026-12-20: "The approval recovery is approved as
drafted.").
"""

import json
import subprocess
import unittest
from pathlib import Path
from typing import override

from gzkit.cli import main
from gzkit.governance.trust_audits.catalog import audit_catalog
from tests.commands.common import CliRunner, _init_git_repo, _isolated_git_env, _quick_init
from tests.commands.test_catalog_admit import _CATALOG, _admission, _rows, _seed, _store

_SPEC = "docs/design/outcomes/OUT-0001-intake.md"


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


class _Case(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.runner = CliRunner()
        self.enterContext(self.runner.isolated_filesystem())
        _quick_init()
        _seed()
        Path(_SPEC).parent.mkdir(parents=True)
        _init_git_repo(Path.cwd(), seed_file=_SPEC)
        self.spec_commit = _git("log", "-1", "--format=%H", "--", _SPEC)

    def gz(self, *args: str, code: int = 0) -> str:
        result = self.runner.invoke(main, ["catalog", *args])
        self.assertEqual(result.exit_code, code, result.output)
        return " ".join(result.output.split())

    def designing(self, *, with_req: bool = True) -> None:
        if with_req:
            draft = {
                "slug": "first",
                "statement": "It holds.",
                "criteria": [{"state_or_input": "s", "required_outcome": "o", "evidence": "e"}],
                "kind": "BEHAVIOR",
                "significant": False,
            }
            Path("reqs.json").write_text(json.dumps([draft]), encoding="utf-8")
        self.gz("admit", *_admission(reqs="reqs.json" if with_req else None))
        self.gz("transition", "OUT-0001", "--to", "designing", "--operator-text", "Specify it.")

    def approve(self, *extra: str, code: int = 0) -> str:
        args = ("approve", "OUT-0001", "--specification", _SPEC, "--attestor", "g0")
        return self.gz(*args, "--operator-text", "I approve it.", *extra, code=code)


class ApproveTests(_Case):
    def test_a_first_approval_records_the_commit_and_req_set_and_moves_into_specified(self) -> None:
        # given a designing outcome with one REQ and its committed specification
        self.designing()
        # when the operator approves it
        self.approve()
        # then the approval names the document's commit, the REQ at its revision and the
        # words; the move into specified cites it; the field holds the path; the catalog passes
        (approval,) = _rows("outcome_specification_approved")
        self.assertEqual(approval["commit"], self.spec_commit)
        self.assertEqual(approval["reqs"], ["REQ-0001-first@1"])
        self.assertEqual(approval["operator_text"], "I approve it.")
        move = _rows("outcome_transitioned")[-1]
        self.assertEqual((move["from_state"], move["to_state"]), ("designing", "specified"))
        self.assertEqual(_store("outcomes")[0]["specification"], _SPEC)
        self.assertEqual(audit_catalog(Path.cwd()), [])

    def test_an_outcome_with_no_req_is_not_approved(self) -> None:
        # given a designing outcome admitted with no REQ
        self.designing(with_req=False)
        # when the operator approves it
        output = self.approve(code=3)
        # then it is refused and nothing is booked or written
        self.assertIn("at least one REQ", output)
        self.assertEqual(_rows("outcome_specification_approved"), [])
        self.assertIsNone(_store("outcomes")[0]["specification"])

    def test_a_specification_changed_since_its_commit_is_refused(self) -> None:
        # given a designing outcome whose specification was edited after its commit
        self.designing()
        Path(_SPEC).write_text("edited\n", encoding="utf-8")
        # when the operator approves it
        self.approve(code=3)
        # then nothing is booked
        self.assertEqual(_rows("outcome_specification_approved"), [])

    def test_a_renewal_after_a_new_req_books_the_approval_alone(self) -> None:
        # given an approved outcome that then takes a second REQ
        self.designing()
        self.approve()
        self.gz(
            "req", "--outcome", "OUT-0001", "--slug", "second", "--statement", "Also.",
            "--criterion", "s|o|e", "--kind", "BEHAVIOR",
        )  # fmt: skip
        # when it is approved again, and once more unchanged
        self.approve()
        self.approve(code=3)
        # then one renewal is booked, naming both REQs, and the state stays specified
        approvals = _rows("outcome_specification_approved")
        self.assertEqual(len(approvals), 2)
        self.assertEqual(approvals[-1]["reqs"], ["REQ-0001-first@1", "REQ-0002-second@1"])
        self.assertEqual(_rows("outcome_transitioned")[-1]["to_state"], "specified")

    def test_a_missing_flag_or_a_mixed_resume_exits_1(self) -> None:
        # given a designing outcome
        self.designing()
        # when an approval lacks its words, or a resume carries the attestor
        self.gz("approve", "OUT-0001", "--specification", _SPEC, "--attestor", "g0", code=1)
        self.gz("approve", "OUT-0001", "--resume", "--attestor", "g0", code=1)
        # then nothing is booked
        self.assertEqual(_rows("outcome_specification_approved"), [])


class ApproveRecoveryTests(_Case):
    def test_a_failed_field_write_is_finished_by_resume_booking_nothing(self) -> None:
        # given a designing outcome whose specification field write fails after the booking
        self.designing()
        blocker = _CATALOG / "outcomes.json.tmp"
        blocker.mkdir()
        output = self.approve(code=3)
        # then the approval and the move are booked, the field is not, and resume is named
        self.assertIn("--resume", output)
        self.assertEqual(len(_rows("outcome_specification_approved")), 1)
        self.assertIsNone(_store("outcomes")[0]["specification"])
        self.assertNotEqual(audit_catalog(Path.cwd()), [])
        # when the blocker is cleared and resume runs, twice
        blocker.rmdir()
        self.gz("approve", "OUT-0001", "--resume")
        self.gz("approve", "OUT-0001", "--resume")
        # then the field holds the approval's path, and nothing more is booked
        self.assertEqual(_store("outcomes")[0]["specification"], _SPEC)
        self.assertEqual(len(_rows("outcome_specification_approved")), 1)
        self.assertEqual(audit_catalog(Path.cwd()), [])


if __name__ == "__main__":
    unittest.main()
