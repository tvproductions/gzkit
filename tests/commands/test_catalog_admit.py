"""``gz catalog admit``: RP-11's entry verb and its recovery (ruling 1; Path 1, 2026-12-20).

The operator's rulings of 2026-12-20: an outcome may enter `queued` with no REQs; the intake
moves null to `queued` on the first admission only; `catalog_req_admitted` is the event for
adding a REQ; recovery preserves the originally authorized outcome and REQ set, stops and
reports when it cannot establish it, and never finalizes a zero-REQ admission by default; no
unrelated edit is lost, no record duplicated, no event booked twice.
"""

import json
import unittest
from pathlib import Path
from typing import Any, override

from gzkit.cli import main
from gzkit.governance.trust_audits.catalog import audit_catalog
from tests.commands.common import CliRunner, _quick_init

_CATALOG = Path("data") / "catalog"
_LEDGER = Path(".gzkit") / "ledger.jsonl"
_RULING = "2026-12-20T09:00:00.000000+00:00"
_EXISTING: dict[str, object] = {
    "id": "OUT-0001-existing",
    "code": "RQW1.1",
    "capability": "RQW1",
    "source": {"door": "operator", "record": _RULING},
    "modules": ["src/"],
    "specification": None,
    "statement": "An outcome admitted before this test.",
    "owner": "g0",
    "user_facing": False,
    "governed_by": [],
    "depends_on": [],
    "feature": None,
    "retired": False,
}


def _draft(slug: str) -> dict[str, object]:
    return {
        "slug": slug,
        "statement": f"The {slug} obligation holds.",
        "criteria": [{"state_or_input": "s", "required_outcome": "o", "evidence": "e"}],
        "kind": "BEHAVIOR",
        "significant": False,
    }


def _seed(*, retired: bool = False, outcomes: list[dict[str, object]] | None = None) -> None:
    _CATALOG.mkdir(parents=True, exist_ok=True)
    capability = {"code": "RQW1", "family": "RQW", "name": "intake", "scope": "One."}
    for kind, entries in (
        ("families", [{"code": "RQW", "band": "product", "name": "Req", "scope": "One."}]),
        ("capabilities", [capability | {"retired": retired}]),
        ("outcomes", outcomes or []),
        ("reqs", []),
        ("externals", []),
        ("work_packages", []),
        ("orders", []),
        ("return_to_service", []),
    ):
        text = json.dumps({"_doc": f"Fixture {kind}.", kind: entries}, indent=2)
        (_CATALOG / f"{kind}.json").write_text(text + "\n", encoding="utf-8")
    row = {"schema": "gzkit.ledger.v1", "event": "insight_recorded", "id": _RULING}
    row |= {"ts": "2026-12-20T09:00:01+00:00", "source": "operator"}
    with _LEDGER.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row) + "\n")


def _store(kind: str) -> list[dict[str, Any]]:
    return json.loads((_CATALOG / f"{kind}.json").read_text(encoding="utf-8"))[kind]


def _rows(event: str) -> list[dict[str, Any]]:
    lines = _LEDGER.read_text(encoding="utf-8").splitlines()
    return [row for row in map(json.loads, filter(None, lines)) if row.get("event") == event]


def _admission(slug: str = "intake", reqs: str | None = None) -> list[str]:
    args = ["--capability", "RQW1", "--slug", slug, "--statement", "Admit an outcome."]
    args += ["--owner", "g0", "--source", f"operator:{_RULING}", "--module", "src/"]
    return args + (["--reqs", reqs] if reqs is not None else [])


