"""The requirements catalog's Layer-2 writers (drydock RO-3 tranche 2; RP-11 Path 1).

`docs/governance/harbor-ro3-requirements-store.md` § The events: an outcome's
delivery status and a REQ's proof live only in the ledger (decisions 3 and 4 of
`docs/governance/ieee/requirements-model.md`), and each is booked by one library
function here. `gz catalog admit`, `gz catalog req`, `gz catalog transition` and
`gz catalog approve` call them (RP-11 Path 1, 2026-12-20).

The lifecycle is requirements model § 13.6 correction 4's: `queued → designing →
specified → verified → validated → released`, with `blocked`, `deferred` and the
terminal `withdrawn`. The grammar is the operator's "Return-to-origin (Rec.)"
selection of 2026-10-22: forward one step; `blocked` or `deferred` entered from
`queued` through `verified`; leaving one returns only to its origin. `from_state` is
read from the ledger, never taken from the caller. Each state has one writer:

- `queued`, the intake, by the admission (null to `queued`, the first admission only;
  operator, 2026-12-20);
- `designing` and the side states, by `record_outcome_transition`;
- `specified`, by the specification approval, which books the move citing itself
  (contract § Rulings of 2026-12-17);
- `verified` with the work path (Path 3; operator, 2026-12-20: "Defer verified to Path
  3"); `validated` never, being derived (§ 13.6 correction 2); `released` with the
  release path; `withdrawn` with RP-5's after-entry verbs (Path 3).

Admission books before it writes: the intake carries the outcome record and the REQ ids
admitted with it, and each REQ's `catalog_req_admitted` carries its record, so the
authorized admission is durable before either store changes, and a recovery restores
exactly it or stops (operator, 2026-12-20). The composers here return the events to
book and write nothing; the verb books them under the ledger's one lock.

Every writer takes the parsed catalog and the ledger as parameters, so the caller
decides which project it acts on.
"""

from typing import TYPE_CHECKING, Any, NamedTuple, get_args

from gzkit.events import (
    CatalogReqAdmittedEvent,
    LifecycleState,
    OutcomeSpecificationApprovedEvent,
    OutcomeState,
    OutcomeTransitionedEvent,
    ReqProofRecordedEvent,
    ReqVerdict,
    SideState,
)
from gzkit.models.catalog import Catalog, CatalogReq, Outcome

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from gzkit.ledger import Ledger, LedgerEvent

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
    "released": "by the release record, with the release path (Path 5)",
    "withdrawn": "by RP-5's withdrawal, with the work path (Path 3)",
}

#: The states an approval is booked from: a first approval from `designing`, a renewal after.
_APPROVABLE = ("designing", "specified", "verified")

#: The states an outcome takes a REQ in (operator, 2026-12-20: an outcome may enter `queued`
#: with no REQs, approval requiring at least one).
_ADMITS_REQS = ("queued", "designing", "specified", "verified", *SIDE_STATES)


class CatalogLedgerError(ValueError):
    """A catalog event the ruled grammar refuses; nothing was written."""


class AdmissionGap(NamedTuple):
    """An admission the ledger booked whose store write did not finish.

    An admission is finished once every id it authorized stands in the store. While it is
    not, ``missing`` are the ids the store lacks, ``divergent`` the ids it holds in another
    form than admitted, and ``unestablished`` the REQ ids the intake authorized with no
    admitted record to restore them from; either of the last two stops a recovery.
    """

    outcome: str
    missing: tuple[str, ...]
    divergent: tuple[str, ...]
    unestablished: tuple[str, ...]


def _moves(ledger: Ledger, outcome: str) -> list[LedgerEvent]:
    return [
        row
        for row in ledger.query(event_type="outcome_transitioned")
        if row.extra.get("outcome") == outcome
    ]


def outcome_state(ledger: Ledger, outcome: str) -> tuple[OutcomeState, OutcomeState | None]:
    """Return the outcome's current state and, in a side state, the state it left.

    An outcome with no `outcome_transitioned` event is `queued`.

    Returns:
        Tuple of the state the last transition moved to and, when that is a side state, the state it
        moved from (None otherwise); ("queued", None) when the outcome has never transitioned.

    """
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
        for row in ledger.query(event_type="outcome_transitioned")
        if row.extra.get("from_state") is None and row.extra.get("record") is not None
    }


