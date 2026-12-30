"""Ledger system for tracking governance events.

The ledger is an append-only JSONL file that records all governance events.
State is derived from the ledger, not stored separately.
"""

import json
import os
import re
import sys
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, Literal, NamedTuple

from pydantic import BaseModel, ConfigDict, Field, model_serializer, model_validator

from gzkit.core.models import ADR_ID_PARTS_BODY, OBPI_SHORT_ID_BODY, compose_adr_id
from gzkit.durability import commit_directory_entry
from gzkit.file_lock import exclusive_file_lock
from gzkit.ledger_corrections import LEDGER_SCHEMA, evidence_events, live_events
from gzkit.obpi_lifecycle import fold_renames

if TYPE_CHECKING:
    from collections.abc import Callable, Generator, Sequence

#: Backward scan block for :meth:`Ledger.restore_record_boundary`. The trailing
#: segment is at most ONE row, and rows run a few hundred bytes, so the first
#: block carries the boundary in every realistic case; the loop exists so
#: correctness does not depend on that.
_FRAGMENT_SCAN_BLOCK = 65536


class BoundaryRepair(NamedTuple):
    """What :meth:`Ledger.restore_record_boundary` found past the final newline.

    ``tail_bytes`` is the size of that trailing segment in both non-``intact``
    cases; ``action`` says what became of it. Keeping them separate is what
    lets a caller report a DISCARD (bytes destroyed) differently from a
    TERMINATION (a whole row kept, one separator supplied) without
    re-deriving which happened.
    """

    action: Literal["intact", "terminated", "discarded"]
    tail_bytes: int


def _stored_record(text: str) -> dict[str, Any] | None:
    r"""Return the record *text* holds, or ``None`` for an interrupted append's residue.

    This is the discriminator between *a complete row that lacks its separator*
    and *a prefix of a row nobody finished*, and for this writer it is a PROOF
    rather than a convention (GHI #953). :meth:`Ledger.append` writes
    ``json.dumps(...) + "\n"``, so an interrupted write leaves a proper prefix
    of a serialized JSON object — and no proper prefix of a JSON object is
    itself a valid JSON object, because the opening brace closes only at the
    final one, which no proper prefix contains. A write cut short before that
    brace therefore cannot pass this test, while a write cut short only between
    the brace and the newline holds every byte of its record and must survive.

    The test is deliberately the WEAKEST acceptance anything in this module
    applies — the same ``json.loads``-to-a-``dict`` that
    :func:`read_corrected_rows` uses, so a row any reader would accept is a row
    no writer deletes. ``append`` is not the validator: a row that decodes but
    fails the event schema is a finding for ``gz validate --ledger`` to report,
    never bytes for a writer to discard.

    Returns:
        The parsed record dict, or None when the text is blank, is not valid JSON, or does not
        decode to an object.

    """
    stripped = text.strip()
    if not stripped:
        return None
    try:
        parsed = json.loads(stripped)
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict) else None


_ADR_SEMVER_RE = re.compile(rf"^{ADR_ID_PARTS_BODY}(?:-.*)?$")
_OBPI_BARE_RE = re.compile(rf"^({OBPI_SHORT_ID_BODY})(?:-.*)?$")


def _extract_bare_adr_semver(adr_id: str) -> str | None:
    """Return the bare ``ADR-X.Y.Z`` form for any ADR id that carries a semver.

    Returns ``None`` for non-ADR ids, pool ADRs (``ADR-pool.<slug>``), and
    anything else that does not match the foundation/feature semver shape.
    The bridge in :meth:`Ledger.has_adr_created` uses this to collapse
    ``ADR-0.0.22`` and ``ADR-0.0.22-security-sensitivity-doctrine`` into the
    same identity for idempotency without requiring an explicit
    ``artifact_renamed`` event between them (GHI #279).

    Returns:
        The bare ``ADR-X.Y.Z`` id, or None when the id carries no foundation/feature semver.

    """
    match = _ADR_SEMVER_RE.match(adr_id)
    if match is None:
        return None
    return compose_adr_id(match.group(1))


def extract_bare_obpi_id(obpi_id: str) -> str | None:
    """Return the bare ``OBPI-X.Y.Z-NN`` form for any indexed OBPI id.

    Symmetric with :func:`_extract_bare_adr_semver` — used by the on-disk
    drift detector in ``migrate_semver`` (GHI #345) to collapse bare-form
    ``OBPI-0.1.0-01`` and slug-form ``OBPI-0.1.0-01-gz-init`` to the same
    identity when reconciling ledger touched ids against on-disk canon.
    Returns ``None`` for pool OBPIs and any id that does not match the
    indexed semver shape.

    Returns:
        The bare ``OBPI-X.Y.Z-NN`` id, or None for pool OBPIs and non-matching ids.

    """
    match = _OBPI_BARE_RE.match(obpi_id)
    if match is None:
        return None
    return match.group(1)


def slug_id_for(artifact_id: str, resolved_stem: str) -> str:
    """Return ``resolved_stem`` when it is the slug form of bare ``artifact_id``.

    An ADR or OBPI's canonical id is its on-disk slug. A producer that books the
    bare id an operator typed orphans the event from its artifact until a rename
    is appended (GHI #1118). Producers pass the stem of the file they resolved
    and record the result; any other pairing returns ``artifact_id`` unchanged.

    Returns:
        ``resolved_stem`` when it is the slug form of bare ``artifact_id``; otherwise
        ``artifact_id`` unchanged.

    """
    if resolved_stem.startswith("OBPI-"):
        bare = extract_bare_obpi_id(resolved_stem)
    else:
        bare = _extract_bare_adr_semver(resolved_stem)
    return resolved_stem if bare == artifact_id != resolved_stem else artifact_id


#: Re-exported from :mod:`gzkit.ledger_corrections`, which owns the single
#: definition. Every module that stamps a row still imports it from here; the
#: value moved so the replay-side envelope check and the producers cannot drift.


ATTESTATION_CANONICAL_TERMS: dict[str, str] = {
    "completed": "Completed",
    "partial": "Completed - Partial",
    "dropped": "Dropped",
}

OBPI_RUNTIME_STATES = {
    "pending",
    "in_progress",
    "completed",
    "attested_completed",
    "validated",
    "drift",
    "withdrawn",
}
OBPI_COMPLETED_RUNTIME_STATES = {"completed", "attested_completed", "validated"}
# ADR-level audit receipt events that represent human Gate 5 attestation —
# mirrors ``_HUMAN_ATTESTATION_RECEIPT_EVENTS`` in
# ``src/gzkit/commands/adr_audit.py`` (the emit-side authority). Defined
# locally to keep ``ledger.py`` free of command-module imports (GHI #391).
_AUDIT_HUMAN_ATTESTATION_EVENTS = frozenset({"validated", "attested", "accepted"})
OBPI_PROOF_STATES = {"missing", "partial", "recorded", "validated"}
OBPI_ATTESTATION_REQUIREMENTS = {"required", "optional"}
OBPI_ATTESTATION_STATES = {"not_required", "missing", "recorded"}
REQ_PROOF_INPUT_KINDS = {
    "command",
    "artifact",
    "brief_section",
    "attestation",
    "legacy_key_proof",
}
REQ_PROOF_INPUT_STATUSES = {"present", "missing"}


