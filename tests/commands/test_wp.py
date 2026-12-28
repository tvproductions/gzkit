"""``gz wp`` drives a work package end to end: RO-5 tranche 2.

`docs/governance/harbor-ro5-work-packages.md` § Tranches row 2, with the verb
names the operator ruled on 2026-10-28 ("gz wp <verb> (Recommended)"): the
record is written only through `gz wp new` and `gz wp attach` (ruling 3), the
lifecycle and the change ladder only through the ledger writers, and a refusal
exits 3 with nothing written.
"""

import json
import os
import unittest
from pathlib import Path
from typing import Any, override
from unittest.mock import patch

from gzkit.cli import main
from gzkit.dispatch_stamp import STAMP_ID_ENV, STAMP_ROOT_ENV
from gzkit.governance.trust_audits.catalog import audit_catalog
from gzkit.models.catalog import load_catalog
from gzkit.mx.marker import Condition
from gzkit.traceability import covers
from gzkit.work_package_github import WorkPackageGithubError
from gzkit.work_package_store import stage
from tests.commands.common import CliRunner, _quick_init
from tests.governance.test_catalog import seat_starts

_OUTCOME = {
    "id": "OUT-0011-ses1-1",
    "code": "SES1.1",
    "capability": "SES1",
    "source": {"door": "operator", "record": "2026-12-18T09:00:00.000000+00:00"},
    "modules": ["src/"],
    "specification": None,
    "statement": "The operator can resume a session.",
    "owner": "g0",
    "user_facing": False,
    "governed_by": [],
    "depends_on": [],
    "feature": None,
    "retired": False,
}
_REQ = {
    "id": "REQ-0001-stamp",
    "specialization": "catalog",
    "member_of": "OUT-0011-ses1-1",
    "statement": "A resumed session names its predecessor.",
    "criteria": [{"state_or_input": "a handoff", "required_outcome": "named", "evidence": "t"}],
    "kind": "BEHAVIOR",
    "revision": 2,
    "derives_from": ["FR-001"],
    "applies_to": [],
    "significant": False,
    "decided_by": None,
}


def _seed_catalog() -> None:
    catalog = Path("data") / "catalog"
    catalog.mkdir(parents=True, exist_ok=True)
    family = {"code": "SES", "band": "product", "name": "Session", "scope": "One."}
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
        ("reqs", [_REQ]),
        ("externals", []),
        ("work_packages", []),
        ("orders", []),
        ("return_to_service", []),
    ):
        text = json.dumps({"_doc": "Fixture catalog.", kind: entries})
        (catalog / f"{kind}.json").write_text(text, encoding="utf-8")
    seat_starts(Path.cwd())


def _store() -> list[dict[str, Any]]:
    text = (Path("data") / "catalog" / "work_packages.json").read_text(encoding="utf-8")
    return json.loads(text)["work_packages"]


def _ledger_rows(event: str) -> list[dict[str, Any]]:
    path = Path(".gzkit") / "ledger.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    return [row for row in rows if row.get("event") == event]


class _WpCase(unittest.TestCase):
    @override
    def setUp(self) -> None:
        # Acceptance is not this suite's subject: tests/commands/test_wp_acceptance.py is.
        gate = patch("gzkit.commands.wp.acceptance_blockers", return_value=[])
        gate.start()
        self.addCleanup(gate.stop)
        self.runner = CliRunner()
        self.enterContext(self.runner.isolated_filesystem())
        _quick_init()
        _seed_catalog()
        self.tag = self.enterContext(patch("gzkit.commands.wp.tag_issues"))

    def gz(self, *args: str, code: int = 0) -> str:
        result = self.runner.invoke(main, ["wp", *args])
        self.assertEqual(result.exit_code, code, result.output)
        return result.output

    def new_repair(self) -> None:
        self.gz("new", "--kind", "repair", "--slug", "astral", "--issue", "1183", "--lane", "lite")


