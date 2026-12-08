"""The record-id grammars have one home, the identifier module (RP-0002's second task).

The requirements model § 13.2 (`docs/governance/ieee/requirements-model.md`) rules every record
id `PREFIX-<n>-<slug>`, its number padded to four digits, its slug opening with a letter, and the
grammar one domain module (W17, W30, W34). The contract's identifier line clears only with no
grammar left in another home. These tests read the readers outside the module: the ledger's
event models, the tag, entry and discrepancy series, and the seam that held the legacy bodies.
"""

import ast
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gzkit import events
from gzkit.core import models as seam
from gzkit.core.domain import identifiers
from gzkit.ledger import Ledger
from gzkit.mx.series import next_series_id, next_series_ids

_SEAM_SOURCE = Path(seam.__file__)


class TestTheLedgersRecordIdsReadTheModule(unittest.TestCase):
    """The tag, entry and discrepancy ids on the ledger take § 13.2's form."""

    def test_each_series_admits_the_padded_form_and_refuses_the_two_digit_one(self) -> None:
        for prefix, pattern in (
            ("TAG", events.TAG_ID_PATTERN),
            ("ENT", events.ENTRY_ID_PATTERN),
            ("DSC", events.DISCREPANCY_ID_PATTERN),
        ):
            with self.subTest(prefix=prefix):
                self.assertIsNotNone(re.fullmatch(pattern, f"{prefix}-0001-stamp-hook"))
                self.assertIsNone(re.fullmatch(pattern, f"{prefix}-01-stamp-hook"))
                self.assertIsNone(re.fullmatch(pattern, f"{prefix}-0001-9lives"))

    def test_a_slug_opens_with_a_letter(self) -> None:
        self.assertIsNotNone(re.fullmatch(events.SLUG_PATTERN, "stamp-hook"))
        self.assertIsNone(re.fullmatch(events.SLUG_PATTERN, "9lives"))

    def test_the_dispatch_id_is_the_modules_nonce(self) -> None:
        self.assertIsNotNone(re.fullmatch(events.DISPATCH_ID_PATTERN, "D-0123456789abcdef"))
        self.assertIsNone(re.fullmatch(events.DISPATCH_ID_PATTERN, "D-0001-dispatch"))


class TestTheSeriesMintsThePaddedForm(unittest.TestCase):
    """A tag or an entry is minted at its kind's minimum width, past every number booked."""

    def test_the_first_id_is_number_one_padded_to_four_digits(self) -> None:
        with TemporaryDirectory() as tmp:
            ledger = Ledger(Path(tmp) / "ledger.jsonl")
            minted = next_series_id(ledger, "tag_issued", identifiers.TagRecordId, "hook")
        self.assertEqual(minted, "TAG-0001-hook")

    def test_rows_booked_together_number_on_in_the_padded_form(self) -> None:
        with TemporaryDirectory() as tmp:
            ledger = Ledger(Path(tmp) / "ledger.jsonl")
            minted = next_series_ids(
                ledger, "discrepancy_recorded", identifiers.DscRecordId, ("one", "two")
            )
        self.assertEqual(minted, ("DSC-0001-one", "DSC-0002-two"))


class TestTheSeamHoldsNoGrammarOfItsOwn(unittest.TestCase):
    """`core/models.py` re-exports the legacy bodies; it assigns none itself."""

    def test_no_grammar_body_or_pattern_is_assigned_in_the_seam(self) -> None:
        tree = ast.parse(_SEAM_SOURCE.read_text(encoding="utf-8"))
        assigned = {
            target.id
            for node in tree.body
            if isinstance(node, ast.Assign)
            for target in node.targets
            if isinstance(target, ast.Name)
        }
        grammars = {name for name in assigned if name.endswith(("_BODY", "_PATTERN"))}
        self.assertEqual(grammars, set())

    def test_the_seams_legacy_names_are_the_modules(self) -> None:
        for name in ("ADR_ID_BODY", "OBPI_SHORT_ID_BODY", "REQ_ID_BODY", "TASK_ID_BODY"):
            with self.subTest(name=name):
                self.assertIs(getattr(seam, name), getattr(identifiers, name))


if __name__ == "__main__":
    unittest.main()
