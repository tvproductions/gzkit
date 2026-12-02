"""The commit-keyed falsifiability witness (GHI #927).

Each test builds a throwaway repository whose last commit is one shape of the
direct-fix route, and asserts the verdict the witness owes it. The fixture's
production code is a one-line clamp, so a reverted guard either changes what
`clamp(-1)` returns or it does not; the commit's own tests decide which.
"""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, override
from unittest import mock

from gzkit.arb.validator import validate_receipts
from gzkit.cli.main import _build_parser
from gzkit.commands.arb import arb_red_cmd
from gzkit.commit_witness import (
    CommitWitness,
    HunkWitness,
    _behavior,
    _defers_annotations,
    run_commit_witness,
    statement_mutations,
)
from gzkit.ledger import Ledger
from gzkit.red_witness import (
    WITNESS_TREES_ENV,
    NestedWitnessError,
    base_tree_worktree,
    refuse_nested_witness,
)
from tests.commands.common import _isolated_git_env

_RUNNER = (sys.executable, "-m", "unittest", "-v")
_BASE = "def clamp(x):\n    return x\n"
_GUARDED = "def clamp(x):\n    if x < 0:\n        return 0\n    return x\n"
_BASE_TEST = (
    "import unittest\n\nfrom pkg.mod import clamp\n\n\n"
    "class T(unittest.TestCase):\n    def test_identity(self):\n"
    "        self.assertEqual(clamp(1), 1)\n"
)


class _CommitRepo(unittest.TestCase):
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
        (self.root / "pkg" / "mod.py").write_text(_BASE, encoding="utf-8")
        (self.root / "tests" / "test_mod.py").write_text(_BASE_TEST, encoding="utf-8")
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


