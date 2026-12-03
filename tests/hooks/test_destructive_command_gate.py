"""GHI #1423 — a shell command that destroys what git cannot restore is refused.

The closure contract's acceptance evidence, as tests: every destructive form outside a temp
root is refused, the same forms inside a temp root and the ordinary commands beside them are
admitted, and the reading follows the shell far enough (``cd``, subshells, variables,
substitutions, wrappers, nested shells, heredocs) that the refusal cannot be walked around
by the obvious shapes. Nothing here runs a command: the gate is a pure function of the string.
"""

import json
import os
import shlex
import tempfile
import unittest
from pathlib import Path
from typing import override
from unittest import mock

from gzkit.enforcement import production_enforcement_registry, run_meta_validator
from gzkit.hooks.codex import hook_output
from gzkit.hooks.destructive_command_claims import (
    ADMIT_CLAIM_ID,
    REFUSE_CLAIM_ID,
    admitted_commands,
    refused_commands,
)
from gzkit.hooks.destructive_command_gate import decide, destructive_reason, temp_roots

_GATE = "gzkit.hooks.destructive_command_gate:decide"


def _q(path: Path | str) -> str:
    return shlex.quote(Path(path).as_posix())


class _Fixture(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="gz-destructive-test-")
        self.addCleanup(self._tmp.cleanup)
        self.inside = Path(os.path.realpath(self._tmp.name))
        # A path outside every temp root that nothing here ever touches.
        self.outside = Path.home() / "gz-destructive-test-never-created"
        self.repo = self.outside / "repo"

    def refused(self, command: str, cwd: Path | None = None) -> None:
        reason = destructive_reason(command, cwd if cwd is not None else self.repo)
        self.assertIsNotNone(reason, f"admitted: {command}")

    def admitted(self, command: str, cwd: Path | None = None) -> None:
        reason = destructive_reason(command, cwd if cwd is not None else self.repo)
        self.assertIsNone(reason, f"refused ({reason}): {command}")


class TestRecursiveDeletion(_Fixture):
    def test_every_recursive_flag_shape_outside_temp_is_refused(self):
        for flags in ("-rf", "-fr", "-r", "-R", "-Rf", "-rfv", "--recursive", "-r -f"):
            with self.subTest(flags=flags):
                self.refused(f"rm {flags} {_q(self.outside / 'x')}")

    def test_relative_and_home_targets_resolve_outside_temp(self):
        for target in (".", "*", "../x", "~", "~/gz-x"):
            with self.subTest(target=target):
                self.refused(f"rm -rf {target}")

    def test_a_temp_root_itself_is_refused_only_its_contents_are_temp(self):
        for root in temp_roots():
            with self.subTest(root=root):
                self.refused(f"rm -rf {_q(root)}")

    def test_dotdot_escape_from_temp_is_refused(self):
        self.refused(f"rm -rf {_q(self.inside)}/../../../gz-x")

    def test_inside_temp_is_admitted(self):
        self.admitted(f"rm -rf {_q(self.inside / 'build')}")
        self.admitted(f"rm -rf {_q(self.inside)}/*")

    def test_a_non_recursive_rm_is_not_this_gates_business(self):
        self.admitted(f"rm {_q(self.outside / 'file.txt')}")
        self.admitted("rm -f stale.lock")

    def test_end_of_options_makes_a_dash_word_a_target(self):
        self.refused("rm -rf -- -weird")

    def test_a_redirection_is_not_read_as_a_target(self):
        self.admitted(f"rm -rf {_q(self.inside / 'x')} 2>/dev/null")
        self.admitted(f"rm -rf {_q(self.inside / 'x')} > {_q(self.inside / 'log')} 2>&1")

    def test_find_that_deletes_is_judged_by_its_start_paths(self):
        self.refused(f"find {_q(self.outside)} -name '*.pyc' -delete")
        self.refused(f"find {_q(self.outside)} -type d -exec rm -rf {{}} +")
        self.refused("find . -delete")
        self.admitted(f"find {_q(self.inside)} -delete")
        self.admitted(f"find {_q(self.outside)} -name '*.pyc'")


