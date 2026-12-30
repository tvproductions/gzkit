"""Outside changes to the catalog: noticed, traced and reported (REQ-0032 to REQ-0034)."""

import contextlib
import importlib.util
import io
import json
import os
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any
from unittest.mock import patch

from gzkit.commands.patch_release import patch_release_cmd
from gzkit.governance.trust_audits.catalog import (
    Maker,
    OutsideChange,
    Traced,
    read_outside_changes,
    report_outside_changes,
    trace,
)
from gzkit.hooks.commit_ledger import main as after_commit
from gzkit.traceability import covers
from tests.adr.test_patch_release import _build_mock_git_cmd, _build_mock_run_exec
from tests.commands.test_catalog_admit import _CATALOG, _LEDGER, _rows
from tests.commands.test_catalog_edit import _FIRST, _OUT, _PACKAGE, _WHO, _EditCase
from tests.commands.test_wp_order_acceptance import _OrderAcceptance
from tests.test_order_ledger_landed import _git

if TYPE_CHECKING:
    from collections.abc import Callable

_NOTICED = "REQ-0032-outside-change-noticed"
_TRACED = "REQ-0033-outside-change-traced"
_RUNS = "REQ-0034-outside-change-check-runs"
_CHORES = Path(__file__).resolve().parents[2] / ".gzkit" / "chores"
_REPORT = "gzkit.governance.trust_audits.catalog.read_outside_changes"
_SAVED = "catalog_file_saved"


def _path(kind: str) -> str:
    return f"data/catalog/{kind}.json"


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


