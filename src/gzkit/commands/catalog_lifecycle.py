"""``gz catalog transition``: an admitted outcome's moves in its lifecycle (RP-11 Path 1).

The lifecycle is requirements model § 13.6 correction 4's, under the operator's
"Return-to-origin (Rec.)" grammar of 2026-10-22. This verb books `designing` and the side
states `blocked` and `deferred`, and the return from a side state to its origin; every other
state has its own writer: `queued` the admission, `specified` the approval, `verified` the work
path (Path 3; operator, 2026-12-20: "Defer verified to Path 3"), `validated` never, being
derived, `released` the release path, `withdrawn` RP-5's withdrawal. The operator's words are
booked as the move's evidence. It writes no store file; the read, the check and the booking
share the ledger's lock.
"""

from gzkit.catalog_ledger import CatalogLedgerError, intakes, record_outcome_transition
from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.catalog import read_catalog
from gzkit.commands.common import ensure_initialized, get_project_root
from gzkit.core.exceptions import PolicyBreachError, ResourceNotFoundError
from gzkit.ledger import Ledger


def catalog_transition_cmd(
    *, outcome: str, to_state: str, operator_text: str, as_json: bool
) -> None:
    """Book one lifecycle move for an admitted outcome, on the operator's words.

    Raises:
        ResourceNotFoundError: The store holds no such outcome; nothing is booked.
        PolicyBreachError: The outcome was never admitted, the grammar refuses the move, or the
            words are empty; nothing is booked.

    """
    config = ensure_initialized()
    root = get_project_root()
    catalog = read_catalog(root)
    held = catalog.outcome_named(outcome)
    if held is None:
        msg = (
            f"{outcome!r} is no outcome data/catalog/outcomes.json holds. Name an admitted "
            "outcome by its OUT- id or short form, then re-run `uv run gz catalog transition`."
        )
        raise ResourceNotFoundError(msg)
    ledger = Ledger(root / config.paths.ledger)
    if held.id not in intakes(ledger):
        msg = (
            f"{held.id} has no intake on the ledger: it was never admitted. An outcome moves "
            "once `uv run gz catalog admit` has admitted it (RP-11 ruling 1). Nothing was booked."
        )
        raise PolicyBreachError(msg)
    if not operator_text.strip():
        msg = (
            "--operator-text is empty. A move is booked on the operator's words, recorded as its "
            "evidence (RP-11 Path 1). Re-run with their words, verbatim."
        )
        raise PolicyBreachError(msg)
    try:
        event = record_outcome_transition(
            catalog,
            ledger,
            held.id,
            to_state,
            evidence=f"operator: {operator_text}",
        )
    except CatalogLedgerError as exc:
        msg = (
            f"{exc} The lifecycle is requirements model § 13.6 correction 4's. Nothing was "
            "booked; re-run `uv run gz catalog transition <OUT-id> --to <state> --operator-text "
            '"<words>"` with a move the grammar allows.'
        )
        raise PolicyBreachError(msg) from exc
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(event if as_json else f"Moved {held.id} from {event.from_state} to {event.to_state}.")
