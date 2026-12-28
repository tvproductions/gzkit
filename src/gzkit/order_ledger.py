"""The order's Layer-2 writer (RP-12 O2 task 3).

`docs/governance/harbor-ro12-contractor-kit.md`: an order's lifecycle lives only
in the ledger (ruling 44), as `order_transitioned`. `gz wp order new` books
`opened` on the operator's words (ruling 52), and the order then moves `frozen`,
`commenced` and `accepted`, one step at a time, and `closed` through Gate 5 at
the order: from `accepted`, or from `opened` as a terminate (ruling 74) or as a
proceed on landed commits (REQ-0010-landed-close-on-final-point), with
the decision, the attestor, the operator's verbatim words and the field the
decision names, the others refused (ruling 73); a redirect names an order of the
same package already opened and not frozen (ruling 75). A freeze carries the risk note,
the reviewer's receipt and a baseline: a repair order's the repair REQs held on its
package (rulings 2, 45), a work order's the catalog REQs of its package's outcome
(requirements model § 13.1, W20 and W21), its package staying `initiated` (operator,
RP-5, 2026-12-22); each REQ in one live order's frozen baseline at a time,
an accepted order holding its REQs until its Gate 5 (rulings 53 and 82), never a
REQ a proceed holds at that revision (ruling 81) nor a superseded REQ, the refusal
naming each head of its chains (rulings 85 and 87), and never on an empty baseline
(ruling 61). A freeze approves exactly
the package's planned alterations no earlier order's freeze approved (ruling 63),
since a repair package never freezes itself (ruling 44). An accepted move books
`acceptance_ready`, false only on an order a stopping exit stopped (rulings 84 and
86), and is refused while a tag the order hung is not cleared, a stopped order
included (refusal 6, ruling 142), unless one open due-by line of the coordinator's
cites it, a carry the move books as `carried` (rulings 171 and 184; two such lines
refuse it, ruling 186); while a carried tag still hangs, Gate 5 takes a pause alone
(ruling 171). A proceed reads the booked readiness and is refused
when another order's proceed already holds one of its REQs at that revision
(ruling 82). A blocked order does
not move (ruling 59).

The writer takes the parsed catalog and the ledger as parameters, reads the
current state from the ledger rather than the caller, and refuses a move the
ruled grammar does not allow, writing nothing.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Literal, NoReturn, Protocol

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from gzkit.core.domain.identifiers import same_package
from gzkit.events import (
    BaselinedReq,
    CarriedTag,
    DeclaredControl,
    OrderTransitionedEvent,
    WorkPackageDecision,
)
from gzkit.models.catalog import CatalogReq, RepairReq
from gzkit.mx.inspection_points import (
    final_point_id,
    final_signed,
    landed_final,
    landed_final_recorded,
    unsigned_points,
)
from gzkit.mx.record_rows import DUE_BY, malformed_row_message, open_discrepancies
from gzkit.mx.tag_rows import order_tags
from gzkit.work_package_ledger import (
    declared_modules,
    footprint_sealed,
    hold_refusal,
    package_held_reqs,
    store_modules,
    work_package_state,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from gzkit.ledger import Ledger, LedgerEvent
    from gzkit.models.catalog import Catalog, Order, WorkPackage
    from gzkit.work_package_run import CommitRead

#: Each state's next state. A table rather than an order of states, so an edge is
#: added without reshaping the lifecycle (question 11): `closed` is Gate 5 (ruling 74).
_NEXT: dict[str | None, str | None] = {
    None: "opened",
    "opened": "frozen",
    "frozen": "commenced",
    "commenced": "accepted",
    "accepted": "closed",
    "closed": None,
}
#: The states that end an order's hold on its baseline (ruling 53): only Gate 5, since
#: an accepted order holds it until then (ruling 82); a stopping exit ends it too,
#: though the order keeps its state (`order_took_stopping_exit`).
TERMINATED: frozenset[str] = frozenset({"closed"})
#: The exits that stop a run: an order's or, for a work package, the package's.
STOPPING_EXITS: frozenset[str] = frozenset({"reopen", "terminate"})
#: The payload fields each target state carries; any other is refused.
_STATE_FIELDS: dict[str, frozenset[str]] = {
    "opened": frozenset({"operator_text"}),
    "frozen": frozenset(
        {"baseline", "risk_note", "review_receipt", "approved_alterations", "declared_controls"}
    ),
    "commenced": frozenset({"no_isolation"}),
    "accepted": frozenset({"acceptance_ready"}),
    "closed": frozenset(
        {
            "decision",
            "attestor",
            "attestation_text",
            "residual_risk",
            "superseded_by",
            "revisit_condition",
            "landed_commits",
            "landed_reqs",
        }
    ),
}
#: The field each Gate 5 decision carries (ruling 73); a decision refuses the others'.
_DECISION_FIELD: dict[str, str | None] = {
    "proceed": "residual_risk",
    "redirect": "superseded_by",
    "pause": "revisit_condition",
    "terminate": None,
}
_MOVE_FIELDS = frozenset({"order", "to_state", "evidence"})


class OrderLedgerError(ValueError):
    """An order move the ruled grammar refuses; nothing was written."""


class OrderMove(BaseModel):
    """One requested `order_transitioned` move and its state-specific fields."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    order: str = Field(..., description="The order's id")
    to_state: str = Field(..., description="The state to move to")
    evidence: str = Field(..., description="What justifies the move")
    operator_text: str | None = Field(None, description="The operator's words, at opened")
    baseline: tuple[BaselinedReq, ...] = Field((), description="The frozen REQ baseline")
    risk_note: str | None = Field(None, description="The short risk note, at frozen")
    review_receipt: str | None = Field(None, description="The nine-criteria review receipt")
    approved_alterations: tuple[str, ...] = Field((), description="Alterations approved")
    declared_controls: tuple[DeclaredControl, ...] = Field(
        (), description="The controls restored untagged, at frozen (rulings 266 and 268)"
    )
    decision: WorkPackageDecision | None = Field(None, description="The Gate 5 decision")
    attestor: str | None = Field(None, description="The Gate 5 attestor, at closed")
    attestation_text: str | None = Field(None, description="The operator's Gate 5 words")
    residual_risk: str | None = Field(None, description="The residual risk, at a proceed")
    superseded_by: str | None = Field(None, description="The order a redirect names")
    revisit_condition: str | None = Field(None, description="When a pause is revisited")
    acceptance_ready: bool | None = Field(None, description="Readiness read, at accepted")
    no_isolation: str | None = Field(
        None, description="Why an order with no tag isolates nothing, at commenced (ruling 117)"
    )
    landed_commits: tuple[str, ...] = Field(
        (), description="The landed commits a proceed from opened closes on (REQ-0010)"
    )
    landed_reqs: tuple[BaselinedReq, ...] = Field(
        (), description="The repair REQ@revisions a landed close names (REQ-0010)"
    )

    @property
    def landed(self) -> bool:
        """Say whether the move is a landed close, naming commits or REQs (REQ-0010)."""
        return bool(self.landed_commits or self.landed_reqs)


