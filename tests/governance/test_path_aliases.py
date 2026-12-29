"""Every renamed page's old path resolves to a page that exists."""

import json
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]


class TestPathAliases(unittest.TestCase):
    """``data/path_aliases.json`` maps each old path to its live page."""

    def test_every_old_path_leads_to_a_live_page(self) -> None:
        """No alias points at a missing page, and no old path still exists."""
        raw = (_ROOT / "data" / "path_aliases.json").read_text(encoding="utf-8")
        aliases: dict[str, str] = json.loads(raw)["aliases"]
        self.assertTrue(aliases)
        for old, new in aliases.items():
            with self.subTest(old=old):
                self.assertTrue((_ROOT / new).exists(), new)
                self.assertFalse((_ROOT / old).exists(), old)


if __name__ == "__main__":
    unittest.main()
