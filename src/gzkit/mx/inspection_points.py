"""The (I) points a repair order owes and which an inspection signs (RP-12 O6 task 2).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: every repair order carries
an (I) point at each tag hanging, at each clearing, at each restored control's red
witness and at its final inspection (ruling 14); the four kinds are the closed set
`gzkit.events.InspectionPointKind`. A tag's hanging and clearing are read from the
tag-out log's events (ruling 242); a red witness is owed by each tag the order cleared
on a `validator`, `check` or `hook` surface and by each control its freeze declares
(rulings 266 and 268). The final inspection is not an owed point: it is owed once
every owed point is signed, and gates the order's close (ruling 271).

A point is signed by an accepted (I) review with no finding, booked on the order's
`acceptance_recorded` row with its check tier `inspection` and the point its QAI
dispatch names (rulings 15, 244 and 247). A hanging point gates the order's
commencement and every owed point its readiness (ruling 243).

A leaf, like `gzkit.mx.tag_rows`: it imports the events, the tag rows and the review
envelope's scanner, so the order's ledger and the acceptance store read points
through it without a cycle.
"""

import hashlib
import json
import re
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from gzkit.acceptance import ReviewResponse, review_objects
from gzkit.events import (
    INSPECTION_POINT_PATTERN,
    BaselinedReq,
    DeclaredControl,
    InspectionPointKind,
    TagClearanceAuthorizedEvent,
    TagClearedEvent,
    TagHungEvent,
    TagIssuedEvent,
)
from gzkit.mx.record_rows import malformed_row_message
from gzkit.mx.tag_rows import tag_clearances, tag_clears, tag_hangs, tag_issues

if TYPE_CHECKING:
    from gzkit.ledger import Ledger, LedgerEvent

_POINT = re.compile(f"^{INSPECTION_POINT_PATTERN}$")
#: The tag surface kinds whose clearing restores a control, owing a red witness (ruling 266).
RED_WITNESS_SURFACES: frozenset[str] = frozenset({"validator", "check", "hook"})


class InspectionPoint(BaseModel):
    """One (I) point an order owes, with the events it is read from (rulings 242, 266, 268).

    A tag's point carries the tag's events; a declared control's red witness carries the
    control its order's freeze declared, and no tag.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    point_id: str = Field(..., description="The point's id, as `gz wp inspect --point` takes it")
    kind: InspectionPointKind = Field(..., description="The point's kind (ruling 14)")
    order: str = Field(..., description="The order that owes it")
    work_package: str = Field(..., description="The order's repair package")
    issue: TagIssuedEvent | None = Field(None, description="The tag's issue, its line item")
    hang: TagHungEvent | None = Field(None, description="The tag's hang")
    control: DeclaredControl | None = Field(
        None, description="The control a freeze declared, at its red witness (ruling 268)"
    )
    clearance: TagClearanceAuthorizedEvent | None = Field(
        None, description="The clearance authorized, at a clearing point"
    )
    clear: TagClearedEvent | None = Field(None, description="The clear, at a clearing point")


def point_id(tag_id: str, kind: InspectionPointKind) -> str:
    """Name a tag's point as `gz wp inspect --point` takes it (rulings 245 and 268).

    Returns:
        ``<TAG-id>/<kind>``.

    """
    return f"{tag_id}/{kind}"


def declared_point_id(order: str, control: str) -> str:
    """Name a declared control's red-witness point (ruling 268).

    Returns:
        ``<order-id>/red/<kind>:<name>``.

    """
    return f"{order}/red/{control}"


def final_point_id(order: str) -> str:
    """Name an order's final-inspection point (ruling 271).

    Returns:
        ``<order-id>/final``.

    """
    return f"{order}/final"


def is_point_id(text: str) -> bool:
    """Say whether *text* is a point id in the grammar rulings 245, 268 and 271 fix.

    Returns:
        True for ``<TAG-id>/hang``, ``<TAG-id>/clear``, ``<TAG-id>/red``,
        ``<order-id>/red/<kind>:<name>`` or ``<order-id>/final``.

    """
    return _POINT.match(text) is not None


def _tag_kinds(issue: TagIssuedEvent, *, cleared: bool) -> tuple[InspectionPointKind, ...]:
    """Read the kinds a hung tag owes: its hanging, then its clearing and red witness (266)."""
    if not cleared:
        return ("hang",)
    return (
        ("hang", "clear", "red")
        if issue.surface_kind in RED_WITNESS_SURFACES
        else (
            "hang",
            "clear",
        )
    )


class InspectionPointError(ValueError):
    """An order's (I) points cannot be read from a row its shape does not admit."""


