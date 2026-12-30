"""``gz catalog edit``: one field of an admitted record, changed on the record (REQ-0024).

RP-0005's rulings of 2026-10-31 name the verb and its one event, `catalog_edited`: the record,
the field, the content before and after, who made the edit and who approved it. The editable
fields are a closed list; every other field is refused, naming the route that changes it. An
edit to a requirement's statement or criteria is a clarification with the obligation
unchanged: it raises the counter, the field stored as `revision`, by one and resets neither
proof nor the rework count. A changed obligation is a new requirement that supersedes the
old.

As admission does, the verb books first and then writes the record, inside the ledger's one
lock. A locked record is refused before anything else is read of the edit (REQ-0025). The
catalog as it would stand is read through every check `gz validate --catalog` runs, so an edit
the check would refuse is refused with its finding.

``--resume`` finishes an edit booked whose store write failed, and books its finish alone
(REQ-0023, REQ-0028). It
writes the booked form over the form the edit was booked on, reports completion when the store
holds the booked form already, and overwrites no other. A value that only converts to one of the
two is another value, and an id the store holds twice is refused.
"""

from typing import TYPE_CHECKING, Any, NoReturn

from pydantic import ValidationError as PydanticValidationError

from gzkit.catalog_ledger import (
    EDITABLE,
    BookedForm,
    CatalogEdit,
    CatalogLedgerError,
    RecordLockedError,
    book_edit,
    book_resume,
    booked_forms,
    edited_fields,
    form_gaps,
    refuse_locked,
)
from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.catalog import read_catalog
from gzkit.commands.catalog_intake import (
    altered_records,
    broken_files,
    held_twice,
    refuse_unfinished,
    resolve_booked,
)
from gzkit.commands.catalog_req import read_criteria
from gzkit.commands.common import ensure_initialized, get_project_root
from gzkit.core.exceptions import PolicyBreachError, ResourceNotFoundError, ValidationError
from gzkit.governance.trust_audits.catalog import (
    catalog_findings,
    ledger_findings,
    structure_findings,
)
from gzkit.ledger import Ledger
from gzkit.models.catalog import Catalog, CatalogReq, Outcome, RepairReq
from gzkit.models.catalog_store import StoreWriteError, set_record_fields, stored_entries

if TYPE_CHECKING:
    from pathlib import Path


type _Record = Outcome | CatalogReq | RepairReq

_FIXED = "No verb changes it: it is fixed when the record is admitted."
_RECODED = (
    "No verb changes it: an outcome in the wrong capability is withdrawn and admitted again "
    "under a new code."
)
_COUNTER = "It rises by one with an edit to the statement or criteria, and is never set."
_CATALOG_SUCCESSOR = (
    "A changed obligation is a new requirement: admit it with `uv run gz catalog req "
    "--supersedes <REQ-id>`."
)
_REPAIR_SUCCESSOR = (
    "A changed obligation is a new requirement: write it with `uv run gz wp req new <WP-id> "
    "--supersedes <REQ-id>`."
)

#: Every other field of each model, and the route that changes it or that none does.
ROUTES: dict[type[_Record], dict[str, str]] = {
    Outcome: {
        "id": _FIXED,
        "code": _RECODED,
        "capability": _RECODED,
        "source": _FIXED,
        "specification": "The operator's approval writes it: `uv run gz catalog approve`.",
        "retired": "A withdrawal sets it: `gz catalog withdraw`.",
    },
    CatalogReq: {
        "id": _FIXED,
        "specialization": _FIXED,
        "supersedes": _FIXED,
        "kind": _CATALOG_SUCCESSOR,
        "revision": _COUNTER,
    },
    RepairReq: {
        "id": _FIXED,
        "specialization": _FIXED,
        "supersedes": _FIXED,
        "kind": _REPAIR_SUCCESSOR,
        "revision": _COUNTER,
        "held_on": _REPAIR_SUCCESSOR,
        "problem_report": _REPAIR_SUCCESSOR,
    },
}

_LISTS = frozenset({"modules", "depends_on", "governed_by", "derives_from", "applies_to"})
_SWITCHES = frozenset({"user_facing", "significant"})
_TRUTH = {"true": True, "false": False}
_RULED = "REQ-0024 rules the edit of a catalog record."
_UNWRITTEN = "Nothing was booked or written."
_RECOVER = (
    "Nothing was booked or written; correct the call and re-run `uv run gz catalog edit "
    "<OUT-id|REQ-id> --field <field> --value <content> --editor <who> --approver <who>`."
)


