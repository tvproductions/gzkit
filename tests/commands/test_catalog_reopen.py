"""``gz catalog reopen``: a locked record opens by the operator's act alone (REQ-0026).

RP-5 ruling 6 of 2026-10-31: a reopening returns an outcome to `designing`, carrying the
operator's words, an attestor, and the requirements that change and why. Only those named
unlock, with the outcome's own locked fields, and they lock again at the next binding. The
`reopen` exit that reports one is pinned in `tests/test_work_package_run.py`.
"""

import json
from pathlib import Path
from typing import Any

from gzkit.governance.trust_audits.catalog import audit_catalog
from gzkit.traceability import covers
from tests.commands.test_catalog_admit import _CATALOG, _LEDGER, _bytes, _rows
from tests.commands.test_catalog_edit import (
    _FIRST,
    _OTHER,
    _OUT,
    _SECOND,
    _THIRD,
    _correct,
    _LockCase,
    _stand,
)

_REQ = "REQ-0026-catalog-reopen-named"
_WORK = "WP-0002-build"
_WORDS = "Reopen the first one."
_WHY = "Its evidence names the wrong test."
#: An outcome's locked fields, with new content for each.
_LOCKED = (("statement", "Another."), ("modules", "docs/"), ("user_facing", "true"))


class _ReopenCase(_LockCase):
    def reopen(self, *reqs: str, code: int = 0, outcome: str = _OUT, **facts: str) -> str:
        """Reopen through the verb, every fact given unless *facts* replaces it."""
        given = {"reason": _WHY, "attestor": "g0", "operator_text": _WORDS} | facts
        flags = [part for req in reqs for part in ("--req", req)]
        for name, value in given.items():
            flags += [f"--{name.replace('_', '-')}", value]
        return self.gz("catalog", "reopen", outcome, *flags, code=code)

    def bind(self, slug: str, *reqs: str) -> str:
        """Bind *reqs* by the freeze of a new order on the work package.

        Returns:
            The order.

        """
        self.open_order(_WORK, slug)
        order = _rows("order_transitioned")[-1]["order"]
        baseline = [part for req in reqs for part in ("--baseline", f"{req}@1")]
        self.gz("wp", "order", "freeze", order, *baseline, *self._FREEZE)
        return order

    def bound_and_closed(self, *reqs: str) -> None:
        self.work_package()
        self.close("order", self.bind("build", *reqs))

    def stores(self) -> dict[str, bytes]:
        return {path.name: path.read_bytes() for path in _CATALOG.iterdir()}

    def restore(self, ledger: bytes, stores: dict[str, bytes]) -> None:
        _LEDGER.write_bytes(ledger)
        for path in _CATALOG.iterdir():
            path.unlink()
        for name, content in stores.items():
            (_CATALOG / name).write_bytes(content)


