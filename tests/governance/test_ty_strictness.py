"""Tests for ``audit_ty_strictness`` (GHI #1332).

Every rule ty ships off is on in ``[tool.ty.rules]`` or tracked in the inventory, every
strictness option is at its strict value or tracked, and an item already on is no longer
tracked. The audit reads fixture trees here, with the shipped-off rules injected; the live
tree is read by `gz check`'s Astral discipline step.
"""

import json
import tempfile
import unittest
from pathlib import Path

from gzkit.governance.trust_audits.ty_strictness import (
    INVENTORY_RELPATH,
    audit_ty_strictness,
    shipped_off_rules,
)

_OFF = frozenset({"unsound-return", "missing-type-argument"})


def _inventory(
    rules: dict[str, int] | None = None,
    options: dict[str, dict[str, object]] | None = None,
    loosening: dict[str, str] | None = None,
) -> dict[str, object]:
    return {
        "_doc": "fixture",
        "rules": {"unsound-return": 1332, "missing-type-argument": 1332}
        if rules is None
        else rules,
        "options": {"strict-equality-semantics": {"strict": True, "issue": 1332}}
        if options is None
        else options,
        "loosening_options": {"replace-imports-with-any": "loosens"}
        if loosening is None
        else loosening,
    }


def _tree(
    root: Path,
    pyproject: str = "",
    inventory: dict[str, object] | None = None,
    *,
    gzkit: bool = True,
) -> Path:
    if gzkit:
        (root / "src" / "gzkit").mkdir(parents=True)
        (root / "src" / "gzkit" / "__init__.py").write_text("", encoding="utf-8")
    (root / "pyproject.toml").write_text(pyproject, encoding="utf-8")
    if inventory is not None:
        (root / "data").mkdir()
        (root / INVENTORY_RELPATH).write_text(json.dumps(inventory), encoding="utf-8")
    return root


class TyStrictnessTests(unittest.TestCase):
    """Each piece of ty's switched-off strictness is on or tracked."""

    def _messages(
        self, pyproject: str = "", inventory: dict[str, object] | None = None, *, gzkit: bool = True
    ) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            root = _tree(Path(tmp), pyproject, inventory, gzkit=gzkit)
            return [e.message for e in audit_ty_strictness(root, off_rules=lambda: _OFF)]

    def test_everything_off_tracked_is_clean(self) -> None:
        # given an inventory tracking every rule and option ty ships off
        inventory = _inventory()
        # when the audit reads the tree
        messages = self._messages(inventory=inventory)
        # then nothing is refused
        self.assertEqual(messages, [])

    def test_an_untracked_off_rule_is_refused_with_its_recovery(self) -> None:
        # given an inventory that drops a rule ty ships off
        inventory = _inventory(rules={"unsound-return": 1332})
        # when the audit reads the tree
        messages = self._messages(inventory=inventory)
        # then that rule is refused, naming the ruling and the recovery command
        self.assertEqual(len(messages), 1)
        self.assertIn("ty-rule-off-untracked", messages[0])
        self.assertIn("`missing-type-argument`", messages[0])
        self.assertIn("GHI #1332", messages[0])
        self.assertIn("uv run gz validate --astral-discipline", messages[0])

    def test_a_rule_turned_on_needs_no_tracking_and_may_not_keep_it(self) -> None:
        # given unsound-return on at error
        pyproject = '[tool.ty.rules]\nunsound-return = "error"\n'
        # when the audit reads it untracked, then still tracked
        untracked = self._messages(pyproject, _inventory(rules={"missing-type-argument": 1332}))
        tracked = self._messages(pyproject, _inventory())
        # then only the stale tracking is refused
        self.assertEqual(untracked, [])
        self.assertEqual(len(tracked), 1)
        self.assertIn("ty-strictness-adopted-but-tracked", tracked[0])

    def test_a_tracked_rule_ty_does_not_ship_off_is_refused(self) -> None:
        # given an inventory naming a rule ty does not ship off
        rules = {"unsound-return": 1332, "missing-type-argument": 1332, "no-such-rule": 1332}
        inventory = _inventory(rules=rules)
        # when the audit reads the tree
        messages = self._messages(inventory=inventory)
        # then the entry is refused as unknown
        self.assertEqual(len(messages), 1)
        self.assertIn("ty-strictness-unknown", messages[0])

    def test_a_strictness_option_off_needs_an_issue(self) -> None:
        # given a strictness option off with no issue
        inventory = _inventory(options={"strict-equality-semantics": {"strict": True}})
        # when the audit reads the tree
        messages = self._messages(inventory=inventory)
        # then the option is refused
        self.assertEqual(len(messages), 1)
        self.assertIn("ty-option-off-untracked", messages[0])

    def test_an_option_set_strict_may_not_keep_its_issue(self) -> None:
        # given the option at its strict value
        pyproject = "[tool.ty.analysis]\nstrict-equality-semantics = true\n"
        # when the audit reads it with and without the issue
        tracked = self._messages(pyproject, _inventory())
        untracked = self._messages(
            pyproject, _inventory(options={"strict-equality-semantics": {"strict": True}})
        )
        # then only the stale issue is refused
        self.assertEqual(len(tracked), 1)
        self.assertIn("ty-strictness-adopted-but-tracked", tracked[0])
        self.assertEqual(untracked, [])

    def test_an_unclassified_option_in_use_is_refused(self) -> None:
        # given pyproject setting an option the inventory does not classify
        pyproject = '[tool.ty.analysis]\nallowed-unresolved-imports = ["x"]\n'
        # when the audit reads the tree
        messages = self._messages(pyproject, _inventory())
        # then the option is refused as unknown
        self.assertEqual(len(messages), 1)
        self.assertIn("ty-strictness-unknown", messages[0])

    def test_gzkits_tree_without_the_inventory_is_refused(self) -> None:
        # given gzkit's tree with no inventory
        inventory = None
        # when the audit reads it
        messages = self._messages(inventory=inventory)
        # then the missing inventory is refused
        self.assertEqual(len(messages), 1)
        self.assertIn("ty-strictness-inventory", messages[0])

    def test_a_malformed_inventory_is_refused(self) -> None:
        # given an inventory missing its options
        inventory: dict[str, object] = {"_doc": "x", "rules": {}, "loosening_options": {}}
        # when the audit reads it
        messages = self._messages(inventory=inventory)
        # then the inventory is refused
        self.assertEqual(len(messages), 1)
        self.assertIn("does not parse", messages[0])

    def test_a_project_without_the_inventory_is_not_read(self) -> None:
        # given a project that is not gzkit and carries no inventory
        inventory = None
        # when the audit reads it
        messages = self._messages(inventory=inventory, gzkit=False)
        # then nothing is refused
        self.assertEqual(messages, [])

    def test_the_installed_ty_ships_rules_off(self) -> None:
        # given the locked ty
        # when its rule table is read
        off = shipped_off_rules()
        # then a rule ty ships off is listed and one it ships on is not
        self.assertIn("unsound-return", off)
        self.assertNotIn("invalid-assignment", off)


if __name__ == "__main__":
    unittest.main()
