"""Outside changes to the catalog: noticed, and traced to their maker (REQ-0032, REQ-0033).

The ledger holds what `gz` last wrote to each of the six catalog files it writes. For outcomes
and requirements that is the last booked form (`gzkit.catalog_ledger.booked_forms`). For
capabilities, orders, work packages and return to service packages each save books
`catalog_file_saved`, a fingerprint per field, here. A field that reads otherwise was changed
outside `gz`. A save that finds one so leaves its old fingerprint standing, so no save hides
the change; it is cleared by putting the field back.

Families, externals and delivery events have no `gz` command and are left out (operator,
2026-12-29: "A"). The check compares content, never layout or the `_doc` header.
"""

import hashlib
import json
from typing import TYPE_CHECKING, Any, NamedTuple

from gzkit.catalog_ledger import booked_forms, catalog_writes, differing_fields
from gzkit.config import GzkitConfig
from gzkit.events import CatalogFileSavedEvent
from gzkit.ledger import Ledger
from gzkit.models.catalog import CATALOG_FILES
from gzkit.models.catalog_store import swap_in
from gzkit.registries import load_registry

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence
    from pathlib import Path

#: The files whose saves book fingerprints.
FINGERPRINTED = ("capabilities", "orders", "work_packages", "return_to_service")
#: The files whose records' forms the ledger books whole.
BOOKED = ("outcomes", "reqs")

type Entry = Mapping[str, Any]


class Mark(NamedTuple):
    """One field's fingerprint, and when it was booked."""

    digest: str
    ts: str


def catalog_path(kind: str) -> str:
    """Return a catalog file's path from the project root."""
    return f"data/{CATALOG_FILES[kind]}"


def _ledger(root: Path) -> Ledger:
    return Ledger(root / GzkitConfig.load(root / ".gzkit.json").paths.ledger)


def _name(entry: Entry) -> str:
    """Name a record by its id, or a capability by its code."""
    return str(entry.get("id") or entry.get("code") or "(no id)")