class TestCommitWitness(_CommitRepo):
    """Verdicts for the four commit shapes the direct-fix route produces."""

    def test_a_guard_its_commit_tests_is_driven(self):
        """Reverting the guard fails the commit's own assertion: every hunk is killed."""
        (self.root / "pkg" / "mod.py").write_text(_GUARDED, encoding="utf-8")
        self._add_test("\n    def test_negative(self):\n        self.assertEqual(clamp(-1), 0)\n")
        result = run_commit_witness(self.root, self._commit("guard + test"), runner=_RUNNER)
        self.assertEqual(result.verdict, "driven", result)
        self.assertEqual({h.outcome for h in result.hunks}, {"killed"})

    def test_a_guard_beside_an_unrelated_test_is_undriven(self):
        """The #927 instance: the commit touches tests, none drives the guard."""
        (self.root / "pkg" / "mod.py").write_text(_GUARDED, encoding="utf-8")
        self._add_test("\n    def test_two(self):\n        self.assertEqual(clamp(2), 2)\n")
        result = run_commit_witness(self.root, self._commit("guard + other test"), runner=_RUNNER)
        self.assertEqual(result.verdict, "undriven", result)
        self.assertEqual([h.path for h in result.undriven], ["pkg/mod.py"])

    def test_a_crlf_checkout_is_graded_like_any_other(self):
        """Windows checks out CRLF unless the repo pins ``eol=lf``; the verdict must not care."""
        (self.root / ".gitattributes").write_text("*.py text eol=crlf\n", encoding="utf-8")
        (self.root / "pkg" / "mod.py").write_text(_GUARDED, encoding="utf-8")
        self._add_test("\n    def test_negative(self):\n        self.assertEqual(clamp(-1), 0)\n")
        result = run_commit_witness(self.root, self._commit("guard + test, crlf"), runner=_RUNNER)
        self.assertEqual(result.verdict, "driven", result)

    def test_a_hung_baseline_voids_the_experiment_without_raising(self):
        """The commit's own tests never return on its own tree: nothing can be graded (#1179)."""
        (self.root / "pkg" / "mod.py").write_text(_GUARDED, encoding="utf-8")
        self._add_test("\n    def test_negative(self):\n        self.assertEqual(clamp(-1), 0)\n")
        sha = self._commit("guard + test")
        hang = subprocess.TimeoutExpired(["unittest"], 600)
        with mock.patch("gzkit.commit_witness._run", side_effect=hang):
            result = run_commit_witness(self.root, sha, runner=_RUNNER)
        self.assertEqual(result.verdict, "inconclusive", result)
        self.assertEqual(result.hunks, [])
        self.assertIn("void", result.detail)
        self.assertIn("600", result.detail)

    def test_a_guard_with_no_test_module_is_reported_not_graded(self):
        """No test module in the commit: nothing in it can fail, so no hunk is graded."""
        (self.root / "pkg" / "mod.py").write_text(_GUARDED, encoding="utf-8")
        result = run_commit_witness(self.root, self._commit("guard only"), runner=_RUNNER)
        self.assertEqual(result.verdict, "no-tests", result)
        self.assertEqual(result.hunks, [])

    def _add_module(self, name: str, body: str) -> None:
        (self.root / "tests" / f"{name}.py").write_text(
            f"import unittest\n\n\nclass U(unittest.TestCase):\n{body}", encoding="utf-8"
        )

    def test_a_hunk_is_graded_only_by_the_modules_that_reach_it(self):
        """GHI #1260: a touched module that never runs the hunk cannot kill it, so it is not run."""
        (self.root / "pkg" / "mod.py").write_text(_GUARDED, encoding="utf-8")
        self._add_test("\n    def test_negative(self):\n        self.assertEqual(clamp(-1), 0)\n")
        self._add_module("test_other", "    def test_true(self):\n        self.assertTrue(True)\n")
        result = run_commit_witness(self.root, self._commit("guard + two modules"), runner=_RUNNER)
        self.assertEqual(result.verdict, "driven", result)
        self.assertEqual({tuple(h.test_modules) for h in result.hunks}, {("tests.test_mod",)})

    def test_a_hunk_reached_only_through_a_subprocess_is_still_graded(self):
        """A test that drives the guard in a child interpreter reaches it too (hooks, `gz`)."""
        (self.root / "pkg" / "mod.py").write_text(_GUARDED, encoding="utf-8")
        self._add_module(
            "test_child",
            "    def test_child_clamps(self):\n"
            "        import subprocess, sys\n"
            "        code = 'from pkg.mod import clamp; raise SystemExit(clamp(-1))'\n"
            "        done = subprocess.run([sys.executable, '-c', code], check=False)\n"
            "        self.assertEqual(done.returncode, 0)\n",
        )
        result = run_commit_witness(self.root, self._commit("guard + child test"), runner=_RUNNER)
        self.assertEqual(result.verdict, "driven", result)
        self.assertEqual({tuple(h.test_modules) for h in result.hunks}, {("tests.test_child",)})

    def test_a_hunk_a_fence_reads_as_text_is_graded_by_the_fence(self):
        """GHI #1269: a module that reads the file's source reaches every hunk in it."""
        (self.root / "pkg" / "mod.py").write_text(_GUARDED, encoding="utf-8")
        self._add_test("\n    def test_two(self):\n        self.assertEqual(clamp(2), 2)\n")
        self._add_module(
            "test_fence",
            "    def test_source_guards_negatives(self):\n"
            "        from pathlib import Path\n"
            "        source = Path(__file__).resolve().parents[1] / 'pkg' / 'mod.py'\n"
            "        self.assertIn('if x < 0:', source.read_text(encoding='utf-8'))\n",
        )
        self._add_module("test_other", "    def test_true(self):\n        self.assertTrue(True)\n")
        result = run_commit_witness(self.root, self._commit("guard + fence"), runner=_RUNNER)
        self.assertEqual(result.verdict, "driven", result)
        self.assertEqual(
            {tuple(h.test_modules) for h in result.hunks}, {("tests.test_fence", "tests.test_mod")}
        )

    def test_a_hunk_a_getsource_comparison_reads_is_graded_by_it(self):
        """GHI #1269: ``inspect.getsource`` reads through linecache, not the caller's ``open``."""
        (self.root / "pkg" / "mod.py").write_text(_GUARDED, encoding="utf-8")
        self._add_test("\n    def test_two(self):\n        self.assertEqual(clamp(2), 2)\n")
        self._add_module(
            "test_fence",
            "    def test_source_guards_negatives(self):\n"
            "        import inspect\n"
            "        from pkg.mod import clamp\n"
            "        self.assertIn('if x < 0:', inspect.getsource(clamp))\n",
        )
        result = run_commit_witness(self.root, self._commit("guard + getsource"), runner=_RUNNER)
        self.assertEqual(result.verdict, "driven", result)
        self.assertEqual(
            {tuple(h.test_modules) for h in result.hunks}, {("tests.test_fence", "tests.test_mod")}
        )

    def test_a_hunk_no_module_reaches_is_graded_by_all_of_them(self):
        """No traced run executes the lines: grade against every touched module, as before."""
        (self.root / "pkg" / "mod.py").write_text(
            _BASE + "\n\ndef other(x):\n    return x\n", encoding="utf-8"
        )
        self._commit("other")
        (self.root / "pkg" / "mod.py").write_text(
            _BASE + "\n\ndef other(x):\n    if x < 0:\n        return 0\n    return x\n",
            encoding="utf-8",
        )
        self._add_test("\n    def test_two(self):\n        self.assertEqual(clamp(2), 2)\n")
        self._add_module("test_other", "    def test_true(self):\n        self.assertTrue(True)\n")
        result = run_commit_witness(self.root, self._commit("unreached guard"), runner=_RUNNER)
        self.assertEqual(result.verdict, "undriven", result)
        self.assertEqual(
            {tuple(h.test_modules) for h in result.hunks},
            {("tests.test_mod", "tests.test_other")},
        )

    def test_a_return_annotation_is_not_a_hunk_when_the_floor_defers_annotations(self):
        """`requires-python >= 3.14` means PEP 649 runs the module: a re-typed return is inert."""
        (self.root / "pyproject.toml").write_text(
            '[project]\nname = "p"\nrequires-python = ">=3.14"\n', encoding="utf-8"
        )
        # The old side is annotated too, so the comparison only holds when BOTH
        # sides are read with the floor's deferral.
        (self.root / "pkg" / "mod.py").write_text(
            "def clamp(x) -> int:\n    return x\n", encoding="utf-8"
        )
        self._commit("floor")
        (self.root / "pkg" / "mod.py").write_text(
            'def clamp(x) -> "Later":\n    return x\n', encoding="utf-8"
        )
        self._add_test("\n    def test_two(self):\n        self.assertEqual(clamp(2), 2)\n")
        result = run_commit_witness(self.root, self._commit("annotate"), runner=_RUNNER)
        self.assertEqual(result.verdict, "no-production-hunks", result)

    def test_an_unreadable_project_file_is_read_as_no_deferral(self):
        """A malformed `pyproject.toml` is not a floor: annotations stay behavior, no crash."""
        (self.root / "pyproject.toml").write_text("[project\nname =", encoding="utf-8")
        sha = self._commit("broken pyproject")
        try:
            deferred = _defers_annotations(self.root, sha)
        except Exception as exc:
            self.fail(f"a malformed pyproject.toml crashed the witness: {exc!r}")
        self.assertFalse(deferred)
        (self.root / "pyproject.toml").write_text(
            '[project]\nname = "p"\nrequires-python = ">=3.14"\n', encoding="utf-8"
        )
        self.assertTrue(_defers_annotations(self.root, self._commit("floor")))

    def test_a_comment_only_hunk_is_not_a_guard(self):
        """Reverting a comment changes no behavior, so it must not read as undriven."""
        (self.root / "pkg" / "mod.py").write_text("# note\n" + _BASE, encoding="utf-8")
        self._add_test("\n    def test_two(self):\n        self.assertEqual(clamp(2), 2)\n")
        result = run_commit_witness(self.root, self._commit("comment + test"), runner=_RUNNER)
        self.assertEqual(result.verdict, "no-production-hunks", result)


