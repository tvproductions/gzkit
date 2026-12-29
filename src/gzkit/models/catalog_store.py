"""The catalog store's record-level writer (RP-0011 Path 1, 2026-12-20).

Every writer of `data/catalog/outcomes.json` and `data/catalog/reqs.json` changes only the
records it names: it reads the file as it stands, inserts a record whose id the file does not
hold or sets one field on one record, stages the result beside the file and swaps it in. The
records it does not name are carried through as the file holds them, so an unrelated edit is
never lost and nothing is restored from git (operator, 2026-12-20: recover "without losing
unrelated edits, duplicating records, or booking an event twice").

A record already held in the form being written is kept, which makes a write safe to repeat;
one held in another form is refused, and nothing is written. The verbs call these inside the
ledger's one write lock (`Ledger.book_checked_act`), so no two writers interleave.
"""

import json
import os
from typing import TYPE_CHECKING, Any

from gzkit.durability import commit_directory_entry
from gzkit.models.catalog import CATALOG_FILES
from gzkit.registries import RegistryError, load_registry, registry_path

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path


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
    project_root: Path, kind: str, records: Sequence[Mapping[str, Any]]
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
        payload[kind] = [*held, *inserted]
        _swap_in(project_root, kind, payload)
    return tuple(str(r["id"]) for r in inserted)


def set_record_field(
    project_root: Path, kind: str, record_id: str, field: str, value: object
) -> bool:
    """Set one field on one record, keeping every other record and field as it stands.

    Returns:
        True when the field changed; False when it already held the value.

    """
    return set_record_fields(project_root, kind, record_id, {field: value})


def set_record_fields(
    project_root: Path, kind: str, record_id: str, fields: Mapping[str, object]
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
    payload[kind] = held
    _swap_in(project_root, kind, payload)
    return True
