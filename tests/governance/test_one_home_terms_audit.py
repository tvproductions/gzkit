"""`gz validate --one-home-terms` refuses a units-of-work term defined outside its one home.

Read from the contract's § List of discrepancies, `RP-0002`'s line for the term half of the
one-home witness (W93; placed by W14 and § Rulings of 2026-12-07 item 2): *"Cleared when a
witness, red first, refuses a units-of-work term or identifier grammar defined anywhere but the
requirements model § 13."* The terms and kinds are read from § 13 itself, so the witness and its
canon cannot drift apart; a definition is one of three Markdown shapes (operator, 2026-12-08,
verbatim *"A"*), a row that links § 13 is a pointer, and today's sites sit in a shrink-only
baseline.
"""

import tempfile
import unittest
from pathlib import Path

from gzkit.governance.trust_audits.one_home_terms import (
    BASELINE_RELPATH,
    DATED_RECORD_FILES,
    MODEL_RELPATH,
    DefinitionSite,
    audit_one_home_terms,
    check_term_baseline,
    definition_sites,
    read_home_vocabulary,
)

_ROOT = Path(__file__).resolve().parents[2]


def _vocabulary() -> tuple[frozenset[str], tuple[str, ...]]:
    vocabulary = read_home_vocabulary((_ROOT / MODEL_RELPATH).read_text(encoding="utf-8"))
    assert vocabulary is not None
    return vocabulary


def _sites(text: str) -> list[DefinitionSite]:
    terms, kinds = _vocabulary()
    return definition_sites(text, "docs/x.md", terms, kinds)


class TestTheVocabularyIsReadFromSection13(unittest.TestCase):
    """§ 13.1's level table, § 13.5's retired unit terms and § 13.2's kinds are the vocabulary."""

    def test_the_levels_and_their_records_are_terms(self) -> None:
        # given the live requirements model
        terms, _kinds = _vocabulary()
        # then every level and every record of § 13.1's table is a term
        for term in ("epic", "story", "order", "action", "work package", "repair order", "task"):
            self.assertIn(term, terms)
        self.assertIn("return to service package", terms)

    def test_a_retired_unit_term_is_a_term_and_a_retired_word_is_not(self) -> None:
        # given the live requirements model
        terms, _kinds = _vocabulary()
        # then a retired name for a unit of work is a term
        self.assertIn("tranche", terms)
        self.assertIn("task card", terms)
        # and a retired word whose successor is no unit of work is not
        self.assertNotIn("punch list", terms)

    def test_the_kinds_are_section_13_2s(self) -> None:
        # given the live requirements model
        _terms, kinds = _vocabulary()
        # then the kinds are § 13.2's table, in order
        self.assertEqual(kinds[:5], ("OUT", "REQ", "FIX", "TASK", "WP"))
        self.assertIn("RTS", kinds)


class TestTheThreeShapesAreDefinitions(unittest.TestCase):
    """A table row, a bold lead and a glossary heading each define the term they open with."""

    def test_a_table_row_opening_with_a_term_is_a_definition(self) -> None:
        sites = _sites("| Term | Meaning |\n|---|---|\n| Work package | a bundle of tasks |\n")
        self.assertEqual([(s.term, s.line) for s in sites], [("work package", 3)])

    def test_a_term_linked_elsewhere_is_still_a_definition(self) -> None:
        self.assertEqual([s.term for s in _sites("| [Task](glossary.md) | a step |\n")], ["task"])
        self.assertEqual([s.term for s in _sites("- **[Task](glossary.md)**: a step\n")], ["task"])

    def test_a_header_row_is_not_a_definition(self) -> None:
        sites = _sites("| Task | Owner |\n|---|---|\n| lint | crew |\n")
        self.assertEqual(sites, [])

    def test_a_bold_lead_is_a_definition(self) -> None:
        for line in (
            "- **Repair order**: the repair's order.",
            "**Tranche** — a slice of work.",
            "**Order.** How command reaches the work.",
            "1. **Tasks** are the leaf items.",
        ):
            with self.subTest(line=line):
                self.assertEqual(len(_sites(line + "\n")), 1)

    def test_a_glossary_heading_followed_by_prose_is_a_definition(self) -> None:
        sites = _sites("### Task (OBPI)\n\nA leaf work item within an OBPI.\n")
        self.assertEqual([s.term for s in sites], ["task"])

    def test_a_heading_over_a_list_or_naming_more_is_not(self) -> None:
        self.assertEqual(_sites("## Task\n\n- one\n- two\n"), [])
        self.assertEqual(_sites("## Task Commands\n\nRun them.\n"), [])

    def test_a_term_used_in_a_sentence_is_not_a_definition(self) -> None:
        self.assertEqual(_sites("A work package holds work orders.\n"), [])

    def test_a_definition_inside_a_code_fence_is_not_read(self) -> None:
        self.assertEqual(_sites("```\n| Work package | a bundle |\n```\n"), [])


class TestIdentifierGrammars(unittest.TestCase):
    """A definition whose subject is a § 13.2 kind's grammar is refused; a record's id is not."""

    def test_a_grammar_form_is_a_definition(self) -> None:
        for cell in ("`RP-nnnn-<slug>`", "`TASK-<n>`", "`WO-`"):
            with self.subTest(cell=cell):
                sites = _sites(f"| {cell} | the form |\n")
                self.assertEqual([s.term for s in sites], [cell.strip("`")])

    def test_a_record_id_is_not_a_grammar(self) -> None:
        self.assertEqual(_sites("| `RO-9` | the astral package |\n"), [])


