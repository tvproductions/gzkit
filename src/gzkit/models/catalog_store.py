"""The catalog store's writer (RP-0011 Path 1, 2026-12-20; REQ-0035).

Every gz write of one of the six catalog files goes through :func:`save_file`. It books what
the save will change before the file is touched, each field's fingerprint as found and as it
will be, and that the save ended after it. The outside-change check reads the files against
those rows alone. A save sets a field's fingerprint only where it found the field as
fingerprinted, so no save hides or blesses a change made outside gz.

Every writer of `data/catalog/outcomes.json` and `data/catalog/reqs.json` changes only the
records it names: it reads the file as it stands, inserts a record whose id the file does not
hold or sets one field on one record, stages the result beside the file and swaps it in. The
records it does not name are carried through as the file holds them, so an unrelated edit is
never lost and nothing is restored from git (operator, 2026-12-20: recover "without losing
unrelated edits, duplicating records, or booking an event twice").

A record already held in the form being written is kept, which makes a write safe to repeat;
one held in another form is refused, and nothing is written. The verbs call these inside the
ledger's one write lock (`Ledger.book_checked_act`), whose instance they pass, so no two
writers interleave.
"""

import hashlib
import json
import os
from typing import TYPE_CHECKING, Any, NamedTuple

from gzkit.config import GzkitConfig
from gzkit.durability import commit_directory_entry
from gzkit.events import CatalogFileSavedEvent, CatalogFileSavingEvent
from gzkit.ledger import Ledger
from gzkit.models.catalog import CATALOG_FILES, load_catalog
from gzkit.registries import RegistryError, load_registry, registry_path

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path

    from gzkit.ledger import LedgerEvent


class RecordConflictError(ValueError):
    """A record the store holds in another form than the one being written; nothing written."""

    def __init__(self, kind: str, ids: Sequence[str]) -> None:
        """Hold the kind and the ids held otherwise."""
        self.kind = kind
        self.ids = tuple(ids)
        super().__init__(
            f"data/{CATALOG_FILES[kind]} holds {', '.join(self.ids)} in another form than the "
            "one being written."
        )


type Entry = Mapping[str, Any]
type Digest = str | None


class Fingerprint(NamedTuple):
    """What a field reads as when gz last left it, and the last clean save.

    ``values`` hold one fingerprint, or the two an unfinished save may have left; None is a
    field that is not there. ``clean`` is the ``ts`` of the newest save that set the
    fingerprint, or that finished and put the field back to it. ``seen`` are the values the
    saves up to that one found or left.
    """

    values: frozenset[Digest]
    clean: str
    seen: frozenset[Digest]


#: A field or record no save has fingerprinted should not be there.
UNKNOWN = frozenset[Digest]({None})


class SavedFile(NamedTuple):
    """What gz's saves say of one file: its fingerprints, and the newest save if unfinished."""

    records: dict[str, dict[str, Fingerprint]]
    unfinished: LedgerEvent | None

    def knows(self, name: str) -> bool:
        """Say whether gz ever wrote the record or found it at the file's first save."""
        return any(mark.values != UNKNOWN for mark in self.records.get(name, {}).values())


def catalog_path(kind: str) -> str:
    """Return a catalog file's path from the project root."""
    return f"data/{CATALOG_FILES[kind]}"


def project_ledger(root: Path) -> Ledger:
    """Open the project's ledger, at the path its config names."""
    return Ledger(root / GzkitConfig.load(root / ".gzkit.json").paths.ledger)


def record_name(entry: Entry) -> str:
    """Name a record by its id, or a capability by its code."""
    return str(entry.get("id") or entry.get("code") or "(no id)")


def field_digests(entry: Entry | None) -> dict[str, str]:
    """Fingerprint each field a record holds by its content; no record holds none."""
    return {
        field: hashlib.sha256(
            json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")
        ).hexdigest()[:16]
        for field, value in (entry or {}).items()
    }


def catalog_entries(root: Path, kind: str) -> list[Entry]:
    """Read a catalog file's records as the file holds them."""
    held = load_registry(root, CATALOG_FILES[kind])[kind]
    return [entry if isinstance(entry, dict) else {} for entry in held]


class _Replay:
    """One file's saves, read in order."""

    def __init__(self) -> None:
        """Start with no save read."""
        self.records: dict[str, dict[str, Fingerprint]] = {}
        self.unfinished: LedgerEvent | None = None
        self._seen: dict[tuple[str, str], set[Digest]] = {}
        self._first = True

    def read(self, row: LedgerEvent, *, finished: bool) -> None:
        """Read one save; a row booked before REQ-0035 says only what it left."""
        for name, fields in row.extra["records"].items():
            for field, digests in fields.items():
                found, left = digests if isinstance(digests, (list, tuple)) else (digests, digests)
                whole = self._first or not isinstance(digests, (list, tuple))
                self._field(row, name, field, (found, left), whole=whole, finished=finished)
        self.unfinished = None if finished else row
        self._first = False

    def _field(
        self,
        row: LedgerEvent,
        name: str,
        field: str,
        digests: tuple[Digest, Digest],
        *,
        whole: bool,
        finished: bool,
    ) -> None:
        found, left = digests
        marks = self.records.setdefault(name, {})
        values = marks[field].values if field in marks else UNKNOWN
        seen = self._seen.setdefault((name, field), set())
        seen.update(digests)
        if whole or found in values:
            after = frozenset({left} if finished else {found, left})
        elif finished and left in values:
            after = frozenset({left})
        else:
            return
        marks[field] = Fingerprint(after, str(row.ts), frozenset(seen))