class TestReadingFollowsTheShell(_Fixture):
    def test_cd_into_temp_admits_a_relative_target_and_cd_out_refuses_it(self):
        self.admitted(f"cd {_q(self.inside)} && rm -rf build")
        self.refused(f"cd {_q(self.inside)} && cd .. && cd .. && rm -rf build")

    def test_a_subshell_cd_does_not_leak_out(self):
        self.refused(f"(cd {_q(self.inside)}); rm -rf build")
        # A compound command carries no state (round 3): even an in-temp relative delete
        # inside a subshell is refused; an absolute path is admitted.
        self.refused(f"(cd {_q(self.inside)} && rm -rf build)")
        self.admitted(f"(cd {_q(self.inside)} && rm -rf {_q(self.inside / 'build')})")

    def test_an_unknown_directory_makes_a_relative_target_unknown(self):
        self.refused("cd - && rm -rf build")
        self.refused("cd $GZ_SURELY_UNSET_VARIABLE_1423 && rm -rf build")

    def test_an_unset_variable_is_refused_not_guessed(self):
        self.refused('rm -rf "$GZ_SURELY_UNSET_VARIABLE_1423/"')

    def test_a_known_variable_is_expanded(self):
        with mock.patch.dict(os.environ, {"GZ_TEST_TARGET": self.inside.as_posix()}):
            self.admitted('rm -rf "$GZ_TEST_TARGET/x"')
            self.admitted('rm -rf "${GZ_TEST_TARGET}/x"')
        self.admitted(f'D={_q(self.inside)}; rm -rf "$D/x"')
        self.admitted(f'export D={_q(self.inside)} && rm -rf "$D/x"')
        self.refused(f'D={_q(self.outside)}; rm -rf "$D/x"')

    def test_mktemp_is_the_one_substitution_whose_value_is_known(self):
        self.admitted('D=$(mktemp -d); rm -rf "$D"')
        self.admitted("rm -rf `mktemp -d`")
        self.refused("rm -rf $(pwd)")
        self.refused(f"rm -rf $(mktemp -d {_q(self.outside)}/XXXX)")

    def test_a_deletion_inside_a_substitution_is_read(self):
        self.refused(f"echo $(rm -rf {_q(self.outside)})")
        self.refused(f"echo `rm -rf {_q(self.outside)}`")

    def test_every_statement_and_pipeline_stage_is_read(self):
        for joiner in (";", "&&", "||", "&", "|", "\n"):
            with self.subTest(joiner=repr(joiner)):
                self.refused(f"echo ok {joiner} rm -rf {_q(self.outside)}")

    def test_wrappers_are_seen_through(self):
        for wrapper in (
            "sudo",
            "sudo -u root",
            "env",
            "env FOO=1",
            "FOO=1",
            "nohup",
            "time",
            "nice -n 5",
            "command",
            "exec",
            "uv run",
        ):
            with self.subTest(wrapper=wrapper):
                self.refused(f"{wrapper} rm -rf {_q(self.outside)}")

    def test_a_case_arm_terminator_ends_the_command(self):
        self.admitted(f"case x in x) rm -rf {_q(self.inside / 'x')};; esac")
        self.refused(f"case x in x) rm -rf {_q(self.outside)};; esac")

    def test_xargs_targets_arrive_on_stdin_and_are_unknown(self):
        self.refused(f"echo {_q(self.inside)} | xargs rm -rf")

    def test_nested_shells_and_eval_are_read(self):
        inner = f"rm -rf {_q(self.outside)}"
        for shell in ("bash", "sh", "zsh"):
            with self.subTest(shell=shell):
                self.refused(f"{shell} -c {shlex.quote(inner)}")
        self.refused(f"bash -lc {shlex.quote(inner)}")
        self.refused(f"eval {inner}")

    def test_an_absolute_program_path_is_still_rm(self):
        self.refused(f"/bin/rm -rf {_q(self.outside)}")

    def test_text_that_only_mentions_a_deletion_is_admitted(self):
        self.admitted(f"git commit -m {shlex.quote('rm -rf / was the incident')}")
        self.admitted(f"echo 'rm -rf {self.outside.as_posix()}'")
        self.admitted(f"cat <<'EOF' > notes.md\nrm -rf {self.outside.as_posix()}\nEOF")
        self.admitted("cat <<EOF\ngit push --force\nEOF\necho done")

    def test_a_command_after_a_heredoc_is_still_read(self):
        self.refused(f"cat <<'EOF' > notes.md\nbody\nEOF\nrm -rf {_q(self.outside)}")

    def test_an_unparseable_command_is_left_to_the_shell(self):
        self.admitted(f"rm -rf {_q(self.outside)} 'unterminated")


