"""The catalog store's writer (RP-0011 Path 1, 2026-12-20; REQ-0037).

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

A record is inserted only where the command found it absent, and one held by then, in whatever
form, is refused, with nothing written: an editor made it. The verbs call these inside the
ledger's one write lock (`Ledger.book_checked_act`), whose instance they pass, so no two
writers interleave.
"""

import ctypes
import errno
import hashlib
import json
import os
import sys
import time
from contextlib import contextmanager
from decimal import Decimal
from operator import itemgetter
from typing import TYPE_CHECKING, Any, NamedTuple

from gzkit.config import GzkitConfig
from gzkit.core.exceptions import PolicyBreachError, TransientError
from gzkit.durability import commit_directory_entry
from gzkit.events import CatalogFileSavedEvent, CatalogFileSavingEvent
from gzkit.file_lock import exclusive_file_lock
from gzkit.ledger import Ledger
from gzkit.models.catalog import CATALOG_FILES, GZ_WRITTEN_KINDS, Catalog
from gzkit.registries import RegistryError, load_registry, registry_path

if TYPE_CHECKING:
    from collections.abc import Callable, Collection, Generator, Mapping, Sequence
    from pathlib import Path

    from gzkit.ledger import LedgerEvent


class RecordConflictError(PolicyBreachError):
    """A record the store came to hold after the command found it absent; nothing written."""

    def __init__(self, kind: str, ids: Sequence[str]) -> None:
        """Hold the kind and the ids held."""
        self.kind = kind
        self.ids = tuple(ids)
        super().__init__(
            f"data/{CATALOG_FILES[kind]} holds {', '.join(self.ids)}, added outside gz while "
            "the command ran. Take it out of the file first."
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
    held: dict[str, list[str]] = {}
    for field, value in entry.pairs if isinstance(entry, _Pairs) else (entry or {}).items():
        held.setdefault(field, []).append(_content(value))
    # A field given twice reads as both, apart by a line's end, which JSON never writes bare.
    return {
        field: hashlib.sha256("\n".join(values).encode("utf-8", "surrogatepass")).hexdigest()[:16]
        for field, values in held.items()
    }


class _Number(NamedTuple):
    """A number no float holds, as the file writes it."""

    text: str


class _Pairs(dict[str, Any]):  # noqa: FURB189 — a record is told by `isinstance(…, dict)`
    """An object that names a field twice, with every value it gives."""

    def __init__(self, pairs: list[tuple[str, Any]]) -> None:
        """Read as the last value of each name, as any reader of JSON does."""
        super().__init__(pairs)
        self.pairs = pairs


def _content(value: object) -> str:
    """Write a value so that two contents never read the same, a type or a digit apart.

    An ordinary value reads as `json.dumps` writes it with its names sorted, as every booked
    fingerprint was made.

    Returns:
        The text a fingerprint is taken from.

    """
    if isinstance(value, _Number):
        return value.text
    if isinstance(value, dict):
        pairs = value.pairs if isinstance(value, _Pairs) else value.items()
        named = sorted(pairs, key=itemgetter(0))
        inner = ", ".join(f"{_content(name)}: {_content(held)}" for name, held in named)
        return f"{{{inner}}}"
    if isinstance(value, list | tuple):
        return f"[{', '.join(map(_content, value))}]"
    return json.dumps(value, ensure_ascii=False)


def records_in(text: str, kind: str) -> object:
    """Parse a catalog file, keeping each digit and each name it holds for the fingerprints.

    Returns:
        What the file holds under *kind*; None where it holds no such thing.

    Raises:
        ValueError: The file is no JSON, or names *kind* twice.

    """

    def number(written: str) -> float | _Number:
        try:
            return _exact(written)
        except ValueError:
            return _Number(written)

    def names(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        held = dict(pairs)
        return held if len(held) == len(pairs) else _Pairs(pairs)

    payload = json.loads(text, parse_float=number, object_pairs_hook=names)
    if not isinstance(payload, dict):
        return None
    if isinstance(payload, _Pairs) and [name for name, _ in payload.pairs].count(kind) > 1:
        msg = f"the file names {kind} twice"
        raise ValueError(msg)
    return payload.get(kind)


def catalog_entries(root: Path, kind: str) -> list[Entry]:
    """Read a catalog file's records as the file holds them, in every digit and name."""
    load_registry(root, CATALOG_FILES[kind])  # refuses a file that is missing or no JSON
    held = records_in(registry_path(root, CATALOG_FILES[kind]).read_text(encoding="utf-8"), kind)
    if not isinstance(held, list):
        msg = f"{catalog_path(kind)} holds no list of {kind}"
        raise TypeError(msg)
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
        old = row.event == "catalog_file_saved"
        created = row.extra.get("created", ())
        for name, fields in row.extra["records"].items():
            whole = old or self._first
            if not whole and name not in self.records and name not in created:
                # Added outside gz: a field it lacks says nothing gz knows of (REQ-0037).
                continue
            for field, digests in fields.items():
                pair = (digests, digests) if old else (digests[0], digests[1])
                self._field(row, name, field, pair, whole=whole, finished=finished)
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
    """Replay every save of the six files; an attempt given up is as one never made.

    Returns:
        Each file's fingerprints by path; a file no save has written is absent.

    """
    rows = [
        row
        for row in ledger.query(stream="evidence")
        if row.event in {"catalog_file_saving", "catalog_file_saved"}
    ]
    ended = {row.extra.get("saving") for row in rows if row.event == "catalog_file_saved"}
    given_up = {row.extra.get("saving") for row in rows if row.extra.get("written") is False}
    files: dict[str, _Replay] = {}
    for row in rows:
        if row.event == "catalog_file_saving" and row.ts in given_up:
            continue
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


#: How often a write starts over on a file that keeps changing under it.
_TRIES = 10


def save_file(
    root: Path, kind: str, wanted: Callable[[list[Entry]], list[Entry]], ledger: Ledger
) -> None:
    """Write one catalog file, keeping its `_doc`, between the save's two rows (REQ-0037).

    Called inside an act *ledger* is booking, under its one lock. *wanted* takes the records the
    file holds and returns those it should. No lock binds an editor, so the new file is swapped
    with the old, and one that came out changed is put back: the write starts over from what it
    holds. Each attempt is a save of its own, one given up booked so. A save that changes no
    field books none, and a file that reads as wanted already is not written again.

    What *wanted* raises, a `RecordConflictError` say, and a `StoreSwapError` from the swap pass
    through, and nothing was written. A `StoreRestoreError` passes through too, and leaves the
    save unfinished.

    Raises:
        StoreConflictError: The file kept changing, and was not written.

    """
    path = registry_path(root, CATALOG_FILES[kind])
    mine: set[Path] = set()
    for _ in range(_TRIES):
        held, payload = _read_once(path, kind)
        records = wanted(_records(payload, kind))
        if _attempt(root, kind, _Change(held, payload, records), ledger, mine):
            return
    raise StoreConflictError(catalog_path(kind), "the file")


def _read_once(path: Path, kind: str) -> tuple[bytes, dict[str, Any]]:
    """Read a file, so that what a change is made from is what its swap is checked against.

    Returns:
        The file's bytes, and the same bytes parsed.

    Raises:
        StoreConflictError: An editor removed the file.
        StoreFormError: The file holds what would not come back as it stands: an editor broke
            it, or is halfway through writing.

    """
    try:
        held = path.read_bytes()
    except FileNotFoundError as exc:
        raise StoreConflictError(catalog_path(kind), "the file") from exc
    try:
        payload = json.loads(held, object_pairs_hook=_once, parse_float=_exact)
        _records(payload, kind)
        json.dumps(payload, ensure_ascii=False).encode("utf-8")
    except (ValueError, TypeError, KeyError) as exc:
        raise StoreFormError(catalog_path(kind), exc) from exc
    return held, payload


class _Change(NamedTuple):
    """What a save read, as bytes and as the same bytes parsed, and the records it wants."""

    held: bytes
    payload: dict[str, Any]
    records: list[Entry]


def _records(payload: dict[str, Any], kind: str) -> list[Entry]:
    """Take a file's records; one holding anything else would lose it when written back."""
    held = payload[kind]
    if not isinstance(held, list) or not all(isinstance(entry, dict) for entry in held):
        msg = f"{catalog_path(kind)} holds something other than a list of records"
        raise TypeError(msg)
    return held


def _exact(text: str) -> float:
    """Read a number, refusing one that would be written back rounded."""
    value = float(text)
    if Decimal(text) != Decimal(repr(value)):
        msg = f"the number {text} would be rounded"
        raise ValueError(msg)
    return value


def _once(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Read an object, refusing a name it gives twice: only one of the two would be written."""
    held = dict(pairs)
    if len(held) != len(pairs):
        msg = "an object names a field twice"
        raise ValueError(msg)
    return held


def _attempt(root: Path, kind: str, change: _Change, ledger: Ledger, mine: set[Path]) -> bool:
    """Write a file once; say whether it still held what the change was made from.

    *mine* are the copies this save has kept so far.

    Returns:
        True once written; False when the file had changed.

    Raises:
        StoreSwapError: The system could not swap the files, and nothing was written.

    """
    path, found = catalog_path(kind), _records(change.payload, kind)
    before = {record_name(entry): entry for entry in found}
    after = {record_name(entry): entry for entry in change.records}
    changed = _changed(saved_files(ledger).get(path), before, after)
    saving = None
    if changed:
        announced = CatalogFileSavingEvent(
            event="catalog_file_saving",
            id=path,
            records=changed,
            created=tuple(name for name in changed if name in after and name not in before),
        )
        saving = ledger.append_held(announced)
    written = True
    if _content(change.records) != _content(found):  # where 1 and 1.0 are not the same
        try:
            payload = {**change.payload, kind: change.records}
            written = _swap_in(root, kind, payload, change.held, mine)
        except StoreSwapError:
            _end(path, saving, ledger, written=False)
            raise
    _end(path, saving, ledger, written=written)
    return written


def _end(path: str, saving: str | None, ledger: Ledger, *, written: bool) -> None:
    """Book that a save ended, if it booked that it began."""
    if saving is not None:
        event = "catalog_file_saved"
        ended = CatalogFileSavedEvent(event=event, id=path, saving=saving, written=written)
        ledger.append_held(ended)


def settle_saves(root: Path, ledger: Ledger) -> None:
    """End each unfinished save of the outcome and requirement files as the file now stands.

    Called by a resume, inside its act, once what the store lacked is written.
    """
    for kind in ("outcomes", "reqs"):
        saved = saved_files(ledger).get(catalog_path(kind))
        if saved is not None and saved.unfinished is not None:
            save_file(root, kind, lambda entries: entries, ledger)


class StoreWriteError(TransientError):
    """A catalog file was not written, and holds what it held."""


class StoreConflictError(StoreWriteError):
    """A field a command sets was changed while it ran; the file was not written."""

    def __init__(self, path: str, record: str, fields: Collection[str] = ()) -> None:
        """Name what changed."""
        named = f"{record} ({', '.join(fields)})" if fields else record
        super().__init__(
            f"{path}: {named} was changed while the command ran, so the file was not written. "
            "Read what it holds now before you finish or repeat the command."
        )


class StoreFormError(StoreWriteError):
    """A file holds something gz could not write back as it stands; the file was not written."""

    def __init__(self, path: str, cause: Exception) -> None:
        """Name the file and what it holds."""
        super().__init__(
            f"{path}: the file could not be written back as it stands ({cause}), so it was not "
            "written. If a program is still saving it, let it finish; otherwise correct it, then "
            "finish or repeat the command."
        )


class StoreSwapError(StoreWriteError):
    """The system could not swap the new file with the old; the file was not written."""

    def __init__(self, path: str, cause: OSError) -> None:
        """Name the file and the system's reason."""
        super().__init__(
            f"{path}: the new file could not be swapped with the old one ({cause.strerror}), so "
            "the file was not written. gz writes the catalog only where the system can swap two "
            "files, so an edit made meanwhile is never lost. Close any program holding the file "
            "open, or move the project to a local disk, then finish or repeat the command."
        )


class StoreRestoreError(StoreWriteError):
    """An editor's save came out of the swap and the system would not put it back."""

    def __init__(self, path: str, copy: str, cause: OSError) -> None:
        """Name the file, the copy of the editor's save and the system's reason."""
        super().__init__(
            f"{path}: a program saved this file while gz did, and the system did not let gz put "
            f"that save back ({cause.strerror}). The file holds gz's change without it, and "
            f"{copy} beside it holds that save. Compare the two and make what the copy adds "
            "again, then finish or repeat the command and delete the copy."
        )


class StoreMissingError(StoreWriteError):
    """A swap stopped halfway: nothing has the file's name, and a copy holds what it held."""

    def __init__(self, path: str, copy: str, saves: Collection[str] = ()) -> None:
        """Name the file, where it is, and the copies of what editors saved meanwhile."""
        kept = (
            f" A program saved this file while gz did: compare it with {', '.join(saves)}, "
            "beside it, and make again what that adds."
            if saves
            else ""
        )
        super().__init__(
            f"{path}: the system moved this file to {copy}, beside it, and then let gz neither "
            "write the new one nor move it back, so nothing has its name now. Close any program "
            f"holding {copy} open and rename it to {path.rsplit('/', 1)[-1]}, then finish or "
            f"repeat the command.{kept}"
        )


@contextmanager
def catalog_lock(root: Path) -> Generator[None]:
    """Hold the catalog for one command that reads it, stages a change and writes it.

    Two such commands would each write what they read, and the later write would drop the
    earlier one's change. Taken before the ledger's lock, never inside it. Its sidecar sits in
    gzkit's cache, which ignores itself in git, so a lock never reads as a change to a project.
    """
    cache = root / ".gzkit" / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    if not (ignore := cache / ".gitignore").exists():
        ignore.write_text("*\n", encoding="utf-8")
    with exclusive_file_lock(cache / "catalog"):
        yield


def save_store(
    root: Path, kind: str, base: Catalog, staged: Catalog, ledger: Ledger | None = None
) -> None:
    """Write what a command changed in one file, from *base* as it read it to *staged*.

    Only those fields are written. Every other one stays as the file holds it now, so a change
    made outside gz, before the command or while it ran, is neither dropped nor converted by
    its model unsaid. ``ledger`` is given by a caller whose act holds its lock already; without
    it the save is an act of its own.
    """
    if ledger is None:
        opened = project_ledger(root)
        opened.book_checked_act(
            lambda _reading: [], then=lambda _booked: save_store(root, kind, base, staged, opened)
        )
        return
    read, wanted = _dumped(base, kind), _dumped(staged, kind)
    changes = _command_changes(read, wanted)

    def merged(entries: list[Entry]) -> list[Entry]:
        """Put the command's fields on the records as the file holds them now."""
        _refuse_conflicts(kind, {n: base.held_entry(kind, n) for n in read}, entries, changes)
        held: dict[str, list[Entry]] = {}
        for entry in entries:
            held.setdefault(record_name(entry), []).append(entry)
        return [
            {**entry, **changes.get(name, {})}
            for name in dict.fromkeys([*wanted, *held])
            for entry in held.get(name, [{}] if name in changes else [])
        ]

    save_file(root, kind, merged, ledger)


def _dumped(catalog: Catalog, kind: str) -> dict[str, Entry]:
    records = (record.model_dump(mode="json") for record in getattr(catalog, kind))
    return {record_name(entry): entry for entry in records}


def _command_changes(
    base: Mapping[str, Entry], staged: Mapping[str, Entry]
) -> dict[str, dict[str, Any]]:
    """Read the fields a command set, by record; a record it made has them all."""
    changes = {
        name: {
            field: value
            for field, value in entry.items()
            if name not in base or base[name].get(field) != value
        }
        for name, entry in staged.items()
    }
    return {name: fields for name, fields in changes.items() if fields}


def _refuse_conflicts(
    kind: str, read: Mapping[str, Entry], now: list[Entry], changes: Mapping[str, Entry]
) -> None:
    """Refuse a write over a field or record that is not as the command read it.

    Both sides are as the file held them: a model would read `"2"` and 2 as one value.

    Raises:
        StoreConflictError: A field, or the record, is not as it was read.

    """
    held = {record_name(entry): entry for entry in now}
    names = [record_name(entry) for entry in now]
    for name, fields in changes.items():
        if (name in read) != (name in held) or names.count(name) > 1:
            raise StoreConflictError(catalog_path(kind), name)
        before, after = field_digests(read.get(name)), field_digests(held.get(name))
        if moved := [f for f in fields if before.get(f) != after.get(f)]:
            raise StoreConflictError(catalog_path(kind), name, moved)


_RENAME_SWAP = 2  # macOS <stdio.h>
_RENAME_EXCHANGE = 2  # Linux <linux/fs.h>
_AT_FDCWD = -100  # Linux <fcntl.h>


def swap_files(one: Path, other: Path) -> Path:
    """Put *one* in the place of *other* and keep what *other* held, so neither is overwritten.

    A rename over a file destroys whatever it holds at that instant, an editor's save made a
    moment before included. A swap keeps both, so what came out can be read and put back.

    macOS and Linux give each the other's name in one system call. Windows replaces *other* with
    *one* and keeps what *other* held under a third name, where it stays: a second step to move
    it could fail with the first one done.

    Returns:
        The file that now holds what *other* held.

    Raises:
        OSError: The files were not swapped: a file is missing or held open, or this system or
            disk has no such swap. Both hold what they held.

    """
    if os.name == "nt":
        return _replace_keeping(one, other)
    libc: Any = ctypes.CDLL(None, use_errno=True)
    first, second = os.fsencode(one), os.fsencode(other)
    try:
        if sys.platform == "darwin":
            failed = libc.renamex_np(first, second, _RENAME_SWAP)
        else:
            failed = libc.renameat2(_AT_FDCWD, first, _AT_FDCWD, second, _RENAME_EXCHANGE)
    except AttributeError as exc:
        msg = "this system cannot swap two files"
        raise OSError(errno.ENOSYS, msg, str(other)) from exc
    if failed:
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code), str(other))
    return one


def _replace_keeping(one: Path, other: Path) -> Path:
    """Swap through ReplaceFileW, which keeps the replaced file as a backup."""
    names = (f"{other.name}{ending}" for ending in _LEFT)
    kept = other.with_name(next(name for name in names if name != one.name))
    # The API exists only on Windows; POSIX ctypes type stubs omit it.
    kernel32 = getattr(ctypes, "WinDLL")("kernel32", use_last_error=True)  # noqa: B009 - platform-conditional ctypes API
    kernel32.ReplaceFileW.argtypes = (
        [ctypes.c_wchar_p] * 3 + [ctypes.c_uint32] + [ctypes.c_void_p] * 2
    )
    kernel32.ReplaceFileW.restype = ctypes.c_int32
    if kernel32.ReplaceFileW(str(other), str(one), str(kept), 0, None, None):
        return kept
    code = getattr(ctypes, "get_last_error")()  # noqa: B009 - platform-conditional ctypes API
    if not other.exists() and kept.exists():
        # It failed between its two renames: the old file has the backup's name alone.
        _name_again(kept, other)
    raise getattr(ctypes, "WinError")(code)  # noqa: B009 - platform-conditional ctypes API


def _name_again(kept: Path, name: Path) -> None:
    """Give a file its name back, waiting where a program holds it open.

    Raises:
        NameLostError: It is still held, and nothing has the name.

    """
    for pause in _PAUSES:
        try:
            kept.rename(name)
        except PermissionError:
            time.sleep(pause)
        else:
            return
    raise NameLostError(kept)


class NameLostError(Exception):
    """A swap stopped halfway and left no file under the name, and what it held under another."""

    def __init__(self, kept: Path) -> None:
        """Hold where the file is."""
        super().__init__(f"the file is at {kept.name}")
        self.kept = kept


def _patiently(one: Path, other: Path) -> Path:
    """Swap two files, waiting where a program holds one open, as Windows refuses it then."""
    for pause in _PAUSES:
        try:
            return swap_files(one, other)
        except PermissionError:
            time.sleep(pause)
    return swap_files(one, other)


#: How long a refused swap waits before each further try, in seconds.
_PAUSES = (0.05, 0.1, 0.2, 0.4, 0.8, 1.6)


def _swap_in(
    project_root: Path, kind: str, payload: dict[str, Any], held: bytes, mine: set[Path]
) -> bool:
    """Swap a save in, saying so where a swap stopped halfway and left nothing under the name.

    Returns:
        What `_swap_through` returns.

    Raises:
        StoreMissingError: The file is under another name.

    """
    try:
        return _swap_through(project_root, kind, payload, held, mine)
    except NameLostError as exc:
        raise StoreMissingError(catalog_path(kind), exc.kept.name) from exc


def _swap_through(
    project_root: Path, kind: str, payload: dict[str, Any], held: bytes, mine: set[Path]
) -> bool:
    """Stage the file beside itself, force it to disk and swap it in while the old holds *held*.

    What the swap brought out is what the file held at that instant. Where that is not *held*,
    an editor saved it meanwhile, so it is swapped back; and again, should the editor have saved
    once more by then. Each save so taken out is kept beside the file until a save of gz's is made
    from it, for no later look at the file could tell that it is still there. *mine* are the
    copies this save kept: one kept by a save that was stopped is its owner's to take away.

    Synced before the swap, so a power loss never leaves the store empty in place of the records
    the writer did not touch (the Path 1 review, 2026-12-21).

    Returns:
        True once swapped; False when the file had changed, and holds what the editor saved.

    Raises:
        StoreSwapError: The system could not swap the files, and nothing was written.

    """
    path = registry_path(project_root, CATALOG_FILES[kind])
    staging = path.with_name(f"{path.name}.gz.tmp")
    for left in _beside(path, _LEFT):
        _keep(path, left.read_bytes())
        commit_directory_entry(path.parent)
        left.unlink()
    ours = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    _write_through(staging, ours)
    try:
        if path.read_bytes() != held:
            staging.unlink()
            return False
        came_out = _patiently(staging, path)
    except FileNotFoundError:
        staging.unlink(missing_ok=True)
        return False
    except OSError as exc:
        staging.unlink(missing_ok=True)
        raise StoreSwapError(catalog_path(kind), exc) from exc
    came_out, aside = _put_back(kind, path, came_out, (held, ours), mine)
    came_out.unlink()
    if not aside:
        # The new file was made from what this copy holds, so nothing is in the copy alone.
        copy = _copy(path, held)
        if copy in mine and copy.exists() and copy.read_bytes() == held:
            copy.unlink()
    commit_directory_entry(path.parent)
    return not aside


def _put_back(
    kind: str, path: Path, came_out: Path, sides: tuple[bytes, bytes], mine: set[Path]
) -> tuple[Path, list[str]]:
    """Put back each save an editor made while gz swapped, a copy of each kept first.

    *sides* are what the file held when gz read it, and what gz wrote over it. The copies this
    keeps join *mine*.

    Returns:
        The file holding what came out last, and the names of the copies, none where no editor
        saved.

    Raises:
        StoreRestoreError: The system would not put an editor's save back.
        StoreMissingError: Putting it back stopped halfway, and the file is under another name.

    """
    replaced, placed = sides
    aside: list[str] = []
    while (out := came_out.read_bytes()) != replaced:
        # Kept before it goes back, where another editor may save over it at once.
        if _keep(path, out):
            mine.add(_copy(path, out))
        aside.append(_copy(path, out).name)
        try:
            came_out = _patiently(came_out, path)
        except NameLostError as exc:
            raise StoreMissingError(catalog_path(kind), exc.kept.name, aside) from exc
        except FileNotFoundError:
            break  # an editor took the file away; what it had saved is kept
        except OSError as exc:
            raise StoreRestoreError(catalog_path(kind), aside[-1], exc) from exc
        replaced, placed = placed, out
    return came_out, aside


def _copy(path: Path, held: bytes) -> Path:
    """Name the copy kept of what a file held."""
    return path.with_name(f"{path.name}.{hashlib.sha256(held).hexdigest()[:16]}{_KEPT}")


#: What a stopped save may leave: its staged file, and on Windows the one it replaced. No
#: editor names a file so, where many stage their own save as `<file>.tmp`.
_LEFT = (".gz.tmp", ".gz.out")
_KEPT = ".kept"


def _beside(path: Path, endings: Collection[str]) -> list[Path]:
    """Find the copies of a catalog file that stand beside it, by how their names end."""
    return [
        copy
        for copy in sorted(path.parent.glob(f"{path.name}.*"))
        if copy.name.endswith(tuple(endings))
    ]


def left_copies(root: Path) -> list[str]:
    """Name each copy a save left beside a catalog file, by its path in the project."""
    return [
        copy.relative_to(root).as_posix()
        for kind in GZ_WRITTEN_KINDS
        for copy in _beside(registry_path(root, CATALOG_FILES[kind]), (*_LEFT, _KEPT))
    ]


def _keep(path: Path, held: bytes) -> bool:
    """Write a copy aside for the operator, for it may hold an edit no other file has.

    It takes its name only once it is whole and on disk, so a stop leaves no part of one there.

    Returns:
        True for a new copy; False where an earlier one holds the same, and stays.

    """
    copy = _copy(path, held)
    if copy.exists() and copy.read_bytes() == held:
        return False
    part = copy.with_suffix(".part")
    _write_through(part, held)
    part.replace(copy)
    return True


def _write_through(path: Path, held: bytes) -> None:
    with path.open("wb") as handle:
        handle.write(held)
        handle.flush()
        os.fsync(handle.fileno())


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
    """Insert records the command found absent, keeping every other record as it stands.

    One held now, in whatever form, was made by an editor since, so it is never taken for gz's.

    Returns:
        The ids inserted. A record already held raises `RecordConflictError`, and nothing is
        written.

    """
    names = [str(record["id"]) for record in records]
    if not names:
        return ()

    def with_records(entries: list[Entry]) -> list[Entry]:
        held = {str(entry.get("id")) for entry in entries}
        if conflicts := [name for name in names if name in held]:
            raise RecordConflictError(kind, conflicts)
        return [*entries, *map(dict, records)]

    save_file(project_root, kind, with_records, ledger)
    return tuple(names)


def refuse_strangers(root: Path, ledger: Ledger, names: Collection[str]) -> None:
    """Refuse to finish a create over a record gz never wrote, whatever its form (REQ-0037).

    A file no save has fingerprinted says nothing of who wrote a record, and refuses none.

    Raises:
        PolicyBreachError: An editor made one of the records.

    """
    files = saved_files(ledger)
    for kind in ("outcomes", "reqs"):
        saved = files.get(catalog_path(kind))
        held = {record_name(entry) for entry in catalog_entries(root, kind)}
        made = [n for n in names if saved is not None and n in held and not saved.knows(n)]
        if made:
            msg = (
                f"{catalog_path(kind)} holds {', '.join(made)}, which was added outside gz, so "
                "it is not the record whose write is unfinished. Nothing was written; take it "
                "out of the file and re-run the resume, which writes the booked one."
            )
            raise PolicyBreachError(msg)


def set_record_fields(
    project_root: Path,
    kind: str,
    record_id: str,
    fields: Mapping[str, object],
    *,
    read: Entry,
    ledger: Ledger,
) -> bool:
    """Set fields on one record in one write, keeping every other record and field.

    *read* is the record as the file held it when the command read it. A field an editor set
    since is never written over: the write is refused (REQ-0037).

    Returns:
        True when a field changed; False when each already held its value. A field or record not
        as the command read it raises `StoreConflictError`, and nothing is written.

    """
    held = field_digests(read)
    if all(held.get(field) == digest for field, digest in field_digests(fields).items()):
        return False

    def with_fields(entries: list[Entry]) -> list[Entry]:
        _refuse_conflicts(kind, {record_id: read}, entries, {record_id: fields})
        return [{**entry, **fields} if entry.get("id") == record_id else entry for entry in entries]

    save_file(project_root, kind, with_fields, ledger)
    return True
