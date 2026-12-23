"""Typed refusals of the durable acceptance store (GHI #985).

Each class names one failure ``gzkit.acceptance_store`` refuses and subclasses
the ``ValueError`` it raised before, so every existing handler and message
assertion still holds. They live here because the store module was already past
the 600-line module guidance then in ``.gzkit/rules/pythonic.md``.
"""


class NoCanonicalBriefError(ValueError):
    """An OBPI ID resolves to no canonical brief."""

    def __init__(self, obpi_id: str) -> None:
        """Build the refusal message from ``obpi_id``."""
        self.obpi_id = obpi_id
        super().__init__(f"No canonical brief for {obpi_id}")


class ContractReplacedError(ValueError):
    """A recorded acceptance contract differs from the one already on the ledger."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Acceptance contract cannot be silently replaced")


class UnknownAcceptanceRecordTypeError(ValueError):
    """An acceptance ledger record carries a record type the store does not know."""

    def __init__(self, kind: object) -> None:
        """Build the refusal message from ``kind``."""
        self.kind = kind
        super().__init__(f"Unknown acceptance record type: {kind}")


class AcceptanceAlreadyInitializedError(ValueError):
    """Re-initialization would change the recorded author or obligation identities."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__(
            "Acceptance already initialized; preserve its author and obligation identities"
        )


class AcceptanceUninitializedError(ValueError):
    """A proof or review is recorded before acceptance was initialized."""

    def __init__(self, record: str) -> None:
        """Build the refusal message from ``record``."""
        self.record = record
        super().__init__(f"Initialize acceptance before recording {record}")


class StaleProofObligationError(ValueError):
    """A proof names no current canonical obligation at its contract digest."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Proof does not describe a current canonical obligation")


class ProofIdReplacedError(ValueError):
    """A proof reuses the ID of an earlier recorded execution."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("A proof ID cannot replace an earlier execution")


class UnsuccessfulReviewReceiptError(ValueError):
    """A review is extracted from something other than a successful ARB step receipt."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Review requires a successful ARB step receipt")


class ReviewReceiptIdentityError(ValueError):
    """A review receipt carries no ARB step run ID."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Review receipt has no execution identity")


class ReviewReceiptOutputError(ValueError):
    """A review receipt's output holds other than exactly one review object."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__(
            "Receipt output must contain exactly one gzkit.acceptance.review.v1 object"
        )


# A TypeError too: raised when an isinstance check fails (TRY004); ValueError keeps its handlers.
class ReviewReceiptCommandError(ValueError, TypeError):
    """A review receipt records no executable command."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Review receipt has no executable command")


class ReviewInvocationUnrecordedError(ValueError):
    """A review receipt does not record an independent agent invocation."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Acceptance review receipt must record the independent agent invocation")


class TierTwoAdversarialFallbackError(ValueError):
    """A tier-2 adversarial review omits the observed cross-vendor unavailability."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__(
            "Tier-2 adversarial review requires the observed cross-vendor unavailability"
        )


class CallerSuppliedReviewTierError(ValueError):
    """A review payload supplies the tier the execution transport derives."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Review tier is derived from the execution transport")


class CallerSuppliedReviewCheckTierError(ValueError):
    """A review payload supplies the check tier its dispatch record decides (RP-12 ruling 15)."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__(
            "A review's check tier, second person or inspection, is read from the reviewer's "
            "dispatch record and never supplied by the review (RP-12 rulings 15 and 238); "
            "drop `check_tier` from the review object."
        )


class CallerSuppliedReviewPointError(ValueError):
    """A review payload names the (I) point its QAI dispatch decides (RP-12 ruling 244)."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__(
            "The (I) point an inspection signs is its QAI dispatch's subject, booked at import "
            "and never named by the review (RP-12 ruling 244); drop `point` from the review "
            "object."
        )


class AcceptanceBeforeCommencementError(ValueError):
    """A frozen order's acceptance takes a record other than an inspection (RP-12 ruling 248)."""

    def __init__(self, order: str, record: str) -> None:
        """Build the refusal from the frozen order and the record refused."""
        self.order, self.record = order, record
        super().__init__(
            f"Order {order} is frozen, and its acceptance admits init, an inspection-stage "
            f"review and status alone; {record} waits until the order commences (RP-12 "
            f"rulings 60 and 248). Commence it with `uv run gz wp order commence {order} "
            "--evidence <ref>` once each tag's hanging point is inspected."
        )


class ReviewStageTierError(ValueError):
    """A review's stage disagrees with its dispatch's check tier (RP-12 ruling 247)."""

    def __init__(self, obpi_id: str, stage: str, check_tier: str) -> None:
        """Build the refusal from the review's subject, its stage and the tier it bound."""
        self.obpi_id, self.stage, self.check_tier = obpi_id, stage, check_tier
        wanted = (
            "an `inspection` stage, the stage a QAI dispatch's review takes"
            if check_tier == "inspection"
            else "a spec, quality or adversarial stage; only a QAI dispatch signs an inspection"
        )
        super().__init__(
            f"The review on {obpi_id} carries the {stage!r} stage, and its check tier is "
            f"{check_tier}: it takes {wanted} (RP-12 ruling 247). Re-run the review with the "
            "stage its dispatch signs."
        )