def _digest(value: object) -> str:
    text = json.dumps(value, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _digests(entry: Entry | None) -> dict[str, str]:
    return {field: _digest(value) for field, value in (entry or {}).items()}


def _entries(root: Path, kind: str) -> list[Entry]:
    """Read a catalog file's records as the file holds them."""
    held = load_registry(root, CATALOG_FILES[kind])[kind]
    return [entry if isinstance(entry, dict) else {} for entry in held]


def fingerprints(ledger: Ledger) -> dict[str, dict[str, dict[str, Mark]]]:
    """Replay the fingerprints in force.

    Returns:
        Each field's mark, by file path, record and field; a file never saved is absent.

    """
    files: dict[str, dict[str, dict[str, Mark]]] = {}
    for row in ledger.query(event_type="catalog_file_saved"):
        held = files.setdefault(row.id, {})
        for name, fields in row.extra["records"].items():
            marks = held.setdefault(name, {})
            for field, digest in fields.items():
                if digest is None:
                    marks.pop(field, None)
                else:
                    marks[field] = Mark(digest, str(row.ts))
    return files


def _to_book(
    before: Entry | None, after: Entry, marks: Mapping[str, Mark]
) -> dict[str, str | None]:
    """Read the fields a save wrote, less any it found changed outside gz."""
    old, new = _digests(before), _digests(after)
    return {
        field: new.get(field)
        for field in sorted({*old, *new})
        if old.get(field) != new.get(field)
        and old.get(field) == (marks[field].digest if field in marks else None)
    }


def write_store(
    root: Path, kind: str, records: Sequence[Entry], reading: Ledger
) -> CatalogFileSavedEvent:
    """Write one of the four files, keeping its `_doc`, and compose the save's fingerprints.

    Called under the ledger's lock, which books the returned row. The file's first row
    fingerprints every field it holds and is its starting point.

    Returns:
        The row to book.

    """
    path = catalog_path(kind)
    before = {_name(entry): entry for entry in _entries(root, kind)}
    marks = fingerprints(reading).get(path)
    doc = load_registry(root, CATALOG_FILES[kind])["_doc"]
    swap_in(root, kind, {"_doc": doc, kind: list(records)})
    after = {_name(entry): entry for entry in records}
    if marks is None:
        booked: dict[str, dict[str, str | None]] = {n: {**_digests(e)} for n, e in after.items()}
    else:
        wrote = {n: _to_book(before.get(n), e, marks.get(n, {})) for n, e in after.items()}
        booked = {name: fields for name, fields in wrote.items() if fields}
    return CatalogFileSavedEvent(event="catalog_file_saved", id=path, records=booked)


def save_store(root: Path, kind: str, records: Sequence[Entry]) -> None:
    """Write one of the four files and book its fingerprints, under the ledger's one lock."""
    _ledger(root).book_checked_act(lambda reading: [write_store(root, kind, records, reading)])


class OutsideChange(NamedTuple):
    """A record that does not read as gz last wrote it.

    ``how`` is `changed`, `added` or `removed`; ``fields`` are the fields that differ, empty
    for a whole record.
    """

    path: str
    record: str
    how: str
    fields: tuple[str, ...] = ()

    @property
    def message(self) -> str:
        """Say what was changed, and to restore it."""
        fields = f" ({', '.join(self.fields)})" if self.fields else ""
        return f"{self.path}: {self.record}{fields} was {self.how} outside gz; restore it."


class Reading(NamedTuple):
    """What the check read: the outside changes, and the files with no fingerprint yet."""

    changes: tuple[OutsideChange, ...]
    unmarked: tuple[str, ...]


def _twice(path: str, entries: Iterable[Entry]) -> list[OutsideChange]:
    names = [_name(entry) for entry in entries]
    return [
        OutsideChange(path, name, "added") for name in sorted(set(names)) if names.count(name) > 1
    ]


def _fingerprinted_changes(
    path: str, entries: list[Entry], marks: Mapping[str, Mapping[str, Mark]]
) -> list[OutsideChange]:
    found = _twice(path, entries)
    held = {_name(entry): entry for entry in entries}
    for name, entry in held.items():
        if len(marks.get(name, {})) == 0:
            found.append(OutsideChange(path, name, "added"))
            continue
        now, then = _digests(entry), {f: mark.digest for f, mark in marks[name].items()}
        fields = tuple(f for f in sorted({*now, *then}) if now.get(f) != then.get(f))
        if fields:
            found.append(OutsideChange(path, name, "changed", fields))
    gone = [name for name, fields in marks.items() if fields and name not in held]
    return [*found, *(OutsideChange(path, name, "removed") for name in gone)]


def _booked_changes(root: Path, ledger: Ledger) -> list[OutsideChange]:
    """Compare outcomes and requirements with their booked forms, less any save unfinished."""
    forms = booked_forms(ledger)
    unfinished = {name for name, acts in catalog_writes(ledger).items() if acts[-1].ended is None}
    found: list[OutsideChange] = []
    for kind in BOOKED:
        path, entries = catalog_path(kind), _entries(root, kind)
        found += _twice(path, entries)
        held = {_name(entry): entry for entry in entries}
        for name, entry in held.items():
            if name in unfinished:
                continue
            if name not in forms:
                found.append(OutsideChange(path, name, "added"))
            elif fields := differing_fields(entry, forms[name].record):
                found.append(OutsideChange(path, name, "changed", fields))
        prefix = "OUT-" if kind == "outcomes" else "REQ-"
        gone = [n for n in forms if n.startswith(prefix) and n not in {*held, *unfinished}]
        found += [OutsideChange(path, name, "removed") for name in gone]
    return found


def read_outside_changes(root: Path) -> Reading:
    """Compare the six files with what gz last wrote; reads alone, writes nothing.

    Returns:
        The outside changes, and the files no save has fingerprinted yet.

    """
    ledger = _ledger(root)
    files = fingerprints(ledger)
    found = _booked_changes(root, ledger)
    unmarked = []
    for kind in FINGERPRINTED:
        path = catalog_path(kind)
        if path in files:
            found += _fingerprinted_changes(path, _entries(root, kind), files[path])
        else:
            unmarked.append(path)
    return Reading(tuple(found), tuple(unmarked))