class TestReviewCounterexamples(_Fixture):
    """The forms GHI #1423's independent review found admitted, each a false admit."""

    def test_a_child_shells_state_does_not_reach_the_parent(self):
        """GHI #1423 review B1: a nested shell, a background job, a pipeline stage and a
        subshell each run in a child; its cd or assignment never moves the parent."""
        inside = _q(self.inside)
        for command in (
            f"bash -c 'cd {inside}' && rm -rf build",
            f"cd {inside} & rm -rf build",
            f"cd {inside} | true; rm -rf build",
            f"true | cd {inside}; rm -rf build",
            f"sh -c 'D={inside}'; rm -rf \"$D\"/x",
            f'(D={inside}); rm -rf "$D"/x',
        ):
            with self.subTest(command=command):
                self.refused(command)

    def test_a_reserved_word_does_not_hide_the_command_after_it(self):
        """GHI #1423 review B2: if/then/else/do/while/until, a brace group and `!`."""
        target = _q(self.outside)
        for command in (
            f"if [ -d x ]; then rm -rf {target}; fi",
            f"if false; then :; else rm -rf {target}; fi",
            f"for d in a b; do rm -rf {target}; done",
            f"while rm -rf {target}; do :; done",
            f"until false; do rm -rf {target}; done",
            f"{{ rm -rf {target}; }}",
            f"! rm -rf {target}",
        ):
            with self.subTest(command=command):
                self.refused(command)
        self.admitted(f"if true; then rm -rf {_q(self.inside / 'x')}; fi")

    def test_a_here_string_is_not_a_heredoc(self):
        self.refused(f"cat <<< hello\nrm -rf {_q(self.outside)}")

    def test_a_single_quote_inside_double_quotes_does_not_hide_a_substitution(self):
        self.refused(f'echo "it\'s $(rm -rf {_q(self.outside)})"')

    def test_pushd_and_popd_move_the_directory(self):
        self.refused(f"cd {_q(self.inside)} && pushd ~ && rm -rf proj")
        self.admitted(f"pushd {_q(self.inside)} && rm -rf proj")
        self.refused(f"cd {_q(self.inside)} && popd && rm -rf proj")


class TestReviewRoundTwo(_Fixture):
    """GHI #1423 review round 2: the child-shell class (B1) beyond its first members."""

    def test_a_background_and_list_runs_wholly_in_a_child(self):
        inside = _q(self.inside)
        self.refused(f"cd {inside} && sleep 1 & rm -rf build")
        self.refused(f'D={inside} && true & rm -rf "$D"/x')
        self.refused(f"cd {inside} && rm -rf build &")
        self.admitted(f"rm -rf {_q(self.inside / 'build')} &")

    def test_a_dash_c_child_receives_only_exported_variables(self):
        inside = _q(self.inside)
        # A -c child knows no variable (round 3): sudo and env -i reset the environment,
        # so neither an unexported, an exported nor a prefix variable is trusted there.
        self.refused(f"D={inside}; bash -c 'rm -rf \"$D\"/x'")
        self.refused(f"export D={inside}; bash -c 'rm -rf \"$D\"/x'")
        self.refused(f"D={inside} bash -c 'rm -rf \"$D\"/x'")
        self.admitted(f"bash -c 'rm -rf {_q(self.inside / 'x')}'")

    def test_an_unterminated_heredoc_marker_drops_nothing(self):
        self.refused(f"echo $((1<<n))\nrm -rf {_q(self.outside)}")

    def test_an_unquoted_heredoc_body_runs_its_substitutions(self):
        self.refused(f"cat <<EOF\n$(rm -rf {_q(self.outside)})\nEOF")
        self.admitted(f"cat <<'EOF'\n$(rm -rf {_q(self.outside)})\nEOF")

    def test_an_escaped_quote_opens_nothing(self):
        self.refused(f"echo \\' $(rm -rf {_q(self.outside)})")

    def test_coproc_does_not_hide_its_command(self):
        self.refused(f"coproc rm -rf {_q(self.outside)}")


class TestReviewRoundThree(_Fixture):
    """GHI #1423 review round 3: state is trusted only where bash certainly carries it."""

    def test_a_group_in_the_background_or_a_pipeline_moves_nothing(self):
        inside = _q(self.inside)
        for command in (
            f"{{ cd {inside}; }} & rm -rf build",
            f"{{ cd {inside}; }} | cat; rm -rf build",
            f'{{ D={inside}; }} & rm -rf "$D"/x',
            f"if true; then cd {inside}; fi; rm -rf build",
        ):
            with self.subTest(command=command):
                self.refused(command)

    def test_sudo_and_env_reset_reach_no_variable_into_a_child(self):
        inside = _q(self.inside)
        self.refused(f"export D={inside}; sudo bash -c 'rm -rf \"$D\"/x'")
        self.refused(f"export D={inside}; env -i bash -c 'rm -rf \"$D\"/x'")

    def test_a_cd_that_may_have_failed_is_not_trusted(self):
        inside = _q(self.inside)
        for command in (
            f"cd {inside}; rm -rf build",
            f"cd {inside} || true; rm -rf build",
            f"true || cd {inside} && rm -rf build",
            f"false && cd {inside}; rm -rf build",
            f"cd {inside} && true; rm -rf build",
        ):
            with self.subTest(command=command):
                self.refused(command)
        self.admitted(f"cd {inside} && rm -rf build")
        self.admitted(f"cd {inside} && true && rm -rf build")

    def test_a_conditional_assignment_is_not_trusted(self):
        inside = _q(self.inside)
        self.refused(f'false && D={inside}; rm -rf "$D"/x')
        self.admitted(f'D={inside}; rm -rf "$D"/x')
        self.admitted(f'true && D={inside} && rm -rf "$D"/x')

    def test_a_heredoc_marker_inside_quotes_strips_nothing(self):
        self.refused(f'echo "<<EOF"\nrm -rf {_q(self.outside)}\nEOF')


