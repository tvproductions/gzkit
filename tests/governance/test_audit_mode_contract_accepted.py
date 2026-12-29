"""Tests for ``audit_mode_contract_accepted``.

Each row of RP-0012's § Mode Contract names the red point that accepts it, and its
Accepted cell reads ``accepted`` exactly when an accepted (I) review with no finding
signs that point on the ledger; a row naming none reads ``not yet``. The point sits on
the dock-trial order ``data/dock_trial_order.json`` names, none before. The
audit reads fixture trees here; the live page is read by the `gz check` step.
"""

import json
import secrets
import tempfile
import unittest
from pathlib import Path

from gzkit.commands import validate_cmd
from gzkit.commands.quality import _STEP_GUARD_META
from gzkit.enforcement import _run_single_claim, production_enforcement_registry
from gzkit.events import OrderTransitionedEvent
from gzkit.governance.trust_audits import audit_mode_contract_accepted
from gzkit.governance.trust_audits.mode_contract_accepted import (
    DOCK_TRIAL_PATH,
    PAGE,
    contract_rows,
)
from gzkit.ledger import Ledger, ledger_row
from gzkit.ledger_events import acceptance_recorded_event
from gzkit.mx import levels
from tests.mx.inspected import inspection_receipt

_DOCK = "RO-0001-dock"
_POINT = f"{_DOCK}/red/validator:x"
_NULL = object()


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


def _tree(root: Path, page: str | None, dock: object = _NULL) -> Path:
    """Write a tree that reads as gzkit's own, carrying *page* when it is given.

    Its ``data/dock_trial_order.json`` names *dock*: null by default, and absent when
    *dock* is None.

    Returns:
        The fixture tree's root.

    """
    (root / "src" / "gzkit").mkdir(parents=True)
    (root / "src" / "gzkit" / "__init__.py").write_text("", encoding="utf-8")
    if page is not None:
        (root / PAGE).parent.mkdir(parents=True)
        (root / PAGE).write_text(page, encoding="utf-8")
    if dock is not None:
        (root / DOCK_TRIAL_PATH).parent.mkdir(parents=True)
        order = None if dock is _NULL else dock
        record = {"_doc": "the dock-trial order", "order": order}
        (root / DOCK_TRIAL_PATH).write_text(json.dumps(record), encoding="utf-8")
    return root


def _open(root: Path, order: str) -> None:
    """Book *order*'s opening, as `gz wp order new` books it."""
    (root / ".gzkit").mkdir(exist_ok=True)
    opened = OrderTransitionedEvent.model_validate(
        {
            "event": "order_transitioned",
            "id": order,
            "order": order,
            "work_package": "RP-0001-dock-trial",
            "to_state": "opened",
            "evidence": "opened",
            "operator_text": "open it",
        }
    )
    Ledger(root / ".gzkit" / "ledger.jsonl").append(ledger_row(opened))


def _sign(
    root: Path,
    point: str,
    *,
    order: str | None = None,
    findings: tuple[dict[str, str], ...] = (),
) -> None:
    """Book an accepted inspection on *point*, as a QAI's import books it.

    The row sits on the point's own order unless *order* names another, and carries
    *findings*, none by default.
    """
    (root / ".gzkit").mkdir(exist_ok=True)
    ledger = Ledger(root / ".gzkit" / "ledger.jsonl")
    ledger.append(
        acceptance_recorded_event(
            order or point.split("/red/", 1)[0],
            "review",
            inspection_receipt(findings=findings),
            check_tier="inspection",
            dispatch_id=f"D-{secrets.token_hex(8)}",
            point=point,
        )
    )


def _messages(
    page: str | None,
    signed: tuple[str, ...] = (),
    dock: object = _NULL,
    opened: tuple[str, ...] = (),
) -> list[str]:
    """Run the audit over a fixture tree.

    Returns:
        Each finding's message.

    """
    with tempfile.TemporaryDirectory() as tmp:
        root = _tree(Path(tmp), page, dock)
        for order in opened:
            _open(root, order)
        for point in signed:
            _sign(root, point)
        return [error.message for error in audit_mode_contract_accepted(root)]


