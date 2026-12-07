"""`gz validate --identifier-kinds` holds the requirements model § 13.2's table to the module.

Read from `docs/governance/harbor-ro2-identity-seam.md` § The identifier module's design and the
operator's ruling of 2026-12-07 (*"A"*, a `gz validate` scope): the canon and the code are one rule
in two places, so a drift on either side fails, and a missing table fails rather than passing.
"""

import tempfile
import unittest
from pathlib import Path

from gzkit.core.domain.identifiers import kind_table
from gzkit.governance.trust_audits.identifier_kinds import (
    MODEL_RELPATH,
    audit_identifier_kinds,
    check_kind_rows,
    read_model_kind_rows,
)

_ROOT = Path(__file__).resolve().parents[2]


def _live_rows() -> list[tuple[str, tuple[str, ...], tuple[int, ...]]]:
    rows = read_model_kind_rows((_ROOT / MODEL_RELPATH).read_text(encoding="utf-8"))
    assert rows is not None
    return rows


class TestTheLiveTablesAgree(unittest.TestCase):
    """The repository's § 13.2 and the module agree today."""

    def test_the_repository_passes(self) -> None:
        # given this repository's requirements model and identifier module
        # when the scope runs
        errors = audit_identifier_kinds(_ROOT)
        # then nothing disagrees
        self.assertEqual(errors, [])


class TestDriftFails(unittest.TestCase):
    """A change on either side alone is refused."""

    def test_a_kind_missing_from_the_model_fails(self) -> None:
        # given § 13.2 with the FIX row dropped
        model = [row for row in _live_rows() if row[0] != "FIX"]
        # when it is held to the classes
        errors = check_kind_rows(model, kind_table())
        # then the kinds disagree
        self.assertEqual(len(errors), 1)

    def test_a_changed_width_fails(self) -> None:
        # given § 13.2 stating TASK at four digits instead of six
        model = [(k, f, (4,) if k == "TASK" else w) for k, f, w in _live_rows()]
        # when it is held to the classes
        errors = check_kind_rows(model, kind_table())
        # then exactly TASK's width disagrees
        self.assertEqual([e.artifact for e in errors], [f"{MODEL_RELPATH}::TASK"])

    def test_a_changed_form_fails(self) -> None:
        # given § 13.2 writing the dispatch id as a sequential form
        model = [(k, ("D-nnnn-<slug>",) if k == "D" else f, w) for k, f, w in _live_rows()]
        # when it is held to the classes
        errors = check_kind_rows(model, kind_table())
        # then exactly D's form disagrees
        self.assertEqual([e.artifact for e in errors], [f"{MODEL_RELPATH}::D"])

    def test_a_model_without_the_table_fails(self) -> None:
        # given a project whose requirements model has no § 13.2 table
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / MODEL_RELPATH
            path.parent.mkdir(parents=True)
            path.write_text("# Requirements model\n\n#### 13.2 Identifiers\n\nNo table.\n", "utf-8")
            # when the scope runs
            errors = audit_identifier_kinds(Path(tmp))
        # then it fails rather than holding the module to nothing
        self.assertEqual(len(errors), 1)


if __name__ == "__main__":
    unittest.main()
