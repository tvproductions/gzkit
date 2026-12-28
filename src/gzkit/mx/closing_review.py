"""One consolidated closing review for the drydock's orders (operator, 2026-12-23).

The ruling, in `docs/governance/harbor-pilotage-candidate-2026-10-15.md` § Division of labor:
one independent reviewer covers specification, quality and adversarial evidence in one
review at an order's end, for the remaining drydock paths. It binds RTS-0001's orders alone,
while its session is open; every other order, OBPI and work package keeps the three reviews.

Mode contract: on only at the drydock level of the session bound to `RULED_RTS`. At the
operational condition, at any other opening and while the exit re-runs the guards it is off,
so the three reviews are required again.
"""

from typing import TYPE_CHECKING, Any

from gzkit.acceptance import proof_aliases
from gzkit.acceptance_errors import ClosingReviewCoverageError, ClosingReviewTruncatedError
from gzkit.acceptance_package import is_order_id
from gzkit.models.catalog import load_catalog
from gzkit.mx import marker
from gzkit.mx.rts import session_rts
from gzkit.order_ledger import order_work_package

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from gzkit.acceptance import Obligation, Proof, Review
    from gzkit.ledger import Ledger

#: The one return to service package the ruling names; a later drydock needs its own ruling.
RULED_RTS = "RTS-0001-harbor-pilotage"
#: How the receipt id of an operator's ruling begins. The runtime mints it; no reviewer types one.
OPERATOR_RECEIPT = "human-"


def takes_closing_review(root: Path, ledger: Ledger, order_id: str) -> bool:
    """Say whether the ruling covers this id: an order whose package `RULED_RTS` carries.

    The session is read from the ledger-bound marker and its RTS from the ledger, never from
    the marker's own copy.

    Returns:
        True for a drydock order while the ruled drydock is open; False for anything else.

    """
    if not is_order_id(order_id):
        return False
    condition = marker.condition(root, ledger.path)
    if not condition.on or condition.marker is None or condition.marker.level != "drydock":
        return False
    if session_rts(ledger, condition.marker.session_id) != RULED_RTS:
        return False
    package = order_work_package(ledger, order_id)
    return any(
        record.id == RULED_RTS and package in record.packages
        for record in load_catalog(root).return_to_service
    )


def uncovered_approvals(review: Review) -> list[str]:
    """Name each requirement a review approves without covering it in all three parts.

    Returns:
        The obligation ids, in the review's order; empty when every one is covered.

    """
    if not review.accepted_proof_ids:
        return []
    covered = {item.obligation_id for item in review.coverage}
    return [item for item in review.obligation_ids if item not in covered]


def refuse_uncovered_closing(
    root: Path, ledger: Ledger, order_id: str, review: Review, receipt: dict[str, Any]
) -> None:
    """Refuse a drydock order's closing approval that is cut or leaves a requirement uncovered.

    A refuted review that approves nothing is never refused here: a finding must be recorded.

    Raises:
        ClosingReviewTruncatedError: The receipt kept only the tail of the reviewer's output.
        ClosingReviewCoverageError: An approved requirement has no coverage entry.

    """
    if review.stage != "adversarial" or not review.accepted_proof_ids:
        return
    if not takes_closing_review(root, ledger, order_id):
        return
    if receipt.get("stdout_truncated"):
        raise ClosingReviewTruncatedError(order_id)
    if missing := uncovered_approvals(review):
        raise ClosingReviewCoverageError(order_id, missing)


def closing_review_blockers(
    obligations: Sequence[Obligation], proofs: Sequence[Proof], reviews: Sequence[Review]
) -> list[str]:
    """Hold a drydock order until one receipt closes it whole.

    One accepted `adversarial` review must approve every bound requirement's current proof and
    cover all of them. Approvals are never added up across receipts. Earlier receipts, partial
    or with no `coverage`, stay on the record and neither help nor hinder; their open findings
    are the reducer's blockers, and so is a review by the implementer.

    The operator's recorded ruling (`human-review`) closes the order too, where one independent
    review before it covered every requirement, whatever that review's verdict: the operator
    accepts what a review found, and never stands in for one (operator, 2026-12-28).

    Returns:
        One blocker naming what the nearest receipt leaves out, or none.

    """
    aliases = proof_aliases(proofs)
    current = {proof.obligation_id: aliases[proof.id] for proof in proofs}
    owed = {item.id for item in obligations}
    gaps: list[set[str]] = []
    examined: set[str] = set()
    for review in reviews:
        if review.stage != "adversarial":
            continue
        covered = {item.obligation_id for item in review.coverage}
        if review.receipt_id.startswith(OPERATOR_RECEIPT):
            covered = examined
        elif owed <= covered:
            examined = covered
        if review.verdict != "accepted":
            continue
        approved = {aliases.get(key) for key in review.accepted_proof_ids}
        gaps.append({key for key in owed if current.get(key) not in approved or key not in covered})
    missing = min(gaps, key=len, default=owed)
    if not missing:
        return []
    blocker = (
        "One accepted closing review must cover and approve every requirement's current proof "
        "in one receipt; approvals are not added up across receipts (operator, 2026-12-23). "
        f"The nearest receipt leaves out {', '.join(sorted(missing))}"
    )
    return [blocker]


def closing_review_lines() -> list[str]:
    """Write the part of a drydock order's closing brief that names its three parts.

    Returns:
        The brief's lines.

    """
    return [
        "This is the order's one closing review (operator, 2026-12-23). For EVERY obligation",
        "judge all three parts, and record each in its own `coverage` entry:",
        '- "specification": what the requirement asks, criterion by criterion, and whether the',
        "  work meets it;",
        '- "quality": the design, the tests and the maintainability of the code that meets it;',
        '- "adversarial": how you tried to break it, and what happened.',
        "Say what you examined and found, never that it passed. An approval with an obligation",
        "missing from `coverage` is refused at import. Report a defect in any part as a finding.",
        "Only one receipt that covers and approves every obligation closes the order; a partial",
        "one is kept and closes nothing.",
    ]
