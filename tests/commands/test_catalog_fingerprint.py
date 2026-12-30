"""Outside changes to the catalog: noticed, traced and reported (REQ-0034 to REQ-0036)."""

import contextlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any, override
from unittest.mock import patch

from gzkit.commands.patch_release import patch_release_cmd
from gzkit.events import CatalogFileSavedEvent, CatalogFileSavingEvent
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
from gzkit.models.catalog_store import field_digests
from gzkit.traceability import covers
from gzkit.validate_pkg.ledger_check import validate_ledger
from tests.adr.test_patch_release import _build_mock_git_cmd, _build_mock_run_exec
from tests.commands.common import _isolated_git_env
from tests.commands.test_catalog_admit import _CATALOG, _LEDGER, _admission, _rows
from tests.commands.test_catalog_edit import _FIRST, _OUT, _PACKAGE, _EditCase
from tests.commands.test_wp_order_acceptance import _OrderAcceptance
from tests.test_order_ledger_landed import _git

if TYPE_CHECKING:
    from collections.abc import Callable

    from gzkit.ledger import Ledger

_NOTICED = "REQ-0035-outside-change-noticed-one-way"
_TRACED = "REQ-0036-outside-change-traced-by-content"
_RUNS = "REQ-0034-outside-change-check-runs"
_CHORES = Path(__file__).resolve().parents[2] / ".gzkit" / "chores"
_REPORT = "gzkit.governance.trust_audits.catalog.read_outside_changes"
_SAVING = "catalog_file_saving"
_SAVED = "catalog_file_saved"
_SWAP = "gzkit.models.catalog_store._swap_in"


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
        path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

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
    def test_a_save_over_the_changed_field_leaves_it_reported(self) -> None:
        """Criterion 7: saved over twice, once more unfinished, then put back."""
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
        """Criterion 8."""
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
        """Criterion 8: the record lacks a field its model gives a default."""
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
        """Criteria 1 and 10: a failed edit, a resume that fails, and the one that ends it."""
        self.failed_edit(_FIRST, "statement", "Clearer.")
        blocker = _CATALOG / "reqs.json.tmp"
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

    def before_swap(self, act: Callable[[], object]) -> Any:
        """Run *act* once, after a save's first row is booked and before its file is replaced."""
        swap = catalog_store._swap_in
        waiting = [act]

        def interrupted(*args: Any) -> bool:
            if waiting:
                waiting.pop()()
            return swap(*args)

        return patch(_SWAP, interrupted)

    @covers(_NOTICED)
    def test_an_editors_save_just_before_the_file_is_replaced_is_kept(self) -> None:
        """Criterion 6: the write starts over from what the file holds, and ends its first try."""
        self.repair()
        self.evidence("a")
        opened = len(self.saves("work_packages"))
        with self.before_swap(lambda: self.set("work_packages", "procedure", "By hand.")):
            self.evidence("b")
        held = json.loads((_CATALOG / "work_packages.json").read_text("utf-8"))["work_packages"][0]
        self.assertEqual((held["procedure"], held["oqe"]), ("By hand.", ["a", "b"]))
        self.assertEqual([c.fields for c in self.changes()], [("procedure",)])
        self.assertEqual(self.reading().unfinished, ())
        self.assertEqual(len(self.saves("work_packages")), opened + 2)

    @covers(_NOTICED)
    def test_a_write_refused_after_its_first_try_leaves_no_unfinished_save(self) -> None:
        """Criterion 9: the field the command sets, or its record, is changed at that instant."""
        self.repair()
        self.evidence("a")
        with self.before_swap(lambda: self.set("work_packages", "oqe", ["by hand"])):
            self.gz("wp", "evidence", _PACKAGE, "--oqe", "b", code=2)
        self.assertEqual([c.fields for c in self.changes()], [("oqe",)])
        self.assertEqual(self.reading().unfinished, ())
        with self.before_swap(lambda: self.hand("reqs", lambda held: held.__delitem__(0))):
            self.edit(_FIRST, "statement", "Clearer.", code=3)
        self.assertIn((_FIRST, "removed"), [(c.record, c.how) for c in self.changes()])
        self.assertEqual(self.reading().unfinished, ())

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
        """Criteria 9 and 10: its file written or not, with a resume and without one."""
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
        """Criterion 10."""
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
        """Criterion 9: an admission stopped at either file, then resumed."""
        for stopped in ("outcomes", "reqs"):
            with self.subTest(stopped):
                for kind in ("outcomes", "reqs"):
                    self.hand(kind, lambda held: held.clear())
                rows = _LEDGER.read_text(encoding="utf-8").splitlines(keepends=True)
                others = [r for r in rows if not re.search(r'"event":"(catalog|outcome)_', r)]
                _LEDGER.write_text("".join(others), encoding="utf-8")
                blocker = _CATALOG / f"{stopped}.json.tmp"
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
        """Criterion 11."""
        self.set("capabilities", "name", "By hand.")
        reading = self.reading()
        self.assertEqual(reading.changes, ())
        self.assertIn(_path("capabilities"), reading.unmarked)
        self.capability("one")
        self.assertNotIn(_path("capabilities"), self.reading().unmarked)


