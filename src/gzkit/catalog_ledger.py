"""The requirements catalog's Layer-2 writers (RP-0003).

`docs/governance/RP-0003-requirements-store.md` § The events: an outcome's
delivery status and a REQ's proof live only in the ledger (decisions 3 and 4 of
`docs/governance/ieee/requirements-model.md`), and each is booked by one library
function here, which the `gz catalog` verbs call (RP-0011 Path 1, 2026-12-20).

The lifecycle is requirements model § 13.6 correction 4's: `queued → designing →
specified → verified → validated → released`, with `blocked`, `deferred` and the
terminal `withdrawn`. The grammar is the operator's "Return-to-origin (Rec.)"
selection of 2026-10-22: forward one step; `blocked` or `deferred` entered from
`queued` through `verified`; leaving one returns only to its origin. `from_state` is
read from the ledger, never taken from the caller. Each state has one writer:

- `queued`, the intake, by the admission (null to `queued`, the first admission only;
  operator, 2026-12-20);
- `designing` and the side states, by `record_outcome_transition`; `designing` again from any
  state but `withdrawn`, by a reopening, `book_reopening` (REQ-0026);
- `specified`, by the specification approval, which books the move citing itself
  (contract § Rulings of 2026-12-17);
- `verified` with the work path (operator, 2026-12-20: "Defer verified to Path
  3"); `validated` never, being derived (§ 13.6 correction 2); `released` with the
  release path; `withdrawn`, terminal, by a withdrawal, `book_withdrawal` (REQ-0027).

Admission books before it writes: the intake carries the outcome record and the REQ ids
admitted with it, and each REQ's `catalog_req_admitted` carries its record, so the
authorized admission is durable before either store changes, and a recovery restores
exactly it or stops (operator, 2026-12-20). The composers here return the events to
book and write nothing; the verb books them under the ledger's one lock.

A record's last booked form is its start, as changed since by the recorded acts of the
catalog's own verbs: an edit, a specification approval, a withdrawal (REQ-0024). Its start
is its admission or, for a repair requirement, its `repair_req_started`. `booked_forms`
replays it, and `gz validate --catalog` reads every stored record against it.

Every act that writes a file is followed by its finish, `catalog_write_finished`, booked under
the same lock once the files are in place, or by the resume that finished it (REQ-0028).

What is bound is locked (REQ-0025): `edit_lock` reads from the ledger's rows what refuses an
edit, for the verb as the ledger stands and for the check as it stood at each edit's own row.

The files whose records no other event carries whole, capabilities, orders, work packages and
return to service packages, are saved here too: each save books `catalog_file_saved`, a
fingerprint per field, and leaves standing the fingerprint of a field it found changed outside
`gz` (REQ-0032).

Every writer takes the parsed catalog and the ledger as parameters, so the caller
decides which project it acts on.
"""

import hashlib
import json
from typing import TYPE_CHECKING, Any, Literal, NamedTuple, get_args

from gzkit.config import GzkitConfig
from gzkit.core.domain.identifiers import package_short
from gzkit.events import (
    CatalogEditedEvent,
    CatalogFileSavedEvent,
    CatalogReqAdmittedEvent,
    CatalogWriteFinishedEvent,
    LifecycleState,
    OutcomeSpecificationApprovedEvent,
    OutcomeState,
    OutcomeTransitionedEvent,
    RepairReqStartAcceptedEvent,
    RepairReqStartedEvent,
    ReqProofRecordedEvent,
    ReqVerdict,
    SideState,
)
from gzkit.ledger import Ledger
from gzkit.ledger_corrections import CORRECTION_EVENT, evidence_events
from gzkit.models.catalog import (
    CATALOG_FILES,
    Catalog,
    CatalogReq,
    Outcome,
    RepairReq,
    load_catalog,
)
from gzkit.models.catalog_store import swap_in
from gzkit.registries import load_registry

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Mapping, Sequence
    from pathlib import Path

    from gzkit.ledger import LedgerEvent

LIFECYCLE: tuple[str, ...] = get_args(LifecycleState)
SIDE_STATES: tuple[str, ...] = get_args(SideState)
VERDICTS: tuple[str, ...] = get_args(ReqVerdict)

#: The last lifecycle state a side state may be entered from.
_LAST_SIDE_ENTRY = LIFECYCLE.index("verified")

#: Where each state not booked by `record_outcome_transition` is booked, or why none is.
_BOOKED_ELSEWHERE = {
    "queued": "by the admission, `gz catalog admit`",
    "specified": "by the specification approval, `gz catalog approve` (§ 13.6 correction 2)",
    "verified": "with the work path, Path 3 (operator, 2026-12-20)",
    "validated": "never: it is derived (§ 13.6 correction 2)",
    "released": "by the release record, with the release path",
    "withdrawn": "by the withdrawal, `gz catalog withdraw` (REQ-0027)",
}

#: The states an approval is booked from: a first approval from `designing`, a renewal after.
_APPROVABLE = ("designing", "specified", "verified")

#: The states an outcome takes a REQ in (operator, 2026-12-20: an outcome may enter `queued`
#: with no REQs, approval requiring at least one).
_ADMITS_REQS = ("queued", "designing", "specified", "verified", *SIDE_STATES)


class CatalogLedgerError(ValueError):
    """A catalog event the ruled grammar refuses; nothing was written."""


class RecordLockedError(CatalogLedgerError):
    """An edit the lock refuses, which no other call of the edit would pass (REQ-0025)."""


class AdmissionGap(NamedTuple):
    """An admission the ledger booked whose store write did not finish.

    An admission is finished once every id it authorized stands in the store. While it is
    not, ``missing`` are the ids the store lacks, ``divergent`` the ids it holds in another
    form than last booked, and ``unestablished`` the REQ ids the intake authorized with no
    admitted record to restore them from; either of the last two stops a recovery.
    """

    outcome: str
    missing: tuple[str, ...]
    divergent: tuple[str, ...]
    unestablished: tuple[str, ...]


def _moves(
    ledger: Ledger, outcome: str, stream: Literal["live", "evidence"] = "live"
) -> list[LedgerEvent]:
    return [
        row
        for row in ledger.query(event_type="outcome_transitioned", stream=stream)
        if row.extra.get("outcome") == outcome
    ]


def outcome_state(ledger: Ledger, outcome: str) -> tuple[OutcomeState, OutcomeState | None]:
    """Return the outcome's current state and, in a side state, the state it left.

    An outcome with no `outcome_transitioned` event is `queued`. A withdrawal is terminal: only
    a void takes it away, so a discharged one still stands (operator, 2026-12-27).

    Returns:
        Tuple of the state the last transition moved to and, when that is a side state, the state it
        moved from (None otherwise); ("queued", None) when the outcome has never transitioned.

    """
    if any(row.extra["to_state"] == "withdrawn" for row in _moves(ledger, outcome, "evidence")):
        return "withdrawn", None
    moves = _moves(ledger, outcome)
    if not moves:
        return "queued", None
    last = moves[-1].extra
    origin = last["from_state"] if last["to_state"] in SIDE_STATES else None
    return last["to_state"], origin


def _allowed_moves(current: str, origin: str | None) -> tuple[str, ...]:
    if origin is not None:
        return (origin,)
    if current not in LIFECYCLE:
        return ()
    forward = ("designing",) if current == "queued" else ()
    return forward + SIDE_STATES if LIFECYCLE.index(current) <= _LAST_SIDE_ENTRY else forward


def record_outcome_transition(
    catalog: Catalog, ledger: Ledger, outcome: str, to_state: str, *, evidence: str
) -> OutcomeTransitionedEvent:
    """Book one lifecycle move for a catalog outcome, or refuse it and write nothing.

    This writer books `designing` and the side states; every other state has its own writer
    (`_BOOKED_ELSEWHERE`). The outcome is named by its `OUT-` id, never its code (contract
    § Rulings of 2026-12-17). The read, the check and the booking share the ledger's lock.

    Returns:
        The booked event, its committed timestamp included.

    Raises:
        CatalogLedgerError: The outcome, the move or the evidence is refused; nothing is
            written.

    """
    if outcome not in {entry.id for entry in catalog.outcomes}:
        msg = f"Outcome {outcome!r} is no OUT- id data/catalog/outcomes.json holds."
        raise CatalogLedgerError(msg)
    if not evidence.strip():
        msg = "A transition names the ledger event that justifies it; evidence is empty."
        raise CatalogLedgerError(msg)

    def compose(reading: Ledger) -> OutcomeTransitionedEvent:
        current, origin = outcome_state(reading, outcome)
        if origin is None and to_state in _BOOKED_ELSEWHERE:
            where = _BOOKED_ELSEWHERE[to_state]
            msg = f"Outcome {outcome} does not move into {to_state} here; it is booked {where}."
            raise CatalogLedgerError(msg)
        allowed = _allowed_moves(current, origin)
        if to_state not in allowed:
            msg = (
                f"Outcome {outcome} cannot move from {current} to {to_state!r}; "
                f"this writer allows {', '.join(allowed) or 'no move'} from here."
            )
            raise CatalogLedgerError(msg)
        return OutcomeTransitionedEvent.model_validate(
            {
                "event": "outcome_transitioned",
                "id": outcome,
                "outcome": outcome,
                "from_state": current,
                "to_state": to_state,
                "evidence": evidence.strip(),
            }
        )

    return ledger.book_checked(compose)