class LandedCommitReader(Protocol):
    """The port git is read through for a landed close (REQ-0010).

    A git that cannot be read raises `gzkit.mx.git_commits.CommitsUnreadableError`, never
    reads as no commit (ruling 193).
    """

    def read(self, ref: str) -> CommitRead | None:
        """Read one commit, or None when the repository holds no commit by that ref."""
        ...

    def on_main(self, sha: str) -> bool:
        """Say whether the commit is an ancestor of the repository's main branch, main."""
        ...


def _refuse(message: str) -> NoReturn:
    raise OrderLedgerError(message)


def _moves(ledger: Ledger, order: str | None = None) -> list[dict[str, object]]:
    return [
        row.extra
        for row in ledger.query(event_type="order_transitioned")
        if order is None or row.extra.get("order") == order
    ]


def order_state(ledger: Ledger, order: str) -> str | None:
    """Read the order's lifecycle state from the ledger.

    Returns:
        The state its last `order_transitioned` moved it to, or None before it is opened.

    """
    moves = _moves(ledger, order)
    return str(moves[-1]["to_state"]) if moves else None


def order_rows(ledger: Ledger, event_type: str, order: str) -> list[LedgerEvent]:
    """Read one order's rows of one run event type: its dispatches, blocks and unblocks.

    Returns:
        The rows naming the order, oldest first.

    """
    return [row for row in ledger.query(event_type=event_type) if row.extra.get("order") == order]


def order_took_stopping_exit(ledger: Ledger, order: str) -> bool:
    """Read whether an exit has stopped the order (RP-12 ruling 59).

    Returns:
        True once a `reopen` or `terminate` exit on the order is on the ledger.

    """
    return any(
        row.extra.get("exit_taken") in STOPPING_EXITS
        for row in order_rows(ledger, "work_package_unblocked", order)
    )


def order_holds(ledger: Ledger, order: str) -> dict[str, int]:
    """Read the repair REQs an order holds: its frozen baseline, once closed as proceed.

    Ruling 78: a repair REQ holds at the revision a proceed-closed order froze it; a
    landed close holds each REQ@revision it named (REQ-0006-landed-close-credit-two).

    Returns:
        Each REQ the order holds to its revision; empty unless it closed as proceed.

    """
    moves = _moves(ledger, order)
    if not moves or moves[-1].get("to_state") != "closed" or moves[-1].get("decision") != "proceed":
        return {}
    landed = moves[-1].get("landed_reqs")
    entries = landed if isinstance(landed, list) else []
    named = {str(entry["req"]): int(entry["revision"]) for entry in entries}
    return {**order_baseline(ledger, order), **named}


def booked_order_ids(ledger: Ledger, *, stream: Literal["live", "history"] = "live") -> set[str]:
    """Read every order the ledger names, so none is dropped from the store or reused.

    The store keeps every order the live stream names (ruling 52); the minter reads
    ``history``, a voided row included, so a number never returns (GHI #1351; ruling 176).

    Returns:
        The order ids.

    """
    return {
        str(row.extra["order"])
        for row in ledger.query(event_type="order_transitioned", stream=stream)
        if row.extra.get("order")
    }


def order_work_package(ledger: Ledger, order: str) -> str | None:
    """Read the package an order sits in, from its own ledger rows.

    Returns:
        The package its first `order_transitioned` names, or None before it is opened.

    """
    moves = _moves(ledger, order)
    return str(moves[0]["work_package"]) if moves else None


def order_baseline(ledger: Ledger, order: str) -> dict[str, int]:
    """Read the order's frozen baseline, REQ to revision.

    Returns:
        The baseline its last `frozen` move recorded, empty before a freeze.

    """
    frozen = [move for move in _moves(ledger, order) if move.get("to_state") == "frozen"]
    entries = frozen[-1].get("baseline") if frozen else None
    if not isinstance(entries, list):
        return {}
    return {str(entry["req"]): int(entry["revision"]) for entry in entries}


def _order(catalog: Catalog, order_id: str) -> Order:
    held = next((order for order in catalog.orders if order.id == order_id), None)
    if held is None:
        _refuse(f"Order {order_id!r} is not in data/catalog/orders.json.")
    return held


def _package(catalog: Catalog, order: Order) -> WorkPackage:
    return next(wp for wp in catalog.work_packages if wp.id == order.work_package)


def approved_alterations(ledger: Ledger, work_package: str) -> set[str]:
    """Read the alterations the package's orders' freezes have approved (RP-12 ruling 63).

    Returns:
        Those alteration ids.

    """
    approved: set[str] = set()
    for move in _moves(ledger):
        items = move.get("approved_alterations")
        if same_package(move.get("work_package"), work_package) and isinstance(items, list):
            approved.update(str(item) for item in items)
    return approved


def _check_alterations(ledger: Ledger, order: Order, package: WorkPackage, move: OrderMove) -> None:
    """Ruling 63: the freeze approves each planned alteration no earlier freeze approved."""
    due = {a.id for a in package.alterations} - approved_alterations(ledger, package.id)
    if set(move.approved_alterations) != due:
        _refuse(
            f"Order {order.id}'s freeze approves each alteration of {package.id} that no "
            f"earlier order's freeze approved: {sorted(due)} are due, "
            f"{sorted(move.approved_alterations)} were approved (RP-12 ruling 63)."
        )


def _live_holders(ledger: Ledger, order: Order) -> dict[str, str]:
    """Map each REQ another live order's frozen baseline holds to that order (ruling 53).

    Returns:
        REQ id to the order holding it.

    """
    others = booked_order_ids(ledger) - {order.id}
    return {
        req: other
        for other in sorted(others)
        if order_state(ledger, other) not in TERMINATED
        and not order_took_stopping_exit(ledger, other)
        for req in order_baseline(ledger, other)
    }


