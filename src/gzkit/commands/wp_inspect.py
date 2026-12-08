"""`gz wp inspect`: mint a QAI dispatch against an owed (I) point (RP-12 O6 task 2).

The command layer reads the project, the catalog, the ledger and the order's current
acceptance input digest, and hands them to `gzkit.mx.inspection`, which refuses or
books the dispatch and composes the brief (rulings 236, 245 and 246). The brief is
printed whole, for the coordinator to relay unaltered.
"""

import json
from pathlib import Path

from gzkit.acceptance_execution import input_digest
from gzkit.acceptance_store import resolve_brief
from gzkit.arb.pair_reporter import PairReceipt, pair_receipt_contradictions, read_pair_receipt
from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.common import ensure_initialized, get_project_root
from gzkit.core.exceptions import PolicyBreachError, ResourceNotFoundError, ValidationError
from gzkit.ledger import Ledger
from gzkit.models.catalog import load_catalog
from gzkit.mx.inspection import InspectRequest, record_inspection_dispatch


def _pair_receipt(path: str | None, root: Path) -> PairReceipt | None:
    """Read ``--pair-receipt`` from disk and check it against its runs' receipts (ruling 274).

    The writer reads no file; the pair is believed only where the red and green receipts it
    names, under *root*'s receipts root, say the same.

    Returns:
        The pair receipt, or None when no path was given.

    Raises:
        ValidationError: The path names no readable pair receipt, or its runs' receipts
            contradict it.

    """
    if path is None:
        return None
    rerun = "`uv run gz arb pair --commit <sha> --point <red point>` (RP-12 ruling 274)"
    try:
        pair = read_pair_receipt(json.loads(Path(path).read_text(encoding="utf-8")))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        msg = f"--pair-receipt {path} is no readable pair receipt: {exc}. Write one with {rerun}."
        raise ValidationError(msg) from exc
    if contradictions := pair_receipt_contradictions(pair, root):
        msg = (
            f"--pair-receipt {path} is contradicted by its runs: {'; '.join(contradictions)}. "
            f"A pair is believed only where its receipts agree; write it afresh with {rerun}."
        )
        raise ValidationError(msg)
    return pair


def wp_inspect_cmd(
    *, fields: dict[str, object], as_json: bool, pair_receipt: str | None = None
) -> None:
    """Mint one QAI dispatch against an owed (I) point and print its brief (ruling 236).

    The point is one the order's record owes (rulings 242, 266, 268 and 271), named as
    `gz wp inspect --point` takes it (rulings 245, 268 and 271); a red witness is taken
    with its pair receipt, read here (ruling 274). The brief carries the dispatch line,
    the point's events, its check and the return contract (ruling 246).

    Raises:
        PolicyBreachError: The inspection is refused; nothing is booked.
        ResourceNotFoundError: The intended root is not an existing directory.
        ValidationError: ``--root`` was given empty.

    """
    config = ensure_initialized()
    root = get_project_root()
    catalog, ledger = load_catalog(root), Ledger(root / config.paths.ledger)
    fields = catalog.stored_ids(fields)
    named = fields.get("root")
    if named is not None and not str(named).strip():
        msg = "--root names a directory; it is empty. Omit it to inspect for this project."
        raise ValidationError(msg)
    intended = Path(str(root if named is None else named)).expanduser().resolve()
    if not intended.is_dir():
        msg = f"The intended root {intended.as_posix()} is not an existing directory."
        raise ResourceNotFoundError(msg)
    order = str(fields["order"])
    pair = _pair_receipt(pair_receipt, root)
    try:
        request = InspectRequest.model_validate(
            {**fields, "root": intended.as_posix(), "pair_receipt": pair}
        )
        inspection = record_inspection_dispatch(
            catalog,
            ledger,
            request,
            input_digest=lambda: input_digest(root, resolve_brief(root, order)),
        )
    except ValueError as exc:
        raise PolicyBreachError(str(exc)) from exc
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit(
            {
                "dispatch_id": inspection.event.dispatch_id,
                "point": inspection.point.point_id,
                "order": order,
                "work_package": inspection.event.work_package,
                "intended_root": inspection.event.intended_root,
                "brief": inspection.brief,
            }
        )
        return
    fmt.emit(
        f"Minted QAI dispatch {inspection.event.dispatch_id} on point "
        f"{inspection.point.point_id} of order {order}, for {inspection.event.intended_root}."
    )
    fmt.emit("Relay this brief to the inspector unaltered:")
    fmt.emit_verbatim(inspection.brief)