def declared_controls(ledger: Ledger, order: str) -> tuple[DeclaredControl, ...]:
    """Read the controls the order's last freeze declared (rulings 266 and 268).

    Returns:
        The declared controls, in the freeze's order; none before a freeze.

    Raises:
        InspectionPointError: The freeze's row books a declared control its model does
            not admit, named with the void that recovers it (ruling 212's pattern).

    """
    frozen = [
        row
        for row in ledger.query(event_type="order_transitioned")
        if row.extra.get("order") == order and row.extra.get("to_state") == "frozen"
    ]
    if not frozen:
        return ()
    held: Any = frozen[-1].extra.get("declared_controls")
    try:
        return tuple(DeclaredControl.model_validate(entry) for entry in held or ())
    except ValidationError as exc:
        reading = f"{order}'s declared controls cannot be read"
        raise InspectionPointError(
            malformed_row_message(frozen[-1], exc, reading, ruling=268)
        ) from exc


def owed_points(ledger: Ledger, order: str) -> list[InspectionPoint]:
    """Read the (I) points an order owes (rulings 14, 242, 266 and 268).

    One per tag it hung and one per tag it cleared; a red witness per tag it cleared on
    a `validator`, `check` or `hook` surface, and per control its freeze declared.

    Returns:
        The points: each tag's in its issue order, hanging, clearing, then red witness;
        then each declared control's red witness, in the freeze's order.

    """
    hangs, clearances, clears = tag_hangs(ledger), tag_clearances(ledger), tag_clears(ledger)
    points: list[InspectionPoint] = []
    for issue in tag_issues(ledger):
        hang = hangs.get(issue.tag_id)
        if issue.order != order or hang is None:
            continue
        clear = clears.get(issue.tag_id)
        points.extend(
            InspectionPoint(
                point_id=point_id(issue.tag_id, kind),
                kind=kind,
                order=order,
                work_package=issue.work_package,
                issue=issue,
                hang=hang,
                clearance=clearances.get(issue.tag_id) if kind != "hang" else None,
                clear=clear if kind != "hang" else None,
            )
            for kind in _tag_kinds(issue, cleared=clear is not None)
        )
    controls = declared_controls(ledger, order)
    if controls:
        package = _order_package(ledger, order)
        points.extend(
            InspectionPoint(
                point_id=declared_point_id(order, control.control),
                kind="red",
                order=order,
                work_package=package,
                control=control,
            )
            for control in controls
        )
    return points


def _order_package(ledger: Ledger, order: str) -> str:
    """Read the package an order's moves name; an order with a freeze has one."""
    return next(
        str(row.extra["work_package"])
        for row in ledger.query(event_type="order_transitioned")
        if row.extra.get("order") == order
    )


def review_id(payload: dict[str, Any]) -> str:
    """Name a review row by the id replay gives its review: its receipt's SHA-256 digest.

    Returns:
        The digest `gzkit.acceptance_store.review_from_receipt` names the review by.

    """
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


