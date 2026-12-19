"""Requirements catalog scope, the forward rule (drydock RO-3 tranche 4).

`docs/governance/harbor-ro3-requirements-store.md` § The witness: a delivery event
appended after the cutover that names no REQ or outcome is refused (ruling 4,
advisory until RO-5; fail-closed since RO-5 tranche 4, operator 2026-10-28:
"Fail-closed, legacy exempt (Recommended)"). An event naming an OBPI or ADR id is
frozen legacy and passes; any other names a REQ, an outcome or a held work
package. Events before the cutover are never read or backfilled.

Rulings of 2026-10-22: the types are the registry's (`data/catalog/
delivery_events.json`, "All nine (Rec.)"); an event names a REQ when any of its
values carries a REQ id in either grammar, matched by the identity seam's
patterns, or names an outcome when its `outcome` field holds an `OUT-` id the catalog
holds ("Grammar over fields (Rec.)"; the id, never the code, since the contract's § Rulings
of 2026-12-17). A TASK id never names its REQ by spelling.
"""

import re
from collections import Counter
from collections.abc import Iterable, Mapping
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from gzkit.core.domain.identifiers import ReqRecordId, same_package
from gzkit.core.models import (
    ADR_POOL_ID_BODY,
    ADR_SHORT_ID_BODY,
    OBPI_SHORT_ID_BODY,
    REQ_ID_BODY_PLAIN,
)
from gzkit.models.catalog import DeliveryEventsFile

#: A REQ id in either grammar, standing alone as a token.
_REQ_NAME = re.compile(rf"(?<![\w.-])(?:{REQ_ID_BODY_PLAIN}|{ReqRecordId.body()})(?![\w.-])")
#: An OBPI or ADR id, frozen legacy work (RO-5 tranche 4); a slug may follow it.
_LEGACY_NAME = re.compile(
    rf"(?<![\w.-])(?:{OBPI_SHORT_ID_BODY}|{ADR_POOL_ID_BODY}|{ADR_SHORT_ID_BODY})(?![\w.])"
)
_ENVELOPE = frozenset({"schema", "event", "ts"})


class ForwardRuleReading(BaseModel):
    """What the forward rule read: delivery events since the cutover, and the unnamed ones."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    read: int = Field(..., ge=0, description="Listed delivery events after the cutover")
    legacy: int = Field(..., ge=0, description="Read events naming frozen OBPI or ADR work")
    unnamed: dict[str, int] = Field(
        ..., description="Event type -> events naming no REQ, outcome or held work package"
    )


def _strings(value: object) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, Mapping):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list | tuple):
        for item in value:
            yield from _strings(item)


def names_req_or_outcome(row: Mapping[str, object], outcomes: frozenset[str]) -> bool:
    """Return whether a ledger row names a REQ in any value, or by `OUT-` id an outcome held."""
    if row.get("outcome") in outcomes:
        return True
    values = (value for key, value in row.items() if key not in _ENVELOPE)
    return any(_REQ_NAME.search(text) for value in values for text in _strings(value))


def is_frozen_legacy(row: Mapping[str, object]) -> bool:
    """Read whether a ledger row names an OBPI or ADR id, frozen legacy work.

    Returns:
        True when any value outside the envelope carries one.

    """
    values = (value for key, value in row.items() if key not in _ENVELOPE)
    return any(_LEGACY_NAME.search(text) for value in values for text in _strings(value))


def _after(ts: object, cutover: datetime) -> bool:
    try:
        stamp = datetime.fromisoformat(str(ts))
    except ValueError:
        return False
    return stamp.tzinfo is not None and stamp > cutover


def _names_held_package(
    row: Mapping[str, object], work_packages: frozenset[str], orders: Mapping[str, str]
) -> bool:
    """Return whether a row names a held package, directly or through an order it holds (#1454)."""
    named = [row.get("work_package")]
    for key in ("id", "order"):
        value = row.get(key)
        if isinstance(value, str) and value in orders:
            named.append(orders[value])
    return any(same_package(name, held) for name in named for held in work_packages)


def forward_rule_reading(
    rows: Iterable[Mapping[str, object]],
    registry: DeliveryEventsFile,
    outcomes: frozenset[str],
    work_packages: frozenset[str] = frozenset(),
    orders: Mapping[str, str] | None = None,
) -> ForwardRuleReading:
    """Read the listed delivery events after the cutover and count the unnamed ones by type.

    A named event names a REQ, an outcome or a held work package; an event recorded on
    an order the catalog holds (*orders*, order id to package id) names that order's
    package (GHI #1454). An unnamed one naming an OBPI or ADR id is frozen legacy and
    counted apart.

    Returns:
        The count read, the legacy count, and the unnamed counts by type.

    """
    types = set(registry.event_types)
    delivered = [
        row for row in rows if row.get("event") in types and _after(row.get("ts"), registry.cutover)
    ]
    unnamed_rows = [
        row
        for row in delivered
        if not names_req_or_outcome(row, outcomes)
        and not _names_held_package(row, work_packages, orders or {})
    ]
    legacy = [row for row in unnamed_rows if is_frozen_legacy(row)]
    unnamed = Counter(str(row["event"]) for row in unnamed_rows if not is_frozen_legacy(row))
    return ForwardRuleReading(
        read=len(delivered), legacy=len(legacy), unnamed=dict(sorted(unnamed.items()))
    )
