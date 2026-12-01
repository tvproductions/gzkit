"""The (I) points a repair order owes and which an inspection signs (RP-12 O6 task 2).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: every repair order carries
an (I) point at each tag hanging, at each clearing, at each restored control's red
witness and at its final inspection (ruling 14); the four kinds are the closed set
`gzkit.events.InspectionPointKind`, and a tag's hanging and clearing are owed today,
read from the tag-out log's events (ruling 242), task 4 adding the other two.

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
    InspectionPointKind,
    TagClearanceAuthorizedEvent,
    TagClearedEvent,
    TagHungEvent,
    TagIssuedEvent,
)
from gzkit.mx.tag_rows import tag_clearances, tag_clears, tag_hangs, tag_issues

if TYPE_CHECKING:
    from gzkit.ledger import Ledger, LedgerEvent

_POINT = re.compile(f"^{INSPECTION_POINT_PATTERN}$")


class InspectionPoint(BaseModel):
    """One (I) point an order owes, with the tag-out events it is read from (ruling 242)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    point_id: str = Field(..., description="The point's id, <TAG-id>/hang or <TAG-id>/clear")
    kind: InspectionPointKind = Field(..., description="The point's kind (ruling 14)")
    order: str = Field(..., description="The order that owes it")
    work_package: str = Field(..., description="The order's repair package")
    issue: TagIssuedEvent = Field(..., description="The tag's issue, its whole line item")
    hang: TagHungEvent = Field(..., description="The tag's hang")
    clearance: TagClearanceAuthorizedEvent | None = Field(
        None, description="The clearance authorized, at a clearing point"
    )
    clear: TagClearedEvent | None = Field(None, description="The clear, at a clearing point")


def point_id(tag_id: str, kind: InspectionPointKind) -> str:
    """Name a tag's point as `gz wp inspect --point` takes it (ruling 245).

    Returns:
        ``<TAG-id>/<kind>``.

    """
    return f"{tag_id}/{kind}"


def is_point_id(text: str) -> bool:
    """Say whether *text* is a point id in the grammar rulings 245, 268 and 271 fix.

    Returns:
        True for ``<TAG-id>/hang``, ``<TAG-id>/clear``, ``<TAG-id>/red``,
        ``<ORD-id>/red/<kind>:<name>`` or ``<ORD-id>/final``.

    """
    return _POINT.match(text) is not None


def owed_points(ledger: Ledger, order: str) -> list[InspectionPoint]:
    """Read the (I) points an order owes: one per tag it hung, one per tag it cleared.

    Returns:
        The points, in the tags' issue order, each hanging before its clearing.

    """
    hangs, clearances, clears = tag_hangs(ledger), tag_clearances(ledger), tag_clears(ledger)
    points: list[InspectionPoint] = []
    for issue in tag_issues(ledger):
        hang = hangs.get(issue.tag_id)
        if issue.order != order or hang is None:
            continue
        clear = clears.get(issue.tag_id)
        kinds: tuple[InspectionPointKind, ...] = ("hang",) if clear is None else ("hang", "clear")
        points.extend(
            InspectionPoint(
                point_id=point_id(issue.tag_id, kind),
                kind=kind,
                order=order,
                work_package=issue.work_package,
                issue=issue,
                hang=hang,
                clearance=clearances.get(issue.tag_id) if kind == "clear" else None,
                clear=clear if kind == "clear" else None,
            )
            for kind in kinds
        )
    return points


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


def unsigned_points(
    ledger: Ledger, order: str, kind: InspectionPointKind | None = None
) -> list[InspectionPoint]:
    """Read the owed points no (I) review signs, of one kind or every kind (ruling 243).

    Returns:
        The unsigned points, in owed order.

    """
    signed = signed_points(ledger, order)
    return [
        point
        for point in owed_points(ledger, order)
        if point.point_id not in signed and kind in {None, point.kind}
    ]
