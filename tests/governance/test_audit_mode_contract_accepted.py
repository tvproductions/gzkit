"""Tests for ``audit_mode_contract_accepted`` (RP-12 ruling 275).

Each row of RP-12's § Mode Contract names the red point that accepts it, and its
Accepted cell reads ``accepted`` exactly when an accepted (I) review with no finding
signs that point on the ledger; a row naming none reads ``not yet``. The audit reads
fixture trees here; the live page is read by the `gz check` step.
"""

import secrets
import tempfile
import unittest
from pathlib import Path

from gzkit.commands import validate_cmd
from gzkit.enforcement import _run_single_claim, production_enforcement_registry
from gzkit.governance.trust_audits import audit_mode_contract_accepted
from gzkit.governance.trust_audits.mode_contract_accepted import PAGE, contract_rows
from gzkit.ledger import Ledger
from gzkit.ledger_events import acceptance_recorded_event
from gzkit.mx import levels
from tests.mx.inspected import inspection_receipt

_POINT = "ORD-01-dock/red/validator:x"


def _page(*rows: str, header: str = "| Control | Red point | Accepted |") -> str:
    """Build a page whose § Mode Contract holds *rows* under *header*."""
    width = header.count("|") - 1
    return "\n".join(
        (
            "# RP-12",
            "",
            "## Mode Contract",
            "",
            header,
            "|" + "---|" * width,
            *rows,
            "",
            "## Rulings",
            "",
        )
    )


def _tree(root: Path, page: str | None) -> Path:
    """Write a tree that reads as gzkit's own, carrying *page* when it is given."""
    (root / "src" / "gzkit").mkdir(parents=True)
    (root / "src" / "gzkit" / "__init__.py").write_text("", encoding="utf-8")
    if page is not None:
        (root / PAGE).parent.mkdir(parents=True)
        (root / PAGE).write_text(page, encoding="utf-8")
    return root


def _sign(root: Path, point: str) -> None:
    """Book an accepted inspection with no finding on *point*, as a QAI's import books it."""
    (root / ".gzkit").mkdir(exist_ok=True)
    ledger = Ledger(root / ".gzkit" / "ledger.jsonl")
    ledger.append(
        acceptance_recorded_event(
            point.split("/red/", 1)[0],
            "review",
            inspection_receipt(),
            check_tier="inspection",
            dispatch_id=f"D-{secrets.token_hex(8)}",
            point=point,
        )
    )