def _at(ts: str, seconds: int = 0) -> str:
    """Return a commit date in a save's own second, or some seconds from it."""
    return (datetime.fromisoformat(ts) + timedelta(seconds=seconds)).isoformat()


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
        _git(Path.cwd(), "commit", "-q", "--allow-empty", "-m", message, **dates)
        if step:
            self.after(session)
        return _git(Path.cwd(), "rev-parse", "HEAD")

    def after(self, session: str | None) -> None:
        named = {"CLAUDE_CODE_SESSION_ID": session or "", "CLAUDE_SESSION_ID": ""}
        with patch.dict(os.environ, named):
            self.assertEqual(after_commit([]), 0)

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


class PlacedTests(TracedCase):
    """The step after a commit, and where a commit stands against a save."""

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
        self.after("s-9")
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

    def booked(self, sha: str) -> list[tuple[str, str]]:
        rows = [r for r in _rows("artifact_edited") if r.get("commit") == sha]
        return [(r["path"], r["session"]) for r in rows]

    @covers(_TRACED)
    def test_a_commit_that_follows_is_never_booked_as_the_one_before_it(self) -> None:
        """Criterion 1: the head moves before the step starts, and while it runs."""
        self.commit()
        self.statement("By hand.")
        first = self.commit(step=False)
        self.statement("By hand again.")
        second = self.commit(step=False)
        named = {"CLAUDE_CODE_SESSION_ID": "s-1", "CLAUDE_SESSION_ID": ""}
        with patch.dict(os.environ, named):
            self.assertEqual(after_commit([first]), 0)
        self.assertEqual(self.booked(first), [(_path("reqs"), "s-1")])
        self.assertEqual(self.booked(second), [])

        later: list[str] = []

        def moved(*_args: object) -> list[str]:
            self.statement("By hand once more.")
            later.append(self.commit(step=False))
            return []

        with patch.object(commit_ledger, "record_committed_artifact_edits", moved):
            self.after("s-2")
        self.assertEqual(self.booked(second), [(_path("reqs"), "s-2")])
        self.assertEqual(self.booked(later[0]), [])

    @unittest.skipIf(os.name == "nt", "the stand-in uv is a POSIX script")
    @covers(_TRACED)
    def test_the_hooks_shell_names_the_commit_before_python_starts(self) -> None:
        """Criterion 1: the installed hook hands uv the head as it starts."""
        sha = self.commit(step=False)
        stand_in = Path("bin/uv").resolve()
        stand_in.parent.mkdir()
        stand_in.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n', encoding="utf-8")
        stand_in.chmod(0o755)
        path = f"{stand_in.parent}{os.pathsep}{os.environ['PATH']}"
        ran = subprocess.run(  # noqa: S603 — the hook body gzkit installs
            ["sh", "-c", commit_ledger.render_recorder_hook()],
            env=_isolated_git_env({**os.environ, "PATH": path}),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        self.assertEqual(ran.stdout.split(), ["run", "-m", "gzkit.hooks.commit_ledger", sha])

    @covers(_TRACED)
    def test_a_missing_session_changes_no_commit_named(self) -> None:
        """Criterion 3: no session id, a step that fails, and one that runs late."""
        self.commit()
        old = self.statement("By hand.")
        self.assertEqual(self.commit(session=None), self.named()[0])
        self.assertIn("package unknown, session unknown", self.traced()[0].message)
        self.statement(old)
        self.commit()
        self.statement("By hand.")
        with patch("gzkit.hooks.commit_ledger.ArtifactEditedEvent", side_effect=OSError("no")):
            failed = self.commit()
        self.assertEqual(self.named(), [failed])
        self.statement(old)
        early = _at(datetime.now(UTC).isoformat(), -30)
        self.commit(step=False, ledger=False, authored=early)
        self.save("Clearer.")
        self.after("s-late")
        self.statement("By hand.")
        self.assertEqual(self.named(), [])

    @covers(_TRACED)
    def test_the_ledger_a_commit_holds_places_it(self) -> None:
        """Criteria 4 and 5: whatever the dates say, in the save's own second and long before."""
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
    def test_a_later_author_date_places_a_value_no_save_knew(self) -> None:
        """Criterion 4: a commit without the ledger."""
        self.commit()
        saved = self.save("Clearer.")
        self.statement("By hand.")
        hand = self.commit(ledger=False, authored=_at(saved, 5))
        self.assertEqual(self.named(), [hand])

    @covers(_TRACED)
    def test_a_known_value_committed_later_stays_in_doubt(self) -> None:
        """Criterion 4: it may have been staged before the save."""
        self.commit()
        saved = self.save("Clearer.")
        self.statement("The first obligation holds.")
        staged = self.commit(ledger=False, authored=_at(saved, 5))
        self.statement("By hand.")
        self.assertEqual(self.doubtful(), ([staged], True))

    @covers(_TRACED)
    def test_a_value_an_older_commit_holds_by_chance_proves_nothing(self) -> None:
        """Criterion 4: the wanted change made again through gz, as the chore's guide says."""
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
        """Criterion 5: two saves over the field, each committed, and another record's change."""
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
        """Criteria 5 and 7: repaired by hand and saved, or put back by gz itself."""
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
        """Criterion 5."""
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
        """Criterion 6: in the save's own second, their ledger not committed with them."""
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
        """Criterion 6: the field left its fingerprint when its record went."""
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
        """Criteria 4 and 6: its committer date moves past the save, its author date stays."""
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
        """Criterion 7: the save committed and not, and a value set, changed and set back."""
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
        """Criterion 8, on a file of each kind of verb."""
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
        """Criterion 8: gz changes one field of it, which adopts nothing."""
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
        """Criterion 8."""
        self.commit(authored=_at(datetime.now(UTC).isoformat(), -60))
        self.gz("catalog", "req", "--outcome", _OUT, "--slug", "late", "--statement", "S.",
                "--criterion", "s|o|e", "--kind", "BEHAVIOR")  # fmt: skip
        self.hand("reqs", lambda held: held.__delitem__(-1))
        self.assertEqual([c.how for c in self.changes()], ["removed"])
        self.assertEqual(self.named(), [])

    @covers(_TRACED)
    def test_a_third_value_beside_an_unfinished_save_is_traced(self) -> None:
        """Criterion 9: what the save found and what it intended both read as fingerprinted."""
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
        """Criterion 10: one initiated, and a draft known by its fingerprints alone."""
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
        """Criterion 11."""
        self.commit()
        self.statement("By hand.")
        self.commit("x\n\nTask: TASK-gz-git-sync")
        self.assertIn("package unknown (TASK-gz-git-sync), session s-1", self.traced()[0].message)

    @covers(_TRACED)
    def test_a_commit_landing_after_the_reading_changes_nothing_it_names(self) -> None:
        """Criteria 5 and 12: put back, then made again, between the reading and the trace."""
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
        """Criterion 7: no commit yet, and Git unreadable while the catalog was read."""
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
    def test_a_change_made_again_names_the_commit_that_made_it_again(self) -> None:
        """Criterion 12."""
        self.commit()
        old = self.statement("By hand.")
        self.commit()
        self.statement(old)
        self.commit()
        self.statement("By hand.")
        self.assertEqual(self.named(), [])
        self.assertEqual([self.commit(session="s-2")], self.named())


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
        self.assertIn("did not run: git could not run (x)", err.getvalue())
        self.assertEqual(err.getvalue().count("\n"), 1)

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
        self.assertIn("did not run: `git show` exited", err.getvalue())
        self.assertEqual(err.getvalue().count("\n"), 1)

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