class ReviewDispatchUnreadError(ValueError):
    """A repair order's review receipt names no dispatch, or two (RP-12 ruling 238)."""

    def __init__(self, order: str) -> None:
        """Build the refusal message from ``order``."""
        self.order = order
        super().__init__(
            f"A review on repair order {order} is bound to its reviewer's dispatch by the one "
            "`GZKIT-DISPATCH:` line its receipt's recorded command carries, and this command "
            "carries none or two different ones (RP-12 rulings 238 and 239). Re-run the review "
            "with the dispatch line `gz wp dispatch` printed in the reviewer's prompt."
        )


class ReviewDispatchUnknownError(ValueError):
    """A repair order's review names a dispatch the ledger does not hold, or a voided one."""

    def __init__(self, order: str, dispatch_id: str) -> None:
        """Build the refusal message from ``order`` and ``dispatch_id``."""
        self.order, self.dispatch_id = order, dispatch_id
        super().__init__(
            f"The review on repair order {order} names dispatch {dispatch_id}, which the "
            "ledger does not hold or which is voided (RP-12 ruling 238). Book the reviewer's "
            "dispatch with `uv run gz wp dispatch`, and re-run the review under its line."
        )


class ReviewDispatchRoleError(ValueError):
    """A repair order's review names a dispatch whose role reviews nothing (RP-12 ruling 238)."""

    def __init__(self, order: str, dispatch_id: str, role: str) -> None:
        """Build the refusal message from ``order``, ``dispatch_id`` and ``role``."""
        self.order, self.dispatch_id, self.role = order, dispatch_id, role
        super().__init__(
            f"The review on repair order {order} names dispatch {dispatch_id}, a {role} "
            "dispatch, and that role reviews nothing: a review is signed by a SpecReviewer or "
            "QualityReviewer dispatch, second person, or a QAI dispatch, inspection (RP-12 "
            "ruling 238). Re-run the review under a reviewer's dispatch line."
        )


class ReviewDispatchOrderError(ValueError):
    """A repair order's review names another order's or package's dispatch (RP-12 ruling 241)."""

    def __init__(
        self, order: str, dispatch_id: str, package: str, dispatched_on: str | None
    ) -> None:
        """Build the refusal from the review's order and the dispatch's package and order."""
        self.order, self.dispatch_id = order, dispatch_id
        self.package, self.dispatched_on = package, dispatched_on
        super().__init__(
            f"The review on repair order {order} names dispatch {dispatch_id}, dispatched on "
            f"{package} order {dispatched_on or '(none)'}, and a review is signed only by a "
            "dispatch on its "
            "own order and package (RP-12 ruling 241). Dispatch a reviewer on this order and "
            "re-run the review under its line."
        )


class ReviewDispatchSpentError(ValueError):
    """A repair order's review names a dispatch a booked review is already bound to."""

    def __init__(self, order: str, dispatch_id: str) -> None:
        """Build the refusal message from ``order`` and ``dispatch_id``."""
        self.order, self.dispatch_id = order, dispatch_id
        super().__init__(
            f"The review on repair order {order} names dispatch {dispatch_id}, which already "
            "signed a booked review, and a reviewer dispatch signs one review (RP-12 ruling "
            "241). Dispatch a reviewer for this round and re-run the review under its line."
        )


class ReviewOrderPackageUnknownError(ValueError):
    """A review names an order whose package the ledger or the catalog does not hold."""

    def __init__(self, order: str, package: str | None) -> None:
        """Build the refusal message from ``order`` and ``package``."""
        self.order, self.package = order, package
        super().__init__(
            f"The review names order {order}, whose package "
            f"{package or '(none on the ledger)'} the catalog does not hold, so its binding "
            "cannot be read and is refused rather than read as second person (RP-12 ruling "
            "240). Restore the package to data/catalog/work_packages.json."
        )


class CallerSuppliedReviewIdError(ValueError):
    """A review payload supplies an ID the executed receipt assigns."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Review IDs are assigned from the executed receipt, never caller supplied")


class HumanReviewAttestorError(ValueError):
    """A human review names no attestor."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Human review requires an identified attestor")


class HumanReviewRulingError(ValueError):
    """A human review carries no verbatim operator ruling."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Human review requires the operator's verbatim ruling")


class ClosingReviewCoverageError(ValueError):
    """A drydock order's closing review approves a requirement it does not cover."""

    def __init__(self, order_id: str, missing: list[str]) -> None:
        """Build the refusal message from ``order_id`` and ``missing``."""
        self.order_id = order_id
        self.missing = missing
        super().__init__(
            f"The closing review of {order_id} approves with no `coverage` entry for "
            f"{', '.join(missing)}. One review closes a drydock order, so it covers "
            "specification, quality and adversarial evidence for every requirement (operator, "
            "2026-12-23). Nothing was recorded; return the review with each entry"
        )


class ClosingReviewTruncatedError(ValueError):
    """A drydock order's closing review was cut when its receipt was stored."""

    def __init__(self, order_id: str) -> None:
        """Build the refusal message from ``order_id``."""
        self.order_id = order_id
        super().__init__(
            f"The closing review of {order_id} is on a receipt that kept only the end of the "
            "reviewer's output. Nothing was recorded; run the review again with `uv run gz arb "
            "step --name <name> --max-output-chars -1 -- <reviewer command>`"
        )