def _check_bindable(req: CatalogReq | RepairReq, order: Order, package: WorkPackage) -> None:
    """Hold a REQ to what the order binds: its package's repair REQs, or its outcome's REQs.

    A repair order binds the repair REQs held on its package (RP-12 rulings 2 and 45); a
    work order the catalog REQs of the outcome its package declares (W20, W21).
    """
    if package.kind == "work":
        if isinstance(req, CatalogReq) and req.member_of == package.outcome:
            return
        where = f"a member of {req.member_of}" if isinstance(req, CatalogReq) else "a repair REQ"
        _refuse(
            f"{req.id} is {where}; work order {order.id} freezes only catalog REQs of "
            f"{package.outcome}, the outcome its package {package.id} declares (requirements "
            "model § 13.1, W20 and W21)."
        )
    if not isinstance(req, RepairReq) or req.held_on != order.work_package:
        where = f"held on {req.held_on}" if isinstance(req, RepairReq) else "a catalog REQ"
        _refuse(
            f"{req.id} is {where}; order {order.id} freezes only the repair REQs held "
            f"on its package {order.work_package} (RP-12 rulings 2 and 45)."
        )


def _check_entry(
    held: dict[str, CatalogReq | RepairReq],
    holders: dict[str, str],
    order: Order,
    package: WorkPackage,
    entry: BaselinedReq,
) -> None:
    """One baseline entry: a REQ the order binds, outside every other live baseline."""
    req = held.get(entry.req)
    if req is None or req.revision != entry.revision:
        _refuse(f"{entry.req} at revision {entry.revision} is not a REQ the catalog holds.")
    _check_bindable(req, order, package)
    if (holder := holders.get(entry.req)) not in {None, ""}:
        _refuse(
            f"{entry.req} is in the frozen baseline of live order {holder}; a REQ "
            "sits in one live order's baseline at a time, until that order is stopped or "
            "closed (RP-12 ruling 53); an accepted order holds it until its Gate 5 (ruling "
            "82). Freeze without it, or split it with a REQ that supersedes it."
        )


def _check_frozen(catalog: Catalog, ledger: Ledger, order: Order, move: OrderMove) -> None:
    """Freeze: the note, the receipt, and a baseline of the REQs the order binds."""
    if landed_final_recorded(ledger, order.id):
        _refuse(
            f"Order {order.id}'s landed final point, {final_point_id(order.id)}, is recorded, "
            "so it is never frozen: it closes as proceed on its landed commits once that point "
            "is signed, or as terminate (REQ-0010-landed-close-on-final-point)."
        )
    if not (move.risk_note or "").strip() or not (move.review_receipt or "").strip():
        _refuse("A freeze carries the risk note and the reviewer's nine-criteria receipt.")
    package = _package(catalog, order)
    if not move.baseline:
        binds, route = (
            (f"catalog REQ of {package.outcome}", "Admit one with `uv run gz catalog req`")
            if package.kind == "work"
            else (f"repair REQ held on {package.id}", "Write one with `uv run gz wp req new`")
        )
        _refuse(
            f"Order {order.id} freezes at least one {binds}; "
            "an order frozen on nothing takes no dispatch and reaches no acceptance (RP-12 "
            f"ruling 61). {route}, then freeze on it."
        )
    held = {req.id: req for req in catalog.reqs}
    holders = _live_holders(ledger, order)
    delivered = set(package_held_reqs(ledger, order.work_package))
    successors = _req_successors(catalog)
    for entry in move.baseline:
        _check_entry(held, holders, order, package, entry)
        _check_not_superseded(successors, entry.req)
        if f"{entry.req}@{entry.revision}" in delivered:
            _refuse(
                f"{entry.req} at revision {entry.revision} is held: a proceed delivered it there "
                "(RP-12 ruling 78), so no later order freezes it at that revision (ruling 81). "
                "New work on it is a REQ that supersedes it, written with `uv run gz wp req "
                "new` (rulings 50 and 83)."
            )
    _check_declared_controls(order, move)
    _check_seal_grows(catalog, ledger, package)
    _check_alterations(ledger, order, package, move)


def _check_declared_controls(order: Order, move: OrderMove) -> None:
    """Refuse a control declared twice: each owes one red-witness point (ruling 268)."""
    written = [declared.control for declared in move.declared_controls]
    if twice := sorted({control for control in written if written.count(control) > 1}):
        _refuse(
            f"Order {order.id}'s freeze declares {', '.join(twice)} more than once; a declared "
            "control owes one red-witness point, <order-id>/red/<kind>:<name> (RP-12 rulings 266 "
            "and 268). Declare each once."
        )


def _check_not_superseded(successors: dict[str, list[str]], req: str) -> None:
    """Refuse freezing a superseded REQ, naming every REQ to freeze instead (85, 87)."""
    if (later := successors.get(req)) in (None, []):
        return
    heads = _chain_heads(successors, req)
    instead = (
        f"Freeze {' or '.join(heads)} instead (ruling 87)."
        if heads
        else "Its chain cycles, so no REQ ends it; correct one `supersedes` in "
        "data/catalog/reqs.json, as `uv run gz validate --catalog` reports (ruling 87)."
    )
    _refuse(
        f"{req} is superseded by {' and '.join(later)}, so it is retired whole (RP-12 "
        f"ruling 31) and no order freezes it (ruling 85). {instead}"
    )


def _chain_heads(successors: dict[str, list[str]], req: str) -> list[str]:
    """Name every REQ nothing supersedes that ``req``'s chains reach (rulings 85 and 87).

    A split gives one REQ two successors (ruling 53), so the chains are a tree. A head
    is a REQ no REQ supersedes; a cycle, which only a hand edit makes and the catalog
    validator refuses, has none, so the walk names none for it.

    Returns:
        The chain heads, in the order the walk reaches them.

    """
    heads: list[str] = []
    seen = {req}
    pending = list(successors.get(req, ()))
    while pending:
        current = pending.pop(0)
        if current in seen:
            continue
        seen.add(current)
        if (later := successors.get(current)) not in (None, []):
            pending.extend(later)
        else:
            heads.append(current)
    return heads


