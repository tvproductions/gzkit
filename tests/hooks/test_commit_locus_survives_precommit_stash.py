"""The commit-locus row must survive pre-commit's stash (GHI #1092).

pre-commit stashes unstaged changes before every hook stage, post-commit
included, and restores them with ``git apply`` afterwards. A post-commit hook
that appends to ``.gzkit/ledger.jsonl`` while the ledger itself carries
unstaged rows makes that restore conflict, so pre-commit rolls back every hook
write -- the recorder's row with it -- after the recorder has already printed
``recorded 1``. Mid-session the ledger nearly always carries unstaged rows, so
every partial-stage commit lost its row.

pre-commit runs ``<hook-type>.legacy`` before it stashes. ``gz init`` installs
the recorder there, which is what these tests drive through a real pre-commit.
The old wiring is kept as a control: if the fixture ever stops producing the
stash conflict, the acceptance assertions would pass vacuously, and the control
fails instead.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, override

from gzkit.hooks.commit_ledger import (
    MAKING_HOOK_NAME,
    NOTES_HOOK_NAME,
    RECORDER_HOOK_MARKER,
    RECORDER_HOOK_NAME,
    STEP_HOOK_NAME,
    install_recorder_hook,
    recorder_undelivered_reason,
)
from gzkit.traceability import covers
from tests.commands.common import _isolated_git_env

_BRIEF = "docs/design/adr/pre-release/ADR-0.35.0-x/obpis/OBPI-0.35.0-14-landing.md"
_LEDGER = ".gzkit/ledger.jsonl"
_SESSION_ROW = {
    "schema": "gzkit.ledger.v1",
    "event": "obpi_lock_ttl_warning",
    "id": "ttl-1",
    "ts": "2026-09-25T00:51:19+00:00",
}
# Forward slashes: the hook runs under sh and pre-commit splits its entry
# POSIX-style, both of which eat a Windows path's backslashes.
_RECORDER = f"{Path(sys.executable).as_posix()} -m gzkit.hooks.commit_ledger"

_NO_POST_COMMIT_HOOKS = """\
default_install_hook_types: [post-commit]
repos:
  - repo: local
    hooks:
      - id: noop
        name: noop
        entry: "true"
        language: system
        pass_filenames: false
        stages: [manual]
"""

_OLD_WIRING = f"""\
default_install_hook_types: [post-commit]
repos:
  - repo: local
    hooks:
      - id: ledger-commit-locus
        name: ledger-commit-locus
        entry: {_RECORDER}
        language: system
        pass_filenames: false
        always_run: true
        stages: [post-commit]
