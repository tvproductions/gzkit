"""``gz catalog withdraw``: an outcome never released leaves by one act (REQ-0027).

the ruling of 2026-10-31: a withdrawal is the terminal state `withdrawn`, which sets
`retired`, on the operator's words and an attestor. An outcome released at any time is never
withdrawn, and one an open package names waits for that package to close. What a failed store
write leaves, and the resume that finishes it, is pinned in `tests/commands/test_catalog_edit.py`.
"""

import contextlib
import io
import threading
from pathlib import Path
from typing import TYPE_CHECKING, Any
from unittest.mock import patch

from pydantic import ValidationError

from gzkit import ledger as ledger_module
from gzkit.commands import catalog_lifecycle
from gzkit.commands import wp as wp_commands
from gzkit.core.exceptions import PolicyBreachError
from gzkit.events import OutcomeTransitionedEvent
from gzkit.governance.trust_audits.catalog import audit_catalog
from gzkit.traceability import covers
from tests.commands.test_catalog_admit import (
    _CATALOG,
    _LEDGER,
    _RESUME,
    _admission,
    _bytes,
    _drop,
    _rows,
    _store,
)
from tests.commands.test_catalog_edit import (
    _FIRST,
    _OTHER,
    _OUT,
    _SECOND,
    _SPEC,
    _THIRD,
    _correct,
    _LockCase,
    _stand,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Generator

_REQ = "REQ-0027-catalog-withdraw-undelivered"
_WORK = "WP-0002-build"
_WORDS = "We will not build it."


class _WithdrawCase(_LockCase):
    def withdraw(self, outcome: str = _OUT, code: int = 0, **facts: str) -> str:
        """Withdraw through the verb, both facts given unless *facts* replaces one."""
        given = {"attestor": "g0", "operator_text": _WORDS} | facts
        flags = [part for name, v in given.items() for part in (f"--{name.replace('_', '-')}", v)]
        return self.gz("catalog", "withdraw", outcome, *flags, code=code)

    def refused_withdrawal(self, outcome: str = _OUT, code: int = 3, **facts: str) -> str:
        before = _bytes()
        output = self.withdraw(outcome, code, **facts)
        self.assertEqual(_bytes(), before)
        return output

    def refused_call(self, *args: str) -> str:
        before = _bytes()
        output = self.gz(*args, code=3)
        self.assertEqual(_bytes(), before)
        return output

    def new_package(self, code: int = 0, slug: str = "build") -> str:
        """Write a work package naming OUT-0001-intake, never initiated."""
        args = ("wp", "new", "--kind", "work", "--slug", slug, "--outcome", _OUT)
        return self.gz(*args, code=code)

    def states(self) -> list[str]:
        moves = _rows("outcome_transitioned")
        return [row["to_state"] for row in moves if row["outcome"] == _OUT]


class WithdrawalTests(_WithdrawCase):
    @covers(_REQ)
    def test_an_outcome_never_released_is_withdrawn_from_any_state(self) -> None:
        """Criterion 1."""
        ledger, stores = _LEDGER.read_bytes(), (_CATALOG / "outcomes.json").read_bytes()
        for state in (
            "queued", "designing", "specified", "verified", "validated", "blocked", "deferred",
        ):  # fmt: skip
            with self.subTest(state=state):
                # given an outcome in that state, and a package naming it never initiated
                _LEDGER.write_bytes(ledger)
                (_CATALOG / "outcomes.json").write_bytes(stores)
                if state != "queued":
                    _stand(_OUT, state)
                stood = _store("outcomes")
                # when it is withdrawn, by its short form
                self.withdraw("OUT-0001")
                # then its event holds the move, the words and the attestor
                row = _rows("outcome_transitioned")[-1]
                facts = ("outcome", "from_state", "to_state", "operator_text", "attestor")
                self.assertEqual(
                    [row[fact] for fact in facts], [_OUT, state, "withdrawn", _WORDS, "g0"]
                )
                # and `retired` alone changed in the store, which the check passes
                expected = [o | {"retired": True} if o["id"] == _OUT else o for o in stood]
                self.assertEqual(_store("outcomes"), expected)
                self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_REQ)
    def test_an_open_package_refuses_it_naming_the_package_and_its_open_orders(self) -> None:
        """Criterion 2, and the statement: a package never initiated is not open."""
        self.work_package()
        output = self.refused_withdrawal()
        self.assertIn(f"package {_WORK}, none of its orders open", output)
        # given two orders open and one closed
        for slug in ("first", "second", "third"):
            self.open_order(_WORK, slug)
        self.close("order", "WO-0001-first", "terminate")
        output = self.refused_withdrawal()
        self.assertIn(f"package {_WORK}, its open orders WO-0002-second, WO-0003-third", output)
        # and an outcome no open package names is withdrawn beside it
        self.withdraw(_OTHER)

    @covers(_REQ)
    def test_a_package_never_initiated_does_not_hold_it(self) -> None:
        """Criteria 1 and 2: a package is open from its initiation."""
        self.new_package()
        self.withdraw()
        self.assertEqual(self.states(), ["queued", "withdrawn"])

    @covers(_REQ)
    def test_a_discharged_initiation_still_holds_it(self) -> None:
        """Criterion 2: only a void takes an act away (operator, 2026-12-27)."""
        self.work_package()
        _correct("work_package_transitioned", _WORK, "discharged")
        self.assertIn(f"package {_WORK}, none of its orders open", self.refused_withdrawal())

    @covers(_REQ)
    def test_a_voided_initiation_does_not_hold_it(self) -> None:
        """Criterion 1: the package was never initiated."""
        self.work_package()
        _correct("work_package_transitioned", _WORK, "void")
        self.withdraw()
        self.assertEqual(self.states(), ["queued", "withdrawn"])

    @covers(_REQ)
    def test_a_discharged_package_close_does_not_hold_it(self) -> None:
        """Criterion 1: the package did close."""
        self.work_package()
        self.close("package", _WORK, "terminate")
        _correct("work_package_transitioned", _WORK, "discharged")
        self.withdraw()
        self.assertEqual(self.states(), ["queued", "withdrawn"])

    @covers(_REQ)
    def test_a_voided_package_close_still_holds_it(self) -> None:
        """Criterion 2: the package never closed."""
        self.work_package()
        self.close("package", _WORK, "terminate")
        _correct("work_package_transitioned", _WORK, "void")
        self.assertIn(f"package {_WORK}, none of its orders open", self.refused_withdrawal())

    @covers(_REQ)
    def test_the_refusal_names_an_order_whose_opening_was_discharged_not_voided(self) -> None:
        """Criterion 2."""
        self.work_package()
        for slug in ("first", "second"):
            self.open_order(_WORK, slug)
        _correct("order_transitioned", "WO-0001-first", "discharged")
        _correct("order_transitioned", "WO-0002-second", "void")
        output = self.refused_withdrawal()
        self.assertIn(f"package {_WORK}, its open orders WO-0001-first", output)
        self.assertNotIn("WO-0002-second", output)

    @covers(_REQ)
    def test_the_refusal_names_an_order_whose_close_was_voided_not_discharged(self) -> None:
        """Criterion 2."""
        self.work_package()
        for slug in ("first", "second"):
            self.open_order(_WORK, slug)
        for order, disposition in (("WO-0001-first", "discharged"), ("WO-0002-second", "void")):
            self.close("order", order, "terminate")
            _correct("order_transitioned", order, disposition)
        output = self.refused_withdrawal()
        self.assertIn(f"package {_WORK}, its open orders WO-0002-second", output)
        self.assertNotIn("WO-0001-first", output)

    @covers(_REQ)
    def test_a_terminated_order_and_its_packages_close_move_nothing(self) -> None:
        """Criterion 3, on closes booked as ledger rows written for this test.

        It proves the withdrawal rule only. It is not evidence of a real package close, which
        is demonstrated when RP-0014 supplies that close.
        """
        # given a frozen order
        order = self.freeze_by("order")
        # when it closes as terminate, then the outcome stands and its package still holds it
        self.close("order", order, "terminate")
        self.assertEqual(self.states(), ["queued"])
        self.assertIn(_WORK, self.refused_withdrawal())
        # and when the package closes, the outcome stands until the operator's own act
        self.close("package", _WORK, "terminate")
        self.assertEqual(self.states(), ["queued"])
        self.assertFalse(self.held(_OUT)["retired"])
        self.withdraw()
        self.assertEqual(self.states(), ["queued", "withdrawn"])
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_REQ)
    def test_a_withdrawn_outcome_owes_no_approval(self) -> None:
        """No approval is taken in `withdrawn`, so the check asks for none."""
        self.approved()
        self.close("order", self.freeze_by("order"))
        self.close("package", _WORK)
        self.gz(
            "catalog", "reopen", _OUT, "--req", _FIRST, "--reason", "R.", "--attestor", "g0",
            "--operator-text", "Reopen it.",
        )  # fmt: skip
        self.assertEqual(self.stale(), [_OUT])
        self.withdraw()
        self.assertEqual(self.stale(), [])