def _refuse(failed: str, why: str, recover: str = _RECOVER) -> NoReturn:
    msg = f"{failed} {why} {recover}"
    raise PolicyBreachError(msg)


def _held(catalog: Catalog, name: str) -> _Record:
    """Find the outcome or requirement a name keys, by its id or its short form."""
    outcome = catalog.outcome_named(name)
    if outcome is not None:
        return outcome
    records = {req.id: req for req in catalog.reqs}
    named = resolve_booked(records, name)
    if named is None:
        msg = (
            f"{name!r} is no outcome or requirement data/catalog/ holds. Name one by its OUT- "
            "or REQ- id or its short form, then re-run `uv run gz catalog edit`."
        )
        raise ResourceNotFoundError(msg)
    return records[named]


def _check_editable(held: _Record, field: str) -> None:
    editable = EDITABLE[type(held)]
    if field in editable:
        return
    route = ROUTES[type(held)].get(field)
    failed = (
        f"{held.id} has no field {field!r}."
        if route is None
        else f"{held.id}'s {field} is not edited. {route}"
    )
    _refuse(failed, f"The editable fields are {', '.join(editable)} (REQ-0024).")


def _content(field: str, values: list[str]) -> object:
    """Read the values as the field holds them; no value is a cleared field.

    Returns:
        A list for a list field, a truth value for a switch, else the one text or None.

    """
    if field == "criteria":
        return [
            c.model_dump(mode="json")
            for c in read_criteria(values, flag="--value", recover=_RECOVER)
        ]
    if field in _LISTS:
        return values
    if len(values) > 1:
        _refuse(f"--value is given {len(values)} times.", f"{field} holds one value.")
    if not values:
        return None
    if field not in _SWITCHES:
        return values[0]
    if values[0] not in _TRUTH:
        _refuse(f"--value {values[0]!r} is not true or false.", f"{field} is one or the other.")
    return _TRUTH[values[0]]


def _edited(held: _Record, changes: dict[str, object]) -> _Record:
    try:
        return type(held).model_validate(held.model_dump(mode="json") | changes)
    except PydanticValidationError as exc:
        detail = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors())
        _refuse(f"{detail}.", "The record's shape is ruled in requirements model § 12 and § 13.6.")


def _staged(catalog: Catalog, edited: _Record) -> Catalog:
    if isinstance(edited, Outcome):
        outcomes = tuple(edited if o.id == edited.id else o for o in catalog.outcomes)
        return catalog.model_copy(update={"outcomes": outcomes})
    reqs = tuple(edited if req.id == edited.id else req for req in catalog.reqs)
    return catalog.model_copy(update={"reqs": reqs})


#: The lists of edges, where only an entry added can break a rule.
_EDGES = ("depends_on", "governed_by", "derives_from")

#: What leaves a record out of every message that names several, by record model.
_SILENT: dict[type[_Record], dict[str, object]] = {
    Outcome: {"depends_on": (), "governed_by": (), "user_facing": False},
    CatalogReq: {"derives_from": (), "significant": False, "decided_by": None, "kind": "SUPPORT"},
    RepairReq: {},
}


def _before_the_edit(held: _Record, edited: _Record, field: str) -> tuple[_Record, _Record]:
    """Return the record as it stood, less any edge the edit drops, and as if it broke no rule.

    One message may name several records, so a cure shortens it. What the edit does not cause
    reads the same beside one of these two: a finding the record keeps, or one of others alone.

    Returns:
        The record under each of the two readings.

    """
    entries = getattr(held, field)
    kept = tuple(e for e in getattr(edited, field) if e in entries) if field in _EDGES else entries
    return held.model_copy(update={field: kept}), held.model_copy(update=_SILENT[type(held)])


