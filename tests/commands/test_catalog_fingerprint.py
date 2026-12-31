"""Outside changes to the catalog: noticed, traced and reported (REQ-0034, REQ-0037, REQ-0038)."""

import contextlib
import errno
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any, override
from unittest.mock import patch

from gzkit.commands.patch_release import patch_release_cmd
from gzkit.events import CatalogFileSavedEvent, CatalogFileSavingEvent
from gzkit.executables import resolve_executable
from gzkit.file_lock import exclusive_file_lock
from gzkit.governance.trust_audits.catalog import (
    GitUnreadableError,
    Maker,
    OutsideChange,
    Reading,
    Traced,
    read_outside_changes,
    report_outside_changes,
    trace,
)
from gzkit.hooks import commit_ledger
from gzkit.hooks.commit_ledger import main as after_commit
from gzkit.models import catalog_store
from gzkit.models.catalog import GZ_WRITTEN_KINDS
from gzkit.models.catalog_store import field_digests, swap_files
from gzkit.traceability import covers
from gzkit.validate_pkg.ledger_check import validate_ledger
from tests.adr.test_patch_release import _build_mock_git_cmd, _build_mock_run_exec
from tests.commands.test_catalog_admit import _CATALOG, _LEDGER, _admission, _rows
from tests.commands.test_catalog_edit import _FIRST, _OUT, _PACKAGE, _EditCase
from tests.commands.test_wp_order_acceptance import _OrderAcceptance
from tests.test_order_ledger_landed import _git

if TYPE_CHECKING:
    from collections.abc import Callable

    from gzkit.ledger import Ledger

_NOTICED = "REQ-0037-outside-change-nothing-lost"
_TRACED = "REQ-0038-outside-change-session-from-git"
_RUNS = "REQ-0034-outside-change-check-runs"
_CHORES = Path(__file__).resolve().parents[2] / ".gzkit" / "chores"
_REPORT = "gzkit.governance.trust_audits.catalog.read_outside_changes"
_SAVING = "catalog_file_saving"
_SAVED = "catalog_file_saved"
_SWAP = "gzkit.models.catalog_store._swap_in"
_SWAP_CALL = "gzkit.models.catalog_store.swap_files"
_S1, _S2 = "s-1", "s-2"
#: The step after a commit leaves its rows in the ledger, uncommitted.
_STASHING = ("-c", "rebase.autoStash=true")


def _words(output: str) -> str:
    return " ".join(output.split())


def _chore() -> Any:
    """Load the chore's script as the registry's command runs it."""
    script = _CHORES / "catalog-fingerprints" / "check_fingerprints.py"
    spec = importlib.util.spec_from_file_location("check_fingerprints", script)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _path(kind: str) -> str:
    return f"data/catalog/{kind}.json"


def _id(entry: dict[str, Any]) -> str:
    return str(entry.get("id") or entry["code"])


class FingerprintCase(_EditCase):
    """A catalog whose records gz wrote, and hands that change it."""

    def capability(self, name: str) -> None:
        named = ("--family", "RQW", "--name", name, "--scope", "One.")
        self.gz("catalog", "capability", *named)

    def order(self, slug: str) -> None:
        self.open_order(_PACKAGE, slug)

    def evidence(self, item: str, package: str = _PACKAGE) -> None:
        self.gz("wp", "evidence", package, "--oqe", item)

    def rts(self, slug: str) -> None:
        self.gz("mx", "rts", "new", "--slug", slug, "--why", "The check.", "--check", "C")

    def hand(self, kind: str, change: Callable[[list[dict[str, Any]]], None]) -> None:
        """Change a file's records as an editor would."""
        path = _CATALOG / f"{kind}.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        change(payload[kind])
        path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")

    def set(self, kind: str, field: str, value: object, index: int = 0) -> object:
        """Set one field by hand.

        Returns:
            What the field held before.

        """
        old: list[object] = []

        def change(records: list[dict[str, Any]]) -> None:
            old.append(records[index][field])
            records[index][field] = value

        self.hand(kind, change)
        return old[0]

    def changes(self) -> list[OutsideChange]:
        return list(read_outside_changes(Path.cwd()).changes)


class NoticedCase(FingerprintCase):
    def reading(self) -> Reading:
        return read_outside_changes(Path.cwd())

    def saves(self, kind: str) -> list[dict[str, Any]]:
        return [row for row in _rows(_SAVING) if row["id"] == _path(kind)]

    def drop_end(self) -> None:
        """Take the newest save's second row off the ledger, as a stop before it would."""
        lines = _LEDGER.read_text(encoding="utf-8").splitlines(keepends=True)
        last = max(i for i, line in enumerate(lines) if f'"event":"{_SAVED}"' in line)
        kept = [
            line
            for i, line in enumerate(lines)
            if i < last or (i > last and "catalog_write_finished" not in line)
        ]
        _LEDGER.write_text("".join(kept), encoding="utf-8")


class NoticedTests(NoticedCase):
    """What the check says of each kind of change."""

    def verbs(self) -> list[tuple[str, Callable[[], object]]]:
        """Return a call of each verb that writes a catalog file, with the file it writes."""
        words = ("--slug", "again", "--statement", "S.", "--criterion", "s|o|e")
        kind = ("--kind", "BEHAVIOR")
        named = ("--attestor", "g0", "--operator-text", "Go.")
        spec = ("--specification", "docs/design/outcomes/OUT-0001-intake.md")
        change = ("--rung", "change_order", "--work-stopped", "--change", "C", "--superseded", "S")
        na = ("--initial-conditions", "--procedure", "--test-and-inspection")
        draft = ("--kind", "work", "--slug", "build", "--outcome", _OUT, "--system-restoration",
                 "NA", *(part for flag in na for part in (flag, "NA")))  # fmt: skip
        return [
            ("capabilities", lambda: self.capability("one")),
            ("capabilities", lambda: self.capability("two")),
            ("orders", lambda: self.order("one")),
            ("orders", lambda: self.order("two")),
            ("return_to_service", lambda: self.rts("one")),
            ("return_to_service", lambda: self.rts("two")),
            ("return_to_service", lambda: self.gz("mx", "rts", "carry", "RTS-0001-one", _PACKAGE)),
            ("work_packages", lambda: self.evidence("a")),
            ("work_packages", lambda: self.gz("wp", "attach", _PACKAGE, "--issue", "1302")),
            ("work_packages", lambda: self.gz(
                "wp", "change", _PACKAGE, *change, *named, "--module", "reqs.json")),
            ("work_packages", lambda: self.gz("wp", "new", *draft)),
            ("reqs", lambda: self.gz("wp", "req", "new", _PACKAGE, *words, *kind,
                                     "--problem-report", "1301")),
            ("reqs", lambda: self.gz("catalog", "req", "--outcome", _OUT, *words, *kind)),
            ("reqs", lambda: self.edit(_FIRST, "statement", "Clearer.")),
            ("outcomes", lambda: self.edit(_OUT, "owner", "crew")),
            ("outcomes", lambda: self.gz("catalog", "approve", _OUT, *spec, *named)),
            ("outcomes", lambda: self.gz("catalog", "withdraw", "OUT-0002-other", *named)),
        ]  # fmt: skip

    @covers(_NOTICED)
    def test_every_verb_books_its_save_before_and_after_the_file(self) -> None:
        """Criterion 1: each verb that writes one of the six files."""
        self.repair()
        self.enterContext(patch("gzkit.commands.wp.tag_issues"))  # GitHub's part of an attach
        self.gz("catalog", "transition", _OUT, "--to", "designing", "--operator-text", "Go.")
        for number, (store, verb) in enumerate(self.verbs()):
            with self.subTest(verb=number, store=store):
                path = _CATALOG / f"{store}.json"
                before = {_id(e): e for e in json.loads(path.read_text("utf-8"))[store]}
                first, count = not self.saves(store), len(_rows(_SAVED))
                verb()
                after = {_id(e): e for e in json.loads(path.read_text("utf-8"))[store]}
                row = self.saves(store)[-1]
                self.assertEqual(_rows(_SAVED)[count]["saving"], row["ts"])
                self.assertEqual(len(_rows(_SAVED)), count + 1)
                changed = {}
                for name, entry in after.items():
                    old, new = field_digests(before.get(name)), field_digests(entry)
                    changed[name] = {
                        field: [old.get(field), new.get(field)]
                        for field in {*old, *new}
                        if first or old.get(field) != new.get(field)
                    }
                want = {name: fields for name, fields in changed.items() if fields}
                self.assertEqual(row["records"], want)
                self.assertEqual(set(row["created"]), {*after} - {*before})
        self.assertEqual(
            [e.message for e in validate_ledger(_LEDGER) if "catalog_" in e.message], []
        )
        self.assertEqual(self.reading().changes, ())
        self.assertEqual(self.reading().unfinished, ())
        # an admission writes both files, each between its own rows
        self.assertEqual([len(self.saves(k)) > 0 for k in ("outcomes", "reqs")], [True, True])

    @covers(_NOTICED)
    def test_a_one_row_save_from_before_reads_as_finished(self) -> None:
        """Criterion 2."""
        self.repair()
        held = json.loads((_CATALOG / "work_packages.json").read_text(encoding="utf-8"))
        records = {e["id"]: field_digests(e) for e in held["work_packages"]}
        old = {"schema": "gzkit.ledger.v1", "event": _SAVED, "id": _path("work_packages")}
        with _LEDGER.open("a", encoding="utf-8") as ledger:
            row = {**old, "ts": datetime.now(UTC).isoformat(), "records": records}
            ledger.write(json.dumps(row, separators=(",", ":")) + "\n")
        booked = _LEDGER.read_bytes()
        self.assertNotIn(_path("work_packages"), self.reading().unmarked)
        self.assertEqual(self.reading()[:2], ((), ()))
        self.set("work_packages", "procedure", "By hand.")
        self.assertEqual([c.fields for c in self.changes()], [("procedure",)])
        self.assertEqual(_LEDGER.read_bytes(), booked)

    @covers(_NOTICED)
    def test_layout_and_header_are_not_a_change(self) -> None:
        """Criterion 3."""
        self.repair()
        self.evidence("a")
        for kind in ("work_packages", "reqs", "outcomes"):
            path = _CATALOG / f"{kind}.json"
            payload = json.loads(path.read_text(encoding="utf-8")) | {"_doc": "Another."}
            path.write_text(json.dumps(payload, indent=7), encoding="utf-8")
        self.assertEqual(self.reading()[:2], ((), ()))

    @covers(_NOTICED)
    def test_a_hand_change_is_named_until_it_is_put_back(self) -> None:
        """Criteria 4 and 5: put back by hand, and by the command that sets it."""
        self.repair()
        self.evidence("a")
        for kind, field, record in (
            ("work_packages", "procedure", _PACKAGE),
            ("outcomes", "owner", _OUT),
            ("reqs", "statement", _FIRST),
        ):
            with self.subTest(kind):
                old = self.set(kind, field, "By hand.")
                (found,) = self.changes()
                self.assertEqual(found, OutsideChange(_path(kind), record, "changed", (field,)))
                self.assertIn("changed outside gz; restore it", found.message)
                self.set(kind, field, old)
                self.assertEqual(self.changes(), [])
        self.set("work_packages", "oqe", [])
        self.assertEqual([c.fields for c in self.changes()], [("oqe",)])
        self.evidence("a")
        self.assertEqual(self.changes(), [])

    @covers(_NOTICED)
    def test_a_record_added_removed_or_held_twice_is_named(self) -> None:
        """Criteria 4 and 5."""
        self.repair()
        self.evidence("a")
        for kind, record in (("work_packages", _PACKAGE), ("reqs", _FIRST)):
            with self.subTest(kind):
                path = _CATALOG / f"{kind}.json"
                clean = path.read_bytes()
                new = record.split("-")[0] + "-0099-byhand"
                for change, name, how in (
                    (lambda held: held.__delitem__(0), record, "removed"),
                    (lambda held, new=new: held.append({**held[0], "id": new}), new, "added"),
                    (lambda held: held.append(dict(held[0])), record, "added"),
                ):
                    self.hand(kind, change)
                    self.assertEqual(self.changes(), [OutsideChange(_path(kind), name, how)])
                    path.write_bytes(clean)
                    self.assertEqual(self.changes(), [])

    @covers(_NOTICED)
    def test_later_saves_do_not_hide_a_hand_change(self) -> None:
        """Criterion 6: another field and another record, saved twice, and a converted value."""
        self.repair()
        self.evidence("a")
        self.capability("one")
        self.set("work_packages", "procedure", "By hand.")
        self.set("capabilities", "retired", "false")
        for item in ("b", "c"):
            self.evidence(item)
            self.capability(item)
        found = {(c.path, c.how, c.fields) for c in self.changes()}
        want = {("work_packages", "procedure"), ("capabilities", "retired")}
        self.assertEqual(found, {(_path(kind), "changed", (field,)) for kind, field in want})
        held = json.loads((_CATALOG / "capabilities.json").read_text(encoding="utf-8"))
        self.assertEqual(held["capabilities"][0]["retired"], "false")

    @covers(_NOTICED)
    def test_a_value_python_calls_equal_is_still_written(self) -> None:
        """Criterion 1: what the rows say was left is what the file holds, 1.0 made 1."""
        self.edit(_FIRST, "statement", "Clear.")
        held = self.saves("reqs")[-1]
        entry = json.loads((_CATALOG / "reqs.json").read_text("utf-8"))["reqs"][0]
        ledger = catalog_store.project_ledger(Path.cwd())
        for value in (1.0, 1):

            def book(_booked: object, value: float = value) -> None:
                read = {**entry, "weight": 1.0} if isinstance(value, int) else entry
                fields = {"weight": value}
                catalog_store.set_record_fields(
                    Path.cwd(), "reqs", _FIRST, fields, read=read, ledger=ledger
                )

            ledger.book_checked_act(lambda _reading: [], then=book)
            self.assertEqual(self.reading()[:2], ((), ()))
        self.assertNotEqual(self.saves("reqs")[-1], held)
        self.assertIn('"weight": 1\n', (_CATALOG / "reqs.json").read_text("utf-8"))

    @covers(_NOTICED)
    def test_a_change_no_reader_of_json_would_show_is_named(self) -> None:
        """Criterion 4: a digit a float drops, a name given twice, and text made a number."""
        for number, statement in enumerate(("Clear.", "1.0000000000000001", '"1"')):
            self.edit(_FIRST, "statement", statement)
            path = _CATALOG / "reqs.json"
            held, said = path.read_text("utf-8"), json.dumps(statement)
            for name, mine in (
                ("statement", held.replace('"statement":', '"statement": "Mine.", "statement":')),
                ("statement", held.replace(f": {said}", ": 1.0000000000000001")),
                (
                    "revision",
                    re.sub(r'"revision": (\d+)', r'"revision": \1.0000000000000001', held),
                ),
            ):
                with self.subTest(number=number, name=name):
                    self.assertNotEqual(mine, held)
                    path.write_text(mine, "utf-8")
                    fields = {field for change in self.changes() for field in change.fields}
                    self.assertIn(name, fields)
                    path.write_text(held, "utf-8")
                    self.assertEqual(self.changes(), [])

    @covers(_NOTICED)
    def test_a_save_over_the_changed_field_leaves_it_reported(self) -> None:
        """Criterion 10: saved over twice, once more unfinished, then put back."""
        self.repair()
        self.evidence("a")
        self.set("work_packages", "oqe", ["a", "by hand"])
        self.evidence("b")
        self.evidence("c")
        want = OutsideChange(_path("work_packages"), _PACKAGE, "changed", ("oqe",))
        self.assertEqual(self.changes(), [want])
        self.evidence("d")
        self.drop_end()
        self.assertEqual(self.changes(), [want])
        self.capability("one")
        self.set("work_packages", "oqe", ["a"])
        self.assertEqual(self.changes(), [])
        self.evidence("b")
        self.assertEqual(self.reading()[:2], ((), ()))


