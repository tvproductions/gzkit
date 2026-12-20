"""``gz wp req new``: RP-12 O2 task 2.

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: `gz wp req new
<WP-id>` writes one repair REQ with the next `REQ-nnnn-<slug>`, held on that package,
carrying its statement, criteria, kind and problem report, and refuses a package
not of `kind: repair` and an issue the package does not carry (ruling 48); the
REQ lives in `data/catalog/reqs.json` beside the catalog's (ruling 45). A refusal
exits 3 and writes nothing; an unknown package exits 1. The slug is the caller's, as for
`gz wp order new`, since the store's one sequence takes the identifier module's form
(requirements model § 13.2; contract § Rulings of 2026-12-08, operator "A").
"""

import json
import unittest
from pathlib import Path
from typing import Any, override
from unittest.mock import patch

from gzkit.cli import main
from gzkit.governance.trust_audits.catalog import audit_catalog
from tests.commands.common import CliRunner, _quick_init
from tests.commands.test_wp_order import _OUTCOME, _package
from tests.test_order_ledger import _raised

_CATALOG_REQ = {
    "id": "REQ-0004-resume",
    "specialization": "catalog",
    "member_of": "OUT-0011-ses1-1",
    "statement": "A resumed session names its predecessor.",
    "criteria": [{"state_or_input": "a handoff", "required_outcome": "named", "evidence": "t"}],
    "kind": "BEHAVIOR",
    "revision": 1,
    "derives_from": [],
    "applies_to": [],
    "significant": False,
    "decided_by": None,
}
_CRITERION = "the hook is generated|it imports a public name|the import ratchet test"


def _seed_catalog() -> None:
    catalog = Path("data") / "catalog"
    catalog.mkdir(parents=True, exist_ok=True)
    family = {"code": "SES", "band": "product", "name": "Session", "scope": "One."}
    packages = [
        _package("RP-0001-stamp", "repair", [1301]),
        _package("WP-0002-resume", "work", []),
        _package("RP-0003-idle", "repair", [1302]),
    ]
    for kind, entries in (
        ("families", [family]),
        (
            "capabilities",
            [
                {
                    "code": "SES1",
                    "family": "SES",
                    "name": "Session resume",
                    "scope": "One.",
                    "retired": False,
                }
            ],
        ),
        ("outcomes", [_OUTCOME]),
        ("reqs", [_CATALOG_REQ]),
        ("externals", []),
        ("work_packages", packages),
        ("orders", []),
        ("return_to_service", []),
    ):
        text = json.dumps({"_doc": "Fixture catalog.", kind: entries})
        (catalog / f"{kind}.json").write_text(text, encoding="utf-8")


def _reqs() -> list[dict[str, Any]]:
    text = (Path("data") / "catalog" / "reqs.json").read_text(encoding="utf-8")
    return json.loads(text)["reqs"]