def intakes(ledger: Ledger) -> dict[str, dict[str, Any]]:
    """Return each admitted outcome's intake: the record and REQ set booked with it.

    Returns:
        The intake rows' fields, keyed by outcome id.

    """
    return {
        str(row.extra["outcome"]): row.extra
        for row in ledger.query(event_type="outcome_transitioned", stream="evidence")
        if row.extra.get("from_state") is None and row.extra.get("record") is not None
    }


def admitted_reqs(ledger: Ledger) -> dict[str, dict[str, Any]]:
    """Return each admitted catalog REQ's record as admitted, keyed by REQ id.

    Returns:
        The `catalog_req_admitted` records.

    """
    return {
        str(row.extra["req"]): dict(row.extra["record"])
        for row in ledger.query(event_type="catalog_req_admitted", stream="evidence")
    }


class BookedForm(NamedTuple):
    """A record's last booked form, and whether its start is marked unverified.

    ``before_edit`` is the form its newest edit was booked on, or None when none was.
    """

    record: dict[str, Any]
    unverified: bool
    before_edit: dict[str, Any] | None


class FormGap(NamedTuple):
    """A stored record that is not its last booked form.

    ``fields`` are the fields that differ; ``booked`` is None when the ledger holds no start
    for the record at all. ``stored`` is the form that was compared, and ``model`` what the
    record is, by its booked form where it has one.
    """

    name: str
    model: type[Outcome | CatalogReq | RepairReq]
    booked: BookedForm | None
    fields: tuple[str, ...]
    stored: Mapping[str, Any]

    @property
    def edit_unwritten(self) -> bool:
        """Read whether the store holds the form its newest edit was booked on (REQ-0023).

        `gz catalog edit --resume` writes the booked form then, and in no other case.
        """
        before = self.booked.before_edit if self.booked is not None else None
        return before is not None and not differing_fields(self.stored, before)

    @property
    def withdrawal_unwritten(self) -> bool:
        """Read whether a booked withdrawal's `retired` is all the store lacks (REQ-0023).

        `gz catalog withdraw --resume` writes it then, and in no other case.
        """
        booked = self.booked is not None and self.booked.record.get("retired") is True
        return booked and self.fields == ("retired",) and self.stored.get("retired") is False


#: The events a record's form is replayed from, and the field each names the record in.
_NAMED_IN = {
    "outcome_transitioned": "outcome",
    "outcome_specification_approved": "outcome",
    "catalog_req_admitted": "req",
    "repair_req_started": "req",
    "repair_req_start_accepted": "req",
    "catalog_edited": "subject",
}

#: The fields an edit may change, by record model: a closed list (REQ-0024 criteria 2 and 3).
EDITABLE: dict[type[Outcome | CatalogReq | RepairReq], tuple[str, ...]] = {
    Outcome: (
        "statement",
        "modules",
        "user_facing",
        "owner",
        "depends_on",
        "governed_by",
        "feature",
    ),
    CatalogReq: (
        "statement",
        "criteria",
        "member_of",
        "derives_from",
        "applies_to",
        "significant",
        "decided_by",
    ),
    RepairReq: ("statement", "criteria", "aligns_to"),
}

#: The requirement fields whose edit is a clarification, which raises the counter.
_COUNTED = ("statement", "criteria")


def edited_fields(record: Mapping[str, Any], field: str, content: object) -> dict[str, Any]:
    """Return what an edit of one field writes: the field, and the counter it raises.

    A clarification of a requirement's statement or criteria raises its counter, the field
    stored as `revision`, by one; no other edit raises it (REQ-0024).

    Returns:
        The changed fields and their content.

    """
    counted = field in _COUNTED and "revision" in record
    return {field: content} | ({"revision": record["revision"] + 1} if counted else {})


def _booked_change(row: LedgerEvent, record: Mapping[str, Any]) -> dict[str, Any]:
    """Read what one recorded act of the catalog's own verbs changed in a record."""
    if row.event == "catalog_edited":
        return edited_fields(record, str(row.extra["field"]), row.extra.get("after"))
    if row.event == "outcome_specification_approved":
        return {"specification": row.extra["specification"]}
    return {"retired": True} if row.extra.get("to_state") == "withdrawn" else {}


def booked_forms(ledger: Ledger) -> dict[str, BookedForm]:
    """Replay every record's last booked form from the ledger, keyed by record id.

    A discharged act was true when it was written, so it still counts; a voided one never
    happened, and does not. Every reader of these acts against the store reads them so.

    Returns:
        Each started record's form; a record the ledger never started is absent.

    """
    return _replayed_forms(ledger.query(stream="evidence"))


def booked_times(ledger: Ledger) -> dict[str, dict[str, str]]:
    """Read when each field of each record was last booked (REQ-0033).

    Returns:
        The times by record id and field; a field no act carried is absent.

    """
    records: dict[str, dict[str, Any]] = {}
    times: dict[str, dict[str, str]] = {}
    for row in ledger.query(stream="evidence"):
        if row.event not in _NAMED_IN:
            continue
        name = str(row.extra.get(_NAMED_IN[row.event]))
        if row.extra.get("record") is not None:
            records[name] = changed = dict(row.extra["record"])
        elif name in records and row.event != "repair_req_start_accepted":
            changed = _booked_change(row, records[name])
            records[name] |= changed
        else:
            continue
        times.setdefault(name, {}).update(dict.fromkeys(changed, str(row.ts)))
    return times


def form_before(ledger: Ledger, act: LedgerEvent) -> dict[str, Any] | None:
    """Read a record's booked form as it stood before one act, for a save not yet finished.

    Returns:
        The form, or None where the act is the record's first.

    """
    name = str(act.extra[_NAMED_IN[act.event]])
    earlier = [row for row in ledger.query(stream="evidence") if row != act]
    held = _replayed_forms(earlier).get(name)
    return held.record if held is not None else None


def _replayed_forms(rows: Iterable[LedgerEvent]) -> dict[str, BookedForm]:
    records: dict[str, dict[str, Any]] = {}
    unverified: set[str] = set()
    before_edit: dict[str, dict[str, Any]] = {}
    for row in rows:
        if row.event not in _NAMED_IN:
            continue
        held = row.extra
        name = str(held.get(_NAMED_IN[row.event]))
        if held.get("record") is not None:
            records[name] = dict(held["record"])
            if held.get("unverified"):
                unverified.add(name)
        elif row.event == "repair_req_start_accepted":
            unverified.discard(name)
        elif name in records:
            if row.event == "catalog_edited":
                before_edit[name] = dict(records[name])
            records[name] |= _booked_change(row, records[name])
    return {
        name: BookedForm(record, name in unverified, before_edit.get(name))
        for name, record in records.items()
    }


def _same_json(one: object, other: object) -> bool:
    """Compare two JSON values; Python alone reads `0 == False` and `1 == True`."""
    if isinstance(one, dict) and isinstance(other, dict):
        return one.keys() == other.keys() and all(_same_json(v, other[k]) for k, v in one.items())
    if isinstance(one, list) and isinstance(other, list):
        return len(one) == len(other) and all(map(_same_json, one, other, strict=True))
    return isinstance(one, bool) == isinstance(other, bool) and one == other


def _model_of(form: Mapping[str, Any]) -> type[Outcome | CatalogReq | RepairReq]:
    """Read which record a form is of: a requirement alone carries a `specialization`."""
    if "specialization" not in form:
        return Outcome
    return RepairReq if form["specialization"] == "repair" else CatalogReq


#: What an absent field reads as, unless its model gives it a default: no JSON value.
_ABSENT = object()


