"""``gz catalog capability``: step 1's capability verb (RP-11 rulings 1, 6 and 7).

`docs/governance/harbor-ro11-intake.md` ruling 7: a capability is written by `gz catalog
capability` on the operator's word, taking a name and a scope, so a mistyped code at
admission cannot create one. Its code is the family's code and next number (requirements
model § 13.2), counting a retired capability, whose code is never reused (the contract's
§ Rulings of 2026-12-17). A family the legend does not hold exits 1; a record the catalog's
rules refuse exits 3; each writes nothing.
"""

import json
import unittest
from pathlib import Path
from typing import Any, override

from gzkit.cli import main
from gzkit.governance.trust_audits.catalog import audit_catalog
from tests.commands.common import CliRunner, _quick_init

_CAPABILITIES = Path("data") / "catalog" / "capabilities.json"


def _capability(code: str, *, retired: bool = False) -> dict[str, object]:
    return {"code": code, "family": code[:3], "name": f"capability {code}", "scope": "One."} | {
        "retired": retired
    }


def _seed(capabilities: list[dict[str, object]]) -> None:
    catalog = Path("data") / "catalog"
    catalog.mkdir(parents=True, exist_ok=True)
    families = [
        {"code": "SES", "band": "product", "name": "Session", "scope": "One."},
        {"code": "GAT", "band": "common", "name": "Gates", "scope": "One."},
    ]
    for kind, entries in (
        ("families", families),
        ("capabilities", capabilities),
        ("outcomes", []),
        ("reqs", []),
        ("externals", []),
        ("work_packages", []),
        ("orders", []),
        ("return_to_service", []),
    ):
        text = json.dumps({"_doc": f"Fixture {kind}.", kind: entries})
        (catalog / f"{kind}.json").write_text(text, encoding="utf-8")


def _stored() -> dict[str, Any]:
    return json.loads(_CAPABILITIES.read_text(encoding="utf-8"))


class CapabilityTests(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.runner = CliRunner()
        self.enterContext(self.runner.isolated_filesystem())
        _quick_init()

    def gz(self, *args: str, code: int = 0) -> str:
        result = self.runner.invoke(main, ["catalog", "capability", *args])
        self.assertEqual(result.exit_code, code, result.output)
        return result.output

    def test_a_familys_first_capability_takes_number_one(self) -> None:
        # given a family holding no capability
        _seed([])
        # when a capability is written in it
        output = self.gz("--family", "SES", "--name", "session resume", "--scope", "Resume it.")
        # then the store holds it as SES1, unretired, its header kept, and the catalog passes
        stored = _stored()
        self.assertEqual(
            stored["capabilities"],
            [
                {
                    "code": "SES1",
                    "family": "SES",
                    "name": "session resume",
                    "scope": "Resume it.",
                    "retired": False,
                }
            ],
        )
        self.assertEqual(stored["_doc"], "Fixture capabilities.")
        self.assertEqual(audit_catalog(Path.cwd()), [])
        # output-contract: the confirmation names the minted code
        self.assertIn("SES1", output)

    def test_the_next_code_counts_a_retired_capability(self) -> None:
        # given SES holding SES1 and a retired SES3, its highest, SES2 never written, and GAT
        # holding GAT5, a higher number in another family
        _seed([_capability("SES1"), _capability("SES3", retired=True), _capability("GAT5")])
        # when a capability is written in SES, asking for JSON
        output = self.gz("--family", "SES", "--name", "n", "--scope", "s.", "--json")
        # then it takes SES4: one past SES's own highest, never the retired SES3 again, never
        # counted from SES's number of records, never read from GAT; JSON carries the record
        codes = [held["code"] for held in _stored()["capabilities"]]
        self.assertEqual(codes, ["SES1", "SES3", "GAT5", "SES4"])
        self.assertEqual(json.loads(output)["code"], "SES4")

    def test_a_family_the_legend_does_not_hold_exits_1_and_writes_nothing(self) -> None:
        # given the legend holding SES and GAT
        _seed([])
        before = _CAPABILITIES.read_text(encoding="utf-8")
        # when a capability names family XYZ, or a lowercase spelling of SES
        for family in ("XYZ", "ses"):
            with self.subTest(family=family):
                self.gz("--family", family, "--name", "n", "--scope", "s.", code=1)
                # then nothing is written
                self.assertEqual(_CAPABILITIES.read_text(encoding="utf-8"), before)

    def test_an_empty_name_or_scope_exits_3_and_writes_nothing(self) -> None:
        # given a family holding no capability
        _seed([])
        before = _CAPABILITIES.read_text(encoding="utf-8")
        for name, scope in (("", "s."), ("n", ""), ("   ", "s."), ("n", " \t ")):
            with self.subTest(name=name, scope=scope):
                # when the name or the scope is empty, or blank
                output = self.gz("--family", "SES", "--name", name, "--scope", scope, code=3)
                # then it is refused by its flag and nothing is written
                self.assertIn("--name" if not name.strip() else "--scope", output)
                self.assertEqual(_CAPABILITIES.read_text(encoding="utf-8"), before)

    def test_a_store_already_breaking_its_rules_is_refused(self) -> None:
        # given a store holding SES1 twice, one whose record its schema refuses, and one that
        # is not JSON
        twice = [_capability("SES1"), _capability("SES1")]
        stores = (
            ("SES1 twice", json.dumps({"_doc": "Fixture capabilities.", "capabilities": twice})),
            (
                "a record its schema refuses",
                json.dumps(
                    {"_doc": "Fixture capabilities.", "capabilities": [_capability("ses1")]}
                ),
            ),
            ("text that is not JSON", "{not json"),
        )
        for label, text in stores:
            with self.subTest(store=label):
                _seed([])
                _CAPABILITIES.write_text(text, encoding="utf-8")
                # when another capability is written in SES
                output = self.gz("--family", "SES", "--name", "n", "--scope", "s.", code=3)
                # then nothing is written, and the refusal blames the store, not the call
                self.assertEqual(_CAPABILITIES.read_text(encoding="utf-8"), text)
                self.assertIn("already breaks the catalog's rules", " ".join(output.split()))


if __name__ == "__main__":
    unittest.main()