def _check_seal_grows(catalog: Catalog, ledger: Ledger, package: WorkPackage) -> None:
    """Refuse a freeze whose store dropped a path the seal declares (RP-12 ruling 71)."""
    if not footprint_sealed(ledger, package.id):
        return
    stored = store_modules(catalog, package)
    if dropped := [m for m in declared_modules(ledger, package) if m not in stored]:
        store = "work_packages" if package.kind == "repair" else "outcomes"
        _refuse(
            f"{package.id}'s store dropped {', '.join(dropped)}, which an order's freeze "
            "sealed; a sealed footprint only grows (RP-12 rulings 56 and 71). Restore each "
            f"path in data/catalog/{store}.json, then freeze again."
        )


def _check_successor(catalog: Catalog, ledger: Ledger, order: Order, successor: str) -> None:
    """Refuse a redirect's successor unless it is opened, unfrozen, in the same package."""
    held = next((o for o in catalog.orders if o.id == successor), None)
    state = order_state(ledger, successor) if held else None
    if held is None or held.id == order.id or held.work_package != order.work_package:
        _refuse(
            f"--superseded-by {successor} is not another order of {order.work_package}; a "
            "redirect names the order of the same package that supersedes it (RP-12 ruling 75)."
        )
    if state != "opened":
        _refuse(
            f"{successor} is {state or 'not opened'}; a redirect names an order already opened "
            "with `uv run gz wp order new` and not yet frozen, so it freezes next (RP-12 "
            "ruling 75)."
        )


def _check_decision_fields(move: OrderMove) -> None:
    """Refuse a decision missing its own field or carrying another's (RP-12 ruling 73)."""
    own = _DECISION_FIELD[str(move.decision)]
    if own is not None and not (getattr(move, own) or "").strip():
        _refuse(f"A {move.decision} carries {own.replace('_', '-')} (RP-12 ruling 73).")
    # Another decision's field is refused whenever it is given, blank or not.
    given = {
        f for f in _DECISION_FIELD.values() if f not in {None, ""} and getattr(move, f) is not None
    }
    if others := sorted(given - {own}):
        flags = ", ".join(f"--{f.replace('_', '-')}" for f in others)
        _refuse(f"A {move.decision} does not carry {flags} (RP-12 ruling 73).")


def _check_delivered(ledger: Ledger, order: Order) -> None:
    """Refuse a proceed on a stopped order whose acceptance never read ready (80, 84).

    The readiness is the one its `accepted` move booked; a move that booked none
    reads not ready, fail-closed.
    """
    accepted = [move for move in _moves(ledger, order.id) if move.get("to_state") == "accepted"]
    ready = bool(accepted) and accepted[-1].get("acceptance_ready") is True
    if order_took_stopping_exit(ledger, order.id) and not ready:
        _refuse(
            f"{order.id} took a stopping exit and its acceptance did not read ready, so it "
            "delivered nothing to proceed with, and a proceed would hold its REQs (RP-12 "
            "rulings 78, 80 and 84). Close it as `redirect`, `pause` or `terminate`."
        )


def carried_tags(ledger: Ledger, order_id: str) -> tuple[CarriedTag, ...]:
    """Read the carries the order's acceptance booked (ruling 184), never re-derived.

    Returns:
        Each carry its `accepted` move booked, or none when it booked none.

    """
    accepted = [
        row
        for row in ledger.query(event_type="order_transitioned")
        if row.extra.get("order") == order_id and row.extra.get("to_state") == "accepted"
    ]
    if not accepted:
        return ()
    try:
        return OrderTransitionedEvent.model_validate(accepted[-1].model_dump()).carried
    except ValidationError as exc:
        _refuse(
            malformed_row_message(
                accepted[-1], exc, f"{order_id}'s carry cannot be read", ruling=184
            )
        )


def paused_carried_tags(ledger: Ledger, order_id: str) -> frozenset[str]:
    """Read the tags a paused order's acceptance carried, which it still clears (ruling 187).

    A pause defers the order with a revisit condition rather than withdrawing it
    (ruling 30), so the order that carried a tag past acceptance clears it.

    Returns:
        The carried tags when the order's Gate 5 closed it as a pause, else none.

    """
    if not order_paused(ledger, order_id):
        return frozenset()
    return frozenset(carry.tag_id for carry in carried_tags(ledger, order_id))


def order_paused(ledger: Ledger, order_id: str) -> bool:
    """Say whether Gate 5 closed the order as a pause, its last close (ruling 30).

    Returns:
        True when the order's last close booked the decision ``pause``.

    """
    closes = [m for m in _moves(ledger, order_id) if m.get("to_state") == "closed"]
    return bool(closes) and closes[-1].get("decision") == "pause"


def carried_tags_hung(ledger: Ledger, order_id: str) -> tuple[CarriedTag, ...]:
    """Read the carries the order's acceptance booked whose tag still hangs (ruling 171).

    The one reading of "a carried tag still hangs": Gate 5's pause reads it, and so do
    the paused order's Restoration dispatch and block (rulings 187 and 188).

    Returns:
        Each booked carry whose tag is hung and not cleared, in booked order.

    """
    hung = set(order_tags(ledger, order_id).hung_uncleared)
    return tuple(carry for carry in carried_tags(ledger, order_id) if carry.tag_id in hung)


def holds_paused_carry(ledger: Ledger, order_id: str) -> bool:
    """Whether Gate 5 paused the order with a tag its acceptance carried still hung.

    Such an order still takes the Restoration dispatch that clears it (ruling 187) and
    the block an out-of-position find books on it (ruling 188).

    Returns:
        True when the order is paused and one of its carried tags still hangs.

    """
    return bool(paused_carried_tags(ledger, order_id)) and bool(carried_tags_hung(ledger, order_id))


def _check_carry_pause(ledger: Ledger, order: Order, move: OrderMove) -> None:
    """Refuse every decision but pause while a tag acceptance carried still hangs (ruling 171)."""
    if move.decision == "pause":
        return
    if still := carried_tags_hung(ledger, order.id):
        named = ", ".join(f"{c.tag_id} (carried by {c.discrepancy_id})" for c in still)
        _refuse(
            f"Order {order.id}'s acceptance carried tag(s) that still hang: {named}. While a "
            "carried tag hangs, Gate 5 takes a pause alone, since the surface is still "
            "isolated (RP-12 ruling 171, on ruling 30's pause). Close it as `pause` with "
            "--revisit-condition; the paused order's Restoration dispatch then clears the "
            "tag (ruling 187)."
        )