class ModeContractAcceptedTests(unittest.TestCase):
    """The Accepted cell is the one the row's red point derives."""

    def _messages(
        self,
        page: str | None,
        signed: tuple[str, ...] = (),
        dock: object = _NULL,
        opened: tuple[str, ...] = (),
    ) -> list[str]:
        return _messages(page, signed, dock, opened)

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
        self.assertIn("yet` otherwise and for a row naming `none`", messages[0])
        self.assertIn("uv run gz validate --mode-contract-accepted", messages[0])

    def test_an_unsigned_point_reads_not_yet(self) -> None:
        # given a row naming a red point no review signs
        accepted = _page(f"| C | `{_POINT}` | accepted |")
        not_yet = _page(f"| C | `{_POINT}` | not yet |")
        # when the audit reads each page, the dock-trial order opened
        refused = self._messages(accepted, dock=_DOCK, opened=(_DOCK,))
        admitted = self._messages(not_yet, dock=_DOCK, opened=(_DOCK,))
        # then only the accepted cell is refused
        self.assertEqual(len(refused), 1)
        self.assertEqual(admitted, [])

    def test_a_signed_point_reads_accepted(self) -> None:
        # given a row naming a red point an accepted inspection signs
        accepted = _page(f"| C | `{_POINT}` | accepted: on its pair |")
        not_yet = _page(f"| C | `{_POINT}` | not yet |")
        # when the audit reads each page against the signing ledger
        admitted = self._messages(accepted, signed=(_POINT,), dock=_DOCK, opened=(_DOCK,))
        refused = self._messages(not_yet, signed=(_POINT,), dock=_DOCK, opened=(_DOCK,))
        # then only the not yet cell is refused
        self.assertEqual(admitted, [])
        self.assertEqual(len(refused), 1)
        self.assertIn("derives `accepted`", refused[0])

    def test_a_point_outside_the_red_point_grammar_is_refused(self) -> None:
        # given rows naming a tag's point and a final point, the dock-trial order opened
        page = _page(
            "| C | `TAG-0001-t/hang` | not yet |", "| D | `RO-0001-dock/final` | not yet |"
        )
        # when the audit reads the page
        messages = self._messages(page, dock=_DOCK, opened=(_DOCK,))
        # then both rows are refused by the grammar, not by the dock-trial order
        self.assertEqual(len(messages), 2)
        self.assertTrue(all("nor a red point" in message for message in messages))

    def test_a_point_is_refused_while_no_dock_trial_order_is_named(self) -> None:
        # given a row naming a signed red point, and the dock-trial order still null
        page = _page(f"| C | `{_POINT}` | accepted |")
        # when the audit reads the page
        messages = self._messages(page, signed=(_POINT,), opened=(_DOCK,))
        # then the row is refused under the ruling, its recovery naming `none`
        self.assertEqual(len(messages), 1)
        self.assertIn(DOCK_TRIAL_PATH, messages[0])
        self.assertIn("and then a point on that order alone", messages[0])
        self.assertIn("Name `none`", messages[0])

    def test_a_point_on_another_order_is_refused(self) -> None:
        # given a signed point on one order while the dock-trial order is another
        page = _page(f"| C | `{_POINT}` | accepted |")
        # when the audit reads the page
        messages = self._messages(
            page, signed=(_POINT,), dock="RO-0002-trial", opened=(_DOCK, "RO-0002-trial")
        )
        # then the row is refused, the dock-trial order named
        self.assertEqual(len(messages), 1)
        self.assertIn("RO-0002-trial", messages[0])

    def test_a_dock_trial_order_the_ledger_has_not_opened_is_refused(self) -> None:
        # given the data naming an order never opened, and a row naming a point on it
        page = _page(f"| C | `{_POINT}` | not yet |")
        # when the audit reads the page
        messages = self._messages(page, dock=_DOCK)
        # then the entry is refused, and the point with it, since no order is opened
        self.assertEqual(len(messages), 2)
        self.assertTrue(all(DOCK_TRIAL_PATH in message for message in messages))

    def test_a_missing_or_malformed_dock_trial_record_is_a_finding(self) -> None:
        # given rows naming no point, with the record absent or holding a bad id
        page = _page("| C | none | not yet |")
        # when the audit reads each tree
        absent = self._messages(page, dock=None)
        malformed = self._messages(page, dock="O9")
        # then each record is refused once
        self.assertEqual(len(absent), 1)
        self.assertEqual(len(malformed), 1)
        self.assertIn(DOCK_TRIAL_PATH, malformed[0])

    def test_each_malformed_dock_trial_record_is_refused_by_its_shape(self) -> None:
        # given records that are not JSON, not an object, without `_doc`, with an extra
        # key, and an id outside the order grammar that the ledger has opened
        bodies = {
            "not json": ("{", "cannot be read"),
            "not an object": ("[]", "is not a JSON object"),
            "no _doc": ('{"order": null}', "is not an `_doc`"),
            "extra key": ('{"_doc": "d", "order": null, "x": 1}', "is not an `_doc`"),
            "bad id": ('{"_doc": "d", "order": "ORD-1-x"}', "is not an `_doc`"),
        }
        page = _page("| C | none | not yet |")
        for name, (body, wording) in bodies.items():
            with self.subTest(record=name), tempfile.TemporaryDirectory() as tmp:
                root = _tree(Path(tmp), page)
                (root / DOCK_TRIAL_PATH).write_text(body, encoding="utf-8")
                _open(root, "ORD-1-x")
                # when the audit reads the tree
                messages = [error.message for error in audit_mode_contract_accepted(root)]
                # then the record is refused by its shape, never by the ledger
                self.assertEqual(len(messages), 1)
                self.assertIn(wording, messages[0])

    def test_a_review_with_a_finding_signs_nothing(self) -> None:
        # given an accepted cell whose point carries an accepted review with a finding
        page = _page(f"| C | `{_POINT}` | accepted |")
        finding = {"id": "f-1", "kind": "counterexample", "description": "Red run passed."}
        with tempfile.TemporaryDirectory() as tmp:
            root = _tree(Path(tmp), page, _DOCK)
            _open(root, _DOCK)
            _sign(root, _POINT, findings=(finding,))
            # when the audit reads the page
            messages = [error.message for error in audit_mode_contract_accepted(root)]
        # then the cell is refused, the point unsigned
        self.assertEqual(len(messages), 1)
        self.assertIn("derives `not yet`", messages[0])

    def test_a_signature_on_another_order_signs_nothing(self) -> None:
        # given an accepted cell whose point is signed by a review booked on another order
        page = _page(f"| C | `{_POINT}` | accepted |")
        with tempfile.TemporaryDirectory() as tmp:
            root = _tree(Path(tmp), page, _DOCK)
            _open(root, _DOCK)
            _sign(root, _POINT, order="RO-0002-other")
            # when the audit reads the page
            messages = [error.message for error in audit_mode_contract_accepted(root)]
        # then the cell is refused, the point unsigned on its own order
        self.assertEqual(len(messages), 1)
        self.assertIn("derives `not yet`", messages[0])

    def test_a_missing_page_is_a_finding_on_gzkits_tree(self) -> None:
        # given gzkit's tree with no RP-0012 page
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