class TestReviewRoundFour(_Fixture):
    """GHI #1423 review round 4: no command the reading does not model keeps a stale value."""

    def test_a_wrapper_that_changes_directory_leaves_the_target_unknown(self):
        inside = _q(self.inside)
        for wrapper in (
            "env -C ~/proj",
            "env --chdir=~/proj",
            "env --chdir ~/proj",
            "sudo -D ~/proj",
        ):
            with self.subTest(wrapper=wrapper):
                self.refused(f"cd {inside} && {wrapper} rm -rf build")
        self.admitted(f"env -C ~/proj rm -rf {_q(self.inside / 'build')}")

    def test_a_builtin_that_can_change_state_makes_all_state_unknown(self):
        inside = _q(self.inside)
        for builtin in (
            "unset D",
            "read D < /dev/null",
            "source ./env.sh",
            ". ./env.sh",
            "printf -v D %s x",
            "mapfile D < /dev/null",
            "readarray D < /dev/null",
            "let D=1",
            "getopts ab D",
            "declare -n D=OTHER",
        ):
            with self.subTest(builtin=builtin):
                self.refused(f'D={inside}; {builtin}; rm -rf "$D"/x')
        self.refused(f"cd {inside} && source ./env.sh && rm -rf build")
        self.admitted(f'D={inside}; printf "%s" x; rm -rf "$D"/x')

    def test_an_environment_fallback_is_not_trusted_after_state_is_lost(self):
        with mock.patch.dict(os.environ, {"GZ_TEST_TARGET": self.inside.as_posix()}):
            self.refused('unset GZ_TEST_TARGET; rm -rf "$GZ_TEST_TARGET"/x')

    def test_pwd_and_oldpwd_never_fall_back_to_the_hooks_own_environment(self):
        inside = _q(self.inside)
        with mock.patch.dict(
            os.environ, {"PWD": self.inside.as_posix(), "OLDPWD": self.inside.as_posix()}
        ):
            self.refused(f'cd {inside}; rm -rf "$PWD"/x')
            self.refused('rm -rf "$OLDPWD"/x')
        self.admitted(f'cd {inside} && rm -rf "$PWD"/x')

    def test_cdpath_makes_a_relative_cd_unknown(self):
        with mock.patch.dict(os.environ, {"CDPATH": self.outside.as_posix()}):
            self.refused("cd build && rm -rf x", cwd=self.inside)
        self.refused(f"CDPATH={_q(self.outside)}; cd build && rm -rf x", cwd=self.inside)


class TestReviewRoundFive(_Fixture):
    """GHI #1423 review round 5: no wrapper parse, known or not, hides the command."""

    def test_a_bundled_valued_option_does_not_hide_the_command(self):
        target = _q(self.outside)
        for command in (
            f"sudo -nu root rm -rf {target}",
            f"env -iC {_q(self.inside)} rm -rf {target}",
            "echo x | xargs -0n 1 rm -rf",
        ):
            with self.subTest(command=command):
                self.refused(command)

    def test_a_misparsed_wrapper_does_not_hide_a_nested_shell(self):
        target = _q(self.outside)
        self.refused(f"sudo -nu root bash -c 'rm -rf {target}'")
        self.refused(f"timeout 30 sh -c 'rm -rf {target}'")
        self.refused(f"timeout 30 eval rm -rf {target}")

    def test_a_bundled_directory_flag_moves_the_command(self):
        self.refused(f"cd {_q(self.inside)} && env -iC ~/proj rm -rf build")

    def test_an_unknown_wrapper_does_not_hide_the_command(self):
        target = _q(self.outside)
        for wrapper in ("timeout 30", "setsid", "ionice -c3", "stdbuf -oL", "flock /tmp/l"):
            with self.subTest(wrapper=wrapper):
                self.refused(f"{wrapper} rm -rf {target}")
        self.admitted(f"timeout 30 rm -rf {_q(self.inside / 'x')}")

    def test_a_mention_as_an_argument_is_read_as_the_command(self):
        """The price of finding the command anywhere: a bare mention reads as one.

        A quoted string is one word, so a commit message or a grep pattern is unaffected.
        """
        self.refused("echo rm -rf build")
        self.admitted(f"git commit -m {shlex.quote('rm -rf build')}")
        self.admitted("grep -rn 'rm -rf' .")

    def test_pushd_that_does_not_simply_change_directory_leaves_it_unknown(self):
        inside = _q(self.inside)
        self.refused(f"pushd -n {inside} && rm -rf build")
        self.refused(f"cd {inside} && pushd +1 && rm -rf build")