def _check_final_inspection(ledger: Ledger, order: Order, move: OrderMove) -> None:
    """Refuse Gate 5 but a pause until every owed point and the final point are signed.

    Rulings 18, 271 and 273. An order never frozen owes no final point (ruling 74), and a
    pause holds the order while a carried tag may still hang (ruling 171). Every owed
    point is read again here, since a stopped order's final can be signed while a tag
    still hangs, and the tag cleared after it owes points of its own (ruling 18: a
    restored control without its red witness cannot reach Gate 5).
    """
    if move.decision == "pause" or order_state(ledger, order.id) == "opened":
        return
    if unsigned := unsigned_points(ledger, order.id):
        calls = "; ".join(
            f"`uv run gz wp inspect {order.work_package} --order {order.id} --point "
            f"{point.point_id} --model <tier>`"
            for point in unsigned
        )
        _refuse(
            f"Order {order.id} owes {len(unsigned)} unsigned point(s), "
            f"{', '.join(point.point_id for point in unsigned)}, and Gate 5 waits on every "
            "point it owes, the final signature notwithstanding (RP-12 rulings 14, 18 and "
            f"243). Inspect each: {calls}; a pause alone closes without them."
        )
    if final_signed(ledger, order.id):
        return
    point = final_point_id(order.id)
    _refuse(
        f"Order {order.id} closes on its final inspection, and {point} carries no accepted "
        "inspection with no finding after the order's last tag hung or cleared (RP-12 rulings "
        "14, 271, 273 and 281). Once every other point "
        f"the order owes is signed, mint its QAI dispatch with `uv run gz wp inspect "
        f"{order.work_package} --order {order.id} --point {point} --model <tier>`, relay its "
        f"brief, and import the review with `uv run gz wp acceptance {order.id} review "
        "--receipt <path>`; a pause alone closes without it."
    )


def _opened_at(ledger: Ledger, order: Order) -> datetime:
    """Read when the order was opened, the ts of its first `order_transitioned` row."""
    row = next(r for r in ledger.query(event_type="order_transitioned") if r.id == order.id)
    return datetime.fromisoformat(str(row.ts))


def _landed_by_other_orders(ledger: Ledger, order: Order) -> dict[str, str]:
    """Read each commit another order's landed close named, mapped to that order."""
    return {
        str(sha): str(move_row.get("order"))
        for move_row in _moves(ledger)
        if move_row.get("to_state") == "closed" and move_row.get("order") != order.id
        for sha in move_row.get("landed_commits") or ()  # ty: ignore[not-iterable]
    }


def _check_commit_landed(
    commits: LandedCommitReader, order: Order, sha: str, opened: datetime
) -> None:
    """One landed commit: named by its full id, an ancestor of main, before the opening."""
    read = commits.read(sha)
    if read is None or read.sha != sha:
        found = "no commit" if read is None else f"commit {read.sha}, by an abbreviation"
        _refuse(f"--landed {sha} names {found}; a landed commit is named by its full id.")
    if not commits.on_main(sha):
        _refuse(
            f"--landed {sha} is not an ancestor of main (`git merge-base --is-ancestor`), "
            "so it has not landed (REQ-0010-landed-close-on-final-point)."
        )
    if datetime.fromisoformat(read.committed_at) >= opened:
        _refuse(
            f"--landed {sha} was committed at {read.committed_at}, not before order "
            f"{order.id} was opened at {opened.isoformat()}; a landed close names work that "
            "landed before its order existed (REQ-0010-landed-close-on-final-point)."
        )


def _check_landed_commits(
    ledger: Ledger, order: Order, move: OrderMove, commits: LandedCommitReader | None
) -> None:
    """Each landed commit: given once, closing no other order, on main before the opening."""
    given = list(move.landed_commits)
    if not given:
        _refuse(
            f"A landed close names at least one landed commit with --landed; order {order.id} "
            "named none (REQ-0010-landed-close-on-final-point)."
        )
    if twice := sorted({sha for sha in given if given.count(sha) > 1}):
        _refuse(f"--landed names {', '.join(twice)} more than once; each commit is named once.")
    named = _landed_by_other_orders(ledger, order)
    if closed := sorted(sha for sha in given if sha in named):
        _refuse(
            f"{', '.join(f'{sha} (by {named[sha]})' for sha in closed)} already closed another "
            "order's landed close; a landed commit closes one order "
            "(REQ-0010-landed-close-on-final-point)."
        )
    if commits is None:
        _refuse("A landed close reads git for its commits, and no reader was given.")
    opened = _opened_at(ledger, order)
    for sha in given:
        _check_commit_landed(commits, order, sha, opened)


def _req_successors(catalog: Catalog) -> dict[str, list[str]]:
    """Read each superseded REQ's successors from the catalog."""
    successors: dict[str, list[str]] = {}
    for req in catalog.reqs:
        if req.supersedes not in {None, ""}:
            successors.setdefault(req.supersedes, []).append(req.id)
    return successors


def _check_req_is_packages(catalog: Catalog, order: Order, entry: BaselinedReq, text: str) -> None:
    """One named REQ: in the catalog at its current revision, a repair REQ of the package."""
    req = next((held for held in catalog.reqs if held.id == entry.req), None)
    if req is None or req.revision != entry.revision:
        _refuse(f"--req {text} is not a REQ the catalog holds at its current revision.")
    if not isinstance(req, RepairReq) or req.held_on != order.work_package:
        where = f"held on {req.held_on}" if isinstance(req, RepairReq) else "a catalog REQ"
        _refuse(
            f"--req {text} is {where}; order {order.id}'s landed close names only the "
            f"repair REQs held on its package {order.work_package}."
        )


