"""The return to service package's ledger side: opening, binding and close (W32).

The record lives in `data/catalog/return_to_service.json`; its lifecycle lives only in
the ledger (contract § Rulings of 2026-12-10, act 4 decision 1). Three events carry it:

* `mx_session_opened` cites the RTS the opening serves, in its `rts` field;
* `mx_session_bound` binds, once, a session opened before `gz mx enter` required one
  (decision 4), the drydock open since 2026-10-20 being the case it exists for;
* `mx_session_closed` carries the RTS it closes, its closing event (decision 5), until
  W48's ratification event takes that role.

This module is the one reader of those three, so every caller resolves a session's RTS,
an RTS's session and an RTS's closure the same way, and the one writer of the binding.
"""

from typing import TYPE_CHECKING

from gzkit.ledger import Ledger, LedgerEvent
from gzkit.mx import marker

if TYPE_CHECKING:
    from pathlib import Path

OPENED_EVENT = "mx_session_opened"
BOUND_EVENT = "mx_session_bound"
CLOSED_EVENT = "mx_session_closed"


def bound_event(session_id: str, rts: str, attestor: str, operator_text: str) -> LedgerEvent:
    """Build the `mx_session_bound` row binding an open session to its RTS (decision 4).

    Typed by :class:`gzkit.events.MxSessionBoundEvent` at parse time.

    Returns:
        The row, keyed on the session it binds.

    """
    return LedgerEvent(
        event=BOUND_EVENT,
        id=session_id,
        extra={
            "session_id": session_id,
            "rts": rts,
            "attestor": attestor,
            "operator_text": operator_text,
        },
    )


def _cited(row: LedgerEvent) -> str:
    return str(row.extra.get("rts") or "")


def _session(row: LedgerEvent) -> str:
    return str(row.extra.get("session_id") or row.id)


def session_rts(ledger: Ledger, session_id: str) -> str | None:
    """Return the RTS a session serves: its opening's, else its binding's.

    Returns:
        The RTS id, or None when the opening cites none and no binding names the session.

    """
    return next(
        (
            rts
            for event in (OPENED_EVENT, BOUND_EVENT)
            for row in ledger.query(event_type=event)
            if _session(row) == session_id and (rts := _cited(row))
        ),
        None,
    )


def rts_session(ledger: Ledger, rts: str) -> str | None:
    """Return the session an RTS backs, read from the opening or binding naming it.

    Returns:
        The session id, or None when no opening or binding names the RTS.

    """
    return next(
        (
            _session(row)
            for event in (OPENED_EVENT, BOUND_EVENT)
            for row in ledger.query(event_type=event)
            if _cited(row) == rts
        ),
        None,
    )


def closed_rts_ids(ledger: Ledger) -> set[str]:
    """Return every RTS a close names: its own field, else its session's RTS (decision 5).

    Returns:
        The closed RTS ids.

    """
    closed: set[str] = set()
    for row in ledger.query(event_type=CLOSED_EVENT):
        rts = _cited(row) or session_rts(ledger, _session(row))
        if rts is not None:
            closed.add(rts)
    return closed


def booked_rts_ids(ledger: Ledger) -> set[str]:
    """Return every RTS id any opening, binding or close names, a voided row included.

    An id the ledger names is never minted again (requirements model § 2; GHI #1351),
    so the minter reads the history stream.

    Returns:
        The ids.

    """
    return {
        rts
        for event in (OPENED_EVENT, BOUND_EVENT, CLOSED_EVENT)
        for row in ledger.query(event_type=event, stream="history")
        if (rts := _cited(row))
    }


_RULINGS = "The rulings are the contract's § Rulings of 2026-12-10, act 4."


class NoOpenSessionError(LookupError):
    """No MX session is open, so there is nothing to bind."""


class BindingRefusedError(ValueError):
    """A binding act 4's decision 4 refuses; nothing was booked."""


def record_binding(
    project_root: Path, ledger: Ledger, rts: str, attestor: str, operator_text: str
) -> LedgerEvent:
    """Bind the open session to ``rts`` and book `mx_session_bound`, once (decision 4).

    The marker, a copy of the ledger's state, takes the RTS too, so the banner names it.

    The caller has read the operator's mark and found ``rts`` in the store. Refused, with
    nothing booked: a session whose opening cites an RTS or that is bound already, an RTS
    that backs another opening (W32's one per opening), and a closed RTS.

    Returns:
        The row as the ledger committed it.

    Raises:
        NoOpenSessionError: The MX condition is not on.
        BindingRefusedError: Decision 4 or W32 refuses the binding.

    """
    condition = marker.condition(project_root, ledger.path)
    if not condition.on or condition.marker is None:
        msg = (
            "No MX session is open, so there is nothing to bind. A session opened through "
            "`gz mx enter --rts <RTS-id>` cites its package already (act 4 decision 4)."
        )
        raise NoOpenSessionError(msg)
    session_id = condition.marker.session_id
    if (cited := session_rts(ledger, session_id)) is not None:
        msg = (
            f"Session {session_id} already serves {cited}; a session is bound once, and only "
            f"when its opening cites no return to service package. {_RULINGS}"
        )
        raise BindingRefusedError(msg)
    if (backed := rts_session(ledger, rts)) is not None:
        msg = (
            f"{rts} already backs session {backed}; one return to service package per opening "
            f"of the flag (W32). {_RULINGS}"
        )
        raise BindingRefusedError(msg)
    if rts in closed_rts_ids(ledger):
        msg = f"{rts} has closed and backs no opening. {_RULINGS}"
        raise BindingRefusedError(msg)
    row = ledger.append(bound_event(session_id, rts, attestor, operator_text))
    marker.write(condition.marker.model_copy(update={"rts": rts}), project_root)
    return row
