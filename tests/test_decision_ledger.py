"""The classic ADR's ledger side and its resolution (operator, 2026-12-22).

The classic ADR rulings of 2026-11-08 (`docs/governance/harbor-classic-adr-change-order.md`):
a decision is made Current only by the operator's approval of an identified edition, and
retirement records its reason and replacement. Requirements model § 13.1: proposed, Current
or Retired. The resolver reads a classic ADR from its editions' files (CO-2).
"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override

from pydantic import ValidationError

from gzkit.core.domain.identifiers import AdrEdition
from gzkit.core.id_resolver import (
    IdentityContext,
    IdResolutionError,
    decision_index,
    resolve,
)
from gzkit.events import AdrEditionApprovedEvent, AdrRetiredEvent
from gzkit.kernel import ValidationErrors
from gzkit.ledger import Ledger
from gzkit.models.decision_ledger import (
    DecisionLedgerError,
    EditionApproval,
    Retirement,
    book_edition_approval,
    book_retirement,
    decision_state,
)

_ADR = "ADR-0001-ledger-first"
_NEXT = "ADR-0002-ledger-first-again"
_PATH = "docs/design/decisions/ADR-0001-001-ledger-first.md"


def _approval(words: str = "approve edition 001", decision: str = _ADR) -> EditionApproval:
    return EditionApproval(decision, "ADR-0001-001", _PATH, "abc1234", "0" * 64, "g0", words)


def _retirement(replaced_by: str | None = None, decision: str = _ADR) -> Retirement:
    return Retirement(decision, "Superseded by a later choice.", replaced_by, "g0", "retire it")


class TestDecisionState(unittest.TestCase):
    """A decision's state is read from its approval and retirement events alone."""

    @override
    def setUp(self) -> None:
        self._tmp = TemporaryDirectory()
        self.ledger = Ledger(Path(self._tmp.name) / ".gzkit/ledger.jsonl")

    @override
    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _approve(self, asked: EditionApproval) -> AdrEditionApprovedEvent:
        return book_edition_approval(self.ledger, lambda _r: asked, then=lambda _e: None)

    def _retire(self, asked: Retirement) -> AdrRetiredEvent:
        return book_retirement(self.ledger, lambda _r: asked, then=lambda _e: None)

    def test_a_decision_with_no_events_is_proposed(self) -> None:
        # given an empty ledger
        # when the decision's state is read
        reading = decision_state(self.ledger, _ADR)
        # then it is proposed, with no approval
        self.assertEqual(reading.state, "proposed")
        self.assertIsNone(reading.approval)

    def test_an_approved_edition_makes_the_decision_current(self) -> None:
        # given an approval of edition 001
        self._approve(_approval())
        # when the decision's state is read
        reading = decision_state(self.ledger, _ADR)
        # then it is Current, the approval naming that edition
        self.assertEqual(reading.state, "Current")
        assert reading.approval is not None
        self.assertEqual(reading.approval.edition, "ADR-0001-001")

    def test_an_approval_with_no_words_is_refused_and_writes_nothing(self) -> None:
        # given an approval carrying only whitespace for the operator's words
        # when it is booked
        with self.assertRaises(DecisionLedgerError):
            self._approve(_approval(words="  "))
        # then nothing is booked and the decision stays proposed
        self.assertEqual(self.ledger.query(event_type="adr_edition_approved"), [])
        self.assertEqual(decision_state(self.ledger, _ADR).state, "proposed")

    def test_the_file_write_runs_only_after_the_approval_is_booked(self) -> None:
        # given a file write that reads the ledger when it runs
        seen: list[int] = []

        def write(_event: AdrEditionApprovedEvent) -> None:
            seen.append(len(self.ledger.query(event_type="adr_edition_approved")))

        # when the approval is booked with that write
        book_edition_approval(self.ledger, lambda _r: _approval(), then=write)
        # then the write saw the approval already booked
        self.assertEqual(seen, [1])

    def test_a_retired_decision_is_retired_and_never_approved_again(self) -> None:
        # given an approved decision, then retired
        self._approve(_approval())
        self._retire(_retirement())
        # when another approval is booked
        with self.assertRaises(DecisionLedgerError):
            self._approve(_approval(words="approve again"))
        # then the decision reads Retired with its retirement
        reading = decision_state(self.ledger, _ADR)
        self.assertEqual(reading.state, "Retired")
        assert reading.retirement is not None
        self.assertEqual(reading.retirement.reason, "Superseded by a later choice.")

    def test_a_second_retirement_is_refused(self) -> None:
        # given a retired decision
        self._retire(_retirement())
        # when it is retired again
        # then the retirement is refused
        with self.assertRaises(DecisionLedgerError):
            self._retire(_retirement())
        self.assertEqual(len(self.ledger.query(event_type="adr_retired")), 1)

    def test_a_retired_decision_replaces_nothing(self) -> None:
        # given a retired decision ADR-0002
        self._retire(_retirement(decision=_NEXT))
        # when ADR-0001 is retired naming ADR-0002 as its replacement
        # then the retirement is refused
        with self.assertRaises(DecisionLedgerError):
            self._retire(_retirement(replaced_by=_NEXT))
        self.assertEqual(decision_state(self.ledger, _ADR).state, "proposed")