def _check_landed_reqs(catalog: Catalog, ledger: Ledger, order: Order, move: OrderMove) -> None:
    """Each named REQ: the package's own repair REQ, current, unsuperseded, unheld, unfrozen."""
    if not move.landed_reqs:
        _refuse(
            f"A landed close names at least one repair REQ with --req REQ-nnnn-<slug>@<revision>; "
            f"order {order.id} named none (REQ-0010-landed-close-on-final-point)."
        )
    written = [f"{entry.req}@{entry.revision}" for entry in move.landed_reqs]
    if twice := sorted({req for req in written if written.count(req) > 1}):
        _refuse(f"--req names {', '.join(twice)} more than once; each REQ is named once.")
    successors = _req_successors(catalog)
    delivered = set(package_held_reqs(ledger, order.work_package))
    holders = _live_holders(ledger, order)
    for entry, text in zip(move.landed_reqs, written, strict=True):
        _check_req_is_packages(catalog, order, entry, text)
        if (later := successors.get(entry.req)) is not None:
            _refuse(f"--req {text} is superseded by {' and '.join(later)}; name its successor.")
        if text in delivered:
            _refuse(
                f"--req {text} is held: a proceed delivered it there (RP-12 ruling 78), so no "
                "later order closes on it at that revision (ruling 81)."
            )
        if (holder := holders.get(entry.req)) not in {None, ""}:
            _refuse(
                f"--req {text} is in the frozen baseline of live order {holder}; a REQ another "
                "order's live frozen baseline names is that order's (RP-12 ruling 53)."
            )


def _check_landed_point(ledger: Ledger, order: Order, move: OrderMove) -> None:
    """Refuse a landed close its own final point did not read and sign for exactly its scope."""
    point = final_point_id(order.id)
    signed = landed_final(ledger, order.id)
    if signed is None:
        state = "recorded and not signed" if landed_final_recorded(ledger, order.id) else "absent"
        _refuse(
            f"Order {order.id}'s landed close waits on its own final point, {point}, which is "
            f"{state}: an accepted inspection with no finding must read exactly the commits "
            "against exactly the REQs the close names (REQ-0010-landed-close-on-final-point). "
            f"Mint it with `uv run gz wp inspect {order.work_package} --order {order.id} "
            f"--point {point} --landed <sha> --req REQ-nnnn-<slug>@<revision> --model <tier>`, "
            f"relay its brief, and import the review with `uv run gz wp acceptance {order.id} "
            "review --receipt <path>`."
        )
    if (set(signed.commits), set(signed.reqs)) != (
        set(move.landed_commits),
        set(move.landed_reqs),
    ):
        _refuse(
            f"Order {order.id}'s final point, {point}, is signed for commits "
            f"{', '.join(signed.commits)} against "
            f"{', '.join(f'{r.req}@{r.revision}' for r in signed.reqs)}, not the commits and "
            "REQs this close names; a landed close names exactly what its final point read "
            "(REQ-0010-landed-close-on-final-point)."
        )


def _check_landed(
    catalog: Catalog,
    ledger: Ledger,
    order: Order,
    move: OrderMove,
    commits: LandedCommitReader | None,
) -> None:
    """Gate 5's landed path: proceed from opened, on commits and REQs its final point signed."""
    if move.decision != "proceed":
        _refuse(
            f"A landed close is a proceed; --landed and --req are refused with {move.decision} "
            "(REQ-0010-landed-close-on-final-point)."
        )
    if (state := order_state(ledger, order.id)) != "opened":
        _refuse(
            f"Order {order.id} is {state}; a landed close proceeds from opened only, and a "
            "frozen order closes once it is accepted on its own final inspection "
            "(REQ-0010-landed-close-on-final-point; RP-12 ruling 74)."
        )
    _check_decision_fields(move)
    _check_landed_commits(ledger, order, move, commits)
    _check_landed_reqs(catalog, ledger, order, move)
    _check_landed_point(ledger, order, move)
    _check_delivered(ledger, order)


def _check_closed(
    catalog: Catalog,
    ledger: Ledger,
    order: Order,
    move: OrderMove,
    commits: LandedCommitReader | None = None,
) -> None:
    """Check Gate 5 at the order: the words, the decision and its fields (73 to 75, 80, 82, 84)."""
    if not (move.attestor or "").strip() or not (move.attestation_text or "").strip():
        _refuse(
            f"Order {order.id} closes only through Gate 5: an attestor and the operator's "
            "verbatim words, --attestation-text (AGENTS.md § Attestation)."
        )
    if move.decision is None:
        _refuse("Gate 5 records one of proceed, redirect, pause or terminate (RP-12 ruling 30).")
    if move.landed:
        _check_landed(catalog, ledger, order, move, commits)
        return
    if order_state(ledger, order.id) == "opened" and move.decision != "terminate":
        _refuse(
            f"Order {order.id} was never frozen and holds no REQ, so it closes only as "
            "terminate, or as proceed on landed commits with --landed and --req once its own "
            "final point is signed for them; a frozen order closes once it is accepted (RP-12 "
            "ruling 74; REQ-0010-landed-close-on-final-point)."
        )
    _check_decision_fields(move)
    _check_carry_pause(ledger, order, move)
    _check_final_inspection(ledger, order, move)
    if move.decision == "redirect":
        _check_successor(catalog, ledger, order, str(move.superseded_by))
    if move.decision == "proceed":
        _check_delivered(ledger, order)
        _check_not_held(ledger, order)


def _check_commenced(ledger: Ledger, order: Order, move: OrderMove) -> None:
    """Hold commencement on the order's tags: each hung, or none and a stated reason.

    Ruling 108 waits on every tag issued on the order; ruling 117 has an order with
    none commence only on the coordinator's stated no-isolation, refused when a tag
    is issued; ruling 143 excuses a stopped order, which does no work. Ruling 243
    waits on an accepted (I) review at each tag's hanging point.
    """
    stated = move.no_isolation
    if stated is not None and not stated.strip():
        _refuse(
            "--no-isolation is blank. An order with no tag commences on a stated reason that "
            "the repair isolates nothing (RP-12 ruling 117); state why, or issue the tags."
        )
    tags = order_tags(ledger, order.id)
    if tags.issued and stated is not None:
        _refuse(
            f"Order {order.id} has {len(tags.issued)} tag(s) issued "
            f"({', '.join(tags.issued)}), so it isolates something and --no-isolation is "
            "refused (RP-12 ruling 117). Commence it without the option once every tag is hung."
        )
    if order_took_stopping_exit(ledger, order.id):
        return
    if not tags.issued and stated is None:
        _refuse(
            f"Order {order.id} has no tag issued. An order commences once every surface it "
            "isolates has its tag hung, or on the coordinator's stated reason that it "
            "isolates nothing (RP-12 rulings 108 and 117). Issue its tags with `uv run gz wp "
            f'tag issue {order.id}`, or commence it with `--no-isolation "<why>"`.'
        )
    if tags.unhung:
        _refuse(
            f"Order {order.id} has tag(s) issued and not hung: {', '.join(tags.unhung)}. It "
            "commences only once every tag issued on it is hung, so no work runs on a "
            "surface not yet isolated (RP-12 ruling 108). Book a Repair dispatch on the "
            f"frozen order (`uv run gz wp dispatch {order.work_package} --order {order.id} "
            "--role Repair --model <tier>`) and have its subagent run `uv run gz wp tag "
            "hang <TAG-id> --dispatch D-<id>` for each, then commence."
        )
    if unsigned := unsigned_points(ledger, order.id, "hang"):
        names = ", ".join(point.point_id for point in unsigned)
        _refuse(
            f"Order {order.id} has hung tag(s) no inspector has checked: {names}. It "
            "commences only once each tag hanging carries an accepted (I) review with no "
            "finding, so no work runs on an isolation unchecked (RP-12 rulings 14 and 243). "
            f"Mint each point's QAI dispatch with `uv run gz wp inspect {order.work_package} "
            f"--order {order.id} --point <TAG-id>/hang --model <tier>`, relay its brief, and "
            f"import the review with `uv run gz wp acceptance {order.id} review --receipt "
            "<path>`, then commence."
        )