def differing_fields(stored: Mapping[str, Any], booked: Mapping[str, Any]) -> tuple[str, ...]:
    """Return the fields two forms of a record hold differently, sorted.

    Returns:
        The field names; an absent field reads as its model's default, or else as no value.

    """
    fields = _model_of(booked).model_fields
    absent = {name: field.default for name, field in fields.items() if not field.is_required()}
    return tuple(
        sorted(
            f
            for f in {*stored, *booked}
            if not _same_json(
                stored.get(f, absent.get(f, _ABSENT)), booked.get(f, absent.get(f, _ABSENT))
            )
        )
    )


def catalog_forms(catalog: Catalog) -> list[dict[str, Any]]:
    """Return every outcome's and requirement's form as the catalog read it."""
    return [record.model_dump(mode="json") for record in (*catalog.outcomes, *catalog.reqs)]


def form_gaps(stored: Iterable[Mapping[str, Any]], ledger: Ledger) -> list[FormGap]:
    """Read each stored form of a record against its last booked form (REQ-0024).

    ``stored`` is the catalog's own forms (`catalog_forms`), or the entries as the files hold
    them. The catalog's are read after conversion, where `"1"` is 1, and only where a model
    reads them at all, so a resume compares the entries (REQ-0023).

    Returns:
        One gap per record in another form, or with no start on the ledger.

    """
    forms = booked_forms(ledger)
    gaps = []
    for form in stored:
        name = str(form.get("id"))
        booked = forms.get(name)
        if booked is None:
            gaps.append(FormGap(name, _model_of(form), None, (), form))
        elif fields := differing_fields(form, booked.record):
            gaps.append(FormGap(name, _model_of(booked.record), booked, fields, form))
    return gaps


def unfinished_starts(catalog: Catalog, ledger: Ledger) -> dict[str, str]:
    """Return the repair requirements the ledger started and the store lacks.

    Returns:
        Each REQ id to the package it is held on.

    """
    held = {req.id for req in catalog.reqs}
    return {
        name: str(form.record["held_on"])
        for name, form in booked_forms(ledger).items()
        if form.record.get("specialization") == "repair" and name not in held
    }


def booked_outcome_ids(ledger: Ledger) -> set[str]:
    """Return every outcome id the ledger names, so none is ever minted again (§ 2).

    Returns:
        The ids an intake, a move or an approval names.

    """
    named = {
        str(row.extra.get("outcome")) for row in ledger.query(event_type="outcome_transitioned")
    }
    named |= {
        str(row.extra.get("outcome"))
        for row in ledger.query(event_type="outcome_specification_approved")
    }
    return named


def compose_admission(
    ledger: Ledger, outcome: Outcome, reqs: Sequence[CatalogReq], *, evidence: str
) -> list[OutcomeTransitionedEvent | CatalogReqAdmittedEvent]:
    """Compose an admission's events: the intake and one `catalog_req_admitted` per REQ.

    Called under the ledger's lock. The intake carries the outcome record and the REQ ids,
    the authorized set, possibly empty (operator, 2026-12-20); each REQ's event carries its
    record. The caller has held both to the catalog's rules.

    Returns:
        The events to book, in order, the intake first.

    Raises:
        CatalogLedgerError: The outcome has an intake already, a REQ is admitted already or
            belongs to another outcome, or the evidence is empty; nothing is written.

    """
    if not evidence.strip():
        msg = "An admission names what admits it; evidence is empty."
        raise CatalogLedgerError(msg)
    if outcome.id in intakes(ledger) or outcome.id in booked_outcome_ids(ledger):
        msg = (
            f"Outcome {outcome.id} is booked on the ledger already; null to queued is booked "
            "on the first admission only (operator, 2026-12-20)."
        )
        raise CatalogLedgerError(msg)
    held = admitted_reqs(ledger)
    for req in reqs:
        if req.member_of != outcome.id:
            msg = f"{req.id} is a member of {req.member_of}, not of {outcome.id}."
            raise CatalogLedgerError(msg)
        if req.id in held:
            msg = f"{req.id} is admitted already; a REQ is admitted once."
            raise CatalogLedgerError(msg)
    intake = OutcomeTransitionedEvent.model_validate(
        {
            "event": "outcome_transitioned",
            "id": outcome.id,
            "outcome": outcome.id,
            "from_state": None,
            "to_state": "queued",
            "evidence": evidence.strip(),
            "record": outcome.model_dump(mode="json"),
            "reqs": [req.id for req in reqs],
        }
    )
    return [intake, *(_req_admitted(req) for req in reqs)]


def _req_admitted(req: CatalogReq) -> CatalogReqAdmittedEvent:
    return CatalogReqAdmittedEvent.model_validate(
        {
            "event": "catalog_req_admitted",
            "id": req.id,
            "req": req.id,
            "outcome": req.member_of,
            "record": req.model_dump(mode="json"),
        }
    )


def compose_req_admission(ledger: Ledger, req: CatalogReq) -> list[CatalogReqAdmittedEvent]:
    """Compose one REQ's `catalog_req_admitted` into an outcome already admitted.

    Called under the ledger's lock.

    Returns:
        The one event to book.

    Raises:
        CatalogLedgerError: The outcome has no intake, is in a state that takes no REQ, or
            the REQ is admitted already; nothing is written.

    """
    if req.member_of not in intakes(ledger):
        msg = f"Outcome {req.member_of} has no intake on the ledger; admit it first."
        raise CatalogLedgerError(msg)
    current, _ = outcome_state(ledger, req.member_of)
    if current not in _ADMITS_REQS:
        msg = f"Outcome {req.member_of} is {current}, which takes no new REQ."
        raise CatalogLedgerError(msg)
    if req.id in admitted_reqs(ledger):
        msg = f"{req.id} is admitted already; a REQ is admitted once."
        raise CatalogLedgerError(msg)
    return [_req_admitted(req)]


def approved_req_set(catalog: Catalog, outcome: str) -> tuple[str, ...]:
    """Return the outcome's REQ set as an approval names it: each `REQ-id@revision`, sorted.

    Returns:
        The member catalog REQs at their revisions.

    """
    return tuple(
        sorted(
            f"{req.id}@{req.revision}" for req in catalog.catalog_reqs() if req.member_of == outcome
        )
    )


def newest_approval(
    ledger: Ledger, outcome: str, *, stream: Literal["live", "evidence"] = "live"
) -> dict[str, Any] | None:
    """Return the outcome's newest approval, or None: the one in force, or the one last booked.

    ``live`` reads the approval in force. ``evidence`` counts a discharged one too, as the
    booked form does, for a reader of the `specification` field it wrote.

    Returns:
        The newest `outcome_specification_approved` row's fields, or None.

    """
    rows = [
        row.extra
        for row in ledger.query(event_type="outcome_specification_approved", stream=stream)
        if row.extra.get("outcome") == outcome
    ]
    return rows[-1] if rows else None


def _req_ids(named: Sequence[str]) -> set[str]:
    """Drop each `REQ-id@revision`'s counter, which an approval does not depend on."""
    return {entry.partition("@")[0] for entry in named}


def _changes_promise(edit: Mapping[str, Any], outcome: str) -> bool:
    if edit.get("field") == "member_of":
        return outcome in {edit.get("before"), edit.get("after")}
    return edit.get("field") == "statement" and edit.get("subject") == outcome


def _reopening_of(row: LedgerEvent) -> tuple[str, set[str]] | None:
    """Read a reopening: its outcome, and the requirements it names by id without a revision.

    Returns:
        None for any other row, a move into `designing` that names no requirement among them.

    """
    held = row.extra
    if row.event != "outcome_transitioned" or held.get("to_state") != "designing":
        return None
    named = held.get("reopened")
    return (str(held["outcome"]), _req_ids(named)) if named else None


def _changed_since_approval(ledger: Ledger, outcome: str) -> bool:
    """Read whether an edit or a reopening came after the outcome's approval in force."""
    in_force = {id(row) for row in ledger.query(event_type="outcome_specification_approved")}
    due = False
    for row in ledger.query(stream="evidence"):
        if id(row) in in_force and row.extra["outcome"] == outcome:
            due = False
        elif row.event == "catalog_edited":
            due = due or _changes_promise(row.extra, outcome)
        elif (reopening := _reopening_of(row)) is not None:
            due = due or reopening[0] == outcome
    return due


def renewal_due(catalog: Catalog, ledger: Ledger, outcome: str) -> bool:
    """Read whether the outcome's approval in force no longer covers what it promises.

    The REQ set changed (requirements model § 13.6 correction 2), or an edit since changed
    the outcome's statement or took a requirement out of or into it, or the outcome was
    reopened since (REQ-0026). A counter that rose is a clarification, and leaves the
    approval in force (REQ-0024).

    Returns:
        True when a renewal is due; False for an outcome never approved.

    """
    approval = newest_approval(ledger, outcome)
    if approval is None:
        return False
    approved = _req_ids(approval.get("reqs") or ())
    return approved != _req_ids(approved_req_set(catalog, outcome)) or _changed_since_approval(
        ledger, outcome
    )