def _check_caused(
    root: Path, ledger: Ledger, catalog: Catalog, edit: tuple[_Record, _Record, str]
) -> None:
    """Refuse an edit for a finding it causes, and never for one that already stands (REQ-0024).

    Raises:
        PolicyBreachError: The edit causes a finding, or the store differs from the ledger or
            breaks a structure rule, so the edit cannot be judged.

    """
    if standing := structure_findings(root, catalog) + ledger_findings(catalog, ledger):
        msg = (
            "No edit is judged while data/catalog/ breaks a structure rule or differs from the "
            "ledger: "
            + " ".join(finding.message for finding in standing)
            + " Nothing was booked or written. Bring each record named to the content the "
            "ledger holds by the step named for it, and correct any other file named; once `uv "
            "run gz validate --catalog` names none of these, re-run the edit."
        )
        raise PolicyBreachError(msg)
    held, edited, field = edit
    findings = catalog_findings(root, _staged(catalog, edited), staged=True)
    if not findings:
        return
    stood = {
        finding.message
        for before in _before_the_edit(held, edited, field)
        for finding in catalog_findings(root, _staged(catalog, before), staged=True)
    }
    if caused := [finding.message for finding in findings if finding.message not in stood]:
        _refuse(" ".join(caused), "The catalog's rules refuse the edit (`gz validate --catalog`).")


def _refuse_unwritten(name: str, exc: Exception) -> NoReturn:
    """Say that a booked edit's store write failed, and what finishes it (REQ-0023)."""
    msg = (
        f"The edit is booked on the ledger, and the store write failed ({exc}). Never edit "
        f"again to finish it: `uv run gz catalog edit {name} --resume` writes the booked form "
        "or stops."
    )
    raise PolicyBreachError(msg) from exc


def _refuse_missing(name: str, record: dict[str, Any]) -> NoReturn:
    """Name the resume that restores a record the store lacks, by its kind."""
    restore = f"catalog admit --resume {name}"
    if "specialization" in record:
        repair = record["specialization"] == "repair"
        held_on = f"wp req new {record.get('held_on')} --resume {name}"
        restore = held_on if repair else f"catalog req --resume {name}"
    msg = (
        f"The store lacks {name} altogether, so there is no edit of it to finish. Nothing was "
        f"written; `uv run gz {restore}` restores it in its last booked form, the edit included."
    )
    raise PolicyBreachError(msg)


def _booked_edit(
    root: Path, reading: Ledger, record: str, stored: list[dict[str, Any]]
) -> tuple[str, BookedForm]:
    """Find the booked edit a resume names, or refuse: no edit is booked, or the record is gone."""
    forms = booked_forms(reading)
    name = resolve_booked([*(entry["id"] for entry in stored), *forms], record)
    if name is None:
        name = _held(read_catalog(root), record).id
    form = forms.get(name)
    if form is not None and name not in {entry["id"] for entry in stored}:
        read_catalog(root)
        _refuse_missing(name, form.record)
    if form is None or form.before_edit is None:
        msg = f"{name} has no edit on the ledger; only a booked edit is resumed."
        raise PolicyBreachError(msg)
    return name, form


def _refuse_other_value(root: Path, reading: Ledger, name: str, *, resumable: bool) -> None:
    """Refuse a resume over another value, a record held twice or a file failing its schema."""
    stops = (
        held_twice(stored_entries(root), {name})
        if resumable
        else altered_records(root, reading, {name})
    )
    if not stops:
        read_catalog(root)
        stops = broken_files(root)
    if stops:
        msg = f"The edit of {name} is not finished: {stops} Nothing was written."
        raise PolicyBreachError(msg)


def _resume_edit(record: str, *, as_json: bool) -> None:
    """Write a booked edit the store lacks, over the form it was booked on, and book its finish."""
    config = ensure_initialized()
    root = get_project_root()
    ledger = Ledger(root / config.paths.ledger)
    named: list[str] = []
    written: list[str] = []

    def resume(reading: Ledger) -> tuple[list[str], list[str]]:
        # The entries are read before any model reads the catalog, so one none reads is named.
        stored = stored_entries(root)
        name, form = _booked_edit(root, reading, record, stored)
        named.append(name)
        entries = [entry for entry in stored if entry["id"] == name]
        gap = next(iter(form_gaps(entries, reading)), None)
        _refuse_other_value(root, reading, name, resumable=gap is None or gap.edit_unwritten)
        if gap is None:
            return [], named
        kind = "outcomes" if gap.model is Outcome else "reqs"
        try:
            fields = {f: form.record.get(f) for f in gap.fields}
            held = {f: entries[0].get(f) for f in fields}
            set_record_fields(root, kind, name, fields, read=held, ledger=reading)
        except (OSError, StoreWriteError) as exc:
            _refuse_unwritten(name, exc)
        written.extend(gap.fields)
        return named, named

    finished = book_resume(ledger, resume, root)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit({"record": named[0], "written": written, "finished": finished})
        return
    fmt.emit(
        f"Wrote {named[0]}'s {', '.join(written)} as last booked; its finish is booked."
        if written
        else f"{named[0]} was written as booked already; its finish is booked now."
        if finished
        else f"{named[0]}'s newest edit is finished; nothing to write."
    )