def _carrying_lines(ledger: Ledger, order_id: str) -> dict[str, list[str]]:
    """Map each tag of the order to the open lines that may carry it (ruling 171).

    A line carries a tag when it is open, graded *due by a named event*, recorded by
    the coordinator's unstamped call (no dispatch, ruling 114's mark), on the order,
    and cites the tag.

    Returns:
        Each cited tag with the ids of the lines citing it, oldest first.

    """
    lines: dict[str, list[str]] = {}
    for line in open_discrepancies(ledger):
        record = line.record
        if (
            record.order == order_id
            and record.grade == DUE_BY
            and record.dispatch_id is None
            and record.tag_id is not None
        ):
            lines.setdefault(record.tag_id, []).append(record.discrepancy_id)
    return lines


class CarryStanding(BaseModel):
    """Each hung tag of an order, read against the lines that may carry it (171, 184, 186)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    carried: tuple[CarriedTag, ...] = Field(..., description="Tags one open line carries")
    uncarried: tuple[str, ...] = Field(..., description="Hung tags no line carries")
    doubled: tuple[tuple[str, tuple[str, ...]], ...] = Field(
        ..., description="Hung tags two or more lines carry, each with its lines"
    )


def carry_standing(ledger: Ledger, order_id: str) -> CarryStanding:
    """Read each hung tag of the order against its carrying lines, once (rulings 171, 186).

    The one reading both the acceptance refusal and the booked carry take: a tag one
    open line carries is carried, a tag no line carries holds acceptance, and a tag two
    or more lines carry holds it too (ruling 186).

    Returns:
        The order's carried, uncarried and doubly carried tags, each in issue order.

    """
    lines = _carrying_lines(ledger, order_id)
    hung = order_tags(ledger, order_id).hung_uncleared
    return CarryStanding(
        carried=tuple(
            CarriedTag(tag_id=tag, discrepancy_id=lines[tag][0])
            for tag in hung
            if len(lines.get(tag, ())) == 1
        ),
        uncarried=tuple(tag for tag in hung if lines.get(tag) in (None, [])),
        doubled=tuple((tag, tuple(lines[tag])) for tag in hung if len(lines.get(tag, ())) > 1),
    )


def hung_tag_refusal(ledger: Ledger, order: Order) -> str | None:
    """Say why a tag the order hung and nobody cleared holds its acceptance (refusal 6).

    Ruling 142 refused every hung tag, a stopped order's included (ruling 135), until
    O4's discrepancy record admitted a carry; ruling 171 admits a tag one open due-by
    line of the coordinator's cites, and ruling 186 holds a tag two such lines cite.
    Read by the writer and by `gz wp order accept`, which names it beside its other
    blockers.

    Returns:
        The refusal naming each tag held and its recovery, or None when none is held.

    """
    standing = carry_standing(ledger, order.id)
    refusals: list[str] = []
    if standing.uncarried:
        first = standing.uncarried[0]
        refusals.append(
            f"Order {order.id} has tag(s) hung, not cleared and not carried: "
            f"{', '.join(standing.uncarried)}. It is accepted only once every tag it hung is "
            "cleared or carried, so no surface is left isolated past acceptance unrecorded "
            "(refusal 6; RP-12 rulings 129, 142 and 171). To clear one, the coordinator "
            f"authorizes the clearance (`uv run gz wp tag authorize {first}`), books a "
            f"Restoration dispatch (`uv run gz wp dispatch {order.work_package} --order "
            f"{order.id} --role Restoration --model <tier>`), and its subagent runs `uv run gz "
            f"wp tag clear {first} --dispatch D-<id> --position-found <position>`. To carry "
            "one, the coordinator records a line graded due by a named event that cites it "
            f"(`uv run gz wp discrepancy record --order {order.id} --tag {first} --grade "
            'due-by-event --due-by "<event>" --source left-broken --slug <slug> --description '
            '"<what>"`); its Gate 5 then takes a pause alone, and the paused order\'s '
            "Restoration dispatch clears the tag (ruling 187). Then accept."
        )
    if standing.doubled:
        named = "; ".join(f"{tag} by {', '.join(ids)}" for tag, ids in standing.doubled)
        refusals.append(
            f"Order {order.id} has tag(s) carried by more than one open line: {named}. One "
            "line carries a tag, so its due-by event is never chosen silently (RP-12 ruling "
            "186). Clear all but one, citing the entry or the open issue that settles it "
            "(`uv run gz wp discrepancy clear <DSC-id> --entry <ENT-id>` or `--ghi <n>`), "
            "then accept."
        )
    return "\n".join(refusals) or None


def _check_accepted(ledger: Ledger, order: Order, move: OrderMove) -> None:
    """Refuse an acceptance that books no readiness, a held tag, or an unstopped one not ready.

    Rulings 86, 142 and 171: a hung tag neither cleared nor carried by one open due-by
    line holds it whatever its stop (refusal 6), and so does one two lines carry (186).
    """
    if move.acceptance_ready is None:
        _refuse(
            f"Order {order.id}'s acceptance books whether it read ready, `acceptance_ready`, "
            "which its Gate 5 reads (RP-12 rulings 84 and 86)."
        )
    if (refusal := hung_tag_refusal(ledger, order)) not in {None, ""}:
        _refuse(refusal)
    if not move.acceptance_ready and not order_took_stopping_exit(ledger, order.id):
        _refuse(
            f"Order {order.id} took no stopping exit, so it is accepted only once its "
            "acceptance reads ready (RP-12 rulings 60 and 86)."
        )


def _check_not_held(ledger: Ledger, order: Order) -> None:
    """Refuse a proceed whose baseline another order's proceed already holds (ruling 82)."""
    held = set(package_held_reqs(ledger, order.work_package))
    baseline = order_baseline(ledger, order.id)
    if twice := sorted(f"{r}@{v}" for r, v in baseline.items() if f"{r}@{v}" in held):
        _refuse(
            f"{', '.join(twice)} already holds through another order's proceed (RP-12 ruling "
            f"78), so {order.id}'s proceed would hold it twice (ruling 82). Close it as "
            "`redirect`, `pause` or `terminate`."
        )