def compose_approval(
    catalog: Catalog,
    ledger: Ledger,
    outcome: str,
    *,
    specification: str,
    commit: str,
    attestor: str,
    operator_text: str,
) -> list[OutcomeSpecificationApprovedEvent | OutcomeTransitionedEvent]:
    """Compose an approval and, on the first, the move into `specified` citing it.

    Called under the ledger's lock. The REQ set is the outcome's member REQs at their
    revisions, at least one (operator, 2026-12-20). A renewal, from `specified` or
    `verified`, books the approval alone, and a renewal that is due is taken at an unchanged
    specification and commit (REQ-0024).

    Returns:
        The events to book, the approval first.

    Raises:
        CatalogLedgerError: The outcome is not admitted, not in a state approvable, has no
            REQ, or the attestor or words are empty, or the same approval is in force;
            nothing is written.

    """
    if outcome not in intakes(ledger):
        msg = f"Outcome {outcome} has no intake on the ledger; admit it first."
        raise CatalogLedgerError(msg)
    if not attestor.strip() or not operator_text.strip():
        msg = "An approval records the human who approved it and their words; one is empty."
        raise CatalogLedgerError(msg)
    current, origin = outcome_state(ledger, outcome)
    if origin is not None or current not in _APPROVABLE:
        msg = (
            f"Outcome {outcome} is {current}; a specification is approved from designing, "
            "and renewed from specified or verified."
        )
        raise CatalogLedgerError(msg)
    reqs = approved_req_set(catalog, outcome)
    if not reqs:
        msg = (
            f"Outcome {outcome} has no REQ; an approval confirms at least one REQ covers the "
            "deliverable (operator, 2026-12-20). Add one with `gz catalog req`."
        )
        raise CatalogLedgerError(msg)
    in_force = newest_approval(ledger, outcome)
    if (
        in_force is not None
        and (in_force.get("specification"), in_force.get("commit")) == (specification, commit)
        and not renewal_due(catalog, ledger, outcome)
    ):
        msg = f"Outcome {outcome} is approved already at {commit} with this REQ set."
        raise CatalogLedgerError(msg)
    approval = OutcomeSpecificationApprovedEvent.model_validate(
        {
            "event": "outcome_specification_approved",
            "id": outcome,
            "outcome": outcome,
            "specification": specification,
            "commit": commit,
            "reqs": list(reqs),
            "attestor": attestor.strip(),
            "operator_text": operator_text,
        }
    )
    if current != "designing":
        return [approval]
    move = OutcomeTransitionedEvent.model_validate(
        {
            "event": "outcome_transitioned",
            "id": outcome,
            "outcome": outcome,
            "from_state": "designing",
            "to_state": "specified",
            "evidence": f"outcome_specification_approved {outcome} at {commit}",
        }
    )
    return [approval, move]


def _writes_a_file(row: LedgerEvent) -> str | None:
    """Name the record whose file a booked act writes, or None for a row that writes none.

    A start read from a commit writes nothing, nor does a move other than an admission or a
    withdrawal.

    Returns:
        The outcome's or requirement's id, or None.

    """
    if row.event not in _NAMED_IN or row.event == "repair_req_start_accepted":
        return None
    held = row.extra
    if row.event == "repair_req_started" and held.get("commit") is not None:
        return None
    if row.event == "outcome_transitioned" and held.get("record") is None:
        return str(held["outcome"]) if held.get("to_state") == "withdrawn" else None
    return str(held.get(_NAMED_IN[row.event]))


class _Write(NamedTuple):
    """A record's file-writing act, and the first finish that answers it."""

    row: LedgerEvent
    before_finishes: bool
    finished: str | None

    @property
    def ended(self) -> str | None:
        """Read when the write ended, or None when its finish is owed (REQ-0028).

        An act booked before the ledger's first finish row, which no finish answers, reads as
        finished when it was booked. So does a start booked before saves had finishes, whatever
        a later restore booked: only a start that says its finish follows can owe one.
        """
        if self.row.event == "repair_req_started" and not self.row.extra.get("finish_follows"):
            return self.row.ts
        if self.finished is not None:
            return self.finished
        return self.row.ts if self.before_finishes else None


def catalog_writes(ledger: Ledger) -> dict[str, list[_Write]]:
    """Read every record's file-writing acts and when each ended, in the order booked.

    A finish answers the newest such act booked on its record before it.

    Returns:
        The acts by record id; a voided act never happened and is absent.

    """
    writes: dict[str, list[_Write]] = {}
    none_yet = True
    for row in ledger.query(stream="evidence"):
        if row.event == "catalog_write_finished":
            none_yet = False
            for name in map(str, row.extra["records"]):
                acts = writes.get(name, [])
                if acts and acts[-1].finished is None:
                    acts[-1] = acts[-1]._replace(finished=row.ts)
        elif (name := _writes_a_file(row)) is not None:
            writes.setdefault(name, []).append(_Write(row, none_yet, None))
    return writes


def write_finish(
    ledger: Ledger, written: Iterable[str], named: Iterable[str] = ()
) -> list[CatalogWriteFinishedEvent]:
    """Compose the one row that says a save ended, or none when none is owed (REQ-0028).

    ``written`` are the records whose act was just carried to the files. ``named`` are those a
    resume found written as booked: each is included only where its newest act owes a finish.

    Returns:
        The event, in a list, or an empty list.

    """
    acts = catalog_writes(ledger)
    owed = [name for name in named if name in acts and acts[name][-1].ended is None]
    records = tuple(dict.fromkeys([*written, *owed]))
    if not records:
        return []
    return [
        CatalogWriteFinishedEvent(event="catalog_write_finished", id=records[0], records=records)
    ]


def book_resume(
    ledger: Ledger,
    resume: Callable[[Ledger], tuple[Iterable[str], Iterable[str]]],
    stored: Callable[[], Iterable[Mapping[str, Any]]],
) -> tuple[str, ...]:
    """Finish a booked save under the ledger's one lock, and book its end alone (REQ-0028).

    *resume* writes what the store lacks and returns the records it wrote and the records it
    was asked for. No act is booked again. *stored* reads the files' entries after it: a record
    in any form but its last booked one still has an act unfinished, so it gets no finish.

    Returns:
        The records whose finish was booked.

    """
    done: list[tuple[Iterable[str], Iterable[str]]] = []
    closed: list[str] = []

    def compose(reading: Ledger) -> list[CatalogWriteFinishedEvent]:
        done.append(resume(reading))
        return []

    def finish(reading: Ledger) -> list[CatalogWriteFinishedEvent]:
        entries = list(stored())
        whole = {str(entry["id"]) for entry in entries}
        whole -= {gap.name for gap in form_gaps(entries, reading)}
        rows = write_finish(reading, *([n for n in names if n in whole] for names in done[0]))
        closed.extend(name for row in rows for name in row.records)
        return rows

    ledger.book_checked_act(compose, finish=finish)
    return tuple(closed)


class Admission(NamedTuple):
    """What one admission authorizes: the outcome, its REQs (possibly none) and its warrant."""

    outcome: Outcome
    reqs: tuple[CatalogReq, ...]
    evidence: str


class Approval(NamedTuple):
    """One approval as asked: the catalog read under the lock and the approval's terms."""

    catalog: Catalog
    outcome: str
    specification: str
    commit: str
    attestor: str
    operator_text: str


def book_admission(
    ledger: Ledger,
    prepare: Callable[[Ledger], Admission],
    *,
    then: Callable[[Admission], None],
) -> list[OutcomeTransitionedEvent | CatalogReqAdmittedEvent]:
    """Book an admission, then write its records, under the ledger's one lock.

    *prepare* reads the catalog and the ledger it is given, mints the ids and holds the
    records to the catalog's rules; *then* writes the stores from what was booked. The
    intake and every REQ's event land as one write before either store changes, so a failed
    store write leaves the authorized admission on the ledger to finish from.

    Returns:
        The booked events, the intake first.

    """
    staged: list[Admission] = []

    def compose(reading: Ledger) -> list[OutcomeTransitionedEvent | CatalogReqAdmittedEvent]:
        admission = prepare(reading)
        staged.append(admission)
        return compose_admission(
            reading, admission.outcome, admission.reqs, evidence=admission.evidence
        )

    return ledger.book_checked_act(
        compose,
        then=lambda _booked: then(staged[0]),
        finish=lambda reading: write_finish(
            reading, (staged[0].outcome.id, *(req.id for req in staged[0].reqs))
        ),
    )


