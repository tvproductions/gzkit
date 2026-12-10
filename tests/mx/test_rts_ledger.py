"""The return to service package's ledger side: the minting's act 4, task 2.

Contract § Rulings of 2026-12-10, *Act 4's design*: the record's lifecycle lives in the
ledger alone (decision 1). An opening cites its RTS on `mx_session_opened`; a session
opened before the requirement is bound once by `mx_session_bound` (decision 4); and
`mx_session_closed` carries the RTS it closes, the RTS's closing event (decision 5).
"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override

from gzkit.events import (
    MxSessionBoundEvent,
    MxSessionClosedEvent,
    MxSessionOpenedEvent,
    parse_typed_event,
)
from gzkit.ledger import Ledger, LedgerEvent
from gzkit.mx.rts import (
    BOUND_EVENT,
    booked_rts_ids,
    bound_event,
    closed_rts_ids,
    rts_session,
    session_rts,
)


def _opened(session_id: str, rts: str = "") -> LedgerEvent:
    extra: dict[str, object] = {
        "session_id": session_id,
        "reason": "test",
        "attestor": "g0",
        "inspection_scope": [],
        "mode": "safe",
        "contract": "",
    }
    if rts:
        extra["rts"] = rts
    return LedgerEvent(event="mx_session_opened", id=session_id, extra=extra)


def _closed(session_id: str, rts: str = "") -> LedgerEvent:
    extra: dict[str, object] = {
        "session_id": session_id,
        "attestor": "g0",
        "operator_text": "return it to service",
    }
    if rts:
        extra["rts"] = rts
    return LedgerEvent(event="mx_session_closed", id=session_id, extra=extra)


class _LedgerCase(unittest.TestCase):
    @override
    def setUp(self) -> None:
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ledger = Ledger(Path(tmp.name) / "ledger.jsonl")

    def book(self, *events: LedgerEvent) -> None:
        for event in events:
            self.ledger.append(event)


class TestTheBoundEvent(unittest.TestCase):
    """Decision 4: the binding names the session, the RTS and the operator's attestor."""

    def test_the_binding_parses_as_its_typed_event(self):
        row = bound_event("s-1", "RTS-0001-harbor", "g0", "bind it")
        typed = parse_typed_event(
            {"schema": "gzkit.ledger.v1", "event": row.event, "id": row.id, "ts": row.ts}
            | row.extra
        )
        if not isinstance(typed, MxSessionBoundEvent):
            self.fail(f"the binding parsed as {type(typed).__name__}")
        self.assertEqual(
            (typed.session_id, typed.rts, typed.attestor, typed.operator_text),
            ("s-1", "RTS-0001-harbor", "g0", "bind it"),
        )
        self.assertEqual(row.event, BOUND_EVENT)

    def test_an_older_opening_and_close_parse_with_no_rts(self):
        for row in (_opened("s-1"), _closed("s-1")):
            with self.subTest(event=row.event):
                typed = parse_typed_event(
                    {"schema": "gzkit.ledger.v1", "event": row.event, "id": row.id, "ts": row.ts}
                    | row.extra
                )
                if not isinstance(typed, MxSessionOpenedEvent | MxSessionClosedEvent):
                    self.fail(f"{row.event} parsed as {type(typed).__name__}")
                self.assertEqual(typed.rts, "")


class TestSessionRts(_LedgerCase):
    """A session's RTS is read from its opening, or else from its binding (decision 4)."""

    def test_an_opening_that_cites_an_rts_names_it(self):
        self.book(_opened("s-1", "RTS-0002-check"))
        self.assertEqual(session_rts(self.ledger, "s-1"), "RTS-0002-check")

    def test_a_session_opened_without_one_reads_its_binding(self):
        self.book(_opened("s-1"), bound_event("s-1", "RTS-0001-harbor", "g0", "bind it"))
        self.assertEqual(session_rts(self.ledger, "s-1"), "RTS-0001-harbor")

    def test_a_session_neither_cited_nor_bound_has_none(self):
        self.book(_opened("s-1"), bound_event("s-2", "RTS-0001-harbor", "g0", "bind it"))
        self.assertIsNone(session_rts(self.ledger, "s-1"))

    def test_an_rts_names_the_session_it_backs(self):
        self.book(_opened("s-1"), bound_event("s-1", "RTS-0001-harbor", "g0", "bind it"))
        self.book(_opened("s-2", "RTS-0002-check"))
        self.assertEqual(rts_session(self.ledger, "RTS-0001-harbor"), "s-1")
        self.assertEqual(rts_session(self.ledger, "RTS-0002-check"), "s-2")
        self.assertIsNone(rts_session(self.ledger, "RTS-0003-none"))


class TestClosedRts(_LedgerCase):
    """Decision 5: an RTS is closed when a close citing it exists."""

    def test_a_close_citing_the_rts_closes_it(self):
        self.book(_opened("s-1", "RTS-0002-check"), _closed("s-1", "RTS-0002-check"))
        self.assertEqual(closed_rts_ids(self.ledger), {"RTS-0002-check"})

    def test_an_open_session_leaves_its_rts_open(self):
        self.book(_opened("s-1", "RTS-0002-check"))
        self.assertEqual(closed_rts_ids(self.ledger), set())

    def test_a_close_without_the_field_closes_the_rts_its_session_resolves_to(self):
        self.book(
            _opened("s-1"), bound_event("s-1", "RTS-0001-harbor", "g0", "bind it"), _closed("s-1")
        )
        self.assertEqual(closed_rts_ids(self.ledger), {"RTS-0001-harbor"})


class TestBookedRts(_LedgerCase):
    """An id the ledger names is never minted again (requirements model § 2; GHI #1351)."""

    def test_every_opening_binding_and_close_names_a_booked_id(self):
        self.book(
            _opened("s-1", "RTS-0002-check"),
            _opened("s-2"),
            bound_event("s-2", "RTS-0001-harbor", "g0", "bind it"),
            _closed("s-3", "RTS-0005-gone"),
        )
        self.assertEqual(
            booked_rts_ids(self.ledger),
            {"RTS-0001-harbor", "RTS-0002-check", "RTS-0005-gone"},
        )


if __name__ == "__main__":
    unittest.main()