def saved_files(ledger: Ledger) -> dict[str, SavedFile]:
    """Replay every save of the six files.

    Returns:
        Each file's fingerprints by path; a file no save has written is absent.

    """
    rows = [
        row
        for row in ledger.query(stream="evidence")
        if row.event in {"catalog_file_saving", "catalog_file_saved"}
    ]
    ended = {row.extra.get("saving") for row in rows if row.event == "catalog_file_saved"}
    files: dict[str, _Replay] = {}
    for row in rows:
        if row.event == "catalog_file_saving":
            files.setdefault(row.id, _Replay()).read(row, finished=row.ts in ended)
        elif row.extra.get("saving") is None:
            files.setdefault(row.id, _Replay()).read(row, finished=True)
    return {path: SavedFile(held.records, held.unfinished) for path, held in files.items()}


def _changed(
    saved: SavedFile | None, before: Mapping[str, Entry], after: Mapping[str, Entry]
) -> dict[str, dict[str, tuple[Digest, Digest]]]:
    """Read the fields a save changes, with those an unfinished save left to be settled.

    A file's first save names every field, so its starting point is on the ledger.

    Returns:
        Each field's fingerprint as found and as it will be, by record.

    """
    open_records = saved.unfinished.extra["records"] if saved and saved.unfinished else {}
    changed: dict[str, dict[str, tuple[Digest, Digest]]] = {}
    for name in dict.fromkeys([*before, *after, *open_records]):
        old, new = field_digests(before.get(name)), field_digests(after.get(name))
        owed = open_records.get(name, {})
        fields = {
            field: (old.get(field), new.get(field))
            for field in sorted({*old, *new, *owed})
            if saved is None or field in owed or old.get(field) != new.get(field)
        }
        if fields:
            changed[name] = fields
    return changed


def save_file(root: Path, kind: str, records: Sequence[Entry], ledger: Ledger) -> None:
    """Write one catalog file, keeping its `_doc`, between the save's two rows (REQ-0035).

    Called inside an act *ledger* is booking, under its one lock. A save that changes no field
    books none. One that failed before and is tried again unchanged is the same save, announced
    once; a file that reads as wanted already is not written again.
    """
    path = catalog_path(kind)
    saved = saved_files(ledger).get(path)
    found = catalog_entries(root, kind)
    before = {record_name(entry): entry for entry in found}
    changed = _changed(saved, before, {record_name(entry): entry for entry in records})
    saving = _announced(saved, changed)
    if changed and saving is None:
        row = CatalogFileSavingEvent(event="catalog_file_saving", id=path, records=changed)
        saving = ledger.append_held(row)
    if list(records) != found:
        _swap_in(root, kind, {**load_registry(root, CATALOG_FILES[kind]), kind: list(records)})
    if saving is not None:
        ended = CatalogFileSavedEvent(event="catalog_file_saved", id=path, saving=saving)
        ledger.append_held(ended)


def _announced(
    saved: SavedFile | None, changed: Mapping[str, Mapping[str, tuple[Digest, Digest]]]
) -> str | None:
    """Return the ``ts`` of the unfinished save that announced exactly these changes."""
    if saved is None or saved.unfinished is None:
        return None
    held = {
        name: {field: tuple(digests) for field, digests in fields.items()}
        for name, fields in saved.unfinished.extra["records"].items()
    }
    return str(saved.unfinished.ts) if held == changed else None


def settle_saves(root: Path, ledger: Ledger) -> None:
    """End each unfinished save of the outcome and requirement files as the file now stands.

    Called by a resume, inside its act, once what the store lacked is written.
    """
    for kind in ("outcomes", "reqs"):
        saved = saved_files(ledger).get(catalog_path(kind))
        if saved is not None and saved.unfinished is not None:
            save_file(root, kind, catalog_entries(root, kind), ledger)