def book_req_admission(
    ledger: Ledger,
    prepare: Callable[[Ledger], CatalogReq],
    *,
    then: Callable[[CatalogReq], None],
) -> list[CatalogReqAdmittedEvent]:
    """Book one REQ's admission, then write it, under the ledger's one lock.

    Returns:
        The booked event, in a list.

    """
    staged: list[CatalogReq] = []

    def compose(reading: Ledger) -> list[CatalogReqAdmittedEvent]:
        req = prepare(reading)
        staged.append(req)
        return compose_req_admission(reading, req)

    return ledger.book_checked_act(
        compose,
        then=lambda _booked: then(staged[0]),
        finish=lambda reading: write_finish(reading, (staged[0].id,)),
    )


def book_approval(
    ledger: Ledger,
    prepare: Callable[[Ledger], Approval],
    *,
    then: Callable[[Approval], None],
) -> list[OutcomeSpecificationApprovedEvent | OutcomeTransitionedEvent]:
    """Book an approval, and on the first the move into `specified`, then write the field.

    The approval is booked before the outcome's `specification` field changes, so the
    operator's words are never lost to a failed file write (operator, 2026-12-20).

    Returns:
        The booked events, the approval first.

    """
    staged: list[Approval] = []

    def compose(
        reading: Ledger,
    ) -> list[OutcomeSpecificationApprovedEvent | OutcomeTransitionedEvent]:
        asked = prepare(reading)
        staged.append(asked)
        return compose_approval(
            asked.catalog,
            reading,
            asked.outcome,
            specification=asked.specification,
            commit=asked.commit,
            attestor=asked.attestor,
            operator_text=asked.operator_text,
        )

    return ledger.book_checked_act(
        compose,
        then=lambda _booked: then(staged[0]),
        finish=lambda reading: write_finish(reading, (staged[0].outcome,)),
    )


class CatalogEdit(NamedTuple):
    """One edit as asked: the catalog as it would stand, and what changes, by and for whom."""

    staged: Catalog
    subject: str
    field: str
    before: object
    after: object
    editor: str
    approver: str


def _outcomes_repromised(edit: CatalogEdit) -> tuple[str, ...]:
    """Name the outcomes whose promise the edit changes: the one restated, or both moved between."""
    if edit.field == "member_of":
        return str(edit.before), str(edit.after)
    restated = edit.field == "statement" and edit.staged.outcome_named(edit.subject) is not None
    return (edit.subject,) if restated else ()


def _check_promise(ledger: Ledger, edit: CatalogEdit) -> None:
    """Refuse an edit that leaves an approval owed that nobody could give (REQ-0024).

    Raises:
        CatalogLedgerError: An outcome takes no new requirement, or an approved one could not
            be approved again.

    """
    if edit.field == "member_of":
        state, _ = outcome_state(ledger, str(edit.after))
        if state not in _ADMITS_REQS:
            msg = f"Outcome {edit.after} is {state}, which takes no new requirement."
            raise CatalogLedgerError(msg)
    for outcome in _outcomes_repromised(edit):
        if newest_approval(ledger, outcome) is None:
            continue
        state, _ = outcome_state(ledger, outcome)
        if state not in _APPROVABLE:
            msg = (
                f"Outcome {outcome} is approved and is {state}, which takes no approval; the "
                f"edit would leave its renewal owed. An approval is renewed from "
                f"{', '.join(_APPROVABLE)}: move the outcome first, then edit."
            )
            raise CatalogLedgerError(msg)
        if not approved_req_set(edit.staged, outcome):
            msg = (
                f"Outcome {outcome} is approved and is {state}; the edit would leave it no "
                "requirement, and an approval needs at least one. Add one with `gz catalog "
                "req` first."
            )
            raise CatalogLedgerError(msg)


class EditLock(NamedTuple):
    """What locks a record against an edit, and how a change to it is made instead."""

    why: str
    way: str


class _Holder(NamedTuple):
    """An order or a package that binds requirements: what it is, and the verb that closes it."""

    kind: str
    field: str
    close: str


class _Binding(NamedTuple):
    """One act that bound a requirement: its row's place on the ledger, and who made it."""

    at: int
    by: str


class _Bindings(NamedTuple):
    """What the ledger's rows bind, free and withdraw, by id without a revision.

    ``bound`` is each requirement's newest binding, ``live`` the order or package not yet
    closed whose frozen baseline holds it, and ``reopened`` the place of the newest reopening
    of each outcome and naming each requirement.
    """

    bound: dict[str, _Binding]
    live: dict[str, str]
    reopened: dict[str, int]
    withdrawn: set[str]


#: The events that bind a requirement, by an order and by a package.
_HOLDERS = {
    "order_transitioned": _Holder("order", "order", "gz wp order close"),
    "work_package_transitioned": _Holder("package", "work_package", "gz wp close"),
}

#: The outcome fields its bound members are judged against.
_JUDGED_AGAINST = ("statement", "modules", "user_facing")


def _read_outcome_move(read: _Bindings, at: int, row: LedgerEvent) -> None:
    """Add what one outcome transition withdraws or reopens."""
    if row.extra.get("to_state") == "withdrawn":
        read.withdrawn.add(str(row.extra["outcome"]))
    elif (reopening := _reopening_of(row)) is not None:
        outcome, named = reopening
        read.reopened.update(dict.fromkeys({outcome, *named}, at))


def _read_holder(
    read: _Bindings,
    frozen: dict[str, dict[str, str]],
    at: int,
    holder: _Holder,
    held: Mapping[str, Any],
) -> None:
    """Add what one freeze or landed close binds, and whether its holder is still live."""
    freeze = held.get("to_state") == "frozen"
    name = str(held[holder.field])
    by = f"{holder.kind} {name}'s {'freeze' if freeze else 'landed close'}"
    entries = held.get("baseline" if freeze else "landed_reqs") or ()
    reqs = [str(entry["req"]) for entry in entries]
    read.bound.update(dict.fromkeys(reqs, _Binding(at, by)))
    # A row may carry a package's old name, so one package is one holder by its short form.
    key = package_short(name) or name if holder.kind == "package" else name
    if freeze:
        label = f"{holder.kind} {name}, not yet closed (`uv run {holder.close} {name}`)"
        frozen[key] = dict.fromkeys(reqs, label)
    else:
        frozen.pop(key, None)


def _bindings(rows: Iterable[LedgerEvent]) -> _Bindings:
    """Read what binds each requirement: a freeze of either kind, or a landed close naming it.

    A reopening is an `outcome_transitioned` into `designing` whose `reopened` names the
    requirements it unlocks (REQ-0026); a withdrawal is one into `withdrawn`.

    Returns:
        The bindings as the rows leave them.

    """
    read = _Bindings({}, {}, {}, set())
    frozen: dict[str, dict[str, str]] = {}
    for at, row in enumerate(rows):
        holder = _HOLDERS.get(row.event)
        if row.event == "outcome_transitioned":
            _read_outcome_move(read, at, row)
        elif holder is not None and row.extra.get("to_state") in {"frozen", "closed"}:
            _read_holder(read, frozen, at, holder, row.extra)
    for baseline in frozen.values():
        read.live.update(baseline)
    return read


def _binding_lock(read: _Bindings, req: str, outcome: str, unlocks: str) -> EditLock | None:
    """Read whether a bound requirement still locks *unlocks*: itself, or its outcome's fields."""
    if read.reopened.get(unlocks, -1) < read.bound[req].at:
        return EditLock(
            f"{read.bound[req].by} binds {req}",
            f"Only a reopening on the operator's words unlocks it: `gz catalog reopen {outcome}`"
            + ("." if unlocks == outcome else f", naming {req}."),
        )
    if req in read.live:
        return EditLock(
            f"{req} is still in the frozen baseline of {read.live[req]}",
            "The reopening on record (`gz catalog reopen`) unlocks it once that closes.",
        )
    return None


def _withdrawal_lock(read: _Bindings, outcome: str) -> EditLock | None:
    """Read whether *outcome* is withdrawn, which locks it, what is in it and any move into it."""
    if outcome not in read.withdrawn:
        return None
    return EditLock(
        f"outcome {outcome} is withdrawn, which locks it and its requirements for good",
        "Nothing unlocks it: what is still wanted is a new outcome, admitted with `uv run "
        "gz catalog admit`.",
    )