"""


def _pre_commit_command() -> list[str] | None:
    """Return a runnable pre-commit, or None. pre-commit is not a gzkit dependency."""
    candidates = [["pre-commit"]] if shutil.which("pre-commit") not in {None, ""} else []
    if shutil.which("uvx") not in {None, ""}:
        candidates.append(["uvx", "--offline", "pre-commit"])
    for command in candidates:
        try:
            probe = subprocess.run(  # noqa: S603 — argv this test builds, list form
                [*command, "--version"],
                capture_output=True,
                text=True,
                errors="replace",
                check=False,
                timeout=60,
            )
        except OSError, subprocess.SubprocessError:
            continue
        if probe.returncode == 0:
            return command
    return None


_PRE_COMMIT = _pre_commit_command()


class _Repo:
    """A throwaway repository with pre-commit installed for post-commit."""

    def __init__(self, config: str, *hook_types: str) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="gzkit-1092-"))
        # pre-commit's store stays out of the operator's cache.
        self.base_env = {
            **os.environ,
            "PRE_COMMIT_HOME": str(self.root.parent / f"{self.root.name}-pc-home"),
        }
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "g0@users.noreply.github.com")
        self.git("config", "user.name", "g0")
        (self.root / ".gzkit").mkdir()
        (self.root / _LEDGER).write_text("", encoding="utf-8")
        (self.root / ".pre-commit-config.yaml").write_text(config, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        self.pre_commit_install("post-commit", *hook_types)

    def pre_commit_install(self, *hook_types: str) -> None:
        """Run `pre-commit install` for each hook type, as a user does."""
        assert _PRE_COMMIT is not None
        subprocess.run(  # noqa: S603 — argv this test builds, list form
            [*_PRE_COMMIT, "install", *(p for kind in hook_types for p in ("--hook-type", kind))],
            cwd=self.root,
            env=_isolated_git_env(self.base_env),
            check=True,
            capture_output=True,
        )

    @property
    def hooks_dir(self) -> Path:
        return self.root / ".git" / "hooks"

    def git(self, *args: str) -> str:
        return subprocess.run(  # noqa: S603 — git argv this test builds
            ["git", *args],
            cwd=self.root,
            env=_isolated_git_env(self.base_env),
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        ).stdout

    def session_appends_unstaged_row(self) -> None:
        with (self.root / _LEDGER).open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(_SESSION_ROW, separators=(",", ":")) + "\n")

    def partial_stage_commit_of_brief(self) -> str:
        """The bypass: a plain write, then a commit that stages only the brief."""
        target = self.root / _BRIEF
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("edited by sed\n", encoding="utf-8")
        self.git("add", _BRIEF)
        self.git("commit", "-qm", "brief edit")
        return self.git("rev-parse", "HEAD").strip()

    def rows(self) -> list[dict[str, Any]]:
        text = (self.root / _LEDGER).read_text(encoding="utf-8")
        return [json.loads(line) for line in text.splitlines() if line.strip()]

    def commit_locus_rows(self, sha: str) -> list[dict[str, Any]]:
        return [
            r
            for r in self.rows()
            if r.get("event") == "artifact_edited"
            and r.get("path") == _BRIEF
            and r.get("commit") == sha
        ]


@unittest.skipIf(_PRE_COMMIT is None, "pre-commit is not runnable here (not a gzkit dependency)")
class RecorderSurvivesPreCommitStash(unittest.TestCase):
    """Acceptance for GHI #1092, driven through a real pre-commit."""

    def test_row_persists_alongside_unstaged_session_rows(self) -> None:
        repo = _Repo(_NO_POST_COMMIT_HOOKS)
        install_recorder_hook(repo.hooks_dir, command=_RECORDER)
        repo.session_appends_unstaged_row()

        sha = repo.partial_stage_commit_of_brief()

        self.assertEqual(len(repo.commit_locus_rows(sha)), 1, repo.rows())
        self.assertIn(_SESSION_ROW, repo.rows(), "the session's unstaged row must survive too")

    def test_clean_ledger_records_exactly_one_row(self) -> None:
        repo = _Repo(_NO_POST_COMMIT_HOOKS)
        install_recorder_hook(repo.hooks_dir, command=_RECORDER)

        sha = repo.partial_stage_commit_of_brief()

        self.assertEqual(len(repo.commit_locus_rows(sha)), 1, repo.rows())

    def test_fixture_reproduces_the_loss_under_the_old_wiring(self) -> None:
        """Control: the same commit through a pre-commit post-commit hook loses its row.

        Without this, a fixture that stopped provoking the stash conflict would
        let the acceptance tests pass on a mechanism nobody exercised.
        """
        repo = _Repo(_OLD_WIRING)
        repo.session_appends_unstaged_row()

        sha = repo.partial_stage_commit_of_brief()

        self.assertEqual(repo.commit_locus_rows(sha), [], repo.rows())
        self.assertIn(_SESSION_ROW, repo.rows())


@unittest.skipIf(_PRE_COMMIT is None, "pre-commit is not runnable here (not a gzkit dependency)")
class SessionThroughPreCommit(unittest.TestCase):
    """REQ-0038 criterion 1, where pre-commit holds the hook that marks the maker."""

    @covers("REQ-0038-outside-change-session-from-git")
    def test_a_commit_through_pre_commit_is_booked_with_its_session(self) -> None:
        repo = _Repo("repos: []\n", MAKING_HOOK_NAME)
        repo.base_env["CLAUDE_CODE_SESSION_ID"] = "s-7"
        install_recorder_hook(repo.hooks_dir, command=_RECORDER)
        self.assertTrue((repo.hooks_dir / f"{MAKING_HOOK_NAME}.legacy").exists())
        self.assertIsNone(recorder_undelivered_reason(repo.hooks_dir))
        sha = repo.partial_stage_commit_of_brief()
        self.assertEqual([r.get("session") for r in repo.commit_locus_rows(sha)], ["s-7"])

    @covers("REQ-0038-outside-change-session-from-git")
    def test_pre_commit_installed_afterwards_still_runs_gzkits_hook(self) -> None:
        """pre-commit moves the hook it finds aside and runs it; it must be able to start it."""
        repo = _Repo("repos: []\n")
        repo.base_env["CLAUDE_CODE_SESSION_ID"] = "s-7"
        install_recorder_hook(repo.hooks_dir, command=_RECORDER)
        repo.pre_commit_install(MAKING_HOOK_NAME)
        self.assertTrue((repo.hooks_dir / f"{MAKING_HOOK_NAME}.legacy").exists())
        sha = repo.partial_stage_commit_of_brief()
        self.assertEqual([r.get("session") for r in repo.commit_locus_rows(sha)], ["s-7"])