class TestReviewRoundSix(_Fixture):
    """GHI #1423 review round 6: a misread wrapper value cannot take the command's place."""

    def test_a_bundled_valued_option_consumes_its_value(self):
        target = _q(self.outside)
        for command in (
            f"sudo -Hu git rm -rf {target}",
            f"sudo -uroot rm -rf {target}",
            f"env -iC ~/find rm -rf {target}",
        ):
            with self.subTest(command=command):
                self.refused(command)

    def test_behind_an_unknown_wrapper_every_candidate_is_read(self):
        target = _q(self.outside)
        for command in (
            f"flock /var/lock/git rm -rf {target}",
            f"runuser -u git -- rm -rf {target}",
        ):
            with self.subTest(command=command):
                self.refused(command)

    def test_git_rm_is_git_and_the_price_behind_an_unknown_wrapper(self):
        self.admitted("git rm -r --cached build")
        self.admitted("sudo git rm -r --cached build")
        # The price: behind a wrapper the gate does not know, `rm` is read too.
        self.refused("timeout 30 git rm -r --cached build")


class TestEveryGuardIsDriven(_Fixture):
    """GHI #1423 falsifiability: each guard below has a case only it decides.

    `gz arb red` reverted each guard of the first fix and these behaviours still passed,
    so nothing could fail on them. Each case here holds the cwd or environment that makes
    the guard the only thing between the command and the wrong verdict.
    """

    @unittest.skipIf(os.name == "nt", "the shared POSIX temp root exists off Windows only")
    def test_slash_tmp_is_a_temp_root_where_the_scratchpad_lives(self):
        self.admitted("rm -rf /tmp/gz-destructive-test-scratch/x")
        self.refused("rm -rf /tmp")

    def test_a_tilde_expands_to_the_home_it_names(self):
        with mock.patch.dict(os.environ, {"HOME": self.inside.as_posix()}):
            self.admitted("rm -rf ~/x")

    def test_an_unresolved_variable_is_refused_even_from_inside_temp(self):
        self.refused('rm -rf "$GZ_SURELY_UNSET_VARIABLE_1423"/x', cwd=self.inside)

    def test_an_unknown_substitution_is_refused_even_from_inside_temp(self):
        self.refused("rm -rf $(pwd)/x", cwd=self.inside)

    def test_an_unclosed_substitution_is_left_to_the_shell(self):
        self.admitted(f"rm -rf {_q(self.outside)} $(echo")

    def test_find_leading_options_are_not_start_paths(self):
        self.admitted(f"find -L {_q(self.inside / 'x')} -delete")

    def test_find_keeps_its_own_parens(self):
        self.refused(f"find {_q(self.outside)} \\( -name a -o -name b \\) -delete")
        self.admitted(f"find {_q(self.inside)} \\( -name a \\) -delete")

    def test_a_git_clean_that_is_not_forced_deletes_nothing(self):
        self.admitted("git clean -d")
        self.admitted("git clean -x")

    def test_git_clean_in_an_unknown_directory_is_refused(self):
        self.refused('git -C "$GZ_SURELY_UNSET_VARIABLE_1423" clean -fd', cwd=self.inside)

    def test_git_with_no_subcommand_is_admitted(self):
        self.admitted(f"git -C {_q(self.outside)}")
        self.admitted("git")

    def test_a_bare_cd_goes_home(self):
        with mock.patch.dict(os.environ, {"HOME": self.inside.as_posix()}):
            self.admitted("cd && rm -rf x")