def edit_lock(
    rows: Sequence[LedgerEvent], catalog: Catalog, subject: str, field: str, after: object = None
) -> EditLock | None:
    """Read what locks a record against an edit, from the ledger's evidence rows (REQ-0025).

    A bound requirement is locked in every field, and its outcome in the fields the work is
    judged against. A reopening later than the binding unlocks a catalog requirement it names,
    and its outcome's fields, once no order or package not yet closed holds them. Nothing
    unlocks a repair requirement, or a withdrawn outcome and what is in it. A move into a
    withdrawn outcome is refused for that only when no binding locks the requirement. *catalog*
    only says what kind a requirement with no start on the ledger is, and which outcome it is in.

    Returns:
        The lock, or None when nothing refuses the edit.

    """
    read = _bindings(rows)
    forms = _replayed_forms(rows)
    stored = next((req for req in catalog.reqs if req.id == subject), None)
    record = stored.model_dump(mode="json") if stored is not None else {}
    if subject in forms:
        record |= forms[subject].record
    outcome = str(record.get("member_of") or subject)
    if (withdrawal := _withdrawal_lock(read, outcome)) is not None:
        return withdrawal
    if subject in read.bound:
        if record.get("specialization") == "repair":
            return EditLock(
                f"{read.bound[subject].by} binds {subject}",
                "Nothing unlocks a repair requirement: a change to it is a requirement that "
                f"supersedes it, `uv run gz wp req new <WP-id> --supersedes {subject}`.",
            )
        if (binding := _binding_lock(read, subject, outcome, subject)) is not None:
            return binding
    if field == "member_of":
        return _withdrawal_lock(read, str(after))
    if field not in _JUDGED_AGAINST:
        return None
    members = (r for r in read.bound if r in forms and forms[r].record.get("member_of") == subject)
    locks = (_binding_lock(read, req, subject, subject) for req in members)
    return next((lock for lock in locks if lock is not None), None)


class Reopening(NamedTuple):
    """One reopening as asked: the outcome, the requirements to change, why and on whose words."""

    outcome: str
    reqs: tuple[str, ...]
    reason: str
    attestor: str
    operator_text: str


def _compose_reopening(ledger: Ledger, asked: Reopening) -> OutcomeTransitionedEvent:
    """Compose a reopening, or refuse it (REQ-0026). Called under the ledger's lock.

    A member is read from its last booked form, as the lock reads it, so a requirement whose
    admission is voided is no member (operator, 2026-12-28).

    Returns:
        The event to book.

    Raises:
        CatalogLedgerError: No requirement is named, a fact is empty, the outcome is withdrawn
            or never admitted, or a requirement is not its member or is not bound.

    """
    if not asked.reqs:
        msg = "A reopening names the requirements to change; none is named."
        raise CatalogLedgerError(msg)
    if not all(v.strip() for v in (asked.reason, asked.attestor, asked.operator_text)):
        msg = "A reopening records why, the operator's words and who attests them; one is empty."
        raise CatalogLedgerError(msg)
    rows = ledger.query(stream="evidence")
    read = _bindings(rows)
    if (withdrawal := _withdrawal_lock(read, asked.outcome)) is not None:
        msg = f"It is not reopened: {withdrawal.why}. {withdrawal.way}"
        raise CatalogLedgerError(msg)
    if asked.outcome not in intakes(ledger):
        msg = f"Outcome {asked.outcome} has no intake on the ledger; it was never admitted."
        raise CatalogLedgerError(msg)
    forms = _replayed_forms(rows)
    for req in asked.reqs:
        if req not in forms or forms[req].record.get("member_of") != asked.outcome:
            msg = f"{req} is no requirement of outcome {asked.outcome}, whose own it reopens."
            raise CatalogLedgerError(msg)
        if req not in read.bound:
            msg = f"Nothing binds {req}, so it is not locked: edit it with `gz catalog edit`."
            raise CatalogLedgerError(msg)
    return OutcomeTransitionedEvent.model_validate(
        {
            "event": "outcome_transitioned",
            "id": asked.outcome,
            "outcome": asked.outcome,
            "from_state": outcome_state(ledger, asked.outcome)[0],
            "to_state": "designing",
            "evidence": "; ".join(f"{read.bound[req].by} binds {req}" for req in asked.reqs),
            "reopened": list(asked.reqs),
            "reason": asked.reason.strip(),
            "attestor": asked.attestor.strip(),
            "operator_text": asked.operator_text,
        }
    )


def book_reopening(
    ledger: Ledger, prepare: Callable[[Ledger], Reopening]
) -> OutcomeTransitionedEvent:
    """Return an outcome with a bound requirement to `designing`, on the operator's words.

    It unlocks the requirements it names and the outcome's own locked fields, once no order or
    package not yet closed holds them, until a later binding (REQ-0026). *prepare* reads the
    catalog under the ledger's one lock; no store file is written.

    Returns:
        The booked event.

    """
    return ledger.book_checked(lambda reading: _compose_reopening(reading, prepare(reading)))


class Withdrawal(NamedTuple):
    """One withdrawal as asked: the outcome, on whose words, and the open work that names it.

    ``open_work`` is `work_package_ledger.open_work_naming`'s reading under the same lock.
    """

    outcome: str
    attestor: str
    operator_text: str
    open_work: tuple[str, ...]


def _compose_withdrawal(ledger: Ledger, asked: Withdrawal) -> OutcomeTransitionedEvent:
    """Compose a withdrawal, or refuse it (REQ-0027). Called under the ledger's lock.

    Returns:
        The event to book.

    Raises:
        CatalogLedgerError: A fact is empty, the outcome is withdrawn, never admitted or was
            ever released, or an open package names it.

    """
    outcome = asked.outcome
    if not asked.attestor.strip() or not asked.operator_text.strip():
        msg = "A withdrawal records the operator's words and who attests them; one is empty."
        raise CatalogLedgerError(msg)
    current, _ = outcome_state(ledger, outcome)
    if current == "withdrawn":
        msg = f"Outcome {outcome} is withdrawn already; a withdrawal is booked once."
        raise CatalogLedgerError(msg)
    if outcome not in intakes(ledger):
        msg = f"Outcome {outcome} has no intake on the ledger; it was never admitted."
        raise CatalogLedgerError(msg)
    moves = _moves(ledger, outcome, "evidence")
    if any("released" in {row.extra.get("from_state"), row.extra["to_state"]} for row in moves):
        msg = (
            f"Outcome {outcome} was released, and what was released is never withdrawn, even "
            "after a reopening. Retiring shipped behavior is a new outcome, "
            "admitted with `uv run gz catalog admit`."
        )
        raise CatalogLedgerError(msg)
    if asked.open_work:
        msg = (
            f"Outcome {outcome} is named by open work: {'; '.join(asked.open_work)}. It is "
            "withdrawn once every package naming it is closed."
        )
        raise CatalogLedgerError(msg)
    return OutcomeTransitionedEvent.model_validate(
        {
            "event": "outcome_transitioned",
            "id": outcome,
            "outcome": outcome,
            "from_state": current,
            "to_state": "withdrawn",
            "evidence": "never released, and no open package names it",
            "attestor": asked.attestor.strip(),
            "operator_text": asked.operator_text,
        }
    )


def book_withdrawal(
    ledger: Ledger, prepare: Callable[[Ledger], Withdrawal], *, then: Callable[[str], None]
) -> OutcomeTransitionedEvent:
    """Move an outcome never released to `withdrawn`, then write it retired (REQ-0027).

    *prepare* reads the catalog and the open work under the ledger's one lock; *then* writes the
    store for the outcome it is given, inside the same lock, after the booking.

    Returns:
        The booked event.

    """
    withdrawn: list[str] = []

    def write(events: list[OutcomeTransitionedEvent]) -> None:
        withdrawn.append(events[0].outcome)
        then(events[0].outcome)

    (booked,) = ledger.book_checked_act(
        lambda reading: [_compose_withdrawal(reading, prepare(reading))],
        then=write,
        finish=lambda reading: write_finish(reading, withdrawn),
    )
    return booked


def reopened_since(ledger: Ledger, req: str, since: str) -> bool:
    """Read whether a reopening booked after *since*, a row's ts, names the requirement.

    Returns:
        True when one does; a voided one never happened.

    """
    moves = ledger.query(event_type="outcome_transitioned", stream="evidence")
    named = (_reopening_of(row) for row in moves if row.ts > since)
    return any(req in reopening[1] for reopening in named if reopening is not None)


class Successor(NamedTuple):
    """A started repair requirement that supersedes another, and when it was first written."""

    name: str
    held_on: str
    written: str | None