_HELPER = (
    "def _floor(value):\n    if value < 0:\n        return 0\n    return value\n\n\n"
    "def clamp(x):\n    return _floor(x)\n"
)
_CALLER_BASE = (
    'def clamp(x):\n    """Clamp."""\n    return x\n\n\ndef use(x):\n    return clamp(x)\n'
)
_CALLER_NEW = (
    'def clamp(x, floor):\n    """Clamp."""\n    if x < floor:\n        return floor\n'
    "    return x\n\n\ndef use(x):\n    return clamp(x, 0)\n"
)


class TestNestedWitnessIsRefused(_CommitRepo):
    """GHI #1422: a witness may start inside one other witness and is refused inside two."""

    def _marked(self, *paths: Path) -> dict[str, str]:
        return {WITNESS_TREES_ENV: os.pathsep.join(str(p.resolve()) for p in paths)}

    def _worktrees(self) -> int:
        return self._git("worktree", "list").count("\n") + 1

    def test_two_witnesses_above_refuse_before_any_tree(self):
        # given a run two witnesses deep
        with tempfile.TemporaryDirectory() as other:
            marker = self._marked(self.root, Path(other))
            # when a witness tree is asked for
            # then it is refused, with recovery prose, and no worktree is made
            with (
                mock.patch.dict(os.environ, marker),
                self.assertRaises(NestedWitnessError) as caught,
                base_tree_worktree(self.root, "HEAD"),
            ):
                self.fail("a third-level witness tree was built")
        self.assertIn("GHI #1422", str(caught.exception))
        self.assertIn("run_commit_witness", str(caught.exception))
        self.assertEqual(self._worktrees(), 1)

    def test_one_witness_above_lets_a_witness_run(self):
        # given a run one witness deep, as a test sweeping its own tree inside a red run
        with mock.patch.dict(os.environ, self._marked(self.root)):
            # when a witness tree is asked for, of the same repository
            refuse_nested_witness(self.root)
            with base_tree_worktree(self.root, "HEAD") as tree:
                built = tree.is_dir()
        # then it is built
        self.assertTrue(built)

    def test_the_tests_a_witness_runs_inherit_its_marker_and_lose_it_after(self):
        # given no witness above this run
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(WITNESS_TREES_ENV, None)
            # when a witness tree is open, and after it closes
            with base_tree_worktree(self.root, "HEAD"):
                inside = os.environ.get(WITNESS_TREES_ENV, "").split(os.pathsep)
            after = os.environ.get(WITNESS_TREES_ENV)
        # then the tree's tests would inherit one witness of this repository, and the
        # marker is gone once the tree is
        self.assertEqual(inside, [str(self.root.resolve())])
        self.assertIsNone(after)

    def test_sibling_witnesses_in_one_process_do_not_count_as_nested(self):
        # given one witness above this run and two of this process's own open, as gz
        # check's threads open a canary sweep beside another witness step
        with (
            mock.patch.dict(os.environ, self._marked(self.root)),
            base_tree_worktree(self.root, "HEAD"),
            base_tree_worktree(self.root, "HEAD"),
        ):
            # when a third sibling asks for a tree
            # then it is not refused: only a marker inherited from an ancestor counts
            refuse_nested_witness(self.root)
            with base_tree_worktree(self.root, "HEAD") as sibling:
                self.assertTrue(sibling.is_dir())

    def test_a_test_reaching_the_witness_on_its_own_tree_is_bounded(self):
        # given a guard whose test, once the guard is reverted, witnesses its own tree
        # unpatched, as the 2026-12-02 incident's test did; a fuse inherited by every
        # nested run stops it two levels down, so this test cannot itself run away when
        # a red run reverts the refusal, and a log says whether each nested call ran
        (self.root / "pkg" / "mod.py").write_text(_GUARDED, encoding="utf-8")
        self._add_test(
            "\n    def test_negative(self):\n"
            "        import os, pathlib, sys\n"
            "        if clamp(-1) != 0:\n"
            "            fuse = int(os.environ.get('NEST_FUSE', '0'))\n"
            "            self.assertLess(fuse, 2, 'the nested witness ran away')\n"
            "            os.environ['NEST_FUSE'] = str(fuse + 1)\n"
            "            from gzkit.commit_witness import run_commit_witness\n"
            "            from gzkit.red_witness import NestedWitnessError\n"
            "            log = pathlib.Path(os.environ['NEST_LOG'])\n"
            "            runner = (sys.executable, '-m', 'unittest', '-v')\n"
            "            try:\n"
            "                run_commit_witness(pathlib.Path.cwd(), 'HEAD', runner=runner)\n"
            "                log.write_text(log.read_text() + 'ran\\n')\n"
            "            except NestedWitnessError:\n"
            "                log.write_text(log.read_text() + 'refused\\n')\n"
            "        self.assertEqual(clamp(-1), 0)\n"
        )
        sha = self._commit("guard + a test that reaches the witness")
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "nested.log"
            log.write_text("", encoding="utf-8")
            env = {"NEST_LOG": str(log), "NEST_FUSE": "0"}
            # when the commit is witnessed
            with mock.patch.dict(os.environ, env):
                result = run_commit_witness(self.root, sha, runner=_RUNNER)
            nested = log.read_text(encoding="utf-8").split()
        # then the witness one level down ran, the one two levels down was refused, the
        # mutant is killed, and no worktree is left behind
        self.assertIn("ran", nested)
        self.assertIn("refused", nested)
        self.assertEqual(result.verdict, "driven", result)
        self.assertEqual(self._worktrees(), 1)


