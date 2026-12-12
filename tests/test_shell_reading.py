"""Shell reading: a comment never hides the statements after it.

Contract (`src/gzkit/shell_reading.py`): the shell removes a comment from a
word-initial, unquoted ``#`` up to, not through, its newline, and a newline ends
a statement as ``;`` does. The gates built on this reader must therefore read
every statement a multi-line command runs. Before this was fixed, a comment
line swallowed the rest of the command once its newline had become ``;``, and
the destructive-command and verifier-pipe gates admitted what followed it.
"""

import unittest

from gzkit.dispatch_stamp import names_gz
from gzkit.hooks.destructive_command_gate import decide as decide_destructive
from gzkit.shell_reading import normalize_statement_newlines, tokenize_shell
from gzkit.verifier_pipe_gate import decide as decide_verifier_pipe


def _read(command: str) -> list[str] | None:
    return tokenize_shell(normalize_statement_newlines(command))


class TestCommentsAreRemovedAsTheShellRemovesThem(unittest.TestCase):
    def test_a_comment_line_keeps_the_next_statement(self) -> None:
        tokens = _read("ls\n# note\nmake build")
        self.assertIsNotNone(tokens)
        self.assertIn("make", tokens or [])
        self.assertNotIn("note", tokens or [])

    def test_a_trailing_comment_keeps_the_next_line(self) -> None:
        self.assertEqual(_read("echo a # b\nmake x"), ["echo", "a", ";", "make", "x"])

    def test_a_hash_inside_a_word_is_part_of_the_word(self) -> None:
        self.assertEqual(_read("echo a#b\nmake x"), ["echo", "a#b", ";", "make", "x"])
        self.assertEqual(_read("echo $#"), ["echo", "$#"])

    def test_a_quoted_or_escaped_hash_is_data(self) -> None:
        self.assertEqual(_read('echo "# not a comment"'), ["echo", "# not a comment"])
        self.assertEqual(_read("echo '# nor this'"), ["echo", "# nor this"])
        self.assertEqual(_read("echo \\# x"), ["echo", "#", "x"])

    def test_a_line_ending_in_a_semicolon_splits_into_plain_separators(self) -> None:
        tokens = _read("ls;\nmake x") or []
        self.assertNotIn(";;", tokens)
        self.assertEqual([t for t in tokens if t == ";"], [";", ";"])


class TestGatesReadPastAComment(unittest.TestCase):
    def test_the_destructive_gate_refuses_a_deletion_after_a_comment_line(self) -> None:
        command = "ls\n# tidy up\nrm -rf ~/gz-shell-reading-probe"
        self.assertTrue(decide_destructive("Bash", {"command": command}).blocked)

    def test_the_verifier_pipe_gate_refuses_a_masked_pipe_after_a_comment_line(self) -> None:
        for command in (
            "ls\n# run the suite\nuv run gz test | tail -5",
            "ls;\nuv run gz test | tail -5",
        ):
            with self.subTest(command=command):
                self.assertTrue(decide_verifier_pipe("Bash", {"command": command}).blocked)

    def test_the_dispatch_stamp_names_gz_after_a_comment_line(self) -> None:
        self.assertTrue(names_gz("ls\n# status next\nuv run gz status"))

    def test_a_command_only_mentioned_in_a_comment_is_not_run(self) -> None:
        self.assertFalse(decide_destructive("Bash", {"command": "ls # rm -rf ~/x"}).blocked)
        self.assertFalse(names_gz("ls # gz status"))


if __name__ == "__main__":
    unittest.main()