def successors_of(ledger: Ledger, req: str) -> list[Successor]:
    """Read the repair requirements started to supersede *req*, each with its first write's end.

    The end is the finish that answers its start, never a later edit's (REQ-0029). A start read
    from a commit was written before it was booked, so it is not among them.

    Returns:
        The successors in the order started; ``written`` is None while the finish is owed.

    """
    starts = ((name, acts[0]) for name, acts in catalog_writes(ledger).items())
    return [
        Successor(name, str(start.row.extra["record"]["held_on"]), start.ended)
        for name, start in starts
        if start.row.event == "repair_req_started"
        and start.row.extra["record"].get("supersedes") == req
    ]


def locked_edits(catalog: Catalog, ledger: Ledger) -> list[tuple[LedgerEvent, EditLock]]:
    """Judge each booked edit by the lock as it stood when the edit was booked (REQ-0025).

    What stood is the rows before the edit's own, with the corrections among them applied: the
    place on the ledger, never a timestamp, and never what a later row binds, frees or corrects.
    Only a void takes a row away: what it voids never happened, so a voided act locks nothing
    and a voided edit is not judged. A discharged row did happen (operator, 2026-12-27).

    Returns:
        Each edit the lock refused, with the lock that refused it.

    """
    read_by_the_lock = {*_NAMED_IN, *_HOLDERS, CORRECTION_EVENT}
    history = [row for row in ledger.query(stream="history") if row.event in read_by_the_lock]
    standing = {id(row) for row in ledger.query(event_type="catalog_edited", stream="evidence")}
    refused = []
    for at, row in enumerate(history):
        if id(row) not in standing:
            continue
        edit = row.extra
        before = evidence_events(history[:at])
        subject, field = str(edit["subject"]), str(edit["field"])
        lock = edit_lock(before, catalog, subject, field, edit.get("after"))
        if lock is not None:
            refused.append((row, lock))
    return refused


def refuse_locked(
    ledger: Ledger, catalog: Catalog, subject: str, field: str, after: object
) -> None:
    """Refuse an edit of a locked record, whatever else is wrong with it (REQ-0025).

    Called under the ledger's lock, before the edit is read any further.

    Raises:
        RecordLockedError: The record is locked against an edit of that field.

    """
    lock = edit_lock(ledger.query(stream="evidence"), catalog, subject, field, after)
    if lock is not None:
        msg = f"{subject}'s {field} is locked: {lock.why} (REQ-0025). {lock.way}"
        raise RecordLockedError(msg)


def compose_edit(ledger: Ledger, edit: CatalogEdit) -> list[CatalogEditedEvent]:
    """Compose one edit's `catalog_edited`, or refuse it (REQ-0024), the lock first.

    Called under the ledger's lock. The caller has held the content to the record's model and
    the catalog's rules.

    Returns:
        The one event to book.

    Raises:
        CatalogLedgerError: The record is locked, the editor or approver is empty, the content
            is unchanged, the record has no start or an unverified one, or the edit would leave
            an approval owed that nobody could give; nothing is written.

    """
    refuse_locked(ledger, edit.staged, edit.subject, edit.field, edit.after)
    if not edit.editor.strip() or not edit.approver.strip():
        msg = "An edit names its editor and its approver; one is empty."
        raise CatalogLedgerError(msg)
    if edit.before == edit.after:
        msg = f"{edit.subject}'s {edit.field} holds that content already."
        raise CatalogLedgerError(msg)
    form = booked_forms(ledger).get(edit.subject)
    if form is None:
        msg = f"{edit.subject} has no start on the ledger, so no edit of it can be replayed."
        raise CatalogLedgerError(msg)
    if form.unverified:
        msg = (
            f"{edit.subject}'s start is marked unverified, and an edit would build on it. The "
            f"operator accepts it first: `uv run gz wp req accept-start {edit.subject} "
            '--attestor <human> --operator-text "<words>"`.'
        )
        raise CatalogLedgerError(msg)
    _check_promise(ledger, edit)
    return [
        CatalogEditedEvent.model_validate(
            {
                "event": "catalog_edited",
                "id": edit.subject,
                "subject": edit.subject,
                "field": edit.field,
                "before": edit.before,
                "after": edit.after,
                "editor": edit.editor.strip(),
                "approver": edit.approver.strip(),
            }
        )
    ]


def book_edit(
    ledger: Ledger,
    prepare: Callable[[Ledger], CatalogEdit],
    *,
    then: Callable[[CatalogEdit], None],
) -> CatalogEditedEvent:
    """Book one edit, then write the store, under the ledger's one lock (REQ-0024).

    Returns:
        The booked event.

    """
    staged: list[CatalogEdit] = []

    def compose(reading: Ledger) -> list[CatalogEditedEvent]:
        edit = prepare(reading)
        staged.append(edit)
        return compose_edit(reading, edit)

    (booked,) = ledger.book_checked_act(
        compose,
        then=lambda _booked: then(staged[0]),
        finish=lambda reading: write_finish(reading, (staged[0].subject,)),
    )
    return booked


class ReqStart(NamedTuple):
    """A repair requirement's start as asked: its record, and the commit it was read from."""

    req: RepairReq
    commit: str | None = None
    unverified: bool = False


def book_req_start(
    ledger: Ledger,
    prepare: Callable[[Ledger], ReqStart],
    *,
    then: Callable[[ReqStart], None],
) -> RepairReqStartedEvent:
    """Book a repair requirement's start, then run *then*, under the ledger's one lock.

    `gz wp req new` writes the store in *then*, from what was booked; `gz wp req
    record-start` writes nothing, since the record stands already.

    A requirement that has a start already is refused, and nothing is written.

    Returns:
        The booked event.

    """
    staged: list[ReqStart] = []

    def compose(reading: Ledger) -> list[RepairReqStartedEvent]:
        start = prepare(reading)
        staged.append(start)
        if start.req.id in booked_forms(reading):
            msg = f"{start.req.id} has a start on the ledger already; a requirement starts once."
            raise CatalogLedgerError(msg)
        return [
            RepairReqStartedEvent.model_validate(
                {
                    "event": "repair_req_started",
                    "id": start.req.id,
                    "req": start.req.id,
                    "record": start.req.model_dump(mode="json"),
                    "commit": start.commit,
                    "unverified": start.unverified,
                    "finish_follows": start.commit is None,
                }
            )
        ]

    (booked,) = ledger.book_checked_act(
        compose,
        then=lambda _booked: then(staged[0]),
        finish=lambda reading: write_finish(
            reading, (staged[0].req.id,) if staged[0].commit is None else ()
        ),
    )
    return booked


def book_start_acceptance(
    ledger: Ledger, req: str, *, attestor: str, operator_text: str
) -> RepairReqStartAcceptedEvent:
    """Book the operator's acceptance of an unverified start, which changes no content.

    An empty mark, or a requirement whose start is not marked unverified, is refused, and
    nothing is written.

    Returns:
        The booked event.

    """

    def compose(reading: Ledger) -> RepairReqStartAcceptedEvent:
        if not attestor.strip() or not operator_text.strip():
            msg = "An acceptance records the human who accepted the start and their words."
            raise CatalogLedgerError(msg)
        form = booked_forms(reading).get(req)
        if form is None or not form.unverified:
            msg = f"{req} has no start marked unverified on the ledger, so none is accepted."
            raise CatalogLedgerError(msg)
        return RepairReqStartAcceptedEvent.model_validate(
            {
                "event": "repair_req_start_accepted",
                "id": req,
                "req": req,
                "attestor": attestor.strip(),
                "operator_text": operator_text,
            }
        )

    return ledger.book_checked(compose)


def _intake_gap(
    outcome: str,
    intake: dict[str, Any],
    held: dict[str, dict[str, Any]],
    forms: dict[str, BookedForm],
) -> AdmissionGap | None:
    authorized = tuple(str(r) for r in intake.get("reqs") or ())
    wanted = {i: forms[i].record for i in (outcome, *authorized) if i in forms}
    missing = tuple(i for i in wanted if i not in held)
    unestablished = tuple(r for r in authorized if r not in forms)
    if not missing and not unestablished:
        # Finished: every authorized id stands. Record content then belongs to the edit and
        # revision rules (an editorial revision, `decided_by` named, the approval's field),
        # never to the admission (the Path 1 review, 2026-12-21).
        return None
    divergent = tuple(i for i in wanted if i in held and differing_fields(held[i], wanted[i]))
    return AdmissionGap(outcome, missing, divergent, unestablished)


def _lone_req_gap(
    req: str, record: dict[str, Any], held: dict[str, dict[str, Any]]
) -> AdmissionGap | None:
    if req in held:
        return None
    return AdmissionGap(str(record.get("member_of")), (req,), (), ())