class TestBehaveStepsAreTestCode(_CommitRepo):
    """A behave step module is test code the unit runner never imports, not a production hunk.

    Measured 2026-10-15 on the OBPI-0.35.0-20 cutover commit: its five-scenario
    step module survived every revert, because no unit test exercises behave
    steps, and the verdict read ``undriven`` for a commit whose production
    hunks were all killed. A heavy-lane commit must carry Gate 4 scenarios, so
    the witness would call every such commit undriven.
    """

    def _add_steps(self) -> None:
        steps = self.root / "features" / "steps"
        steps.mkdir(parents=True)
        steps.joinpath("mod_steps.py").write_text(
            "from pkg.mod import clamp\n\n\ndef step_clamps(context):\n    assert clamp(-1) == 0\n",
            encoding="utf-8",
        )

    def test_a_step_module_beside_a_driven_guard_does_not_change_the_verdict(self):
        (self.root / "pkg" / "mod.py").write_text(_GUARDED, encoding="utf-8")
        self._add_test("\n    def test_negative(self):\n        self.assertEqual(clamp(-1), 0)\n")
        self._add_steps()
        result = run_commit_witness(self.root, self._commit("guard + test + steps"), runner=_RUNNER)
        self.assertEqual(result.verdict, "driven", result)
        self.assertEqual(sorted({h.path for h in result.hunks}), ["pkg/mod.py"])

    def test_a_commit_of_only_step_modules_has_no_production_hunks(self):
        self._add_steps()
        result = run_commit_witness(self.root, self._commit("steps only"), runner=_RUNNER)
        self.assertEqual(result.verdict, "no-production-hunks", result)