class RecorderHookInstallation(unittest.TestCase):
    """``install_recorder_hook`` writes a hook pre-commit will run, and never clobbers."""

    @override
    def setUp(self) -> None:
        self.hooks_dir = Path(tempfile.mkdtemp(prefix="gzkit-1092-hooks-"))
        (self.hooks_dir / STEP_HOOK_NAME).write_text(_SHIM, encoding="utf-8")

    def test_installed_hook_is_executable_and_delivered(self) -> None:
        self.assertIsNotNone(recorder_undelivered_reason(self.hooks_dir))
        install_recorder_hook(self.hooks_dir)
        target = self.hooks_dir / RECORDER_HOOK_NAME
        self.assertTrue(os.access(target, os.X_OK))
        self.assertIsNone(recorder_undelivered_reason(self.hooks_dir))
        (self.hooks_dir / NOTES_HOOK_NAME).unlink()
        self.assertIn(NOTES_HOOK_NAME, recorder_undelivered_reason(self.hooks_dir) or "")

    def test_where_nothing_runs_after_a_commit_the_recorder_does(self) -> None:
        """Without pre-commit's shim, `post-commit.legacy` would be a file nothing runs."""
        root = Path(tempfile.mkdtemp(prefix="gzkit-step-"))
        env = _isolated_git_env({**os.environ, "GIT_CONFIG_GLOBAL": os.devnull})
        subprocess.run(["git", "init", "-q"], cwd=root, env=env, check=True)
        status = install_recorder_hook(root / ".git" / "hooks", command="echo ran > ran #")
        self.assertIn(f"({STEP_HOOK_NAME},", status)
        self.assertIsNone(recorder_undelivered_reason(root / ".git" / "hooks"))
        who = ("-c", "user.name=g0", "-c", "user.email=g0@users.noreply.github.com")
        commit = ["git", *who, "commit", "-q", "--allow-empty", "-m", "x"]
        subprocess.run(commit, cwd=root, env=env, check=True)  # noqa: S603 — a fixed git argv
        self.assertTrue((root / "ran").exists())

    def test_reinstall_is_idempotent(self) -> None:
        install_recorder_hook(self.hooks_dir)
        first = (self.hooks_dir / RECORDER_HOOK_NAME).read_bytes()
        install_recorder_hook(self.hooks_dir)
        self.assertEqual((self.hooks_dir / RECORDER_HOOK_NAME).read_bytes(), first)

    def test_foreign_legacy_hook_is_never_overwritten(self) -> None:
        foreign = "#!/bin/sh\necho someone else's hook\n"
        target = self.hooks_dir / RECORDER_HOOK_NAME
        target.write_text(foreign, encoding="utf-8")
        status = install_recorder_hook(self.hooks_dir)
        self.assertEqual(target.read_text(encoding="utf-8"), foreign)
        self.assertIn("NOT installed", status)
        self.assertIsNotNone(recorder_undelivered_reason(self.hooks_dir))

    @unittest.skipIf(os.name == "nt", "Windows has no exec bit; os.access(X_OK) is always True")
    def test_non_executable_recorder_is_not_delivered(self) -> None:
        """pre-commit skips a legacy hook it cannot execute, so presence is not delivery."""
        install_recorder_hook(self.hooks_dir)
        target = self.hooks_dir / RECORDER_HOOK_NAME
        target.chmod(0o644)
        self.assertIn(RECORDER_HOOK_MARKER, target.read_text(encoding="utf-8"))
        self.assertIsNotNone(recorder_undelivered_reason(self.hooks_dir))


_SHIM = "#!/usr/bin/env bash\n# File generated by pre-commit: https://pre-commit.com\n"
_DECLARES_POST_COMMIT = """\
default_install_hook_types: [pre-push, post-commit]
repos:
  - repo: local
    hooks:
      - id: gz-check-pre-push
        name: gz check
        entry: uv run gz check
        language: system
        pass_filenames: false
        stages: [pre-push]
"""