class LedgerEvent(BaseModel):
    """A governance event recorded in the ledger.

    All events have:
    - schema: Always "gzkit.ledger.v1"
    - event: Event type (e.g., "project_init", "adr_created")
    - id: Artifact identifier
    - ts: ISO 8601 UTC timestamp

    The ``ts`` default is a fallback for an event that is never appended. For one
    that is, :meth:`Ledger.append` fixes ``ts`` under the write lock, because a
    stamp taken at construction ordered rows by when a caller BUILT them rather
    than by when they were committed (GHI #1074), and writes the committed stamp
    back onto the event once the write is durable (GHI #1420). Pass ``ts`` explicitly only to
    state an instant that means something — a re-parsed row, a fixture — since
    doing so tells the writer to leave it alone.

    Event-specific fields are stored in extra and flattened during serialization.

    Use ``model_validate(data)`` to parse from a dict (replaces ``from_dict``).
    Use ``model_dump()`` to serialize (replaces ``to_dict``).
    """

    model_config = ConfigDict(extra="forbid")

    event: str
    id: str
    ts: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())
    schema_: str = Field(default=LEDGER_SCHEMA)
    parent: str | None = None
    extra: dict[str, Any] = Field(default_factory=dict)

    _KNOWN_FIELDS: ClassVar[frozenset[str]] = frozenset({"schema", "event", "id", "ts", "parent"})

    @model_validator(mode="before")
    @classmethod
    def _collect_extra_fields(cls, data: Any) -> Any:
        """Map 'schema' key to 'schema_' and collect unknown keys into extra."""
        if not isinstance(data, dict):
            return data
        result = dict(data)
        # Map "schema" → "schema_" for Pydantic field name
        if "schema" in result and "schema_" not in result:
            result["schema_"] = result.pop("schema")
        # Collect unknown keys into extra
        extra_keys = set(result.keys()) - cls._KNOWN_FIELDS - {"schema_", "extra"}
        if extra_keys:
            existing_extra = result.get("extra", {})
            if not isinstance(existing_extra, dict):
                existing_extra = {}
            for key in extra_keys:
                existing_extra[key] = result.pop(key)
            result["extra"] = existing_extra
        return result

    @model_serializer
    def _serialize(self) -> dict[str, Any]:
        """Serialize with schema_→schema mapping and extra flattened into top level."""
        result: dict[str, Any] = {
            "schema": self.schema_,
            "event": self.event,
            "id": self.id,
            "ts": self.ts,
        }
        if self.parent not in {None, ""}:
            result["parent"] = self.parent
        if self.extra:
            result.update(self.extra)
        return result

    @classmethod
    def parse_stored_row(cls, data: dict[str, Any]) -> LedgerEvent:
        """Parse a row that ALREADY EXISTS on disk, inventing no envelope field.

        ``schema_`` and ``ts`` carry constructor defaults, and those defaults are
        legitimate for the path they were written for: an event being AUTHORED
        has no timestamp until something stamps one, and every producer in the
        tree relies on it. They are not legitimate at the READ boundary, where
        the envelope is a fact about the file and reading is not the moment to
        invent it.

        Applying them there manufactured the evidence that made a malformed
        correction effective (GHI #611). A ``ledger_event_corrected`` row whose
        bytes carried neither field arrived at replay wearing this ledger's tag
        and a timestamp of *this instant*, so
        :func:`~gzkit.ledger_corrections.is_well_formed` — which checks exactly
        those two envelope facts — read the defaults and passed the row. The
        result was three answers to one set of bytes: ``gz validate --ledger``
        reported the row, :func:`read_corrected_rows` left it inert, and the
        artifact graph applied its void. In the reinstatement direction it was
        worse, because the manufactured envelope REVIVED a subject a valid
        correction had voided.

        An absent field is therefore read as EMPTY: ``""`` is not this ledger's
        schema tag and does not parse as a timestamp, so every consumer that
        judges a row reaches the verdict the bytes earn. This does NOT weaken the
        model — a stored row carrying a WRONG type (``parent: 7``, ``ts: 7``) is
        still refused outright by validation, which is
        :class:`Ledger`'s documented strict contract. The defect was never that
        the model failed to refuse what it could see; it was that it invented
        what was absent.

        Returns:
            The validated ``LedgerEvent``, with an absent ``schema`` or ``ts`` stored as an empty
            string rather than a default.

        """
        row = dict(data)
        if "schema" not in row and "schema_" not in row:
            row["schema"] = ""
        if "ts" not in row:
            row["ts"] = ""
        return cls.model_validate(row)


def ledger_row(typed: BaseModel) -> LedgerEvent:
    """Convert a typed event model into a row for :meth:`Ledger.append`.

    A typed event's ``ts`` is normally its own ``default_factory`` reading the
    clock at construction. Carrying that through ``model_validate`` would mark
    ``ts`` as STATED on the row, and a stated ``ts`` is the one thing that stops
    ``append`` from fixing it under the write lock — which is how a
    construction-time stamp reached the file and inverted two writers' order
    (GHI #1074). So a defaulted ``ts`` is dropped here for the writer to supply,
    and a genuinely stated one is preserved.

    Returns:
        The ``LedgerEvent`` row, with ``ts`` omitted when the typed event never stated it.

    """
    payload = typed.model_dump()
    if "ts" not in typed.model_fields_set:
        payload.pop("ts", None)
    return LedgerEvent.model_validate(payload)


def parse_frontmatter_value(content: str, key: str) -> str | None:
    """Extract a single value from YAML frontmatter.

    U+FEFF is stripped anywhere before block detection (GHI #735). It is NOT
    whitespace in Python — ``"﻿".isspace()`` is False — so a BOM-prefixed
    artifact failed the ``lines[0] == "---"`` gate and returned ``None`` for
    every key, indistinguishable from "this file has no frontmatter". That is a
    *permissive* answer: several of this primitive's ~25 call sites are shaped
    ``parse_frontmatter_value(...) != "<forbidden>"`` and therefore admit on
    ``None``. Reading with ``utf-8-sig`` is not sufficient — it strips only a
    LEADING BOM, and one appended to the opening ``---`` hides the block just as
    effectively.

    Deliberately does NOT strip leading blank space. ``lstrip()``-ing before
    marker detection made a pool document whose first non-blank element is a
    ``---`` horizontal rule parse as a frontmatter block — normalization that
    CREATES frontmatter is a worse defect than the one it closes
    (OBPI-0.34.0-05 Step-4b round 5, reverted).

    The residual encoding family — Unicode line separators (VT/FF/NEL/U+2028)
    and BOM-less UTF-16/32 — is NOT closed here; it needs one shared tri-state
    reader (valid / absent / malformed) across this module, ``taxonomy.py``, and
    ``sync.py``, and is tracked at GHI #736.

    Returns:
        The stripped, unquoted value for ``key``, or None when there is no frontmatter block or the
        key is absent.

    """
    lines = content.replace("﻿", "").splitlines()
    if not lines or lines[0].strip() != "---":
        return None

    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" not in line:
            continue
        raw_key, _, raw_value = line.partition(":")
        if raw_key.strip() != key:
            continue
        return raw_value.strip().strip("\"'")
    return None


def resolve_adr_lane(info: dict[str, Any], default_mode: str) -> str:
    """Resolve lane from ADR metadata with mode fallback."""
    lane = str(info.get("lane") or default_mode).lower()
    return lane if lane in {"lite", "heavy"} else default_mode


