"""GHI #1422: a witness never starts a nested witness of what it is witnessing.

A red run of a commit reverts its production hunks and runs its own tests; a test that
reaches a witness runner on its own tree would start a red run from inside the red tree,
and recurse without bound once the reverted hunk is the refusal guarding that call. Each
test builds a throwaway repository and drives the bound the runners share.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import override
from unittest import mock

from gzkit import red_witness
from gzkit.commit_witness import run_commit_witness
from gzkit.governance.stage4_evidence import demo_env
from gzkit.red_witness import (
    WITNESS_TREES_ENV,
    NestedWitnessError,
    base_tree_worktree,
    refuse_nested_witness,
    run_red_witness,
    witnessing,
)
from tests.commands.common import _isolated_git_env
from tests.commit_repo_fixtures import GUARDED, RUNNER, CommitRepoCase
from tests.witness_marker import marker_above


class TestNestedWitnessIsRefused(CommitRepoCase):
    """GHI #1422: a witness never starts a nested witness of what it is witnessing.

    A test's own temporary repository is something else, and its witness runs; two
    witnesses deep is refused whatever the target, as a backstop.
    """

    @override
    def setUp(self):
        super().setUp()
        # Hermetic: these tests set the marker they mean, never the one a red run of
        # this commit hands them.
        patcher = mock.patch.dict(os.environ)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop(WITNESS_TREES_ENV, None)

    def _worktrees(self) -> int:
        return self._git("worktree", "list").count("\n") + 1

    def _other_repo(self) -> Path:
        other = Path(self.enterContext(tempfile.TemporaryDirectory()))
        subprocess.run(  # noqa: S603 — argv this test builds, list form
            ["git", "init", "-q", str(other)], check=True, env=_isolated_git_env()
        )
        return other

    def test_a_witness_of_the_repository_witnessed_above_is_refused_before_any_tree(self):
        # given a run inside a witness of this repository
        # when a witness tree of the same repository is asked for
        # then it is refused, with recovery prose, and no worktree is made
        with (
            mock.patch.dict(os.environ, marker_above((self.root,))),
            self.assertRaises(NestedWitnessError) as caught,
            base_tree_worktree(self.root, "HEAD"),
        ):
            self.fail("a nested witness tree of the witnessed repository was built")
        self.assertTrue(caught.exception.same)
        self.assertIn("GHI #1422", str(caught.exception))
        self.assertIn("temporary repository or copy", str(caught.exception))
        self.assertIn("an acceptance proof", str(caught.exception))
        self.assertEqual(self._worktrees(), 1)

    def test_a_witness_of_a_linked_worktree_of_that_repository_is_refused(self):
        # given a run inside a witness of this repository, and a linked worktree of it,
        # the shape of a red tree whose test reaches a runner on its own tree
        linked = Path(self.enterContext(tempfile.TemporaryDirectory())) / "linked"
        self._git("worktree", "add", "-q", "--detach", str(linked), "HEAD")
        # when a witness of the linked worktree is asked for
        # then it is refused as the same repository
        with (
            mock.patch.dict(os.environ, marker_above((self.root,))),
            self.assertRaises(NestedWitnessError) as caught,
        ):
            refuse_nested_witness(linked)
        self.assertTrue(caught.exception.same)

    def test_a_repository_named_in_another_spelling_is_still_refused(self):
        # given a marker from an ancestor elsewhere that names this repository's common
        # directory with a trailing separator, as a marker crossing a process boundary may
        elsewhere = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        common = (self.root / ".git").resolve()
        marker = {WITNESS_TREES_ENV: json.dumps([[str(elsewhere), f"{common}{os.sep}"]])}
        linked = Path(self.enterContext(tempfile.TemporaryDirectory())) / "linked"
        self._git("worktree", "add", "-q", "--detach", str(linked), "HEAD")
        # when a witness of a linked worktree of this repository is asked for
        # then it is refused: identities compare as paths, not as strings
        with (
            mock.patch.dict(os.environ, marker),
            self.assertRaises(NestedWitnessError) as caught,
        ):
            refuse_nested_witness(linked)
        self.assertTrue(caught.exception.same)

    def test_a_witness_inside_a_tree_witnessed_above_is_refused(self):
        # given a run inside a witness whose tests run in a copy that is no repository,
        # as a canary sweep's tests do
        copy = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (copy / "src").mkdir()
        # when a witness of a path inside that copy is asked for
        # then it is refused
        with (
            mock.patch.dict(os.environ, marker_above((self.root, copy))),
            self.assertRaises(NestedWitnessError),
        ):
            refuse_nested_witness(copy / "src")

    def test_a_tests_own_temporary_repository_is_witnessed_under_one_witness(self):
        # given a run inside a witness of another repository
        # when a witness tree of this test's own repository is asked for
        with (
            mock.patch.dict(os.environ, marker_above((self._other_repo(),))),
            base_tree_worktree(self.root, "HEAD") as tree,
        ):
            built = tree.is_dir()
        # then it is built
        self.assertTrue(built)

    def test_two_witnesses_above_refuse_whatever_the_target(self):
        # given a run two witnesses deep, neither of this repository
        marker = marker_above((self._other_repo(),), (self._other_repo(),))
        # when a witness of this repository is asked for
        # then it is refused by depth
        with mock.patch.dict(os.environ, marker), self.assertRaises(NestedWitnessError) as caught:
            refuse_nested_witness(self.root)
        self.assertFalse(caught.exception.same)

    def test_an_unreadable_marker_still_counts_as_a_witness_above(self):
        # given a marker that does not parse, under one witness of another repository
        with (
            mock.patch.dict(os.environ, {WITNESS_TREES_ENV: "not a marker"}),
            witnessing(self._other_repo()),
        ):
            marker = {WITNESS_TREES_ENV: os.environ[WITNESS_TREES_ENV]}
        # when a witness of this repository is asked for
        # then it is refused, two deep
        with mock.patch.dict(os.environ, marker), self.assertRaises(NestedWitnessError) as caught:
            refuse_nested_witness(self.root)
        self.assertFalse(caught.exception.same)

    def test_the_tests_a_witness_runs_inherit_its_marker_and_lose_it_after(self):
        # given no witness above this run
        probe = (
            "import pathlib, sys\n"
            "from gzkit.red_witness import NestedWitnessError, refuse_nested_witness\n"
            "for target in sys.argv[1:]:\n"
            "    try:\n"
            "        refuse_nested_witness(pathlib.Path(target))\n"
            "        print('ran')\n"
            "    except NestedWitnessError:\n"
            "        print('refused')\n"
        )
        # when a child of an open witness tree asks to witness the repository and the tree
        with base_tree_worktree(self.root, "HEAD") as tree:
            marked = json.loads(os.environ[WITNESS_TREES_ENV])
            child = subprocess.run(  # noqa: S603 — this interpreter running the probe
                [sys.executable, "-c", probe, str(self.root), str(tree)],
                cwd=tree,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
        after = os.environ.get(WITNESS_TREES_ENV)
        # then the marker names the tree the tests run in beside the repository, the child
        # inherited it and refuses both, and the marker is gone once the tree is
        self.assertEqual(len(marked), 1)
        self.assertIn(str(self.root.resolve()), marked[0])
        self.assertIn(str(tree.resolve()), marked[0])
        self.assertEqual(child.stdout.split(), ["refused", "refused"], child.stderr)
        self.assertIsNone(after)

    def test_a_witness_nested_in_the_same_process_is_refused(self):
        # given a witness tree of this repository open in this process
        # when a second witness of the same repository is asked for in-process
        # then it is refused like an ancestor's, rather than nested
        with (
            base_tree_worktree(self.root, "HEAD"),
            self.assertRaises(NestedWitnessError) as caught,
        ):
            refuse_nested_witness(self.root)
        self.assertTrue(caught.exception.same)

    def test_a_witness_restores_the_marker_exactly_as_it_found_it(self):
        # given a marker this run inherited, even one that does not parse
        for inherited in ("not a marker", marker_above((self._other_repo(),))[WITNESS_TREES_ENV]):
            with self.subTest(inherited=inherited), mock.patch.dict(os.environ):
                os.environ[WITNESS_TREES_ENV] = inherited
                # when a witness of this repository opens and closes
                with witnessing(self.root):
                    inside = os.environ[WITNESS_TREES_ENV]
                # then it marked itself while open and restored the marker byte for byte
                self.assertNotEqual(inside, inherited)
                self.assertEqual(os.environ[WITNESS_TREES_ENV], inherited)

    def test_the_fidelity_run_environment_keeps_the_marker(self):
        # given a run inside a witness
        marker = marker_above((self._other_repo(),))
        with mock.patch.dict(os.environ, marker):
            # when the fidelity run builds the environment its commands inherit
            env = demo_env(self.root, self.root)
        # then the marker is in it, so a command it runs is bounded like any other
        self.assertEqual(env.get(WITNESS_TREES_ENV), marker[WITNESS_TREES_ENV])

    def test_the_bound_is_exported_to_the_runners_that_share_it(self):
        # given the runners outside this module that apply the bound (the canary sweep,
        # the acceptance proof, the fidelity run) and the tests that read its marker
        shared = ("WITNESS_TREES_ENV", "NestedWitnessError", "refuse_nested_witness", "witnessing")
        # when the module's public surface is read
        # then each name they import is on it
        for name in shared:
            with self.subTest(name=name):
                self.assertIn(name, red_witness.__all__)

    def test_a_test_reaching_the_witness_on_its_own_tree_is_bounded(self):
        # given a guard whose test, once the guard is reverted, witnesses its own tree
        # unpatched, as the 2026-12-02 incident's test did; a fuse inherited by every
        # nested run stops it two levels down, so this test cannot itself run away when
        # a red run reverts the refusal, and a log says whether each nested call ran
        (self.root / "pkg" / "mod.py").write_text(GUARDED, encoding="utf-8")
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
                result = run_commit_witness(self.root, sha, runner=RUNNER)
            nested = log.read_text(encoding="utf-8").split()
        # then every nested witness of its own tree was refused and none ran, the mutant
        # is killed, and no worktree is left behind
        self.assertEqual(set(nested), {"refused"})
        self.assertEqual(result.verdict, "driven", result)
        self.assertEqual(self._worktrees(), 1)

    def test_a_req_red_run_under_a_witness_of_its_repository_is_refused_before_either_run(self):
        # given a run inside a witness of this repository, and a covering test that
        # leaves a mark when it runs
        self._add_test(
            "\n    def test_marks(self):\n"
            "        import os, pathlib\n"
            "        pathlib.Path(os.environ['RAN_MARK']).write_text('ran')\n"
        )
        self._commit("a covering test that leaves a mark")
        ran = Path(self.enterContext(tempfile.TemporaryDirectory())) / "ran"
        marker = {**marker_above((self.root,)), "RAN_MARK": str(ran)}
        # when a REQ red run of it is asked for
        # then it is refused before the current-tree run as well as the base-tree run
        with (
            mock.patch.dict(os.environ, marker),
            self.assertRaises(NestedWitnessError) as caught,
        ):
            run_red_witness(
                project_root=self.root,
                req_id="REQ-0.1.0-01-01",
                test_names=["tests.test_mod.T.test_marks"],
                base_commit="HEAD",
                test_runner=list(RUNNER),
            )
        self.assertTrue(caught.exception.same)
        self.assertFalse(ran.exists(), "the covering tests ran on the witnessed tree")
        self.assertEqual(self._worktrees(), 1)

    def test_a_covering_test_reaching_the_req_witness_on_its_own_tree_is_bounded(self):
        # given a guard whose covering test witnesses its own tree unpatched on every
        # run, the current-tree run included; the inherited fuse stops it two levels down
        # so this test cannot run away when a red run reverts the refusal
        (self.root / "pkg" / "mod.py").write_text(GUARDED, encoding="utf-8")
        self._add_test(
            "\n    def test_negative(self):\n"
            "        import os, pathlib, sys\n"
            "        fuse = int(os.environ.get('NEST_FUSE', '0'))\n"
            "        self.assertLess(fuse, 2, 'the nested witness ran away')\n"
            "        os.environ['NEST_FUSE'] = str(fuse + 1)\n"
            "        from gzkit.red_witness import NestedWitnessError, run_red_witness\n"
            "        log = pathlib.Path(os.environ['NEST_LOG'])\n"
            "        try:\n"
            "            run_red_witness(\n"
            "                project_root=pathlib.Path.cwd(), req_id='REQ-0.1.0-01-01',\n"
            "                test_names=['tests.test_mod.T.test_negative'], base_commit='HEAD',\n"
            "                test_runner=[sys.executable, '-m', 'unittest'],\n"
            "            )\n"
            "            log.write_text(log.read_text() + 'ran\\n')\n"
            "        except NestedWitnessError:\n"
            "            log.write_text(log.read_text() + 'refused\\n')\n"
            "        self.assertEqual(clamp(-1), 0)\n"
        )
        self._commit("guard + a covering test that reaches the REQ witness")
        base = self._git("rev-parse", "HEAD~1")
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "nested.log"
            log.write_text("", encoding="utf-8")
            env = {"NEST_LOG": str(log), "NEST_FUSE": "0"}
            # when the REQ is witnessed against the tree before the guard
            with mock.patch.dict(os.environ, env):
                witness = run_red_witness(
                    project_root=self.root,
                    req_id="REQ-0.1.0-01-01",
                    test_names=["tests.test_mod.T.test_negative"],
                    base_commit=base,
                    test_runner=list(RUNNER),
                )
            nested = log.read_text(encoding="utf-8").split()
        # then both runs' nested witnesses were refused and none ran, the baseline stayed
        # green, the base run failed on the assertion, and no worktree is left behind
        self.assertEqual(nested, ["refused", "refused"])
        self.assertEqual(witness.failure_class, "assertion", witness.output_tail)
        self.assertEqual(self._worktrees(), 1)