class SavedTests(NoticedCase):
    """What each save books, finished, unfinished, or beside another."""

    @covers(_NOTICED)
    def test_a_record_added_by_hand_is_never_adopted(self) -> None:
        """Criterion 11."""
        self.repair()
        self.evidence("a")
        new = "RP-0016-byhand"
        self.hand("work_packages", lambda held: held.append({**held[0], "id": new, "issues": [2]}))
        want = [OutsideChange(_path("work_packages"), new, "added")]
        self.gz("wp", "initiate", new, "--operator-text", "open it")
        self.evidence("b", new)
        self.assertEqual(self.changes(), want)
        self.evidence("c")
        self.assertEqual(self.changes(), want)
        self.hand("work_packages", lambda held: held.__delitem__(-1))
        self.assertEqual(self.changes(), [])

    @covers(_NOTICED)
    def test_a_default_gz_fills_in_does_not_adopt_a_record_added_by_hand(self) -> None:
        """Criterion 11: the record lacks a field its model gives a default."""
        self.repair()
        self.evidence("a")
        new = "RP-0016-byhand"

        def add(held: list[dict[str, Any]]) -> None:
            bare = {k: v for k, v in held[0].items() if k != "modules"}
            held.append({**bare, "id": new, "issues": [2]})

        self.hand("work_packages", add)
        self.gz("wp", "initiate", new, "--operator-text", "open it")
        change = ("--rung", "change_order", "--work-stopped", "--change", "C", "--superseded", "S")
        named = ("--attestor", "g0", "--operator-text", "Go.")
        self.gz("wp", "change", new, *change, *named, "--module", "reqs.json")
        self.assertIn("modules", self.saves("work_packages")[-1]["records"][new])
        self.assertEqual(self.changes(), [OutsideChange(_path("work_packages"), new, "added")])
        self.hand("work_packages", lambda held: held.__delitem__(-1))
        self.assertEqual(self.changes(), [])

    @covers(_NOTICED)
    def test_each_attempt_at_a_save_books_its_own_rows(self) -> None:
        """Criteria 1 and 13: a failed edit, a resume that fails, and the one that ends it."""
        self.failed_edit(_FIRST, "statement", "Clearer.")
        blocker = _CATALOG / "reqs.json.gz.tmp"
        for code in (3, 0):
            if code:
                blocker.mkdir()
            opened, ended = len(self.saves("reqs")), len(_rows(_SAVED))
            self.gz("catalog", "edit", _FIRST, "--resume", code=code)
            self.assertEqual(len(self.saves("reqs")), opened + 1)
            self.assertEqual(len(_rows(_SAVED)), ended + (0 if code else 1))
            if code:
                blocker.rmdir()
        self.assertEqual(self.reading()[:2], ((), ()))

    def during(self, act: Callable[[], object]) -> Any:
        """Run *act* once, between a command's reading of the catalog and its write."""
        write = catalog_store.save_store
        waiting = [act]

        def interrupted(*args: Any) -> None:
            if waiting:
                waiting.pop()()
            write(*args)

        return patch("gzkit.work_package_store.save_store", interrupted)

    @covers(_NOTICED)
    def test_a_hand_change_made_while_a_command_runs_is_kept(self) -> None:
        """Criterion 6; one to the very field the command sets stops the write."""
        self.repair()
        self.evidence("a")
        with self.during(lambda: self.set("work_packages", "procedure", "By hand.")):
            self.evidence("b")
        self.assertEqual([c.fields for c in self.changes()], [("procedure",)])
        held = json.loads((_CATALOG / "work_packages.json").read_text("utf-8"))["work_packages"][0]
        self.assertEqual((held["procedure"], held["oqe"]), ("By hand.", ["a", "b"]))
        with self.during(lambda: self.set("work_packages", "oqe", ["by hand"])):
            output = self.gz("wp", "evidence", _PACKAGE, "--oqe", "c", code=2)
        self.assertIn("(oqe) was changed while the command ran", output)
        fields = [c.fields for c in self.changes()]
        self.assertEqual(fields, [("oqe", "procedure")])

    @covers(_NOTICED)
    def test_the_ledgers_schema_holds_every_field_of_a_saves_rows(self) -> None:
        """Criterion 1: each field the two rows carry is declared, and one of a wrong kind fails."""
        source = Path(catalog_store.__file__).parents[1] / "schemas" / "ledger.json"
        declared = json.loads(source.read_text(encoding="utf-8"))["events"]
        base = {"schema_", "event", "id", "ts", "parent"}
        for model, name in ((CatalogFileSavingEvent, _SAVING), (CatalogFileSavedEvent, _SAVED)):
            with self.subTest(name):
                self.assertEqual({*model.model_fields} - base, {*declared[name]["properties"]})
        self.edit(_FIRST, "statement", "Clear.")
        good = _LEDGER.read_text(encoding="utf-8")
        for event, field in ((_SAVING, "created"), (_SAVED, "saving")):
            with self.subTest(event):
                row = _rows(event)[-1]
                bad = json.dumps({**row, field: 7}, separators=(",", ":"))
                _LEDGER.write_text(f"{good}{bad}\n", encoding="utf-8")
                found = [e.message for e in validate_ledger(_LEDGER) if field in e.message]
                self.assertEqual(len(found), 1, found)

    @covers(_NOTICED)
    def test_two_commands_on_one_file_both_land(self) -> None:
        """Criterion 1: each command reads, stages and writes as the only one doing so."""
        self.repair()
        self.evidence("a")
        root, items = Path.cwd(), [f"item {number}" for number in range(6)]
        call = "import sys; from gzkit.cli import main; sys.exit(main(sys.argv[1:]))"
        running = [
            subprocess.Popen(  # noqa: S603 — this interpreter and a fixed gz call
                [sys.executable, "-c", call, "wp", "evidence", _PACKAGE, "--oqe", item],
                cwd=root,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            for item in items
        ]
        self.assertEqual([process.wait(timeout=60) for process in running], [0] * len(items))
        held = json.loads((_CATALOG / "work_packages.json").read_text("utf-8"))["work_packages"][0]
        self.assertEqual(sorted(held["oqe"]), ["a", *items])
        self.assertEqual(self.reading()[:2], ((), ()))

    @covers(_NOTICED)
    def test_a_save_that_lands_while_the_check_reads_is_no_outside_change(self) -> None:
        """Criterion 3: the check reads again until nothing moved, and leaves no file behind."""
        self.edit(_FIRST, "statement", "Clear.")
        replay, waiting = catalog_store.saved_files, ["Clearer.", "Clearest."]

        def interrupted(ledger: Ledger) -> dict[str, catalog_store.SavedFile]:
            files = replay(ledger)
            if waiting:
                self.edit(_FIRST, "statement", waiting.pop(0))
            return files

        Path(".gzkit/ledger.jsonl.lock").unlink()
        self.assertEqual(self.changes(), [])
        self.assertFalse(Path(".gzkit/ledger.jsonl.lock").exists())
        with patch("gzkit.governance.trust_audits.catalog.saved_files", interrupted):
            self.assertEqual(self.reading()[:2], ((), ()))
        self.assertEqual(waiting, [])

    @covers(_NOTICED)
    def test_a_save_that_did_not_finish_says_so_and_is_settled(self) -> None:
        """Criteria 12 and 13: its file written or not, with a resume and without one."""
        self.repair()
        self.evidence("a")
        resume = ("catalog", "edit", _FIRST, "--resume")
        cases: list[tuple[str, str, str, Callable[[], object], Callable[[], object]]] = [
            ("reqs", _FIRST, "statement", lambda: self.edit(_FIRST, "statement", "Clearer."),
             lambda: self.gz(*resume)),
            ("work_packages", _PACKAGE, "oqe", lambda: self.evidence("b"),
             lambda: self.evidence("c")),
        ]  # fmt: skip
        start = {path: path.read_bytes() for path in (*_CATALOG.glob("*.json"), _LEDGER)}
        for kind, record, field, save, settle in cases:
            for written in (False, True):
                with self.subTest(kind, written=written):
                    for path, content in start.items():
                        path.write_bytes(content)
                    if written:
                        save()
                        self.drop_end()
                    else:
                        with (
                            patch(_SWAP, side_effect=OSError("full")),
                            self.assertRaises((OSError, AssertionError)),
                        ):
                            save()
                    reading = self.reading()
                    self.assertEqual(reading.changes, ())
                    (stopped,) = reading.unfinished
                    self.assertEqual((stopped.path, stopped.records), (_path(kind), (record,)))
                    self.assertIn("did not finish or is still running", stopped.message)
                    # a third value is an outside change, cleared by either known one
                    now = self.set(kind, field, "By hand." if kind == "reqs" else ["by hand"])
                    self.assertEqual([c.fields for c in self.changes()], [(field,)])
                    self.set(kind, field, now)
                    self.assertEqual(self.changes(), [])
                    settle()
                    self.assertEqual(self.reading()[:2], ((), ()))
                    booked = _LEDGER.read_bytes()
                    if kind == "reqs":
                        self.gz(*resume)
                        self.assertEqual(_LEDGER.read_bytes(), booked)

    @covers(_NOTICED)
    def test_settling_a_save_blesses_no_change_made_before_it(self) -> None:
        """Criterion 13."""
        self.repair()
        self.evidence("a")
        self.set("work_packages", "oqe", ["by hand"])
        self.evidence("b")
        self.drop_end()
        self.evidence("c")
        self.assertEqual([c.fields for c in self.changes()], [("oqe",)])
        self.assertEqual(self.reading().unfinished, ())

    @covers(_NOTICED)
    def test_a_ledgers_first_save_that_failed_is_unfinished(self) -> None:
        """Criterion 12: an admission stopped at either file, then resumed."""
        for stopped in ("outcomes", "reqs"):
            with self.subTest(stopped):
                for kind in ("outcomes", "reqs"):
                    self.hand(kind, lambda held: held.clear())
                rows = _LEDGER.read_text(encoding="utf-8").splitlines(keepends=True)
                others = [r for r in rows if not re.search(r'"event":"(catalog|outcome)_', r)]
                _LEDGER.write_text("".join(others), encoding="utf-8")
                blocker = _CATALOG / f"{stopped}.json.gz.tmp"
                blocker.mkdir()
                self.gz("catalog", "admit", *_admission("late", reqs=self.drafts("late")), code=3)
                blocker.rmdir()
                reading = self.reading()
                self.assertEqual(reading.changes, ())
                self.assertEqual([save.path for save in reading.unfinished], [_path(stopped)])
                self.gz("catalog", "admit", "--resume", "OUT-0001-late")
                self.assertEqual(self.reading()[:2], ((), ()))

    @covers(_NOTICED)
    def test_a_file_never_saved_is_said_to_have_no_fingerprint(self) -> None:
        """Criterion 14."""
        self.set("capabilities", "name", "By hand.")
        reading = self.reading()
        self.assertEqual(reading.changes, ())
        self.assertIn(_path("capabilities"), reading.unmarked)
        self.capability("one")
        self.assertNotIn(_path("capabilities"), self.reading().unmarked)


def _at(ts: str, seconds: int = 0) -> str:
    """Return a commit date in a save's own second, or some seconds from it."""
    return (datetime.fromisoformat(ts) + timedelta(seconds=seconds)).isoformat()


class SwapCase(NoticedCase):
    """Puts an editor, or a stop, between a save's reading of its file and its end."""

    def before_swap(self, act: Callable[[], object]) -> Any:
        """Run *act* once, after a save's first row is booked and before its file is replaced."""
        swap = catalog_store._swap_in
        waiting = [act]

        def interrupted(*args: Any) -> bool:
            if waiting:
                waiting.pop()()
            return swap(*args)

        return patch(_SWAP, interrupted)

    def at_swap(self, *acts: Callable[[], object]) -> Any:
        """Run each act in turn in the instant before a swap, after gz's last reading."""
        waiting = list(acts)

        def interrupted(one: Path, other: Path) -> Path:
            if waiting:
                waiting.pop(0)()
            return swap_files(one, other)

        return patch(_SWAP_CALL, interrupted)

    def saved(self, text: str | None) -> None:
        """Save the package's procedure as an editor would, if there is a text to save."""
        if text is not None:
            self.set("work_packages", "procedure", text)

    def around(self, editors: dict[tuple[int, str], str]) -> Callable[[Path, Path], Path]:
        """Swap, an editor saving before or after the swaps named by their number."""
        swapped: list[int] = []

        def swap(one: Path, other: Path) -> Path:
            swapped.append(1)
            self.saved(editors.get((len(swapped), "in")))
            came_out = swap_files(one, other)
            self.saved(editors.get((len(swapped), "out")))
            return came_out

        return swap

    def package(self) -> dict[str, Any]:
        held = json.loads((_CATALOG / "work_packages.json").read_text("utf-8"))["work_packages"]
        return dict(held[0])

    def beside(self) -> list[str]:
        """Name what stands beside the catalog files."""
        return sorted(p.name for p in _CATALOG.iterdir() if p.suffix != ".json" and p.is_file())


class SwapTests(SwapCase):
    """What becomes of an editor's save made while gz saves."""

    @covers(_NOTICED)
    def test_an_editors_save_before_the_swap_is_kept(self) -> None:
        """Criterion 7: before gz's last reading, and in the instant between it and the swap."""
        self.repair()
        self.evidence("a")
        for item, when in (("b", self.before_swap), ("c", self.at_swap)):
            with self.subTest(when=when.__name__):
                opened, by_hand = len(self.saves("work_packages")), f"By hand, {item}."
                with when(lambda text=by_hand: self.set("work_packages", "procedure", text)):
                    self.evidence(item)
                held = self.package()
                self.assertEqual((held["procedure"], held["oqe"][-1]), (by_hand, item))
                self.assertEqual([c.fields for c in self.changes()], [("procedure",)])
                self.assertEqual(self.reading().unfinished, ())
                self.assertEqual(len(self.saves("work_packages")), opened + 2)
                self.assertEqual(self.beside(), [])

    @covers(_NOTICED)
    def test_no_editors_save_around_the_swaps_is_lost(self) -> None:
        """Criterion 7: the latest is in the file, each earlier one kept and named until gone."""
        self.repair()
        self.evidence("a")
        path = _CATALOG / "work_packages.json"
        old = path.read_text("utf-8")  # what every editor opened
        procedure = f'"procedure": {json.dumps(self.package()["procedure"])}'

        def saves(text: str) -> Callable[[], object]:
            mine = old.replace(procedure, f'"procedure": "{text}"', 1)
            return lambda: path.write_text(mine, "utf-8")

        with self.at_swap(*map(saves, ("One.", "Two.", "Three."))):
            self.evidence("b")
        held = self.package()
        self.assertEqual((held["procedure"], held["oqe"]), ("Three.", ["a", "b"]))
        copies = "".join((_CATALOG / name).read_text("utf-8") for name in self.beside())
        self.assertEqual(
            [copies.count(f'"{text}."') for text in ("One", "Two", "Three")], [1, 1, 0]
        )
        path.write_text(path.read_text("utf-8").replace('"Three."', procedure[13:]), "utf-8")
        self.assertEqual(self.changes(), [])
        chore = _chore()
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(chore.main(), 3)
        for name in self.beside():
            self.assertIn(name, said.getvalue())
            (_CATALOG / name).unlink()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(chore.main(), 0)

    @covers(_NOTICED)
    def test_no_editors_save_after_the_file_is_put_back_loses_an_earlier_one(self) -> None:
        """Criterion 7: at once, or as gz tries again; the later is in the file."""
        self.repair()
        self.evidence("a")
        for item, after, before in (("b", 2, -1), ("c", -1, 3)):
            with self.subTest(item):
                editors = {(1, "in"): "First editor.", (after, "out"): "Second editor."}
                editors[before, "in"] = "Second editor."
                around = self.around(editors)
                with patch(_SWAP_CALL, around):
                    self.evidence(item)
                self.assertEqual(self.package()["procedure"], "Second editor.")
                self.assertIn(item, self.package()["oqe"])
                copies = [(_CATALOG / copy).read_text("utf-8") for copy in self.beside()]
                self.assertTrue(any("First editor." in copy for copy in copies))
                for copy in self.beside():
                    (_CATALOG / copy).unlink()

    @covers(_NOTICED)
    def test_a_stop_between_the_swaps_keeps_the_editors_copy(self) -> None:
        """Criterion 7: the next save writes over no copy, and the check names it."""
        self.repair()
        self.evidence("a")

        def stop() -> None:
            raise KeyboardInterrupt

        hand = self.at_swap(lambda: self.set("work_packages", "procedure", "By hand."), stop)
        with hand:
            self.gz("wp", "evidence", _PACKAGE, "--oqe", "b", code=130)
        self.assertEqual(len(self.reading().unfinished), 1)
        named = " ".join(copy.message for copy in self.reading().kept)
        self.assertGreater(len(self.beside()), 0)
        for name in self.beside():
            self.assertIn(name, named)
        self.assertIn("By hand.", "".join((_CATALOG / n).read_text("utf-8") for n in self.beside()))
        self.evidence("c")
        self.assertEqual(self.reading().unfinished, ())
        (kept,) = self.beside()
        self.assertIn("By hand.", (_CATALOG / kept).read_text("utf-8"))
        self.assertIn(kept, self.reading().kept[0].message)

    @covers(_NOTICED)
    def test_a_stop_just_after_the_file_is_put_back_leaves_the_copy_to_its_owner(self) -> None:
        """Criterion 7: the file holds the same, and a later save takes no copy away."""
        self.repair()
        self.evidence("a")
        swap = self.around({(1, "in"): "By hand."})
        swapped: list[int] = []

        def stops(one: Path, other: Path) -> Path:
            came_out = swap(one, other)
            swapped.append(1)
            if len(swapped) == len(("in", "back")):
                raise KeyboardInterrupt
            return came_out

        with patch(_SWAP_CALL, stops):
            self.gz("wp", "evidence", _PACKAGE, "--oqe", "b", code=130)
        self.assertEqual(self.package()["procedure"], "By hand.")
        self.evidence("c")
        copies = {copy: (_CATALOG / copy).read_text("utf-8") for copy in self.beside()}
        (mine,) = [name for name, text in copies.items() if "By hand." in text]
        self.assertIn(mine, " ".join(copy.message for copy in self.reading().kept))

    @covers(_NOTICED)
    def test_an_old_copy_saved_after_the_swap_is_a_hand_change(self) -> None:
        """Criterion 7: the check reports what it undid."""
        self.repair()
        self.evidence("a")
        path = _CATALOG / "work_packages.json"
        old = path.read_bytes()
        self.evidence("b")
        path.write_bytes(old)
        self.assertEqual([c.fields for c in self.changes()], [("oqe",)])

    def refused_over_a_hand(self, kind: str, field: str, value: object, *args: str) -> str:
        """Run a verb that sets the field an editor sets just before the swap.

        Returns:
            What the refusal said.

        """
        code = 2 if kind == "work_packages" else 3
        with self.at_swap(lambda: self.set(kind, field, value)):
            output = _words(self.gz(*args, code=code))
        held = json.loads((_CATALOG / f"{kind}.json").read_text("utf-8"))[kind][0]
        self.assertEqual(held[field], value)
        self.assertIn("was changed while the command ran", output)
        self.assertEqual(self.reading().unfinished, ())
        return output

    @covers(_NOTICED)
    def test_evidence_is_refused_where_an_editor_set_it(self) -> None:
        """Criterion 7."""
        self.repair()
        self.evidence("a")
        args = ("wp", "evidence", _PACKAGE, "--oqe", "b")
        self.refused_over_a_hand("work_packages", "oqe", ["by hand"], *args)
        self.assertEqual([c.fields for c in self.changes()], [("oqe",)])

    @covers(_NOTICED)
    def test_a_booked_act_is_refused_where_an_editor_set_its_field(self) -> None:
        """Criterion 7: an approval, a withdrawal and an edit; each names what finishes it."""
        named = ("--attestor", "g0", "--operator-text", "Go.")
        path = "docs/design/outcomes/OUT-0001-intake.md"
        who = ("--editor", "a", "--approver", "b")
        for kind, field, value, args in (
            ("outcomes", "specification", "docs/design/outcomes/by-hand.md",
             ("catalog", "approve", _OUT, "--specification", path, *named)),
            ("reqs", "statement", "By hand.",
             ("catalog", "edit", _FIRST, "--field", "statement", "--value", "Clear.", *who)),
        ):  # fmt: skip
            with self.subTest(args[1]):
                if args[1] == "approve":
                    self.gz("catalog", "transition", _OUT, "--to", "designing",
                            "--operator-text", "Go.")  # fmt: skip
                before = json.loads((_CATALOG / f"{kind}.json").read_text("utf-8"))[kind][0][field]
                output = self.refused_over_a_hand(kind, field, value, *args)
                self.assertIn("--resume", output)
                self.set(kind, field, before)
                self.gz("catalog", args[1], args[2], "--resume")
                self.assertEqual(self.reading()[:2], ((), ()))

    @covers(_NOTICED)
    def test_a_save_is_made_from_the_very_bytes_it_checks(self) -> None:
        """Criterion 7: an editor saves, and another puts the file back, while gz reads it."""
        self.repair()
        self.evidence("a")
        path = _CATALOG / "work_packages.json"
        before = path.read_bytes()
        read = Path.read_bytes
        waiting = [lambda: self.set("work_packages", "procedure", "First editor.")]

        def then_saved(file: Path) -> bytes:
            held = read(file)
            if file.name == path.name:
                if waiting:
                    waiting.pop()()
                elif read(file) != before:
                    path.write_bytes(before)
            return held

        with patch.object(Path, "read_bytes", then_saved):
            self.evidence("b")
        self.assertNotEqual(self.package()["procedure"], "First editor.")
        self.assertEqual(self.package()["oqe"], ["a", "b"])
        self.assertEqual(self.reading()[:2], ((), ()))

    @covers(_NOTICED)
    def test_a_stop_while_a_copy_is_kept_leaves_the_copy_it_came_from(self) -> None:
        """Criterion 7: a part of a copy never stands for the whole."""
        self.repair()
        self.evidence("a")
        left = _CATALOG / "work_packages.json.gz.tmp"
        mine = (_CATALOG / "work_packages.json").read_text("utf-8").replace('"a"', '"by hand"')
        left.write_text(mine, "utf-8")
        write = catalog_store._write_through

        def stops(path: Path, held: bytes) -> None:
            write(path, held[:35])
            raise KeyboardInterrupt

        with patch.object(catalog_store, "_write_through", stops):
            self.gz("wp", "evidence", _PACKAGE, "--oqe", "b", code=130)
        self.assertEqual(left.read_text("utf-8"), mine)
        self.evidence("c")
        self.assertFalse(left.exists())
        copies = [(_CATALOG / copy).read_text("utf-8") for copy in self.beside()]
        self.assertEqual(copies, [mine])


class GivenUpTests(SwapCase):
    """What a save that could not be made leaves in the file, beside it and on the ledger."""

    @covers(_NOTICED)
    def test_a_file_an_editor_took_away_is_not_written(self) -> None:
        """Criteria 7 and 8: gone before the last reading, and in the instant before the swap."""
        self.repair()
        self.evidence("a")
        path = _CATALOG / "work_packages.json"
        held = path.read_bytes()
        for when in (self.before_swap, self.at_swap):
            with self.subTest(when=when.__name__):
                with when(path.unlink):
                    self.gz("wp", "evidence", _PACKAGE, "--oqe", "b", code=2)
                self.assertFalse(path.exists())
                path.write_bytes(held)
                self.assertEqual((self.reading()[:2], self.beside()), (((), ()), []))

    @covers(_NOTICED)
    def test_a_file_taken_away_and_put_back_leaves_no_save_open(self) -> None:
        """Criteria 7 and 8: gone as gz opens it, and as gz puts an editor's save back."""
        self.repair()
        self.evidence("a")
        path, aside = _CATALOG / "work_packages.json", Path("aside.json")
        held, read = path.read_bytes(), Path.read_bytes
        away = [path]

        def opened(this: Path) -> bytes:
            beside = path.with_name(f"{path.name}.gz.tmp").exists()
            if away and beside and this.name == path.name:
                away.pop().rename(aside)
            return read(this)

        with patch.object(Path, "read_bytes", opened):
            self.gz("wp", "evidence", _PACKAGE, "--oqe", "b", code=2)
        self.assertEqual(away, [])
        aside.rename(path)
        self.assertEqual((self.reading()[:2], self.beside()), (((), ()), []))
        hand = self.at_swap(lambda: self.set("work_packages", "procedure", "By hand."), path.unlink)
        with hand:
            self.gz("wp", "evidence", _PACKAGE, "--oqe", "b", code=2)
        self.assertFalse(path.exists())
        (kept,) = self.beside()
        self.assertIn("By hand.", (_CATALOG / kept).read_text("utf-8"))
        path.write_bytes(held)
        self.assertEqual(self.reading()[:2], ((), ()))
        self.assertIn(kept, self.reading().kept[0].message)

    @covers(_NOTICED)
    def test_an_editors_own_staged_file_is_not_gzs(self) -> None:
        """Criterion 7: many save by writing `<file>.tmp` and renaming it over the file."""
        self.repair()
        self.evidence("a")
        path = _CATALOG / "work_packages.json"
        theirs = path.with_name(f"{path.name}.tmp")
        mine = path.read_text("utf-8").replace('"procedure": "', '"procedure": "By hand. ')
        with self.at_swap(lambda: theirs.write_text(mine, "utf-8")):
            self.evidence("b")
        self.assertEqual(theirs.read_text("utf-8"), mine)
        self.assertEqual(self.package()["oqe"], ["a", "b"])
        self.assertEqual(self.reading().kept, ())

    @covers(_NOTICED)
    def test_a_value_its_model_reads_the_same_is_still_the_editors(self) -> None:
        """Criterion 7: the revision, which an edit raises, written as text."""
        self.edit(_FIRST, "statement", "Clear.")
        with self.at_swap(lambda: self.set("reqs", "revision", "2")):
            self.edit(_FIRST, "statement", "Clearer.", code=3)
        self.assertEqual(self.set("reqs", "revision", 2), "2")

    @covers(_NOTICED)
    def test_a_save_that_would_lose_what_an_editor_made_of_the_file_is_refused(self) -> None:
        """Criterion 7: the record twice, no list, an entry that is no record, a field twice."""
        self.edit(_FIRST, "statement", "Clear.")
        path = _CATALOG / "reqs.json"

        def written(name: str) -> str:
            held = path.read_text("utf-8")
            payload = json.loads(held)
            first, entries = payload["reqs"][0], payload["reqs"]
            if name == "a field twice":
                return held.replace('"statement":', '"statement": "Mine.", "statement":', 1)
            payload["reqs"] = {
                "the record twice": [{**first, "statement": "Mine."}, *entries],
                "no list": {"mine": first},
                "a number gz would round": [*entries[:-1], {**entries[-1], "revision": 0.125}],
                "no record": [*entries, "mine"],
            }[name]
            return json.dumps(payload, indent=2).replace("0.125", "2.0000000000000001")

        broken = ("the record twice", "no list", "no record", "a field twice")
        for name in (*broken, "a number gz would round"):
            for when in (self.before_swap, self.at_swap):
                with self.subTest(name, when=when.__name__):
                    held, mine = path.read_text("utf-8"), written(name)
                    with when(lambda text=mine: path.write_text(text, "utf-8")):
                        self.edit(_FIRST, "statement", f"{name}, {when.__name__}.", code=3)
                    self.assertEqual(path.read_text("utf-8"), mine)
                    for copy in self.beside():  # one taken out by the swap is also kept
                        self.assertEqual((_CATALOG / copy).read_text("utf-8"), mine)
                        (_CATALOG / copy).unlink()
                    path.write_text(held, "utf-8")
                    self.gz("catalog", "edit", _FIRST, "--resume")

    @covers(_NOTICED)
    def test_a_file_an_editor_is_halfway_through_writing_is_left_alone(self) -> None:
        """Criterion 7: the command is refused and says what finishes it."""
        self.edit(_FIRST, "statement", "Clear.")
        path = _CATALOG / "reqs.json"
        half = path.read_bytes()[:200]
        with self.at_swap(lambda: path.write_bytes(half)):
            output = self.edit(_FIRST, "statement", "Clearer.", code=3)
        self.assertIn("--resume", output)
        self.assertEqual(path.read_bytes(), half)

    @covers(_NOTICED)
    def test_a_refused_create_leaves_a_record_added_by_hand_as_added(self) -> None:
        """Criterion 8: the record holds the id gz was adding."""
        self.capability("one")
        self.capability("two")
        made = json.loads((_CATALOG / "capabilities.json").read_text("utf-8"))["capabilities"][-1]
        mine = {**made, "code": f"RQW{int(made['code'][3:]) + 1}", "name": "three"}
        for when in (self.before_swap, self.at_swap):
            with self.subTest(when=when.__name__):
                with when(lambda: self.hand("capabilities", lambda held: held.append(mine))):
                    named = ("--family", "RQW", "--name", "three", "--scope", "One.")
                    self.gz("catalog", "capability", *named, code=2)
                want = [OutsideChange(_path("capabilities"), mine["code"], "added")]
                self.assertEqual(self.changes(), want)
                self.hand("capabilities", lambda held: held.__delitem__(-1))
                self.assertEqual(self.reading()[:2], ((), ()))

    @covers(_NOTICED)
    def test_a_record_an_editor_makes_first_is_not_admitted_as_gzs(self) -> None:
        """Criterion 8: in the form gz was writing, and in one Python calls equal to it."""
        for number, revision in enumerate((1, True)):
            with self.subTest(revision=revision):
                slug = f"late-{number}"
                made: list[dict[str, Any]] = []
                with patch(_SWAP_CALL, self.made_first(made, revision)):
                    self.gz("catalog", "admit", *_admission(slug, reqs=self.drafts(slug)), code=3)
                name = _id(made[0])
                (added,) = [change for change in self.changes() if change.record == name]
                self.assertEqual(added.how, "added")
                self.hand("reqs", lambda held: held.__delitem__(-1))
                for copy in self.beside():
                    (_CATALOG / copy).unlink()
                outcomes = json.loads((_CATALOG / "outcomes.json").read_text("utf-8"))["outcomes"]
                self.gz("catalog", "admit", "--resume", _id(outcomes[-1]))
                self.assertEqual(self.reading()[:2], ((), ()))

    @covers(_NOTICED)
    def test_a_record_made_before_the_write_begins_is_an_editors_too(self) -> None:
        """Criteria 7 and 8: after the command named it, and before it reads the file to write."""
        write = catalog_store.write_records

        def beaten(root: Path, kind: str, records: Any, *args: Any, **named: Any) -> Any:
            if kind == "reqs":
                self.hand("reqs", lambda held: held.extend(records))
            return write(root, kind, records, *args, **named)

        with patch("gzkit.commands.catalog_intake.write_records", beaten):
            self.gz("catalog", "admit", *_admission("late", reqs=self.drafts("late")), code=3)
        self.assertEqual({change.how for change in self.changes()}, {"added"})
        outcomes = json.loads((_CATALOG / "outcomes.json").read_text("utf-8"))["outcomes"]
        self.hand("reqs", lambda held: held.__delitem__(-1))
        with patch("gzkit.commands.catalog_intake.write_records", beaten):
            self.gz("catalog", "admit", "--resume", _id(outcomes[-1]), code=3)
        self.assertEqual({change.how for change in self.changes()}, {"added"})
        self.gz("catalog", "admit", "--resume", _id(outcomes[-1]), code=3)
        self.assertEqual({change.how for change in self.changes()}, {"added"})
        self.hand("reqs", lambda held: held.__delitem__(-1))
        self.gz("catalog", "admit", "--resume", _id(outcomes[-1]))
        self.assertEqual(self.reading()[:2], ((), ()))

    @covers(_NOTICED)
    def test_a_file_a_stopped_swap_left_without_its_name_is_said_to_be(self) -> None:
        """Criteria 7 to 9: Windows may fail between two renames, and then hold the file."""
        self.repair()
        self.evidence("a")
        path = _CATALOG / "work_packages.json"
        held = path.read_bytes()

        def halfway(_one: Path, other: Path) -> Path:
            raise catalog_store.NameLostError(other.rename(f"{other}.gz.out"))

        with patch(_SWAP_CALL, halfway):
            output = self.gz("wp", "evidence", _PACKAGE, "--oqe", "b", code=2)
        self.assertIn("work_packages.json.gz.out", output)
        self.assertNotEqual(_rows(_SAVED)[-1]["saving"], self.saves("work_packages")[-1]["ts"])
        reading = self.reading()
        self.assertEqual([file.path for file in reading.unread], [_path("work_packages")])
        self.assertIn("work_packages.json.gz.out", " ".join(c.path for c in reading.kept))
        path.with_name(f"{path.name}.gz.out").rename(path)
        self.assertEqual(path.read_bytes(), held)
        self.evidence("b")
        self.assertEqual(self.reading()[:2], ((), ()))

    @covers(_NOTICED)
    def test_a_file_left_without_its_name_names_the_editors_copy_too(self) -> None:
        """Criteria 7 to 9: the swap that puts an editor's save back may fail halfway as well."""
        self.repair()
        self.evidence("a")
        swapped: list[int] = []
        lost: list[Path] = []

        def halfway(one: Path, other: Path) -> Path:
            swapped.append(1)
            if len(swapped) > 1:
                # As the system's own swap does, it takes the name the other file does not have.
                free = next(end for end in (".gz.out", ".gz.tmp") if not one.name.endswith(end))
                lost.append(other.rename(f"{other}{free}"))
                raise catalog_store.NameLostError(lost[0])
            self.saved("By an editor.")
            return swap_files(one, other)

        with patch(_SWAP_CALL, halfway):
            output = _words(self.gz("wp", "evidence", _PACKAGE, "--oqe", "b", code=2))
        (copy,) = _CATALOG.glob("*.kept")
        self.assertIn("By an editor.", copy.read_text("utf-8"))
        self.assertIn(copy.name, output.replace(" ", ""))
        self.assertIn(lost[0].name, output.replace(" ", ""))

    def made_first(self, made: list[dict[str, Any]], revision: object) -> Any:
        """Add the requirement gz is about to add, an instant before it does."""

        def swap(one: Path, other: Path) -> Path:
            if not made and other.name == "reqs.json":
                record = json.loads(one.read_text("utf-8"))["reqs"][-1]
                made.append({**record, "revision": revision})
                self.hand("reqs", lambda held: held.append(made[0]))
            return swap_files(one, other)

        return swap

    @covers(_NOTICED)
    def test_an_attempt_given_up_counts_for_nothing(self) -> None:
        """Criterion 8: a file's first save, and one after a save left unfinished."""
        self.repair()
        with self.at_swap(lambda: self.set("work_packages", "oqe", ["by hand"])):
            self.gz("wp", "evidence", _PACKAGE, "--oqe", "a", code=2)
        self.assertEqual(_rows(_SAVED)[-1]["written"], False)
        self.assertIn(_path("work_packages"), self.reading().unmarked)
        self.evidence("b")
        self.assertEqual(self.reading()[:2], ((), ()))
        self.evidence("c")
        self.drop_end()
        before = self.reading()[:2]
        with self.at_swap(lambda: self.set("work_packages", "oqe", ["by hand"])):
            self.gz("wp", "evidence", _PACKAGE, "--oqe", "d", code=2)
        self.assertEqual(self.reading().unfinished, before[1])
        self.assertEqual([c.fields for c in self.changes()], [("oqe",)])

    @covers(_NOTICED)
    def test_a_disk_that_cannot_swap_refuses_the_save(self) -> None:
        """Criterion 9."""
        self.repair()
        self.evidence("a")
        path = _CATALOG / "work_packages.json"
        held = path.read_bytes()
        with patch(_SWAP_CALL, side_effect=OSError(errno.ENOTSUP, "Not supported")):
            output = self.gz("wp", "evidence", _PACKAGE, "--oqe", "b", code=2)
        self.assertIn("could not be swapped with the old one (Not supported)", _words(output))
        self.assertEqual((path.read_bytes(), self.beside()), (held, []))
        self.assertEqual(self.reading()[:2], ((), ()))

    @covers(_NOTICED)
    def test_a_file_held_open_is_waited_for_and_then_said(self) -> None:
        """Criteria 7 and 9: refused at each swap for a moment, and for good as it is put back."""
        self.repair()
        self.evidence("a")
        refused: list[int] = []
        denied = PermissionError(errno.EACCES, "Held open")

        def briefly(one: Path, other: Path) -> Path:
            refused.append(1)
            if len(refused) % 3:
                raise denied
            return swap_files(one, other)

        with patch(_SWAP_CALL, briefly), patch.object(catalog_store, "_PAUSES", (0,) * 6):
            self.evidence("b")
        self.assertEqual((self.reading()[:2], self.beside()), (((), ()), []))
        swap = self.around({(1, "in"): "By hand."})
        swapped: list[int] = []

        def for_good(one: Path, other: Path) -> Path:
            if swapped:
                raise denied
            swapped.append(1)
            return swap(one, other)

        with patch(_SWAP_CALL, for_good), patch.object(catalog_store, "_PAUSES", (0,) * 6):
            output = self.gz("wp", "evidence", _PACKAGE, "--oqe", "c", code=2)
        named = [copy for copy in self.beside() if copy.endswith(".kept") and copy in output]
        self.assertEqual(len(named), 1, output)
        self.assertIn("By hand.", (_CATALOG / named[0]).read_text("utf-8"))
        self.assertEqual(self.package()["oqe"], ["a", "b", "c"])
        self.assertEqual(len(self.reading().unfinished), 1)
        self.evidence("d")
        self.assertEqual(self.reading()[:2], ((), ()))
        self.assertIn(named[0], " ".join(copy.message for copy in self.reading().kept))

    @covers(_NOTICED)
    def test_a_swap_puts_one_in_place_and_keeps_the_other(self) -> None:
        """Criterion 7: this system's own swap; one it cannot make leaves both as they were."""
        one, other = Path("other.gz.tmp"), Path("other")
        one.write_text("1", encoding="utf-8")
        other.write_text("2", encoding="utf-8")
        came_out = swap_files(one, other)
        self.assertEqual((came_out.read_text("utf-8"), other.read_text("utf-8")), ("2", "1"))
        back = swap_files(came_out, other)
        self.assertEqual((back.read_text("utf-8"), other.read_text("utf-8")), ("1", "2"))
        with self.assertRaises(OSError):
            swap_files(Path("missing"), other)
        self.assertEqual(other.read_text("utf-8"), "2")


class TracedCase(FingerprintCase):
    """Commits are dated 30 seconds back unless a test says otherwise.

    So where a commit is placed after a save by the ledger it holds, its dates say the opposite.
    """

    @override
    def setUp(self) -> None:
        super().setUp()
        long_ago = _at(datetime.now(UTC).isoformat(), -7200)
        amend = ("commit", "-q", "--amend", "--no-edit", "--date", long_ago)
        _git(Path.cwd(), *amend, date=long_ago)
        hooks = Path(".git/hooks")
        self.assertIn("Installed", commit_ledger.install_recorder_hook(hooks, command="true"))
        (hooks / commit_ledger.STEP_HOOK_NAME).unlink()  # these tests run the step themselves

    def commit(
        self,
        message: str = "a change",
        *,
        session: str | None = "s-1",
        ledger: bool = True,
        authored: str | None = None,
        committed: str | None = None,
        step: bool = True,
    ) -> str:
        """Commit the catalog, with the ledger or not, and run the step gzkit runs after it.

        Returns:
            The commit's id.

        """
        committed = committed or authored or _at(datetime.now(UTC).isoformat(), -30)
        dates = {"date": committed, "author": authored or committed}
        _git(Path.cwd(), "add", *(["-A"] if ledger else ["data/catalog"]))
        self.git(session, "commit", "-q", "--allow-empty", "-m", message, **dates)
        if step:
            self.after()
        return _git(Path.cwd(), "rev-parse", "HEAD")

    def git(self, session: str | None, *args: str, **dates: str) -> str:
        """Run Git as a session does."""
        named = {"CLAUDE_CODE_SESSION_ID": session or "", "CLAUDE_SESSION_ID": ""}
        with patch.dict(os.environ, named):
            return _git(Path.cwd(), *args, **dates)

    def after(self) -> None:
        """Run the step after a commit, as a session of its own that made none of them."""
        with patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "s-running"}):
            self.assertEqual(after_commit([]), 0)

    def booked(self, sha: str) -> list[str | None]:
        """Return the session each row of the requirements file gives a commit."""
        rows = [r for r in _rows("artifact_edited") if r.get("commit") == sha]
        return [r["session"] for r in rows if r["path"] == _path("reqs")]

    def head(self) -> str:
        return _git(Path.cwd(), "rev-parse", "HEAD")

    def statement(self, value: str, index: int = 0) -> str:
        """Set a requirement's statement by hand; return what it held."""
        return str(self.set("reqs", "statement", value, index=index))

    def save(self, value: str) -> str:
        """Set the first requirement's statement through gz; return the save's ts."""
        self.edit(_FIRST, "statement", value)
        return str([r for r in _rows(_SAVING) if r["id"] == _path("reqs")][-1]["ts"])

    def traced(self) -> list[Traced]:
        return trace(Path.cwd(), read_outside_changes(Path.cwd()))

    def named(self) -> list[str]:
        """Return the commits the one finding names, asserting that none is in doubt."""
        (found,) = self.traced()
        self.assertFalse(found.in_doubt, found.message)
        self.assertLessEqual(len(found.makers), 1)
        return [maker.commit for maker in found.makers]

    def doubtful(self) -> tuple[list[str], bool]:
        (found,) = self.traced()
        self.assertTrue(found.in_doubt, found.message)
        self.assertIn("their order against gz's last save unknown", found.message)
        self.assertEqual("may also not be committed" in found.message, found.uncommitted)
        return [maker.commit for maker in found.makers], found.uncommitted


