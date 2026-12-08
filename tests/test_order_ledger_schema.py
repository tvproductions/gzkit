"""The ledger schema witnesses what the order writer requires at accepted and closed.

RP-12 rulings 73 and 86 have the order writer refuse an ``accepted`` move that books
no ``acceptance_ready`` and a ``closed`` move with no Gate 5 attestor and words; the
schema's conditional rules hold the same at Layer 2, so a row the writer would refuse
fails ``gz validate --ledger`` (the docs review of O2 task 4, finding 15).
"""

import tempfile
import unittest
from pathlib import Path

from gzkit.events import OrderTransitionedEvent
from gzkit.ledger import Ledger, ledger_row
from gzkit.validate_pkg.ledger_check import validate_ledger

_BASE = {
    "event": "order_transitioned",
    "id": "RO-0001-import",
    "order": "RO-0001-import",
    "work_package": "RP-0001-stamp",
    "evidence": "E",
}


class TestOrderRowsAgainstTheSchema(unittest.TestCase):
    def messages(self, **fields: object) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            event = OrderTransitionedEvent.model_validate({**_BASE, **fields})
            Ledger(path).append(ledger_row(event))
            return [error.message for error in validate_ledger(path)]

    def test_an_accepted_row_booking_readiness_passes(self) -> None:
        self.assertEqual(
            self.messages(from_state="commenced", to_state="accepted", acceptance_ready=False),
            [],
        )

    def test_an_accepted_row_booking_no_readiness_fails(self) -> None:
        """Ruling 86: an accepted move books whether the order read ready."""
        found = self.messages(from_state="commenced", to_state="accepted")
        self.assertTrue(any("acceptance_ready" in m and "accepted" in m for m in found), found)

    def test_a_closed_row_with_its_gate_5_passes(self) -> None:
        self.assertEqual(
            self.messages(
                from_state="opened",
                to_state="closed",
                decision="terminate",
                attestor="g0",
                attestation_text="terminate it",
            ),
            [],
        )

    def test_a_closed_row_with_no_attestor_fails(self) -> None:
        """Ruling 73: an order closes only through Gate 5, on an attestor's words."""
        found = self.messages(
            from_state="opened", to_state="closed", decision="terminate", attestation_text="x"
        )
        self.assertTrue(any("attestor" in m and "closed" in m for m in found), found)

    def test_each_decision_requires_its_own_field(self) -> None:
        """Ruling 73: proceed, redirect and pause each carry the field the decision names."""
        for decision, field in (
            ("proceed", "residual_risk"),
            ("redirect", "superseded_by"),
            ("pause", "revisit_condition"),
        ):
            with self.subTest(decision=decision):
                gate_5 = {
                    "from_state": "accepted",
                    "to_state": "closed",
                    "decision": decision,
                    "attestor": "g0",
                    "attestation_text": "x",
                }
                found = self.messages(**gate_5)
                self.assertTrue(any(field in m and decision in m for m in found), found)
                self.assertEqual(self.messages(**gate_5, **{field: "named"}), [])

    def frozen_messages(self, *controls: object) -> list[str]:
        """Validate a frozen row whose declared controls are written as given."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            event = OrderTransitionedEvent.model_validate(
                {**_BASE, "from_state": "opened", "to_state": "frozen", "risk_note": "r",
                 "review_receipt": "v", "baseline": [{"req": "REQ-0001-stamp", "revision": 1}]}
            )  # fmt: skip
            row = ledger_row(event)
            row.extra["declared_controls"] = list(controls)
            Ledger(path).append(row)
            return [error.message for error in validate_ledger(path)]

    def test_a_declared_control_the_freeze_admits_passes(self) -> None:
        good = {"control": "rule:mx-mode", "kind": "rule", "surface_name": "mx-mode"}
        self.assertEqual(self.frozen_messages(good), [])

    def test_a_malformed_declared_control_fails(self) -> None:
        """Rulings 268 and 269: the schema holds a declared control to its model's shape.

        A row the schema admitted but the model refused raised in every owed-point read,
        commencement, readiness, Gate 5 and the package's close (O6's inspection, finding 18).
        """
        good = {"control": "rule:mx-mode", "kind": "rule", "surface_name": "mx-mode"}
        for broken in (
            {**good, "kind": "lint"},
            {**good, "control": "mx-mode"},
            {**good, "surface_name": ""},
            {"control": "rule:mx-mode", "kind": "rule"},
            "rule:mx-mode",
        ):
            with self.subTest(broken=broken):
                self.assertNotEqual(self.frozen_messages(broken), [])

    def test_an_accepted_row_booking_null_readiness_fails(self) -> None:
        """Ruling 86: readiness is booked as true or false, never left null."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            event = OrderTransitionedEvent.model_validate(
                {**_BASE, "from_state": "commenced", "to_state": "accepted"}
            )
            row = ledger_row(event)
            row.extra["acceptance_ready"] = None
            Ledger(path).append(row)
            found = [error.message for error in validate_ledger(path)]
        self.assertTrue(any("acceptance_ready" in m for m in found), found)

    def test_a_closed_row_with_blank_gate_5_words_fails(self) -> None:
        """Ruling 73: the attestor and the operator's words are never blank."""
        gate_5 = {
            "from_state": "opened",
            "to_state": "closed",
            "decision": "terminate",
            "attestor": "g0",
            "attestation_text": "terminate it",
        }
        for field in ("attestor", "attestation_text"):
            with self.subTest(field=field):
                found = self.messages(**{**gate_5, field: ""})
                self.assertTrue(any(field in m for m in found), found)

    def test_each_decisions_own_field_is_never_blank(self) -> None:
        """Ruling 73: the field a decision names carries words, not an empty string."""
        for decision, field in (
            ("proceed", "residual_risk"),
            ("redirect", "superseded_by"),
            ("pause", "revisit_condition"),
        ):
            with self.subTest(decision=decision):
                gate_5 = {
                    "from_state": "accepted",
                    "to_state": "closed",
                    "decision": decision,
                    "attestor": "g0",
                    "attestation_text": "x",
                    field: "",
                }
                found = self.messages(**gate_5)
                self.assertTrue(any(field in m for m in found), found)

    def test_a_frozen_row_needs_neither(self) -> None:
        self.assertEqual(
            self.messages(
                from_state="opened",
                to_state="frozen",
                baseline=[{"req": "REQ-0001-stamp", "revision": 1}],
                risk_note="r",
                review_receipt="rv",
            ),
            [],
        )


if __name__ == "__main__":
    unittest.main()
