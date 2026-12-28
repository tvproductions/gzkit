"""``gz wp order new`` and ``show``: RP-12 O2 task 1.

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: `gz wp order new`
writes an order's record with the next `RO-/WO-nnnn-<slug>` (rulings 43, 47), a thin
record naming its package, aliases, purpose and procedure (ruling 46), on an
initiated repair package or, since the operator's RP-5 ruling of 2026-12-22, work
package. A refusal exits 3 and writes nothing; an unknown package or order exits 1.
"""

import argparse
import json
import os
import shlex
import unittest
from pathlib import Path
from typing import Any, override
from unittest.mock import patch

from gzkit.airlock.model import TransitObservation
from gzkit.cli import main
from gzkit.cli.main import _build_parser
from gzkit.dispatch_stamp import STAMP_ID_ENV, STAMP_ROOT_ENV
from gzkit.governance.trust_audits.catalog import audit_catalog
from gzkit.order_ledger import OrderLedgerError
from gzkit.work_package_fence import fenced_packages
from tests.commands.common import CliRunner, _quick_init
from tests.governance.test_catalog import seat_starts
from tests.test_order_ledger import _raised


def _package(wp_id: str, kind: str, issues: list[int]) -> dict[str, object]:
    return {
        "id": wp_id,
        "kind": kind,
        "outcome": "OUT-0011-ses1-1" if kind == "work" else None,
        "issues": issues,
        "lane": None if kind == "work" else "lite",
        "initial_conditions": "NA",
        "procedure": "NA",
        "test_and_inspection": "NA",
        "system_restoration": "NA",
        "oqe": [],
        "alterations": [],
        "departures": [],
    }


_OUTCOME: dict[str, Any] = {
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
        ("reqs", []),
        ("externals", []),
        ("work_packages", packages),
        ("orders", []),
        ("return_to_service", []),
    ):
        text = json.dumps({"_doc": "Fixture catalog.", kind: entries})
        (catalog / f"{kind}.json").write_text(text, encoding="utf-8")


def _orders() -> list[dict[str, Any]]:
    text = (Path("data") / "catalog" / "orders.json").read_text(encoding="utf-8")
    return json.loads(text)["orders"]