def _void(subject: dict[str, Any]) -> None:
    """Append the correction voiding ``subject``, as `gz ledger correct` books it."""
    void = {
        "schema": "gzkit.ledger.v1", "event": "ledger_event_corrected",
        "id": subject["id"], "ts": "2099-01-01T00:00:00+00:00",
        "subject_event": subject["event"], "subject_id": subject["id"],
        "subject_ts": subject["ts"], "disposition": "void", "cause": "agent-error",
        "attestor": "g0", "reason": "booked in error",
    }  # fmt: skip
    with (Path(".gzkit") / "ledger.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(void) + "\n")


class _ReqCase(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.runner = CliRunner()
        self.enterContext(self.runner.isolated_filesystem())
        _quick_init()
        _seed_catalog()
        result = self.runner.invoke(
            main, ["wp", "initiate", "RP-0001-stamp", "--operator-text", "open it"]
        )
        self.assertEqual(result.exit_code, 0, result.output)

    def gz(self, *args: str, code: int = 0) -> str:
        result = self.runner.invoke(main, ["wp", "req", *args])
        self.assertEqual(result.exit_code, code, result.output)
        # The console wraps long lines; a refusal's words are read unwrapped.
        return result.output if code == 0 else " ".join(result.output.split())

    def new(self, *extra: str, package: str = "RP-0001-stamp", code: int = 0) -> str:
        args = ["new", package, "--slug", "import", "--statement", "The generator imports."]
        args += ["--criterion", _CRITERION, "--kind", "BEHAVIOR", "--problem-report", "1301"]
        return self.gz(*args, *extra, code=code)


class ReqNewTests(_ReqCase):
    def test_json_mode_prints_the_req_record(self) -> None:
        # given
        payloads: list[dict[str, Any]] = []
        # when
        raised = _raised(lambda: payloads.append(json.loads(self.new("--json"))))
        # then
        self.assertIsNone(raised)
        self.assertEqual(payloads[0]["id"], _reqs()[-1]["id"])
        self.assertEqual(payloads[0]["held_on"], "RP-0001-stamp")

    def test_human_mode_prints_the_line_the_manpage_shows(self) -> None:
        # output-contract: docs/user/manpages/wp-req-new.md's example is the verb's output.
        # given the fixture's repair package RP-0001-stamp
        # when
        lines = self.new().splitlines()
        # then
        self.assertEqual(lines, ["Wrote REQ-0005-import, a repair REQ held on RP-0001-stamp."])

    def test_new_writes_a_repair_req_past_the_highest_id_and_the_store_passes(self) -> None:
        self.new("--aligns-to", "REQ-0004-resume")
        _, written = _reqs()
        self.assertEqual(written["id"], "REQ-0005-import")
        self.assertEqual(written["specialization"], "repair")
        self.assertEqual(written["held_on"], "RP-0001-stamp")
        self.assertEqual(written["problem_report"], 1301)
        self.assertEqual(written["aligns_to"], "REQ-0004-resume")
        self.assertEqual(written["revision"], 1)
        self.assertEqual(written["criteria"][0]["required_outcome"], "it imports a public name")
        self.assertEqual([e for e in audit_catalog(Path.cwd()) if e.field == "reqs"], [])

    def test_a_new_req_may_supersede_one_the_store_holds(self) -> None:
        """Ruling 31: a change to the obligation is a new REQ carrying `supersedes`."""
        self.new()
        self.new("--supersedes", "REQ-0005-import")
        self.assertEqual(_reqs()[-1]["supersedes"], "REQ-0005-import")
        self.assertIsNone(_reqs()[1]["supersedes"])

    def test_a_delivery_package_takes_no_repair_req(self) -> None:
        output = self.new(package="WP-0002-resume", code=3)
        self.assertIn("work package", output)
        self.assertEqual(len(_reqs()), 1)

    def test_an_issue_the_package_does_not_carry_is_refused(self) -> None:
        args = [
            "new",
            "RP-0001-stamp",
            "--slug",
            "x",
            "--statement",
            "S.",
            "--criterion",
            _CRITERION,
        ]
        output = self.gz(*args, "--kind", "SUPPORT", "--problem-report", "7", code=3)
        self.assertIn("#7", output)
        self.assertEqual(len(_reqs()), 1)

    def test_a_package_not_open_takes_no_req(self) -> None:
        """Ruling 2: the package stays open while its REQs are found."""
        args = [
            "new",
            "RP-0003-idle",
            "--slug",
            "x",
            "--statement",
            "S.",
            "--criterion",
            _CRITERION,
        ]
        output = self.gz(*args, "--kind", "SUPPORT", "--problem-report", "1302", code=3)
        self.assertIn("not initiated", output)
        self.assertIn("rulings 2 and 48", output)
        with patch("gzkit.commands.wp_order.work_package_state", return_value="closed"):
            output = self.new(code=3)
        self.assertIn("is closed", output)
        self.assertEqual(len(_reqs()), 1)

    def test_a_repair_req_never_supersedes_a_catalog_req(self) -> None:
        """Ruling 50: superseding a catalog REQ is a remodel, the catalog's path."""
        output = self.new("--supersedes", "REQ-0004-resume", code=3)
        self.assertIn("ruling 50", output)
        self.assertEqual(len(_reqs()), 1)

    def test_an_id_the_ledger_names_is_never_minted_again(self) -> None:
        """Requirements model § 2: an id removed from the file is still booked."""
        self.new()
        path = Path("data") / "catalog" / "reqs.json"
        held = {"_doc": "Fixture catalog.", "reqs": _reqs()[:-1]}
        path.write_text(json.dumps(held), encoding="utf-8")
        proof = {
            "schema": "gzkit.ledger.v1",
            "event": "req_proof_recorded",
            "id": "REQ-0005-import",
            "ts": "2026-11-05T08:00:00+00:00",
            "req": "REQ-0005-import",
            "revision": 1,
            "commit": "abc1234",
            "verdict": "SATISFIED",
            "evidence": "e",
        }
        with (Path(".gzkit") / "ledger.jsonl").open("a", encoding="utf-8") as ledger:
            ledger.write(json.dumps(proof) + "\n")
        self.new()
        self.assertEqual([req["id"] for req in _reqs()], ["REQ-0004-resume", "REQ-0006-import"])

    def test_an_id_only_a_voided_row_names_is_never_minted_again(self) -> None:
        """GHI #1351: a voided row still names its id (RP-12 ruling 176)."""
        proof = {
            "schema": "gzkit.ledger.v1",
            "event": "req_proof_recorded",
            "id": "REQ-0005-import",
            "ts": "2026-11-05T08:00:00+00:00",
            "req": "REQ-0005-import",
            "revision": 1,
            "commit": "abc1234",
            "verdict": "SATISFIED",
            "evidence": "e",
        }
        with (Path(".gzkit") / "ledger.jsonl").open("a", encoding="utf-8") as ledger:
            ledger.write(json.dumps(proof) + "\n")
        _void(proof)
        self.new()
        self.assertEqual([req["id"] for req in _reqs()], ["REQ-0004-resume", "REQ-0006-import"])

    def test_a_store_broken_before_the_call_names_the_validator(self) -> None:
        """The fault is the store's, so the next step is the validator, not the call."""
        self.new()
        reqs = _reqs()
        reqs[-1]["problem_report"] = 999
        path = Path("data") / "catalog" / "reqs.json"
        path.write_text(json.dumps({"_doc": "Fixture catalog.", "reqs": reqs}), encoding="utf-8")
        output = self.new(code=3)
        self.assertIn("breaks its rules already", output)
        self.assertIn("uv run gz validate --catalog", output)
        self.assertNotIn("correct the call", output)
        self.assertEqual(len(_reqs()), 2)

    def test_a_refusal_names_the_value_at_fault_and_the_call_to_rerun(self) -> None:
        """Guardrail prose: what failed by the value or flag typed, why, and the next step."""
        for extra, flag in (
            (("--aligns-to", "REQ-0009-ghost"), "REQ-0009-ghost"),
            (("--supersedes", "REQ-0009-ghost"), "REQ-0009-ghost"),
            (("--criterion", "only two|parts"), "--criterion"),
        ):
            with self.subTest(flag=flag, extra=extra):
                output = self.new(*extra, code=3)
                self.assertIn(flag, output)
                self.assertIn("Nothing was written", output)
                self.assertIn("uv run gz wp req new", output)
                self.assertNotIn("errors.pydantic.dev", output)
        self.assertEqual(len(_reqs()), 1)

    def test_a_field_the_record_refuses_exits_3_with_the_call_to_rerun(self) -> None:
        # output-contract: guardrail-feedback-prose's three parts, RP-12 ruling 101
        # given a value outside the REQ id grammar
        # when
        output = self.new("--aligns-to", "not-a-req", code=3)
        # then
        self.assertIn("--aligns-to:", output)
        self.assertIn(
            "The repair requirement is ruled by RP-12 ruling 45. Nothing was written; correct "
            "the call and re-run `uv run gz wp req new <WP-id> --slug <slug> --statement <text> "
            "--criterion "
            "'<state>|<outcome>|<evidence>' --kind <kind> --problem-report <issue>`.",
            output,
        )
        self.assertEqual(len(_reqs()), 1)

    def test_a_slug_the_form_refuses_exits_3_and_writes_nothing(self) -> None:
        # output-contract: guardrail-feedback-prose's three parts, § 13.2's slug rule
        # given a slug that opens with a digit, which W17 refuses
        args = ["new", "RP-0001-stamp", "--slug", "1import", "--statement", "S."]
        # when
        output = self.gz(
            *args,
            "--criterion",
            _CRITERION,
            "--kind",
            "BEHAVIOR",
            "--problem-report",
            "1301",
            code=3,
        )
        # then
        self.assertIn("--slug '1import'", output)
        self.assertIn("REQ-nnnn-<slug>", output)
        self.assertIn("uv run gz wp req new <WP-id> --slug <slug>", output)
        self.assertEqual(len(_reqs()), 1)

    def test_an_unknown_package_exits_1(self) -> None:
        """The refusal names the package and the store it is missing from, not a crash."""
        output = self.new(package="RP-0009-ghost", code=1)
        self.assertIn("RP-0009-ghost", output)
        self.assertIn("work_packages.json", output)
        self.assertEqual(len(_reqs()), 1)


if __name__ == "__main__":
    unittest.main()