def _check_move(
    catalog: Catalog,
    ledger: Ledger,
    order: Order,
    move: OrderMove,
    commits: LandedCommitReader | None = None,
) -> None:
    stray = sorted(move.model_fields_set - _MOVE_FIELDS - _STATE_FIELDS[move.to_state])
    if stray:
        _refuse(f"A move to {move.to_state} does not carry {', '.join(stray)}.")
    if move.to_state == "opened" and not (move.operator_text or "").strip():
        _refuse(f"Order {order.id} is opened on the operator's words; none were given.")
    package_state = work_package_state(ledger, order.work_package)
    if package_state != "initiated":
        _refuse(
            f"Work package {order.work_package} is {package_state or 'not initiated'}; an order "
            "moves only while its package is initiated and not closed, since the "
            "package's close reads every order's Gate 5 (RP-12 rulings 2 and 44)."
        )
    if move.to_state == "frozen":
        _check_frozen(catalog, ledger, order, move)
    if move.to_state == "commenced":
        _check_commenced(ledger, order, move)
    if move.to_state == "accepted":
        _check_accepted(ledger, order, move)
    if move.to_state == "closed":
        _check_closed(catalog, ledger, order, move, commits)


def order_move_refusal(ledger: Ledger, order: Order, to_state: str) -> str | None:
    """Say why the order's lifecycle or block refuses the move, or None when it may move.

    Read before the move's own checks, by the writer and by the verbs, so a refusal
    names the lifecycle or the block (RP-12 ruling 59) before readiness or the seal.

    Returns:
        The refusal, or None when the move is the next step and the order is not blocked.

    """
    current = order_state(ledger, order.id)
    expected = _NEXT.get(current)
    # An order never frozen holds no REQ, so Gate 5 may withdraw it (ruling 74).
    allowed = {expected, "closed"} if current == "opened" else {expected}
    if to_state not in allowed:
        closing = (
            " An order closes from accepted, or from opened as a terminate (RP-12 ruling 74)"
            " or as a proceed on landed commits (REQ-0010-landed-close-on-final-point)."
            if to_state == "closed"
            else ""
        )
        return (
            f"Order {order.id} cannot move from {current or 'nothing'} to {to_state!r}; "
            f"the lifecycle allows {expected or 'no move'} from here.{closing}"
        )
    return hold_refusal(
        ledger,
        order.work_package,
        order.id,
        own=lambda hold: (
            f"Order {order.id} is blocked on the {hold.resolver}; it does not move until "
            f"{hold.lift()} records its resolution (RP-12 rulings 13 and 59)."
        ),
        acts="moves",
    )


def record_order_transition(
    catalog: Catalog,
    ledger: Ledger,
    move: OrderMove,
    *,
    commits: LandedCommitReader | None = None,
    prepare: Callable[[Ledger], Catalog] | None = None,
) -> OrderTransitionedEvent:
    """Book one lifecycle move for an order, or refuse it and write nothing.

    A proceed on an order a stopping exit excused is refused unless its `accepted`
    move booked `acceptance_ready` true, fail-closed (rulings 80 and 84). An
    `accepted` move that books no `acceptance_ready`, or books it false on an order
    no stopping exit stopped, is refused (ruling 86). A landed close, a proceed from
    `opened` on landed commits, reads git through *commits* (REQ-0010).

    The checks and the write are one act under the ledger's write lock: checked before
    the lock, two writers each passed on a reading the other's row made stale, and two
    orders closed on one landed commit or a freeze booked on a REQ a landed close had
    just come to hold (RO-0002 review round 2; GHI #1451 moves the other writers). *prepare*
    reads the catalog again inside the lock, so a freeze or a landed close is checked against
    an edit booked since the caller read the store (REQ-0024 criterion 17); without it the
    move is checked against *catalog*.

    Returns:
        The event booked.

    """
    if not move.evidence.strip():
        _refuse("A transition names what justifies it; evidence is empty.")

    def compose(current: Ledger) -> OrderTransitionedEvent:
        held = catalog if prepare is None else prepare(current)
        return _transition_event(held, current, _order(held, move.order), move, commits)

    return ledger.book_checked(compose)


def _transition_event(
    catalog: Catalog,
    ledger: Ledger,
    order: Order,
    move: OrderMove,
    commits: LandedCommitReader | None,
) -> OrderTransitionedEvent:
    """Check *move* against *ledger* as it stands and compose its event; refuse by raising.

    Run by :meth:`Ledger.book_checked` under the write lock, so every read here sees
    each row committed before it and none can commit before the event is booked.

    Returns:
        The event to book.

    """
    current = order_state(ledger, order.id)
    if (refusal := order_move_refusal(ledger, order, move.to_state)) not in {None, ""}:
        _refuse(refusal)
    _check_move(catalog, ledger, order, move, commits)
    return OrderTransitionedEvent.model_validate(
        {
            **move.model_dump(exclude_unset=True),
            "event": "order_transitioned",
            "id": order.id,
            "work_package": order.work_package,
            "from_state": current,
            "evidence": move.evidence.strip(),
            "modules": (
                store_modules(catalog, _package(catalog, order))
                if move.to_state == "frozen"
                else ()
            ),
            # Ruling 184: acceptance books each carry it admitted, which Gate 5 reads.
            "carried": (
                carry_standing(ledger, order.id).carried if move.to_state == "accepted" else ()
            ),
            # The attestor is an identity, stripped as the package writer strips it; the
            # operator's words are booked verbatim (AGENTS.md § Attestation).
            "attestor": move.attestor.strip() if move.attestor not in {None, ""} else None,
        }
    )
