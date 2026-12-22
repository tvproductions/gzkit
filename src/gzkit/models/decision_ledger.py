"""The classic ADR's ledger side: the operator's approval of an edition, and retirement.

The classic ADR rulings of 2026-11-08 (`docs/governance/harbor-classic-adr-change-order.md`,
the settled design and CO-6) and requirements model § 13.1: a classic ADR is one architecture
decision, `proposed`, `Current` or `Retired`, counted by edition. An edition is made Current
only by the operator's separate, explicit approval of that identified edition, booked here as
`adr_edition_approved`; retirement is `adr_retired`. A decision's state is read from these
events alone, never from its file (operator, 2026-12-22: the ADR returned to its true
purpose). Each writer books under the ledger's one lock and then runs the caller's file
write, so the operator's words are never lost to a failed write.
"""

from typing import TYPE_CHECKING, Literal, NamedTuple

from gzkit.events import AdrEditionApprovedEvent, AdrRetiredEvent

if TYPE_CHECKING:
    from collections.abc import Callable

    from gzkit.ledger import Ledger

DecisionState = Literal["proposed", "Current", "Retired"]


class DecisionLedgerError(ValueError):
    """A decision event the classic ADR's rules refuse; nothing was written."""


class EditionApproval(NamedTuple):
    """What the operator approves: one identified edition, at its commit, with its body."""

    decision: str
    edition: str
    path: str
    commit: str
    body_sha256: str
    attestor: str
    operator_text: str


class Retirement(NamedTuple):
    """What the operator retires: a decision, why, and what replaces it, if anything."""

    decision: str
    reason: str
    replaced_by: str | None
    attestor: str
    operator_text: str


class DecisionReading(NamedTuple):
    """A decision's state as the ledger holds it."""

    state: DecisionState
    approval: AdrEditionApprovedEvent | None
    retirement: AdrRetiredEvent | None


def _approvals(ledger: Ledger, decision: str) -> list[AdrEditionApprovedEvent]:
    return [
        AdrEditionApprovedEvent.model_validate(
            {"event": row.event, "id": row.id, "ts": row.ts, **row.extra}
        )
        for row in ledger.query(event_type="adr_edition_approved")
        if row.id == decision
    ]


def _retirements(ledger: Ledger, decision: str) -> list[AdrRetiredEvent]:
    return [
        AdrRetiredEvent.model_validate(
            {"event": row.event, "id": row.id, "ts": row.ts, **row.extra}
        )
        for row in ledger.query(event_type="adr_retired")
        if row.id == decision
    ]


def decision_state(ledger: Ledger, decision: str) -> DecisionReading:
    """Read a decision's state: Retired once retired, Current once approved, else proposed.

    Returns:
        The state, the approval in force (the newest), and the retirement, if any.

    """
    approvals = _approvals(ledger, decision)
    retirements = _retirements(ledger, decision)
    approval = approvals[-1] if approvals else None
    if retirements:
        return DecisionReading("Retired", approval, retirements[-1])
    return DecisionReading("Current" if approval else "proposed", approval, None)


def _words(attestor: str, operator_text: str, act: str) -> None:
    if not attestor.strip() or not operator_text.strip():
        msg = (
            f"{act} is the operator's own act: it needs the attestor and the operator's words, "
            "verbatim (the classic ADR rulings of 2026-11-08, Approval)."
        )
        raise DecisionLedgerError(msg)


def compose_edition_approval(
    ledger: Ledger, asked: EditionApproval
) -> list[AdrEditionApprovedEvent]:
    """Compose the approval of one edition, refused for a retired decision or no words.

    Returns:
        The one event to book.

    Raises:
        DecisionLedgerError: The decision is retired, or the act carries no words.

    """
    _words(asked.attestor, asked.operator_text, "Approving an ADR edition")
    reading = decision_state(ledger, asked.decision)
    if reading.state == "Retired":
        msg = (
            f"{asked.decision} is Retired; a retired decision is never approved again. A "
            "different choice is a new ADR: `uv run gz adr new`."
        )
        raise DecisionLedgerError(msg)
    held = reading.approval
    if held is not None and (held.edition, held.commit, held.body_sha256) == (
        asked.edition,
        asked.commit,
        asked.body_sha256,
    ):
        msg = (
            f"{asked.edition} at {asked.commit[:12]} is already the approval in force; an "
            "approval identical to it books nothing new."
        )
        raise DecisionLedgerError(msg)
    return [
        AdrEditionApprovedEvent(
            event="adr_edition_approved",
            id=asked.decision,
            edition=asked.edition,
            path=asked.path,
            commit=asked.commit,
            body_sha256=asked.body_sha256,
            attestor=asked.attestor,
            operator_text=asked.operator_text,
        )
    ]


def book_edition_approval(
    ledger: Ledger,
    prepare: Callable[[Ledger], EditionApproval],
    *,
    then: Callable[[AdrEditionApprovedEvent], object],
) -> AdrEditionApprovedEvent:
    """Book an edition's approval under the ledger's lock, then run the file write.

    Returns:
        The booked approval.

    """

    def write(events: list[AdrEditionApprovedEvent]) -> None:
        then(events[0])

    booked = ledger.book_checked_act(
        lambda reading: compose_edition_approval(reading, prepare(reading)), then=write
    )
    return booked[0]


def compose_retirement(ledger: Ledger, asked: Retirement) -> list[AdrRetiredEvent]:
    """Compose a decision's retirement, refused when already retired or with no words.

    Returns:
        The one event to book.

    Raises:
        DecisionLedgerError: The decision is already retired, its replacement is retired, or
            the act carries no reason or words.

    """
    _words(asked.attestor, asked.operator_text, "Retiring an ADR")
    if not asked.reason.strip():
        msg = "A retirement records its reason (the classic ADR rulings of 2026-11-08, State)."
        raise DecisionLedgerError(msg)
    if decision_state(ledger, asked.decision).state == "Retired":
        msg = f"{asked.decision} is already Retired."
        raise DecisionLedgerError(msg)
    if (
        asked.replaced_by is not None
        and decision_state(ledger, asked.replaced_by).state == "Retired"
    ):
        msg = f"{asked.replaced_by} is Retired, so it replaces nothing; name a standing decision."
        raise DecisionLedgerError(msg)
    return [
        AdrRetiredEvent(
            event="adr_retired",
            id=asked.decision,
            reason=asked.reason,
            replaced_by=asked.replaced_by,
            attestor=asked.attestor,
            operator_text=asked.operator_text,
        )
    ]


def book_retirement(
    ledger: Ledger,
    prepare: Callable[[Ledger], Retirement],
    *,
    then: Callable[[AdrRetiredEvent], object],
) -> AdrRetiredEvent:
    """Book a decision's retirement under the ledger's lock, then run the file write.

    Returns:
        The booked retirement.

    """

    def write(events: list[AdrRetiredEvent]) -> None:
        then(events[0])

    booked = ledger.book_checked_act(
        lambda reading: compose_retirement(reading, prepare(reading)), then=write
    )
    return booked[0]
