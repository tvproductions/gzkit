"""A throwaway git repository whose last commit is the shape under test.

Shared by the commit-witness tests and the witness-nesting tests (GHI #927, #1422). The
fixture's production code is a one-line clamp, so a reverted guard either changes what
`clamp(-1)` returns or it does not.
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import override

from tests.commands.common import _isolated_git_env

RUNNER = (sys.executable, "-m", "unittest", "-v")
BASE = "def clamp(x):\n    return x\n"
GUARDED = "def clamp(x):\n    if x < 0:\n        return 0\n    return x\n"
BASE_TEST = (
    "import unittest\n\nfrom pkg.mod import clamp\n\n\n"
    "class T(unittest.TestCase):\n    def test_identity(self):\n"
    "        self.assertEqual(clamp(1), 1)\n"
)


class CommitRepoCase(unittest.TestCase):
    """A throwaway repository whose last commit is the shape under test."""

    @override
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self._git("init", "-q", "-b", "main")
        (self.root / "pkg").mkdir()
        (self.root / "tests").mkdir()
        (self.root / "pkg" / "__init__.py").write_text("", encoding="utf-8")
        (self.root / "tests" / "__init__.py").write_text("", encoding="utf-8")
        (self.root / "pkg" / "mod.py").write_text(BASE, encoding="utf-8")
        (self.root / "tests" / "test_mod.py").write_text(BASE_TEST, encoding="utf-8")
        self._commit("base")

    @override
    def tearDown(self):
        self._tmp.cleanup()

    def _git(self, *args: str) -> str:
        return subprocess.run(  # noqa: S603 — argv this test builds, list form
            ["git", "-c", "user.email=t@example.com", "-c", "user.name=t", *args],
            cwd=self.root,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=_isolated_git_env(),
        ).stdout.strip()

    def _commit(self, message: str) -> str:
        self._git("add", "-A")
        self._git("commit", "-qm", message)
        return self._git("rev-parse", "HEAD")

    def _add_test(self, body: str) -> None:
        path = self.root / "tests" / "test_mod.py"
        path.write_text(path.read_text(encoding="utf-8") + body, encoding="utf-8")