class TestDependentHunks(_CommitRepo):
    """GHI #1153: a fix whose hunks depend on each other still gets its guards graded.

    Reverting a new helper's definition alone, or a signature without its callers,
    raises rather than asserts. The witness falls back to one guard statement at a
    time, and a hunk with no guard statement is a declaration, not an ungraded guard.
    """

    def _use_test(self, arg: int, expected: int) -> None:
        """Replace the module's tests: the new signature breaks the base ``clamp(1)``."""
        (self.root / "tests" / "test_mod.py").write_text(
            "import unittest\n\nfrom pkg.mod import use\n\n\nclass T(unittest.TestCase):\n"
            f"    def test_use(self):\n        self.assertEqual(use({arg}), {expected})\n",
            encoding="utf-8",
        )

    def test_a_helper_its_test_drives_is_driven(self):
        (self.root / "pkg" / "mod.py").write_text(_HELPER, encoding="utf-8")
        self._add_test("\n    def test_negative(self):\n        self.assertEqual(clamp(-1), 0)\n")
        result = run_commit_witness(self.root, self._commit("helper + call"), runner=_RUNNER)
        self.assertEqual(result.verdict, "driven", result)
        self.assertIn("statement", {h.unit for h in result.hunks})

    def test_a_regraded_guard_is_graded_only_by_the_modules_that_reach_it(self):
        """GHI #1260: statement rows select their modules by their own lines too."""
        (self.root / "pkg" / "mod.py").write_text(_HELPER, encoding="utf-8")
        self._add_test("\n    def test_negative(self):\n        self.assertEqual(clamp(-1), 0)\n")
        (self.root / "tests" / "test_other.py").write_text(
            "import unittest\n\n\nclass U(unittest.TestCase):\n"
            "    def test_true(self):\n        self.assertTrue(True)\n",
            encoding="utf-8",
        )
        result = run_commit_witness(self.root, self._commit("helper + two modules"), runner=_RUNNER)
        statements = [h for h in result.hunks if h.unit == "statement"]
        self.assertTrue(statements, result)
        self.assertEqual({tuple(h.test_modules) for h in statements}, {("tests.test_mod",)})

    def test_a_helper_guard_no_test_drives_is_undriven(self):
        (self.root / "pkg" / "mod.py").write_text(_HELPER, encoding="utf-8")
        self._add_test("\n    def test_two(self):\n        self.assertEqual(clamp(2), 2)\n")
        result = run_commit_witness(
            self.root, self._commit("helper, no guard test"), runner=_RUNNER
        )
        self.assertEqual(result.verdict, "undriven", result)
        self.assertIn("statement", {h.unit for h in result.undriven}, result)

    def _signature_change(self) -> None:
        (self.root / "pkg" / "mod.py").write_text(_CALLER_BASE, encoding="utf-8")
        self._commit("caller base")
        (self.root / "pkg" / "mod.py").write_text(_CALLER_NEW, encoding="utf-8")

    def test_a_signature_change_its_test_drives_is_driven(self):
        self._signature_change()
        self._use_test(-1, 0)
        result = run_commit_witness(self.root, self._commit("signature + caller"), runner=_RUNNER)
        self.assertEqual(result.verdict, "driven", result)
        self.assertIn("declaration", {h.unit for h in result.hunks})

    def test_a_signature_change_no_test_drives_is_undriven(self):
        self._signature_change()
        self._use_test(2, 2)
        result = run_commit_witness(self.root, self._commit("signature, no test"), runner=_RUNNER)
        self.assertEqual(result.verdict, "undriven", result)

    def test_a_red_baseline_stays_inconclusive(self):
        """A run that cannot be graded is not rescued by statement fallback."""
        (self.root / "pkg" / "mod.py").write_text(_HELPER, encoding="utf-8")
        self._add_test("\n    def test_wrong(self):\n        self.assertEqual(clamp(-1), 5)\n")
        result = run_commit_witness(self.root, self._commit("red baseline"), runner=_RUNNER)
        self.assertEqual(result.verdict, "inconclusive", result)
        self.assertEqual({h.unit for h in result.hunks}, {"hunk"})


class TestStatementMutations(unittest.TestCase):
    """GHI #1153: which guards the statement unit builds, and that each is a valid program."""

    _SOURCE = (
        "def f(x):\n"
        "    if x < 0: return 0\n"
        "    if x > 9:\n        return 9\n    elif x == 5:\n        raise ValueError\n"
        "    return x\n"
    )

    def _mutants(self, first: int, last: int) -> dict[str, str]:
        return {
            m.label: self._SOURCE.replace(m.find, m.replace, 1)
            for m in statement_mutations(self._SOURCE, "m.py", first, last)
        }

    def test_each_guard_in_range_is_one_parseable_mutant(self):
        mutants = self._mutants(1, 8)
        self.assertEqual(
            sorted(mutants),
            ["m.py:2-2", "m.py:3-6", "m.py:4-4", "m.py:5-6", "m.py:6-6", "m.py:7-7"],
        )
        for label, source in mutants.items():
            with self.subTest(label=label):
                self.assertIsNotNone(_behavior(source))

    def test_an_elif_mutant_removes_only_its_branch(self):
        mutants = self._mutants(5, 5)
        self.assertEqual(list(mutants), ["m.py:5-6"])
        namespace: dict[str, Any] = {}
        exec(compile(mutants["m.py:5-6"], "m.py", "exec"), namespace)  # noqa: S102
        self.assertEqual((namespace["f"](5), namespace["f"](10)), (5, 9))

    def test_only_guards_starting_in_range_are_mutated(self):
        self.assertEqual(sorted(self._mutants(4, 4)), ["m.py:4-4"])

    def test_source_that_does_not_parse_builds_no_mutant(self):
        self.assertEqual(statement_mutations("def f(:\n", "m.py", 1, 1), [])


