"""A writer returns the row the ledger committed, its ``ts`` included (GHI #1420).

``Ledger.append`` stamps an unstated ``ts`` under its write lock (GHI #1074). A
producer that appends an event and returns the object it built returns a
construction-time ``ts`` no row holds; RP-12 ruling 278 has every typed producer
book through ``Ledger.book``, which returns the event carrying the committed ``ts``.
"""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    import unittest

    from gzkit.ledger import Ledger


class _Booked(Protocol):
    @property
    def event(self) -> str: ...

    @property
    def id(self) -> str: ...

    @property
    def ts(self) -> str: ...


def assert_returns_the_committed_ts(
    case: unittest.TestCase, ledger: Ledger, booked: _Booked
) -> None:
    """Assert ``booked`` carries the ``ts`` of the newest row of its event and id."""
    rows = [row for row in ledger.read_all() if (row.event, row.id) == (booked.event, booked.id)]
    case.assertTrue(rows, f"the ledger holds no {booked.event} row for {booked.id}")
    case.assertEqual(booked.ts, rows[-1].ts, f"{booked.event} {booked.id}: a ts no row holds")