class StepTests(TracedCase):
    """What the step after a commit books, and whose session it gives."""

    @covers(_TRACED)
    def test_a_commit_to_the_catalog_books_its_session_once(self) -> None:
        """Criteria 1 and 2."""
        self.commit()
        self.save("Clearer.")
        with _LEDGER.open("a", encoding="utf-8") as ledger:
            # a tool's own row names no commit, and does not stand in for this one
            row = {"schema": "gzkit.ledger.v1", "event": "artifact_edited", "id": _path("reqs")}
            tool = {"path": _path("reqs"), "ts": datetime.now(UTC).isoformat(), "session": "s-0"}
            ledger.write(json.dumps({**row, **tool}, separators=(",", ":")) + "\n")
        sha = self.commit("feat: x\n\nTask: TASK-x", session="s-9")
        booked = [r for r in _rows("artifact_edited") if r.get("commit") == sha]
        self.assertEqual([(r["path"], r["session"]) for r in booked], [(_path("reqs"), "s-9")])
        self.assertEqual(_git(Path.cwd(), "log", "-1", "--format=%B"), "feat: x\n\nTask: TASK-x")
        rows = _LEDGER.read_bytes()
        self.after()
        self.assertEqual(_LEDGER.read_bytes(), rows)
        Path("other.txt").write_text("x", encoding="utf-8")
        self.commit(session="s-9")
        self.assertEqual(_LEDGER.read_bytes(), rows)

    @covers(_TRACED)
    def test_two_runs_of_the_step_book_a_commit_once(self) -> None:
        """Criteria 1 and 2: the second reads what the first booked, under one lock."""
        self.statement("By hand.")
        sha = self.commit(step=False)
        call = "from gzkit.hooks.commit_ledger import main; main([])"
        running = [
            subprocess.Popen(  # noqa: S603 — this interpreter and a fixed call
                [sys.executable, "-c", call],
                cwd=Path.cwd(),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            for _ in range(5)
        ]
        self.assertEqual([process.wait(timeout=60) for process in running], [0] * len(running))
        paths = [r["path"] for r in _rows("artifact_edited") if r.get("commit") == sha]
        self.assertEqual(len(paths), len(set(paths)))
        self.assertIn(_path("reqs"), paths)

    @covers(_TRACED)
    def test_each_commit_is_booked_with_its_own_session(self) -> None:
        """Criterion 3: two before either step runs, and a third while one runs."""
        self.commit()
        self.statement("By hand.")
        first = self.commit(session=_S1, step=False)
        self.statement("By hand again.")
        second = self.commit(session=_S2, step=False)
        later: list[str] = []
        record = commit_ledger.record_catalog_commit

        def moved(*args: Any) -> list[str]:
            if not later:
                self.statement("By hand once more.")
                later.append(self.commit(session="s-3", step=False))
            return record(*args)

        with patch.object(commit_ledger, "record_catalog_commit", moved):
            self.after()
        self.after()
        found = [self.booked(sha) for sha in (first, second, *later)]
        self.assertEqual(found, [[_S1], [_S2], ["s-3"]])

    @covers(_TRACED)
    def test_every_way_of_making_a_commit_is_booked(self) -> None:
        """Criterion 1: amend, pick, revert, rebase, and a merge's conflict settled."""
        self.commit()
        made: list[tuple[str, str]] = []

        def done(session: str) -> None:
            made.append((self.head(), session))

        def change(value: str, session: str) -> None:
            self.statement(value)
            _git(Path.cwd(), "add", "data/catalog")
            self.git(session, "commit", "-q", "-m", value)
            done(session)

        change("One.", "s-commit")
        self.git("s-amend", "commit", "-q", "--amend", "-m", "Again.")
        done("s-amend")
        self.git("s-revert", "revert", "--no-edit", "HEAD")
        done("s-revert")
        self.git("s-pick", "cherry-pick", made[1][0])
        done("s-pick")
        _git(Path.cwd(), "checkout", "-q", "-b", "side", "HEAD~1")
        change("Side.", "s-side")
        self.git("s-other", "checkout", "-q", "main")
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("s-merge", "merge", "side")
        entries = _git(Path.cwd(), "show", "side:data/catalog/reqs.json")
        (_CATALOG / "reqs.json").write_text(entries, encoding="utf-8")
        self.statement("Settled.")
        _git(Path.cwd(), "add", "data/catalog")
        self.git("s-merge", "commit", "-q", "-m", "settled")
        done("s-merge")
        Path("aside.txt").write_text("x", encoding="utf-8")
        _git(Path.cwd(), "checkout", "-q", "-b", "moved", "side")
        change("Moved.", "s-moved")
        _git(Path.cwd(), "checkout", "-q", "-b", "base", "side")
        _git(Path.cwd(), "add", "aside.txt")
        self.git("s-base", "commit", "-q", "-m", "base")
        _git(Path.cwd(), "checkout", "-q", "moved")
        self.git("s-rebase", *_STASHING, "rebase", "-q", "base")
        done("s-rebase")
        self.after()
        self.assertEqual([self.booked(sha) for sha, _ in made], [[who] for _, who in made])

    @covers(_TRACED)
    def test_a_pull_and_a_clean_merge_are_booked(self) -> None:
        """Criterion 1: a commit replayed by a pull, and a merge that joins two changes."""
        self.commit()
        root = Path.cwd()
        _git(root, "checkout", "-q", "-b", "side")
        self.statement("Side.")
        _git(root, "add", "data/catalog")
        self.git(_S1, "commit", "-q", "-m", "side")
        _git(root, "checkout", "-q", "main")
        self.set("reqs", "statement", "Main.", index=-1)
        _git(root, "add", "data/catalog")
        self.git(_S1, "commit", "-q", "-m", "main")
        self.git(_S2, "merge", "-q", "--no-edit", "side")
        merged = self.head()
        self.assertEqual(len(_git(root, "log", "-1", "--format=%P").split()), 2)
        self.git("s-pull", *_STASHING, "pull", "-q", "--rebase", ".", "side")
        self.after()
        self.assertEqual(self.booked(merged), [_S2])
        self.assertNotEqual(self.head(), merged)
        self.assertEqual(self.booked(self.head()), ["s-pull"])

    @covers(_TRACED)
    def test_a_branch_moved_to_a_commit_books_nothing(self) -> None:
        """Criterion 4: the commit's own session was never noted, and the mover gets no credit."""
        self.commit()
        self.statement("By hand.")
        hook = Path(".git/hooks") / commit_ledger.NOTES_HOOK_NAME
        body = hook.read_bytes()
        hook.unlink()
        unnoted = self.commit(step=False)
        hook.write_bytes(body)
        hook.chmod(0o755)
        for args in (
            ("reset", "-q", "--hard", "HEAD~1"),
            ("reset", "-q", "--hard", unnoted),
            ("branch", "same", unnoted),
            ("checkout", "-q", "-b", "behind", "HEAD~1"),
            ("merge", "-q", "--ff-only", unnoted),
            ("branch", "-f", "same", "behind~1"),
            ("branch", "-f", "same", unnoted),
            ("checkout", "-q", "--detach"),
            ("fetch", "-q", ".", "main:fetched"),
            ("checkout", "-q", "main"),
        ):
            self.git("s-mover", *args)
        rows = _rows("artifact_edited")
        self.after()
        self.assertEqual(_rows("artifact_edited"), rows)
        self.assertIn("session unknown", self.traced()[0].message)

    @covers(_TRACED)
    def test_a_commit_is_known_whatever_its_branchs_log_says(self) -> None:
        """Criteria 1 and 4: a caller's label, a title that reads as a move, and no log at all."""
        self.commit()
        titles = ("a title: of its own *", "fast-forward", "Fast-forward", "updating HEAD")
        for number, title in enumerate((*titles, "no log")):
            label = {"GIT_REFLOG_ACTION": ("reset: my-workflow", "checkout: x", "mine")[number % 3]}
            with self.subTest(title):
                if title == "no log":
                    _git(Path.cwd(), "config", "core.logAllRefUpdates", "false")
                    _git(Path.cwd(), "reflog", "expire", "--expire=now", "--all")
                    shutil.rmtree(".git/logs")
                self.statement(f"By hand {number}.")
                with patch.dict(os.environ, {} if title == "no log" else label):
                    made = self.commit(title, session=_S1, step=False)
                    self.git(_S2, "reset", "-q", "--hard", "HEAD~1")
                    self.git(_S2, "merge", "-q", "--ff-only", made)
                    self.git(_S2, "reset", "-q", "--hard", "HEAD~1")
                    self.git(_S2, "reset", "-q", "--hard", made)
                self.after()
                self.assertEqual(self.booked(made), [_S1])
                self.statement(f"By hand {number}, twice.")
                self.assertEqual(self.booked(self.commit(session=_S2)), [_S2])

    @covers(_TRACED)
    def test_a_hook_names_the_git_process_that_runs_it(self) -> None:
        """Criterion 1: on this system, however its shell is started, and the same name twice."""
        said = Path("said").resolve()
        hook = Path(".git/hooks") / commit_ledger.MAKING_HOOK_NAME
        for shell in ("/bin/sh", "/usr/bin/env sh"):
            with self.subTest(shell):
                body = f"""#!{shell}
{{
{commit_ledger._MAKER}
mkdir -p "$notes"
echo "one $(maker)"; echo "two $(maker)"
cat "/proc/$$/winpid"; ps
}} > '{said.as_posix()}' 2>&1
"""
                hook.write_text(body, encoding="utf-8", newline="\n")
                self.git(_S1, "commit", "-q", "--allow-empty", "-m", "x")
                text = said.read_text(encoding="utf-8", errors="replace")
                self.assertRegex(text, r"\Aone (\d+\.\w[\w.]+)\r?\ntwo \1\r?\n", text)

    @covers(_TRACED)
    def test_a_commit_object_made_apart_gives_its_mover_no_credit(self) -> None:
        """Criteria 1 and 4: made with `commit-tree` a moment before, and no log to tell it by."""
        self.commit()
        _git(Path.cwd(), "config", "core.logAllRefUpdates", "false")
        shutil.rmtree(".git/logs")
        for number, move in enumerate((("merge", "-q", "--ff-only"), ("reset", "-q", "--hard"))):
            with self.subTest(move[0]):
                self.statement(f"By hand {number}.")
                _git(Path.cwd(), "add", "data/catalog")
                tree = _git(Path.cwd(), "write-tree")
                made = self.git("s-maker", "commit-tree", tree, "-p", "HEAD", "-m", "apart")
                _git(Path.cwd(), "reset", "-q", "--hard")
                self.git("s-mover", *move, made)
                self.after()
                self.assertEqual((self.head(), self.booked(made)), (made, []))

    @covers(_TRACED)
    def test_a_commit_given_up_credits_no_later_move(self) -> None:
        """Criterion 4: the mark a stopped commit leaves is its own process's alone."""
        self.commit()
        self.statement("By hand.")
        made = self.commit(session=_S1, step=False)
        (Path(".git/gzkit-commits") / made).unlink()
        self.git(_S2, "reset", "-q", "--hard", "HEAD~1")
        self.statement("Never made.")
        _git(Path.cwd(), "add", "data/catalog")
        stopped = patch.dict(os.environ, {"GIT_EDITOR": "false"})
        with stopped, self.assertRaises(subprocess.CalledProcessError):
            self.git(_S2, "commit", "-e", "-m", "x")
        self.assertEqual(len(list(Path(".git/gzkit-commits").glob(".making.*"))), 1)
        self.git(_S2, "reset", "-q", "--hard", made)
        self.after()
        self.assertEqual(self.booked(made), [])

    @covers(_TRACED)
    def test_a_commit_from_a_patch_is_booked(self) -> None:
        """Criterion 1: `git am`, its checks skipped or not."""
        self.commit()
        root, patches = Path.cwd(), Path(".git/patches")
        self.statement("Patched.")
        self.commit()
        _git(root, "format-patch", "-q", "-1", "-o", str(patches))
        for number, skipped in enumerate(((), ("--no-verify",))):
            with self.subTest(skipped):
                _git(root, "checkout", "-q", "-f", "-b", f"am-{number}", "main~1")
                self.git(
                    f"s-am-{number}",
                    "am",
                    "-q",
                    "--keep-cr",
                    *skipped,
                    *map(str, patches.iterdir()),
                )
                made = self.head()
                self.after()
                self.assertEqual(self.booked(made), [f"s-am-{number}"])

    @covers(_TRACED)
    def test_a_series_is_booked_once_git_has_ended_it(self) -> None:
        """Criterion 1: no step runs after a rebase or picks, and a row midway would stop them."""
        root = Path.cwd()
        self.commit()
        _git(root, "branch", "picked")
        _git(root, "checkout", "-q", "-b", "up")
        Path("other.txt").write_text("x", encoding="utf-8")
        _git(root, "add", "other.txt")
        self.git(_S1, "commit", "-q", "-m", "up")
        _git(root, "checkout", "-q", "main")
        for value in ("One.", "Two.", "Three."):
            self.save(value)
            self.commit(value, step=False)
        self.after()
        self.commit("rows")
        made = _git(root, "rev-list", "HEAD~4..HEAD~1").split()
        # A watcher may still be ending as the test does, and Windows deletes no folder in use.
        apart = Path(tempfile.mkdtemp()) / "apart"
        self.addCleanup(shutil.rmtree, apart.parent, ignore_errors=True)
        shutil.copytree(root, apart)
        with contextlib.chdir(apart):
            self.series(made)

    def series(self, made: list[str]) -> None:
        """Replay three commits by a pull and by picks, with the hooks as gz installs them."""
        root, hooks = Path.cwd(), Path(".git/hooks")
        command = f"'{Path(sys.executable).as_posix()}' -m gzkit.hooks.commit_ledger"
        commit_ledger.install_recorder_hook(hooks, command=command)
        for session, series in (
            ("s-pull", ("pull", "-q", "--rebase", ".", "up")),
            ("s-pick", ("cherry-pick", *reversed(made))),
        ):
            with self.subTest(session):
                if session == "s-pick":
                    _git(root, "stash", "-q")
                    _git(root, "checkout", "-q", "picked")
                self.git(session, *series)
                skip = 1 if session == "s-pull" else 0
                span = f"HEAD~{skip + 3}..HEAD~{skip}"
                replayed = _git(root, "rev-list", span).split()
                self.assertTrue(set(replayed).isdisjoint(made))
                self.waits()
                self.assertEqual([self.booked(sha) for sha in replayed], [[session]] * 3)
        _git(root, "checkout", "-q", "-b", "more")
        self.set("reqs", "statement", "Last.", index=-1)
        clean = self.commit(session=_S1, ledger=False)
        self.statement("More.")
        clashing = self.commit(session=_S1, ledger=False)
        _git(root, "checkout", "-q", "picked")
        self.statement("Else.")
        before = self.commit(session=_S1, ledger=False)
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("s-quit", "cherry-pick", clean, clashing)
        made_first = self.head()
        self.assertNotEqual(made_first, before)
        time.sleep(3)
        self.assertEqual(self.booked(made_first), [])
        self.git("s-other", "cherry-pick", "--quit")
        self.waits()
        self.assertEqual(self.booked(made_first), ["s-quit"])

    @covers(_TRACED)
    def test_a_note_whose_watcher_was_stopped_is_booked_at_the_next_act(self) -> None:
        """Criterion 6: any change of a ref runs the step for what is left."""
        self.commit()
        ran = Path("ran").resolve()
        commit_ledger.install_recorder_hook(
            Path(".git/hooks"), command=f"echo x > '{ran.as_posix()}'; :"
        )
        _git(Path.cwd(), "branch", "nothing-waits")
        time.sleep(1)
        self.assertFalse(ran.exists())
        (Path(".git/gzkit-commits") / ("a" * 40)).write_text(_S1, encoding="utf-8")
        _git(Path.cwd(), "branch", "one-waits")
        until = time.monotonic() + 30
        while not ran.exists() and time.monotonic() < until:
            time.sleep(0.1)
        self.assertTrue(ran.exists())

    def waits(self) -> None:
        """Wait until no note is left to book, a minute at most."""
        until = time.monotonic() + 60
        while any(Path(".git/gzkit-commits").glob("[0-9a-f]*")) and time.monotonic() < until:
            time.sleep(0.1)

    @covers(_TRACED)
    def test_a_lookup_that_does_not_answer_holds_no_commit(self) -> None:
        """Criterion 6: the commit stands, and its session is unknown."""
        self.commit()
        hook = Path(".git/hooks") / commit_ledger.MAKING_HOOK_NAME
        body = hook.read_text("utf-8")
        self.assertIn("sleep 10 &", body)
        body = body.replace("sleep 10 &", "sleep 1 &")
        silent = Path(".git/silent").resolve()
        silent.mkdir()
        for name in ("ps", "powershell.exe"):
            (silent / name).write_text(
                "#!/bin/sh\ntrap '' TERM\nsleep 60\n", encoding="utf-8", newline="\n"
            )
            (silent / name).chmod(0o755)
        body = body.replace(
            "exec 2> /dev/null\n",
            f"exec 2> /dev/null\nPATH=$(cd '{silent.as_posix()}' && pwd):$PATH\n",
        )
        hook.write_text(body, encoding="utf-8", newline="\n")
        self.statement("By hand.")
        began = time.monotonic()
        sha = self.commit()
        self.assertLess(time.monotonic() - began, 30)
        self.assertEqual((self.head(), self.booked(sha)), (sha, []))

    @covers(_TRACED)
    def test_commits_made_at_once_are_each_booked_with_their_own_session(self) -> None:
        """Criterion 3: in worktrees of one repository, each held in the hook with the others."""
        self.commit()
        main = Path.cwd()
        sides = [Path(f"../at-once-{number}").resolve() for number in range(3)]
        for number, side in enumerate(sides):
            _git(main, "worktree", "add", "-q", "-b", side.name, str(side))
            self.addCleanup(shutil.rmtree, side, ignore_errors=True)
            path = side / _CATALOG / "reqs.json"
            path.write_text(path.read_text("utf-8").replace("holds.", f"{number}.", 1), "utf-8")
        hook = Path(".git/hooks") / commit_ledger.MAKING_HOOK_NAME
        meet = main.as_posix()
        waits = f"""exec 2> /dev/null
: > '{meet}/here.'$$
tries=0
while [ $(ls '{meet}' | grep -c '^here') -lt 3 ] && [ $tries -lt 100 ]; do
  sleep 0.1; tries=$((tries + 1))
done
"""
        body = hook.read_text("utf-8")
        self.assertIn("exec 2> /dev/null\n", body)
        self.assertTrue(body.endswith("\nexit 0\n"))
        body = body.replace("exec 2> /dev/null\n", waits, 1).removesuffix("exit 0\n")
        hook.write_text(f"{body}sleep 2\nexit 0\n", encoding="utf-8", newline="\n")
        running = []
        for side in sides:
            with patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": f"s-{side.name}"}):
                running.append(
                    subprocess.Popen(  # noqa: S603 — a fixed git argv in the test's own repository
                        [resolve_executable("git"), "commit", "-q", "-a", "-m", "x"], cwd=side
                    )
                )
        self.assertEqual([process.wait(timeout=90) for process in running], [0, 0, 0])
        for side in sides:
            with contextlib.chdir(side):
                self.after()
                self.assertEqual(self.booked(self.head()), [f"s-{side.name}"])

    @covers(_TRACED)
    def test_a_commit_the_hook_missed_keeps_its_edits_recorded(self) -> None:
        """Criteria 4 and 5: its edits are booked with no session, its catalog files not."""
        self.commit()
        self.statement("By hand.")
        page = Path("docs/design/adr/pre-release/ADR-0.9.9-x/ADR-0.9.9-x.md")
        page.parent.mkdir(parents=True)
        page.write_text("x", encoding="utf-8")
        sha = self.commit(step=False)
        (Path(".git/gzkit-commits") / sha).unlink()
        self.after()
        rows = [r for r in _rows("artifact_edited") if r.get("commit") == sha]
        self.assertEqual([(r["path"], r.get("session")) for r in rows], [(page.as_posix(), None)])
        with (
            patch.object(commit_ledger, "_noted_commits", side_effect=PermissionError("no")),
            contextlib.redirect_stderr(io.StringIO()) as said,
        ):
            self.assertEqual(after_commit([]), 0)
        self.assertIn("recorder stopped: no", said.getvalue())


class NoteTests(TracedCase):
    """What becomes of a commit's note until the ledger holds its rows."""

    @covers(_TRACED)
    def test_a_note_waits_for_a_ledger_that_is_not_there(self) -> None:
        """Criterion 6: gone before the step runs, and while it does."""
        self.commit()
        aside = Path("ledger-aside")
        record = commit_ledger.record_catalog_commit

        def taken(*args: Any) -> list[str]:
            _LEDGER.rename(aside)
            return record(*args)

        for number in range(2):
            with self.subTest(number):
                self.statement(f"By hand {number}.")
                sha = self.commit(step=False)
                if number:
                    with patch.object(commit_ledger, "record_catalog_commit", taken):
                        self.after()
                else:
                    _LEDGER.rename(aside)
                    self.after()
                aside.rename(_LEDGER)
                self.after()
                self.assertEqual(self.booked(sha), [_S1])

    @covers(_TRACED)
    def test_a_note_outlives_a_ledger_replaced_while_it_is_booked(self) -> None:
        """Criterion 6: away and back between two looks, and put back as it was mid-write."""
        self.commit()
        record, held = commit_ledger.record_catalog_commit, _LEDGER.read_bytes()

        def away(*args: Any) -> list[str]:
            aside = _LEDGER.rename("ledger-aside")
            booked = record(*args)
            aside.rename(_LEDGER)
            return booked

        def replaced(*args: Any) -> list[str]:
            booked = record(*args)
            _LEDGER.unlink()
            _LEDGER.write_bytes(held)
            return booked

        for number, meanwhile in enumerate((away, replaced)):
            with self.subTest(meanwhile.__name__):
                self.statement(f"By hand {number}.")
                sha = self.commit(step=False)
                held = _LEDGER.read_bytes()
                with patch.object(commit_ledger, "record_catalog_commit", meanwhile):
                    self.after()
                self.assertEqual(self.booked(sha), [])
                self.after()
                self.assertEqual(self.booked(sha), [_S1])

    @covers(_TRACED)
    def test_a_booking_lost_from_the_ledger_is_made_again(self) -> None:
        """Criterion 6: the ledger is put back after the step, its rows committed or not."""
        self.commit()
        self.statement("By hand.")
        sha = self.commit(step=False)
        held = _LEDGER.read_bytes()
        for _ in range(2):
            self.after()
            self.assertEqual(self.booked(sha), [_S1])
            rows = _LEDGER.read_bytes()
            self.after()
            self.assertEqual(_LEDGER.read_bytes(), rows)
            _LEDGER.write_bytes(held)
        self.after()
        self.commit("the ledger")
        _git(Path.cwd(), "reset", "-q", "--hard", "HEAD~1")
        self.assertEqual(self.booked(sha), [])
        self.after()
        self.assertEqual(self.booked(sha), [_S1])
        _git(Path.cwd(), "checkout", "-q", "-f", "-b", "before", "HEAD~1")
        self.after()
        self.assertEqual(self.booked(sha), [])
        (kept,) = Path(".git/gzkit-commits").glob(f"*{sha}")
        os.utime(kept, (0, 0))
        self.after()
        self.assertFalse(kept.exists())

    @covers(_TRACED)
    def test_a_ledger_put_back_as_the_note_is_kept_loses_no_note(self) -> None:
        """Criterion 6: at each moment from the booking to the note's new name."""
        self.commit()
        for number, name in enumerate(("_rows_held", "_keep_note", "_book_contract_amendment")):
            with self.subTest(name):
                self.statement(f"By hand {number}.")
                sha = self.commit(step=False)
                held, act = _LEDGER.read_bytes(), getattr(commit_ledger, name)

                def back(*args: Any, held: bytes = held, act: Any = act, **named: Any) -> Any:
                    _LEDGER.write_bytes(held)
                    return act(*args, **named)

                with patch.object(commit_ledger, name, back):
                    self.after()
                self.assertEqual(self.booked(sha), [])
                self.after()
                self.assertEqual(self.booked(sha), [_S1])

    @covers(_TRACED)
    def test_a_ledger_held_by_another_command_holds_no_commit(self) -> None:
        """Criterion 6: the step gives up its wait, and its next run books the note."""
        self.commit()
        self.statement("By hand.")
        sha = self.commit(step=False)
        ledger = catalog_store.project_ledger(Path.cwd()).path
        with (
            patch.object(commit_ledger, "_LOCK_SECONDS", 0.2),
            exclusive_file_lock(ledger),
            contextlib.redirect_stderr(io.StringIO()) as said,
        ):
            self.assertEqual(after_commit([]), 0)
        self.assertIn("held the lock", said.getvalue())
        self.assertEqual(self.booked(sha), [])
        self.after()
        self.assertEqual(self.booked(sha), [_S1])

    @covers(_TRACED)
    def test_a_ledger_staged_for_removal_drops_no_note(self) -> None:
        """Criterion 6: it is gone from the index alone, and comes back with the head."""
        self.commit()
        self.statement("By hand.")
        sha = self.commit(step=False)
        _git(Path.cwd(), "rm", "-q", "--cached", _LEDGER.as_posix())
        self.after()
        self.assertEqual(self.booked(sha), [_S1])
        _git(Path.cwd(), "checkout", "-q", "HEAD", "--", _LEDGER.as_posix())
        self.assertEqual(self.booked(sha), [])
        self.after()
        self.assertEqual(self.booked(sha), [_S1])

    @covers(_TRACED)
    def test_a_system_that_cannot_note_a_commit_says_so(self) -> None:
        """Criterion 5: a Git too old to run the hook, and no program to name a process."""
        hooks = Path(".git/hooks")
        commit_ledger.install_recorder_hook(hooks)
        self.assertIsNone(commit_ledger.recorder_undelivered_reason(hooks))
        with patch.object(commit_ledger, "_git", return_value="git version 2.27.4"):
            reason = commit_ledger.recorder_undelivered_reason(hooks)
            self.assertIn("No session is recorded", commit_ledger.install_recorder_hook(hooks))
        self.assertIn("Git 2.27 does not run", reason or "")
        with (
            patch("gzkit.hooks.commit_ledger.subprocess.run", side_effect=OSError("no")),
            patch("gzkit.hooks.commit_ledger.shutil.which", return_value=None),
        ):
            reason = commit_ledger.recorder_undelivered_reason(hooks)
        self.assertIn("which process runs a hook", reason or "")

    @covers(_TRACED)
    def test_a_note_outlives_a_git_that_could_not_read_its_commit(self) -> None:
        """Criterion 6: each read the step makes; a commit Git no longer holds leaves none."""
        self.commit()
        run = commit_ledger._run
        for number, failing in enumerate(("diff-tree", "rev-parse", "log", "cat-file")):
            with self.subTest(failing):
                self.statement(f"By hand {number}.")
                sha = self.commit(step=False)

                def fails(args: list[str], root: Path, bad: str = failing) -> Any:
                    ran = run(args, root)
                    if args[0] == bad and ran is not None:
                        ran.returncode, ran.stdout = 128, ""
                    return ran

                with patch.object(commit_ledger, "_run", fails):
                    self.after()
                self.after()
                self.assertEqual(self.booked(sha), [_S1])
        gone = Path(".git/gzkit-commits") / ("1" * 40)
        gone.write_text(_S1, encoding="utf-8")
        self.after()
        self.assertFalse(gone.exists())

    @covers(_TRACED)
    def test_a_step_books_only_its_own_worktrees_commits(self) -> None:
        """Criterion 3: each worktree has a ledger of its own."""
        self.commit()
        main, side = Path.cwd(), Path("../side").resolve()
        _git(main, "worktree", "add", "-q", "-b", "side", str(side))
        self.addCleanup(shutil.rmtree, side, ignore_errors=True)
        path = side / _CATALOG / "reqs.json"
        path.write_text(path.read_text("utf-8").replace("holds.", "stands.", 1), "utf-8")
        with contextlib.chdir(side):
            self.git(_S2, "commit", "-q", "-am", "side")
        sha = _git(side, "rev-parse", "HEAD")
        self.after()
        self.assertEqual(self.booked(sha), [])
        with contextlib.chdir(side):
            self.after()
            self.assertEqual(self.booked(sha), [_S2])
        self.assertEqual(self.booked(sha), [])

    @covers(_TRACED)
    def test_the_step_deletes_nothing_but_the_notes_it_booked(self) -> None:
        """Criterion 6: Git not saying where the notes are, and a file that is no note."""
        self.commit()
        name = "a" * 40
        Path(name).write_text("the project's", encoding="utf-8")
        with patch.object(commit_ledger, "_git", return_value=""):
            self.assertEqual(after_commit([]), 0)
        self.assertEqual(Path(name).read_text("utf-8"), "the project's")
        other = Path(".git/gzkit-commits/draft")
        other.write_text("another's", encoding="utf-8")
        self.after()
        self.assertTrue(other.exists())

    @covers(_TRACED)
    def test_without_the_notes_hook_no_session_is_guessed(self) -> None:
        """Criterion 5: the commit stands and its edits are recorded, with no session."""
        self.commit()
        hooks = Path(".git/hooks")
        (hooks / commit_ledger.NOTES_HOOK_NAME).unlink()
        self.statement("By hand.")
        page = Path("docs/design/adr/pre-release/ADR-0.9.9-x/ADR-0.9.9-x.md")
        page.parent.mkdir(parents=True)
        page.write_text("x", encoding="utf-8")
        with contextlib.redirect_stderr(io.StringIO()) as said:
            sha = self.commit()
        self.assertIn("gzkit.hooks.commit_ledger --install", said.getvalue())
        self.assertEqual(self.booked(sha), [])
        rows = [r for r in _rows("artifact_edited") if r.get("commit") == sha]
        self.assertEqual([(r["path"], r.get("session")) for r in rows], [(page.as_posix(), None)])
        self.assertIn("session unknown", self.traced()[0].message)
        (hooks / commit_ledger.NOTES_HOOK_NAME).write_text("#!/bin/sh\n", encoding="utf-8")
        status = commit_ledger.install_recorder_hook(hooks)
        self.assertIn("NOT installed", status)
        self.assertEqual((hooks / commit_ledger.NOTES_HOOK_NAME).read_text("utf-8"), "#!/bin/sh\n")
        self.assertIn("is not the gzkit", commit_ledger.recorder_undelivered_reason(hooks) or "")

    @covers(_TRACED)
    def test_a_missing_session_changes_no_commit_named(self) -> None:
        """Criterion 6: no session id, a step that fails, and one that runs late."""
        self.commit()
        old = self.statement("By hand.")
        self.assertEqual(self.commit(session=None), self.named()[0])
        self.assertIn("package unknown, session unknown", self.traced()[0].message)
        self.statement(old)
        self.commit()
        self.statement("By hand.")
        with patch("gzkit.hooks.commit_ledger.ArtifactEditedEvent", side_effect=OSError("no")):
            failed = self.commit()
        self.assertEqual((self.named(), self.booked(failed)), ([failed], []))
        self.after()
        self.assertEqual(self.booked(failed), [_S1])
        self.statement(old)
        early = _at(datetime.now(UTC).isoformat(), -30)
        self.commit(step=False, ledger=False, authored=early)
        self.save("Clearer.")
        self.after()
        self.statement("By hand.")
        self.assertEqual(self.named(), [])


class PlacedTests(TracedCase):
    """Where a commit stands against a save."""

    @covers(_TRACED)
    def test_the_ledger_a_commit_holds_places_it(self) -> None:
        """Criteria 7 and 8: whatever the dates say, in the save's own second and long before."""
        for seconds in (0, -3600):
            with self.subTest(seconds=seconds):
                saved = self.save(f"Clearer {seconds}.")
                self.statement("By hand.")
                first = self.commit(authored=_at(saved, seconds))
                self.statement("By hand again.")
                self.commit(authored=_at(saved, seconds))
                self.assertEqual(self.named(), [first])
                self.statement(f"Clearer {seconds}.")
                self.commit()

    @covers(_TRACED)
    def test_a_ledger_git_cannot_read_is_never_one_without_the_save(self) -> None:
        """Criteria 7 and 8: a partial clone, and a damaged one, hold the catalog's history alone.

        Only its ledger places the change's commit, whose author date is older than the save.
        """
        self.commit()
        saved = self.save("Clearer.")
        self.statement("By hand.")
        made = self.commit(authored=_at(saved, -3600))  # the step's rows change the ledger
        self.commit(step=False)
        self.assertEqual(self.named(), [made])
        whole, ledger = Path.cwd(), self.git(None, "rev-parse", f"{made}:{_LEDGER.as_posix()}")
        partial, damaged = Path("../partial").resolve(), Path("../damaged").resolve()
        for copy in (partial, damaged):
            self.addCleanup(shutil.rmtree, copy, ignore_errors=True)
        _git(whole, "config", "uploadpack.allowFilter", "true")
        _git(whole, "clone", "-q", "--filter=blob:none", whole.as_uri(), str(partial))
        # As reading the file's history does, this fetches its contents and no older ledger.
        _git(partial, "log", "-p", "--", _path("reqs"))
        shutil.copytree(whole, damaged)
        lost = damaged / ".git" / "objects" / ledger[:2] / ledger[2:]
        lost.chmod(0o644)
        lost.unlink()
        for copy in (partial, damaged):
            with self.subTest(copy=copy.name), contextlib.chdir(copy):
                self.assertEqual(len(self.changes()), 1)
                # A newer Git fails the search itself; an older one only the reading after it.
                with self.assertRaisesRegex(GitUnreadableError, "`git (show|grep)` exited"):
                    self.traced()

    @covers(_TRACED)
    def test_a_commit_with_no_ledger_or_an_empty_one_is_still_placed(self) -> None:
        """Criterion 7: nothing there to hold the row is an answer, not a failure."""
        saved = self.save("Clearer.")
        whole = _LEDGER.read_bytes()
        makers = []
        for value, held in (("By hand.", None), ("By hand again.", b"")):
            _LEDGER.unlink() if held is None else _LEDGER.write_bytes(held)
            self.statement(value)
            makers.append(self.commit(authored=_at(saved, 5), step=False))
            _LEDGER.write_bytes(whole)
        self.assertEqual(self.named(), makers[:1])

    @covers(_TRACED)
    def test_commits_that_leave_the_ledger_out_do_not_hide_one_that_holds_it(self) -> None:
        """Criteria 7 and 8: what descends from a commit after the save is after it."""
        self.commit()
        old = _LEDGER.read_bytes()
        self.save("Clearer.")
        self.statement("By hand.")
        hand = self.commit(step=False)
        now = _LEDGER.read_bytes()
        for number in range(8):
            self.set("reqs", "statement", f"Another {number}.", index=-1)
            _LEDGER.write_bytes(old)
            self.commit(step=False)
        _LEDGER.write_bytes(now)
        found = {t.change.record: t for t in self.traced()}
        self.assertEqual([maker.commit for maker in found[_FIRST].makers], [hand])
        self.assertFalse(found[_FIRST].in_doubt)

    @covers(_TRACED)
    def test_a_later_author_date_places_a_value_no_save_knew(self) -> None:
        """Criterion 7: a commit without the ledger."""
        self.commit()
        saved = self.save("Clearer.")
        self.statement("By hand.")
        hand = self.commit(ledger=False, authored=_at(saved, 5))
        self.assertEqual(self.named(), [hand])

    @covers(_TRACED)
    def test_a_known_value_committed_later_stays_in_doubt(self) -> None:
        """Criterion 7: it may have been staged before the save."""
        self.commit()
        saved = self.save("Clearer.")
        self.statement("The first obligation holds.")
        staged = self.commit(ledger=False, authored=_at(saved, 5))
        self.statement("By hand.")
        self.assertEqual(self.doubtful(), ([staged], True))

    @covers(_TRACED)
    def test_a_value_an_older_commit_holds_by_chance_proves_nothing(self) -> None:
        """Criterion 7: the wanted change made again through gz, as the chore's guide says."""
        self.commit()
        old = self.statement("Wanted.")
        self.commit(authored=_at(datetime.now(UTC).isoformat(), -30))
        self.statement(old)
        self.commit(authored=_at(datetime.now(UTC).isoformat(), -20))
        self.save("Wanted.")
        self.statement("By hand.")
        self.assertEqual(self.named(), [])
        hand = self.commit()
        self.assertEqual(self.named(), [hand])

    @covers(_TRACED)
    def test_gz_saves_over_a_change_never_take_its_blame(self) -> None:
        """Criterion 8: two saves over the field, each committed, and another record's change."""
        self.repair()
        self.evidence("a")
        self.commit()
        self.set("work_packages", "oqe", ["a", "by hand"])
        self.statement("By hand.")
        made = self.commit("x\n\nTask: TASK-rp-0001-stamp-again-#1301", session="s-hand")
        for item in ("b", "c"):
            self.evidence(item)
            self.commit("y\n\nTask: TASK-rp-0009-other", session="s-gz")
        self.statement("Another by hand.", index=1)
        self.commit("z", session="s-other")
        want = Maker(made, "TASK-rp-0001-stamp-again-#1301", _PACKAGE, "s-hand")
        makers = {t.change.record: t.makers for t in self.traced()}
        self.assertEqual([makers[_PACKAGE], makers[_FIRST]], [(want,), (want,)])
        message = self.traced()[-1].message
        self.assertIn(f"commit {made[:12]}, package {_PACKAGE}, session s-hand", message)

    @covers(_TRACED)
    def test_a_repaired_change_is_not_blamed_for_a_later_one(self) -> None:
        """Criteria 8 and 10: repaired by hand and saved, or put back by gz itself."""
        self.repair()
        self.evidence("a")
        self.commit()
        self.set("work_packages", "oqe", [])
        self.commit()
        self.evidence("a")
        self.set("work_packages", "oqe", ["by hand"])
        self.assertEqual(self.named(), [])
        hand = self.commit()
        self.assertEqual(self.named(), [hand])

    @covers(_TRACED)
    def test_fields_changed_in_two_commits_are_traced_apart(self) -> None:
        """Criterion 8."""
        self.repair()
        self.evidence("a")
        self.commit()
        made = {}
        for field in ("procedure", "initial_conditions"):
            self.set("work_packages", field, "By hand.")
            made[field] = self.commit()
        found = {t.change.fields[0]: t.makers[0].commit for t in self.traced()}
        self.assertEqual(found, made)


class TracedTests(TracedCase):
    """What the report names once commits are placed."""

    @covers(_TRACED)
    def test_commits_whose_order_is_unknown_are_each_listed(self) -> None:
        """Criterion 9: in the save's own second, their ledger not committed with them."""
        self.commit()
        saved = self.save("Clearer.")
        self.statement("By hand.")
        first = self.commit(ledger=False, authored=_at(saved))
        self.assertEqual(self.doubtful(), ([first], True))
        self.statement("By hand again.")
        second = self.commit(ledger=False, authored=_at(saved))
        self.assertEqual(self.doubtful(), ([second, first], True))
        self.statement("By hand once more.")
        certain = self.commit()
        self.assertEqual(self.doubtful(), ([certain, second, first], False))

    @covers(_TRACED)
    def test_a_commit_that_removed_the_record_may_be_the_one(self) -> None:
        """Criterion 9: the field left its fingerprint when its record went."""
        self.commit()
        saved = self.save("Clearer.")
        path = _CATALOG / "reqs.json"
        clean = path.read_bytes()
        self.hand("reqs", lambda held: held.__delitem__(0))
        gone = self.commit(ledger=False, authored=_at(saved))
        path.write_bytes(clean)
        self.statement("By hand.")
        back = self.commit()
        self.assertEqual(self.doubtful(), ([back, gone], False))

    @covers(_TRACED)
    def test_a_rebased_older_commit_is_listed_only_where_it_may_be_the_one(self) -> None:
        """Criteria 7 and 9: its committer date moves past the save, its author date stays."""
        early = _at(datetime.now(UTC).isoformat(), -60)
        self.commit(ledger=False, authored=early)
        self.save("Clearer.")
        later = _at(datetime.now(UTC).isoformat(), 5)
        env = {"date": later, "author": early}
        _git(Path.cwd(), "commit", "-q", "--amend", "--no-edit", "--allow-empty", **env)
        old = _git(Path.cwd(), "rev-parse", "HEAD")
        self.statement("By hand.")
        self.assertEqual(self.doubtful(), ([old], True))
        # once a newer commit reads as fingerprinted, the older one cannot be the one
        self.statement("Clearer.")
        self.commit()
        self.statement("By hand.")
        hand = self.commit()
        self.assertEqual(self.named(), [hand])

    @covers(_TRACED)
    def test_a_change_no_commit_shows_names_none(self) -> None:
        """Criterion 10: the save committed and not, and a value set, changed and set back."""
        self.commit(authored=_at(datetime.now(UTC).isoformat(), -90))
        self.statement("By hand.")
        self.assertEqual(self.named(), [])
        self.assertIn("No commit shows it.", self.traced()[0].message)
        self.statement("The first obligation holds.")
        for value, landed in (("A.", True), ("B.", True), ("A.", False)):
            self.save(value)
            if landed:
                self.commit(ledger=False, authored=_at(datetime.now(UTC).isoformat(), -60))
        self.statement("By hand.")
        self.assertEqual(self.named(), [])
        hand = self.commit()
        self.assertEqual(self.named(), [hand])

    @covers(_TRACED)
    def test_a_record_added_or_removed_is_traced(self) -> None:
        """Criterion 11, on a file of each kind of verb."""
        self.repair()
        self.evidence("a")
        self.commit()
        for kind in ("work_packages", "reqs"):
            with self.subTest(kind):
                path = _CATALOG / f"{kind}.json"
                clean = path.read_bytes()
                self.hand(kind, lambda held: held.__delitem__(0))
                gone = self.commit()
                self.assertEqual(self.named(), [gone])
                path.write_bytes(clean)
                self.commit()
                self.hand(kind, lambda held: held.append(dict(held[0])))
                twice = self.commit()
                self.assertEqual(self.named(), [twice])
                path.write_bytes(clean)
                self.commit()
                self.assertEqual(self.changes(), [])

    @covers(_TRACED)
    def test_a_record_added_by_hand_is_traced_past_a_save_of_it(self) -> None:
        """Criterion 11: gz changes one field of it, which adopts nothing."""
        self.repair()
        self.evidence("a")
        self.commit()
        new = "RP-0016-byhand"
        self.hand("work_packages", lambda held: held.append({**held[0], "id": new, "issues": [2]}))
        made = self.commit()
        self.gz("wp", "initiate", new, "--operator-text", "open it")
        self.evidence("b", new)
        self.commit()
        self.assertEqual(self.named(), [made])
        self.hand("reqs", lambda held: held[0].update(extra="By hand."))
        added = self.commit()
        found = {t.change.path: t.makers[0].commit for t in self.traced()}
        self.assertEqual(found[_path("reqs")], added)

    @covers(_TRACED)
    def test_a_record_removed_before_any_commit_names_none(self) -> None:
        """Criterion 11."""
        self.commit(authored=_at(datetime.now(UTC).isoformat(), -60))
        self.gz("catalog", "req", "--outcome", _OUT, "--slug", "late", "--statement", "S.",
                "--criterion", "s|o|e", "--kind", "BEHAVIOR")  # fmt: skip
        self.hand("reqs", lambda held: held.__delitem__(-1))
        self.assertEqual([c.how for c in self.changes()], ["removed"])
        self.assertEqual(self.named(), [])

    @covers(_TRACED)
    def test_a_third_value_beside_an_unfinished_save_is_traced(self) -> None:
        """Criterion 12: what the save found and what it intended both read as fingerprinted."""
        self.commit()
        with patch(_SWAP, side_effect=OSError("full")):
            self.gz("catalog", "edit", _FIRST, "--field", "statement", "--value", "Clearer.",
                    "--editor", "claude-code", "--approver", "g0", code=3)  # fmt: skip
        self.statement("By hand.")
        self.assertEqual(self.named(), [])
        hand = self.commit()
        self.assertEqual(self.named(), [hand])
        for known in ("The first obligation holds.", "Clearer."):
            self.statement(known)
            self.assertNotIn("statement", [f for c in self.changes() for f in c.fields])

    @covers(_TRACED)
    def test_a_package_the_ledger_ever_held_is_named_from_its_trailer(self) -> None:
        """Criterion 13: one initiated, and a draft known by its fingerprints alone."""
        self.repair()
        self.evidence("a")
        self.gz("wp", "new", "--kind", "work", "--slug", "draft", "--outcome", _OUT,
                "--initial-conditions", "NA", "--procedure", "NA", "--test-and-inspection", "NA",
                "--system-restoration", "NA")  # fmt: skip
        self.commit()
        self.hand("work_packages", lambda held: held.clear())
        self.commit("x\n\nTask: TASK-wp-0002-draft-cleanup")
        packages = {maker.package for found in self.traced() for maker in found.makers}
        self.assertEqual(packages, {"WP-0002-draft"})
        self.commit("amended")
        _git(Path.cwd(), "reset", "-q", "--soft", "HEAD~2")
        self.commit("x\n\nTask: TASK-rp-0001-stamp-#1301")
        packages = {maker.package for found in self.traced() for maker in found.makers}
        self.assertEqual(packages, {_PACKAGE})

    @covers(_TRACED)
    def test_a_trailer_naming_no_package_is_shown_as_unknown(self) -> None:
        """Criterion 14."""
        self.commit()
        self.statement("By hand.")
        self.commit("x\n\nTask: TASK-gz-git-sync")
        self.assertIn("package unknown (TASK-gz-git-sync), session s-1", self.traced()[0].message)

    @covers(_TRACED)
    def test_a_commit_landing_after_the_reading_changes_nothing_it_names(self) -> None:
        """Criteria 8 and 15: put back, then made again, between the reading and the trace."""
        self.commit()
        old = self.statement("By hand.")
        hand = self.commit()
        reading = read_outside_changes(Path.cwd())
        self.statement(old)
        self.commit()
        self.statement("By hand again.")
        again = self.commit()
        (found,) = trace(Path.cwd(), reading)
        self.assertEqual([maker.commit for maker in found.makers], [hand])
        self.assertEqual(self.named(), [again])

    @covers(_TRACED)
    def test_a_reading_with_no_commit_is_never_traced_to_a_later_one(self) -> None:
        """Criterion 10: no commit yet, and Git unreadable while the catalog was read."""
        self.commit()
        self.statement("By hand.")
        _git(Path.cwd(), "update-ref", "-d", "HEAD")
        reading = read_outside_changes(Path.cwd())
        self.commit()
        (found,) = trace(Path.cwd(), reading)
        self.assertEqual(found.makers, ())
        self.assertIn("No commit shows it.", found.message)
        with self.assertRaisesRegex(GitUnreadableError, "named no commit"):
            trace(Path.cwd(), reading._replace(head=None))

    @covers(_TRACED)
    def test_a_damaged_branch_is_never_one_with_no_commit(self) -> None:
        """Criterion 10: Git answers alike for both, and only one has a history to miss."""
        self.statement("By hand.")
        self.commit()
        branch = Path(".git") / _git(Path.cwd(), "symbolic-ref", "HEAD")
        branch.write_text("damaged\n", encoding="utf-8")
        with self.assertRaisesRegex(GitUnreadableError, "named no commit"):
            self.traced()

    @covers(_TRACED)
    def test_a_field_with_no_name_is_shown_and_traced(self) -> None:
        """Criteria 8 and 11: it is a field, and not the record."""
        self.save("Clearer.")
        self.commit()
        self.hand("reqs", lambda held: held[0].update({"": 1}))
        made = self.commit()
        self.assertEqual(self.named(), [made])
        self.assertIn(f'{_FIRST} ("") was changed', self.traced()[0].message)

    @covers(_TRACED)
    def test_a_change_of_type_alone_is_traced_to_its_commit(self) -> None:
        """Criterion 8: text made the number it spells, then changed again."""
        self.save("1.0000000000000001")
        self.commit()
        path = _CATALOG / "reqs.json"
        held = path.read_text("utf-8")
        path.write_text(held.replace('"1.0000000000000001"', "1.0000000000000001"), "utf-8")
        first = self.commit()
        path.write_text(held.replace('"1.0000000000000001"', '"Other."'), "utf-8")
        self.commit()
        self.assertEqual(self.named(), [first])

    @covers(_TRACED)
    def test_a_shallow_clone_blames_no_commit_for_what_came_before_it(self) -> None:
        """Criterion 8: its oldest commit holds the change, and did not make it."""
        self.save("Clearer.")
        self.commit()
        self.statement("By hand.")
        made = self.commit(session=_S1)
        Path("other.txt").write_text("x", encoding="utf-8")
        tip = self.commit(session=_S2)
        whole, clone = Path.cwd(), Path("../shallow").resolve()
        _git(whole, "clone", "-q", "--depth", "1", whole.as_uri(), str(clone))
        self.addCleanup(shutil.rmtree, clone, ignore_errors=True)
        with contextlib.chdir(clone):
            message = self.traced()[0].message
            self.assertIn(f"Made in commit {tip[:12]} or one before it", message)
            self.assertNotIn("session", message)
            _git(clone, "fetch", "-q", "--unshallow")
            self.assertEqual(self.named(), [made])

    @covers(_TRACED)
    def test_a_change_made_again_names_the_commit_that_made_it_again(self) -> None:
        """Criterion 15."""
        self.commit()
        old = self.statement("By hand.")
        self.commit()
        self.statement(old)
        self.commit()
        self.statement("By hand.")
        self.assertEqual(self.named(), [])
        self.assertEqual([self.commit(session="s-2")], self.named())


class MergedTests(TracedCase):
    """What the report names where the history has more than one line."""

    def value(self, field: str, text: str) -> None:
        """Set a field of the package by hand."""
        self.set("work_packages", field, text)

    def fork(self) -> None:
        """Commit a package gz wrote, then leave a side branch as it stood."""
        self.repair()
        self.evidence("a")
        self.commit()
        _git(Path.cwd(), "branch", "side")

    def merge(self, **settled: str) -> str:
        """Merge the side branch, both ledgers kept, with the fields settled as given.

        Returns:
            The merge's id.

        """
        root = Path.cwd()
        held = json.loads((_CATALOG / "work_packages.json").read_text("utf-8"))
        rows = _LEDGER.read_text("utf-8").splitlines()
        theirs = _git(root, "show", f"side:{_LEDGER.as_posix()}").splitlines()
        with contextlib.suppress(subprocess.CalledProcessError):
            self.git("s-merge", *_STASHING, "merge", "-q", "--no-commit", "--no-ff", "side")
        held["work_packages"][0].update(settled)
        text = json.dumps(held, indent=2) + "\n"
        (_CATALOG / "work_packages.json").write_text(text, "utf-8")
        _LEDGER.write_text("\n".join(dict.fromkeys([*theirs, *rows])) + "\n", "utf-8")
        merged = self.commit("merge", session="s-merge")
        self.assertEqual(len(_git(root, "log", "-1", "--format=%P").split()), 2)
        return merged

    def side(self, count: int, field: str) -> list[str]:
        """Commit changes of a field on the side branch, which has no later row.

        Returns:
            Their ids.

        """
        root = Path.cwd()
        _git(root, "stash", "-q")
        _git(root, "checkout", "-q", "side")
        made = []
        for number in range(count):
            self.value(field, f"Side {number}.")
            made.append(self.commit(step=False, session="s-side"))
        _git(root, "checkout", "-q", "main")
        _git(root, "stash", "pop", "-q")
        return made

    @covers(_TRACED)
    def test_a_merge_takes_no_blame_for_a_change_one_side_brought(self) -> None:
        """Criteria 7 and 8: the save's row is on the main line, not on a longer side line."""
        self.fork()
        self.evidence("b")
        self.commit()
        self.value("procedure", "By hand.")
        hand = self.commit(session="s-hand")
        self.side(4, "initial_conditions")
        self.merge(initial_conditions="Settled.")
        found = {t.change.fields: t for t in self.traced()}
        (maker,) = found["procedure",].makers
        self.assertEqual((maker.commit, maker.session), (hand, "s-hand"))
        self.assertFalse(found["procedure",].in_doubt)

    @covers(_TRACED)
    def test_a_change_two_lines_each_made_is_traced_to_both(self) -> None:
        """Criterion 8: neither came before the other, so neither is chosen."""
        self.fork()
        self.after()
        row = self.commit("rows", step=False)
        _git(Path.cwd(), "branch", "-f", "side", row)
        self.value("procedure", "Both.")
        mine = self.commit(session="s-main", step=False)
        _git(Path.cwd(), "checkout", "-q", "side")
        self.value("procedure", "Both.")
        Path("other.txt").write_text("x", encoding="utf-8")
        theirs = self.commit("theirs", session="s-side", step=False)
        _git(Path.cwd(), "checkout", "-q", "main")
        self.git("s-merge", "merge", "-q", "--no-edit", "side")
        self.after()
        (found,) = self.traced()
        self.assertEqual({maker.commit for maker in found.makers}, {mine, theirs})
        self.assertEqual({maker.session for maker in found.makers}, {"s-main", "s-side"})
        self.assertFalse(found.in_doubt)
        self.assertIn("Made in each of these, on lines merged since", found.message)
        _git(Path.cwd(), "config", "log.follow", "true")
        self.assertEqual(self.traced(), [found])

    @covers(_TRACED)
    def test_a_line_in_doubt_that_made_the_same_change_is_listed_too(self) -> None:
        """Criterion 9: it holds no row of the save and falls in its second; both are listed."""
        self.fork()
        self.evidence("b")
        saved = str(self.saved_at())
        self.after()
        self.set("work_packages", "oqe", ["both"])
        mine = self.commit(session="s-main", step=False)
        _git(Path.cwd(), "checkout", "-q", "side")
        self.set("work_packages", "oqe", ["both"])
        theirs = self.commit(ledger=False, step=False, committed=saved, authored=saved)
        _git(Path.cwd(), "checkout", "-q", "main")
        self.merge(procedure="Settled.")
        (found,) = [one for one in self.traced() if one.change.fields == ("oqe",)]
        self.assertTrue(found.in_doubt)
        self.assertEqual({maker.commit for maker in found.makers}, {mine, theirs})

    def saved_at(self) -> object:
        """Return when gz last saved the packages."""
        return [r["ts"] for r in _rows(_SAVING) if r["id"] == _path("work_packages")][-1]

    @covers(_TRACED)
    def test_a_merge_is_named_for_what_it_settled(self) -> None:
        """Criterion 8: no parent after the save holds the change."""
        self.fork()
        self.evidence("b")
        self.commit()
        self.side(2, "initial_conditions")
        merged = self.merge(procedure="Settled.")
        found = {t.change.fields: t.makers for t in self.traced()}
        self.assertEqual(
            [(m.commit, m.session) for m in found["procedure",]], [(merged, "s-merge")]
        )


def _hand_order(field: str) -> None:
    """Change the newest order's field as an editor would."""
    path = _CATALOG / "orders.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["orders"][-1][field] = "By hand."
    path.write_text(json.dumps(payload), encoding="utf-8")


class ReportTests(FingerprintCase):
    def project(self) -> dict[Path, bytes]:
        """Read every file of the project, so one the check adds is seen too."""
        files = (p for p in Path().rglob("*") if p.is_file() and p.parts[0] != ".git")
        return {p: p.read_bytes() for p in files}

    @covers(_RUNS)
    def test_the_chore_names_an_outside_change_and_writes_nothing(self) -> None:
        """Criteria 1 and 5."""
        registry = json.loads((_CHORES / "registry.json").read_text(encoding="utf-8"))
        (chore,) = [c for c in registry["chores"] if c["slug"] == "catalog-fingerprints"]
        folder = _CHORES.parent.parent / chore["path"]
        acceptance = json.loads((folder / "acceptance.json").read_text(encoding="utf-8"))
        script = folder / "check_fingerprints.py"
        self.assertTrue(acceptance["criteria"][0]["command"].endswith("/check_fingerprints.py"))
        spec = importlib.util.spec_from_file_location("check_fingerprints", script)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for change, code, said in ((None, 0, "0 change(s)"), ("By hand.", 3, f"{_FIRST} (st")):
            with self.subTest(code=code):
                if change is not None:
                    self.set("reqs", "statement", change)
                Path(".gzkit/ledger.jsonl.lock").unlink(missing_ok=True)
                before = self.project()
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(module.main(), code)
                self.assertIn(said, out.getvalue())
                self.assertEqual(self.project(), before)

    @covers(_RUNS)
    def test_the_chore_names_a_change_whatever_git_is_set_to_print(self) -> None:
        """Criterion 1: colors, signatures and encodings a user may turn on for themselves."""
        root = Path.cwd()
        self.edit(_FIRST, "statement", "Clearer.")
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "saved")
        self.set("reqs", "statement", "By hand.")
        Path(".git/info").mkdir(exist_ok=True)
        Path(".git/info/attributes").write_text("*.json diff=shown\n", encoding="utf-8")
        _git(root, "commit", "-q", "-a", "-m", "by hand\n\nTask: TASK-shown")
        made = _git(root, "rev-parse", "HEAD")
        for name, value in (
            ("color.grep", "always"),
            ("color.ui", "always"),
            ("i18n.logOutputEncoding", "UTF-16"),
            ("log.showSignature", "true"),
            ("trailer.separators", "="),
            ("diff.shown.textconv", "echo '{}' #"),
        ):
            with self.subTest(name):
                _git(root, "config", name, value)
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(_chore().main(), 3)
                self.assertIn(f"Made in commit {made[:12]}", out.getvalue())
                self.assertIn("(TASK-shown)", out.getvalue())
                _git(root, "config", "--unset", name)

    @covers(_RUNS)
    def test_the_chore_names_a_change_whose_trailer_runs_on(self) -> None:
        """Criterion 1, and REQ-0038 criteria 13 and 14: a trailer is wrapped, or holds a mark."""
        root = Path.cwd()
        self.repair()
        self.edit(_FIRST, "statement", "Clearer.")
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "saved")
        for trailer, said in (
            (f"TASK-{_PACKAGE}-#1301,\n  TASK-none", f"package {_PACKAGE},"),
            ("TASK-none,\n  as it runs on", "package unknown (TASK-none, as it runs on)"),
            ("TASK-none\x1f \u2028 on", "package unknown (TASK-none"),
        ):
            with self.subTest(trailer):
                self.set("reqs", "statement", trailer)
                _git(root, "add", "-A")
                _git(root, "commit", "-q", "-m", f"by hand\n\nTask: {trailer}")
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(_chore().main(), 3)
                self.assertIn(said, out.getvalue())
                self.assertIn(_git(root, "rev-parse", "HEAD")[:12], out.getvalue())
                _git(root, "reset", "-q", "--hard", "HEAD~1")

    @covers(_RUNS)
    def test_the_chore_names_a_change_holding_half_a_character(self) -> None:
        """Criterion 1: JSON may write one, and no file or stream takes it."""
        path = _CATALOG / "reqs.json"
        held = path.read_text("utf-8")
        mine = held.replace('"statement": "', '"stat\\ud800": 1, "statement": "\\ud800', 1)
        self.assertNotEqual(mine, held)
        path.write_text(mine, "utf-8")
        with tempfile.TemporaryFile("w", encoding="utf-8") as out, contextlib.redirect_stdout(out):
            self.assertEqual(_chore().main(), 3)

    @covers(_RUNS)
    def test_the_chore_names_a_change_beside_any_file_that_is_not_there(self) -> None:
        """Criteria 1 and 4: whichever file it is, and where Git cannot be read besides."""
        self.repair()
        self.edit(_FIRST, "statement", "Clear.")
        _git(Path.cwd(), "add", "-A")
        _git(Path.cwd(), "commit", "-q", "-m", "saved")
        self.set("reqs", "statement", "By hand.")
        for path in sorted(_CATALOG.iterdir()):
            if path.name == "reqs.json" or path.stem not in GZ_WRITTEN_KINDS:
                continue
            with self.subTest(path.name):
                aside = path.rename(Path("aside"))
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(_chore().main(), 3)
                self.assertIn(f"{_FIRST} (statement) was changed", out.getvalue())
                self.assertIn(f"did not run for {_path(path.stem)}", out.getvalue())
                aside.rename(path)
        broken = patch(
            "gzkit.governance.trust_audits.catalog.subprocess.run", side_effect=OSError("x")
        )
        with broken, contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(_chore().main(), 3)
        self.assertIn(f"{_FIRST} (statement) was changed", out.getvalue())
        self.assertIn("could not be read: git could not run (x)", out.getvalue())

    @covers(_RUNS)
    def test_the_check_fetches_nothing_into_a_partial_clone(self) -> None:
        """Criteria 1, 4 and 5: the change is named, and what the clone lacks is said."""
        root = Path.cwd()
        self.edit(_FIRST, "statement", "Clear.")
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "saved")
        for statement in ("By hand.", "By hand again."):
            self.set("reqs", "statement", statement)
            _git(root, "commit", "-q", "-a", "-m", statement)
        _git(root, "config", "uploadpack.allowFilter", "true")
        clone = Path(tempfile.mkdtemp()) / "partial"
        self.addCleanup(shutil.rmtree, clone.parent, ignore_errors=True)
        _git(root, "clone", "-q", "--filter=blob:none", root.as_uri(), str(clone))
        with contextlib.chdir(clone):
            before = {path: path.stat().st_mtime_ns for path in Path(".git").rglob("*")}
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(_chore().main(), 3)
            after = {path: path.stat().st_mtime_ns for path in Path(".git").rglob("*")}
        self.assertEqual(before, after)
        self.assertIn(f"{_FIRST} (statement) was changed", out.getvalue())
        self.assertIn("could not be read", out.getvalue())

    @covers(_RUNS)
    def test_the_chore_names_a_copy_beside_a_file_that_is_not_there(self) -> None:
        """Criteria 1 and 4: what could be read is still said, and what could not."""
        self.edit(_FIRST, "statement", "Clear.")
        path = _CATALOG / "reqs.json"
        copy = path.rename(path.with_name(f"{path.name}.{'a' * 16}.kept"))
        for code in (3, 1):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(_chore().main(), code)
            self.assertEqual(copy.name in out.getvalue(), code == len("yes"))
            self.assertIn(f"did not run for {_path('reqs')}", out.getvalue())
            copy.unlink(missing_ok=True)

    @covers(_RUNS)
    def test_a_close_from_opened_reports_and_goes_on(self) -> None:
        """Criterion 2: an order closed on landed work, never accepted."""
        repair, close = self.ready_to_close_landed()
        self.set("orders", "purpose", "By hand.")
        self.assertIn(
            "RO-0001-close (purpose) was changed outside gz", self.gz(*close, f"{repair}@1")
        )
        self.assertEqual(_rows("order_transitioned")[-1]["to_state"], "closed")

    @covers(_RUNS)
    def test_a_check_that_fails_says_so_and_stops_nothing(self) -> None:
        """Criterion 4: the check raising, and Git unavailable to a finding."""
        repair, close = self.ready_to_close_landed()
        with patch(_REPORT, side_effect=KeyError("records")):
            output = self.gz(*close, f"{repair}@1")
        self.assertIn("did not run: 'records'", output)
        self.assertEqual(_rows("order_transitioned")[-1]["to_state"], "closed")
        self.set("reqs", "statement", "By hand.")
        err = io.StringIO()
        with (
            patch("gzkit.governance.trust_audits.catalog.subprocess.run", side_effect=OSError("x")),
            contextlib.redirect_stderr(err),
        ):
            report_outside_changes(Path.cwd())
        self.assertIn(f"{_FIRST} (statement) was changed", err.getvalue())
        self.assertEqual(err.getvalue().count("did not run: git could not run (x)"), 1)

    @covers(_RUNS)
    def test_a_git_that_cannot_be_read_is_said_with_nothing_changed(self) -> None:
        """Criterion 4: a clean catalog reads the same whether or not the check could run."""
        for said in ("", "did not run: git could not run (x)"):
            err = io.StringIO()
            broken = patch(
                "gzkit.governance.trust_audits.catalog.subprocess.run", side_effect=OSError("x")
            )
            with (
                broken if said else contextlib.nullcontext(),
                contextlib.redirect_stderr(err),
            ):
                report_outside_changes(Path.cwd())
            self.assertIn(said, err.getvalue())
            self.assertEqual(err.getvalue().count("\n"), 1 if said else 0)

    @covers(_RUNS)
    def test_a_commit_git_cannot_read_is_a_check_that_did_not_run(self) -> None:
        """Criterion 4: the history is listed, and the file at a commit is not readable."""
        _git(Path.cwd(), "add", "-A")
        _git(Path.cwd(), "commit", "-q", "-m", "base")
        sha = _git(Path.cwd(), "rev-parse", f"HEAD:{_path('reqs')}")
        self.set("reqs", "statement", "By hand.")
        lost = Path(".git") / "objects" / sha[:2] / sha[2:]
        lost.rename("lost")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            report_outside_changes(Path.cwd())
        self.assertIn(f"{_FIRST} (statement) was changed", err.getvalue())
        self.assertEqual(err.getvalue().count("did not run: `git show` exited"), 1)

    @covers(_RUNS)
    def test_a_release_reports_and_goes_on(self) -> None:
        """Criterion 3: the dry run, and the run that writes."""
        self.set("reqs", "statement", "By hand.")
        name = "gzkit.commands.patch_release"
        tagged = _build_mock_git_cmd(
            tag_output="v0.1.0", tag_date="2026-10-11T00:00:00+00:00", src_commits={}
        )
        for dry_run in (True, False):
            with self.subTest(dry_run=dry_run):
                out, err = io.StringIO(), io.StringIO()
                with (
                    patch(f"{name}.run_exec", side_effect=_build_mock_run_exec(view_payloads={})),
                    patch(f"{name}.git_cmd", side_effect=tagged),
                    patch(f"{name}._read_current_project_version", return_value="0.1.0"),
                    patch(f"{name}.sync_project_version", return_value=[]),
                    contextlib.redirect_stdout(out),
                    contextlib.redirect_stderr(err),
                ):
                    patch_release_cmd(dry_run=dry_run, as_json=True)
                self.assertIn(f"{_FIRST} (statement) was changed outside gz", err.getvalue())
                self.assertEqual(json.loads(out.getvalue())["proposed_version"], "0.1.1")
        self.assertEqual(len(_rows("patch-release")), 1)


class AcceptTests(_OrderAcceptance):
    @covers(_RUNS)
    def test_an_accept_reports_and_goes_on(self) -> None:
        """Criterion 2."""
        for args in (("init", "-q"), ("add", "-A"), ("-c", "user.name=g0", "-c",
                     "user.email=g0@example.invalid", "commit", "-q", "-m", "base")):  # fmt: skip
            _git(Path.cwd(), *args)
        self.new("next")
        self.init()
        self.approve(self.proof())
        _hand_order("purpose")
        with (
            patch("gzkit.commands.wp_order.footprint_refusal", return_value=None),
            patch("gzkit.commands.wp_order.report_outside_changes", report_outside_changes),
        ):
            output = self.accept()
        self.assertIn("RO-0002-next (purpose) was changed outside gz", output)
        self.assertEqual(self.state(), "accepted")


if __name__ == "__main__":
    unittest.main()