class ReopeningTests(_ReopenCase):
    @covers(_REQ)
    def test_a_reopening_books_its_four_facts_from_any_state_and_changes_nothing_else(
        self,
    ) -> None:
        """Criterion 1, over every state but `withdrawn` and either freeze."""
        clean = _LEDGER.read_bytes(), self.stores()
        states = (
            "queued", "designing", "specified", "verified", "validated", "released", "blocked",
            "deferred",
        )  # fmt: skip
        for kind, state in [("order", s) for s in states] + [("package", "released")]:
            with self.subTest(kind=kind, state=state):
                # given an outcome in that state, a requirement of it bound
                self.restore(*clean)
                self.freeze_by(kind)
                if state != "queued":
                    _stand(_OUT, state)
                ledger, stores = _LEDGER.read_bytes(), self.stores()
                # when it is reopened, by the short forms
                self.reopen("REQ-0001", outcome="OUT-0001")
                # then it is in `designing`, and its event holds what, why, the words and by whom
                row = _rows("outcome_transitioned")[-1]
                facts = ("outcome", "from_state", "to_state", "reopened", "reason")
                self.assertEqual(
                    [row[fact] for fact in (*facts, "operator_text", "attestor")],
                    [_OUT, state, "designing", [_FIRST], _WHY, _WORDS, "g0"],
                )
                # and one row was added after every earlier one, no store file changed
                after = _LEDGER.read_bytes()
                self.assertTrue(after.startswith(ledger))
                self.assertEqual(after[len(ledger) :].count(b"\n"), 1)
                self.assertEqual(self.stores(), stores)

    @covers(_REQ)
    def test_only_the_named_requirement_and_the_outcomes_own_fields_unlock(self) -> None:
        """Criterion 2."""
        # given two bound requirements, one of them reopened
        self.bound_and_closed(_FIRST, _SECOND)
        self.reopen(_FIRST)
        # when each is edited, then the one named and the outcome's own fields are taken
        self.edit(_FIRST, "statement", "Clearer.")
        self.edit(_FIRST, "applies_to", "linux")
        for field, value in _LOCKED:
            self.edit(_OUT, field, value)
        # and the member not named is refused, naming its own reopening
        output = self.refused(_SECOND, "statement", "Clearer.")
        self.assertIn(f"gz catalog reopen {_OUT}`, naming {_SECOND}", output)
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_REQ)
    def test_an_order_or_package_not_closed_keeps_what_it_holds_locked(self) -> None:
        """Criterion 3: a named requirement in a frozen baseline."""
        clean = _LEDGER.read_bytes(), self.stores()
        for kind in ("order", "package"):
            with self.subTest(kind=kind):
                self.restore(*clean)
                holder = self.freeze_by(kind)
                # given a reopening while the holder is open, then neither unlocks
                self.reopen(_FIRST)
                self.assertIn(holder, self.refused(_FIRST, "statement", "Clearer."))
                for field, value in _LOCKED:
                    self.assertIn(holder, self.refused(_OUT, field, value))
                # and once it closes, both do
                self.close(kind, holder)
                self.edit(_FIRST, "statement", "Clearer.")
                self.edit(_OUT, "statement", "Another.")

    @covers(_REQ)
    def test_the_outcomes_fields_wait_on_a_member_the_reopening_did_not_name(self) -> None:
        """Criterion 3: open work holds another member of the outcome."""
        self.bound_and_closed(_FIRST)
        holder = self.bind("later", _SECOND)
        self.reopen(_FIRST)
        self.edit(_FIRST, "statement", "Clearer.")
        self.assertIn(holder, self.refused(_OUT, "statement", "Another."))
        self.close("order", holder)
        self.edit(_OUT, "statement", "Another.")

    @covers(_REQ)
    def test_a_later_freeze_locks_them_again(self) -> None:
        """Criterion 4."""
        # given a requirement reopened after its order closed, delivering nothing
        self.work_package()
        self.close("order", self.bind("build", _FIRST), "terminate")
        self.reopen(_FIRST)
        # when a later order freezes it and closes
        self.close("order", self.bind("later", _FIRST))
        # then it and the outcome's fields are locked until another reopening
        self.assertIn("gz catalog reopen", self.refused(_FIRST, "statement", "Clearer."))
        for field, value in _LOCKED:
            self.assertIn("gz catalog reopen", self.refused(_OUT, field, value))
        self.reopen(_FIRST)
        self.edit(_FIRST, "statement", "Clearer.")

    @covers(_REQ)
    def test_a_reopened_outcome_owes_an_approval_that_is_accepted_unchanged(self) -> None:
        """Criterion 5."""
        # given an approved outcome, the same approval refused
        self.approved()
        self.bound_and_closed(_FIRST)
        self.assertEqual(self.stale(), [])
        self.assertIn("approved already", self.approve(code=3))
        # when it is reopened and nothing is edited
        self.reopen(_FIRST)
        # then a new approval is owed, and the same specification, commit and set are taken
        self.assertEqual(self.stale(), [_OUT])
        self.approve()
        self.assertEqual(self.stale(), [])
        self.assertEqual(_rows("outcome_transitioned")[-1]["to_state"], "specified")
        first, second = _rows("outcome_specification_approved")
        same = ("specification", "commit", "reqs")
        self.assertEqual([first[f] for f in same], [second[f] for f in same])