class ModeContractAcceptedTests(unittest.TestCase):
    """The Accepted cell is the one the row's red point derives (ruling 275)."""

    def _messages(self, page: str | None, signed: tuple[str, ...] = ()) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            root = _tree(Path(tmp), page)
            for point in signed:
                _sign(root, point)
            return [error.message for error in audit_mode_contract_accepted(root)]

    def test_a_row_naming_no_point_reads_not_yet(self) -> None:
        # given a row naming no point that reads not yet
        page = _page("| C | none | not yet: on its pair |")
        # when the audit reads the page
        messages = self._messages(page)
        # then nothing is refused
        self.assertEqual(messages, [])

    def test_a_hand_typed_accepted_is_refused(self) -> None:
        # given a row naming no point that reads accepted
        page = _page("| C | none | accepted |")
        # when the audit reads the page
        messages = self._messages(page)
        # then the row is refused with the ruling and its recovery command
        self.assertEqual(len(messages), 1)
        self.assertIn("row 'C' reads `accepted`", messages[0])
        self.assertIn("ruling 275", messages[0])
        self.assertIn("uv run gz validate --mode-contract-accepted", messages[0])

    def test_an_unsigned_point_reads_not_yet(self) -> None:
        # given a row naming a red point no review signs
        accepted = _page(f"| C | `{_POINT}` | accepted |")
        not_yet = _page(f"| C | `{_POINT}` | not yet |")
        # when the audit reads each page
        refused, admitted = self._messages(accepted), self._messages(not_yet)
        # then only the accepted cell is refused
        self.assertEqual(len(refused), 1)
        self.assertEqual(admitted, [])

    def test_a_signed_point_reads_accepted(self) -> None:
        # given a row naming a red point an accepted inspection signs
        accepted = _page(f"| C | `{_POINT}` | accepted: on its pair |")
        not_yet = _page(f"| C | `{_POINT}` | not yet |")
        # when the audit reads each page against the signing ledger
        admitted = self._messages(accepted, signed=(_POINT,))
        refused = self._messages(not_yet, signed=(_POINT,))
        # then only the not yet cell is refused
        self.assertEqual(admitted, [])
        self.assertEqual(len(refused), 1)
        self.assertIn("derives `accepted`", refused[0])

    def test_a_point_outside_the_red_point_grammar_is_refused(self) -> None:
        # given rows naming a tag's point and a final point
        page = _page("| C | `TAG-01-t/hang` | not yet |", "| D | `ORD-01-dock/final` | not yet |")
        # when the audit reads the page
        messages = self._messages(page)
        # then both rows are refused
        self.assertEqual(len(messages), 2)

    def test_a_cell_stating_neither_state_is_refused(self) -> None:
        # given a row whose Accepted cell starts with neither state
        page = _page("| C | none | pending |")
        # when the audit reads the page
        messages = self._messages(page)
        # then the row is refused
        self.assertEqual(len(messages), 1)

    def test_a_table_without_the_red_point_column_is_refused(self) -> None:
        # given a table with an Accepted column and no Red point column
        page = _page("| C | not yet |", header="| Control | Accepted |")
        # when the audit reads the page
        messages = self._messages(page)
        # then the table is refused
        self.assertEqual(len(messages), 1)
        self.assertIn("'Red point'", messages[0])

    def test_a_missing_page_is_a_finding_on_gzkits_tree(self) -> None:
        # given gzkit's tree with no RP-12 page
        page = None
        # when the audit runs
        messages = self._messages(page)
        # then the absence is refused
        self.assertEqual(len(messages), 1)

    def test_an_adopter_project_is_not_read(self) -> None:
        # given a tree that is not gzkit's, carrying a hand-typed accepted
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / PAGE).parent.mkdir(parents=True)
            (root / PAGE).write_text(_page("| C | none | accepted |"), encoding="utf-8")
            # when the audit runs
            errors = audit_mode_contract_accepted(root)
        # then nothing is read
        self.assertEqual(errors, [])

    def test_the_live_page_names_a_red_point_column_on_every_row(self) -> None:
        # given the live RP-12 page
        text = (Path(__file__).resolve().parents[2] / PAGE).read_text(encoding="utf-8")
        # when its table is read
        rows, problems = contract_rows(text)
        # then every row was read
        self.assertEqual(problems, [])
        self.assertTrue(rows)


class DispatchAndControlTests(unittest.TestCase):
    """The scope runs in the default tier, pinned, and its control catches its fixture."""

    def test_scope_runs_in_the_default_tier_and_is_never_demoted(self) -> None:
        # given the validate registry
        entries = {e.stem: e for e in validate_cmd.VALIDATOR_REGISTRY}
        # when the scope's entry is read
        entry = entries["mode_contract_accepted"]
        # then it is default-tier and pinned at CRITICAL, on out of service too (ruling 28)
        self.assertEqual(entry.tier, "default")
        self.assertEqual(entry.level, levels.CRITICAL)

    def test_the_control_catches_its_fixture(self) -> None:
        # given the production enforcement registry
        records = {r.claim_id: r for r in production_enforcement_registry()}
        # when the scope's control runs
        outcome = _run_single_claim(records["mode-contract-accepted"]).outcome
        # then it catches every plant and no decoy
        self.assertEqual(outcome, "PASS")


if __name__ == "__main__":
    unittest.main()