class TestAnnotationOnlyHunks(unittest.TestCase):
    """Which annotation changes are behavior (the 92f64debc false positive)."""

    _FUTURE = "from __future__ import annotations\n\n"

    def _neutral(self, before: str, after: str) -> bool:
        """True when reverting ``after`` to ``before`` changes no behavior."""
        return _behavior(after) == _behavior(before)

    def test_a_signature_annotation_under_the_future_import_is_not_behavior(self):
        """Under PEP 563 a signature annotation is a string nothing in gzkit reads."""
        before = self._FUTURE + "def f(x):\n    return x\n"
        after = self._FUTURE + "def f(x: int) -> tuple[int, str]:\n    return x\n"
        self.assertTrue(self._neutral(before, after))

    def test_a_signature_annotation_without_the_future_import_is_behavior(self):
        """Below Python 3.14 it is evaluated at definition time and can fail the import."""
        before = "def f(x):\n    return x\n"
        after = "def f(x: int) -> int:\n    return x\n"
        self.assertFalse(self._neutral(before, after))

    def test_a_signature_annotation_is_not_behavior_when_annotations_are_deferred(self):
        """From Python 3.14 every annotation is deferred (PEP 649), future import or not."""
        before = "def f(x):\n    return x\n"
        after = 'def f(x: int) -> "Later":\n    return x\n'
        self.assertEqual(_behavior(after, deferred=True), _behavior(before, deferred=True))

    def test_a_contextmanager_signature_annotation_is_not_behavior(self):
        """``contextmanager`` wraps a generator; it never reads the return annotation."""
        before = self._FUTURE + "@contextmanager\ndef f() -> Iterator[None]:\n    yield\n"
        after = self._FUTURE + "@contextmanager\ndef f() -> Generator[None]:\n    yield\n"
        self.assertTrue(self._neutral(before, after))

    def test_an_import_bound_only_for_annotations_is_not_behavior(self):
        """Swapping a name that only annotations use changes nothing a run can observe."""
        before = (
            self._FUTURE
            + "from typing import Iterator\n\n\ndef f() -> Iterator[int]:\n    yield 1\n"
        )
        after = (
            self._FUTURE
            + "from typing import Generator\n\n\ndef f() -> Generator[int]:\n    yield 1\n"
        )
        self.assertTrue(self._neutral(before, after))

    def test_reverting_only_the_annotation_leaves_an_unread_typing_import_inert(self):
        """The import hunk and the signature hunk revert apart; each alone stays inert."""
        after = self._FUTURE + (
            "from collections.abc import Generator\n\n\ndef f() -> Generator[int]:\n    yield 1\n"
        )
        signature_reverted = after.replace("-> Generator[int]", "-> Iterator[int]")
        self.assertTrue(self._neutral(signature_reverted, after))

    def test_an_unread_import_from_a_runtime_module_is_behavior(self):
        """An import outside the typing modules may be a re-export or run for its effect."""
        before = self._FUTURE + "def f() -> int:\n    return 1\n"
        after = self._FUTURE + "from pkg import registered\n\n\ndef f() -> int:\n    return 1\n"
        self.assertFalse(self._neutral(before, after))

    def test_a_name_used_only_inside_a_quoted_annotation_is_not_behavior(self):
        """A quoted annotation names its imports too; swapping one it alone reads is inert."""
        before = self._FUTURE + 'from pkg import Old\n\n\ndef f() -> "Old":\n    return 1\n'
        after = self._FUTURE + 'from pkg import New\n\n\ndef f() -> "New":\n    return 1\n'
        self.assertTrue(self._neutral(before, after))

    def test_a_plain_import_only_annotations_read_is_not_behavior(self):
        before = self._FUTURE + "import alpha\n\n\ndef f() -> alpha.X:\n    return 1\n"
        after = self._FUTURE + "import beta\n\n\ndef f() -> beta.X:\n    return 1\n"
        self.assertTrue(self._neutral(before, after))

    def test_an_import_also_used_at_runtime_is_behavior(self):
        """A name the body reads is bound for the run, not only for the annotation."""
        before = self._FUTURE + "from a import X\n\n\ndef f() -> X:\n    return X()\n"
        after = self._FUTURE + "from b import X\n\n\ndef f() -> X:\n    return X()\n"
        self.assertFalse(self._neutral(before, after))

    def test_a_class_field_annotation_is_behavior(self):
        """Pydantic builds its fields from class annotations."""
        before = self._FUTURE + "class M(BaseModel):\n    x: int\n"
        after = self._FUTURE + "class M(BaseModel):\n    x: str\n"
        self.assertFalse(self._neutral(before, after))

    def test_an_annotation_read_by_its_decorator_is_behavior(self):
        """A decorator outside the known annotation-blind set may read the signature."""
        before = self._FUTURE + "@validate_call\ndef f(x: int):\n    return x\n"
        after = self._FUTURE + "@validate_call\ndef f(x: str):\n    return x\n"
        self.assertFalse(self._neutral(before, after))

    def test_a_staticmethod_signature_annotation_is_not_behavior(self):
        """staticmethod never reads annotations, so its methods stay neutral."""
        before = self._FUTURE + "class C:\n    @staticmethod\n    def f(x):\n        return x\n"
        after = (
            self._FUTURE
            + "class C:\n    @staticmethod\n    def f(x: int) -> int:\n        return x\n"
        )
        self.assertTrue(self._neutral(before, after))

    def test_an_attribute_decorator_is_named_by_its_attribute(self):
        """``@functools.cache`` is the annotation-blind ``cache``, not an unknown decorator."""
        before = self._FUTURE + "@functools.cache\ndef f(x):\n    return x\n"
        after = self._FUTURE + "@functools.cache\ndef f(x: int) -> int:\n    return x\n"
        self.assertTrue(self._neutral(before, after))

    def test_star_argument_annotations_are_not_behavior(self):
        """``*args`` and ``**kwargs`` annotations are signature annotations like any other."""
        before = self._FUTURE + "def f(*args, **kwargs):\n    return args\n"
        after = self._FUTURE + "def f(*args: int, **kwargs: str):\n    return args\n"
        self.assertTrue(self._neutral(before, after))