class InitDeliversWhatTheAuditChecks(unittest.TestCase):
    """``gz init`` installs the recorder; the delivery audit reports when it is missing."""

    def _worktree(self, config: str) -> Path:
        root = Path(tempfile.mkdtemp(prefix="gzkit-1092-init-"))
        hooks = root / ".git" / "hooks"
        hooks.mkdir(parents=True)
        (root / ".pre-commit-config.yaml").write_text(config, encoding="utf-8")
        for hook_type in ("pre-push", "post-commit"):
            (hooks / hook_type).write_text(_SHIM, encoding="utf-8")
        return root

    def _advisories(self, root: Path) -> list[str]:
        from unittest import mock

        from gzkit.governance.trust_audits.session_green_gate import audit_session_green_gate

        seen: list[str] = []
        with mock.patch(
            "gzkit.governance.trust_audits.session_green_gate.emit_advisory", seen.append
        ):
            errors = audit_session_green_gate(root, check_delivery=True)
        self.assertEqual(errors, [])
        return seen

    def test_missing_recorder_is_reported_with_its_recovery(self) -> None:
        root = self._worktree(_DECLARES_POST_COMMIT)
        advisories = self._advisories(root)
        self.assertEqual(len(advisories), 1, advisories)
        self.assertIn("commit-locus recorder is not installed", advisories[0])
        self.assertIn("gzkit.hooks.commit_ledger --install", advisories[0])

    def test_missing_recorder_is_reported_from_a_linked_worktree(self) -> None:
        """Its `.git` is a file, and its hooks are those of the repository it is linked to."""
        root = Path(tempfile.mkdtemp(prefix="gzkit-linked-")) / "main"
        root.mkdir()
        env = _isolated_git_env({**os.environ, "GIT_CONFIG_GLOBAL": os.devnull})
        who = ("-c", "user.name=g0", "-c", "user.email=g0@users.noreply.github.com")
        (root / ".pre-commit-config.yaml").write_text(_DECLARES_POST_COMMIT, encoding="utf-8")
        linked = root.with_name("linked")
        for args in (
            ("init", "-q"),
            ("add", "-A"),
            ("commit", "-q", "-m", "x"),
            ("worktree", "add", "-q", "-b", "linked", str(linked)),
        ):
            subprocess.run(["git", *who, *args], cwd=root, env=env, check=True)  # noqa: S603 — a fixed git argv
        hooks = root / ".git" / "hooks"
        for hook_type in ("pre-push", "post-commit"):
            (hooks / hook_type).write_text(_SHIM, encoding="utf-8")
        self.assertIn("commit-locus recorder is not installed", " ".join(self._advisories(linked)))
        install_recorder_hook(hooks)
        self.assertEqual(self._advisories(linked), [])
        (hooks / "post-commit").unlink()
        self.assertIn("gzkit.hooks.commit_ledger --install", " ".join(self._advisories(linked)))

    def test_hooks_a_config_include_moves_are_looked_for_where_git_looks(self) -> None:
        """The recorder in `.git/hooks` is one that Git does not run."""
        root = self._worktree(_DECLARES_POST_COMMIT)
        env = _isolated_git_env({**os.environ, "GIT_CONFIG_GLOBAL": os.devnull})
        subprocess.run(["git", "init", "-q"], cwd=root, env=env, check=True)
        install_recorder_hook(root / ".git" / "hooks")
        self.assertEqual(self._advisories(root), [])
        elsewhere = root / "other-hooks"
        elsewhere.mkdir()
        for hook_type in ("pre-push", "post-commit"):
            (elsewhere / hook_type).write_text(_SHIM, encoding="utf-8")
        (root / "moved.config").write_text("[core]\n\thooksPath = other-hooks\n", encoding="utf-8")
        args = ["git", "config", "include.path", "../moved.config"]
        subprocess.run(args, cwd=root, env=env, check=True)  # noqa: S603 — a fixed git argv
        self.assertIn("commit-locus recorder is not installed", " ".join(self._advisories(root)))

    def test_init_installs_the_recorder_the_audit_then_accepts(self) -> None:
        from gzkit.commands.init_cmd import _install_commit_locus_recorder

        root = self._worktree(_DECLARES_POST_COMMIT)
        status = _install_commit_locus_recorder(root)
        self.assertIn("Installed", status or "")
        self.assertEqual(self._advisories(root), [])

    def test_the_advised_recovery_installs_what_the_audit_checks(self) -> None:
        """The advisory's recovery command must actually clear the advisory."""
        root = self._worktree(_DECLARES_POST_COMMIT)
        subprocess.run(["git", "init", "-q"], cwd=root, env=_isolated_git_env(), check=True)
        result = subprocess.run(
            [sys.executable, "-m", "gzkit.hooks.commit_ledger", "--install"],
            cwd=root,
            env=_isolated_git_env(),
            capture_output=True,
            text=True,
            errors="replace",
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self._advisories(root), [])

    def test_init_installs_nothing_when_post_commit_is_not_declared(self) -> None:
        from gzkit.commands.init_cmd import _install_commit_locus_recorder

        root = self._worktree(_DECLARES_POST_COMMIT.replace(", post-commit", ""))
        self.assertIsNone(_install_commit_locus_recorder(root))
        self.assertFalse((root / ".git" / "hooks" / RECORDER_HOOK_NAME).exists())


if __name__ == "__main__":
    unittest.main()