class RefusedReopeningTests(_ReopenCase):
    def refused_reopening(self, *reqs: str, code: int = 3, **facts: str) -> str:
        before = _bytes()
        output = self.reopen(*reqs, code=code, **facts)
        self.assertEqual(_bytes(), before)
        return output

    @covers(_REQ)
    def test_a_missing_or_empty_fact_is_refused(self) -> None:
        """Criterion 6: the name, the reason, the words and the attestor."""
        self.bound_and_closed(_FIRST)
        call = {"--req": _FIRST, "--reason": _WHY, "--attestor": "g0", "--operator-text": _WORDS}
        for missing in call:
            with self.subTest(missing=missing):
                before = _bytes()
                flags = [part for flag in call if flag != missing for part in (flag, call[flag])]
                self.gz("catalog", "reopen", _OUT, *flags, code=2)
                self.assertEqual(_bytes(), before)
        blanks: tuple[dict[str, Any], ...] = (
            {"reason": "  "}, {"attestor": "  "}, {"operator_text": "  "},
        )  # fmt: skip
        for blank in blanks:
            with self.subTest(blank=blank):
                self.assertIn("one is empty", self.refused_reopening(_FIRST, **blank))
        self.refused_reopening("", code=1)

    @covers(_REQ)
    def test_a_requirement_of_another_outcome_or_one_nothing_binds_is_refused(self) -> None:
        """Criterion 6: the whole call is refused, a bound one beside it or not."""
        repair = self.repair()
        self.bound_and_closed(_FIRST)
        for named, why in (
            ((_FIRST, _THIRD), f"{_THIRD} is no requirement of outcome {_OUT}"),
            ((repair,), f"{repair} is no requirement of outcome {_OUT}"),
            ((_FIRST, _SECOND), f"Nothing binds {_SECOND}"),
        ):
            with self.subTest(named=named):
                self.assertIn(why, self.refused_reopening(*named))

    @covers(_REQ)
    def test_a_record_the_store_does_not_hold_is_refused(self) -> None:
        """Criterion 6."""
        self.bound_and_closed(_FIRST)
        self.refused_reopening("REQ-0099", code=1)
        before = _bytes()
        self.reopen(_FIRST, outcome="OUT-0099", code=1)
        self.assertEqual(_bytes(), before)

    @covers(_REQ)
    def test_an_outcome_with_nothing_bound_is_refused(self) -> None:
        """Criterion 6."""
        self.bound_and_closed(_FIRST)
        before = _bytes()
        output = self.reopen(_THIRD, outcome=_OTHER, code=3)
        self.assertIn(f"Nothing binds {_THIRD}", output)
        self.assertEqual(_bytes(), before)

    @covers(_REQ)
    def test_a_withdrawn_outcome_is_refused_a_discharged_withdrawal_among_them(self) -> None:
        """Criterion 6: a discharged withdrawal did happen (operator, 2026-12-27)."""
        self.bound_and_closed(_FIRST)
        _stand(_OUT, "withdrawn")
        self.assertIn(f"{_OUT} is withdrawn", self.refused_reopening(_FIRST))
        _correct("outcome_transitioned", _OUT, "discharged")
        self.assertIn(f"{_OUT} is withdrawn", self.refused_reopening(_FIRST))


class ReopenSurfaceTests(_ReopenCase):
    @covers(_REQ)
    def test_human_and_json_modes_print_what_was_booked(self) -> None:
        """Criterion 1, at the surface."""
        self.bound_and_closed(_FIRST)
        said = f"Reopened {_OUT} from queued to designing, naming {_FIRST}."
        self.assertEqual(self.reopen(_FIRST), said)
        flags = ("--reason", _WHY, "--attestor", "g0", "--operator-text", _WORDS, "--json")
        booked = json.loads(self.gz("catalog", "reopen", _OUT, "--req", _FIRST, *flags))
        self.assertEqual((booked["from_state"], booked["reopened"]), ("designing", [_FIRST]))