class _Case(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.runner = CliRunner()
        self.enterContext(self.runner.isolated_filesystem())
        _quick_init()

    def gz(self, *args: str, code: int = 0) -> str:
        result = self.runner.invoke(main, ["catalog", "admit", *args])
        self.assertEqual(result.exit_code, code, result.output)
        return " ".join(result.output.split())

    def drafts(self, *slugs: str) -> str:
        Path("reqs.json").write_text(json.dumps([_draft(s) for s in slugs]), encoding="utf-8")
        return "reqs.json"

    def fail_the_req_write(self) -> Path:
        """Hold a directory where the REQ file is staged, so that write alone fails."""
        blocker = _CATALOG / "reqs.json.tmp"
        blocker.mkdir()
        return blocker


class AdmitTests(_Case):
    def test_an_outcome_is_admitted_with_its_reqs_booked_before_the_store(self) -> None:
        # given a capability and two REQ drafts
        _seed()
        # when the outcome is admitted with them
        self.gz(*_admission(reqs=self.drafts("first", "second")))
        # then the store holds the outcome and both REQs, minted, and the ledger the intake
        # naming exactly those REQs and one admission each; the catalog passes its checks
        (outcome,) = _store("outcomes")
        self.assertEqual((outcome["id"], outcome["code"]), ("OUT-0001-intake", "RQW1.1"))
        reqs = [req["id"] for req in _store("reqs")]
        self.assertEqual(reqs, ["REQ-0001-first", "REQ-0002-second"])
        (intake,) = _rows("outcome_transitioned")
        self.assertEqual((intake.get("from_state"), intake["to_state"]), (None, "queued"))
        self.assertEqual(intake["reqs"], reqs)
        self.assertEqual([r["req"] for r in _rows("catalog_req_admitted")], reqs)
        self.assertEqual(audit_catalog(Path.cwd()), [])

    def test_an_outcome_is_admitted_with_no_req(self) -> None:
        # given a capability and no REQ draft
        _seed()
        # when the outcome is admitted
        self.gz(*_admission())
        # then the intake names an empty REQ set and no REQ is written
        (intake,) = _rows("outcome_transitioned")
        self.assertEqual(intake["reqs"], [])
        self.assertEqual(_store("reqs"), [])

    def test_a_user_facing_outcome_is_admitted_before_its_scenarios_exist(self) -> None:
        """Requirements model decision 10: proof is owed at SATISFIED and `verified`."""
        # given a capability, and a BEHAVIOR REQ no scenario or test can name before it is minted
        _seed()
        # when a user-facing outcome is admitted with it, naming a feature file not yet written
        args = _admission(reqs=self.drafts("first"))
        self.gz(*args, "--user-facing", "--feature", "features/intake.feature")
        # then both are held and the catalog passes its checks
        self.assertEqual([o["user_facing"] for o in _store("outcomes")], [True])
        self.assertEqual([r["id"] for r in _store("reqs")], ["REQ-0001-first"])
        self.assertEqual(audit_catalog(Path.cwd()), [])

    def test_a_capability_unheld_or_retired_is_refused_and_nothing_is_booked(self) -> None:
        for retired, capability in ((True, "RQW1"), (False, "RQW9")):
            with self.subTest(retired=retired, capability=capability):
                self.tearDown()
                self.setUp()
                # given a retired capability, or none of that code
                _seed(retired=retired)
                args = _admission()
                args[1] = capability
                # when an outcome is admitted under it
                self.gz(*args, code=3)
                # then nothing is booked or written
                self.assertEqual(_rows("outcome_transitioned"), [])
                self.assertEqual(_store("outcomes"), [])

    def test_a_missing_admission_flag_or_a_mixed_resume_exits_1(self) -> None:
        # given a capability
        _seed()
        # when an admission lacks its slug, or a resume carries an admission flag
        self.gz("--capability", "RQW1", code=1)
        self.gz("--resume", "OUT-0001-intake", "--slug", "x", code=1)
        # then nothing is booked
        self.assertEqual(_rows("outcome_transitioned"), [])


class AdmitRecoveryTests(_Case):
    def test_a_failed_store_write_is_finished_by_resume_exactly_as_admitted(self) -> None:
        # given an outcome held before, and an admission of two REQs whose REQ write fails
        _seed(outcomes=[_EXISTING])
        blocker = self.fail_the_req_write()
        output = self.gz(*_admission(reqs=self.drafts("first", "second")), code=3)
        # then the admission is booked, the outcome written, the REQs not, and resume is named
        self.assertIn("--resume OUT-0002-intake", output)
        self.assertEqual(len(_rows("catalog_req_admitted")), 2)
        self.assertEqual(_store("reqs"), [])
        self.assertNotEqual(audit_catalog(Path.cwd()), [])
        # when the original call is re-run while the admission is unfinished
        self.gz(*_admission(reqs="reqs.json"), code=3)
        # then it is refused: nothing new is minted or booked
        self.assertEqual(len(_rows("outcome_transitioned")), 1)
        # when an unrelated record is edited by hand, the blocker cleared, and resume run
        outcomes = json.loads((_CATALOG / "outcomes.json").read_text(encoding="utf-8"))
        outcomes["outcomes"][0]["statement"] = "Edited by hand meanwhile."
        (_CATALOG / "outcomes.json").write_text(json.dumps(outcomes), encoding="utf-8")
        blocker.rmdir()
        self.gz("--resume", "OUT-0002-intake")
        # then the REQs are restored as admitted, the hand edit kept, and nothing booked
        admitted = [row["record"] for row in _rows("catalog_req_admitted")]
        self.assertEqual(_store("reqs"), admitted)
        self.assertEqual(_store("outcomes")[0]["statement"], "Edited by hand meanwhile.")
        self.assertEqual(len(_rows("outcome_transitioned")), 1)
        self.assertEqual(len(_rows("catalog_req_admitted")), 2)
        self.assertEqual(audit_catalog(Path.cwd()), [])
        # when resume runs again
        self.gz("--resume", "OUT-0002-intake")
        # then nothing is written twice
        self.assertEqual(len(_store("reqs")), 2)

    def test_a_record_held_otherwise_while_unfinished_stops_the_resume(self) -> None:
        # given an unfinished admission of two REQs, the first written by hand in another form
        _seed()
        blocker = self.fail_the_req_write()
        self.gz(*_admission(reqs=self.drafts("first", "second")), code=3)
        blocker.rmdir()
        first = _rows("catalog_req_admitted")[0]["record"] | {"statement": "Another one."}
        reqs = json.loads((_CATALOG / "reqs.json").read_text(encoding="utf-8"))
        reqs["reqs"] = [first]
        (_CATALOG / "reqs.json").write_text(json.dumps(reqs), encoding="utf-8")
        # when resume runs, by the short form
        output = self.gz("--resume", "OUT-0001", code=3)
        # then it stops and reports; the second REQ is not written and the first stands
        self.assertIn("not finalized", output)
        self.assertEqual(_store("reqs"), [first])

    def test_an_edit_after_a_finished_admission_leaves_the_writers_working(self) -> None:
        """The Path 1 review: an editorial revision after admission is no broken admission."""
        # given a finished admission whose REQ then takes an editorial revision
        _seed()
        self.gz(*_admission(reqs=self.drafts("first")))
        reqs = json.loads((_CATALOG / "reqs.json").read_text(encoding="utf-8"))
        reqs["reqs"][0] |= {"revision": 2}
        (_CATALOG / "reqs.json").write_text(json.dumps(reqs), encoding="utf-8")
        # when another outcome is admitted
        self.gz(*_admission(slug="second"))
        # then it is admitted and the catalog passes its checks
        self.assertEqual(len(_store("outcomes")), 2)
        self.assertEqual(audit_catalog(Path.cwd()), [])

    def test_an_authorized_set_it_cannot_establish_stops_the_resume(self) -> None:
        # given an intake naming a REQ the ledger holds no admitted record of, nothing stored
        _seed()
        intake = {
            "schema": "gzkit.ledger.v1",
            "event": "outcome_transitioned",
            "id": "OUT-0001-intake",
            "ts": "2026-12-20T09:00:02+00:00",
            "outcome": "OUT-0001-intake",
            "to_state": "queued",
            "evidence": "e",
            "record": _EXISTING | {"id": "OUT-0001-intake"},
            "reqs": ["REQ-0001-first"],
        }
        with _LEDGER.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(intake) + "\n")
        # when resume runs
        output = self.gz("--resume", "OUT-0001-intake", code=3)
        # then it stops: the outcome is not written as a zero-REQ admission
        self.assertIn("not finalized", output)
        self.assertEqual(_store("outcomes"), [])

    def test_a_bare_prefix_names_no_admission_to_resume(self) -> None:
        # given a finished admission
        _seed()
        self.gz(*_admission())
        before = (_CATALOG / "outcomes.json").read_text(encoding="utf-8")
        # when resume names only the prefix
        output = self.gz("--resume", "OUT", code=3)
        # then it is refused rather than picking the first admission, and nothing changes
        self.assertIn("no intake on the ledger", output)
        self.assertEqual((_CATALOG / "outcomes.json").read_text(encoding="utf-8"), before)

    def test_resume_on_a_finished_admission_writes_nothing(self) -> None:
        # given a finished admission
        _seed()
        self.gz(*_admission(reqs=self.drafts("first")))
        before = (_CATALOG / "reqs.json").read_text(encoding="utf-8")
        # when resume runs
        self.gz("--resume", "OUT-0001-intake")
        # then nothing changes
        self.assertEqual((_CATALOG / "reqs.json").read_text(encoding="utf-8"), before)


if __name__ == "__main__":
    unittest.main()
