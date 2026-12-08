"""One id series read from the ledger's history (RP-12 rulings 111, 169 and 176).

A tag, a maintenance-record entry and a discrepancy are each minted in one series
read from the ledger, their only store (rulings 4, 8, 111 and 169), in their kind's
form from the identifier module, `PREFIX-<n>-<slug>` padded to its minimum width
(requirements model § 13.2, W30, W34). The series is numbered past every number the
ledger's history names, a voided row and a two-digit row included, so a number never
returns (ruling 176): ruling 170 has a commit subject name its entry, and a reissued
number would point to two acts.
"""

import re
from typing import TYPE_CHECKING

from gzkit.kernel import ValidationErrors

if TYPE_CHECKING:
    from gzkit.core.domain.identifiers import SequentialRecordId
    from gzkit.ledger import Ledger


def _minted(kind: type[SequentialRecordId], number: int, slug: str) -> str:
    record = kind.create(number=number, slug=slug)
    if isinstance(record, ValidationErrors):
        raise ValueError(record.message)  # noqa: TRY004 -- a refused slug, a value fault
    return record.text


def _next_number(ledger: Ledger, event_type: str, kind: type[SequentialRecordId]) -> int:
    shape = re.compile(rf"^{re.escape(kind.KIND)}-([0-9]+)-")
    numbers = [
        int(match.group(1))
        for row in ledger.query(event_type=event_type, stream="history")
        if (match := shape.match(row.id))
    ]
    return max(numbers, default=0) + 1


def next_series_ids(
    ledger: Ledger, event_type: str, kind: type[SequentialRecordId], slugs: tuple[str, ...]
) -> tuple[str, ...]:
    """Return the next ids for rows one act books together, each past the one before it.

    A slug the kind's form refuses raises ``ValueError``; callers check slugs first.

    Returns:
        One id of ``kind`` per slug, numbered on from `next_series_id`'s.

    """
    first = _next_number(ledger, event_type, kind)
    return tuple(_minted(kind, first + index, slug) for index, slug in enumerate(slugs))


def next_series_id(
    ledger: Ledger, event_type: str, kind: type[SequentialRecordId], slug: str
) -> str:
    """Return the next id in ``kind``'s series: the highest number its history names, plus one.

    The number is read from each row's ``id`` by its prefix alone, so a voided row, a
    two-digit row and a row the event's model no longer admits all still hold their number.
    A slug the kind's form refuses raises ``ValueError``; callers check slugs first.

    Returns:
        The id, ``PREFIX-<n>-<slug>``, numbered past every ``event_type`` row ever booked.

    """
    return _minted(kind, _next_number(ledger, event_type, kind), slug)