class TestFinalWitnessSurvivors(_Fixture):
    """GHI #1423: guards the falsifiability run over the whole fix showed no test drove.

    Receipt arb-red-commit-24a115f0279a-12a68c1ea37546f0a7d13e25cbb75d57. Each case below
    is decided by exactly one of those guards; the run's equivalent survivors (a trailing
    `return None` and the like) are disclosed on the issue, not tested.
    """

    def test_an_escaped_substitution_in_a_heredoc_body_is_literal(self):
        self.admitted(f"cat <<EOF\n\\$(rm -rf {_q(self.outside)})\nEOF")

    def test_a_substitution_inside_single_quotes_is_literal(self):
        self.admitted(f"echo 'see $(rm -rf {_q(self.outside)})'")

    def test_an_escaped_substitution_inside_double_quotes_is_literal(self):
        self.admitted(f'echo "\\$(rm -rf {_q(self.outside)})"')

    def test_a_loop_head_does_not_hide_the_read_that_changes_state(self):
        # A compound command already forgets its own assignments; what the loop head would
        # hide is the read overwriting a variable the reading inherits from the environment.
        with mock.patch.dict(os.environ, {"GZ_TEST_TARGET": self.inside.as_posix()}):
            self.refused('while read GZ_TEST_TARGET; do rm -rf "$GZ_TEST_TARGET"/x; done')

    def test_nested_wrappers_do_not_hide_a_state_builtin(self):
        self.refused(f'D={_q(self.inside)}; command builtin unset D; rm -rf "$D"/x')

    def test_a_known_wrappers_options_do_not_count_as_an_unknown_wrapper(self):
        self.admitted("nice -n 5 rm -rf build", cwd=self.inside)
        self.admitted("env -i rm -rf build", cwd=self.inside)

    def test_an_absolute_cd_is_not_searched_on_cdpath(self):
        with mock.patch.dict(os.environ, {"CDPATH": self.outside.as_posix()}):
            self.admitted(f"cd {_q(self.inside)} && rm -rf build")

    def test_an_export_cannot_fail_so_its_value_survives_a_semicolon(self):
        self.admitted(f'export D={_q(self.inside)}; rm -rf "$D"/x')

    def test_the_codex_adapter_still_runs_the_verifier_pipe_gate(self):
        output = hook_output(
            {
                "hook_event_name": "PreToolUse",
                "tool_name": "Bash",
                "tool_input": {"command": "uv run -m unittest -q | tail -5"},
                "cwd": self.inside.as_posix(),
            }
        )
        self.assertIn("hookSpecificOutput", output, "the piped verifier was not denied")
        self.assertEqual(output["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertNotIn("GHI #1423", json.dumps(output))


class TestHomeIsTheShellsHome(_Fixture):
    """GHI #1423 reopened: `~` and a bare `cd` read the shell's `HOME`, as bash does.

    Python's `expanduser` reads `USERPROFILE` on Windows and never sees a `HOME` the
    command itself assigns, so either way the gate could read a different home than bash.
    """

    def test_a_tilde_follows_a_home_the_command_assigns(self):
        with mock.patch.dict(os.environ, {"HOME": self.inside.as_posix()}):
            self.refused(f"HOME={_q(self.outside)}; rm -rf ~/x")

    def test_a_bare_cd_follows_a_home_the_command_assigns(self):
        with mock.patch.dict(os.environ, {"HOME": self.outside.as_posix()}):
            self.admitted(f"HOME={_q(self.inside)}; cd && rm -rf build")


class TestTildeIsAClosedTable(_Fixture):
    """GHI #1423 second reopening: the reading knows `~`, `~/` and `~+`, and nothing else.

    `~-` is OLDPWD and `~N` the directory stack, which the gate does not follow, and
    `expanduser` raised on them, so the hook crashed with exit 1, which the harness admits.
    """

    def test_oldpwd_and_the_directory_stack_are_unknowable(self):
        for command in (
            f"cd {_q(self.inside)} && rm -rf ~-",
            f"cd {_q(self.inside)} && cd ~- && rm -rf build",
            f"cd {_q(self.inside)} && rm -rf ~1/x",
        ):
            with self.subTest(command=command):
                self.refused(command)

    def test_a_named_users_home_is_unknowable(self):
        self.refused("rm -rf ~gz-no-such-user-1423/x", cwd=self.inside)

    def test_tilde_plus_is_the_working_directory(self):
        self.admitted(f"cd {_q(self.inside)} && rm -rf ~+/x")

    def test_a_tilde_in_an_assignment_expands_when_assigned(self):
        with mock.patch.dict(os.environ, {"HOME": self.outside.as_posix()}):
            self.refused('D=~/proj; rm -rf "$D"', cwd=self.inside)
            self.refused('export D=~/proj; rm -rf "$D"', cwd=self.inside)
            self.refused('D=x:~/proj; rm -rf "$D"', cwd=self.inside)
        with mock.patch.dict(os.environ, {"HOME": self.inside.as_posix()}):
            self.admitted(f'D=~/x; HOME={_q(self.outside)}; rm -rf "$D"')

    def test_a_colon_name_is_searched_on_cdpath_off_windows_too(self):
        with mock.patch.dict(os.environ, {"CDPATH": self.outside.as_posix()}):
            self.refused("cd a:b && rm -rf build", cwd=self.inside)

    def test_an_assigned_pwd_is_what_tilde_plus_and_dollar_pwd_read(self):
        # Bash expands `~+` and `$PWD` from the PWD variable, which an assignment changes
        # and the next `cd` resets; the directory relative paths resolve in does not move.
        for command in (
            f"PWD={_q(self.outside)}; rm -rf ~+",
            f'PWD={_q(self.outside)}; rm -rf "$PWD"',
            f"export PWD={_q(self.outside)}; rm -rf ~+/x",
        ):
            with self.subTest(command=command):
                self.refused(command, cwd=self.inside)
        self.admitted(f"PWD={_q(self.outside)}; cd {_q(self.inside)} && rm -rf ~+/x")
        self.admitted(f"PWD={_q(self.outside)}; rm -rf build", cwd=self.inside)

    def test_a_cd_reads_its_operand_with_the_pwd_assigned_before_it(self):
        # Bash expands `cd "$PWD"` and `cd ~+` before the cd resets PWD.
        for operand in ('"$PWD"', "~+"):
            with self.subTest(operand=operand):
                self.refused(
                    f"PWD={_q(self.outside)}; cd {operand} && rm -rf build", cwd=self.inside
                )

    def test_a_readonly_pwd_outlives_every_cd(self):
        # Checked in bash: with PWD readonly, `cd` still moves and exits 0, but PWD keeps
        # its value, so `~+` and `$PWD` after it name the old directory.
        inside = _q(self.inside)
        for command in (
            f"readonly PWD; cd {inside} && rm -rf ~+/x",
            f'readonly PWD={_q(self.outside)}; cd {inside} && rm -rf "$PWD"/x',
            f"declare -r PWD; cd {inside} && rm -rf ~+/x",
            f"typeset -rx PWD; cd {inside} && rm -rf ~+/x",
            # A pin the reading forgets or loses with all state stays a pin.
            f"true && readonly PWD; cd {inside} && rm -rf ~+/x",
            f"readonly PWD; unset X; cd {inside} && rm -rf ~+/x",
        ):
            with self.subTest(command=command):
                self.refused(command)
        self.admitted(f"readonly D=1; cd {inside} && rm -rf ~+/x")

    def test_a_pwd_reset_bash_may_not_carry_is_unknown(self):
        # A cd in a child shell, after `||`, or in an `&&` chain a `;` ends may leave the
        # assigned PWD standing, so `~+` after it is unknown.
        inside = _q(self.inside)
        for command in (
            f"PWD={_q(self.outside)}; (cd {inside}); rm -rf ~+/x",
            f"PWD={_q(self.outside)}; cd {inside} || true; rm -rf ~+/x",
            f"PWD={_q(self.outside)}; true && cd {inside}; rm -rf ~+/x",
        ):
            with self.subTest(command=command):
                self.refused(command, cwd=self.inside)

    def test_a_reading_the_gate_cannot_finish_is_refused(self):
        target = "gzkit.hooks.destructive_command_gate._read_command"
        with mock.patch(target, side_effect=RuntimeError("unreadable")):
            verdict = decide("Bash", {"command": "ls"}, self.inside)
        self.assertTrue(verdict.blocked)
        # output-contract: guardrail prose for an unread command names what failed and why
        # without claiming the command destroys anything (guardrail-feedback-prose.md).
        self.assertIn("RuntimeError", verdict.reason)
        self.assertNotIn("it destroys state", verdict.reason)
        self.assertIn("Next:", verdict.reason)


@unittest.skipUnless(os.name == "nt", "drive letters are Windows' own path shape")
class TestWindowsPathsBashReadsDifferently(_Fixture):
    """GHI #1423 reopened: Git Bash and Python disagree on paths that lack a drive or a root.

    Git Bash reads `/x` against its own mount table (`/` is the Git install directory),
    while Python reads it on the current drive; `C:x` is relative to a per-drive cwd the
    gate cannot see. Under the gate's over-approximation each is unknowable.
    """

    def test_a_rooted_path_without_a_drive_is_unknowable(self):
        driveless = self.inside.as_posix()[len(self.inside.drive) :]
        self.refused(f"rm -rf {shlex.quote(driveless + '/x')}")
        self.refused(f"cd {shlex.quote(driveless)} && rm -rf build")
        self.admitted(f"rm -rf {_q(self.inside / 'x')}")

    def test_a_drive_without_a_root_is_unknowable(self):
        self.refused(f"rm -rf {self.inside.drive}x", cwd=self.inside)

    def test_a_drive_qualified_cd_is_absolute(self):
        with mock.patch.dict(os.environ, {"CDPATH": self.outside.as_posix()}):
            self.admitted(f"cd {_q(self.inside)} && rm -rf build")


class TestGitClean(_Fixture):
    def test_a_forced_clean_outside_temp_is_refused(self):
        for flags in ("-fdx", "-fd", "-f", "--force -x", "-xdf", "-ffdx"):
            with self.subTest(flags=flags):
                self.refused(f"git clean {flags}")

    def test_dash_upper_c_names_the_directory(self):
        self.refused(f"git -C {_q(self.outside)} clean -fdx", cwd=self.inside)
        self.admitted(f"git -C {_q(self.inside)} clean -fdx")

    def test_inside_temp_and_dry_runs_are_admitted(self):
        self.admitted("git clean -fdx", cwd=self.inside)
        self.admitted("git clean -n -dx")
        self.admitted("git clean --dry-run -fdx")
        self.admitted("git clean -ndx")

    def test_a_pathspec_outside_temp_is_refused(self):
        self.refused(f"git clean -fd {_q(self.outside)}", cwd=self.inside)


class TestGitPush(_Fixture):
    def test_every_history_rewriting_or_deleting_shape_is_refused(self):
        for args in (
            "--force",
            "-f origin main",
            "origin main --force",
            "--force-with-lease",
            "--force-with-lease=main:abc123 origin main",
            "--force-if-includes --force-with-lease origin main",
            "-fu origin main",
            "origin +main",
            "origin +HEAD:main",
            "origin :old-branch",
            "--delete origin old-branch",
            "-d origin old-branch",
            "--mirror",
            "--prune origin",
        ):
            with self.subTest(args=args):
                self.refused(f"git push {args}", cwd=self.inside)

    def test_ordinary_pushes_and_dry_runs_are_admitted(self):
        for args in ("", "origin main", "-u origin main", "--tags", "--force --dry-run", "-fn"):
            with self.subTest(args=args):
                self.admitted(f"git push {args}")

    def test_git_global_options_do_not_hide_the_subcommand(self):
        self.refused(f"git -C {_q(self.repo)} -c core.x=y push --force")
        self.refused("git --no-pager push -f")


class TestDecide(_Fixture):
    def test_only_bash_is_judged(self):
        command = {"command": f"rm -rf {_q(self.outside)}"}
        self.assertTrue(decide("Bash", command, self.repo).blocked)
        self.assertFalse(decide("Grep", command, self.repo).blocked)

    def test_a_refusal_names_what_why_and_next(self):
        reason = decide("Bash", {"command": f"rm -rf {_q(self.outside)}"}, self.repo).reason
        self.assertIn("BLOCKED", reason)
        self.assertIn("GHI #1423", reason)
        self.assertIn("! <command>", reason)

    def test_safe_mode_does_not_lower_it(self):
        with mock.patch("gzkit.mx.alarms.alarms_off", return_value=True):
            self.assertTrue(
                decide("Bash", {"command": f"rm -rf {_q(self.outside)}"}, self.repo).blocked
            )

    def test_codex_shell_tools_are_refused_through_the_same_gate(self):
        for tool_name, key in (("Bash", "command"), ("exec_command", "cmd")):
            with self.subTest(tool_name=tool_name):
                output = hook_output(
                    {
                        "hook_event_name": "PreToolUse",
                        "tool_name": tool_name,
                        "tool_input": {key: f"git push --force origin {self.inside.name}"},
                        "cwd": self.inside.as_posix(),
                    }
                )
                decision = output["hookSpecificOutput"]["permissionDecision"]
                self.assertEqual(decision, "deny")
                self.assertIn("GHI #1423", json.dumps(output))


class TestDestructiveCommandClaims(unittest.TestCase):
    def test_both_claims_name_the_gate_and_pass(self):
        records = {r.claim_id: r for r in production_enforcement_registry()}
        for claim_id in (REFUSE_CLAIM_ID, ADMIT_CLAIM_ID):
            self.assertIn(_GATE, records[claim_id].gate_targets)
        result = run_meta_validator(registry=[records[REFUSE_CLAIM_ID], records[ADMIT_CLAIM_ID]])
        outcomes = {r.claim_id: r.outcome for r in result.claim_results}
        self.assertEqual(outcomes, {REFUSE_CLAIM_ID: "PASS", ADMIT_CLAIM_ID: "PASS"})

    def test_the_controls_agree_with_the_gate_one_command_at_a_time(self):
        root = Path(os.path.realpath(tempfile.gettempdir())) / "gz-claims-probe"
        for command in refused_commands(root):
            with self.subTest(refused=command):
                self.assertIsNotNone(destructive_reason(command, root))
        for command in admitted_commands(root):
            with self.subTest(admitted=command):
                self.assertIsNone(destructive_reason(command, root))


if __name__ == "__main__":
    unittest.main()