def admission_gaps(catalog: Catalog, ledger: Ledger) -> list[AdmissionGap]:
    """Read every booked admission against the store: what the store lacks or holds otherwise.

    The intake's REQ set is the authorized set; each record is read in its last booked form, so
    what an edit, an approval or a withdrawal changed since is no divergence (REQ-0023). A REQ
    admitted by itself is read the same way.

    Returns:
        One gap per admission whose store write did not finish; empty when every one did.

    """
    held = {o.id: o.model_dump(mode="json") for o in catalog.outcomes} | {
        r.id: r.model_dump(mode="json") for r in catalog.catalog_reqs()
    }
    records = admitted_reqs(ledger)
    booked = intakes(ledger)
    forms = booked_forms(ledger)
    covered = {str(r) for intake in booked.values() for r in intake.get("reqs") or ()}
    gaps = [_intake_gap(outcome, intake, held, forms) for outcome, intake in booked.items()]
    gaps += [
        _lone_req_gap(req, record, held) for req, record in records.items() if req not in covered
    ]
    return [gap for gap in gaps if gap is not None]


def unapplied_approvals(catalog: Catalog, ledger: Ledger) -> list[str]:
    """Return the outcomes whose `specification` field is not their newest approval's path.

    Returns:
        The outcome ids, sorted.

    """
    unapplied = []
    for outcome in catalog.outcomes:
        approval = newest_approval(ledger, outcome.id, stream="evidence")
        if approval is not None and approval.get("specification") != outcome.specification:
            unapplied.append(outcome.id)
    return sorted(unapplied)


def stale_approvals(catalog: Catalog, ledger: Ledger) -> list[str]:
    """Return the approved outcomes whose approval is due for renewal, by `renewal_due`.

    A withdrawn outcome takes no approval, so it owes none.

    Returns:
        The outcome ids, sorted.

    """
    return sorted(
        outcome.id
        for outcome in catalog.outcomes
        if renewal_due(catalog, ledger, outcome.id)
        and outcome_state(ledger, outcome.id)[0] != "withdrawn"
    )


def verified_outcomes(catalog: Catalog, ledger: Ledger) -> frozenset[str]:
    """Return the outcomes that stand at `verified` or past it, by `OUT-` id.

    An outcome in a side state stands where it left; a reopened one is back at `designing`.

    Returns:
        The outcome ids.

    """
    reached = LIFECYCLE[LIFECYCLE.index("verified") :]
    states = {outcome.id: outcome_state(ledger, outcome.id) for outcome in catalog.outcomes}
    return frozenset(out for out, (state, origin) in states.items() if (origin or state) in reached)


def satisfied_reqs(catalog: Catalog, ledger: Ledger) -> frozenset[str]:
    """Return the catalog REQs whose newest proof is SATISFIED.

    A REQ with targets is SATISFIED only when every target is (requirements model § 8.1). The
    counter a proof was booked at is not read: a raised one is a clarification with the
    obligation unchanged, so it resets no proof (REQ-0024).

    Returns:
        The REQ ids.

    """
    newest = {
        (row.extra.get("req"), row.extra.get("target")): row.extra.get("verdict")
        for row in ledger.query(event_type="req_proof_recorded")
    }
    return frozenset(
        req.id
        for req in catalog.catalog_reqs()
        if all(newest.get((req.id, target)) == "SATISFIED" for target in req.applies_to or (None,))
    )


def record_req_proof(
    catalog: Catalog,
    ledger: Ledger,
    req: str,
    revision: int,
    *,
    commit: str,
    verdict: str,
    evidence: str,
    target: str | None = None,
) -> ReqProofRecordedEvent:
    """Book one proof verdict for a REQ at its current revision, or refuse it.

    Proof runs one path for both specializations; only a catalog REQ has targets to
    prove against.

    Returns:
        The proof event that was validated and appended to the ledger.

    """
    held = next((entry for entry in catalog.reqs if entry.id == req), None)
    if held is None:
        msg = f"REQ {req!r} is not in data/catalog/reqs.json."
        raise CatalogLedgerError(msg)
    if revision != held.revision:
        msg = (
            f"{req} is at revision {held.revision} in the catalog; proof for revision "
            f"{revision} is not proof of the requirement the catalog holds."
        )
        raise CatalogLedgerError(msg)
    if verdict not in VERDICTS:
        msg = f"Verdict {verdict!r} is not one of {', '.join(VERDICTS)}."
        raise CatalogLedgerError(msg)
    if not commit.strip() or not evidence.strip():
        msg = "Proof is bound to a commit and an evidence id; neither may be empty."
        raise CatalogLedgerError(msg)
    targets = held.applies_to if isinstance(held, CatalogReq) else ()
    if target is not None and target not in targets:
        msg = f"{req} does not apply to {target!r}; its targets are {list(targets)}."
        raise CatalogLedgerError(msg)
    event = ReqProofRecordedEvent.model_validate(
        {
            "event": "req_proof_recorded",
            "id": req,
            "req": req,
            "revision": revision,
            "commit": commit.strip(),
            "verdict": verdict,
            "evidence": evidence.strip(),
            "target": target,
        }
    )
    return ledger.book(event)


type Entry = Mapping[str, Any]


class Mark(NamedTuple):
    """One field's fingerprint, and when it was booked."""

    digest: str
    ts: str


def catalog_path(kind: str) -> str:
    """Return a catalog file's path from the project root."""
    return f"data/{CATALOG_FILES[kind]}"


def project_ledger(root: Path) -> Ledger:
    """Open the project's ledger, at the path its config names."""
    return Ledger(root / GzkitConfig.load(root / ".gzkit.json").paths.ledger)


def record_name(entry: Entry) -> str:
    """Name a record by its id, or a capability by its code."""
    return str(entry.get("id") or entry.get("code") or "(no id)")


def content_digest(value: object) -> str:
    """Fingerprint a value by its content; two layouts of one value read the same."""
    text = json.dumps(value, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def field_digests(entry: Entry | None) -> dict[str, str]:
    """Fingerprint each field a record holds; no record holds none."""
    return {field: content_digest(value) for field, value in (entry or {}).items()}


def catalog_entries(root: Path, kind: str) -> list[Entry]:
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
    old, new = field_digests(before), field_digests(after)
    return {
        field: new.get(field)
        for field in sorted({*old, *new})
        if old.get(field) != new.get(field)
        and old.get(field) == (marks[field].digest if field in marks else None)
    }


def _kept_outside(
    before: Entry | None, read: Entry | None, after: Entry, marks: Mapping[str, Mark]
) -> Entry:
    """Keep a field changed outside gz where a save would put it back unsaid.

    A save writes whole records through their models, which can turn a hand-written value such
    as "false" into the booked one. That would hide the change, so the field stays as found.
    ``read`` is the record as its model reads it: a field that differs there from ``after`` is
    one the command itself wrote, and is always written.

    Returns:
        The record to write.

    """
    old, new = field_digests(before), field_digests(after)
    untouched = field_digests(read)
    kept = {
        field
        for field, mark in marks.items()
        if old.get(field) != mark.digest == new.get(field) == untouched.get(field)
    }
    if before is None or not kept:
        return after
    return {
        field: before[field] if field in kept else value
        for field, value in after.items()
        if field not in kept or field in before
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
    before = {record_name(entry): entry for entry in catalog_entries(root, kind)}
    marks = fingerprints(reading).get(path)
    doc = load_registry(root, CATALOG_FILES[kind])["_doc"]
    held = [record.model_dump(mode="json") for record in getattr(load_catalog(root), kind)]
    read = {record_name(entry): entry for entry in held}
    names = [record_name(entry) for entry in records]
    after = {
        name: _kept_outside(before.get(name), read.get(name), entry, (marks or {}).get(name, {}))
        for name, entry in zip(names, records, strict=True)
    }
    swap_in(root, kind, {"_doc": doc, kind: [after[name] for name in names]})
    if marks is None:
        booked: dict[str, dict[str, str | None]] = {
            n: {**field_digests(e)} for n, e in after.items()
        }
    else:
        wrote = {n: _to_book(before.get(n), e, marks.get(n, {})) for n, e in after.items()}
        booked = {name: fields for name, fields in wrote.items() if fields}
    return CatalogFileSavedEvent(event="catalog_file_saved", id=path, records=booked)


def save_store(root: Path, kind: str, records: Sequence[Entry]) -> None:
    """Write one of the four files and book its fingerprints, under the ledger's one lock."""
    project_ledger(root).book_checked_act(
        lambda reading: [write_store(root, kind, records, reading)]
    )