class NoticedTests(FingerprintCase):
    @covers(_NOTICED)
    def test_each_of_the_four_files_books_the_fields_its_save_wrote(self) -> None:
        """Criterion 1."""
        self.repair()
        saves = {
            "capabilities": (self.capability, "one", "two", "RQW3"),
            "orders": (self.order, "one", "two", "RO-0002-two"),
            "return_to_service": (self.rts, "one", "two", "RTS-0002-two"),
        }
        for kind, (save, one, two, record) in saves.items():
            with self.subTest(kind):
                save(one)
                held = json.loads((_CATALOG / f"{kind}.json").read_text(encoding="utf-8"))[kind]
                (first,) = [r for r in _rows(_SAVED) if r["id"] == _path(kind)]
                names = {str(e.get("id") or e["code"]): set(e) for e in held}
                self.assertEqual({n: set(f) for n, f in first["records"].items()}, names)
                save(two)
                second = [r for r in _rows(_SAVED) if r["id"] == _path(kind)][1]
                self.assertEqual(list(second["records"]), [record])
        # a package's second save names the one field it wrote
        self.evidence("a")
        self.evidence("b")
        last = [r for r in _rows(_SAVED) if r["id"] == _path("work_packages")][-1]
        self.assertEqual({n: list(f) for n, f in last["records"].items()}, {_PACKAGE: ["oqe"]})
        self.assertEqual(self.changes(), [])

    @covers(_NOTICED)
    def test_layout_and_header_are_not_a_change(self) -> None:
        """Criterion 2."""
        self.repair()
        self.evidence("a")
        for kind in ("work_packages", "reqs", "outcomes"):
            path = _CATALOG / f"{kind}.json"
            payload = json.loads(path.read_text(encoding="utf-8")) | {"_doc": "Another."}
            path.write_text(json.dumps(payload, indent=7), encoding="utf-8")
        self.assertEqual(self.changes(), [])

    @covers(_NOTICED)
    def test_a_hand_change_is_named_until_it_is_put_back(self) -> None:
        """Criteria 3 and 4, on a file of each kind."""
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

    @covers(_NOTICED)
    def test_a_record_added_or_removed_by_hand_is_named(self) -> None:
        """Criteria 3 and 4."""
        self.repair()
        self.evidence("a")
        for kind, record in (("work_packages", _PACKAGE), ("reqs", _FIRST)):
            with self.subTest(kind):
                taken: list[dict[str, Any]] = []
                self.hand(kind, lambda held, taken=taken: taken.append(held.pop(0)))
                self.assertEqual(self.changes(), [OutsideChange(_path(kind), record, "removed")])
                self.hand(kind, lambda held, taken=taken: held.insert(0, taken[0]))
                new = taken[0]["id"].split("-")[0] + "-0099-byhand"
                self.hand(
                    kind, lambda held, taken=taken, new=new: held.append({**taken[0], "id": new})
                )
                self.assertEqual(self.changes(), [OutsideChange(_path(kind), new, "added")])
                # the same id twice is an added record too
                self.hand(kind, lambda held, taken=taken: held.__setitem__(-1, dict(taken[0])))
                self.assertEqual(self.changes(), [OutsideChange(_path(kind), record, "added")])
                self.hand(kind, lambda held: held.__delitem__(-1))
                self.assertEqual(self.changes(), [])

    @covers(_NOTICED)
    def test_later_saves_do_not_hide_a_hand_change(self) -> None:
        """Criterion 5: another field, and another record, each saved twice."""
        self.repair()
        self.evidence("a")
        self.capability("one")
        self.set("work_packages", "procedure", "By hand.")
        self.set("capabilities", "name", "By hand.")
        for item in ("b", "c"):
            self.evidence(item)
            self.capability(item)
        found = {(c.path, c.how, c.fields) for c in self.changes()}
        want = {("work_packages", "procedure"), ("capabilities", "name")}
        self.assertEqual(found, {(_path(kind), "changed", (field,)) for kind, field in want})

    @covers(_NOTICED)
    def test_a_save_over_the_changed_field_leaves_it_reported(self) -> None:
        """Criterion 6."""
        self.repair()
        self.evidence("a")
        self.set("work_packages", "oqe", ["a", "by hand"])
        self.evidence("b")
        self.evidence("c")
        want = OutsideChange(_path("work_packages"), _PACKAGE, "changed", ("oqe",))
        self.assertEqual(self.changes(), [want])
        self.set("work_packages", "oqe", ["a"])
        self.assertEqual(self.changes(), [])
        # and the verb run again is fingerprinted as any save is
        self.evidence("b")
        self.assertEqual(self.changes(), [])

    @covers(_NOTICED)
    def test_an_unfinished_save_comes_first_whatever_the_file_holds(self) -> None:
        """Criterion 7 and departure DFS-2: no field is named until the save is finished."""
        self.edit(_OUT, "owner", "crew")
        self.failed_edit(_FIRST, "statement", "Clearer.")

        def untouched(_held: list[dict[str, Any]]) -> None:
            """Leave the record as it stood before the save."""

        for change in (
            untouched,
            lambda held: held[0].update(statement="Clearer."),
            lambda held: held[0].update(revision=99),
            lambda held: held.append(dict(held[0])),
            lambda held: held.__delitem__(0),
        ):
            kept = (_CATALOG / "reqs.json").read_bytes()
            self.hand("reqs", change)
            reading = read_outside_changes(Path.cwd())
            self.assertEqual((reading.changes, reading.unfinished), ((), (_FIRST,)))
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                report_outside_changes(Path.cwd())
            self.assertIn(f"{_FIRST}: its last gz save never recorded its finish", err.getvalue())
            (_CATALOG / "reqs.json").write_bytes(kept)
        # another record beside it is still read
        self.set("reqs", "statement", "By hand.", index=1)
        self.assertEqual([c.record for c in self.changes()], ["REQ-0002-second"])
        self.set("reqs", "statement", "The second obligation holds.", index=1)
        self.gz("catalog", "edit", _FIRST, "--resume")
        self.assertEqual(read_outside_changes(Path.cwd()).unfinished, ())
        self.assertEqual(self.changes(), [])

    @covers(_NOTICED)
    def test_a_save_that_would_normalize_a_hand_change_leaves_it(self) -> None:
        """Criterion 5: the model reads "false" as false."""
        self.capability("one")
        self.set("capabilities", "retired", "false")
        want = self.changes()
        self.assertEqual([c.fields for c in want], [("retired",)])
        self.capability("two")
        self.assertEqual(self.changes(), want)
        self.set("capabilities", "retired", value=False)
        self.assertEqual(self.changes(), [])

    @covers(_NOTICED)
    def test_older_content_put_back_and_the_command_run_again_clears_the_change(self) -> None:
        """Criterion 6 and the chore's restore step, the save itself never committed."""
        self.repair()
        self.evidence("a")
        self.evidence("b")
        self.set("work_packages", "oqe", ["by hand"])
        self.set("work_packages", "oqe", ["a"])
        self.assertEqual([c.fields for c in self.changes()], [("oqe",)])
        self.evidence("b")
        (held,) = json.loads((_CATALOG / "work_packages.json").read_text(encoding="utf-8"))[
            "work_packages"
        ]
        self.assertEqual(held["oqe"], ["a", "b"])
        self.assertEqual(self.changes(), [])

    @covers(_NOTICED)
    def test_a_file_never_saved_is_said_to_have_no_fingerprint(self) -> None:
        """Criterion 8."""
        self.set("capabilities", "name", "By hand.")
        reading = read_outside_changes(Path.cwd())
        self.assertEqual(reading.changes, ())
        self.assertIn(_path("capabilities"), reading.unmarked)
        self.capability("one")
        self.assertNotIn(_path("capabilities"), read_outside_changes(Path.cwd()).unmarked)

    def test_the_editors_are_named(self) -> None:
        """The fixture's own edit is gz's, so it is no outside change."""
        self.gz("catalog", "edit", _FIRST, "--field", "statement", "--value", "Clearer.", *_WHO)
        self.assertEqual(self.changes(), [])