def save_store(
    root: Path, kind: str, records: Sequence[Entry], ledger: Ledger | None = None
) -> None:
    """Write a whole file from its models' records, each field the command left alone as found.

    ``ledger`` is given by a caller whose act holds the lock already; without it the save is an
    act of its own.
    """
    if ledger is None:
        opened = project_ledger(root)
        opened.book_checked_act(
            lambda _reading: [], then=lambda _booked: save_store(root, kind, records, opened)
        )
        return
    saved = saved_files(ledger).get(catalog_path(kind))
    found = {record_name(entry): entry for entry in catalog_entries(root, kind)}
    read = {
        record_name(entry): entry
        for entry in (
            record.model_dump(mode="json") for record in getattr(load_catalog(root), kind)
        )
    }
    kept = [
        _keep_as_found(found.get(record_name(entry)), read.get(record_name(entry)), entry, saved)
        for entry in records
    ]
    save_file(root, kind, kept, ledger)


def _keep_as_found(
    found: Entry | None, read: Entry | None, entry: Entry, saved: SavedFile | None
) -> Entry:
    """Keep a field changed outside gz as the file holds it, where the command did not set it.

    A model reads a hand-written "false" as false, so writing the record whole would convert
    the field unsaid. ``read`` is the record as its model reads it before the command.

    Returns:
        The record to write.

    """
    if found is None or saved is None:
        return entry
    raw, before, after = field_digests(found), field_digests(read), field_digests(entry)
    marks = saved.records.get(record_name(entry), {})
    kept = {
        field
        for field in after
        if before.get(field) == after[field] != raw.get(field)
        and raw.get(field) not in (marks[field].values if field in marks else UNKNOWN)
    }
    whole = {field: found.get(field) if field in kept else value for field, value in entry.items()}
    return {field: value for field, value in whole.items() if field not in kept or field in found}


def _swap_in(project_root: Path, kind: str, payload: dict[str, Any]) -> None:
    """Stage the file beside itself, force it to disk, swap it in and commit the entry.

    Synced before the rename, so a power loss never leaves the store empty in place of the
    records the writer did not touch (the Path 1 review, 2026-12-21).
    """
    path = registry_path(project_root, CATALOG_FILES[kind])
    staging = path.with_name(f"{path.name}.tmp")
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    with staging.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
        handle.flush()
        os.fsync(handle.fileno())
    staging.replace(path)
    commit_directory_entry(path.parent)


def stored_entries(project_root: Path) -> list[dict[str, Any]]:
    """Read each outcome and requirement as its file holds it, before any model reads it.

    A file that cannot be read as records, and an entry that is no record with an id, are left
    to the schemas and to the catalog's reader, which refuse them.

    Returns:
        The entries, each file's in its order; an id held twice is there twice.

    """
    entries: list[object] = []
    for kind in ("outcomes", "reqs"):
        try:
            payload = load_registry(project_root, CATALOG_FILES[kind])
        except RegistryError:
            continue
        held = payload.get(kind) if isinstance(payload, dict) else None
        entries += held if isinstance(held, list) else []
    return [e for e in entries if isinstance(e, dict) and isinstance(e.get("id"), str)]


def write_records(
    project_root: Path, kind: str, records: Sequence[Entry], ledger: Ledger
) -> tuple[str, ...]:
    """Insert each record the file does not hold, keeping every other record as it stands.

    Returns:
        The ids inserted; a record already held in the same form is kept and not counted.

    Raises:
        RecordConflictError: A record's id is held in another form; nothing is written.

    """
    payload = dict(load_registry(project_root, CATALOG_FILES[kind]))
    held = list(payload.get(kind) or [])
    by_id = {str(entry.get("id")): entry for entry in held}
    conflicts = [
        str(r["id"]) for r in records if str(r["id"]) in by_id and by_id[str(r["id"])] != r
    ]
    if conflicts:
        raise RecordConflictError(kind, conflicts)
    inserted = [dict(r) for r in records if str(r["id"]) not in by_id]
    if inserted:
        save_file(project_root, kind, [*held, *inserted], ledger)
    return tuple(str(r["id"]) for r in inserted)


def set_record_field(
    project_root: Path, kind: str, record_id: str, field: str, value: object, *, ledger: Ledger
) -> bool:
    """Set one field on one record, keeping every other record and field as it stands.

    Returns:
        True when the field changed; False when it already held the value.

    """
    return set_record_fields(project_root, kind, record_id, {field: value}, ledger=ledger)


def set_record_fields(
    project_root: Path,
    kind: str,
    record_id: str,
    fields: Mapping[str, object],
    *,
    ledger: Ledger,
) -> bool:
    """Set fields on one record in one write, keeping every other record and field.

    Returns:
        True when a field changed; False when each already held its value.

    Raises:
        KeyError: The file holds no record with the id; nothing is written.

    """
    payload = dict(load_registry(project_root, CATALOG_FILES[kind]))
    held = list(payload.get(kind) or [])
    index = next((i for i, entry in enumerate(held) if entry.get("id") == record_id), None)
    if index is None:
        msg = f"data/{CATALOG_FILES[kind]} holds no record {record_id}."
        raise KeyError(msg)
    changed = {**held[index], **fields}
    if changed == held[index]:
        return False
    held[index] = changed
    save_file(project_root, kind, held, ledger)
    return True