class TableReadingTests(unittest.TestCase):
    """The table is read as Markdown reads it, and a table it cannot read is refused."""

    def test_a_row_without_its_outer_pipes_is_read(self) -> None:
        # given hand-typed accepted rows written without a leading pipe, one without either
        page = _page("C | none | accepted |", "D | none | accepted")
        # when the audit reads the page
        messages = _messages(page)
        # then each row is read and refused
        self.assertEqual(len(messages), 2)
        self.assertIn("row 'C' reads `accepted`", messages[0])
        self.assertIn("row 'D' reads `accepted`", messages[1])

    def test_a_table_without_rows_is_refused(self) -> None:
        # given a table holding its header and delimiter row alone
        page = _page()
        # when the audit reads the page
        messages = _messages(page)
        # then the empty table is refused
        self.assertEqual(len(messages), 1)
        self.assertIn("no row", messages[0])

    def test_a_table_line_below_the_table_is_refused(self) -> None:
        # given a hand-typed accepted row set below the table after a blank line
        page = _page("| C | none | not yet |").replace(
            "\n\n## Rulings", "\n\n| D | none | accepted |\n\n## Rulings"
        )
        # when the audit reads the page
        messages = _messages(page)
        # then the stray line is refused, so no row hides from the table
        self.assertEqual(len(messages), 1)
        self.assertIn("outside the table", messages[0])

    def test_a_header_without_its_delimiter_row_is_refused(self) -> None:
        # given a header followed directly by a row
        page = _page("| C | none | accepted |").replace("|---|---|---|\n", "")
        # when the audit reads the page
        messages = _messages(page)
        # then the table is refused rather than its header read as a row
        self.assertEqual(len(messages), 1)
        self.assertIn("delimiter row", messages[0])

    def test_a_missing_section_is_refused(self) -> None:
        # given a page with no § Mode Contract
        page = "# RP-12\n\n## Rulings\n"
        # when the audit reads the page
        messages = _messages(page)
        # then the absence is refused, its recovery restoring the table
        self.assertEqual(len(messages), 1)
        self.assertIn("## Mode Contract", messages[0])
        self.assertNotIn("Write the cell the ledger derives", messages[0])
        self.assertIn("uv run gz validate --mode-contract-accepted", messages[0])

    def test_a_table_without_the_accepted_column_is_refused(self) -> None:
        # given a table with a Red point column and no Accepted column
        page = _page("| C | none |", header="| Control | Red point |")
        # when the audit reads the page
        messages = _messages(page)
        # then the table is refused
        self.assertEqual(len(messages), 1)
        self.assertIn("'Accepted'", messages[0])

    def test_a_short_row_is_refused(self) -> None:
        # given a row with fewer cells than its header
        page = _page("| C | none |")
        # when the audit reads the page
        messages = _messages(page)
        # then the row is refused
        self.assertEqual(len(messages), 1)
        self.assertIn("2 cells where the header has 3", messages[0])

    def test_a_delimiter_of_single_hyphens_is_read(self) -> None:
        # given a table whose delimiter cells hold one hyphen each, as GFM allows
        page = _page("| C | none | accepted |").replace("|---|---|---|", "|-|:-|-:|")
        # when the audit reads the page
        messages = _messages(page)
        # then the table is read and its hand-typed accepted refused
        self.assertEqual(len(messages), 1)
        self.assertIn("row 'C' reads `accepted`", messages[0])

    def test_a_delimiter_row_of_another_width_is_refused(self) -> None:
        # given a delimiter row with fewer cells than its header
        page = _page("| C | none | not yet |").replace("|---|---|---|", "|---|---|")
        # when the audit reads the page
        messages = _messages(page)
        # then the table is refused
        self.assertEqual(len(messages), 1)
        self.assertIn("delimiter row", messages[0])

    def test_a_column_named_twice_is_refused(self) -> None:
        # given a header naming the Accepted column twice
        header = "| Control | Red point | Accepted | Accepted |"
        page = _page("| C | none | not yet | accepted |", header=header)
        # when the audit reads the page
        messages = _messages(page)
        # then the table is refused rather than one column read silently
        self.assertEqual(len(messages), 1)
        self.assertIn("'Accepted' column more than once", messages[0])

    def test_a_second_mode_contract_section_is_refused(self) -> None:
        # given a page whose second § Mode Contract holds a hand-typed accepted
        first = _page("| C | none | not yet |")
        second = _page("| D | none | accepted |").replace("# RP-12\n\n", "")
        # when the audit reads the page
        messages = _messages(first + "\n" + second)
        # then the second section is refused, so no row hides in it
        self.assertEqual(len(messages), 1)
        self.assertIn("more than one", messages[0])

    def test_a_state_is_read_by_its_whole_word(self) -> None:
        # given cells that start with a state run on into another word
        page = _page(
            "| C | none | not yet_x |",
            "| D | none | not yet-ish |",
            "| E | none | accepted_x |",
            "| F | none | accepted-ish |",
        )
        # when the audit reads the page
        messages = _messages(page)
        # then each cell states neither and is refused
        self.assertEqual(len(messages), 4)
        self.assertTrue(all("starts with neither" in message for message in messages))

    def test_a_cell_stating_neither_state_is_refused(self) -> None:
        # given a row whose Accepted cell starts with neither state
        page = _page("| C | none | pending |")
        # when the audit reads the page
        messages = _messages(page)
        # then the row is refused
        self.assertEqual(len(messages), 1)

    def test_a_table_without_the_red_point_column_is_refused(self) -> None:
        # given a table with an Accepted column and no Red point column
        page = _page("| C | not yet |", header="| Control | Accepted |")
        # when the audit reads the page
        messages = _messages(page)
        # then the table is refused
        self.assertEqual(len(messages), 1)
        self.assertIn("'Red point'", messages[0])

    def test_the_live_page_names_a_red_point_column_on_every_row(self) -> None:
        # given the live RP-0012 page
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
        # then it is default-tier and pinned at CRITICAL, on out of service too
        self.assertEqual(entry.tier, "default")
        self.assertEqual(entry.level, levels.CRITICAL)

    def test_the_gz_check_step_is_pinned_at_critical(self) -> None:
        # given the levels `gz check` applies at the MX seam
        meta = _STEP_GUARD_META
        # when the scope's step is read
        guard, level = meta["Mode Contract accepted"]
        # then it is the scope's guard at CRITICAL, so an open hangar never demotes it
        self.assertEqual(guard, "mode-contract-accepted")
        self.assertEqual(level, levels.CRITICAL)

    def test_the_control_catches_its_fixture(self) -> None:
        # given the production enforcement registry
        records = {r.claim_id: r for r in production_enforcement_registry()}
        # when the scope's control runs
        outcome = _run_single_claim(records["mode-contract-accepted"]).outcome
        # then it catches every plant and no decoy
        self.assertEqual(outcome, "PASS")


if __name__ == "__main__":
    unittest.main()