class BookedReview(BaseModel):
    """One review row of an order as the ledger booked it, with its judgment (ruling 253)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    review_id: str = Field(..., description="The review's id, its receipt's digest")
    check_tier: str | None = Field(None, description="The check tier its import bound")
    dispatch_id: str | None = Field(None, description="The reviewer's dispatch its import bound")
    point: str | None = Field(None, description="The (I) point an inspection signs")
    judgment: ReviewResponse = Field(..., description="The review's one judgment")


def booked_review(ledger: Ledger, order: str, wanted: str) -> BookedReview | None:
    """Read one review an order's acceptance booked, by its id, as replay would read it.

    Returns:
        The review, or None when the order books no readable review by that id.

    """
    for row in ledger.query(event_type="acceptance_recorded"):
        payload: Any = row.extra.get("payload")
        if row.id != order or row.extra.get("record_type") != "review":
            continue
        if not isinstance(payload, dict) or review_id(payload) != wanted:
            continue
        judgment = _judgment(payload)
        if judgment is None:
            return None
        return BookedReview(
            review_id=wanted,
            check_tier=row.extra.get("check_tier"),
            dispatch_id=row.extra.get("dispatch_id"),
            point=row.extra.get("point"),
            judgment=judgment,
        )
    return None


def _judgment(payload: dict[str, Any]) -> ReviewResponse | None:
    """Read a review row's one judgment as replay reads it, or None where replay would refuse.

    The receipt is a successful ARB step's, holding exactly one review envelope that
    validates (`gzkit.acceptance_store.review_from_receipt`, whose module imports this
    leaf, so the checks a signature turns on are repeated here).

    Returns:
        The judgment, or None.

    """
    run_id = payload.get("run_id")
    if (
        payload.get("schema") != "gzkit.arb.step_receipt.v1"
        or payload.get("exit_status") != 0
        or not str(run_id).startswith("arb-step-")
    ):
        return None
    found = review_objects(str(payload.get("stdout_tail", "")))
    found.extend(review_objects(str(payload.get("stderr_tail", ""))))
    if len(found) != 1:
        return None
    try:
        return ReviewResponse.model_validate(found[0])
    except ValidationError:
        return None


def _signs(row: LedgerEvent) -> str | None:
    """Read the point a review row signs: an accepted inspection with no finding.

    Returns:
        The point's id, or None for a row that signs nothing.

    """
    extra = row.extra
    point = extra.get("point")
    if extra.get("record_type") != "review" or extra.get("check_tier") != "inspection":
        return None
    payload: Any = extra.get("payload")
    if not isinstance(point, str) or not isinstance(payload, dict):
        return None
    judgment = _judgment(payload)
    if judgment is None or judgment.stage != "inspection":
        return None
    return point if judgment.verdict == "accepted" and not judgment.findings else None


def signed_points(ledger: Ledger, order: str) -> set[str]:
    """Read the points an accepted (I) review with no finding signs on an order (ruling 247).

    Returns:
        The signed points' ids.

    """
    return {
        signed
        for row in ledger.query(event_type="acceptance_recorded")
        if row.id == order and (signed := _signs(row)) is not None
    }


def owes_final(ledger: Ledger, order: str) -> bool:
    """Say whether the order owes a final inspection: it was frozen (rulings 74 and 271).

    Returns:
        True once the order was ever frozen; an order never frozen owes none.

    """
    return any(
        row.extra.get("order") == order and row.extra.get("to_state") == "frozen"
        for row in ledger.query(event_type="order_transitioned")
    )


def final_point(ledger: Ledger, order: str) -> InspectionPoint | None:
    """Read the order's final-inspection point, once it is owed (rulings 271 and 273).

    Returns:
        ``<order-id>/final`` once the order was frozen and every point it owes is signed;
        None before then, and for an order never frozen, which owes none.

    """
    if not owes_final(ledger, order) or unsigned_points(ledger, order):
        return None
    return InspectionPoint(
        point_id=final_point_id(order),
        kind="final",
        order=order,
        work_package=_order_package(ledger, order),
    )


#: The rows that change what an order's final inspection judges: a tag hung or cleared on it.
_TAG_OUT_ROWS = frozenset({"tag_hung", "tag_cleared"})


def final_signed(ledger: Ledger, order: str) -> bool:
    """Say whether an accepted (I) review with no finding signs the order's final point.

    The final judges the record as it then stands, every tag the order hung cleared and its
    surfaces restored, so it counts only once it follows the order's last hang or clear: a
    tag-out row after it makes a new final owed (RP-12 ruling 281).

    Returns:
        True once ``<order-id>/final`` is signed after the order's last tag-out row (rulings
        271 and 281).

    """
    final, signed = final_point_id(order), False
    for row in ledger.read_all():
        if row.event in _TAG_OUT_ROWS and row.extra.get("order") == order:
            signed = False
        elif row.event == "acceptance_recorded" and row.id == order and _signs(row) == final:
            signed = True
    return signed


def unsigned_points(
    ledger: Ledger, order: str, kind: InspectionPointKind | None = None
) -> list[InspectionPoint]:
    """Read the owed points that hold the order and no (I) review signs (ruling 243).

    A red witness holds nothing: breaking or undoing code to see a test fail is a chore,
    never a gate (operator ruling 2026-12-29, reversing RP-12 rulings 267 and 274). The point
    stays owed, so it can still be inspected and is never reported as signed.

    Returns:
        The unsigned points, in owed order.

    """
    signed = signed_points(ledger, order)
    return [
        point
        for point in owed_points(ledger, order)
        if point.kind != "red" and point.point_id not in signed and kind in {None, point.kind}
    ]


class LandedFinal(BaseModel):
    """What a landed final point read: the commits against the repair REQs (REQ-0010)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    dispatch_id: str = Field(..., description="The QAI dispatch that recorded the point")
    commits: tuple[str, ...] = Field(..., description="The landed commits, as given")
    reqs: tuple[BaselinedReq, ...] = Field(..., description="The REQ@revisions, as given")