class LedgerReplayManifest(BaseModel):
    """Read-side summary of the single ``get_artifact_graph`` replay pass.

    Captured from the same ``read_all()`` the graph build already performs, so a
    consumer (the ontology corpus projection) can report replay completeness and
    freshness WITHOUT opening a second replay (ADR-0.32.0 rebuild-fidelity fence,
    single-replay invariant).
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    event_types: frozenset[str] = Field(default_factory=frozenset)
    latest_ts: str | None = None
    event_count: int = 0


def _payloads(events: Sequence[LedgerEvent]) -> tuple[list[dict[str, Any]], list[bool]]:
    """Serialize an act's events before any lock or file is touched.

    Returns:
        Each event's payload, and whether its ``ts`` is unstated and so stamped under the lock.

    """
    # Serialize fully BEFORE touching the file so a serialization error
    # cannot leave a partial JSONL line on disk (failure-atomic, GHI #687).
    # Every event of the act, so no row is written unless all of them serialize.
    payloads = [event.model_dump() for event in events]
    for payload in payloads:
        json.dumps(payload, separators=(",", ":"))

    # A caller that STATED `ts` means it — a re-parsed row, a deliberate
    # fixture — and the writer may not overwrite it. An unstated one is only
    # a default, and defaults are what the stamp below replaces.
    stamp_under_lock = ["ts" not in event.model_fields_set for event in events]

    return payloads, stamp_under_lock


def _stamp_back(
    events: Sequence[LedgerEvent], payloads: list[dict[str, Any]], stamp_under_lock: list[bool]
) -> None:
    """Write each committed stamp back onto the caller's event, once the write is durable.

    The stamp is the writer's, not the caller's, so it stays unstated and a second
    append of the same object is stamped at its own write (GHI #1074).
    """
    for event, payload, stamp in zip(events, payloads, stamp_under_lock, strict=True):
        if stamp:
            event.ts = payload["ts"]
            event.model_fields_set.discard("ts")


def _booked[E: BaseModel](event: E, row: LedgerEvent) -> E:
    """Return a copy of the typed *event* carrying the committed *row*'s ``ts``.

    Returns:
        The copy; a ``ts`` the caller never stated stays unstated on it.

    """
    booked = event.model_copy(update={"ts": row.ts})
    if "ts" not in event.model_fields_set:
        booked.model_fields_set.discard("ts")
    return booked


class Ledger:
    """Append-only ledger for governance events.

    The ledger is stored as JSONL (JSON Lines) format - one JSON object per line.
    This enables append-only writes and streaming reads.
    """

    def __init__(self, path: Path):
        """Initialize ledger at the given path.

        Args:
            path: Path to the ledger.jsonl file.

        """
        self.path = path
        #: Whether THIS instance has committed the ledger's directory entry.
        #: Never inferred from the file existing — that inference is the
        #: durability bypass GHI #952 reopened on. False on every fresh
        #: instance, so a process that inherits an uncommitted file re-commits
        #: it rather than trusting it.
        self._entry_committed = False
        #: Whether an act of this instance holds the write lock now.
        self._held = False
        self._cached_events: list[LedgerEvent] | None = None
        self._cached_graph: dict[str, dict[str, Any]] | None = None
        self._replay_manifest: LedgerReplayManifest | None = None
        #: Streams DERIVED from ``_cached_events`` (GHI #1080). The rows were
        #: already cached; the netting over them was not, so every caller paid
        #: it again. Invalidated together with the rest in ``_invalidate_cache``.
        self._cached_live: list[LedgerEvent] | None = None
        self._cached_evidence: list[LedgerEvent] | None = None
        self._cached_rename_map: dict[str, str] | None = None

    def exists(self) -> bool:
        """Check if the ledger file exists."""
        return self.path.exists()

    def create(self) -> None:
        """Create an empty ledger file, with its directory entry committed.

        ``touch`` makes the file VISIBLE; it does not make it EXIST after a
        power loss (GHI #952). Without the barrier, the first append can fsync
        its bytes, report the row durable, and lose the whole file to a crash
        that never committed the entry naming it — so the ledger's own creation
        needs the same guarantee its rows do.

        The barrier is :func:`~gzkit.durability.commit_directory_entry`, the
        repository's one implementation, and a failure PROPAGATES: refusing is
        correct where reporting a durable witness on a file that may not
        survive is not.

        **A FAILURE HERE LEAVES A VISIBLE FILE, and that file's existence is
        NOT evidence of durability.** ``touch`` runs before the barrier, so a
        raised barrier — or a crash between the two, which raises nothing at
        all — leaves the file on disk with its entry uncommitted. This is why
        :meth:`append` gates the barrier on
        :attr:`_entry_committed` rather than on ``self.path.exists()``:
        testing existence read the residue of a FAILED creation as proof of a
        successful one, and appended to it reporting the row durable.
        """
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch()
        commit_directory_entry(self.path.parent)

    def _establish_creation(self) -> None:
        """Ensure the file exists AND that ITS DIRECTORY ENTRY WAS COMMITTED.

        The entry is treated as durable only when BOTH hold: this instance
        committed it, and the file has not disappeared since. Neither alone is
        sufficient, and the discarded third option — *the file exists* — is the
        bypass this method replaces (GHI #952).

        Existence proved nothing because :meth:`create` touches before it
        commits. A failed barrier and a crash between the two leave byte-identical
        residue, so `if not self.path.exists(): self.create()` skipped the
        barrier for a file whose entry had never been committed, and the append
        that followed reported its row durable. Measured on the reported
        sequence: attempt 1 refused with the file left behind, attempt 2 on a
        FRESH instance succeeded, and the barrier call count stayed at 1.

        Because the flag starts ``False`` on every instance, a process that
        inherits such a file re-commits the entry rather than trusting it —
        which is what closes the crash path, where no exception was ever raised
        for an error handler to catch.

        Retry is the consequence, not a separate mechanism: the flag is set only
        after :meth:`create` returns, so while the barrier is unavailable every
        attempt re-runs it and every attempt refuses. The first one that
        succeeds is the one that may report a durable row.

        Called under :func:`~gzkit.file_lock.exclusive_file_lock` so a
        concurrent writer cannot observe the file between its creation and its
        entry being committed.
        """
        if self._entry_committed and self.path.exists():
            return
        self.create()
        self._entry_committed = True

    def _invalidate_cache(self) -> None:
        """Invalidate all in-memory caches after a mutation."""
        self._cached_events = None
        self._cached_graph = None
        self._replay_manifest = None
        self._cached_live = None
        self._cached_evidence = None
        self._cached_rename_map = None

    def restore_record_boundary(self) -> BoundaryRepair:
        r"""Make the file end on a record boundary without losing a stored row.

        Bytes past the final newline are one of two different things, and the
        first cut of this repair conflated them (GHI #953): an INTERRUPTED
        APPEND'S RESIDUE, which must go, or a COMPLETE RECORD MISSING ONLY ITS
        SEPARATOR, which must stay. :func:`_stored_record` decides which, by
        PARSING the segment rather than by reading the writer's newline
        convention — that convention describes what :meth:`append` emits and
        proves nothing about bytes already on disk. A last row stored without a
        trailing newline is what an editor, a ``printf``, a partial restore, or
        any non-``append`` writer produces, and the ledger is a tracked file
        such tools reach.

        A complete record is TERMINATED in place rather than merely left alone:
        the newline it lacks is the boundary every reader here splits on, so
        supplying it is what makes the row visible to :meth:`read_history` and
        leaves the file appendable-after. It adds one byte and changes no
        record's content.

        Reachable when a process died between the write and the rollback — a
        kill, a power loss — or when something other than :meth:`append` wrote
        the file, since an ``OSError`` mid-write is already truncated back by
        :meth:`append` itself.

        MUST be called under :func:`~gzkit.file_lock.exclusive_file_lock`: it
        writes, and a concurrent appender's bytes would be inside the window it
        computes. :meth:`append` is the only caller for that reason.

        Returns:
            A ``BoundaryRepair`` naming the action ("intact", "discarded" for residue removed, or
            "terminated" for a complete record given its newline) and the byte count affected.

        """
        size = self.path.stat().st_size
        if size == 0:
            return BoundaryRepair("intact", 0)
        with self.path.open("rb+") as handle:
            handle.seek(size - 1)
            if handle.read(1) == b"\n":
                return BoundaryRepair("intact", 0)
            boundary = 0
            pos = size
            while pos > 0:
                block = min(_FRAGMENT_SCAN_BLOCK, pos)
                pos -= block
                handle.seek(pos)
                index = handle.read(block).rfind(b"\n")
                if index != -1:
                    boundary = pos + index + 1
                    break
            handle.seek(boundary)
            tail = handle.read(size - boundary)
            # ``errors="replace"`` rather than strict, to match
            # :func:`read_corrected_rows` exactly: the segment is judged by the
            # most permissive reader in the module, so nothing a reader would
            # show the operator is deleted by a writer.
            if _stored_record(tail.decode("utf-8", errors="replace")) is not None:
                handle.seek(size)
                handle.write(b"\n")
                handle.flush()
                return BoundaryRepair("terminated", size - boundary)
            handle.truncate(boundary)
            handle.flush()
            return BoundaryRepair("discarded", size - boundary)

    def append(self, event: LedgerEvent) -> LedgerEvent:
        """Append an event to the ledger, a one-row :meth:`append_many`.

        Args:
            event: The event to append.

        Returns:
            The row as committed: ``event`` itself, carrying the ``ts`` the ledger holds.

        """
        (row,) = self.append_many((event,))
        return row

    def book[E: BaseModel](self, event: E) -> E:
        """Append a typed event and return it carrying the ``ts`` the ledger committed.

        A typed event is frozen, so the stamp :meth:`append_many` writes back onto a
        ``LedgerEvent`` cannot reach it; a producer that returned its own instance
        reported a construction-time ``ts`` no row carries (GHI #1420). A ``ts`` the caller stated
        is kept, as :func:`ledger_row` keeps it; the writer's stamp is not a statement, so the copy
        booked again is stamped afresh.

        Args:
            event: The typed event to book.

        Returns:
            A copy of ``event`` whose ``ts`` is the committed row's.

        """
        return _booked(event, self.append(ledger_row(event)))

    def book_checked[E: BaseModel](self, compose: Callable[[Ledger], E]) -> E:
        """Run *compose* and book the event it returns, both under the ONE write lock.

        A writer that read the ledger, checked it, and only then took the lock to
        append, booked on a reading another writer could already have made stale: two
        orders closed on one landed commit, and a freeze booked on a REQ a landed close
        had just come to hold (RP-0012 RO-0002, review round 2). Here *compose* runs
        inside :func:`~gzkit.file_lock.exclusive_file_lock` with this ledger's cached
        reading dropped, so its reads see every row committed before the lock was taken
        and no row can commit between them and this write. *compose* refuses by raising;
        a refusal writes nothing. Every other writer still checks outside the lock until
        it moves here (GHI #1451).

        *compose* must not write to this ledger: the lock is not re-entrant, so a write
        from inside it would wait on itself.

        Args:
            compose: Reads the ledger it is given and returns the typed event to book.

        Returns:
            The composed event, carrying the ``ts`` the ledger committed, as :meth:`book`.

        """
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with exclusive_file_lock(self.path):
            self._invalidate_cache()
            event = compose(self)
            row = ledger_row(event)
            payloads, stamped = _payloads((row,))
            self._write_locked(payloads, stamped)
        self._invalidate_cache()
        _stamp_back((row,), payloads, stamped)
        return _booked(event, row)

    def book_checked_act[E: BaseModel](
        self,
        compose: Callable[[Ledger], Sequence[E]],
        then: Callable[[list[E]], None] | None = None,
        finish: Callable[[Ledger], Sequence[BaseModel]] | None = None,
    ) -> list[E]:
        """Compose an act's events, book them as one write, then run *then*, all under ONE lock.

        :meth:`book_checked` for an act of several rows, with a step after the booking: a
        catalog writer books what was authorized and then writes the store from it, and no
        other writer can read between the two (operator 2026-12-20). *compose*
        reads the ledger it is given and returns the events to book, or none; it refuses by
        raising, and a refusal writes nothing. The rows land all or none. *then* receives the
        booked events; if it raises, the rows stay booked, the durable record a recovery
        finishes from, and the exception propagates.

        *finish* composes the rows that say *then* ended, booked after it under the same lock;
        a *then* that raises books none (REQ-0028).

        *compose*, *then* and *finish* write to this ledger through :meth:`append_held` alone: the
        lock is not re-entrant.

        Args:
            compose: Reads the ledger and returns the act's typed events, possibly none.
            then: Runs after the rows are durable, still under the lock.
            finish: Reads the ledger after *then* and returns its closing rows, possibly none.

        Returns:
            The booked events, each carrying the ``ts`` the ledger committed.

        """
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with exclusive_file_lock(self.path), self._holding():
            self._invalidate_cache()
            events = list(compose(self))
            rows = [ledger_row(event) for event in events]
            booked: list[E] = []
            if rows:
                payloads, stamped = _payloads(rows)
                self._write_locked(payloads, stamped)
                self._invalidate_cache()
                _stamp_back(rows, payloads, stamped)
                booked = list(map(_booked, events, rows, strict=True))
            if then is not None:
                then(booked)
            if finish is not None and (closing := [ledger_row(e) for e in finish(self)]):
                self._write_locked(*_payloads(closing))
        self._invalidate_cache()
        return booked

    @contextmanager
    def reading(self) -> Generator[None]:
        """Hold the write lock to read the ledger and what its acts write as one state.

        For a reader that compares the two: no act books or writes between its readings.
        Nothing may be booked inside it.
        """
        with exclusive_file_lock(self.path):
            self._invalidate_cache()
            yield

    @contextmanager
    def _holding(self) -> Generator[None]:
        """Mark this instance as the holder of the write lock, for :meth:`append_held`."""
        self._held = True
        try:
            yield
        finally:
            self._held = False

    def append_held(self, event: BaseModel) -> str:
        """Book one row from inside an act this instance is booking, under the act's own lock.

        A catalog save books its intent before it writes a file and its end after (REQ-0035),
        which rows composed at the act's edges cannot say.

        Returns:
            The ``ts`` the ledger committed.

        Raises:
            RuntimeError: No act of this instance holds the lock.

        """
        if not self._held:
            msg = "append_held books a row inside book_checked_act; no act holds the lock."
            raise RuntimeError(msg)
        payloads, stamped = _payloads([ledger_row(event)])
        self._write_locked(payloads, stamped)
        self._invalidate_cache()
        return str(payloads[0]["ts"])

    def append_many(self, events: Sequence[LedgerEvent]) -> list[LedgerEvent]:
        """Append the events of one act as ONE write: one lock, one fsync, one rollback.

        An act that books several rows — an inspection import's review, lines and
        stop; a buy-back's unblock and clears — books them all or none of them.
        Appended one at a time, a failure after the first row stranded the rest,
        and a re-run met the first row and refused or returned early. An empty
        sequence is a no-op.

        The whole transaction — fragment recovery, the `ts` stamp, the length
        probe, the write and the rollback — runs under ONE inter-process lock
        (GHI #953). Without it the steps were unserialized over one shared file
        and the rollback truncated to a length another writer had already moved
        past: writer A probed, writer B appended and reported SUCCESS, A failed
        mid-write and truncated back to its own probe, deleting B's committed
        row. B's caller had already been told the row was durable.

        The stamp belongs inside that lock for the same reason (GHI #1074): `ts`
        is what orders the ledger, so fixing it anywhere but the critical section
        that serializes writes lets two writers commit in one order while
        claiming another. An event whose caller STATED a `ts` keeps it as given; an
        unstated one is fixed here, at the instant the row is committed, so only
        the act's stamped rows are non-descending among themselves.

        The lock is :func:`~gzkit.file_lock.exclusive_file_lock`, the
        repository's one implementation, rather than a second one here — two
        implementations of an OS lock drift apart, and the drift only shows
        under concurrency.

        Once the write is durable, each stamped ``ts`` is written back onto the
        caller's own event, so a producer that prints, returns or keys on the event it
        built reports the row the ledger holds, not its construction-time default
        (GHI #1420). A failed write writes nothing back, leaving each
        unstated ``ts`` to be fixed at a retry's own write.

        Args:
            events: The act's events, written in this order.

        Returns:
            The events as committed, in order: the caller's own objects, stamped.

        """
        if not events:
            return []
        # The lock's sidecar is opened BESIDE the ledger, so the directory has
        # to exist before the lock can be taken. Only the directory: the ledger
        # file itself is created under the lock, with its entry, by
        # `_establish_creation`.
        self.path.parent.mkdir(parents=True, exist_ok=True)

        payloads, stamp_under_lock = _payloads(events)
        with exclusive_file_lock(self.path):
            self._write_locked(payloads, stamp_under_lock)
        self._invalidate_cache()
        _stamp_back(events, payloads, stamp_under_lock)
        return list(events)

    def _write_locked(self, payloads: list[dict[str, Any]], stamp_under_lock: list[bool]) -> None:
        """Stamp, write and fsync *payloads*; the caller holds the write lock.

        The body of :meth:`append_many`'s critical section, apart so
        :meth:`book_checked` can run a check under the same lock without taking it
        twice. Valid ONLY under :func:`~gzkit.file_lock.exclusive_file_lock`: every
        step below reads or moves state the lock serializes.
        """
        self._establish_creation()
        repair = self.restore_record_boundary()
        if repair.action == "discarded":
            # Reported, never silent: after this append the fragment is gone
            # and `gz validate --ledger` — which reports it as invalid JSON
            # while it exists — has nothing left to see. This line is the
            # only remaining witness that a previous run died mid-write.
            print(
                f"gzkit: recovered {self.path} — discarded {repair.tail_bytes} "
                "byte(s) of an interrupted append before the record boundary",
                file=sys.stderr,
            )
        elif repair.action == "terminated":
            # Nothing was destroyed here, and it is still worth saying: the
            # file ended mid-record, which means a previous run died between
            # the write and its newline, or a writer that is not `append`
            # touched the system-of-record. Both are worth an operator's
            # attention, and neither leaves any other trace.
            print(
                f"gzkit: recovered {self.path} — supplied the missing final "
                f"newline for a complete {repair.tail_bytes}-byte record; "
                "no row was discarded",
                file=sys.stderr,
            )

        # The value that ORDERS the ledger is fixed HERE, inside the lock
        # that serializes the write, so file order and `ts` order cannot
        # disagree. Stamped when the caller BUILT the event it was fixed
        # before the lock was ever contended, and any two writers whose
        # build order disagreed with their lock order wrote a descending
        # pair — the invariant `validate_ledger` witnesses (GHI #812),
        # broken by its own producer (GHI #1074). Re-serializing one
        # already-dumped `str` field cannot introduce a new failure, so the
        # failure-atomicity established above still holds. Each unstated
        # row of the act is stamped in turn, so the act's STAMPED rows
        # replay non-descending among themselves; a `ts` the caller stated
        # is kept as given, even where it falls between two stamped rows.
        for payload, stamp in zip(payloads, stamp_under_lock, strict=True):
            if stamp:
                payload["ts"] = datetime.now(UTC).isoformat()
        lines = "".join(json.dumps(payload, separators=(",", ":")) + "\n" for payload in payloads)

        # Record the pre-append length so a mid-write failure (disk full,
        # I/O error, interrupted write) can be rolled back to a clean record
        # boundary — the ledger is the system-of-record and MUST always
        # replay. Valid only under the lock above: unserialized, it names a
        # length another writer has already grown past.
        start = self.path.stat().st_size

        with self.path.open("a", encoding="utf-8") as f:
            try:
                f.write(lines)
                # `flush` pushes the Python buffer to the OS; `fsync` pushes
                # the OS page cache to the device. Only the second one makes
                # the row survive a power loss (GHI #952), and this method
                # RETURNING is what tells a caller the witness is durable —
                # callers delete recovery journals on the strength of it.
                # Ordered before the lock is released, so no writer observes
                # a commit this one has not yet made durable.
                f.flush()
                os.fsync(f.fileno())
            except OSError:
                # Truncate away any partial bytes: restore the file to its
                # pre-append length so read_all() never hits a truncated
                # line.
                #
                # Deliberately NOT fsynced. This path makes no durability
                # claim — it raises — and its residue is self-healing: a
                # partial write is a proper prefix of one record, which
                # `restore_record_boundary` discards on the next append
                # (GHI #953). A barrier here would only narrow the window in
                # which `gz validate --ledger` reports a fragment whose
                # rollback had already been reported complete.
                f.truncate(start)
                f.flush()
                raise

    def has_adr_created(self, adr_id: str) -> bool:
        """Return True if an ``adr_created`` event resolves to ``adr_id``.

        Three matching paths, in order of strictness:

        1. ``canonicalize_id`` equality on both sides — handles historical
           bare-semver emissions (``ADR-0.0.20``) renamed to a slugged
           canonical via ``artifact_renamed`` events.
        2. Bare-semver bridge — when one side is ``ADR-X.Y.Z`` and the other
           is ``ADR-X.Y.Z-<slug>``, treat them as the same ADR even without
           an explicit ``artifact_renamed`` event. This closes the GHI #279
           regression on ADR-0.0.22 where a bare-ID ``adr_created`` event
           was emitted at authoring time and the second slugged emission
           slipped through because no rename event existed to bridge the
           two forms.

        The bridge is per-semver: ``ADR-0.0.22`` matches ``ADR-0.0.22-foo``
        but does not match ``ADR-0.0.23`` or ``ADR-0.0.23-bar``.

        Used by emission paths to enforce idempotency and prevent the
        duplicate ``adr_created`` class surfaced in GHI #279.

        Returns:
            True if any ``adr_created`` event matches ``adr_id`` by canonical id or bare semver;
            otherwise False.

        """
        target = self.canonicalize_id(adr_id)
        target_bare = _extract_bare_adr_semver(target)
        for event in self.read_all():
            if event.event != "adr_created":
                continue
            event_canonical = self.canonicalize_id(event.id)
            if event_canonical == target:
                return True
            event_bare = _extract_bare_adr_semver(event_canonical)
            if target_bare is not None and event_bare is not None and target_bare == event_bare:
                return True
        return False

    def read_history(self) -> list[LedgerEvent]:
        """Read every row on disk, corrections included and none netted.

        The RAW append-only history. Use it only where every row is the subject
        — replay fidelity, the corrections census, resolving a correction's
        subject. For "what is currently true", use :meth:`read_all`.

        Parsed through :meth:`LedgerEvent.parse_stored_row`, never the plain
        constructor path: this is the boundary that knows a row already exists,
        and it is the only one, so it is where the envelope must be read rather
        than defaulted. See that method for what a default at this boundary let
        through.

        Returns:
            Every validated row in file order, served from the cache when present; an empty list
            when the ledger file does not exist.

        """
        if self._cached_events is not None:
            return self._cached_events

        if not self.path.exists():
            return []

        events = []
        with self.path.open(encoding="utf-8") as f:
            for raw in f:
                if not raw.endswith("\n"):
                    # The unterminated FINAL line. Whether it is a stored row or
                    # an interrupted append's residue is decided by PARSING it
                    # (GHI #953, see :func:`_stored_record` for why that is a
                    # proof), never by the missing terminator: a row can reach
                    # disk complete and still lack its separator, and dropping
                    # it here silently hid a row `read_corrected_rows` and
                    # `validate_ledger` both go on reporting.
                    #
                    # Residue is SKIPPED rather than raised, which is what
                    # unwedged the store: `latest_event` reads before any write,
                    # so a crash-recovery retry died on the fragment before it
                    # could reach the intact journal holding the witness, and
                    # every retry died the same way. The skip stays exact — the
                    # final line, and only when it does not parse; every other
                    # undecodable line still raises, which is this reader's
                    # contract.
                    record = _stored_record(raw)
                    if record is not None:
                        events.append(LedgerEvent.parse_stored_row(record))
                    break
                line = raw.strip()
                if line:
                    data = json.loads(line)
                    events.append(LedgerEvent.parse_stored_row(data))

        self._cached_events = events
        return events

    def read_all(self) -> list[LedgerEvent]:
        """Read the CORRECTED event stream — what the ledger currently asserts.

        Returns rows in chronological order with :mod:`gzkit.ledger_corrections`
        applied: voided and discharged subjects removed, and the correction rows
        themselves excluded (they are bookkeeping about a row, never an event in
        an artifact's own life).

        **Netting is the default, and that is the whole point (GHI #611).** The
        first pass left this raw and wrapped ``get_artifact_graph`` alone, which
        was wrong in a way worth stating: every sibling method here runs its own
        ``read_all()`` pass, so a voided ``gate_checked: pass`` still reported a
        pass to the readiness surface. Netting per call site is the per-consumer
        hand-patching this GHI exists to end — and it fails OPEN, because a
        consumer written next year is correction-blind unless its author
        remembers. Defaulting to the corrected stream makes forgetting safe;
        :meth:`read_history` is the explicit opt-out for the few readers whose
        subject genuinely is every row.

        Results are cached for the lifetime of this Ledger instance.

        Returns:
            The cached corrected event list, in chronological order.

        """
        if self._cached_live is None:
            self._cached_live = live_events(self.read_history())
        return self._cached_live

    def read_evidence(self) -> list[LedgerEvent]:
        """Read the EVIDENTIARY stream — what the ledger says was ever TRUE.

        Drops ``void`` rows and keeps ``discharged`` ones, which is the whole
        difference from :meth:`read_all`: voiding says a row records something
        that was never the case, while discharging says its condition ended
        after being genuinely in force.

        Use this wherever the question is *did this happen* rather than *is this
        in force now* — an audit of past acts, a witness census, a protection
        that attaches to a file some past act referenced. Making the corrected
        stream the default was right, but the default is the STATE reading, and
        it silently moved evidence consumers with it: a discharged
        ``obpi_lock_released`` vanished from ``handoff_archive._locked_paths``,
        so the exchange record a real token surrender cited became archivable.

        Returns:
            The cached evidentiary event list: correction rows and void rows dropped, discharged
            rows kept.

        """
        if self._cached_evidence is None:
            self._cached_evidence = evidence_events(self.read_history())
        return self._cached_evidence

    def query(
        self,
        event_type: str | None = None,
        artifact_id: str | None = None,
        *,
        stream: Literal["live", "evidence", "history"] = "live",
    ) -> list[LedgerEvent]:
        """Query events by type and/or artifact ID.

        Args:
            event_type: Filter by event type (e.g., "adr_created").
            artifact_id: Filter by artifact ID.
            stream: Which reading to query. ``live`` (the default) is state —
                what is in force now. ``evidence`` is what was ever true, for a
                consumer auditing past acts. ``history`` is the raw append-only
                file, for a consumer whose subject genuinely is every row.
                The default stays the narrowest reading so a consumer that has
                not thought about corrections still gets the safe one; the other
                two are named opt-ins rather than something to remember.

        Returns:
            Filtered list of events.

        """
        events = {
            "live": self.read_all,
            "evidence": self.read_evidence,
            "history": self.read_history,
        }[stream]()

        if event_type not in {None, ""}:
            events = [e for e in events if e.event == event_type]

        if artifact_id not in {None, ""}:
            events = [e for e in events if e.id == artifact_id]

        return events

    def latest_event(self, artifact_id: str) -> LedgerEvent | None:
        """Get the most recent event for an artifact.

        Args:
            artifact_id: The artifact ID to query.

        Returns:
            Most recent event or None if not found.

        """
        events = self.query(artifact_id=artifact_id)
        return events[-1] if events else None

    @staticmethod
    def _build_rename_map(events: list[LedgerEvent]) -> dict[str, str]:
        """Fold rename events temporally to map every observed ID to its latest canonical form.

        Extraction only — the fold itself is :func:`gzkit.obpi_lifecycle.fold_renames`,
        shared with :func:`~gzkit.obpi_lifecycle.rename_chain_target` so the two
        readers of "where is this artifact now" cannot answer differently. They
        did: GHI #557 repaired the cycle handling here and never knew the second
        implementation existed, so a promote→demote round trip resolved to the
        pre-demotion id there for a year while resolving correctly here.

        Pairs are extracted from the typed events directly rather than via
        ``model_dump()`` — this runs on every ``canonicalize_id`` and gate-status
        read, so the whole event list is not re-serialized per call.

        Returns:
            Mapping of each observed id to its latest renamed id.

        """
        return fold_renames(
            (event.id, new_id)
            for event in events
            if event.event == "artifact_renamed"
            and isinstance(new_id := event.extra.get("new_id"), str)
        )

    def _rename_map(self, events: list[LedgerEvent] | None = None) -> dict[str, str]:
        """Return the folded rename map for the corrected stream, computed once.

        All four callers folded the same ``read_all()`` result, and
        ``resolve_artifact_id`` puts that fold on the hot path of
        ``gz validate --frontmatter`` — 2691 calls in one run, which was 55s of
        a 55.4s step (GHI #1080). Cleared by :meth:`_invalidate_cache` alongside
        every other derived cache, so a rename appended through this instance is
        seen by the next call.

        ``events`` is the caller's ALREADY-READ corrected stream, passed where
        one is in hand. Re-entering :meth:`read_all` there would be free now
        that it is memoized, but REQ-0.32.0-02-04 asserts the corpus projection
        opens exactly ONE replay routed through :meth:`get_artifact_graph`, and
        its witness counts ``read_all`` CALLS rather than replays. Honoring the
        REQ at the surface keeps that witness exact instead of loosening it to
        accommodate a redundant call.

        Returns:
            The cached rename map, folded from ``events`` or the corrected stream on first call.

        """
        if self._cached_rename_map is None:
            source = self.read_all() if events is None else events
            self._cached_rename_map = self._build_rename_map(source)
        return self._cached_rename_map

    @staticmethod
    def _canonicalize_with_map(artifact_id: str, rename_map: dict[str, str]) -> str:
        """Resolve an artifact ID to its latest canonical form via the pre-folded rename map."""
        return rename_map.get(artifact_id, artifact_id)

    def canonicalize_id(self, artifact_id: str) -> str:
        """Resolve an artifact ID to the latest canonical identifier."""
        return self._canonicalize_with_map(artifact_id, self._rename_map())

    def resolve_artifact_id(self, artifact_id: str) -> str:
        """Resolve an artifact ID through rename-map then short-form→long-form (GHI #222).

        After rename-map collapse, if the result is a short-form ADR id
        (``ADR-X.Y.Z``) and exactly one graph key starts with ``ADR-X.Y.Z-``,
        return the long form. Ambiguous prefixes return unchanged. Non-ADR
        ids and already-canonical ids pass through.

        Returns:
            The canonical id, expanded to the unique long-form ADR graph key when exactly one
            matches; otherwise the canonical id unchanged.

        """
        canonical = self.canonicalize_id(artifact_id)
        if not canonical.startswith("ADR-"):
            return canonical
        graph = self.get_artifact_graph()
        if canonical in graph:
            return canonical
        prefix = f"{canonical}-"
        matches = [k for k in graph if k.startswith(prefix)]
        if len(matches) == 1:
            return matches[0]
        return canonical

    def get_latest_gate_statuses(self, adr_id: str) -> dict[int, str]:
        """Get the latest recorded gate status for an ADR.

        For each gate number, the most recent `gate_checked` event wins.

        Args:
            adr_id: ADR identifier.

        Returns:
            Mapping of gate number to latest status ("pass"/"fail").

        """
        latest: dict[int, str] = {}
        events = self.read_all()
        rename_map = self._rename_map(events)
        target_id = self._canonicalize_with_map(adr_id, rename_map)

        for event in events:
            if event.event != "gate_checked":
                continue
            if self._canonicalize_with_map(event.id, rename_map) != target_id:
                continue

            gate_value = event.extra.get("gate")
            status = event.extra.get("status")

            gate: int | None = None
            if isinstance(gate_value, int):
                gate = gate_value
            elif isinstance(gate_value, str) and gate_value.isdigit():
                gate = int(gate_value)

            if gate is None or not isinstance(status, str):
                continue

            latest[gate] = status

        return latest

    def get_effective_gate_statuses(self, adr_id: str) -> dict[int, str]:
        """Return gate statuses honoring lifecycle authority for display.

        Identical to `get_latest_gate_statuses` except that within a
        Validated/Completed lifecycle epoch, `gate_checked: fail` events are
        treated as observational noise — lifecycle is the authoritative source
        for validation status (state-doctrine; GHI #392).

        Rules:
        - If the latest `lifecycle_transition` event for the canonical ADR
          places it in `{Completed, Validated}` and no subsequent rollback
          transition fires, any `gate_checked: fail` event after that
          lifecycle event yields `pass` for that gate.
        - A subsequent `lifecycle_transition` away from the validated states
          opens a new epoch — observations within the new epoch apply normally.
        - Pre-validation observations (and ADRs with no lifecycle transition)
          fall through to raw `get_latest_gate_statuses` semantics.

        Use this for display surfaces (`gz adr report`, `gz adr status`).
        Use raw `get_latest_gate_statuses` for prerequisite checks
        (`_attestation_gate_snapshot`) where lifecycle isn't yet validated.

        Returns:
            Mapping of gate number to status, with post-validation ``fail`` observations reported as
            ``pass``.

        """
        events = self.read_all()
        rename_map = self._rename_map(events)
        target_id = self._canonicalize_with_map(adr_id, rename_map)

        validated_states = {"Completed", "Validated"}
        validated_since: str | None = None
        for event in events:
            if event.event != "lifecycle_transition":
                continue
            if self._canonicalize_with_map(event.id, rename_map) != target_id:
                continue
            to_state = event.extra.get("to_state")
            if isinstance(to_state, str) and to_state in validated_states:
                validated_since = event.ts
            else:
                validated_since = None

        latest: dict[int, str] = {}
        for event in events:
            if event.event != "gate_checked":
                continue
            if self._canonicalize_with_map(event.id, rename_map) != target_id:
                continue

            gate_value = event.extra.get("gate")
            status = event.extra.get("status")

            gate: int | None = None
            if isinstance(gate_value, int):
                gate = gate_value
            elif isinstance(gate_value, str) and gate_value.isdigit():
                gate = int(gate_value)

            if gate is None or not isinstance(status, str):
                continue

            if status == "fail" and validated_since is not None and event.ts > validated_since:
                latest[gate] = "pass"
                continue

            latest[gate] = status

        return latest

    def get_post_validation_failed_gates(self, adr_id: str) -> list[int]:
        """Return gates whose latest raw observation is `fail` after validation.

        The display-only effective view (`get_effective_gate_statuses`) smooths
        post-validation `gate_checked: fail` events to `pass` so that lifecycle
        authority is preserved (GHI #392). That smoothing alone, without an
        adjacent surface for the failing observation, hides current evidence
        from the operator (GHI #411 — observation laundering).

        This sidecar names the gates whose raw latest observation diverges from
        the lifecycle-authoritative effective value, so display surfaces can
        annotate the smoothed `pass` with the underlying observation. Returns a
        sorted list of gate ids; empty when there is no laundering to surface.

        Returns:
            Sorted gate numbers whose raw latest status is ``fail`` while the effective status is
            ``pass``; empty when there are none.

        """
        raw = self.get_latest_gate_statuses(adr_id)
        effective = self.get_effective_gate_statuses(adr_id)
        return sorted(
            gate
            for gate, raw_status in raw.items()
            if raw_status == "fail" and effective.get(gate) == "pass"
        )

    @staticmethod
    def _artifact_creation_entry(
        event: LedgerEvent,
        canonical_parent: str | None,
    ) -> dict[str, Any]:
        """Create the initial graph entry for an artifact creation event."""
        entry: dict[str, Any] = {
            "type": event.event.replace("_created", ""),
            "created": event.ts,
            "parent": canonical_parent,
            "children": [],
            "attested": False,
        }
        if event.event == "obpi_created":
            entry["withdrawn"] = False
            entry["withdrawn_reason"] = None
            entry["pipeline_launched"] = False
            entry["latest_receipt_event"] = None
            entry["latest_evidence"] = None
            entry["latest_completion_evidence"] = None
            entry["latest_completion_anchor"] = None
            entry["latest_completion_ts"] = None
            entry["validated"] = False
            entry["ledger_completed"] = False
        if event.event == "adr_created":
            entry["lane"] = event.extra.get("lane")
            entry["closeout_initiated"] = False
            entry["lifecycle_state"] = None
            entry["closeout_by"] = None
            entry["closeout_mode"] = None
            entry["closeout_evidence"] = None
            entry["latest_receipt_event"] = None
            entry["validated"] = False
        return entry

    @classmethod
    def _ensure_artifact_entry(
        cls,
        graph: dict[str, dict[str, Any]],
        event: LedgerEvent,
        canonical_id: str,
        canonical_parent: str | None,
    ) -> None:
        """Create graph node on first creation event for an artifact."""
        creation_events = {
            "prd_created",
            "constitution_created",
            "obpi_created",
            "adr_created",
        }
        if event.event not in creation_events or canonical_id in graph:
            return
        graph[canonical_id] = cls._artifact_creation_entry(event, canonical_parent)

    @staticmethod
    def _record_parent_child_relationship(
        graph: dict[str, dict[str, Any]],
        canonical_parent: str | None,
        canonical_id: str,
    ) -> None:
        """Attach child to parent node if both are represented in the graph."""
        if canonical_parent in {None, ""} or canonical_parent not in graph:
            return
        children = graph[canonical_parent]["children"]
        if canonical_id not in children:
            children.append(canonical_id)

    @staticmethod
    def _apply_adr_created_metadata(
        graph: dict[str, dict[str, Any]],
        canonical_id: str,
        event: LedgerEvent,
    ) -> None:
        if event.event != "adr_created" or canonical_id not in graph:
            return
        graph[canonical_id]["lane"] = event.extra.get("lane", graph[canonical_id].get("lane"))

    @staticmethod
    def _apply_attestation_metadata(
        graph: dict[str, dict[str, Any]],
        canonical_id: str,
        event: LedgerEvent,
    ) -> None:
        if canonical_id not in graph:
            return
        if event.event == "attested":
            graph[canonical_id]["attested"] = True
            graph[canonical_id]["attestation_status"] = event.extra.get("status")
            graph[canonical_id]["attestation_by"] = event.extra.get("by")
            return
        if event.event == "obpi_receipt_emitted":
            evidence = event.extra.get("evidence") or {}
            if isinstance(evidence, dict) and evidence.get("human_attestation"):
                graph[canonical_id]["attested"] = True
                graph[canonical_id]["attestation_status"] = evidence.get(
                    "obpi_completion"
                ) or event.extra.get("obpi_completion")
                graph[canonical_id]["attestation_by"] = event.extra.get("attestor")

    @staticmethod
    def _apply_adr_lifecycle_metadata(
        graph: dict[str, dict[str, Any]],
        canonical_id: str,
        event: LedgerEvent,
    ) -> None:
        """Record an ADR's latest recorded lifecycle state (GHI #1014).

        Reads ``to_state`` whatever the ``content_type`` casing: closeout wrote
        ``adr`` and the state machine writes ``ADR``.
        """
        if event.event != "lifecycle_transition" or canonical_id not in graph:
            return
        if graph[canonical_id].get("type") != "adr":
            return
        to_state = event.extra.get("to_state")
        if isinstance(to_state, str) and to_state:
            graph[canonical_id]["lifecycle_state"] = to_state

    @staticmethod
    def _apply_closeout_metadata(
        graph: dict[str, dict[str, Any]],
        canonical_id: str,
        event: LedgerEvent,
    ) -> None:
        if event.event != "closeout_initiated" or canonical_id not in graph:
            return
        graph[canonical_id]["closeout_initiated"] = True
        graph[canonical_id]["closeout_by"] = event.extra.get("by")
        graph[canonical_id]["closeout_mode"] = event.extra.get("mode")
        graph[canonical_id]["closeout_evidence"] = event.extra.get("evidence")

    @staticmethod
    def _apply_audit_receipt_metadata(
        graph: dict[str, dict[str, Any]],
        canonical_id: str,
        event: LedgerEvent,
    ) -> None:
        if event.event != "audit_receipt_emitted" or canonical_id not in graph:
            return
        receipt_event = event.extra.get("receipt_event")
        graph[canonical_id]["latest_receipt_event"] = receipt_event
        evidence = event.extra.get("evidence")
        adr_completion = evidence.get("adr_completion") if isinstance(evidence, dict) else None
        if receipt_event == "validated" and adr_completion != "not_completed":
            graph[canonical_id]["validated"] = True
        if isinstance(receipt_event, str) and receipt_event in _AUDIT_HUMAN_ATTESTATION_EVENTS:
            graph[canonical_id]["attested"] = True
            evidence_dict = evidence if isinstance(evidence, dict) else {}
            graph[canonical_id]["attestation_status"] = (
                evidence_dict.get("attestation_text") or receipt_event
            )
            graph[canonical_id]["attestation_by"] = event.extra.get("attestor")

    @staticmethod
    def _apply_obpi_receipt_metadata(
        graph: dict[str, dict[str, Any]],
        canonical_id: str,
        event: LedgerEvent,
    ) -> None:
        if event.event != "obpi_receipt_emitted" or canonical_id not in graph:
            return
        if graph[canonical_id].get("type") != "obpi":
            return
        receipt_event = event.extra.get("receipt_event")
        graph[canonical_id]["latest_receipt_event"] = receipt_event
        evidence = event.extra.get("evidence")
        if isinstance(evidence, dict):
            graph[canonical_id]["latest_evidence"] = dict(evidence)
        if receipt_event == "completed":
            graph[canonical_id]["latest_completion_evidence"] = dict(evidence or {})
            graph[canonical_id]["latest_completion_anchor"] = _normalize_anchor(
                event.extra.get("anchor")
            )
            graph[canonical_id]["latest_completion_ts"] = event.ts

        obpi_completion = event.extra.get("obpi_completion")
        if obpi_completion:
            graph[canonical_id]["obpi_completion"] = obpi_completion
            if obpi_completion in {"completed", "attested_completed"}:
                graph[canonical_id]["ledger_completed"] = True
                graph[canonical_id]["repudiated"] = False
                graph[canonical_id]["repudiated_reason"] = None

        if receipt_event == "validated":
            graph[canonical_id]["validated"] = True

    @staticmethod
    def _apply_pipeline_launched_metadata(
        graph: dict[str, dict[str, Any]],
        canonical_id: str,
        event: LedgerEvent,
    ) -> None:
        """Mark an OBPI in-flight when its pipeline launches (GHI #646).

        ``gz obpi pipeline`` emits ``pipeline_launched`` at Stage 1. That launch
        IS the ``in_progress`` transition; recording it on the graph node lets
        ``_derive_obpi_runtime_state`` resolve ``in_progress`` (-> frontmatter
        ``Active``) for a launched-but-unevidenced OBPI, so ``frontmatter
        reconcile`` renders & keeps Active instead of reverting it to Draft.
        """
        if event.event != "pipeline_launched" or canonical_id not in graph:
            return
        if graph[canonical_id].get("type") != "obpi":
            return
        graph[canonical_id]["pipeline_launched"] = True

    @staticmethod
    def _apply_obpi_withdrawn_metadata(
        graph: dict[str, dict[str, Any]],
        canonical_id: str,
        event: LedgerEvent,
    ) -> None:
        if event.event not in {"obpi_withdrawn", "legacy_unit_withdrawn"}:
            return
        if canonical_id not in graph:
            return
        if graph[canonical_id].get("type") != "obpi":
            return
        graph[canonical_id]["withdrawn"] = True
        graph[canonical_id]["withdrawn_reason"] = event.extra.get("reason")

    @staticmethod
    def _apply_obpi_parked_metadata(
        graph: dict[str, dict[str, Any]],
        canonical_id: str,
        event: LedgerEvent,
    ) -> None:
        """Set/clear the reversible ``parked`` flag (GHI #584).

        Unlike ``withdrawn``, park is two-way: ``obpi_unparked`` clears it when
        the parent ADR is re-promoted, so the graph reflects the net of the
        append-only sequence rather than a one-way latch.
        """
        if event.event not in {"obpi_parked", "obpi_unparked"} or canonical_id not in graph:
            return
        if graph[canonical_id].get("type") != "obpi":
            return
        if event.event == "obpi_parked":
            graph[canonical_id]["parked"] = True
            graph[canonical_id]["parked_to"] = event.extra.get("parked_to")
        else:
            graph[canonical_id]["parked"] = False
            graph[canonical_id]["parked_to"] = None

    @staticmethod
    def _apply_obpi_operator_block_metadata(
        graph: dict[str, dict[str, Any]],
        canonical_id: str,
        event: LedgerEvent,
    ) -> None:
        """Set/clear the reversible ``blocked_on_operator`` flag (GHI #887).

        Two-way like ``parked`` and unlike ``withdrawn``: ``obpi_unblocked``
        clears it, so the graph reflects the net of the append-only sequence
        rather than a one-way latch. Carries the awaited action as well as the
        reason — a node that says it is blocked without saying what a human owes
        moves the stall instead of surfacing it.
        """
        if event.event not in {"obpi_blocked_on_operator", "obpi_unblocked"}:
            return
        if canonical_id not in graph or graph[canonical_id].get("type") != "obpi":
            return
        if event.event == "obpi_blocked_on_operator":
            graph[canonical_id]["blocked_on_operator"] = True
            graph[canonical_id]["blocked_reason"] = event.extra.get("reason")
            graph[canonical_id]["blocked_next_action"] = event.extra.get("next_operator_action")
        else:
            graph[canonical_id]["blocked_on_operator"] = False
            graph[canonical_id]["blocked_reason"] = None
            graph[canonical_id]["blocked_next_action"] = None

    @staticmethod
    def _apply_obpi_superseded_metadata(
        graph: dict[str, dict[str, Any]],
        canonical_id: str,
        event: LedgerEvent,
    ) -> None:
        if event.event != "obpi_superseded" or canonical_id not in graph:
            return
        if graph[canonical_id].get("type") != "obpi":
            return
        graph[canonical_id]["superseded"] = True
        graph[canonical_id]["superseded_by"] = event.extra.get("superseded_by")

    @staticmethod
    def _apply_obpi_completion_repudiated_metadata(
        graph: dict[str, dict[str, Any]],
        canonical_id: str,
        event: LedgerEvent,
    ) -> None:
        if event.event != "obpi_completion_repudiated" or canonical_id not in graph:
            return
        if graph[canonical_id].get("type") != "obpi":
            return
        graph[canonical_id]["ledger_completed"] = False
        graph[canonical_id]["repudiated"] = True
        graph[canonical_id]["repudiated_reason"] = event.extra.get("reason")

    @classmethod
    def _apply_graph_event_metadata(
        cls,
        graph: dict[str, dict[str, Any]],
        canonical_id: str,
        event: LedgerEvent,
    ) -> None:
        """Apply non-creation metadata for a ledger event."""
        cls._apply_adr_created_metadata(graph, canonical_id, event)
        cls._apply_attestation_metadata(graph, canonical_id, event)
        cls._apply_closeout_metadata(graph, canonical_id, event)
        cls._apply_adr_lifecycle_metadata(graph, canonical_id, event)
        cls._apply_audit_receipt_metadata(graph, canonical_id, event)
        cls._apply_obpi_receipt_metadata(graph, canonical_id, event)
        cls._apply_pipeline_launched_metadata(graph, canonical_id, event)
        cls._apply_obpi_withdrawn_metadata(graph, canonical_id, event)
        cls._apply_obpi_parked_metadata(graph, canonical_id, event)
        cls._apply_obpi_operator_block_metadata(graph, canonical_id, event)
        cls._apply_obpi_superseded_metadata(graph, canonical_id, event)
        cls._apply_obpi_completion_repudiated_metadata(graph, canonical_id, event)

    @staticmethod
    def _resolve_short_form_parents(graph: dict[str, dict[str, Any]]) -> None:
        """Rewrite short-form ADR parents to canonical long-form (GHI #222).

        When a node's ``parent`` is set to a short-form id like ``ADR-0.0.17``
        but the actual parent is registered in the graph as
        ``ADR-0.0.17-adr-taxonomy-mechanical``, rewrite the parent reference
        to the long form and reattach the parent→child relationship. Only
        applied when the short form has exactly one long-form candidate —
        ambiguous prefixes are left unchanged.
        """
        graph_keys = set(graph.keys())
        for canonical_id, info in graph.items():
            parent = info.get("parent")
            if not parent or not parent.startswith("ADR-") or parent in graph_keys:
                continue
            prefix = f"{parent}-"
            matches = [k for k in graph_keys if k.startswith(prefix)]
            if len(matches) != 1:
                continue
            resolved = matches[0]
            info["parent"] = resolved
            children = graph[resolved]["children"]
            if canonical_id not in children:
                children.append(canonical_id)

    def get_artifact_graph(self) -> dict[str, dict[str, Any]]:
        """Build a graph of artifacts and their relationships.

        Returns:
            Dictionary mapping artifact IDs to their info and relationships.
            Results are cached for the lifetime of this Ledger instance.

        """
        if self._cached_graph is not None:
            return self._cached_graph

        graph: dict[str, dict[str, Any]] = {}
        # State derivation reads the NETTED stream (``read_all``); the replay
        # manifest below stays over the RAW history, because replay fidelity is
        # a claim about what the ledger CONTAINS, not what it currently asserts.
        history = self.read_history()
        events = self.read_all()
        rename_map = self._rename_map(events)

        for event in events:
            canonical_id = self._canonicalize_with_map(event.id, rename_map)
            canonical_parent = (
                self._canonicalize_with_map(event.parent, rename_map)
                if event.parent not in {None, ""}
                else None
            )

            self._ensure_artifact_entry(graph, event, canonical_id, canonical_parent)
            self._record_parent_child_relationship(graph, canonical_parent, canonical_id)
            self._apply_graph_event_metadata(graph, canonical_id, event)

        self._resolve_short_form_parents(graph)

        self._replay_manifest = LedgerReplayManifest(
            event_types=frozenset(event.event for event in history),
            latest_ts=max((event.ts for event in history), default=None),
            event_count=len(history),
        )
        self._cached_graph = graph
        return graph

    def get_replay_manifest(self) -> LedgerReplayManifest:
        """Return the manifest of the single ``get_artifact_graph`` replay pass.

        Building the graph is the single replay; this returns the manifest
        captured during it (no second ``read_all``). Consumed by the ontology
        corpus projection for its rebuild-fidelity self-report.

        Returns:
            The manifest captured during the graph replay, or an empty ``LedgerReplayManifest`` when
            none was captured.

        """
        self.get_artifact_graph()
        return self._replay_manifest or LedgerReplayManifest()

    def get_pending_attestations(self) -> list[str]:
        """Get artifact IDs that need attestation.

        Returns:
            List of artifact IDs without attestation events.

        """
        graph = self.get_artifact_graph()
        return [
            artifact_id
            for artifact_id, info in graph.items()
            if info["type"] == "adr" and not info["attested"]
        ]

    @staticmethod
    def canonical_attestation_term(status: str | None) -> str | None:
        """Map internal attestation token to canonical display term."""
        if status is None:
            return None
        return ATTESTATION_CANONICAL_TERMS.get(status, status)

    @classmethod
    def derive_adr_semantics(cls, info: dict[str, Any]) -> dict[str, Any]:
        """Derive canonical lifecycle and closeout-phase semantics for ADR status surfaces."""
        attestation_status = info.get("attestation_status")
        validated = bool(info.get("validated"))
        closeout_initiated = bool(info.get("closeout_initiated"))

        if validated:
            lifecycle_status = "Validated"
            closeout_phase = "validated"
        elif attestation_status == "dropped":
            lifecycle_status = "Abandoned"
            closeout_phase = "attested"
        elif attestation_status in {"completed", "partial"}:
            lifecycle_status = "Completed"
            closeout_phase = "attested"
        elif closeout_initiated:
            lifecycle_status = (
                "Accepted" if info.get("lifecycle_state") == "Accepted" else "Pending"
            )
            closeout_phase = "closeout_initiated"
        else:
            # Accepted = OBPI work has started on the ADR (GHI #1014).
            lifecycle_status = (
                "Accepted" if info.get("lifecycle_state") == "Accepted" else "Pending"
            )
            closeout_phase = "pre_closeout"

        return {
            "lifecycle_status": lifecycle_status,
            "closeout_phase": closeout_phase,
            "attestation_term": cls.canonical_attestation_term(
                attestation_status if isinstance(attestation_status, str) else None
            ),
        }


# ---------------------------------------------------------------------------
# Re-exports: keep ``from gzkit.ledger import X`` working for all consumers.
# These imports run AFTER LedgerEvent, Ledger, and constants are defined,
# which breaks the circular-import chain (the sub-modules only need names
# that are already bound above).
# ---------------------------------------------------------------------------


def read_corrected_rows(
    ledger_path: Path,
    *,
    stream: Literal["live", "evidence"] = "live",
) -> list[dict[str, Any]]:
    """Read the ledger as TOLERANT raw dicts, with corrections applied.

    The counterpart to :meth:`Ledger.read_history` for readers that must not
    raise. ``Ledger`` validates every row through :class:`LedgerEvent`, so one
    malformed line aborts the whole read — correct for a governance command, and
    wrong inside a pipeline gate or a commit hook, where an exception blocks all
    work rather than reporting a finding. These readers therefore parse the JSONL
    themselves and skip what will not decode.

    Parsing it themselves is also exactly how they missed corrections: making
    ``Ledger.read_all()`` correction-aware reached every caller of ``Ledger`` and
    none of the direct-JSONL readers, so a voided ``brief_reconciled`` receipt
    went on opening Stage 2 and satisfying Stage 5 (GHI #611). This function
    exists so the tolerant path is corrected by construction rather than by each
    author remembering — the same reason the strict default was flipped.

    ``stream`` selects the same two readings :meth:`Ledger.read_all` and
    :meth:`Ledger.read_evidence` select, over the flattened dict shape.

    Returns:
        The decodable rows with corrections applied, as the live or evidence stream per ``stream``;
        an empty list when the ledger file does not exist.

    """
    if not ledger_path.is_file():
        return []
    rows: list[dict[str, Any]] = []
    for raw in ledger_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not raw.strip():
            continue
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            rows.append(parsed)
    return live_events(rows) if stream == "live" else evidence_events(rows)


from gzkit.ledger_events import (  # noqa: E402, F401
    adr_created_event,
    adr_eval_completed_event,
    adr_evaluation_event,
    artifact_edited_event,
    artifact_renamed_event,
    attested_event,
    audit_generated_event,
    audit_receipt_emitted_event,
    closeout_initiated_event,
    constitution_created_event,
    gate_checked_event,
    ledger_event_corrected_event,
    legacy_unit_withdrawn_event,
    lifecycle_transition_event,
    obpi_blocked_on_operator_event,
    obpi_completion_repudiated_event,
    obpi_completion_uncovered_accept_event,
    obpi_created_event,
    obpi_receipt_emitted_event,
    obpi_superseded_event,
    obpi_unblocked_event,
    obpi_withdrawn_event,
    pipeline_launched_event,
    pipeline_marker_purged_event,
    pipeline_stage_transition_event,
    prd_created_event,
    project_init_event,
    stage2_dispatch_recorded_event,
    stage2_single_driver_declared_event,
)
from gzkit.ledger_proof import (  # noqa: E402, F401
    normalize_req_proof_inputs,
    summarize_req_proof_inputs,
)
from gzkit.ledger_semantics import (  # noqa: E402, F401
    _normalize_anchor,
    derive_obpi_semantics,
)