def admitted_reqs(ledger: Ledger) -> dict[str, dict[str, Any]]:
    """Return each admitted catalog REQ's record as admitted, keyed by REQ id.

    Returns:
        The `catalog_req_admitted` records.

    """
    return {
        str(row.extra["req"]): dict(row.extra["record"])
        for row in ledger.query(event_type="catalog_req_admitted")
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


def newest_approval(ledger: Ledger, outcome: str) -> dict[str, Any] | None:
    """Return the approval in force for the outcome, the newest, or None.

    Returns:
        The newest `outcome_specification_approved` row's fields, or None.

    """
    rows = [
        row.extra
        for row in ledger.query(event_type="outcome_specification_approved")
        if row.extra.get("outcome") == outcome
    ]
    return rows[-1] if rows else None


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
    `verified`, books the approval alone.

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
    if in_force is not None and (
        in_force.get("specification"),
        in_force.get("commit"),
        tuple(in_force.get("reqs") or ()),
    ) == (specification, commit, reqs):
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

    return ledger.book_checked_act(compose, then=lambda _booked: then(staged[0]))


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

    return ledger.book_checked_act(compose, then=lambda _booked: then(staged[0]))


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

    return ledger.book_checked_act(compose, then=lambda _booked: then(staged[0]))


def _intake_gap(
    outcome: str,
    intake: dict[str, Any],
    held: dict[str, dict[str, Any]],
    records: dict[str, dict[str, Any]],
) -> AdmissionGap | None:
    authorized = tuple(str(r) for r in intake.get("reqs") or ())
    wanted = {outcome: dict(intake["record"])} | {r: records[r] for r in authorized if r in records}
    missing = tuple(i for i in wanted if i not in held)
    unestablished = tuple(r for r in authorized if r not in records)
    if not missing and not unestablished:
        # Finished: every authorized id stands. Record content then belongs to the edit and
        # revision rules (an editorial revision, `decided_by` named, the approval's field),
        # never to the admission (the Path 1 review, 2026-12-21).
        return None
    divergent = tuple(i for i in wanted if i in held and held[i] != wanted[i])
    return AdmissionGap(outcome, missing, divergent, unestablished)


def _lone_req_gap(
    req: str, record: dict[str, Any], held: dict[str, dict[str, Any]]
) -> AdmissionGap | None:
    if req in held:
        return None
    return AdmissionGap(str(record.get("member_of")), (req,), (), ())


def admission_gaps(catalog: Catalog, ledger: Ledger) -> list[AdmissionGap]:
    """Read every booked admission against the store: what the store lacks or holds otherwise.

    The intake's REQ set is the authorized set; each member's record is its
    `catalog_req_admitted`. A REQ admitted by itself is read the same way.

    Returns:
        One gap per admission whose store write did not finish; empty when every one did.

    """
    held = {o.id: o.model_dump(mode="json") for o in catalog.outcomes} | {
        r.id: r.model_dump(mode="json") for r in catalog.catalog_reqs()
    }
    records = admitted_reqs(ledger)
    booked = intakes(ledger)
    covered = {str(r) for intake in booked.values() for r in intake.get("reqs") or ()}
    gaps = [_intake_gap(outcome, intake, held, records) for outcome, intake in booked.items()]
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
        approval = newest_approval(ledger, outcome.id)
        if approval is not None and approval.get("specification") != outcome.specification:
            unapplied.append(outcome.id)
    return sorted(unapplied)


def stale_approvals(catalog: Catalog, ledger: Ledger) -> list[str]:
    """Return the approved outcomes whose REQ set changed since their newest approval.

    Requirements model § 13.6 correction 2: the approval is renewed when the REQ set changes.

    Returns:
        The outcome ids, sorted.

    """
    return sorted(
        outcome.id
        for outcome in catalog.outcomes
        if (approval := newest_approval(ledger, outcome.id)) is not None
        and tuple(approval.get("reqs") or ()) != approved_req_set(catalog, outcome.id)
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
    """Return the catalog REQs whose newest proof at their current revision is SATISFIED.

    A REQ with targets is SATISFIED only when every target is (requirements model § 8.1).

    Returns:
        The REQ ids.

    """
    newest = {
        (row.extra.get("req"), row.extra.get("revision"), row.extra.get("target")): row.extra.get(
            "verdict"
        )
        for row in ledger.query(event_type="req_proof_recorded")
    }
    return frozenset(
        req.id
        for req in catalog.catalog_reqs()
        if all(
            newest.get((req.id, req.revision, target)) == "SATISFIED"
            for target in req.applies_to or (None,)
        )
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

    Proof runs one path for both specializations (RP-12 ruling 45); only a catalog
    REQ has targets to prove against.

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