def _landed_dispatches(ledger: Ledger, order: str) -> dict[str, LandedFinal]:
    """Read each QAI dispatch on the order's final point that records a landed scope.

    Returns:
        Each such dispatch's id to the scope it records, in booked order.

    """
    final, landed = final_point_id(order), {}
    for row in ledger.query(event_type="work_package_dispatched"):
        extra = row.extra
        commits: Any = extra.get("landed_commits")
        if extra.get("order") != order or extra.get("subject") != final or not commits:
            continue
        held = str(extra.get("dispatch_id"))
        reqs: Any = extra.get("landed_reqs") or ()
        landed[held] = LandedFinal(
            dispatch_id=held,
            commits=tuple(str(commit) for commit in commits),
            reqs=tuple(BaselinedReq.model_validate(req) for req in reqs),
        )
    return landed


def landed_final_recorded(ledger: Ledger, order: str) -> bool:
    """Say whether the order's landed final point is recorded (REQ-0010).

    Recorded is minted: a QAI dispatch on ``<order-id>/final`` that reads landed commits
    against repair REQs, reviewed or not. An order whose landed final point is recorded is
    never frozen.

    Returns:
        True once such a dispatch is booked on the order.

    """
    return bool(_landed_dispatches(ledger, order))


def landed_final(ledger: Ledger, order: str) -> LandedFinal | None:
    """Read the scope the order's signed landed final point read (REQ-0010).

    Signed is the recorded point's QAI dispatch bound to an accepted (I) review with no
    finding on ``<order-id>/final``, after the order's last tag-out row (ruling 281).

    Returns:
        The commits and REQ@revisions the signing dispatch recorded, or None when no
        review signs a landed final point of the order.

    """
    landed, signed = _landed_dispatches(ledger, order), None
    final = final_point_id(order)
    for row in ledger.read_all():
        if row.event in _TAG_OUT_ROWS and row.extra.get("order") == order:
            signed = None
        elif row.event == "acceptance_recorded" and row.id == order and _signs(row) == final:
            signed = landed.get(str(row.extra.get("dispatch_id")))
    return signed
