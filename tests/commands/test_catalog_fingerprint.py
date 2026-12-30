"""Outside changes to the catalog: noticed, traced and reported (REQ-0032 to REQ-0034)."""

import json
from pathlib import Path
from typing import TYPE_CHECKING, Any

from gzkit.catalog_fingerprint import OutsideChange, read_outside_changes
from gzkit.traceability import covers
from tests.commands.test_catalog_admit import _CATALOG, _rows
from tests.commands.test_catalog_edit import _FIRST, _OUT, _PACKAGE, _WHO, _EditCase

if TYPE_CHECKING:
    from collections.abc import Callable

_NOTICED = "REQ-0032-outside-change-noticed"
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
    def test_an_unfinished_save_is_no_outside_change(self) -> None:
        """Criterion 7: an edit whose write failed, and an admission whose write failed."""
        # an earlier finished save, so an owed finish is told from an old act
        self.edit(_OUT, "owner", "crew")
        self.failed_edit(_FIRST, "statement", "Clearer.")
        self.assertEqual(self.changes(), [])
        self.gz("catalog", "edit", _FIRST, "--resume")
        blocker = _CATALOG / "reqs.json.tmp"
        blocker.mkdir()
        named = ("--slug", "late", "--statement", "It holds.", "--criterion", "s|o|e")
        self.gz("catalog", "req", "--outcome", _OUT, *named, "--kind", "BEHAVIOR", code=3)
        blocker.rmdir()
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