class TestArbRedCommitCli(unittest.TestCase):
    """`gz arb red --commit`: its argument contract and the exit code each verdict owes."""

    def _parse(self, *argv: str):
        with contextlib.redirect_stderr(io.StringIO()):
            return _build_parser().parse_args(["arb", "red", *argv])

    def test_commit_alone_parses_without_a_req(self):
        args = self._parse("--commit", "HEAD")
        self.assertEqual((args.commit, args.req), ("HEAD", None))

    def test_req_and_commit_together_are_refused(self):
        with self.assertRaises(SystemExit):
            self._parse("--req", "REQ-0.1.0-01-01", "--commit", "HEAD")

    def test_neither_target_is_refused(self):
        with self.assertRaises(SystemExit):
            self._parse()

    def test_the_parsed_command_routes_commit_to_the_witness(self):
        """Dispatch through the parser, not the function: the lambda must pass --commit on."""
        witness = CommitWitness(commit="a" * 40, verdict="no-tests", detail="d")
        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch("gzkit.commit_witness.run_commit_witness", return_value=witness) as run,
            mock.patch("gzkit.commands.common.get_project_root", return_value=Path(tmp)),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            args = self._parse("--commit", "abc123")
            status = args.func(args)  # cli.main carries this to the shell
        self.assertEqual(status, 1)
        self.assertEqual(run.call_args.args[1], "abc123")

    def _exit_for(self, verdict: str, outcome: str = "killed") -> tuple[int, str]:
        hunks = [HunkWitness(path="p.py", label="p.py:1-2", outcome=outcome)]
        witness = CommitWitness.model_validate(
            {"commit": "a" * 40, "verdict": verdict, "hunks": hunks, "detail": "d"}
        )
        err = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch("gzkit.commit_witness.run_commit_witness", return_value=witness),
            mock.patch("gzkit.commands.common.get_project_root", return_value=Path(tmp)),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(err),
        ):
            return arb_red_cmd(commit="HEAD"), err.getvalue()

    def test_a_driven_commit_exits_zero(self):
        self.assertEqual(self._exit_for("driven")[0], 0)

    def test_an_undriven_hunk_exits_one_and_names_it(self):
        code, err = self._exit_for("undriven", outcome="survived")
        self.assertEqual(code, 1)
        self.assertIn("p.py:1-2", err)

    def test_a_commit_without_tests_exits_one(self):
        self.assertEqual(self._exit_for("no-tests")[0], 1)

    def test_an_inconclusive_run_is_not_a_failure_but_says_so(self):
        code, err = self._exit_for("inconclusive", outcome="inconclusive")
        self.assertEqual(code, 0)
        self.assertIn("INCONCLUSIVE", err)

    def test_a_void_experiment_states_why_and_is_not_an_unexpected_error(self):
        """No hunk rows exist to read a reason from, so the command states it (GHI #1179)."""
        witness = CommitWitness(
            commit="a" * 40, verdict="inconclusive", detail="the experiment is void: hung"
        )
        out, err = io.StringIO(), io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch("gzkit.commit_witness.run_commit_witness", return_value=witness),
            mock.patch("gzkit.commands.common.get_project_root", return_value=Path(tmp)),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = arb_red_cmd(commit="HEAD")
        self.assertEqual(code, 0)
        self.assertIn("the experiment is void: hung", err.getvalue())
        self.assertIn("receipt=arb-red-commit-", out.getvalue())

    def test_a_witness_that_cannot_run_is_an_internal_error(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch("gzkit.commit_witness.run_commit_witness", side_effect=RuntimeError("x")),
            mock.patch("gzkit.commands.common.get_project_root", return_value=Path(tmp)),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            self.assertEqual(arb_red_cmd(commit="HEAD"), 2)


class TestCommitModeRecordsItsVerdict(unittest.TestCase):
    """GHI #1152: a commit-mode verdict is cited at GHI close, so it must be resolvable."""

    def _run(self, verdict: str, outcome: str) -> tuple[int, Path]:
        hunks = [
            HunkWitness(path="p.py", label="p.py:1-2", outcome=outcome, reason="r"),
            HunkWitness(path="p.py", label="p.py:9-9", outcome="killed"),
        ]
        witness = CommitWitness.model_validate(
            {
                "commit": "b" * 40,
                "verdict": verdict,
                "hunks": hunks,
                "test_modules": ["tests.t"],
                "detail": "d",
            }
        )
        root = Path(self._tmp.name)
        self.stdout = io.StringIO()
        with (
            mock.patch("gzkit.commit_witness.run_commit_witness", return_value=witness),
            mock.patch("gzkit.commands.common.get_project_root", return_value=root),
            contextlib.redirect_stdout(self.stdout),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            return arb_red_cmd(commit="HEAD"), root

    @override
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)

    def _receipts(self, root: Path) -> list[dict[str, Any]]:
        return [
            json.loads(p.read_text(encoding="utf-8"))
            for p in sorted((root / "artifacts" / "receipts").glob("arb-red-commit-*.json"))
        ]

    def test_the_receipt_records_what_the_run_found(self):
        code, root = self._run("undriven", "survived")
        (receipt,) = self._receipts(root)
        self.assertEqual(receipt["commit"], "b" * 40)
        self.assertEqual(receipt["verdict"], "undriven")
        self.assertEqual(receipt["exit_status"], code)
        self.assertEqual(
            [(h["label"], h["outcome"]) for h in receipt["hunks"]],
            [("p.py:1-2", "survived"), ("p.py:9-9", "killed")],
        )

    def test_the_receipt_satisfies_its_schema(self):
        _, root = self._run("driven", "killed")
        result = validate_receipts(root=root / "artifacts" / "receipts", limit=-1)
        self.assertEqual((result.scanned, result.invalid), (1, 0), result.errors)

    def test_the_ledger_names_the_receipt(self):
        _, root = self._run("inconclusive", "inconclusive")
        (receipt,) = self._receipts(root)
        events = [
            e
            for e in Ledger(root / ".gzkit" / "ledger.jsonl").read_all()
            if e.event == "red_commit_receipt_emitted"
        ]
        self.assertEqual([e.id for e in events], [receipt["run_id"]])
        self.assertEqual(events[0].extra["verdict"], "inconclusive")

    def test_the_printed_receipt_id_resolves_to_the_receipt(self):
        """ghi-close cites the id the run prints, so that id must name the file written."""
        _, root = self._run("driven", "killed")
        (receipt,) = self._receipts(root)
        printed = dict(
            field.split("=", 1) for field in self.stdout.getvalue().split() if "=" in field
        )
        self.assertEqual(printed.get("receipt"), receipt["run_id"])

    def test_a_commit_without_tests_is_recorded_too(self):
        code, root = self._run("no-tests", "killed")
        self.assertEqual(code, 1)
        self.assertEqual([r["verdict"] for r in self._receipts(root)], ["no-tests"])


class TestArbRedHelpOutputForm(unittest.TestCase):
    """The operator-facing help names both modes (output-contract: help text is the contract)."""

    def _help(self, *argv: str) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            _build_parser().parse_args([*argv, "--help"])
        return out.getvalue()

    def test_red_help_describes_both_modes_and_an_example(self):
        text = " ".join(self._help("arb", "red").split())
        self.assertIn("--req: reconstruct the base tree", text)
        self.assertIn("direct-fix route", text)
        self.assertIn("gz arb red --commit HEAD", text)

    def test_red_help_says_a_hunk_runs_only_the_modules_that_execute_it(self):
        text = " ".join(self._help("arb", "red").split())
        self.assertIn("run the test modules the same commit touched that execute it", text)

    def test_arb_listing_summarizes_red_as_req_or_commit(self):
        self.assertIn("by REQ or by commit", " ".join(self._help("arb").split()))


if __name__ == "__main__":
    unittest.main()