class RefusedWithdrawalTests(_WithdrawCase):
    @covers(_REQ)
    def test_an_outcome_ever_released_is_refused(self) -> None:
        """Criterion 4: released now, released then reopened, and a discharged release."""
        self.close("order", self.freeze_by("order"))
        self.close("package", _WORK)
        _stand(_OUT, "released")
        self.assertIn("was released", self.refused_withdrawal())
        self.gz(
            "catalog", "reopen", _OUT, "--req", _FIRST, "--reason", "R.", "--attestor", "g0",
            "--operator-text", "Reopen it.",
        )  # fmt: skip
        self.assertEqual(self.states()[-1], "designing")
        self.assertIn("was released", self.refused_withdrawal())
        # a discharged release did happen
        _stand(_OTHER, "released")
        _correct("outcome_transitioned", _OTHER, "discharged")
        self.assertIn("was released", self.refused_withdrawal(_OTHER))

    @covers(_REQ)
    def test_one_already_withdrawn_is_refused(self) -> None:
        """Criterion 4."""
        self.withdraw()
        self.assertIn("withdrawn already", self.refused_withdrawal())

    @covers(_REQ)
    def test_missing_or_empty_words_or_attestor_are_refused(self) -> None:
        """Criterion 4, at the verb and at the event."""
        call = {"--attestor": "g0", "--operator-text": _WORDS}
        for flag, value in call.items():
            with self.subTest(only=flag):
                before = _bytes()
                self.gz("catalog", "withdraw", _OUT, flag, value, code=1)
                self.assertEqual(_bytes(), before)
        self.assertIn("one is empty", self.refused_withdrawal(attestor=" "))
        self.assertIn("one is empty", self.refused_withdrawal(operator_text=" "))
        event = {
            "event": "outcome_transitioned", "id": _OUT, "outcome": _OUT, "from_state": "queued",
            "to_state": "withdrawn", "evidence": "e", "attestor": "g0", "operator_text": _WORDS,
        }  # fmt: skip
        OutcomeTransitionedEvent.model_validate(event)
        for broken in ({"attestor": None}, {"operator_text": " "}, {"from_state": "released"}):
            with self.subTest(broken=broken), self.assertRaises(ValidationError):
                OutcomeTransitionedEvent.model_validate(event | broken)

    @covers(_REQ)
    def test_an_outcome_the_store_does_not_hold_is_refused(self) -> None:
        self.refused_withdrawal("OUT-0099", code=1)