def catalog_edit_cmd(
    *,
    record: str,
    field: str | None,
    values: list[str],
    clear: bool,
    editor: str | None,
    approver: str | None,
    as_json: bool,
    resume: bool = False,
) -> None:
    """Edit one field of an admitted record, or with ``resume`` finish an edit (REQ-0024).

    A resume takes no other flag, writes a booked edit whose store write failed, and books
    nothing (REQ-0023).

    Raises:
        ValidationError: A resume carries another flag, or an edit lacks one.

    """
    if resume:
        if field is not None or values or clear or editor is not None or approver is not None:
            msg = "--resume takes no other flag; re-run `uv run gz catalog edit <id> --resume`."
            raise ValidationError(msg)
        _resume_edit(record, as_json=as_json)
        return
    flags = (("--field", field), ("--editor", editor), ("--approver", approver))
    if missing := [flag for flag, value in flags if value is None]:
        msg = f"An edit needs {', '.join(missing)}. {_RECOVER}"
        raise ValidationError(msg)
    if bool(values) == clear:
        msg = f"An edit takes --value, or --clear in its place. {_RECOVER}"
        raise ValidationError(msg)
    _edit(record, str(field), values, str(editor), str(approver), as_json=as_json)


def _edit(
    record: str, field: str, values: list[str], editor: str, approver: str, *, as_json: bool
) -> None:
    """Edit one field of an admitted outcome or requirement, on the record (REQ-0024).

    ``values`` are the field's new content, one per entry of a list field and
    `<state>|<outcome>|<evidence>` per criterion; none empties a list or optional field. A
    refusal exits 3 and books and writes nothing; a store write that fails after
    the booking exits 3 too, naming the record; a record the store does not hold
    exits 1.
    """
    config = ensure_initialized()
    root = get_project_root()
    ledger = Ledger(root / config.paths.ledger)
    written: list[dict[str, object]] = []
    held_before: list[dict[str, object]] = []

    def prepare(reading: Ledger) -> CatalogEdit:
        catalog = read_catalog(root)
        refuse_unfinished(catalog, reading)
        held = _held(catalog, record)
        content = values[0] if len(values) == 1 else None
        refuse_locked(reading, catalog, held.id, field, content)
        _check_editable(held, field)
        before = held.model_dump(mode="json")
        changes = edited_fields(before, field, _content(field, values))
        edited = _edited(held, changes)
        staged = _staged(catalog, edited)
        _check_caused(root, reading, catalog, (held, edited, field))
        after = edited.model_dump(mode="json")
        written.append({name: after[name] for name in changes})
        held_before.append({name: before[name] for name in changes})
        return CatalogEdit(staged, held.id, field, before[field], after[field], editor, approver)

    def write(edit: CatalogEdit) -> None:
        kind = "outcomes" if edit.staged.outcome_named(edit.subject) else "reqs"
        try:
            set_record_fields(
                root, kind, edit.subject, written[0], read=held_before[0], ledger=ledger
            )
        except (OSError, StoreWriteError) as exc:
            _refuse_unwritten(edit.subject, exc)

    try:
        booked = book_edit(ledger, prepare, then=write)
    except RecordLockedError as exc:
        _refuse(str(exc), _RULED, _UNWRITTEN)
    except CatalogLedgerError as exc:
        _refuse(str(exc), _RULED)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit(booked)
        return
    counter = written[0].get("revision")
    raised = f"; its counter is now {counter}" if counter is not None else ""
    fmt.emit(f"Edited {booked.subject}'s {booked.field}{raised}.")
