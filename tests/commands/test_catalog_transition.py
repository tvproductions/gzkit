"""``gz catalog transition``: an admitted outcome's moves (RP-11 Path 1).

Requirements model § 13.6 correction 4's lifecycle under the return-to-origin grammar: this
verb books `designing`, `blocked`, `deferred` and the return to a side state's origin, on the
operator's words; every other state has its own writer (operator, 2026-12-20: "Defer verified
to Path 3").
"""

import unittest
from typing import override

from gzkit.cli import main
from tests.commands.common import CliRunner, _quick_init
from tests.commands.test_catalog_admit import _EXISTING, _admission, _rows, _seed


class TransitionTests(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.runner = CliRunner()
        self.enterContext(self.runner.isolated_filesystem())
        _quick_init()

    def gz(self, *args: str, code: int = 0) -> str:
        result = self.runner.invoke(main, ["catalog", *args])
        self.assertEqual(result.exit_code, code, result.output)
        return " ".join(result.output.split())

    def move(self, to_state: str, code: int = 0) -> str:
        args = ("transition", "OUT-0001", "--to", to_state, "--operator-text", "Go on.")
        return self.gz(*args, code=code)

    def test_an_admitted_outcome_moves_into_designing_on_the_operators_words(self) -> None:
        # given an admitted outcome
        _seed()
        self.gz("admit", *_admission())
        # when it moves into designing
        self.move("designing")
        # then the move is booked from queued, the operator's words its evidence
        move = _rows("outcome_transitioned")[-1]
        self.assertEqual((move["from_state"], move["to_state"]), ("queued", "designing"))
        self.assertEqual(move["evidence"], "operator: Go on.")

    def test_a_side_state_returns_to_its_origin(self) -> None:
        # given an admitted outcome blocked from queued
        _seed()
        self.gz("admit", *_admission())
        self.move("blocked")
        # when it returns to queued
        self.move("queued")
        # then the return is booked
        move = _rows("outcome_transitioned")[-1]
        self.assertEqual((move["from_state"], move["to_state"]), ("blocked", "queued"))

    def test_a_state_another_writer_books_is_refused_naming_it(self) -> None:
        # given an outcome in designing
        _seed()
        self.gz("admit", *_admission())
        self.move("designing")
        for to_state, writer in (("specified", "gz catalog approve"), ("verified", "Path 3")):
            with self.subTest(to_state=to_state):
                # when it is moved into a state another writer books
                output = self.move(to_state, code=3)
                # then it is refused, naming where that state is booked
                self.assertIn(writer, output)
        self.assertEqual(len(_rows("outcome_transitioned")), 2)

    def test_an_unheld_or_unadmitted_outcome_and_empty_words_are_refused(self) -> None:
        # given an outcome written into the store by hand, never admitted
        _seed(outcomes=[_EXISTING])
        # when it is moved, or one the store does not hold
        self.move("designing", code=3)
        self.gz("transition", "OUT-0009", "--to", "designing", "--operator-text", "x", code=1)
        # when it is moved with empty words
        self.gz("transition", "OUT-0001", "--to", "designing", "--operator-text", " ", code=3)
        # then nothing is booked
        self.assertEqual(_rows("outcome_transitioned"), [])


if __name__ == "__main__":
    unittest.main()