def _ledger_rows() -> list[dict[str, Any]]:
    text = (Path(".gzkit") / "ledger.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines() if line.strip()]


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


class _OrderCase(unittest.TestCase):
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
        result = self.runner.invoke(main, ["wp", "order", *args])
        self.assertEqual(result.exit_code, code, result.output)
        # The console wraps long lines; a refusal's words are read unwrapped.
        return result.output if code == 0 else " ".join(result.output.split())

    def new(self, slug: str, *extra: str, package: str = "RP-0001-stamp", code: int = 0) -> str:
        words = ("--operator-text", "open it")
        return self.gz(
            "new", package, "--slug", slug, "--purpose", "Restore it.", *words, *extra, code=code
        )

    def json_of(self, output: str) -> Any:
        """Read a ``--json`` verb's output as the one JSON document it must be.

        Returns:
            The parsed document; a text line in its place fails the test, never errors it.

        """
        parsed: list[Any] = []
        self.assertIsNone(_raised(lambda: parsed.append(json.loads(output))), output)
        return parsed[0]


class OrderNewTests(_OrderCase):
    def test_json_mode_prints_the_order_record(self) -> None:
        # given
        payloads: list[dict[str, Any]] = []
        # when
        raised = _raised(lambda: payloads.append(json.loads(self.new("import", "--json"))))
        # then
        self.assertIsNone(raised)
        self.assertEqual(
            (payloads[0]["id"], payloads[0]["work_package"]), ("RO-0001-import", "RP-0001-stamp")
        )

    def test_human_mode_prints_the_line_the_manpage_shows(self) -> None:
        # output-contract: docs/user/manpages/wp-order-new.md's example is the verb's output.
        # given the fixture's repair package RP-0001-stamp
        # when
        lines = self.new("import").splitlines()
        # then
        self.assertEqual(lines, ["Wrote RO-0001-import in RP-0001-stamp (repair)."])

    def test_new_numbers_one_series_and_the_store_passes_its_scope(self) -> None:
        self.new("import", "--alias", "O2")
        self.new("matcher", "--procedure", "Task one, then task two.")
        orders = _orders()
        self.assertEqual([order["id"] for order in orders], ["RO-0001-import", "RO-0002-matcher"])
        self.assertEqual(orders[0]["aliases"], ["O2"])
        self.assertEqual(orders[0]["procedure"], "NA")
        self.assertEqual(orders[1]["procedure"], "Task one, then task two.")
        self.assertEqual({order["work_package"] for order in orders}, {"RP-0001-stamp"})
        self.assertEqual([e for e in audit_catalog(Path.cwd()) if e.field == "orders"], [])

    def test_new_numbers_past_the_highest_held_not_the_count(self) -> None:
        catalog = Path("data") / "catalog" / "orders.json"
        held = {
            "id": "RO-0005-held",
            "work_package": "RP-0001-stamp",
            "aliases": [],
            "purpose": "Held.",
            "procedure": "NA",
        }
        catalog.write_text(json.dumps({"_doc": "Fixture.", "orders": [held]}), encoding="utf-8")
        self.new("next")
        self.assertEqual([order["id"] for order in _orders()], ["RO-0005-held", "RO-0006-next"])

    def test_a_store_broken_before_the_call_names_the_store_to_repair(self) -> None:
        """A breach already on disk is the store's to repair, not the call's to correct."""
        # given
        catalog = Path("data") / "catalog" / "orders.json"
        held = [
            {"id": f"RO-0005-{slug}", "work_package": "RP-0001-stamp", "aliases": [],
             "purpose": "Held.", "procedure": "NA"}
            for slug in ("one", "two")
        ]  # fmt: skip
        catalog.write_text(json.dumps({"_doc": "Fixture.", "orders": held}), encoding="utf-8")
        # when
        output = self.new("next", code=3)
        # then
        self.assertIn("breaks its rules already", output)
        self.assertIn("gz validate --catalog", output)
        self.assertNotIn("correct the call", output)

    def test_new_books_the_orders_opening_on_the_operators_words(self) -> None:
        """Ruling 52: the order is born on the ledger, opened with the operator's words."""
        self.new("import")
        rows = [r for r in _ledger_rows() if r["event"] == "order_transitioned"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(
            (rows[0]["order"], rows[0]["work_package"], rows[0]["to_state"]),
            ("RO-0001-import", "RP-0001-stamp", "opened"),
        )
        self.assertEqual(rows[0]["operator_text"], "open it")

    def test_new_without_the_operators_words_is_refused_and_nothing_written(self) -> None:
        before = _ledger_rows()
        args = ("new", "RP-0001-stamp", "--slug", "x", "--purpose", "P.", "--operator-text", " ")
        output = self.gz(*args, code=3)
        self.assertIn("--operator-text", output)
        self.assertIn("ruling 52", output)
        self.assertEqual((_orders(), _ledger_rows()), ([], before))

    def test_new_numbers_past_an_order_the_ledger_names(self) -> None:
        """Rulings 43 and 52: a booked id is never reused, even once its record is lost."""
        self.new("import")
        catalog = Path("data") / "catalog" / "orders.json"
        catalog.write_text(json.dumps({"_doc": "Fixture.", "orders": []}), encoding="utf-8")
        output = self.new("next", code=3)
        self.assertIn("RO-0001-import", output)
        self.assertIn("gz validate --catalog", output)

    def test_new_numbers_past_an_order_whose_opening_was_voided(self) -> None:
        """GHI #1351: a voided booking keeps its number (RP-12 ruling 176)."""
        self.new("import")
        (opened,) = [r for r in _ledger_rows() if r["event"] == "order_transitioned"]
        _void(opened)
        catalog = Path("data") / "catalog" / "orders.json"
        catalog.write_text(json.dumps({"_doc": "Fixture.", "orders": []}), encoding="utf-8")
        self.new("next")
        self.assertEqual([order["id"] for order in _orders()], ["RO-0002-next"])

    def test_a_failed_store_write_leaves_the_opening_booked_and_refuses_later_writes(
        self,
    ) -> None:
        """Ruling 70: the opening is booked first, so a lost record is refused, never silent."""
        with patch("gzkit.commands.wp_order.write_orders", side_effect=OSError("disk full")):
            result = self.runner.invoke(
                main,
                ["wp", "order", "new", "RP-0001-stamp", "--slug", "import", "--purpose", "P.",
                 "--operator-text", "open it"],
            )  # fmt: skip
        self.assertNotEqual(result.exit_code, 0)
        opened = [r["order"] for r in _ledger_rows() if r["event"] == "order_transitioned"]
        self.assertEqual((opened, _orders()), (["RO-0001-import"], []))
        output = self.new("next", code=3)
        self.assertIn("Orders RO-0001-import have ledger events but no record", output)

    def test_a_refused_order_books_no_opening(self) -> None:
        before = _ledger_rows()
        self.new("resume", package="WP-0002-resume", code=3)
        self.new("idle", package="RP-0003-idle", code=3)
        self.assertEqual(_ledger_rows(), before)

    def test_a_package_not_initiated_or_closed_takes_no_order(self) -> None:
        """Rulings 2 and 44: the package is open while its orders are found."""
        output = self.new("idle", package="RP-0003-idle", code=3)
        self.assertIn("not initiated", output)
        self.assertIn("gz wp initiate RP-0003-idle", output)
        with patch("gzkit.commands.wp_order.work_package_state", return_value="closed"):
            output = self.new("late", code=3)
        self.assertIn("is closed", output)
        self.assertEqual(_orders(), [])

    def test_a_repeated_alias_in_one_package_is_refused_and_nothing_written(self) -> None:
        self.new("import", "--alias", "O2")
        output = self.new("matcher", "--alias", "O2", code=3)
        self.assertIn("ruling 49", output)
        # output-contract: the recovery step is the refusal's contract; the call caused it.
        self.assertIn("correct the call and re-run", output)
        self.assertNotIn("gz validate --catalog", output)
        self.assertEqual([order["id"] for order in _orders()], ["RO-0001-import"])

    def test_a_refusal_names_the_flag_and_the_call_to_rerun(self) -> None:
        """Guardrail prose: what failed by the flag typed, why, and the runnable next step."""
        for extra, flag in (
            (("--slug", "Import"), "--slug 'Import'"),
            (("--procedure", ""), "--procedure"),
        ):
            with self.subTest(flag=flag):
                args = ("new", "RP-0001-stamp", "--purpose", "Restore it.", "--operator-text", "go")
                args += extra if extra[0] == "--slug" else ("--slug", "ok", *extra)
                output = self.gz(*args, code=3)
                self.assertIn(flag, output)
                self.assertIn("Nothing was written", output)
                self.assertIn("uv run gz wp order new", output)
                self.assertIn("--operator-text <words>", output)
                self.assertNotIn("errors.pydantic.dev", output)
                self.assertNotIn("Correct the file", output)
        self.assertEqual(_orders(), [])

    def test_an_unknown_package_exits_1_and_nothing_written(self) -> None:
        """The refusal names the package and the store it is missing from, not a crash."""
        out = self.new("import", package="RP-0009-ghost", code=1)
        self.assertIn("RP-0009-ghost", out)
        self.assertIn("work_packages.json", out)
        self.assertEqual(_orders(), [])


class _LifecycleCase(_OrderCase):
    """A repair package with one footprint module, one repair REQ and one opened order."""

    @override
    def setUp(self) -> None:
        super().setUp()
        store = Path("data") / "catalog" / "work_packages.json"
        held = json.loads(store.read_text(encoding="utf-8"))
        held["work_packages"][0]["modules"] = ["src/stamp.py"]
        store.write_text(json.dumps(held), encoding="utf-8")
        Path("src").mkdir(exist_ok=True)
        Path("src/stamp.py").write_text("STAMP = 1\n", encoding="utf-8")
        result = self.runner.invoke(
            main,
            [
                "wp",
                "req",
                "new",
                "RP-0001-stamp",
                "--slug",
                "stamp",
                "--statement",
                "The stamp imports again.",
                "--criterion",
                "an import|ok|a test",
                "--kind",
                "BEHAVIOR",
                "--problem-report",
                "1301",
            ],
        )
        self.assertEqual(result.exit_code, 0, result.output)
        self.new("import")

    def freeze(self, *extra: str, order: str = "RO-0001-import", code: int = 0) -> str:
        args = (
            "--risk-note",
            "Touches the hook.",
            "--review-receipt",
            "review-01",
            "--evidence",
            "E",
        )
        return self.gz("freeze", order, "--baseline", "REQ-0001-stamp@1", *args, *extra, code=code)

    def moves(self) -> list[dict[str, Any]]:
        return [r for r in _ledger_rows() if r["event"] == "order_transitioned"]


class OrderLifecycleTests(_LifecycleCase):
    """`gz wp order freeze` and `commence` (RP-12 O2 task 3, rulings 53 and 56)."""

    def test_freeze_then_commence_book_one_step_each(self) -> None:
        self.assertIn("RO-0001-import: opened -> frozen", self.freeze())
        commenced = self.gz(
            "commence", "RO-0001-import", "--evidence", "tags", "--no-isolation", "Edits a doc."
        )
        self.assertIn("RO-0001-import: frozen -> commenced", commenced)
        self.assertIn("airlock in:", commenced)  # ruling 65: the order crosses inward
        moves = self.moves()
        self.assertEqual([m["to_state"] for m in moves], ["opened", "frozen", "commenced"])
        self.assertEqual(moves[2]["no_isolation"], "Edits a doc.")  # ruling 117
        self.assertEqual(moves[1]["baseline"], [{"req": "REQ-0001-stamp", "revision": 1}])
        self.assertEqual(moves[1]["modules"], ["src/stamp.py"])
        self.assertEqual(moves[1]["risk_note"], "Touches the hook.")

    def test_a_stamped_commence_is_refused_and_books_nothing(self) -> None:
        # given the order frozen and a call stamped as a subagent's (ruling 144)
        self.freeze()
        before = _ledger_rows()
        stamp = {STAMP_ROOT_ENV: Path.cwd().resolve().as_posix(), STAMP_ID_ENV: ""}
        # when
        with patch.dict(os.environ, stamp):
            output = self.gz(
                "commence", "RO-0001-import", "--evidence", "e", "--no-isolation", "None.", code=3
            )
        # then refused for its own reason, nothing booked
        self.assertIn("refused from a subagent's call", output)
        self.assertEqual(_ledger_rows(), before)

    def test_a_malformed_tag_row_refuses_the_commence_and_names_its_void(self) -> None:
        # given the order frozen and a tag_issued row its shape does not admit (ruling 141)
        self.freeze()
        row = {"schema": "gzkit.ledger.v1", "event": "tag_issued", "id": "TAG-7-bad"}
        with (Path(".gzkit") / "ledger.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({**row, "ts": "2026-11-18T00:00:00+00:00"}) + "\n")
        before = _ledger_rows()
        # when
        output = self.gz(
            "commence", "RO-0001-import", "--evidence", "e", "--no-isolation", "None.", code=3
        )
        # then a policy breach naming the row's void, not a crash, and nothing booked
        self.assertIn("gz ledger correct", output)
        self.assertEqual(_ledger_rows(), before)

    def test_the_freeze_approves_the_packages_planned_alterations(self) -> None:
        """Ruling 63: `--approve-alteration` names each alteration due at this freeze."""
        store = Path("data") / "catalog" / "work_packages.json"
        held = json.loads(store.read_text(encoding="utf-8"))
        alteration = {
            "id": "ALT-1",
            "description": "A remodel.",
            "configuration_change": "replaced",
        }
        held["work_packages"][0]["alterations"] = [alteration]
        store.write_text(json.dumps(held), encoding="utf-8")
        before = _ledger_rows()
        refused = self.freeze(code=3)
        self.assertIn("ruling 63", refused)
        self.assertIn("[--approve-alteration <id>]", refused)  # the re-run names the fix
        self.assertEqual(_ledger_rows(), before)
        self.freeze("--approve-alteration", "ALT-1")
        self.assertEqual(self.moves()[-1]["approved_alterations"], ["ALT-1"])

    def test_commence_before_the_freeze_is_refused_and_nothing_written(self) -> None:
        before = _ledger_rows()
        output = self.gz("commence", "RO-0001-import", "--evidence", "tags", code=3)
        self.assertIn("allows frozen", output)
        self.assertIn("Nothing was written", output)
        self.assertEqual(_ledger_rows(), before)

    def test_a_commence_refusal_reads_as_the_manpage_shows(self) -> None:
        # output-contract: docs/user/manpages/wp-order-commence.md's example is the refusal.
        # given the fixture's order, opened and not frozen
        # when
        output = self.gz("commence", "RO-0001-import", "--evidence", "tags-hung", code=3)
        # then
        self.assertEqual(
            " ".join(output.split()),
            "Order RO-0001-import cannot move from opened to 'commenced'; the lifecycle allows "
            "frozen from here. Nothing was written; correct the call and re-run `uv run gz wp "
            "order commence <order-id> --evidence <text> [--no-isolation <why>]`.",
        )

    def test_a_baseline_entry_not_req_at_revision_is_refused(self) -> None:
        before = _ledger_rows()
        output = self.gz(
            "freeze",
            "RO-0001-import",
            "--baseline",
            "REQ-0001-stamp",
            "--risk-note",
            "r",
            "--review-receipt",
            "x",
            "--evidence",
            "E",
            code=3,
        )
        self.assertIn("REQ-nnnn-<slug>@<revision>", output)
        self.assertEqual(_ledger_rows(), before)

    def test_a_freeze_the_writer_refuses_names_the_ruling_and_writes_nothing(self) -> None:
        before = _ledger_rows()
        output = self.gz(
            "freeze",
            "RO-0001-import",
            "--baseline",
            "REQ-0001-stamp@2",
            "--risk-note",
            "r",
            "--review-receipt",
            "x",
            "--evidence",
            "E",
            code=3,
        )
        self.assertIn("is not a REQ the catalog holds", output)
        self.assertIn("uv run gz wp order freeze", output)
        self.assertEqual(_ledger_rows(), before)

    def test_a_package_with_no_footprint_cannot_seal_one(self) -> None:
        """Ruling 56: the freeze seals the package's footprint, so it must hold one."""
        store = Path("data") / "catalog" / "work_packages.json"
        held = json.loads(store.read_text(encoding="utf-8"))
        held["work_packages"][0]["modules"] = []
        store.write_text(json.dumps(held), encoding="utf-8")
        before = _ledger_rows()
        output = self.freeze(code=3)
        self.assertIn("declares no footprint", output)
        self.assertEqual(_ledger_rows(), before)

    def test_the_sealed_footprint_drops_no_path(self) -> None:
        self.freeze()
        result = self.runner.invoke(
            main,
            [
                "wp",
                "change",
                "RP-0001-stamp",
                "--rung",
                "change_order",
                "--attestor",
                "g0",
                "--operator-text",
                "change it",
                "--change",
                "Narrow it.",
                "--superseded",
                "src/stamp.py",
                "--work-stopped",
                "--drop-module",
                "src/stamp.py",
            ],
        )
        self.assertEqual(result.exit_code, 3, result.output)
        self.assertIn("ruling 56", " ".join(result.output.split()))

    def change_order(self, *paths: str, code: int = 0) -> None:
        args = [
            "wp",
            "change",
            "RP-0001-stamp",
            "--rung",
            "change_order",
            "--attestor",
            "g0",
            "--operator-text",
            "change it",
        ]
        args += ["--change", "Widen it.", "--superseded", "s", "--work-stopped", *paths]
        result = self.runner.invoke(main, args)
        self.assertEqual(result.exit_code, code, result.output)

    def footprint(self) -> tuple[str, ...]:
        held = json.loads((Path("data") / "catalog" / "work_packages.json").read_text("utf-8"))
        return tuple(held["work_packages"][0]["modules"])

    def test_a_change_order_adds_a_path_beside_the_unsealed_footprint(self) -> None:
        """Ruling 56: before the seal a change order adds what exists and keeps what is held."""
        # given
        Path("src/new.py").write_text("x = 1\n", encoding="utf-8")
        # when
        self.change_order("--module", "src/new.py")
        # then
        self.assertEqual(self.footprint(), ("src/stamp.py", "src/new.py"))
        changed = [row for row in _ledger_rows() if row["event"] == "work_package_changed"]
        self.assertEqual(changed[-1]["modules"], ["src/new.py"])

    def test_a_path_already_declared_is_not_added_again(self) -> None:
        # given the fixture's footprint, which declares src/stamp.py
        # when
        self.change_order("--module", "src/stamp.py")
        # then
        self.assertEqual(self.footprint(), ("src/stamp.py",))
        changed = [row for row in _ledger_rows() if row["event"] == "work_package_changed"]
        self.assertIn(changed[-1].get("modules"), (None, []))

    def test_a_lost_order_record_refuses_every_order_move(self) -> None:
        """Ruling 70: every later order write is refused until the store is repaired."""
        self.new("matcher")
        store = Path("data") / "catalog" / "orders.json"
        held = json.loads(store.read_text(encoding="utf-8"))
        held["orders"] = [o for o in held["orders"] if o["id"] != "RO-0002-matcher"]
        store.write_text(json.dumps(held), encoding="utf-8")
        before = _ledger_rows()
        for output in (
            self.freeze(code=3),
            self.gz("commence", "RO-0001-import", "--evidence", "tags", code=3),
            self.gz("accept", "RO-0001-import", "--evidence", "e", code=3),
            self.gz(
                "close", "RO-0001-import", "--decision", "terminate",
                "--attestor", "g0", "--attestation-text", "stop it", "--evidence", "e",
                code=3,
            ),
        ):  # fmt: skip
            self.assertIn("Orders RO-0002-matcher have ledger events but no record", output)
        self.assertEqual(_ledger_rows(), before)

    def test_before_any_seal_a_missing_path_is_replaced_by_a_change_order(self) -> None:
        """RO-14 ruling 24: an unsealed footprint may still drop the path that broke it."""
        Path("src/stamp.py").unlink()
        changes = "gzkit.work_package_transit.package_changes"
        with patch(changes, return_value=TransitObservation(files=())):
            refused = self.freeze(code=3)
        self.assertIn("src/stamp.py", refused)
        self.assertIn("--drop-module=<path> --module=<path>", refused)

    def test_a_sealed_path_the_package_moved_does_not_refuse_a_later_freeze(self) -> None:
        """Ruling 56: each order's freeze seals the package's paths, so a later one can."""
        self.freeze()
        result = self.runner.invoke(
            main,
            ["wp", "req", "new", "RP-0001-stamp", "--slug", "import",
             "--statement", "The matcher holds.",
             "--criterion", "a match|ok|a test", "--kind", "BEHAVIOR", "--problem-report",
             "1301"],
        )  # fmt: skip
        self.assertEqual(result.exit_code, 0, result.output)
        self.new("matcher")
        Path("src/stamp.py").unlink()
        changes = "gzkit.work_package_transit.package_changes"
        words = ("freeze", "RO-0002-matcher", "--baseline", "REQ-0002-import@1", "--risk-note", "r",
                 "--review-receipt", "v", "--evidence", "E")  # fmt: skip
        with patch(changes, return_value=TransitObservation(files=())):
            refused = self.gz(*words, code=3)
        self.assertIn("src/stamp.py", refused)
        self.assertIn("drops no path (RP-12 ruling 56)", refused)  # the named route is open
        self.assertNotIn("--drop-module", refused)
        with patch(changes, return_value=TransitObservation(files=("src/stamp.py",))):
            frozen = self.gz(*words)
        self.assertIn("RO-0002-matcher: opened -> frozen", frozen)

    def test_an_unknown_order_exits_1(self) -> None:
        self.gz("commence", "RO-0009-ghost", "--evidence", "tags", code=1)
        self.freeze(order="RO-0009-ghost", code=1)

    def test_show_prints_the_state_and_baseline_lines(self) -> None:
        # output-contract: the text form is the verb's human rendering.
        lines = self.gz("show", "RO-0001-import").splitlines()
        self.assertIn("  state: opened", lines)
        self.assertIn("  baseline: none", lines)
        self.freeze()
        lines = self.gz("show", "RO-0001-import").splitlines()
        self.assertIn("  state: frozen", lines)
        self.assertIn("  baseline: REQ-0001-stamp@1", lines)

    def test_show_reads_the_state_and_baseline_from_the_ledger(self) -> None:
        shown = self.json_of(self.gz("show", "RO-0001-import", "--json"))
        self.assertEqual(shown["state"], "opened")
        self.freeze()
        shown = self.json_of(self.gz("show", "RO-0001-import", "--json"))
        self.assertEqual(shown["state"], "frozen")
        self.assertEqual(shown["baseline"], {"REQ-0001-stamp": 1})


def _catalog_req(req_id: str, outcome: str, revision: int = 1, **fields: object) -> dict[str, Any]:
    return {
        "id": req_id,
        "specialization": "catalog",
        "member_of": outcome,
        "statement": "A resumed session names its next step, because it was lost.",
        "criteria": [{"state_or_input": "a", "required_outcome": "b", "evidence": "c"}],
        "kind": "BEHAVIOR",
        "revision": revision,
        "derives_from": [],
        "applies_to": [],
        "significant": False,
        "decided_by": None,
        **fields,
    }


class WorkOrderTests(_OrderCase):
    """A work order under an initiated work package (the RP-5 ruling of 2026-12-22, W20, W21).

    The package stays `initiated` while its order opens and freezes; the freeze binds
    catalog REQs of the package's outcome at their current edit count.
    """

    @override
    def setUp(self) -> None:
        super().setUp()
        catalog = Path("data") / "catalog"
        other = {**_OUTCOME, "id": "OUT-0012-ses1-2", "code": "SES1.2", "modules": ["docs/"]}
        packages = json.loads((catalog / "work_packages.json").read_text(encoding="utf-8"))
        packages["work_packages"].append(_package("WP-0003-again", "work", []))
        reqs = [
            _catalog_req("REQ-0001-resume", _OUTCOME["id"], revision=3),
            _catalog_req("REQ-0002-elsewhere", "OUT-0012-ses1-2"),
            _catalog_req("REQ-0003-old", _OUTCOME["id"]),
            _catalog_req("REQ-0004-new", _OUTCOME["id"], supersedes="REQ-0003-old"),
        ]
        self.store("outcomes", [_OUTCOME, other])
        self.store("work_packages", packages["work_packages"])
        self.store("reqs", reqs)
        seat_starts(Path.cwd())
        for package in ("WP-0002-resume", "WP-0003-again"):
            self.wp("initiate", package, "--operator-text", "build it")
        self.new("resume", package="WP-0002-resume")

    def store(self, kind: str, entries: list[Any]) -> None:
        path = Path("data") / "catalog" / f"{kind}.json"
        path.write_text(json.dumps({"_doc": "Fixture catalog.", kind: entries}), encoding="utf-8")

    def wp(self, *args: str, code: int = 0) -> str:
        result = self.runner.invoke(main, ["wp", *args])
        self.assertEqual(result.exit_code, code, result.output)
        return " ".join(result.output.split())

    def freeze(self, *reqs: str, order: str = "WO-0001-resume", code: int = 0) -> str:
        named = [part for req in reqs for part in ("--baseline", req)]
        rest = ("--risk-note", "R", "--review-receipt", "review-01", "--evidence", "E")
        return self.gz("freeze", order, *named, *rest, code=code)

    def refused(self, *reqs: str, order: str = "WO-0001-resume") -> str:
        before = _ledger_rows()
        output = self.freeze(*reqs, order=order, code=3)
        self.assertEqual(_ledger_rows(), before)
        return output

    def test_an_initiated_work_package_takes_a_work_order(self) -> None:
        self.assertEqual(
            [(o["id"], o["work_package"]) for o in _orders()],
            [("WO-0001-resume", "WP-0002-resume")],
        )
        opened = [r for r in _ledger_rows() if r["event"] == "order_transitioned"]
        self.assertEqual([r["to_state"] for r in opened], ["opened"])
        self.assertEqual([e for e in audit_catalog(Path.cwd()) if e.field == "orders"], [])

    def test_the_freeze_books_the_req_at_its_edit_count_and_the_package_stays_initiated(
        self,
    ) -> None:
        self.freeze("REQ-0001-resume@3")
        rows = _ledger_rows()
        frozen = [r for r in rows if r["event"] == "order_transitioned"][-1]
        self.assertEqual(frozen["to_state"], "frozen")
        self.assertEqual(frozen["baseline"], [{"req": "REQ-0001-resume", "revision": 3}])
        moves = [
            r["to_state"]
            for r in rows
            if r["event"] == "work_package_transitioned" and r["work_package"] == "WP-0002-resume"
        ]
        self.assertEqual(moves, ["initiated"])

    def test_the_freeze_seals_the_outcomes_modules_so_the_fence_never_takes_the_tree(self) -> None:
        """An empty seal fences every write (RP-12 ruling 147); the outcome's paths are sealed."""
        self.freeze("REQ-0001-resume@3")
        (fence,) = fenced_packages(Path.cwd())
        self.assertEqual((fence.order, fence.footprint), ("WO-0001-resume", ("src/",)))
        self.assertTrue(fence.holds("src/session.py"))
        self.assertFalse(fence.holds("docs/session.md"))

    def test_a_later_freeze_is_refused_once_the_outcome_dropped_a_sealed_path(self) -> None:
        """RP-12 ruling 71 read on the outcome, whose record holds a work package's paths."""
        self.freeze("REQ-0001-resume@3")
        self.new("second", package="WP-0002-resume")
        self.store("outcomes", [{**_OUTCOME, "modules": ["docs/"]}])
        # booked as stored, so what refuses is the dropped path and not a hand edit (REQ-0024)
        seat_starts(Path.cwd())
        output = self.refused("REQ-0004-new@1", order="WO-0002-second")
        self.assertIn("src/", output)
        self.assertIn("data/catalog/outcomes.json", output)

    def test_a_req_off_its_edit_count_or_outside_the_outcome_is_refused(self) -> None:
        for req, why in (
            ("REQ-0001-resume@2", "is not a REQ the catalog holds"),
            ("REQ-0002-elsewhere@1", "OUT-0012-ses1-2"),
            ("REQ-0003-old@1", "superseded by REQ-0004-new"),
        ):
            with self.subTest(req=req):
                self.assertIn(why, self.refused(req))

    def test_a_repair_req_is_refused_in_a_work_order(self) -> None:
        self.wp(
            "req", "new", "RP-0001-stamp", "--slug", "stamp", "--statement", "It imports.",
            "--criterion", "an import|ok|a test", "--kind", "BEHAVIOR", "--problem-report", "1301",
        )  # fmt: skip
        self.assertIn("a repair REQ", self.refused("REQ-0005-stamp@1"))

    def test_an_empty_baseline_names_the_catalog_not_the_repair_verb(self) -> None:
        output = self.refused()
        self.assertIn("catalog REQ", output)
        self.assertNotIn("gz wp req new", output)

    def test_one_open_order_binds_a_catalog_req_at_a_time_across_packages(self) -> None:
        """W21: the second order may sit in another package that declares the same outcome."""
        self.freeze("REQ-0001-resume@3")
        self.new("again", package="WP-0003-again")
        self.assertIn(
            "live order WO-0001-resume", self.refused("REQ-0001-resume@3", order="WO-0002-again")
        )

    def test_a_package_holding_an_order_never_freezes_itself(self) -> None:
        """The operator's ruling: the package has two states, and freeze is the order's."""
        before = _ledger_rows()
        output = self.wp(
            "freeze", "WP-0002-resume", "--baseline", "REQ-0001-resume@3", "--risk-note", "R",
            "--review-receipt", "review-01", "--evidence", "E", code=3,
        )  # fmt: skip
        self.assertIn("uv run gz wp order freeze", output)
        self.assertEqual(_ledger_rows(), before)


class OrderRedirectNamesTests(_LifecycleCase):
    """A redirect names its successor by any of its names (§ 13.3; GHI #1302's review)."""

    def test_a_redirect_hands_the_writer_its_successors_stored_id(self) -> None:
        """GHI #1302's review: `--superseded-by` names an order by any of its names (§ 13.3)."""
        self.new("matcher")
        handed: list[Any] = []

        def record(_catalog: object, _ledger: object, move: Any, **_reads: object) -> None:
            handed.append(move)
            msg = "captured"
            raise OrderLedgerError(msg)

        with (
            patch("gzkit.commands.wp_order.order_move_refusal", return_value=None),
            patch("gzkit.commands.wp_order.record_order_transition", side_effect=record),
        ):
            self.gz(
                "close", "RO-0001", "--decision", "redirect", "--superseded-by", "RO-0002",
                "--attestor", "g0", "--attestation-text", "rework", "--evidence", "e", code=3,
            )  # fmt: skip
        (move,) = handed
        self.assertEqual((move.order, move.superseded_by), ("RO-0001-import", "RO-0002-matcher"))


class OrderDeclareTests(_LifecycleCase):
    """`gz wp order freeze --declare` (RP-12 O6 task 4, rulings 266, 268 and 269)."""

    def test_the_freeze_declares_a_control_by_its_registry(self) -> None:
        """Rulings 266, 268 and 269: `--declare <kind>:<name>` resolves and is booked."""
        skill = Path(".gzkit") / "skills" / "gz-mx"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("", encoding="utf-8")
        self.freeze("--declare", "validator:hexagon-tests", "--declare", "skill:gz-mx")
        self.assertEqual(
            self.moves()[-1]["declared_controls"],
            [
                {
                    "control": "validator:hexagon-tests",
                    "kind": "validator",
                    "surface_name": "hexagon_tests",
                },
                {"control": "skill:gz-mx", "kind": "skill", "surface_name": "gz-mx"},
            ],
        )

    def test_a_declaration_no_registry_resolves_is_refused_and_nothing_written(self) -> None:
        """Rulings 268 and 269: a kind outside the five, or a name not held, is refused."""
        before = _ledger_rows()
        for written, ruling in (
            ("path:src/stamp.py", "rulings 268 and 269"),
            ("validator", "rulings 268 and 269"),
            ("rule:no-such-rule", "rulings 112, 123 and 268"),
        ):
            with self.subTest(written=written):
                refused = self.freeze("--declare", written, code=3)
                self.assertIn(ruling, refused)
                self.assertIn("[--declare <kind>:<name>]", refused)
                self.assertEqual(_ledger_rows(), before)

    def test_a_held_name_outside_the_control_grammar_is_refused_not_raised(self) -> None:
        """Ruling 268: a declared control's name is `<kind>:<name>` in the point grammar.

        A rule file whose name the grammar does not admit resolves on disk; the freeze
        refuses it with the governed exit 3, never a validation traceback.
        """
        rules = Path(".gzkit") / "rules"
        rules.mkdir(parents=True, exist_ok=True)
        (rules / "_private.md").write_text("", encoding="utf-8")
        before = _ledger_rows()
        refused = self.freeze("--declare", "rule:_private", code=3)
        self.assertIn("ruling 268", refused)
        self.assertIn("rule:_private", refused)
        self.assertEqual(_ledger_rows(), before)


class FootprintDropTests(_OrderCase):
    """A change order's dropped path on a repair package (RP-12 ruling 56)."""

    def test_a_drop_on_a_package_never_initiated_names_the_initiation(self) -> None:
        """A path drops only while a package is initiated; the refusal says to initiate it."""
        # given
        before = _ledger_rows()
        # when
        result = self.runner.invoke(
            main,
            ["wp", "change", "RP-0003-idle", "--rung", "change_order", "--attestor", "g0",
             "--operator-text", "change it",
             "--change", "c", "--superseded", "s", "--work-stopped", "--drop-module",
             "src/stamp.py"],
        )  # fmt: skip
        # then
        self.assertEqual(result.exit_code, 3, result.output)
        self.assertEqual(_ledger_rows(), before)
        # output-contract: the recovery step is the refusal's contract
        self.assertIn("Initiate the package first", " ".join(result.output.split()))


class OrderShowTests(_OrderCase):
    def test_show_reads_the_kind_from_the_package(self) -> None:
        self.new("import", "--alias", "O2")
        shown = self.json_of(self.gz("show", "RO-0001-import", "--json"))
        self.assertEqual(shown["record"]["id"], "RO-0001-import")
        self.assertEqual(shown["record"]["work_package"], "RP-0001-stamp")
        self.assertEqual(shown["kind"], "repair")

    def test_show_prints_the_record_beside_its_package(self) -> None:
        # output-contract: the text form is the verb's human rendering.
        self.new("import", "--alias", "O2")
        lines = self.gz("show", "RO-0001-import").splitlines()
        self.assertEqual(lines[0], "RO-0001-import in RP-0001-stamp (repair)")
        self.assertIn("  aliases: O2", lines)
        self.assertIn("  purpose: Restore it.", lines)

    def test_an_unknown_order_exits_1_naming_the_call_that_writes_one(self) -> None:
        output = self.gz("show", "RO-0009-ghost", code=1)
        self.assertIn("--operator-text <words>", output)


def _help_parser(parser: argparse.ArgumentParser, path: list[str]) -> argparse.ArgumentParser:
    """Walk the subparsers to the command ``path`` names.

    Returns:
        That command's parser.

    """
    for name in path:
        actions = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
        parser = actions[0].choices[name]
    return parser


class OrderEpilogTests(unittest.TestCase):
    def test_every_example_parses_as_a_real_invocation(self) -> None:
        """The help's examples are runnable: each parses, every required flag present."""
        parser = _build_parser()
        examples = [
            line.strip()
            for args in (
                ["wp", "order"],
                ["wp", "order", "new"],
                ["wp", "order", "freeze"],
                ["wp", "order", "commence"],
            )
            for line in (_help_parser(parser, args).epilog or "").splitlines()
            if line.strip().startswith("gz ")
        ]
        self.assertGreaterEqual(len(examples), 5)
        for example in examples:
            with self.subTest(example=example):
                parsed = parser.parse_args(shlex.split(example)[1:])
                self.assertTrue(callable(parsed.func))


if __name__ == "__main__":
    unittest.main()
