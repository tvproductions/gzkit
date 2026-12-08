"""Sign an order's (I) points in a fixture ledger, as a QAI's imported review books them.

Ruling 243 holds a tagged order's commencement until each tag's hanging point carries an
accepted (I) review with no finding, and readiness until every owed point does. A test
that commences or accepts a tagged order but is not about inspection signs the points
here, with the row the import books: an `acceptance_recorded` review row, its check
tier `inspection`, its point and a dispatch, over a receipt that replays.
"""

import json
import secrets
import uuid
from typing import TYPE_CHECKING

from gzkit.acceptance import REVIEW_SCHEMA
from gzkit.ledger_events import acceptance_recorded_event
from gzkit.mx.inspection_points import final_point_id, final_signed, unsigned_points

if TYPE_CHECKING:
    from gzkit.events import InspectionPointKind
    from gzkit.ledger import Ledger


def inspection_receipt(
    digest: str = "inspected",
    *,
    verdict: str = "accepted",
    findings: tuple[dict[str, str], ...] = (),
) -> dict[str, object]:
    """Build an ARB step receipt carrying one inspection-stage review (ruling 247).

    Returns:
        The receipt, a native agent invocation whose output is the review envelope.

    """
    review = {
        "schema": REVIEW_SCHEMA,
        "stage": "inspection",
        "input_digest": digest,
        "obligation_ids": [],
        "proof_ids": [],
        "findings": list(findings),
        "reviewer_id": "qai-session",
        "verdict": verdict,
    }
    return {
        "schema": "gzkit.arb.step_receipt.v1",
        "exit_status": 0,
        "run_id": f"arb-step-review-{uuid.uuid4().hex}",
        "step": {"command": ["claude", "-p", "inspect"]},
        "stdout_tail": "```json\n" + json.dumps(review) + "\n```",
        "stderr_tail": "",
    }


def sign_final(ledger: Ledger, order: str) -> bool:
    """Book an accepted inspection on the order's final point, unless one already signs it.

    Rulings 271 and 273 hold every Gate 5 but a pause until ``<order-id>/final`` is signed;
    a test that closes an order but is not about inspection signs it here.

    Returns:
        True when a row was booked.

    """
    if final_signed(ledger, order):
        return False
    ledger.append(
        acceptance_recorded_event(
            order,
            "review",
            inspection_receipt(),
            check_tier="inspection",
            dispatch_id=f"D-{secrets.token_hex(8)}",
            point=final_point_id(order),
        )
    )
    return True


def sign_points(ledger: Ledger, order: str, kind: InspectionPointKind | None = "hang") -> list[str]:
    """Book an accepted inspection on each unsigned point of *order*, of one kind or all.

    Returns:
        The points signed.

    """
    signed = []
    for point in unsigned_points(ledger, order, kind):
        ledger.append(
            acceptance_recorded_event(
                order,
                "review",
                inspection_receipt(),
                check_tier="inspection",
                dispatch_id=f"D-{secrets.token_hex(8)}",
                point=point.point_id,
            )
        )
        signed.append(point.point_id)
    return signed