class AfterWithdrawalTests(_WithdrawCase):
    def later_acts(self) -> dict[str, tuple[str, ...]]:
        """Criterion 5's acts that are not an edit, by what each does."""
        words = ("--operator-text", "Go.")
        why = ("--reason", "R.", "--attestor", "g0")
        return {
            "a move": ("catalog", "transition", _OUT, "--to", "designing", *words),
            "a side state": ("catalog", "transition", _OUT, "--to", "blocked", *words),
            "a reopening": ("catalog", "reopen", _OUT, "--req", _FIRST, *why, *words),
            "a new requirement": (
                "catalog", "req", "--outcome", _OUT, "--slug", "late", "--statement", "S.",
                "--criterion", "s|o|e", "--kind", "BEHAVIOR",
            ),
            "a new package": ("wp", "new", "--kind", "work", "--slug", "late", "--outcome", _OUT),
            "an initiation": ("wp", "initiate", "WP-0003-early", *words),
        }  # fmt: skip

    def given_a_withdrawn_outcome(self) -> None:
        """OUT-0001-intake withdrawn: REQ-0001-first bound, and a package never initiated."""
        self.close("package", self.freeze_by("package"), "terminate")
        self.new_package(slug="early")
        self.withdraw()

    @covers(_REQ)
    def test_every_later_act_on_it_is_refused_and_its_requirements_stay(self) -> None:
        """Criterion 5."""
        self.given_a_withdrawn_outcome()
        edits = (
            (_OUT, "statement", "Another."), (_OUT, "owner", "the crew"),
            (_FIRST, "statement", "Clearer."), (_SECOND, "statement", "Clearer."),
            (_FIRST, "member_of", _OTHER), (_SECOND, "member_of", _OTHER),
            (_THIRD, "member_of", _OUT),
        )  # fmt: skip
        for record, field, value in edits:
            with self.subTest(record=record, field=field):
                self.assertIn(f"{_OUT} is withdrawn", self.refused(record, field, value))
        for act, call in self.later_acts().items():
            with self.subTest(act=act):
                self.assertIn("withdrawn", self.refused_call(*call))
        self.assertEqual([self.held(r)["member_of"] for r in (_FIRST, _SECOND)], [_OUT, _OUT])
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_REQ)
    def test_a_discharged_withdrawal_still_refuses_them(self) -> None:
        """Criterion 5: a discharged act did happen (operator, 2026-12-27)."""
        self.given_a_withdrawn_outcome()
        _correct("outcome_transitioned", _OUT, "discharged")
        for act, call in self.later_acts().items():
            with self.subTest(act=act):
                self.assertIn("withdrawn", self.refused_call(*call))
        self.assertIn("withdrawn already", self.refused_withdrawal())

    @covers(_REQ)
    def test_the_next_outcome_takes_a_new_code(self) -> None:
        """Criterion 6, the withdrawn outcome being the capability's newest."""
        self.withdraw(_OTHER)
        self.gz("catalog", "admit", *_admission("next"))
        codes = {o["id"]: o["code"] for o in _store("outcomes")}
        self.assertEqual((codes[_OTHER], codes["OUT-0003-next"]), ("RQW1.2", "RQW1.3"))


