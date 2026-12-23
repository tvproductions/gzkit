"""Durable acceptance records and receipt-bound review ingestion (GHI #985).

The ledger owns history. Readiness is rebuilt against current canon and bytes;
neither a Markdown standing verdict nor a disposable pipeline marker owns it.
Review meaning remains a reviewer judgment. Receipt binding records its actual
producer/output; it is not a claim of cryptographic reviewer authentication.
"""

import hashlib
import json
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from gzkit.acceptance import (
    REVIEW_SCHEMA,
    Obligation,
    Proof,
    Readiness,
    Review,
    ReviewResponse,
    assess_readiness,
    proof_aliases,
    review_objects,
    validate_review_record,
)
from gzkit.acceptance_errors import (
    AcceptanceAlreadyInitializedError,
    AcceptanceBeforeCommencementError,
    AcceptanceUninitializedError,
    CallerSuppliedReviewCheckTierError,
    CallerSuppliedReviewIdError,
    CallerSuppliedReviewPointError,
    CallerSuppliedReviewTierError,
    ContractReplacedError,
    HumanReviewAttestorError,
    HumanReviewRulingError,
    NoCanonicalBriefError,
    ProofIdReplacedError,
    ReviewDispatchOrderError,
    ReviewDispatchRoleError,
    ReviewDispatchSpentError,
    ReviewDispatchUnknownError,
    ReviewDispatchUnreadError,
    ReviewInvocationUnrecordedError,
    ReviewOrderPackageUnknownError,
    ReviewReceiptCommandError,
    ReviewReceiptIdentityError,
    ReviewReceiptOutputError,
    ReviewStageTierError,
    StaleProofObligationError,
    TierTwoAdversarialFallbackError,
    UnknownAcceptanceRecordTypeError,
    UnsuccessfulReviewReceiptError,
)
from gzkit.acceptance_execution import (
    AcceptanceSource,
    canonical_obligations,
    digest_components,
    execution_conditions_digest,
    input_digest,
)
from gzkit.acceptance_grounds import refuse_uncited_approval
from gzkit.acceptance_package import (
    departed_reqs,
    inspections_only,
    is_order_id,
    is_run_id,
    is_work_package_id,
    run_contract,
)
from gzkit.adversary_workspace import validate_replay_records
from gzkit.config import GzkitConfig
from gzkit.events import CheckTier, WorkPackageUnblockedEvent
from gzkit.ledger import Ledger, LedgerEvent, ledger_row
from gzkit.ledger_events import acceptance_recorded_event
from gzkit.models.catalog import load_catalog
from gzkit.mx.closing_review import (
    closing_review_blockers,
    refuse_uncovered_closing,
    takes_closing_review,
)
from gzkit.mx.discrepancies import InspectorFinding, InspectorRejection, inspector_rejection_lines
from gzkit.mx.inspection_points import unsigned_points
from gzkit.mx.record_rows import open_inspector_lines
from gzkit.mx.reinspection import ReinspectionBarredError, reinspection_terms
from gzkit.order_ledger import order_work_package
from gzkit.pipeline_dispatch import MAX_REVIEW_FIX_CYCLES
from gzkit.registries import RegistryError
from gzkit.req_kind_fence import resolve_fence_proof
from gzkit.req_kind_support import resolve_support_proof
from gzkit.work_package_ledger import (
    WorkPackageLedgerError,
    package_rows,
    standing_stop,
)
from gzkit.work_package_run import (
    QAI,
    BlockRequest,
    check_buy_back,
    find_dispatch,
    inspector_stop_event,
    read_dispatch_id,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from gzkit.events import DiscrepancyRecordedEvent, InspectorStop, WorkPackageBlockedEvent
    from gzkit.mx.reinspection import ReinspectionTerms, StopBar
    from gzkit.req_kind_support import ScopeDispatcher
    from gzkit.work_package_ledger import Hold


class Contract(BaseModel):
    """The canonical acceptance population captured before verification."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    author_id: str = Field(..., min_length=1, description="Implementing session identity")
    obligations: tuple[Obligation, ...] = Field(..., description="Canonical obligations")


class AcceptanceHistory(BaseModel):
    """Rebuildable view of immutable ledger records for one OBPI."""

    model_config = ConfigDict(extra="forbid")

    contract: Contract | None = Field(None, description="Initial obligation population")
    proofs: list[Proof] = Field(default_factory=list, description="Execution history")
    reviews: list[Review] = Field(default_factory=list, description="Independent review history")


class CompletionReview(Review):
    """Derived primary judgment plus its supporting set; never a new reviewer record."""

    supporting_reviews: tuple[Review, ...] = Field(description="Required approvals and closures")


def acceptance_ledger(root: Path) -> Ledger:
    """Resolve the configured ledger without consulting a pipeline marker."""
    config_file = root / ".gzkit.json"
    relative = (
        GzkitConfig.load(config_file).paths.ledger
        if config_file.exists()
        else ".gzkit/ledger.jsonl"
    )
    return Ledger(root / relative)


def resolve_brief(root: Path, obpi_id: str) -> AcceptanceSource:
    """Resolve a real canonical brief; an evidence filename is not an OBPI.

    A work package supplies its contract in place of a brief (RO-14 act 5), and so
    does an order (RP-12 ruling 60).

    Returns:
        The contract for a work-package or order ID, otherwise the path of the OBPI's
        canonical brief.

    Raises:
        ValueError: when a work-package or order ID does not resolve in the catalog.
        NoCanonicalBriefError: when an OBPI ID resolves to no canonical brief.

    """
    from gzkit.commands.obpi_precomplete import resolve_brief_path  # noqa: PLC0415

    if is_run_id(obpi_id):
        try:
            return run_contract(load_catalog(root), acceptance_ledger(root), obpi_id)
        except RegistryError as exc:
            raise ValueError(str(exc)) from exc

    brief = resolve_brief_path(root, obpi_id)
    if brief is None:
        raise NoCanonicalBriefError(obpi_id)
    return brief


def _append(
    root: Path,
    obpi_id: str,
    record_type: Literal["contract", "proof", "review", "human-review"],
    payload: dict[str, Any],
    binding: ReviewBinding | None = None,
) -> None:
    """Append through the ledger's durable writer, never edit its JSONL."""
    acceptance_ledger(root).append(_acceptance_row(obpi_id, record_type, payload, binding))


def _acceptance_row(
    obpi_id: str,
    record_type: Literal["contract", "proof", "review", "human-review"],
    payload: dict[str, Any],
    binding: ReviewBinding | None = None,
) -> LedgerEvent:
    """Build the acceptance row, the binding booked on it when one is given.

    Returns:
        The ``acceptance_recorded`` event, not yet appended.

    """
    tier, dispatch_id, point = (
        (binding.check_tier, binding.dispatch_id, binding.point) if binding else (None, None, None)
    )
    return acceptance_recorded_event(
        obpi_id,
        record_type,
        payload,
        check_tier=tier,
        dispatch_id=dispatch_id,
        point=point,
    )


def load_history(root: Path, obpi_id: str) -> AcceptanceHistory:
    """Replay this OBPI's history as acceptance reads it, a departed REQ moved out.

    Returns:
        The history of what is still owed.

    """
    return _without_departed(root, obpi_id, _replay_history(root, obpi_id))


def _replay_history(root: Path, obpi_id: str) -> AcceptanceHistory:
    """Replay this OBPI's netted ledger history, refusing malformed records.

    Returns:
        Every recorded proof and review.

    Raises:
        ContractReplacedError: when a later contract record differs from the first.
        UnknownAcceptanceRecordTypeError: when a record carries an unknown record type.

    """
    history = AcceptanceHistory()
    for event in acceptance_ledger(root).read_all():
        if event.event != "acceptance_recorded" or event.id != obpi_id:
            continue
        kind, payload = event.extra["record_type"], event.extra["payload"]
        if kind == "contract":
            contract = Contract.model_validate(payload)
            if history.contract is not None and history.contract != contract:
                raise ContractReplacedError
            history.contract = contract
        elif kind == "proof":
            history.proofs.append(Proof.model_validate(payload))
        elif kind == "review":
            # Re-derive the same judgment from the captured executed output. A
            # second agent-authored interpretation cannot replace the receipt. The
            # check tier is the one the import booked on the row, a row booked
            # before carrying none and reading second person (RP-12 rulings 239, 240), and
            # an inspection's point is the one its row booked (ruling 244).
            review = _with_check_tier(
                review_from_receipt(payload), _booked_tier(event.extra), event.extra.get("point")
            )
            history.reviews.append(_at_ledger_position(review, history.proofs))
        elif kind == "human-review":
            history.reviews.append(_at_ledger_position(_human_review(payload), history.proofs))
        else:
            raise UnknownAcceptanceRecordTypeError(kind)
    return history


def _without_departed(root: Path, obpi_id: str, history: AcceptanceHistory) -> AcceptanceHistory:
    """Take the REQs a departure moved out of a package's history (ruling 12).

    The one place this is done, so the reducer, the store and the review context
    agree: a departed REQ's proofs and findings stay on the ledger and leave the
    acceptance of what the package still owes.

    Returns:
        The history of what the package still owes.

    """
    if not is_run_id(obpi_id):
        return history
    departed = departed_reqs(acceptance_ledger(root), obpi_id)
    if not departed:
        return history
    kept = [proof for proof in history.proofs if proof.obligation_id not in departed]
    gone = {proof.id for proof in history.proofs} - {proof.id for proof in kept}
    reviews = [_scoped(review, departed, gone) for review in history.reviews]
    history.proofs = kept
    # An inspection names no obligation and signs its point alone (RP-12 ruling 247), so a
    # departure never moves it out.
    history.reviews = [
        review for review in reviews if review.obligation_ids or review.stage == "inspection"
    ]
    return history


def _scoped(review: Review, departed: set[str], gone: set[str]) -> Review:
    return review.model_copy(
        update={
            "obligation_ids": tuple(i for i in review.obligation_ids if i not in departed),
            "proof_ids": tuple(i for i in review.proof_ids if i not in gone),
            "accepted_proof_ids": tuple(i for i in review.accepted_proof_ids if i not in gone),
            "recorded_current_ids": tuple(
                i for i in review.recorded_current_ids or () if i not in gone
            ),
            "findings": tuple(f for f in review.findings if f.obligation_id not in departed),
            "closures": tuple(c for c in review.closures if c.obligation_id not in departed),
        }
    )


def _at_ledger_position(review: Review, proofs: list[Proof]) -> Review:
    """Bind observation chronology without modifying a captured reviewer receipt."""
    current = {proof.obligation_id: proof.id for proof in proofs}
    return review.model_copy(update={"recorded_current_ids": tuple(current.values())})


def initialize(root: Path, obpi_id: str, author_id: str) -> Contract:
    """Capture canon once; repeated calls cannot erase findings or change authors."""
    contract = Contract(
        author_id=author_id,
        obligations=tuple(canonical_obligations(root, resolve_brief(root, obpi_id))),
    )
    previous = load_history(root, obpi_id).contract
    if previous is not None:
        # A departure narrows a package's obligations; its author stays the identity.
        same = previous == contract or (
            is_run_id(obpi_id) and previous.author_id == contract.author_id
        )
        if not same:
            raise AcceptanceAlreadyInitializedError
        return previous
    _append(root, obpi_id, "contract", contract.model_dump(mode="json"))
    return contract


def record_proof(root: Path, obpi_id: str, proof: Proof) -> None:
    """Persist a proof produced by the execution path, including failed controls.

    Raises:
        AcceptanceBeforeCommencementError: when the order is frozen (RP-12 ruling 248).
        AcceptanceUninitializedError: when no contract is recorded.
        StaleProofObligationError: when the proof names no current obligation's contract.
        ProofIdReplacedError: when a proof with the same id is already recorded.

    """
    if inspections_only(acceptance_ledger(root), obpi_id):
        raise AcceptanceBeforeCommencementError(obpi_id, "a proof")
    history = load_history(root, obpi_id)
    if history.contract is None:
        raise AcceptanceUninitializedError("proof")
    current = canonical_obligations(root, resolve_brief(root, obpi_id))
    obligation = next((item for item in current if item.id == proof.obligation_id), None)
    if obligation is None or obligation.contract_digest != proof.contract_digest:
        raise StaleProofObligationError
    if any(item.id == proof.id for item in history.proofs):
        raise ProofIdReplacedError
    _append(root, obpi_id, "proof", proof.model_dump(mode="json"))


def _refuse_inadequate_replay(judgment: ReviewResponse) -> None:
    """Refuse a replay claim the reviewer's own record does not support (GHI #961).

    A ``replay`` block is a claim that the reviewer REPRODUCED the proof inside
    its disposable checkout. Absence claims nothing and is left alone; presence
    is checked, because an execution error, a skipped selector, or an inspected
    record must never be counted as independent replay. Every record is judged
    against the workspace it names, so this refuses the internally-inconsistent
    claim without asserting which checkout the importer "should" have seen.
    """
    if not judgment.replay:
        return
    reasons: list[str] = []
    for digest in {record.workspace_digest for record in judgment.replay}:
        reasons.extend(
            validate_replay_records(
                [r for r in judgment.replay if r.workspace_digest == digest],
                workspace_digest=digest,
            )
        )
    if reasons:
        raise ValueError(
            "Review claims independent replay its own record does not establish: "
            + "; ".join(reasons)
        )


def _refuse_caller_supplied(payload: dict[str, Any]) -> None:
    """Refuse a review payload naming what the receipt and the dispatch decide.

    Raises:
        CallerSuppliedReviewTierError: when the payload supplies its own transport tier.
        CallerSuppliedReviewCheckTierError: when it supplies its own check tier (ruling 15).
        CallerSuppliedReviewPointError: when it names its own (I) point (ruling 244).
        CallerSuppliedReviewIdError: when it supplies its own review or receipt ID.

    """
    if "tier" in payload:
        raise CallerSuppliedReviewTierError
    if "check_tier" in payload:
        raise CallerSuppliedReviewCheckTierError
    if "point" in payload:
        raise CallerSuppliedReviewPointError
    if "id" in payload or "receipt_id" in payload:
        raise CallerSuppliedReviewIdError


def review_from_receipt(receipt: dict[str, Any]) -> Review:
    """Extract exactly one review from a successful ARB execution's output.

    The producer must be an actual agent invocation, not an echo/cat/JSON copier.
    This uses the existing vendor/wrapper vocabulary at its execution boundary.
    The CLI accepts no separately authored review file or verdict override.

    Returns:
        The review, identified by the receipt's SHA-256 digest and run ID, with tier 1 when the
        receipt proves a cross-vendor invocation and tier 2 otherwise.

    Raises:
        UnsuccessfulReviewReceiptError: when the receipt is not a successful ARB step receipt.
        ReviewReceiptIdentityError: when the receipt carries no ARB step run ID.
        ReviewReceiptOutputError: when the output holds other than exactly one review object.
        ReviewReceiptCommandError: when the receipt records no executable command.
        ReviewInvocationUnrecordedError: when no independent agent invocation is recorded.
        TierTwoAdversarialFallbackError: when a tier-2 adversarial review gives no fallback reason.

    """
    from gzkit.commands.obpi_complete_adversarial import (  # noqa: PLC0415
        receipt_binary_name,
        receipt_proves_cross_vendor,
    )

    if receipt.get("schema") != "gzkit.arb.step_receipt.v1" or receipt.get("exit_status") != 0:
        raise UnsuccessfulReviewReceiptError
    run_id = receipt.get("run_id")
    if not isinstance(run_id, str) or not run_id.startswith("arb-step-"):
        raise ReviewReceiptIdentityError
    candidates = review_objects(str(receipt.get("stdout_tail", "")))
    candidates.extend(review_objects(str(receipt.get("stderr_tail", ""))))
    if len(candidates) != 1:
        raise ReviewReceiptOutputError
    payload = dict(candidates[0])
    payload.pop("schema")
    step = receipt.get("step")
    if not isinstance(step, dict) or not isinstance(step.get("command"), list):
        raise ReviewReceiptCommandError
    command = step["command"]
    # Stage-2 reviewers may share the implementation vendor; Step 4b keeps
    # the existing cross-vendor execution requirement.
    native_claude = (
        bool(command) and receipt_binary_name(str(command[0])).removesuffix(".exe") == "claude"
    )
    cross_vendor = receipt_proves_cross_vendor(receipt)
    if not cross_vendor and not native_claude:
        raise ReviewInvocationUnrecordedError
    if (
        not cross_vendor
        and payload.get("stage") == "adversarial"
        and not str(payload.get("fallback_reason", "")).strip()
    ):
        raise TierTwoAdversarialFallbackError
    _refuse_caller_supplied(payload)
    judgment = ReviewResponse.model_validate({"schema": REVIEW_SCHEMA, **payload})
    _refuse_inadequate_replay(judgment)
    digest = hashlib.sha256(json.dumps(receipt, sort_keys=True).encode()).hexdigest()
    return Review(
        id=digest,
        receipt_id=run_id,
        tier=1 if cross_vendor else 2,
        **judgment.model_dump(exclude={"schema_name"}),
    )


#: The roles whose dispatch signs a review, and the check tier each signs (RP-12 ruling 238).
_SIGNING_ROLES: dict[str, CheckTier] = {
    "SpecReviewer": "second-person",
    "QualityReviewer": "second-person",
    QAI: "inspection",
}


class ReviewBinding(BaseModel):
    """What a review's import binds and books on its row (RP-12 rulings 238 to 241)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    check_tier: CheckTier = Field(..., description="The review's check tier")
    dispatch_id: str | None = Field(
        None, description="The reviewer's dispatch, on a repair package's order alone"
    )
    point: str | None = Field(
        None, description="The (I) point an inspection signs, its dispatch's subject (ruling 244)"
    )


_SECOND_PERSON = ReviewBinding(check_tier="second-person")


def _booked_tier(row: dict[str, Any]) -> object:
    """Read the check tier a review row booked; a row carrying neither field reads second person.

    A row carrying a dispatch but no tier was never written by the import, so its tier is
    returned as it stands and the closed set refuses it (RP-12 ruling 240).

    Returns:
        The booked tier, ``"second-person"`` for a row booked before the binding.

    """
    if "check_tier" not in row and "dispatch_id" not in row:
        return "second-person"
    return row.get("check_tier")


def _with_check_tier(review: Review, check_tier: object, point: object = None) -> Review:
    """Return *review* carrying *check_tier* and *point*, validated against the closed set."""
    return Review.model_validate({**review.model_dump(), "check_tier": check_tier, "point": point})


def _repair_order_package(root: Path, obpi_id: str) -> str | None:
    """Read the repair package an order belongs to, or None when it is not a repair order.

    Returns:
        The repair package's id, or None for an OBPI, a work package's order or no order.

    Raises:
        ReviewOrderPackageUnknownError: when the order's package is not on the ledger or
            not in the catalog, read as no binding rather than as second person (ruling 240).

    """
    if not is_order_id(obpi_id):
        return None
    package_id = order_work_package(acceptance_ledger(root), obpi_id)
    held = next((wp for wp in load_catalog(root).work_packages if wp.id == package_id), None)
    if package_id is None or held is None:
        raise ReviewOrderPackageUnknownError(obpi_id, package_id)
    return package_id if held.kind == "repair" else None


def _bound_dispatches(root: Path) -> set[str]:
    """Read every dispatch a booked review is already bound to (RP-12 ruling 241).

    Returns:
        The dispatch ids booked on review rows.

    """
    return {
        str(row.extra["dispatch_id"])
        for row in acceptance_ledger(root).query(event_type="acceptance_recorded")
        if row.extra.get("dispatch_id")
    }


def bind_review(root: Path, obpi_id: str, receipt: dict[str, Any]) -> ReviewBinding:
    """Bind a review being imported to its reviewer's dispatch (RP-12 rulings 15, 238 to 241).

    A review on a repair package's order is bound to the one dispatch its receipt's recorded
    command names: that dispatch is the order's, on the order's package, signs no other
    booked review, and its role sets the tier. Every other review, an OBPI's, a work
    package's or its order's, binds second person with no dispatch read.
    The import books the binding on the review's row and replay reads it back (ruling 240);
    a QAI dispatch's binding carries the point it was minted for (ruling 244).

    Returns:
        The check tier, with the dispatch on a repair package's order.

    Raises:
        ReviewDispatchUnreadError: when a repair order's command names no dispatch or two.
        ReviewDispatchUnknownError: when the ledger does not hold the dispatch, or voided it.
        ReviewDispatchOrderError: when the dispatch is another order's or package's.
        ReviewDispatchSpentError: when a booked review is already bound to the dispatch.
        ReviewDispatchRoleError: when the dispatch's role reviews nothing.

    """
    package_id = _repair_order_package(root, obpi_id)
    if package_id is None:
        return _SECOND_PERSON
    step = receipt.get("step")
    command = step.get("command") if isinstance(step, dict) else None
    words = command if isinstance(command, list) else []
    dispatch_id = read_dispatch_id("\n".join(str(word) for word in words))
    if dispatch_id is None:
        raise ReviewDispatchUnreadError(obpi_id)
    dispatch = find_dispatch(acceptance_ledger(root), dispatch_id)
    if dispatch is None:
        raise ReviewDispatchUnknownError(obpi_id, dispatch_id)
    if dispatch.order != obpi_id or dispatch.work_package != package_id:
        raise ReviewDispatchOrderError(obpi_id, dispatch_id, dispatch.work_package, dispatch.order)
    if dispatch_id in _bound_dispatches(root):
        raise ReviewDispatchSpentError(obpi_id, dispatch_id)
    if dispatch.role not in _SIGNING_ROLES:
        raise ReviewDispatchRoleError(obpi_id, dispatch_id, dispatch.role)
    # An inspection signs the point its QAI dispatch was minted for (ruling 244).
    point = dispatch.subject if dispatch.role == QAI else None
    return ReviewBinding(
        check_tier=_SIGNING_ROLES[dispatch.role], dispatch_id=dispatch_id, point=point
    )


def _stale_review_message(root: Path, brief: AcceptanceSource, reviewed: str) -> str:
    """Refuse without claiming a cause this function cannot establish (GHI #989).

    The digest composes two terms -- the audited file roster and the contract --
    and a review record carries only their composite. Which term moved is
    therefore NOT derivable here, so the message does not guess: it says the
    inputs are superseded, names the two terms that compose them, and prints
    both digests so the reader can compare. The prior wording asserted "stale
    file contents" whichever term differed, sending readers hunting for a file
    change that need not exist -- twice in one session, against a tree that
    `git status` reported clean.

    Returns:
        The refusal message, naming both composing terms and printing the reviewed, current, files
        and contract digest prefixes.

    """
    components = digest_components(root, brief)
    return (
        "Review describes superseded acceptance inputs; re-review the current proof. "
        f"Reviewed digest {reviewed[:12]}..., current {input_digest(root, brief)[:12]}.... "
        f"The digest composes the audited files roster ({components['files'][:12]}...) "
        f"and the contract ({components['contract'][:12]}...); compare both to see "
        "which moved."
    )


def _validate_new_review(root: Path, obpi_id: str, review: Review) -> bool:
    """Validate a forward judgment; return false for an identical already-recorded run."""
    history = load_history(root, obpi_id)
    if history.contract is None:
        raise AcceptanceUninitializedError("reviews")
    if any(item.id == review.id for item in history.reviews):
        return False
    brief = resolve_brief(root, obpi_id)
    known_subjects = {proof.input_digest for proof in history.proofs}
    known_subjects.update(item.input_digest for item in history.reviews)
    if (
        review.input_digest != input_digest(root, brief)
        and review.input_digest not in known_subjects
    ):
        raise ValueError(_stale_review_message(root, brief, review.input_digest))
    # Reduction validates finding/closure referential integrity. Open findings
    # are legitimate outcomes and must be recorded, including a refuted round.
    errors = validate_review_record(
        canonical_obligations(root, brief),
        history.proofs,
        history.reviews,
        review,
        author_id=history.contract.author_id,
    )
    if errors:
        raise ValueError("; ".join(errors))
    return True


def review_round_limit() -> int:
    """Give the adversarial rounds a package may run (GHI #1028, the ruled N=2).

    Each follow-up round reviews one fix cycle, so the limit is the first round
    plus the fix-cycle bound, and the number lives in one place.

    Returns:
        The first round and its follow-ups.

    """
    return 1 + MAX_REVIEW_FIX_CYCLES


def _review_rows(root: Path, work_package: str) -> Iterator[LedgerEvent]:
    for event in acceptance_ledger(root).read_all():
        if event.id == work_package and event.event in {
            "acceptance_recorded",
            "work_package_unblocked",
        }:
            yield event


def _has_mapped_finding(review: Review) -> bool:
    return any(finding.obligation_id for finding in review.findings)


def refuted_rounds(root: Path, work_package: str) -> int:
    """Count adversarial rounds with a mapped finding since the operator last ruled.

    A mapped finding is what blocks readiness, so it counts and the verdict token
    does not. An unblock carrying the operator's words is the operator's ruling and
    restarts the count, once the block has shown the facts; a repair still needs a
    dispatch, which the fix-cycle bound holds. The coordinator's answer to a stop
    carries no such words (RP-12 ruling 214), so it restarts nothing, and the round
    limit stays the operator's (GHI #1028). The operator's lift carries their words
    too, so it restarts the count as their ruling does (rulings 222 and 223).

    Returns:
        The rounds that count against :func:`review_round_limit`.

    """
    rounds = 0
    for event in _review_rows(root, work_package):
        if event.event == "work_package_unblocked":
            if event.extra.get("ruling"):
                rounds = 0
        elif event.extra.get("record_type") == "review" and _is_round(event):
            rounds += 1
    return rounds


def _is_round(event: LedgerEvent) -> bool:
    """Say whether a review row counts; a malformed one cannot, and never stops a dispatch.

    `gz wp accept` still refuses such a history, through :func:`load_history`.

    Returns:
        True for a readable adversarial review with a mapped finding.

    """
    try:
        review = review_from_receipt(event.extra["payload"])
    except ValueError, KeyError, TypeError, AttributeError:
        return False
    return review.stage == "adversarial" and _has_mapped_finding(review)


def round_bound_refusal(root: Path, work_package: str) -> str | None:
    """Say why the package stops for the operator, once its rounds are used (GHI #1028).

    An import is never refused here: a truthful finding must be recorded, so the
    bound stands where the work would restart.

    Returns:
        The refusal for `gz wp dispatch`, `gz wp accept` and `human-review`, or None
        under the limit.

    """
    if refuted_rounds(root, work_package) < review_round_limit():
        return None
    block = (
        f"`uv run gz wp block {work_package} --trigger operator-decision --reason <text> "
        "--next-action <text>`"
    )
    if is_order_id(work_package):
        package = order_work_package(acceptance_ledger(root), work_package)
        block = (
            f"`uv run gz wp block {package} --order {work_package} --trigger "
            "operator-decision --reason <text> --next-action <text>`"
        )
    return (
        f"{work_package} has used its {review_round_limit()} adversarial rounds (GHI #1028). "
        f"Record the block with {block}, so the operator can rule"
    )


def refutation_counts(root: Path, work_package: str) -> dict[str, int]:
    """Count the reviews carrying a mapped finding on each obligation.

    Read from the whole replay, never a receipt's truncated tail: a departed REQ's
    refutations left acceptance and stay facts, so a later block counts them (ruling
    8). A review counts once per obligation it maps a finding to, whatever its
    verdict token says, since a mapped finding is what blocks readiness. A package
    with no acceptance history has refuted nothing.

    Returns:
        Reviews per obligation id.

    """
    counts: dict[str, int] = {}
    for review in _replay_history(root, work_package).reviews:
        for obligation_id in {item.obligation_id for item in review.findings}:
            if obligation_id not in {None, ""}:
                counts[obligation_id] = counts.get(obligation_id, 0) + 1
    return counts


def record_review(
    root: Path,
    obpi_id: str,
    receipt: dict[str, Any],
    *,
    read_session: Callable[[], str | None] | None = None,
) -> Review:
    """Retain authenticated observations; readiness separately checks applicability.

    A refuted (I) review's import also books each finding as an inspector's line and the
    inspector's deficiency stop on the point's order (RP-12 rulings 251, 252 and 256), the
    lines recording the open MX session *read_session* reads, asked only then; a refusal
    books nothing, the review included, and the review, lines and stop are booked in one
    ledger write, so a failure part-way books none of them.

    Returns:
        The review, the one already recorded for a re-import of the same receipt.

    Raises:
        AcceptanceBeforeCommencementError: A review other than an inspection on a frozen order.
        ReviewStageTierError: An inspection off a QAI dispatch, or another stage on one.

    """
    history = load_history(root, obpi_id)
    review = _at_ledger_position(review_from_receipt(receipt), history.proofs)
    # Built once: the helpers below read and write this one ledger.
    ledger = acceptance_ledger(root)
    if review.stage != "inspection" and inspections_only(ledger, obpi_id):
        raise AcceptanceBeforeCommencementError(obpi_id, f"a {review.stage} review")
    if not _validate_new_review(root, obpi_id, review):
        return next(item for item in history.reviews if item.id == review.id)
    # New imports only: the binding is read once, here, and booked on the row (ruling 240).
    binding = bind_review(root, obpi_id, receipt)
    if (review.stage == "inspection") != (binding.check_tier == "inspection"):
        raise ReviewStageTierError(obpi_id, review.stage, binding.check_tier)
    review = _with_check_tier(review, binding.check_tier, binding.point)
    # New imports only: replaying history must never reinterpret a recorded review.
    refuse_uncited_approval(root, review, history.proofs, receipt)
    refuse_uncovered_closing(root, ledger, obpi_id, review, receipt)
    booked = _inspector_rows(root, ledger, obpi_id, review, binding, read_session=read_session)
    ledger.append_many(
        [_acceptance_row(obpi_id, "review", receipt, binding)]
        + [ledger_row(event) for event in booked]
    )
    return review


def inspector_stop_booking(root: Path, obpi_id: str) -> str | None:
    """Read the booking of the inspector's deficiency standing on a repair order (ruling 235).

    A stop's booking is printed wherever the stop is read, the `--stop` a change order or a
    departure names (ruling 232); a refuted inspection's import books one or joins it.

    Returns:
        The standing `inspector-deficiency` stop's booked ts, or None when none stands.

    """
    package = _repair_order_package(root, obpi_id)
    if package is None:
        return None
    hold = standing_stop(acceptance_ledger(root), package, obpi_id)
    return hold.booked_at if hold is not None and hold.trigger == "inspector-deficiency" else None


def _inspector_rows(
    root: Path,
    ledger: Ledger,
    obpi_id: str,
    review: Review,
    binding: ReviewBinding,
    *,
    read_session: Callable[[], str | None] | None,
) -> list[DiscrepancyRecordedEvent | WorkPackageBlockedEvent | WorkPackageUnblockedEvent]:
    """Build what a refuted (I) review's import books beside it, or refuse (251, 252, 258).

    One line per finding, and the inspector's deficiency stop on the point's order from the
    bound QAI dispatch, the finder; a stop already standing there as the order's own
    deficiency takes the new lines, and an order taking no block takes the lines alone,
    a paused order's carried-tag find block standing or not (rulings 263 and 264). Any
    other stop standing there refuses the import from the stop's build,
    `inspector_stop_event`, whose `_block_event` runs `_check_blockable`, the check every
    block takes (ruling 59). A refuted re-inspection carrying `stop`
    arrives while the deficiency stands, and one stop stands on a run (ruling 59), so its
    import escalates that deficiency to the operator, carrying the typed stop (ruling 258).
    An accepted re-inspection books nothing beside it, its `buy_back` checked first.

    Returns:
        The rows to append after the review's, in order; none for any other review.

    Raises:
        ValueError: The rows cannot be booked; nothing is written.

    """
    if review.stage != "inspection":
        return []
    if review.verdict == "accepted":
        _check_reinspection_buy_back(ledger, obpi_id, review)
    if review.verdict != "refuted":
        return []
    package_id = order_work_package(ledger, obpi_id)
    if not review.findings:
        msg = (
            f"Review {review.id} refutes {review.point} with no finding; a refuted inspection "
            "names each finding, which its import books as a line the buy-back closes (RP-12 "
            "rulings 16 and 251). Return the inspection again with its findings."
        )
        raise ValueError(msg)
    lines = inspector_rejection_lines(
        ledger,
        InspectorRejection(
            order=obpi_id,
            work_package=str(package_id),
            point=str(binding.point),
            review_id=review.id,
            dispatch_id=str(binding.dispatch_id),
            findings=tuple(
                InspectorFinding(finding_id=finding.id, description=finding.description)
                for finding in review.findings
            ),
        ),
        mx_session_id=read_session() if read_session is not None else None,
    )
    stop = _inspector_stop(
        root,
        ledger,
        obpi_id,
        package_id=str(package_id),
        review=review,
        binding=binding,
        lines=lines,
    )
    return [*lines, *stop]


def _check_reinspection_buy_back(ledger: Ledger, obpi_id: str, review: Review) -> None:
    """Refuse an accepted re-inspection whose `buy_back` the unblock would refuse (254, 255).

    An accepted inspection with no finding signs its point at import, and `gz wp inspect`
    refuses a signed point, so while the order's inspector's deficiency stands, a review of
    a point holding an open inspector's line passes the buy-back's own check here, signing
    the point and buying back being one act (RP-12 ruling 254). Nothing is written on a
    refusal, so the point stays unsigned and its QAI dispatch, bound to no review, takes
    the corrected review.

    A `buy_back` at a point holding no open inspector's line is refused whatever stands:
    a buy-back is the re-inspection of a line-holding point (rulings 254 and 260). One
    with no inspector's deficiency standing is refused too: after the operator's lift, or on
    an order that takes no block, the operator clears each line (RP-12 ruling 265).

    Raises:
        ReinspectionBarredError: The re-inspection's terms bar a `buy_back`: the point holds
            no open inspector's line, or no inspector's deficiency stands (254, 260, 265).
        ValueError: The `buy_back` names other lines or entries than the point's open ones.

    """
    terms = reinspection_terms(ledger, obpi_id, review.point, open_inspector_lines(ledger, obpi_id))
    bar = terms.buy_back_bar
    if review.buy_back and bar == "point-holds-no-line":
        msg = (
            f"Review {review.id} accepts {review.point}, which holds no open inspector's line "
            f"of {obpi_id}, and carries a `buy_back`; a buy-back belongs to the re-inspection "
            "of a point holding one, signing the point and clearing its lines being one act "
            f"(RP-12 rulings 254 and 260). Nothing was written: {review.point} stays unsigned "
            "and its QAI dispatch is bound to no review. Return the review again without its "
            "`buy_back`."
        )
        raise ReinspectionBarredError(msg, bar)
    if review.buy_back and bar is not None:
        # "no-deficiency", and any bar a later ruling adds: a bar refuses, never admits.
        msg = (
            f"Review {review.id} accepts {review.point} and carries a `buy_back`, but no "
            f"inspector's deficiency stands on {obpi_id}: the buy-back clears lines only on "
            "the unblock of a standing deficiency, and after the operator's lift or on an "
            "order that takes no block the operator clears each line (RP-12 ruling 265). "
            f"Nothing was written: {review.point} stays unsigned and its QAI dispatch is "
            "bound to no review. Return the review again without its `buy_back`."
        )
        raise ReinspectionBarredError(msg, bar)
    if not terms.buy_back:
        return
    try:
        check_buy_back(ledger, obpi_id, review.id, review.point, review.buy_back)
    except WorkPackageLedgerError as refused:
        msg = (
            f"Review {review.id} accepts {review.point}, which holds an open inspector's line "
            f"while {obpi_id}'s inspector's deficiency stands; signing the point and buying "
            "back are one act, so the import checks its `buy_back` as the unblock does (RP-12 "
            f"rulings 254 and 255): {refused} Nothing was written: {review.point} stays "
            "unsigned and its QAI dispatch is bound to no review. Return the re-inspection "
            "again with its `buy_back` corrected."
        )
        raise ValueError(msg) from refused


def _inspector_stop(
    root: Path,
    ledger: Ledger,
    obpi_id: str,
    *,
    package_id: str,
    review: Review,
    binding: ReviewBinding,
    lines: list[DiscrepancyRecordedEvent],
) -> list[WorkPackageBlockedEvent | WorkPackageUnblockedEvent]:
    """Build the deficiency stop the import books, none when the order's own stands.

    An order taking no block takes no stop, whatever stop stands on it (RP-12 rulings 263
    and 264): a paused order's carried-tag find block refuses no import.

    A review carrying `stop` books the escalation of the standing deficiency in its place
    (RP-12 ruling 258); `_inspector_escalation` refuses the stop it cannot carry, and the
    stop's build refuses the block, as `_check_blockable` does while another stop stands
    on the order, each with a `ValueError` and nothing written.

    Returns:
        The stop's event, the escalation's, or none.

    """
    terms = reinspection_terms(
        ledger, obpi_id, binding.point, open_inspector_lines(ledger, obpi_id)
    )
    if review.stop is not None:
        return [_inspector_escalation(obpi_id, terms, review.id, review.stop, binding)]
    if terms.refuted_books in {"joins-the-deficiency", "alone"}:
        # A standing deficiency takes the lines (ruling 252); an order taking no block takes
        # them alone, a paused order's carried-tag find block standing or not (263 and 264).
        return []
    # "new-deficiency", or "refused", which the stop's build refuses as every block is
    # refused while another stop stands on the order (ruling 59).
    ids = ", ".join(line.discrepancy_id for line in lines)
    request = BlockRequest(
        work_package=package_id,
        order=obpi_id,
        trigger="inspector-deficiency",
        reason=f"The inspection of {binding.point}, review {review.id}, is refuted: {ids}.",
        next_action=(
            "The buy-back: rework within each finding, its entries citing the line (`gz wp "
            "entry book --discrepancy <DSC-id>`), then the accepted re-inspection of "
            f"{binding.point} (`gz wp inspect {package_id} --order {obpi_id} --point "
            f"{binding.point} --model <tier>`), named by `gz wp unblock {package_id} --order "
            f"{obpi_id} --answer buy-back --review <review-id>` (RP-12 rulings 16, 252 to 255)."
        ),
    )
    return [
        inspector_stop_event(
            load_catalog(root),
            ledger,
            request,
            dispatch_id=str(binding.dispatch_id),
            refutations=refutation_counts(root, obpi_id),
        )
    ]


def _inspector_escalation(
    obpi_id: str,
    terms: ReinspectionTerms,
    review_id: str,
    stop: InspectorStop,
    binding: ReviewBinding,
) -> WorkPackageUnblockedEvent:
    """Build the escalation of the standing deficiency a re-inspection's stop books (258).

    The order's own deficiency stands, unescalated, and one stop stands on a run (ruling
    59), so the typed stop is carried to the operator on the deficiency, as ruling 216
    escalates an unclear procedure, its mark the review's bound QAI dispatch (ruling 253).
    The review re-inspects a point holding an open inspector's line (ruling 257). Whether
    the stop is admitted is *terms*' `stop_bar`, the brief's offer read from the same terms.

    Returns:
        The `escalate` row, carrying the inspector's typed stop.

    Raises:
        ReinspectionBarredError: The terms bar the stop: no deficiency stands on the order,
            it stands escalated already, another trigger's stop stands there, or the review's
            point holds no open inspector's line; nothing is written.

    """
    named = f"Review {review_id} carries the inspector's {stop.trigger} stop"
    standing, bar = terms.standing, terms.stop_bar
    if bar is None and standing is not None:
        return WorkPackageUnblockedEvent.model_validate(
            {
                "event": "work_package_unblocked",
                "id": obpi_id,
                "work_package": standing.work_package,
                "order": obpi_id,
                "answer": "escalate",
                "dispatch_id": str(binding.dispatch_id),
                "inspector_stop": stop.model_dump(),
                "covered": (),
            }
        )
    why = _stop_refusal(obpi_id, standing, bar, str(binding.point))
    msg = f"{named}, but {why}; nothing was written."
    raise ReinspectionBarredError(msg, bar or "no-deficiency")


def _stop_refusal(obpi_id: str, standing: Hold | None, bar: StopBar | None, point: str) -> str:
    """Say why the terms bar a re-inspection's `stop` (rulings 257 and 258).

    Returns:
        The reason, cited: "no-deficiency"'s for any bar a later ruling adds, which refuses.

    """
    if bar == "another-stop" and standing is not None:
        return (
            f"the {standing.trigger} stop stands on {obpi_id}, and the stop escalates the "
            "order's own inspector's deficiency alone, one stop standing on a run (RP-12 "
            f"ruling 258, keeping ruling 59). Its {standing.resolver} answers the "
            f"{standing.trigger} stop first: {standing.lift()}"
        )
    if bar == "escalated" and standing is not None:
        return (
            f"the inspector's deficiency on {obpi_id} is escalated already, and the operator "
            f"answers it before another stop is carried (RP-12 ruling 258): {standing.lift()}"
        )
    if bar == "point-holds-no-line":
        return (
            f"{point} holds no open inspector's line of {obpi_id}, and the stop is a "
            "refuted re-inspection's, escalating the deficiency its point's lines stand on "
            "(RP-12 rulings 257 and 258). Return the inspection refuted with its findings and "
            "no `stop`; its import books its lines on the standing deficiency"
        )
    return (
        f"no inspector's deficiency stands on {obpi_id}, and the stop escalates the "
        "standing deficiency of a re-inspection (RP-12 ruling 258). Return the "
        "inspection refuted with its findings and no `stop`; its import books the "
        "deficiency, and a later re-inspection carries the stop, or on an order that takes "
        "no block books the lines alone, which the operator clears (RP-12 ruling 263)"
    )


def _human_review(payload: dict[str, Any]) -> Review:
    """Preserve the existing explicitly recorded human degraded floor."""
    attestor, ruling = payload.get("attestor"), payload.get("ruling")
    if not isinstance(attestor, str) or not attestor.strip():
        raise HumanReviewAttestorError
    if not isinstance(ruling, str) or not ruling.strip():
        raise HumanReviewRulingError
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    return Review(
        id=digest,
        receipt_id=f"human-{digest}",
        reviewer_id=f"human:{attestor}",
        tier=3,
        fallback_reason=ruling,
        **payload["review"],
    )


def record_human_review(
    root: Path, obpi_id: str, *, attestor: str, ruling: str, dispatch_scope: ScopeDispatcher
) -> Review:
    """Record explicit human judgment of the displayed current proof and findings.

    Caller authorization is the same operator-verbatim boundary as attestation;
    never infer this action from permission to implement or repair an OBPI.

    Returns:
        The human adversarial review, accepting every current proof and closing each open finding
        whose obligation has a current proof. It is appended to the ledger only when no identical
        review is already recorded; a review that fails validation raises instead.

    Raises:
        AcceptanceBeforeCommencementError: The order is frozen (RP-12 ruling 248).
        ValueError: A package is past its round limit, so the block comes first (ruling
            20), or the ruling has no current proof to judge.

    """
    if inspections_only(acceptance_ledger(root), obpi_id):
        raise AcceptanceBeforeCommencementError(obpi_id, "a human review")
    if is_run_id(obpi_id):
        refusal = round_bound_refusal(root, obpi_id)
        if refusal not in {None, ""}:
            raise ValueError(refusal)
    history = load_history(root, obpi_id)
    current = {proof.obligation_id: proof for proof in history.proofs}
    status = acceptance_status(root, obpi_id, dispatch_scope=dispatch_scope)
    known_findings = {
        finding.id: finding for review in history.reviews for finding in review.findings
    }
    closures = []
    for finding_id in status.open_findings:
        obligation_id = known_findings[finding_id].obligation_id
        if obligation_id is not None and obligation_id in current:
            closures.append(
                {
                    "finding_id": finding_id,
                    "obligation_id": obligation_id,
                    "proof_id": current[obligation_id].id,
                }
            )
    payload = {
        "attestor": attestor,
        "ruling": ruling,
        "review": {
            "stage": "adversarial",
            "verdict": "accepted",
            "input_digest": input_digest(root, resolve_brief(root, obpi_id)),
            "obligation_ids": list(current),
            "proof_ids": [p.id for p in current.values()],
            "accepted_proof_ids": [p.id for p in current.values()],
            "closures": closures,
        },
    }
    review = _at_ledger_position(_human_review(payload), history.proofs)
    if _validate_new_review(root, obpi_id, review):
        _append(root, obpi_id, "human-review", payload)
    return review


def owed_ids(root: Path, obpi_id: str, contract: Contract) -> set[str]:
    """Read the roster a contract still owes: a departure moves a REQ out (ruling 12).

    Returns:
        The obligation ids.

    """
    owed = {item.id for item in contract.obligations}
    if is_run_id(obpi_id):
        owed -= departed_reqs(acceptance_ledger(root), obpi_id)
    return owed


def _declared_single_driver(root: Path, obpi_id: str) -> bool:
    from gzkit.obpi_dispatch_channel import single_driver_declaration  # noqa: PLC0415

    if is_work_package_id(obpi_id):
        rows = package_rows(acceptance_ledger(root), "work_package_dispatched", obpi_id)
        return any(row.extra.get("role") == "SingleDriver" for row in rows)
    return single_driver_declaration(root, obpi_id) is not None


def _required_stages(
    root: Path, obpi_id: str, stage: Literal["stage2", "stage4"], *, closing: bool
) -> tuple[Literal["adversarial"], ...] | None:
    """Read which review stages the reducer asks for proof by proof, None meaning its own.

    A declared single driver has no second reviewer to ask. A drydock order asks for none
    here: its one closing receipt is read whole, by `closing_review_blockers`.

    Returns:
        The stages, or None for every stage the reducer requires.

    """
    if closing:
        return ()
    if _declared_single_driver(root, obpi_id):
        return () if stage == "stage2" else ("adversarial",)
    return None


def acceptance_status(
    root: Path,
    obpi_id: str,
    *,
    stage: Literal["stage2", "stage4"] = "stage4",
    obligation_ids: tuple[str, ...] | None = None,
    dispatch_scope: ScopeDispatcher,
) -> Readiness:
    """Derive readiness from current obligations, bytes and durable closure history.

    A SUPPORT obligation's cited validator scope is rechecked through *dispatch_scope*,
    which the command layer supplies (GHI #1267, item (c)).

    Returns:
        The readiness: ready only when the recorded acceptance is complete and every live
        resolver passes, with each blocker named; never ready on a read failure.

    """
    try:
        brief = resolve_brief(root, obpi_id)
        history = load_history(root, obpi_id)
        if history.contract is None:
            return Readiness(
                ready=False,
                blockers=("No durable acceptance contract/proof history",),
                open_findings=(),
            )
        current = canonical_obligations(root, brief)
        if {item.id for item in current} != owed_ids(root, obpi_id, history.contract):
            return Readiness(
                ready=False,
                blockers=(
                    (
                        "Canonical obligation roster changed; "
                        "it cannot silently replace acceptance scope"
                    ),
                ),
                open_findings=(),
            )
        closing = stage == "stage4" and takes_closing_review(root, acceptance_ledger(root), obpi_id)
        status = assess_readiness(
            current,
            history.proofs,
            history.reviews,
            input_digest=input_digest(root, brief),
            stage=stage,
            author_id=history.contract.author_id,
            obligation_ids=obligation_ids,
            required_review_stages=_required_stages(root, obpi_id, stage, closing=closing),
        )
        live_blockers = [
            *(closing_review_blockers(current, history.proofs, history.reviews) if closing else ()),
            *_live_proof_blockers(root, current, history.proofs, obligation_ids, dispatch_scope),
            *_point_blockers(root, obpi_id),
        ]
        return Readiness(
            ready=status.ready and not live_blockers,
            blockers=(*status.blockers, *live_blockers),
            open_findings=status.open_findings,
        )
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        return Readiness(ready=False, blockers=(str(exc),), open_findings=())


def _point_blockers(root: Path, obpi_id: str) -> list[str]:
    """Hold a repair order's readiness on every owed (I) point no inspection signs.

    An order reads ready only with an accepted (I) review, with no finding, at every
    point it owes; no (I) point falls inside the work (RP-12 rulings 14, 15 and 243).

    Returns:
        One blocker per unsigned point, naming the verb that mints its inspection.

    """
    if _repair_order_package(root, obpi_id) is None:
        return []
    return [
        f"{point.point_id}: the (I) point {obpi_id} owes has no accepted inspection with no "
        f"finding; mint its QAI dispatch with `uv run gz wp inspect {point.work_package} "
        f"--order {obpi_id} --point {point.point_id} --model <tier>` (RP-12 rulings 14, 15 "
        "and 243)"
        for point in unsigned_points(acceptance_ledger(root), obpi_id)
    ]


def _live_proof_blockers(
    root: Path,
    current: list[Obligation],
    proofs: list[Proof],
    obligation_ids: tuple[str, ...] | None,
    dispatch_scope: ScopeDispatcher,
) -> list[str]:
    """Recheck explicitly declared conditions and the two live canonical resolvers."""
    live_blockers = []
    for proof in {item.obligation_id: item for item in proofs}.values():
        if obligation_ids is not None and proof.obligation_id not in obligation_ids:
            continue
        if proof.environment_keys and proof.conditions_digest != execution_conditions_digest(
            proof.environment_keys
        ):
            live_blockers.append(f"{proof.obligation_id}: declared execution conditions changed")
    for obligation in current:
        if obligation_ids is not None and obligation.id not in obligation_ids:
            continue
        if obligation.kind == "SUPPORT":
            result = resolve_support_proof(
                obligation.statement, root, dispatch_scope=dispatch_scope, req_id=obligation.id
            )
        elif obligation.kind == "STRUCTURAL-FENCE":
            result = resolve_fence_proof(obligation.id, root, obligation.statement)
        else:
            continue
        if result != "pass":
            live_blockers.append(
                f"{obligation.id}: current canonical proof resolver returned {result}"
            )
    return live_blockers


def acceptance_verb(obpi_id: str) -> str:
    """Name the verb that reads this id's acceptance.

    Returns:
        `gz wp acceptance` for a work package or an order, else `gz obpi acceptance`.

    """
    return "gz wp acceptance" if is_run_id(obpi_id) else "gz obpi acceptance"


def acceptance_blockers(
    root: Path,
    obpi_id: str,
    *,
    dispatch_scope: ScopeDispatcher,
    stage: Literal["stage2", "stage4"] = "stage4",
) -> list[str]:
    """Shared refusal prose for actual stage and completion consumers."""
    status = acceptance_status(root, obpi_id, stage=stage, dispatch_scope=dispatch_scope)
    if status.ready:
        return []
    return [
        f"Acceptance blocked: {message.rstrip('.')}. Required proof and independent closure "
        f"must remain bound to canon (GHI #985; T1/T2/T3). Run "
        f"`{acceptance_verb(obpi_id)} {obpi_id} status "
        f"--stage {stage}` and repair the named obligation through the existing pipeline."
        for message in status.blockers
    ]


def completion_review(
    root: Path, obpi_id: str, *, dispatch_scope: ScopeDispatcher
) -> CompletionReview:
    """Retain all required approval/closure provenance and the actual degraded floor."""
    blockers = acceptance_blockers(root, obpi_id, dispatch_scope=dispatch_scope)
    if blockers:
        raise ValueError("; ".join(blockers))
    history = load_history(root, obpi_id)
    current = {proof.obligation_id: proof for proof in history.proofs}
    aliases = proof_aliases(history.proofs)
    channels = (
        ("adversarial",)
        if _declared_single_driver(root, obpi_id)
        else (
            "spec",
            "quality",
            "adversarial",
        )
    )
    needed = {(stage, aliases[proof.id]) for stage in channels for proof in current.values()}
    selected: dict[str, Review] = {}
    for review in history.reviews:
        covered = {(review.stage, aliases[key]) for key in review.accepted_proof_ids}
        if needed.intersection(covered):
            selected[review.id] = review
            needed.difference_update(covered)
    # Explicit closures are evidence independently of the approval set.
    closed: set[str] = set()
    for review in reversed(history.reviews):
        for closure in review.closures:
            proof = current.get(closure.obligation_id)
            if (
                proof is not None
                and closure.finding_id not in closed
                and aliases[closure.proof_id] == aliases[proof.id]
            ):
                selected[review.id] = review
                closed.add(closure.finding_id)
    primary = max(
        (review for review in selected.values() if review.stage == "adversarial"),
        key=lambda review: review.tier,
    )
    return CompletionReview(**primary.model_dump(), supporting_reviews=tuple(selected.values()))