class TracedTests(FingerprintCase):
    """The first commit is dated now, as the bookings are, and each later one 10 seconds on."""

    commits = 0

    def commit(
        self, message: str = "a change", session: str | None = "s-1", date: str | None = None
    ) -> str:
        """Commit everything and run the step gzkit runs after a commit.

        Returns:
            The commit's id.

        """
        later = datetime.now(UTC) + timedelta(seconds=10 * self.commits)
        date = date or later.isoformat()
        self.commits += 1
        _git(Path.cwd(), "add", "-A", date=date)
        _git(Path.cwd(), "commit", "-q", "--allow-empty", "-m", message, date=date)
        self.after(session)
        return _git(Path.cwd(), "rev-parse", "HEAD")

    def after(self, session: str | None) -> None:
        named = {"CLAUDE_CODE_SESSION_ID": session or "", "CLAUDE_SESSION_ID": ""}
        with patch.dict(os.environ, named):
            self.assertEqual(after_commit([]), 0)

    def booked(self) -> list[tuple[str, str, str | None]]:
        rows = [r for r in _rows("artifact_edited") if r["path"].startswith("data/catalog/")]
        return [(r["path"], r["commit"], r.get("session")) for r in rows]

    def traced(self) -> list[Traced]:
        return trace(Path.cwd(), self.changes())

    def maker(self) -> Maker | None:
        (found,) = self.traced()
        self.assertFalse(found.in_doubt)
        self.assertLessEqual(len(found.makers), 1)
        return found.makers[0] if len(found.makers) > 0 else None

    @covers(_TRACED)
    def test_a_commit_to_the_catalog_books_its_session_once(self) -> None:
        """Criteria 1 and 2."""
        self.commit()
        before = len(self.booked())
        # a tool's own row names no commit, and does not stand in for this one
        self.gz("catalog", "edit", _FIRST, "--field", "statement", "--value", "Clearer.", *_WHO)
        with _LEDGER.open("a", encoding="utf-8") as ledger:
            row = {"schema": "gzkit.ledger.v1", "event": "artifact_edited", "id": _path("reqs")}
            at = datetime.now(UTC).isoformat()
            tool = {**row, "path": _path("reqs"), "ts": at, "commit": None, "session": "s-0"}
            ledger.write(json.dumps({k: v for k, v in tool.items() if v is not None}) + "\n")
        sha = self.commit("feat: x\n\nTask: TASK-x", session="s-9")
        booked = [r for r in _rows("artifact_edited") if r.get("commit") == sha]
        self.assertEqual([(r["path"], r["session"]) for r in booked], [(_path("reqs"), "s-9")])
        message = _git(Path.cwd(), "log", "-1", "--format=%B")
        self.assertEqual(message, "feat: x\n\nTask: TASK-x")
        rows = _LEDGER.read_bytes()
        self.after("s-9")
        self.assertEqual(_LEDGER.read_bytes(), rows)
        Path("other.txt").write_text("x", encoding="utf-8")
        self.commit(session="s-9")
        self.assertEqual(_LEDGER.read_bytes(), rows)
        self.assertGreater(before, 0)

    @covers(_TRACED)
    def test_a_step_that_fails_or_has_no_session_leaves_the_commit(self) -> None:
        """Criterion 3."""
        self.commit()
        self.set("reqs", "statement", "By hand.")
        sha = self.commit(session=None)
        self.assertEqual(self.maker(), Maker(sha, None, None, None))
        self.set("reqs", "statement", "By hand again.", index=1)
        with patch("gzkit.hooks.commit_ledger.artifact_edited_event", side_effect=OSError("no")):
            later = self.commit(session="s-2")
        makers = {t.change.record: t.makers[0] for t in self.traced()}
        self.assertEqual(makers["REQ-0002-second"], Maker(later, None, None, None))
        self.assertIn("package unknown, session unknown", self.traced()[0].message)

    @covers(_TRACED)
    def test_the_commit_that_made_the_change_is_named_past_later_ones(self) -> None:
        """Criterion 4: another record's commit, then a gz save over the same field."""
        self.repair()
        self.evidence("a")
        self.commit()
        self.set("work_packages", "oqe", ["a", "by hand"])
        self.set("reqs", "statement", "By hand.")
        made = self.commit("x\n\nTask: TASK-rp-0001-stamp-again-#1301", session="s-hand")
        self.evidence("b")
        self.commit("y\n\nTask: TASK-rp-0009-other", session="s-gz")
        self.set("reqs", "statement", "Another by hand.", index=1)
        self.commit("z", session="s-other")
        want = Maker(made, "TASK-rp-0001-stamp-again-#1301", _PACKAGE, "s-hand")
        makers = {t.change.record: t.makers[0] for t in self.traced()}
        self.assertEqual([makers[_PACKAGE], makers[_FIRST]], [want, want])
        message = self.traced()[-1].message
        self.assertIn(f"commit {made[:12]}, package RP-0001-stamp, session s-hand", message)

    @covers(_TRACED)
    def test_fields_changed_in_two_commits_are_traced_apart(self) -> None:
        """Criterion 4."""
        self.repair()
        self.evidence("a")
        self.commit()
        made = {}
        for field in ("procedure", "initial_conditions"):
            self.set("work_packages", field, "By hand.")
            made[field] = self.commit()
        found = {t.change.fields[0]: t.makers[0].commit for t in self.traced()}
        self.assertEqual(found, made)

    @covers(_TRACED)
    def test_a_record_added_or_removed_is_traced(self) -> None:
        """Criterion 4, on a whole record of each kind of file."""
        self.repair()
        self.evidence("a")
        self.commit()
        for kind, record in (("work_packages", _PACKAGE), ("reqs", "REQ-0004-stamp")):
            with self.subTest(kind):
                taken: list[dict[str, Any]] = []
                self.hand(kind, lambda held, taken=taken: taken.append(held.pop()))
                gone = self.commit()
                (found,) = self.traced()
                self.assertEqual((found.change.record, found.change.how), (record, "removed"))
                self.assertEqual([maker.commit for maker in found.makers], [gone])
                self.hand(kind, lambda held, taken=taken: held.append(taken[0]))
                self.commit()
                self.hand(kind, lambda held, taken=taken: held.append(taken[0]))
                twice = self.commit()
                self.assertEqual(self.maker(), Maker(twice, None, None, "s-1"))
                self.hand(kind, lambda held: held.__delitem__(-1))
                self.commit()
                self.assertEqual(self.changes(), [])

    @covers(_TRACED)
    def test_a_trailer_naming_no_package_is_shown_as_unknown(self) -> None:
        """Criterion 5."""
        self.commit()
        self.set("reqs", "statement", "By hand.")
        self.commit("x\n\nTask: TASK-gz-git-sync")
        self.assertIn("package unknown (TASK-gz-git-sync), session s-1", self.traced()[0].message)

    @covers(_TRACED)
    def test_an_uncommitted_change_names_no_commit(self) -> None:
        """Criterion 6: committed before the change, and with gz's own save uncommitted too."""
        self.commit()
        self.set("reqs", "statement", "By hand.")
        self.assertIsNone(self.maker())
        self.assertIn("It is not committed yet.", self.traced()[0].message)
        self.repair()
        self.evidence("a")
        self.set("work_packages", "procedure", "By hand.")
        self.assertEqual([(t.makers, t.in_doubt) for t in self.traced()], [((), False)] * 2)

    @covers(_TRACED)
    def test_two_changes_in_the_bookings_own_second_name_the_first(self) -> None:
        """Criterion 4: Git's whole second cannot order them; the booked commits can."""
        self.edit(_FIRST, "statement", "Clearer.")
        booked = _rows("catalog_edited")[-1]["ts"]
        self.commit(date=booked)
        self.set("reqs", "statement", "By hand.")
        first = self.commit(session="s-2", date=booked)
        self.set("reqs", "statement", "By hand again.")
        self.commit(session="s-3", date=booked)
        self.assertEqual(self.maker(), Maker(first, None, None, "s-2"))

    @covers(_TRACED)
    def test_a_commit_unbooked_in_the_bookings_own_second_is_still_named(self) -> None:
        """Criteria 3 and 4: an older commit that reads as booked settles the doubt."""
        self.edit(_FIRST, "statement", "Clearer.")
        booked = _rows("catalog_edited")[-1]["ts"]
        self.commit(date=booked)
        self.set("reqs", "statement", "By hand.")
        with patch("gzkit.hooks.commit_ledger.artifact_edited_event", side_effect=OSError("no")):
            first = self.commit(session="s-2", date=booked)
        self.set("reqs", "statement", "By hand again.")
        self.commit(session="s-3", date=booked)
        self.assertEqual(self.maker(), Maker(first, None, None, None))

    @covers(_TRACED)
    def test_commits_whose_order_is_unknown_are_each_listed(self) -> None:
        """Criterion 4 and departure DFS-3: the saved form was never committed."""
        self.commit()
        self.edit(_FIRST, "statement", "Clearer.")
        booked = _rows("catalog_edited")[-1]["ts"]
        self.set("reqs", "statement", "By hand.")
        with patch("gzkit.hooks.commit_ledger.artifact_edited_event", side_effect=OSError("no")):
            first = self.commit(session="s-2", date=booked)
        (alone,) = self.traced()
        self.assertEqual(alone.makers[0].commit, first)
        self.assertTrue(alone.in_doubt and alone.uncommitted)
        self.assertIn("or it is not committed yet", alone.message)
        self.set("reqs", "statement", "By hand again.")
        second = self.commit(session="s-3", date=booked)
        (found,) = self.traced()
        self.assertEqual([m.commit for m in found.makers][:2], [second, first])
        self.assertEqual((found.in_doubt, found.uncommitted), (True, False))
        self.assertIn("order against gz's last save unknown", found.message)
        self.assertIn(f"commit {first[:12]}, package unknown, session unknown", found.message)

    @covers(_TRACED)
    def test_a_draft_package_removed_by_hand_is_named_from_its_trailer(self) -> None:
        """Criterion 4: it has no row but its save's fingerprints."""
        draft = {"id": "RP-0016-draft", "issues": [1302]}
        self.repair()
        self.hand("work_packages", lambda held: held.append({**held[0], **draft}))
        self.evidence("a")
        self.commit()
        self.hand("work_packages", lambda held: held.__delitem__(-1))
        self.commit("x\n\nTask: TASK-rp-0016-draft-cleanup")
        maker = self.maker()
        self.assertEqual(maker and maker.package, "RP-0016-draft")

    @covers(_TRACED)
    def test_a_package_removed_by_hand_is_named_from_its_trailer(self) -> None:
        """Criterion 4."""
        self.repair()
        self.evidence("a")
        self.commit()
        self.hand("work_packages", lambda held: held.clear())
        gone = self.commit("x\n\nTask: TASK-rp-0001-stamp-#1301")
        self.assertEqual(self.maker(), Maker(gone, "TASK-rp-0001-stamp-#1301", _PACKAGE, "s-1"))

    @covers(_TRACED)
    def test_a_change_made_again_names_the_commit_that_made_it_again(self) -> None:
        """Criterion 7."""
        self.commit()
        old = self.set("reqs", "statement", "By hand.")
        self.commit()
        self.set("reqs", "statement", old)
        self.commit()
        self.set("reqs", "statement", "By hand.")
        again = self.commit(session="s-2")
        self.assertEqual(self.maker(), Maker(again, None, None, "s-2"))

    @covers(_TRACED)
    def test_a_save_and_a_hand_change_committed_together_name_that_commit(self) -> None:
        """Criterion 4: no commit ever held the booked form."""
        self.commit()
        self.edit(_FIRST, "statement", "Clearer.")
        self.set("reqs", "statement", "By hand.")
        both = self.commit(session="s-2")
        self.assertEqual(self.maker(), Maker(both, None, None, "s-2"))


def _hand_order(field: str) -> None:
    """Change the newest order's field as an editor would."""
    path = _CATALOG / "orders.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["orders"][-1][field] = "By hand."
    path.write_text(json.dumps(payload), encoding="utf-8")


class ReportTests(FingerprintCase):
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
                before = {p: p.read_bytes() for p in (*_CATALOG.iterdir(), _LEDGER)}
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(module.main(), code)
                self.assertIn(said, out.getvalue())
                self.assertEqual({p: p.read_bytes() for p in before}, before)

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