class RacingWithdrawalTests(_WithdrawCase):
    """Criterion 7: a withdrawal and a package's writing or initiation share one write lock.

    The first act is stopped while it holds the lock. The later one runs on a second thread, and
    the first goes on only once the later is waiting for the lock or has ended, so nothing here
    is timed.
    """

    #: A guard against a hang, never what an assertion rests on.
    _HANG = 30.0

    def overlapped(
        self, stop: tuple[object, str], first: Callable[[], None], later: Callable[[], None]
    ) -> str:
        """Run *later* while *first* holds the lock, stopped where it calls *stop*.

        Returns:
            What refused the later act, or nothing when it was taken.

        """
        lock, real = ledger_module.exclusive_file_lock, getattr(*stop)
        settled = threading.Event()
        holders: list[Path] = []
        waited: list[bool] = []
        refusals: list[str] = []

        @contextlib.contextmanager
        def watched(path: Path) -> Generator[None]:
            if holders:
                waited.append(threading.current_thread() is thread)
                settled.set()
            with lock(path):
                holders.append(path)
                try:
                    yield
                finally:
                    holders.remove(path)

        def act() -> None:
            try:
                later()
            except PolicyBreachError as exc:
                refusals.append(str(exc))
            finally:
                settled.set()

        thread = threading.Thread(target=act, daemon=True)

        def stopped(*args: Any, **kwargs: Any) -> object:
            if thread.ident is None:
                self.assertTrue(holders, "the first act does not hold the lock")
                thread.start()
                self.assertTrue(settled.wait(self._HANG), "the later act neither waited nor ended")
            return real(*args, **kwargs)

        with (
            contextlib.redirect_stdout(io.StringIO()),
            patch.object(ledger_module, "exclusive_file_lock", watched),
            patch.object(*stop, stopped),
        ):
            first()
            thread.join(self._HANG)
        self.assertFalse(thread.is_alive(), "the later act never ended")
        self.assertEqual(waited, [True], f"the later act did not wait for the lock: {refusals}")
        return " ".join(refusals)

    def withdrawal(self) -> None:
        catalog_lifecycle.catalog_withdraw_cmd(
            outcome=_OUT, resume=False, attestor="g0", operator_text=_WORDS, as_json=True
        )

    def writing(self) -> None:
        record: dict[str, object] = {
            "kind": "work", "slug": "build", "outcome": _OUT, "issues": [], "lane": None,
            "initial_conditions": "NA", "procedure": "NA", "test_and_inspection": "NA",
            "system_restoration": "NA",
        }  # fmt: skip
        wp_commands.wp_new_cmd(record=record, alterations=[], as_json=True)

    def initiation(self) -> None:
        fields: dict[str, object] = {
            "work_package": _WORK, "to_state": "initiated", "operator_text": "Open it.",
            "evidence": "e",
        }  # fmt: skip
        wp_commands.wp_transition_cmd(fields=fields, as_json=True)

    @covers(_REQ)
    def test_a_new_package_waits_for_the_withdrawal_and_is_refused(self) -> None:
        refusal = self.overlapped(
            (catalog_lifecycle, "set_record_fields"), self.withdrawal, self.writing
        )
        self.assertIn(f"{_OUT} is withdrawn", refusal)
        self.assertEqual(_store("work_packages"), [])

    @covers(_REQ)
    def test_an_initiation_waits_for_the_withdrawal_and_is_refused(self) -> None:
        self.new_package()
        refusal = self.overlapped(
            (catalog_lifecycle, "set_record_fields"), self.withdrawal, self.initiation
        )
        self.assertIn(f"{_OUT} is withdrawn", refusal)
        self.assertEqual(_rows("work_package_transitioned"), [])

    @covers(_REQ)
    def test_a_withdrawal_waits_for_the_initiation_and_is_refused(self) -> None:
        self.new_package()
        refusal = self.overlapped((wp_commands, "read_as_booked"), self.initiation, self.withdrawal)
        self.assertIn(f"package {_WORK}", refusal)
        self.assertEqual(self.states(), ["queued"])
        self.assertFalse(self.held(_OUT)["retired"])

    @covers(_REQ)
    def test_a_withdrawal_waits_for_the_new_package_whose_initiation_is_then_refused(self) -> None:
        """A package never initiated holds no withdrawal, so its own initiation is refused."""
        refusal = self.overlapped((wp_commands, "write"), self.writing, self.withdrawal)
        self.assertEqual(refusal, "")
        self.assertEqual([wp["id"] for wp in _store("work_packages")], [_WORK])
        self.assertEqual(self.states(), ["queued", "withdrawn"])
        output = self.refused_call("wp", "initiate", _WORK, "--operator-text", "Open it.")
        self.assertIn(f"{_OUT} is withdrawn", output)