class NewAndAttachTests(_WpCase):
    def test_new_numbers_the_series_and_the_store_passes_its_scope(self) -> None:
        self.new_repair()
        self.gz("new", "--kind", "work", "--slug", "resume", "--outcome", "OUT-0011-ses1-1")
        self.assertEqual([wp["id"] for wp in _store()], ["WP-0002-resume", "RP-0016-astral"])
        store_findings = [e for e in audit_catalog(Path.cwd()) if e.field == "work_packages"]
        self.assertEqual(store_findings, [])

    def test_new_writes_the_alteration_into_the_record(self) -> None:
        self.gz(
            "new", "--kind", "work", "--slug", "resume", "--outcome", "OUT-0011-ses1-1",
            "--alteration", "ALT-1:replaced:Rekey the matrix",
        )  # fmt: skip
        (record,) = _store()
        self.assertEqual(record["alterations"][0]["configuration_change"], "replaced")

    def test_a_record_the_rulings_refuse_is_never_written(self) -> None:
        self.gz("new", "--kind", "work", "--slug", "resume", "--outcome", "OUT-0091-ses9-1", code=3)
        self.gz("new", "--kind", "repair", "--slug", "astral", "--lane", "lite", code=3)
        self.assertEqual(_store(), [])

    def test_new_reads_an_outcomes_short_form_to_its_id(self) -> None:
        """`--outcome` takes the `OUT-` id or its short form (operator, 2026-12-18, "A").

        The confirmation shows the resolved id with its code beside it (operator, 2026-12-20, "A").
        """
        # given
        args = ("new", "--kind", "work", "--slug", "resume")
        # when
        output = self.gz(*args, "--outcome", "OUT-0011")
        # then
        self.assertEqual([wp["outcome"] for wp in _store()], ["OUT-0011-ses1-1"])
        # output-contract: the ruling names the confirmation's text form
        self.assertIn("OUT-0011-ses1-1 (SES1.1)", output)

    def test_new_refuses_an_outcome_named_by_its_code(self) -> None:
        """The code is a label, never a name a record points by (§ Rulings of 2026-12-17)."""
        # given
        args = ("new", "--kind", "work", "--slug", "resume")
        # when
        output = self.gz(*args, "--outcome", "SES1.1", code=3)
        # then
        self.assertEqual(_store(), [])
        self.assertIn("OUT- id", output)

    def test_attach_adds_an_issue_and_refuses_one_another_package_holds(self) -> None:
        self.new_repair()
        self.gz("new", "--kind", "repair", "--slug", "ruff", "--issue", "7", "--lane", "lite")
        self.gz("attach", "RP-0016-astral", "--issue", "1184")
        self.assertEqual(_store()[0]["issues"], [1183, 1184])
        self.gz("attach", "RP-0017-ruff", "--issue", "1183", code=3)
        self.assertEqual(_store()[1]["issues"], [7])

    def test_an_unknown_package_exits_1(self) -> None:
        self.gz("attach", "RP-0009-ghost", "--issue", "1", code=1)