class TestAPointerToTheHomePasses(unittest.TestCase):
    """A definition that links § 13 points at the home rather than defining the term."""

    def test_a_row_linking_section_13_passes(self) -> None:
        link = "[§ 13.1](ieee/requirements-model.md#131-the-levels-and-their-records)"
        self.assertEqual(_sites(f"| Work package | see {link} |\n"), [])

    def test_a_heading_whose_paragraph_links_section_13_passes(self) -> None:
        text = "### Task\n\nDefined in [§ 13](ieee/requirements-model.md#13-the-taxonomy).\n"
        self.assertEqual(_sites(text), [])


class TestTheBaselineOnlyShrinks(unittest.TestCase):
    """A site the baseline does not hold fails, and so does a dead or doubled row."""

    _SITE = DefinitionSite(file="docs/x.md", line=3, term="work package", text="| Work package |")

    def test_an_unheld_site_fails(self) -> None:
        errors = check_term_baseline([self._SITE], [])
        self.assertEqual([e.artifact for e in errors], ["docs/x.md::work package"])

    def test_a_held_site_passes(self) -> None:
        rows = [{"file": "docs/x.md", "term": "work package", "sites": 1}]
        self.assertEqual(check_term_baseline([self._SITE], rows), [])

    def test_a_dead_row_fails(self) -> None:
        rows = [{"file": "docs/x.md", "term": "work package", "sites": 2}]
        errors = check_term_baseline([self._SITE], rows)
        self.assertEqual(len(errors), 1)
        self.assertIn("Lower its sites to 1", errors[0].message)

    def test_a_doubled_row_fails(self) -> None:
        row = {"file": "docs/x.md", "term": "work package", "sites": 1}
        self.assertEqual(len(check_term_baseline([self._SITE], [row, row])), 1)


class TestTheFilesItReads(unittest.TestCase):
    """The home, the record stores and dated records are not read; live text is."""

    def _project(self, tmp: str, files: dict[str, str]) -> Path:
        root = Path(tmp)
        (root / MODEL_RELPATH).parent.mkdir(parents=True)
        model = (_ROOT / MODEL_RELPATH).read_text(encoding="utf-8")
        (root / MODEL_RELPATH).write_text(model, encoding="utf-8")
        (root / BASELINE_RELPATH).parent.mkdir(parents=True, exist_ok=True)
        (root / BASELINE_RELPATH).write_text('{"_doc": "t", "sites": []}\n', encoding="utf-8")
        for rel, text in files.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        return root

    def test_a_live_page_defining_a_term_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._project(tmp, {"docs/user/glossary.md": "| Task | a step |\n"})
            errors = audit_one_home_terms(root)
        self.assertEqual([e.artifact for e in errors], ["docs/user/glossary.md::task"])

    def test_the_home_and_dated_records_are_not_read(self) -> None:
        files = {
            "docs/rnd/run.md": "| Task | a step |\n",
            "docs/governance/notes-2026-12-01.md": "| Task | a step |\n",
            "docs/governance/harbor-ro9-x.md": "| Task | a step |\n",
            "docs/governance/drydock-taxonomy.md": "| Task | a step |\n",
            "docs/design/ARCHITECTURE-PLANNING-MEMO.md": "| TASK | a step |\n",
            "docs/governance/ieee/OPEN-QUESTIONS.md": "| Work package | `OBPI-0.35.0-14` |\n",
            "docs/governance/ieee/design-candidates.md": "| Work package | `OBPI-0.35.0-14` |\n",
        }
        with tempfile.TemporaryDirectory() as tmp:
            errors = audit_one_home_terms(self._project(tmp, files))
        self.assertEqual(errors, [])

    def test_a_definition_in_the_model_outside_section_13_fails(self) -> None:
        model = (_ROOT / MODEL_RELPATH).read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            root = self._project(tmp, {MODEL_RELPATH: model + "\n## Notes\n\n| Task | a step |\n"})
            errors = audit_one_home_terms(root)
        self.assertEqual([e.artifact for e in errors], [f"{MODEL_RELPATH}::task"])

    def test_the_model_points_at_section_13_within_itself(self) -> None:
        model = (_ROOT / MODEL_RELPATH).read_text(encoding="utf-8")
        row = "| Task | a step, [§ 13](#13-the-taxonomy-the-one-home-w14) |\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = self._project(tmp, {MODEL_RELPATH: model + "\n## Notes\n\n" + row})
            errors = audit_one_home_terms(root)
        self.assertEqual(errors, [])

    def test_section_13_and_section_12s_level_table_are_the_home(self) -> None:
        model = (_ROOT / MODEL_RELPATH).read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            errors = audit_one_home_terms(self._project(tmp, {MODEL_RELPATH: model}))
        self.assertEqual(errors, [])

    def test_every_dated_record_it_skips_is_on_disk(self) -> None:
        missing = [rel for rel in DATED_RECORD_FILES if not (_ROOT / rel).is_file()]
        self.assertEqual(missing, [], "a skipped dated record that no longer exists hides nothing")

    def test_a_model_without_section_13_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._project(tmp, {})
            (root / MODEL_RELPATH).write_text("# Requirements model\n", encoding="utf-8")
            errors = audit_one_home_terms(root)
        self.assertEqual([e.artifact for e in errors], [MODEL_RELPATH])


class TestTheRepositoryIsHeld(unittest.TestCase):
    """Today's definition sites outside the home are exactly the baseline's."""

    def test_the_repository_passes(self) -> None:
        self.assertEqual(audit_one_home_terms(_ROOT), [])


if __name__ == "__main__":
    unittest.main()