class TestDecisionEvents(unittest.TestCase):
    """The events refuse an edition of another decision and a decision replacing itself."""

    def test_an_approval_of_another_decisions_edition_is_refused(self) -> None:
        # given an approval naming ADR-0001 but edition ADR-0002-001
        fields = {
            "event": "adr_edition_approved",
            "id": _ADR,
            "edition": "ADR-0002-001",
            "path": _PATH,
            "commit": "abc1234",
            "body_sha256": "0" * 64,
            "attestor": "g0",
            "operator_text": "approve",
        }
        # when the event is built
        # then it is refused
        with self.assertRaises(ValidationError):
            AdrEditionApprovedEvent.model_validate(fields)

    def test_a_decision_never_replaces_itself(self) -> None:
        # given a retirement naming the decision as its own replacement
        fields = {
            "event": "adr_retired",
            "id": _ADR,
            "reason": "r",
            "replaced_by": _ADR,
            "attestor": "g0",
            "operator_text": "retire",
        }
        # when the event is built
        # then it is refused
        with self.assertRaises(ValidationError):
            AdrRetiredEvent.model_validate(fields)


class TestDecisionResolution(unittest.TestCase):
    """A classic ADR resolves by its full id or short form from its editions' files."""

    @override
    def setUp(self) -> None:
        self._tmp = TemporaryDirectory()
        root = Path(self._tmp.name)
        folder = root / "docs/design/decisions"
        folder.mkdir(parents=True)
        (folder / "ADR-0001-001-ledger-first.md").write_text("x", encoding="utf-8")
        (folder / "ADR-0001-002-ledger-first.md").write_text("x", encoding="utf-8")
        (folder / "notes.md").write_text("x", encoding="utf-8")
        self.context = IdentityContext(graph={}, decisions=decision_index(root, "docs/design"))

    @override
    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_the_short_form_and_the_full_id_resolve_to_the_decision(self) -> None:
        # given one decision with two editions on disk
        # when its short form and its full id are resolved
        short = resolve("ADR-0001", self.context)
        full = resolve(_ADR, self.context)
        # then both name the decision, an ADR
        self.assertEqual((short.canonical_id, full.canonical_id), (_ADR, _ADR))
        self.assertEqual(short.kind.value, "ADR")

    def test_a_decision_with_no_edition_on_disk_is_refused(self) -> None:
        # given no edition of ADR-0002 on disk
        # when ADR-0002 or ADR-0001 under another slug is resolved
        # then each is refused
        for name in ("ADR-0002", "ADR-0001-other-slug"):
            with self.subTest(name=name), self.assertRaises(IdResolutionError):
                resolve(name, self.context)

    def test_only_edition_files_are_indexed(self) -> None:
        # given an edition's file name and a stray file name
        # when each is parsed
        parsed = AdrEdition.parse_file_name("ADR-0001-002-ledger-first.md")
        stray = AdrEdition.parse_file_name("notes.md")
        # then the edition reads as edition 2 of ADR-0001, and the stray file is no edition
        assert not isinstance(parsed, ValidationErrors)
        edition, slug = parsed
        self.assertEqual((edition.text, slug), ("ADR-0001-002", "ledger-first"))
        self.assertIsInstance(stray, ValidationErrors)
        self.assertEqual(self.context.decisions, {"ADR-0001": _ADR})


if __name__ == "__main__":
    unittest.main()