class ChangedByAnotherVerbTests(_WithdrawCase):
    """REQ-0023 criterion 6: a field another verb writes is no alteration of the record."""

    @covers(_RESUME)
    def test_an_approved_outcome_refuses_no_writer_and_no_resume(self) -> None:
        self.approved()
        self.assertEqual(self.held(_OUT)["specification"], _SPEC)
        self.no_reader_refuses(_OUT, _SECOND)
        self.edit(_OUT, "statement", "A clearer promise.")
        self.approve()

    @covers(_RESUME)
    def test_a_withdrawn_outcome_refuses_no_writer_and_no_resume(self) -> None:
        self.withdraw(_OTHER)
        self.assertTrue(self.held(_OTHER)["retired"])
        self.no_reader_refuses(_OTHER, _THIRD)

    def no_reader_refuses(self, outcome: str, member: str) -> None:
        """Read, resume and write beside *outcome*, which another verb changed."""
        # the check finds nothing, and both resumes find the admissions finished
        self.gz("validate", "--catalog")
        self.assertEqual(audit_catalog(Path.cwd()), [])
        before = _bytes()
        for resume in (("admit", "--resume", outcome), ("req", "--resume", member)):
            self.assertIn("admission is finished", self.gz("catalog", *resume))
        self.assertEqual(_bytes(), before)
        # a member missing from the store is restored by either, the changed outcome untouched
        stood = self.held(outcome), self.held(member)
        for resume in (("admit", "--resume", outcome), ("req", "--resume", member)):
            with self.subTest(resume=resume):
                _drop(member)
                self.assertIn("Restored", self.gz("catalog", *resume))
                self.assertEqual((self.held(outcome), self.held(member)), stood)
        # and each writer is taken
        self.gz("catalog", "admit", *_admission("later", reqs=self.drafts("fifth")))
        self.gz(
            "catalog", "req", "--outcome", _OUT, "--slug", "sixth", "--statement", "S.",
            "--criterion", "s|o|e", "--kind", "BEHAVIOR",
        )  # fmt: skip
        self.edit(_FIRST, "statement", "Clearer.")
        self.gz("catalog", "transition", "OUT-0003", "--to", "designing", "--operator-text", "Go.")
        self.assertEqual(audit_catalog(Path.cwd()), [])