def _book(event: str, package: str, ts: str = "2026-12-09T00:00:00+00:00") -> dict[str, Any]:
    row: dict[str, Any] = {"schema": "gzkit.ledger.v1", "event": event, "id": package, "ts": ts}
    row |= {"work_package": package, "from_state": None, "to_state": "initiated"}
    with (Path(".gzkit") / "ledger.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row) + "\n")
    return row


def _void(subject: dict[str, Any]) -> None:
    void = {
        "schema": "gzkit.ledger.v1", "event": "ledger_event_corrected",
        "id": subject["id"], "ts": "2099-01-01T00:00:00+00:00",
        "subject_event": subject["event"], "subject_id": subject["id"],
        "subject_ts": subject["ts"], "disposition": "void", "cause": "agent-error",
        "attestor": "g0", "reason": "booked in error",
    }  # fmt: skip
    with (Path(".gzkit") / "ledger.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(void) + "\n")


class HeldNumberTests(_WpCase):
    """The minting's act 3: a held package is written at the number § 13.3 holds (operator, "A")."""

    def hold(self, *ids: str) -> None:
        path = Path("data") / "held_package_issue_baseline.json"
        path.write_text(json.dumps({"_doc": "Fixture.", "packages": list(ids)}), encoding="utf-8")

    def held(self, number: str, slug: str, *extra: str, code: int = 0) -> str:
        args = ("new", "--kind", "repair", "--slug", slug, "--number", number, "--lane", "heavy")
        return self.gz(*args, *extra, code=code)

    def test_a_listed_held_package_is_written_at_its_number_with_no_issue(self) -> None:
        self.hold("RP-0000-drydock")
        self.held("0", "drydock")
        self.assertEqual([(wp["id"], wp["issues"]) for wp in _store()], [("RP-0000-drydock", [])])

    def test_a_held_package_carrying_an_issue_needs_no_listing(self) -> None:
        self.held("2", "identity-seam", "--issue", "7")
        self.assertEqual([wp["id"] for wp in _store()], ["RP-0002-identity-seam"])

    def test_an_unlisted_held_package_with_no_issue_is_refused(self) -> None:
        output = self.held("1", "cut-measurement", code=3)
        self.assertIn("names no issue", output)
        self.assertEqual(_store(), [])

    def test_only_a_number_section_13_3_holds_is_taken(self) -> None:
        output = self.held("16", "later", "--issue", "7", code=3)
        self.assertIn("§ 13.3", output)
        self.assertEqual(_store(), [])

    def test_a_held_number_a_record_or_a_row_names_is_never_written_again(self) -> None:
        self.held("2", "identity-seam", "--issue", "7")
        self.held("2", "again", "--issue", "8", code=3)
        _book("work_package_transitioned", "RP-0003-requirements-store")
        self.held("3", "requirements-store", "--issue", "9", code=3)
        self.assertEqual([wp["id"] for wp in _store()], ["RP-0002-identity-seam"])

    def test_a_slug_the_id_form_refuses_is_refused_at_a_held_number(self) -> None:
        """§ 13.2: the slug starts with a letter, at a held number as anywhere."""
        output = self.held("4", "4-release", "--issue", "7", code=3)
        self.assertIn("does not match its schema", output)
        self.assertEqual(_store(), [])

    def test_a_work_package_takes_no_held_number(self) -> None:
        args = (
            "new",
            "--kind",
            "work",
            "--slug",
            "x",
            "--outcome",
            "OUT-0011-ses1-1",
            "--number",
            "4",
        )
        self.gz(*args, code=3)
        self.assertEqual(_store(), [])


class HeldBaselineOnChangeTests(_WpCase):
    """GHI #1442: `gz wp change` judges held packages through the baseline, as `new` does.

    A change to one package is written while a listed held package stands with no issue
    (operator, 2026-12-09, "A"), and an unlisted issueless held package is still refused.
    """

    @override
    def setUp(self) -> None:
        super().setUp()
        self.new_repair()
        self.gz("initiate", "RP-0016-astral", "--operator-text", "go")
        Path("footprint.py").write_text("", encoding="utf-8")

    def stand_issueless(self, package_id: str, *, listed: bool) -> None:
        """Put a held package with no issue in the store beside RP-0016, listed or not."""
        path = Path("data") / "catalog" / "work_packages.json"
        held = {**_store()[0], "id": package_id, "issues": [], "modules": []}
        text = json.dumps({"_doc": "Fixture catalog.", "work_packages": [*_store(), held]})
        path.write_text(text, encoding="utf-8")
        baseline = Path("data") / "held_package_issue_baseline.json"
        ids = [package_id] if listed else []
        baseline.write_text(json.dumps({"_doc": "Fixture.", "packages": ids}), encoding="utf-8")

    def astral(self) -> dict[str, Any]:
        (record,) = [wp for wp in _store() if wp["id"] == "RP-0016-astral"]
        return record

    def change_order(self, code: int = 0) -> str:
        return self.gz(
            "change", "RP-0016-astral", "--rung", "change_order", "--attestor", "g0",
            "--operator-text", "add it", "--change", "Add the module.",
            "--superseded", "none", "--work-stopped", "--module", "footprint.py", code=code,
        )  # fmt: skip

    def alteration(self, code: int = 0) -> str:
        return self.gz(
            "change", "RP-0016-astral", "--rung", "alteration", "--attestor", "g0",
            "--operator-text", "alter it", "--change", "Rekey.", "--item", "ALT-1",
            "--configuration-change", "replaced", code=code,
        )  # fmt: skip

    @covers("REQ-0002-held-baseline-on-change")
    def test_a_footprint_change_order_is_written_beside_a_listed_held_package(self) -> None:
        # given a listed held package standing with no issue
        self.stand_issueless("RP-0000-drydock", listed=True)
        # when a change order adds a module to another package's footprint
        self.change_order()
        # then the footprint and the change are both written
        self.assertIn("footprint.py", self.astral()["modules"])
        self.assertEqual(len(_ledger_rows("work_package_changed")), 1)

    @covers("REQ-0002-held-baseline-on-change")
    def test_an_alteration_is_written_beside_a_listed_held_package(self) -> None:
        # given a listed held package standing with no issue
        self.stand_issueless("RP-0000-drydock", listed=True)
        # when another package records a new alteration
        self.alteration()
        # then the alteration joins that package's record
        self.assertEqual([alt["id"] for alt in self.astral()["alterations"]], ["ALT-1"])

    def departure(self, code: int = 0) -> str:
        return self.gz(
            "change", "RP-0016-astral", "--rung", "departure", "--attestor", "g0",
            "--operator-text", "depart", "--change", "No runner.", "--item", "DFS-1",
            "--form", "waiver", "--duration", "temporary", "--clear-by", "the runner lands",
            code=code,
        )  # fmt: skip

    @covers("REQ-0002-held-baseline-on-change")
    def test_a_departure_is_written_beside_a_listed_held_package(self) -> None:
        # given a listed held package standing with no issue
        self.stand_issueless("RP-0000-drydock", listed=True)
        # when another package records a new departure
        self.departure()
        # then the departure joins that package's record
        self.assertEqual([dep["id"] for dep in self.astral()["departures"]], ["DFS-1"])

    @covers("REQ-0002-held-baseline-on-change")
    def test_the_store_stages_nothing_without_the_baseline(self) -> None:
        """The baseline has no default, so no writer can judge against an empty one."""
        # given the store and one of its packages
        catalog = load_catalog(Path.cwd())
        (package,) = catalog.work_packages
        # when a writer stages the package without the held-package baseline
        with self.assertRaises(TypeError) as refused:
            stage(catalog, package)  # ty: ignore[missing-argument]
        # then the call is refused rather than judged against an empty baseline
        self.assertIn("issueless", str(refused.exception))

    @covers("REQ-0002-held-baseline-on-change")
    def test_an_unlisted_issueless_held_package_still_refuses_the_change(self) -> None:
        # given a held package with no issue that the baseline does not list
        self.stand_issueless("RP-0001-cut-measurement", listed=False)
        # when a change order, an alteration and a departure are asked of another package
        refusals = (self.change_order(code=3), self.alteration(code=3), self.departure(code=3))
        # then each is refused for the unlisted package and nothing is written
        for output in refusals:
            self.assertIn("names no issue", " ".join(output.split()))
        record = self.astral()
        self.assertEqual(
            (record["modules"], record["alterations"], record["departures"]), ([], [], [])
        )
        self.assertEqual(_ledger_rows("work_package_changed"), [])


class NumberNeverReusedTests(_WpCase):
    """GHI #1351: a number any ledger row names is never minted again (RO-5 ruling 6)."""

    def test_a_booked_package_the_store_lost_keeps_its_number(self) -> None:
        _book("work_package_transitioned", "RP-0016-astral")
        self.gz("new", "--kind", "repair", "--slug", "ruff", "--issue", "7", "--lane", "lite")
        self.assertEqual([wp["id"] for wp in _store()], ["RP-0017-ruff"])

    def test_the_validator_still_names_a_booked_package_the_store_lost(self) -> None:
        """The validator reads the same booked population the minter does, live."""
        _book("work_package_transitioned", "RP-0016-astral")
        lost = [
            e.message
            for e in audit_catalog(Path.cwd())
            if e.field == "work_packages" and "RP-0016-astral" in e.message
        ]
        self.assertEqual(len(lost), 1, lost)

    def test_a_voided_booking_keeps_its_number(self) -> None:
        _void(_book("work_package_transitioned", "RP-0016-astral"))
        self.gz("new", "--kind", "repair", "--slug", "ruff", "--issue", "7", "--lane", "lite")
        self.assertEqual([wp["id"] for wp in _store()], ["RP-0017-ruff"])

    def test_each_kind_numbers_past_its_own_booked_ids_only(self) -> None:
        self.gz("new", "--kind", "work", "--slug", "resume", "--outcome", "OUT-0011-ses1-1")
        _book("work_package_dispatched", "WP-0004-lost")
        self.gz("new", "--kind", "work", "--slug", "again", "--outcome", "OUT-0011-ses1-1")
        self.new_repair()
        self.assertEqual(
            [wp["id"] for wp in _store()], ["WP-0002-resume", "WP-0005-again", "RP-0016-astral"]
        )


class GithubTaggingTests(_WpCase):
    """Ruling 7 with the 2026-10-28 rulings: check the edit, tag on GitHub, then write."""

    def test_new_and_attach_tag_only_the_issues_they_add(self) -> None:
        self.new_repair()
        self.gz("attach", "RP-0016-astral", "--issue", "1184")
        calls = [call.args for call in self.tag.call_args_list]
        self.assertEqual(calls, [("RP-0016-astral", (1183,)), ("RP-0016-astral", (1184,))])

    def test_new_takes_no_alias_a_package_minted_now_has_no_old_name(self) -> None:
        # § 13.3: old names belong to the drydock's packages alone; the module derives them.
        self.gz(
            "new", "--kind", "repair", "--slug", "astral", "--issue", "1183",
            "--lane", "lite", "--alias", "RO-9", code=2,
        )  # fmt: skip
        self.assertEqual(_store(), [])

    def test_a_delivery_package_reaches_no_github(self) -> None:
        self.gz("new", "--kind", "work", "--slug", "resume", "--outcome", "OUT-0011-ses1-1")
        self.tag.assert_not_called()

    def test_a_refused_edit_reaches_no_github(self) -> None:
        self.new_repair()
        self.gz(
            "new", "--kind", "repair", "--slug", "ruff", "--issue", "1183", "--lane", "lite", code=3
        )
        self.assertEqual(self.tag.call_count, 1)

    def test_a_github_failure_writes_nothing_and_exits_2(self) -> None:
        self.new_repair()
        self.tag.side_effect = WorkPackageGithubError("gh failed")
        self.gz("attach", "RP-0016-astral", "--issue", "1184", code=2)
        self.gz(
            "new", "--kind", "repair", "--slug", "ruff", "--issue", "7", "--lane", "lite", code=2
        )
        self.assertEqual([wp["issues"] for wp in _store()], [[1183]])


_HELD = "WP-01-astral-toolchain"


def _seed_held_package() -> None:
    """Seed the store's held package as it stands before the minting re-identifies it."""
    record = {
        "id": _HELD,
        "kind": "repair",
        "outcome": None,
        "issues": [1183],
        "lane": "heavy",
        "modules": [],
        "initial_conditions": "NA",
        "procedure": "NA",
        "test_and_inspection": "NA",
        "system_restoration": "NA",
        "oqe": [],
        "alterations": [],
        "departures": [],
    }
    path = Path("data") / "catalog" / "work_packages.json"
    path.write_text(
        json.dumps({"_doc": "Fixture catalog.", "work_packages": [record]}), encoding="utf-8"
    )


class OldNameTests(_WpCase):
    """An old name reaches its package's record, and the ledger books the stored id (GHI #1302).

    The requirements model § 13.3: `RP-n` and `RO-n` resolve to their `RP-nnnn` package, and
    `WP-01` and `WP-0001` to `RP-0009-astral-toolchain`, which the store holds as
    `WP-01-astral-toolchain` until the minting re-identifies it (operator, 2026-12-08, "A:
    Resolve now, rename later").
    """

    @override
    def setUp(self) -> None:
        super().setUp()
        _seed_held_package()

    def test_show_finds_the_held_record_by_every_old_name(self) -> None:
        for name in ("RO-9", "RP-9", "RP-0009", "WP-01", "WP-0001", "RP-0009-astral-toolchain"):
            with self.subTest(name=name):
                shown = json.loads(self.gz("show", name, "--json"))
                self.assertEqual(shown["record"]["id"], _HELD)

    def test_a_write_by_an_old_name_books_the_stored_id(self) -> None:
        self.gz("attach", "RO-9", "--issue", "1184")
        self.gz("initiate", "RP-9", "--operator-text", "go")
        self.gz("resolve", "WP-0001", "1183", "--commit", "abc1234", "--reviewer", "spec-reviewer")
        self.assertEqual(_store()[0]["issues"], [1183, 1184])
        self.assertEqual(self.tag.call_args.args, (_HELD, (1184,)))
        (initiated,) = _ledger_rows("work_package_transitioned")
        (closed,) = _ledger_rows("work_package_issue_closed")
        self.assertEqual((initiated["work_package"], closed["work_package"]), (_HELD, _HELD))

    def test_a_name_no_package_holds_exits_1(self) -> None:
        self.gz("show", "RP-2", code=1)
        self.gz("show", "RO-0009", code=1)


class EvidenceTests(_WpCase):
    """Amendment 1: OQE is recorded from initiation, append-only (RO-5 tranche 5 correction)."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.gz("new", "--kind", "work", "--slug", "resume", "--outcome", "OUT-0011-ses1-1")

    def test_evidence_appends_to_the_record_in_order(self) -> None:
        self.gz("initiate", "WP-0002-resume", "--operator-text", "go")
        self.gz("evidence", "WP-0002-resume", "--oqe", "commit abc1234")
        self.gz("evidence", "WP-0002-resume", "--oqe", "arb-step-1", "--oqe", "docs/x.md")
        self.assertEqual(_store()[0]["oqe"], ["commit abc1234", "arb-step-1", "docs/x.md"])

    def test_evidence_before_initiation_or_after_close_is_refused(self) -> None:
        self.gz("evidence", "WP-0002-resume", "--oqe", "early", code=3)
        self.gz("initiate", "WP-0002-resume", "--operator-text", "go")
        self.gz(
            "freeze", "WP-0002-resume", "--baseline", "REQ-0001-stamp@2", "--risk-note", "R",
            "--review-receipt", "RV", "--evidence", "E",
        )  # fmt: skip
        self.gz("commence", "WP-0002-resume", "--evidence", "E")
        self.gz("accept", "WP-0002-resume", "--evidence", "E")
        # RP-12 rulings 76 and 225: a delivery close takes no --operator-text, refused.
        self.gz(
            "close", "WP-0002-resume", "--decision", "proceed", "--attestor", "g0",
            "--operator-text", "close it", "--residual-risk", "none", "--evidence", "E", code=3,
        )  # fmt: skip
        self.assertEqual(_ledger_rows("work_package_transitioned")[-1]["to_state"], "accepted")
        self.gz(
            "close", "WP-0002-resume", "--decision", "proceed", "--attestor", "g0",
            "--residual-risk", "none", "--evidence", "E",
        )  # fmt: skip
        self.gz("evidence", "WP-0002-resume", "--oqe", "late", code=3)
        self.assertEqual(_store()[0]["oqe"], [])

    def test_a_repeated_or_empty_entry_is_refused(self) -> None:
        self.gz("initiate", "WP-0002-resume", "--operator-text", "go")
        self.gz("evidence", "WP-0002-resume", "--oqe", "commit abc1234")
        self.gz("evidence", "WP-0002-resume", "--oqe", "commit abc1234", code=3)
        self.gz("evidence", "WP-0002-resume", "--oqe", " ", code=3)
        self.assertEqual(_store()[0]["oqe"], ["commit abc1234"])
        self.tag.assert_not_called()


class ResolveTests(_WpCase):
    """Ruling 10: gz wp resolve books an issue's close; the package closes only through Gate 5."""

    @override
    def setUp(self) -> None:
        super().setUp()
        self.new_repair()
        self.gz("attach", "RP-0016-astral", "--issue", "1184")
        self.gz("initiate", "RP-0016-astral", "--operator-text", "go")

    def resolve(self, issue: str, code: int = 0) -> str:
        return self.gz(
            "resolve", "RP-0016-astral", issue, "--commit", "abc1234",
            "--reviewer", "spec-reviewer", "--json", code=code,
        )  # fmt: skip

    def test_resolve_books_the_close_and_reports_the_issues_still_open(self) -> None:
        reported = json.loads(self.resolve("1183"))
        (event,) = _ledger_rows("work_package_issue_closed")
        self.assertEqual((event["issue"], event["commit"]), (1183, "abc1234"))
        self.assertEqual(reported["open_issues"], [1184])

    def test_the_last_issue_leaves_the_package_open_for_gate_5(self) -> None:
        self.resolve("1183")
        reported = json.loads(self.resolve("1184"))
        self.assertEqual((reported["open_issues"], reported["state"]), ([], "initiated"))
        shown = json.loads(self.gz("show", "RP-0016-astral", "--json"))
        self.assertEqual(shown["state"], "initiated")
        self.assertIn("work_package_issue_closed", [row["event"] for row in shown["history"]])

    def test_a_refused_close_exits_3_and_books_nothing(self) -> None:
        self.resolve("7", code=3)
        self.resolve("1183")
        self.resolve("1183", code=3)
        self.assertEqual(len(_ledger_rows("work_package_issue_closed")), 1)


class LifecycleTests(_WpCase):
    @override
    def setUp(self) -> None:
        super().setUp()
        self.gz("new", "--kind", "work", "--slug", "resume", "--outcome", "OUT-0011-ses1-1")

    def test_the_verbs_walk_the_whole_lifecycle(self) -> None:
        self.gz("initiate", "WP-0002-resume", "--operator-text", "start the resume package")
        self.gz(
            "freeze", "WP-0002-resume", "--baseline", "REQ-0001-stamp@2", "--risk-note", "R",
            "--review-receipt", "RV", "--evidence", "E",
        )  # fmt: skip
        self.gz("commence", "WP-0002-resume", "--evidence", "E")
        self.gz("accept", "WP-0002-resume", "--evidence", "E")
        self.gz(
            "close", "WP-0002-resume", "--decision", "proceed", "--attestor", "g0",
            "--residual-risk", "none", "--evidence", "E",
        )  # fmt: skip
        moves = [row["to_state"] for row in _ledger_rows("work_package_transitioned")]
        self.assertEqual(moves, ["initiated", "frozen", "commenced", "accepted", "closed"])
        frozen = _ledger_rows("work_package_transitioned")[1]
        self.assertEqual(frozen["baseline"], [{"req": "REQ-0001-stamp", "revision": 2}])

    def test_a_skipped_step_exits_3_and_books_nothing(self) -> None:
        self.gz("commence", "WP-0002-resume", "--evidence", "E", code=3)
        self.assertEqual(_ledger_rows("work_package_transitioned"), [])

    def test_a_malformed_baseline_entry_exits_3(self) -> None:
        self.gz("initiate", "WP-0002-resume", "--operator-text", "go")
        self.gz(
            "freeze", "WP-0002-resume", "--baseline", "REQ-0001-stamp", "--risk-note", "R",
            "--review-receipt", "RV", "--evidence", "E", code=3,
        )  # fmt: skip

    def test_show_reports_the_state_and_history(self) -> None:
        self.gz("initiate", "WP-0002-resume", "--operator-text", "go")
        shown = json.loads(self.gz("show", "WP-0002-resume", "--json"))
        self.assertEqual(shown["state"], "initiated")
        self.assertEqual(shown["record"]["outcome"], "OUT-0011-ses1-1")
        self.assertEqual(shown["lane"], "lite")
        self.assertEqual(len(shown["history"]), 1)

    def test_show_names_the_outcome_by_its_id_its_code_beside_it(self) -> None:
        # output-contract: the code is a label beside the id (§ Rulings of 2026-12-17)
        # given
        self.gz("initiate", "WP-0002-resume", "--operator-text", "go")
        # when
        shown = self.gz("show", "WP-0002-resume")
        # then
        self.assertIn("delivers: OUT-0011-ses1-1 (SES1.1)", shown)


class ChangeTests(_WpCase):
    @override
    def setUp(self) -> None:
        super().setUp()
        self.gz("new", "--kind", "work", "--slug", "resume", "--outcome", "OUT-0011-ses1-1")
        self.gz("initiate", "WP-0002-resume", "--operator-text", "go")

    def test_a_departure_joins_the_record_with_the_event_that_records_it(self) -> None:
        self.gz(
            "change", "WP-0002-resume", "--rung", "departure", "--attestor", "g0",
            "--operator-text", "change it",
            "--change", "No Windows runner yet.", "--item", "DFS-1", "--form", "waiver",
            "--duration", "temporary", "--clear-by", "the runner lands",
        )  # fmt: skip
        (departure,) = _store()[0]["departures"]
        self.assertEqual((departure["id"], departure["form"]), ("DFS-1", "waiver"))
        (event,) = _ledger_rows("work_package_changed")
        self.assertEqual((event["duration"], event["clear_by"]), ("temporary", "the runner lands"))

    def test_a_stop_names_a_standing_stop_on_its_own_rungs_alone(self) -> None:
        """RP-12 ruling 232: `--stop` names a standing stop's booking, on two rungs alone."""
        words = ("--attestor", "g0", "--operator-text", "change it")
        output = self.gz(
            "change", "WP-0002-resume", "--rung", "departure", *words, "--change", "No runner.",
            "--item", "DFS-1", "--form", "waiver", "--duration", "permanent",
            "--stop", "2000-01-01T00:00:00+00:00", code=3,
        )  # fmt: skip
        self.assertIn("No standing stop on WP-0002-resume was booked at", " ".join(output.split()))
        output = self.gz(
            "change", "WP-0002-resume", "--rung", "attachment", *words, "--change", "C",
            "--stop", "2000-01-01T00:00:00+00:00", code=3,
        )  # fmt: skip
        self.assertIn("The attachment rung answers no stop", " ".join(output.split()))
        self.assertEqual(_ledger_rows("work_package_changed"), [])

    def test_a_refused_change_leaves_the_record_and_the_ledger_as_they_were(self) -> None:
        # RP-12 ruling 221: a departure without the operator's words is refused.
        self.gz(
            "change", "WP-0002-resume", "--rung", "departure",
            "--change", "No runner.", "--item", "DFS-1", "--form", "waiver",
            "--duration", "permanent", code=3,
        )  # fmt: skip
        self.assertEqual(_store()[0]["departures"], [])
        self.assertEqual(_ledger_rows("work_package_changed"), [])

    def test_the_typed_approver_is_gone(self) -> None:
        """RP-12 ruling 226: `--approver` leaves `gz wp change`, a usage error."""
        self.gz(
            "change", "WP-0002-resume", "--rung", "attachment", "--approver", "operator",
            "--attestor", "g0", "--operator-text", "add it", "--change", "Add.", code=2,
        )  # fmt: skip
        self.assertEqual(_ledger_rows("work_package_changed"), [])

    def test_the_operators_rung_records_their_words(self) -> None:
        self.gz(
            "change", "WP-0002-resume", "--rung", "attachment", "--attestor", "g0",
            "--operator-text", "add the card", "--change", "Add.",
        )  # fmt: skip
        (event,) = _ledger_rows("work_package_changed")
        self.assertEqual(
            (event["approver"], event["attestor"], event["operator_text"]),
            ("operator", "g0", "add the card"),
        )

    def test_a_subagents_stamped_change_is_refused(self) -> None:
        stamp = {STAMP_ROOT_ENV: Path.cwd().resolve().as_posix(), STAMP_ID_ENV: ""}
        with patch.dict(os.environ, stamp):
            self.gz(
                "change", "WP-0002-resume", "--rung", "attachment", "--attestor", "g0",
                "--operator-text", "add the card", "--change", "Add.", code=3,
            )  # fmt: skip
        self.assertEqual(_ledger_rows("work_package_changed"), [])

    def test_pen_and_ink_is_booked_for_the_coordinator_on_the_open_session(self) -> None:
        with patch("gzkit.commands.wp.open_session_id", return_value="mx-session-1"):
            self.gz(
                "change", "WP-0002-resume", "--rung", "pen_and_ink",
                "--change", "Resequence", "--superseded", "Cards 2, 1",
            )  # fmt: skip
        (event,) = _ledger_rows("work_package_changed")
        self.assertEqual(event["superseded"], "Cards 2, 1")
        self.assertEqual(
            (event["approver"], event["mx_session_id"]), ("coordinator", "mx-session-1")
        )

    def test_a_closed_package_answers_before_an_unreadable_marker(self) -> None:
        """Ruling 226 on ruling 214's path: the writer's own refusals answer first."""
        self.gz(
            "freeze", "WP-0002-resume", "--baseline", "REQ-0001-stamp@2", "--risk-note", "R",
            "--review-receipt", "RV", "--evidence", "E",
        )  # fmt: skip
        self.gz("commence", "WP-0002-resume", "--evidence", "E")
        self.gz("accept", "WP-0002-resume", "--evidence", "E")
        self.gz(
            "close", "WP-0002-resume", "--decision", "proceed", "--attestor", "g0",
            "--residual-risk", "none", "--evidence", "E",
        )  # fmt: skip
        with patch("gzkit.mx.marker.condition", return_value=Condition(cause="unreadable")):
            output = self.gz(
                "change", "WP-0002-resume", "--rung", "pen_and_ink",
                "--change", "Resequence", "--superseded", "Cards 2, 1", code=3,
            )  # fmt: skip
        said = " ".join(output.split())
        self.assertIn("WP-0002-resume is closed; it takes no change", said)
        self.assertNotIn("MX marker", said)

    def test_an_unreadable_marker_refuses_a_pen_and_ink_change_the_writer_admits(self) -> None:
        with patch("gzkit.mx.marker.condition", return_value=Condition(cause="unreadable")):
            output = self.gz(
                "change", "WP-0002-resume", "--rung", "pen_and_ink",
                "--change", "Resequence", "--superseded", "Cards 2, 1", code=3,
            )  # fmt: skip
        self.assertIn("MX marker is present but unreadable", " ".join(output.split()))
        self.assertEqual(_ledger_rows("work_package_changed"), [])

    def test_a_stamped_change_is_refused_before_the_store_is_staged(self) -> None:
        """The stamped refusal answers before every other: here the footprint's and the words'."""
        # The CLI consumes the stamp on each call, so each call is stamped afresh.
        stamp = {STAMP_ROOT_ENV: Path.cwd().resolve().as_posix(), STAMP_ID_ENV: ""}
        for args in (
            ("--rung", "pen_and_ink", "--change", "c", "--superseded", "s", "--module", "x"),
            ("--rung", "departure", "--change", "c", "--item", "DFS-1", "--form", "waiver",
             "--duration", "permanent"),
        ):  # fmt: skip
            with self.subTest(args=args), patch.dict(os.environ, stamp):
                output = self.gz("change", "WP-0002-resume", *args, code=3)
                self.assertIn("stamped as a subagent's", " ".join(output.split()))
        self.assertEqual(_store()[0]["departures"], [])
        self.assertEqual(_ledger_rows("work_package_changed"), [])

    def test_pen_and_ink_with_no_session_open_is_refused(self) -> None:
        self.gz(
            "change", "WP-0002-resume", "--rung", "pen_and_ink",
            "--change", "Resequence", "--superseded", "Cards 2, 1", code=3,
        )  # fmt: skip
        self.assertEqual(_ledger_rows("work_package_changed"), [])


if __name__ == "__main__":
    unittest.main()
