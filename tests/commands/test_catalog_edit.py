"""``gz catalog edit``: every change to an admitted record is on the ledger (REQ-0024).

RP-0005's rulings of 2026-10-31 name the verb and its event, `catalog_edited`; the requirement
REQ-0024-catalog-edit-on-record rules which fields it edits, what a clarification leaves
standing, which edits make an approval due, and which it refuses. REQ-0025-catalog-lock-on-binding
rules what locks a record: a freeze, a landed close that names it, a withdrawal.
"""

import contextlib
import io
import json
import threading
import unittest
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, override
from unittest.mock import patch

from gzkit import ledger as ledger_module
from gzkit.catalog_ledger import (
    CatalogEdit,
    CatalogLedgerError,
    compose_edit,
    satisfied_reqs,
    stale_approvals,
)
from gzkit.cli import main
from gzkit.commands import catalog_edit
from gzkit.commands import wp as wp_commands
from gzkit.commands import wp_order as order_commands
from gzkit.commands.catalog_edit import EDITABLE
from gzkit.core.exceptions import PolicyBreachError
from gzkit.events import BaselinedReq
from gzkit.governance.trust_audits.catalog import audit_catalog
from gzkit.ledger import Ledger
from gzkit.ledger_events import acceptance_recorded_event
from gzkit.models.catalog import CatalogReq, Outcome, RepairReq, load_catalog
from gzkit.mx.inspection import InspectRequest, record_inspection_dispatch
from gzkit.mx.inspection_points import final_point_id
from gzkit.order_ledger import record_order_transition
from gzkit.traceability import covers
from gzkit.work_package_ledger import record_work_package_transition
from tests.commands.common import CliRunner, _init_git_repo, _quick_init
from tests.commands.test_catalog_admit import (
    _CATALOG,
    _LEDGER,
    _RESUME,
    _admission,
    _bytes,
    _draft,
    _drop,
    _rows,
    _seed,
    _store,
    _UnwrittenCase,
    only_finishes_added,
)
from tests.commands.test_wp_order import _package
from tests.mx.inspected import inspection_receipt
from tests.test_order_ledger_landed import _commit

if TYPE_CHECKING:
    from collections.abc import Callable, Generator

_REQ = "REQ-0024-catalog-edit-on-record"
_LOCK = "REQ-0025-catalog-lock-on-binding"
_OUT, _OTHER = "OUT-0001-intake", "OUT-0002-other"
_FIRST, _SECOND, _THIRD = "REQ-0001-first", "REQ-0002-second", "REQ-0003-third"
_SPEC = "docs/design/outcomes/OUT-0001-intake.md"
_TS = "2026-12-20T10:00:00+00:00"
_WHO = ("--editor", "claude-code", "--approver", "g0")
_PACKAGE = "RP-0001-stamp"


def _book(event: str, record_id: str, **fields: object) -> None:
    """Append one ledger row, as the verb that writes *event* would."""
    row = {"schema": "gzkit.ledger.v1", "event": event, "id": record_id, "ts": _TS, **fields}
    with _LEDGER.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row) + "\n")


def _stand(outcome: str, *states: str) -> None:
    """Move *outcome* through *states* on ledger rows, each from the one before it."""
    ledger_rows = [r for r in _rows("outcome_transitioned") if r["outcome"] == outcome]
    current = ledger_rows[-1]["to_state"]
    for state in states:
        moved = {"outcome": outcome, "from_state": current, "to_state": state, "evidence": "e"}
        _book("outcome_transitioned", outcome, **moved)
        current = state


def _correct(event: str, record_id: str, disposition: str, at: int = -1) -> None:
    """Correct the ledger's row of *event* on *record_id*, the newest unless *at* says."""
    row = [r for r in _rows(event) if r["id"] == record_id][at]
    _book(
        "ledger_event_corrected", record_id, subject_event=event, subject_id=record_id,
        subject_ts=row["ts"], disposition=disposition, cause="agent-error", reason="R.",
        attestor="g0",
    )  # fmt: skip


class _EditCase(unittest.TestCase):
    """OUT-0001-intake with two REQs and OUT-0002-other with one, each admitted by the verb."""

    @override
    def setUp(self) -> None:
        self.runner = CliRunner()
        self.enterContext(self.runner.isolated_filesystem())
        _quick_init()
        _seed()
        Path(_SPEC).parent.mkdir(parents=True)
        _init_git_repo(Path.cwd(), seed_file=_SPEC)
        self.gz("catalog", "admit", *_admission(reqs=self.drafts("first", "second")))
        self.gz("catalog", "admit", *_admission("other", reqs=self.drafts("third")))

    def drafts(self, *slugs: str) -> str:
        Path("reqs.json").write_text(json.dumps([_draft(s) for s in slugs]), encoding="utf-8")
        return "reqs.json"

    def gz(self, *args: str, code: int = 0) -> str:
        result = self.runner.invoke(main, list(args))
        self.assertEqual(result.exit_code, code, result.output)
        return " ".join(result.output.split())

    def edit(self, record: str, field: str, *values: str, code: int = 0) -> str:
        content = [part for value in values for part in ("--value", value)] or ["--clear"]
        return self.gz("catalog", "edit", record, "--field", field, *content, *_WHO, code=code)

    def failed_edit(self, record: str, field: str, value: str, store: str = "reqs") -> str:
        """Edit through the verb with the store file unwritable, so the edit is booked alone."""
        blocker = _CATALOG / f"{store}.json.gz.tmp"
        blocker.mkdir()
        try:
            output = self.edit(record, field, value, code=3)
        finally:
            blocker.rmdir()
        self.assertIn("is booked on the ledger", output)
        return output

    def refused(self, record: str, field: str, *values: str, code: int = 3) -> str:
        """Edit, assert the refusal, and assert not a byte was written."""
        before = _bytes()
        output = self.edit(record, field, *values, code=code)
        self.assertEqual(_bytes(), before)
        return output

    def approve(self, code: int = 0) -> str:
        args = ("catalog", "approve", "OUT-0001", "--specification", _SPEC, "--attestor", "g0")
        return self.gz(*args, "--operator-text", "I approve it.", code=code)

    def approved(self) -> None:
        """Approve OUT-0001-intake, which leaves it in `specified`."""
        _stand(_OUT, "designing")
        self.approve()

    def stale(self) -> list[str]:
        return stale_approvals(load_catalog(Path.cwd()), Ledger(_LEDGER))

    def held(self, record: str) -> dict[str, Any]:
        records = [*_store("outcomes"), *_store("reqs")]
        return next(entry for entry in records if entry["id"] == record)

    def repair(self) -> str:
        """Hold a repair package and write one repair REQ on it through its verb."""
        packages = {"_doc": "Fixture.", "work_packages": [_package(_PACKAGE, "repair", [1301])]}
        (_CATALOG / "work_packages.json").write_text(json.dumps(packages), encoding="utf-8")
        self.gz("wp", "initiate", _PACKAGE, "--operator-text", "open it")
        self.gz(
            "wp", "req", "new", _PACKAGE, "--slug", "stamp", "--statement", "It imports.",
            "--criterion", "s|o|e", "--kind", "BEHAVIOR", "--problem-report", "1301",
        )  # fmt: skip
        return "REQ-0004-stamp"

    def work_package(self) -> None:
        packages = [_package(_PACKAGE, "repair", [1301]), _package("WP-0002-build", "work", [])]
        packages[1]["outcome"] = _OUT
        payload = {"_doc": "Fixture.", "work_packages": packages}
        (_CATALOG / "work_packages.json").write_text(json.dumps(payload), encoding="utf-8")
        self.gz("wp", "initiate", "WP-0002-build", "--operator-text", "open it")

    _FREEZE = ("--risk-note", "R", "--review-receipt", "v", "--evidence", "E")

    def open_order(self, package: str, slug: str) -> None:
        self.gz(
            "wp", "order", "new", package, "--slug", slug, "--purpose", "P.",
            "--operator-text", "open it",
        )  # fmt: skip

    def ready_to_close_landed(self) -> tuple[str, tuple[str, ...]]:
        """Open a repair order whose final point is signed for a landed commit.

        Returns:
            The repair REQ, and the landed close's call, less the REQ it names.

        """
        repair, order = self.repair(), "RO-0001-close"
        landed = _commit(Path.cwd(), "landed.txt")
        self.open_order(_PACKAGE, "close")
        request = InspectRequest(
            work_package=_PACKAGE, order=order, point=final_point_id(order), model="m",
            root=Path.cwd().as_posix(), landed_commits=(landed,),
            landed_reqs=(BaselinedReq(req=repair, revision=1),),
        )  # fmt: skip
        ledger = Ledger(_LEDGER)
        minted = record_inspection_dispatch(
            load_catalog(Path.cwd()), ledger, request, input_digest=lambda: "inspected"
        )
        ledger.append(
            acceptance_recorded_event(
                order, "review", inspection_receipt(), check_tier="inspection",
                dispatch_id=str(minted.event.dispatch_id), point=final_point_id(order),
            )
        )  # fmt: skip
        close = (
            "wp", "order", "close", order, "--decision", "proceed", "--attestor", "g0",
            "--attestation-text", "It holds.", "--residual-risk", "none", "--evidence", "e",
            "--landed", landed, "--req",
        )  # fmt: skip
        return repair, close


class RecordedEditTests(_EditCase):
    @covers(_REQ)
    def test_an_edit_books_who_what_and_who_approved_and_writes_the_store(self) -> None:
        """Criterion 1."""
        # given an admitted outcome
        before = self.held(_OUT)["owner"]
        # when its owner is edited, by its short form
        self.edit("OUT-0001", "owner", "the crew")
        # then the store holds the new content and one event holds the six facts
        self.assertEqual(self.held(_OUT)["owner"], "the crew")
        (row,) = _rows("catalog_edited")
        facts = ("subject", "field", "before", "after", "editor", "approver")
        self.assertEqual(
            [row[fact] for fact in facts],
            [_OUT, "owner", before, "the crew", "claude-code", "g0"],
        )
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_REQ)
    def test_the_event_is_booked_before_the_store_changes(self) -> None:
        """Statement and criterion 1: a failed store write leaves the edit on the ledger."""
        # given a store whose outcome file cannot be written
        (_CATALOG / "outcomes.json.gz.tmp").mkdir()
        # when an edit is made
        output = self.edit(_OUT, "owner", "the crew", code=3)
        # then the edit is booked, the store is as it was, and the check names the record
        self.assertIn("booked", output)
        self.assertEqual(len(_rows("catalog_edited")), 1)
        self.assertEqual(self.held(_OUT)["owner"], "g0")
        found = audit_catalog(Path.cwd())
        self.assertEqual(len(found), 1, found)
        finding = found[0]
        self.assertIn(_OUT, finding.message)
        self.assertIn("owner", finding.message)

    @covers(_REQ)
    def test_a_clarification_raises_the_counter_and_keeps_proof_and_approval(self) -> None:
        """Criterion 2, for the statement and then the criteria."""
        # given an approved outcome whose first REQ is SATISFIED at its counter
        self.approved()
        proof = {"req": _FIRST, "revision": 1, "commit": "0" * 7, "verdict": "SATISFIED"}
        _book("req_proof_recorded", _FIRST, **proof, evidence="e")
        for counter, field, value in (
            (2, "statement", "The first obligation, more clearly."),
            (3, "criteria", "a state|an outcome|a test"),
        ):
            with self.subTest(field=field):
                # when it is clarified
                self.edit(_FIRST, field, value)
                # then the counter rises by one, the proof still reads SATISFIED and the
                # approval in force is not due for renewal
                self.assertEqual(self.held(_FIRST)["revision"], counter)
                catalog = load_catalog(Path.cwd())
                self.assertIn(_FIRST, satisfied_reqs(catalog, Ledger(_LEDGER)))
                self.assertEqual(self.stale(), [])
        self.assertIn("approved already", self.approve(code=3))
        self.assertEqual(self.held(_FIRST)["criteria"][0]["evidence"], "a test")
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_REQ)
    def test_every_other_editable_field_is_recorded_and_raises_no_counter(self) -> None:
        """Criterion 3, over the closed list."""
        # given a catalog holding what each field's new content names
        repair = self.repair()
        (_CATALOG / "externals.json").write_text(
            json.dumps(
                {"_doc": "F.", "externals": [{"slug": "forge", "name": "Forge", "scope": "S."}]}
            ),
            encoding="utf-8",
        )
        prd = Path("design/prd/PRD-FIXTURE-1.0.0.md")
        prd.parent.mkdir(parents=True, exist_ok=True)
        prd.write_text("## 6. Requirements\n\n### FR-001: Init\n\nInit.\n", encoding="utf-8")
        _book("adr_created", "ADR-0.9.0-governs", lane="heavy")
        edits: tuple[tuple[str, str, tuple[str, ...], object], ...] = (
            (_FIRST, "member_of", (_OTHER,), _OTHER),
            (_FIRST, "derives_from", ("FR-001",), ["FR-001"]),
            (_FIRST, "applies_to", ("linux", "windows"), ["linux", "windows"]),
            (_FIRST, "significant", ("true",), True),
            (_FIRST, "decided_by", ("ADR-0.9.0-governs",), "ADR-0.9.0-governs"),
            (repair, "aligns_to", (_FIRST,), _FIRST),
            (_OUT, "statement", ("Another deliverable.",), "Another deliverable."),
            (_OUT, "modules", ("src/", "docs/"), ["src/", "docs/"]),
            (_OUT, "user_facing", ("true",), True),
            (_OUT, "owner", ("the crew",), "the crew"),
            (_OUT, "depends_on", (_OTHER, "external:forge"), [_OTHER, "external:forge"]),
            (_OUT, "governed_by", ("ADR-0.9.0-governs",), ["ADR-0.9.0-governs"]),
            (_OUT, "feature", ("features/intake.feature",), "features/intake.feature"),
        )
        for record, field, values, after in edits:
            with self.subTest(record=record, field=field):
                # when the field is edited
                self.edit(record, field, *values)
                # then it is recorded and stored, and a requirement's counter stands
                row = _rows("catalog_edited")[-1]
                self.assertEqual((row["subject"], row["field"]), (record, field))
                self.assertEqual(row["after"], after)
                self.assertEqual(self.held(record)[field], after)
                self.assertEqual(self.held(record).get("revision", 1), 1)
        # and the list is closed: these are the fields that raise no counter
        named = {(type(self.record(record)), field) for record, field, _, _ in edits}
        listed = {(model, f) for model, fields in EDITABLE.items() for f in fields}
        counted = {(m, f) for m in (CatalogReq, RepairReq) for f in ("statement", "criteria")}
        self.assertEqual(named | counted, listed)
        self.assertEqual(audit_catalog(Path.cwd()), [])

    def record(self, record: str) -> object:
        catalog = load_catalog(Path.cwd())
        return next(r for r in (*catalog.outcomes, *catalog.reqs) if r.id == record)

    @covers(_REQ)
    def test_an_optional_field_and_a_list_are_cleared(self) -> None:
        """Criterion 3: content may be taken away, and `--clear` says so."""
        # given an outcome that depends on another
        self.edit(_OUT, "depends_on", _OTHER)
        # when the dependency is cleared
        self.edit(_OUT, "depends_on")
        # then the list is empty and the act recorded
        self.assertEqual(self.held(_OUT)["depends_on"], [])
        self.assertEqual(_rows("catalog_edited")[-1]["before"], [_OTHER])


class RefusedEditTests(_EditCase):
    #: What changes each field criteria 2 and 3 leave out, stated here and not read from the
    #: verb's own table: a fixed field has no route; an approval writes `specification` and a
    #: withdrawal `retired` (criterion 12); a clarification raises the counter (criterion 2);
    #: what is promised, and to whom, changes by a requirement that supersedes (the statement).
    _NONE = "No verb changes it"
    _COUNTED = "rises by one with an edit to the statement or criteria"
    _ROUTE: ClassVar[dict[type[Outcome | CatalogReq | RepairReq], dict[str, str]]] = {
        Outcome: {
            "id": _NONE,
            "code": _NONE,
            "capability": _NONE,
            "source": _NONE,
            "specification": "gz catalog approve",
            "retired": "gz catalog withdraw",
        },
        CatalogReq: {
            "id": _NONE,
            "specialization": _NONE,
            "supersedes": _NONE,
            "kind": "gz catalog req --supersedes",
            "revision": _COUNTED,
        },
        RepairReq: {
            "id": _NONE,
            "specialization": _NONE,
            "supersedes": _NONE,
            "kind": "gz wp req new <WP-id> --supersedes",
            "revision": _COUNTED,
            "held_on": "gz wp req new <WP-id> --supersedes",
            "problem_report": "gz wp req new <WP-id> --supersedes",
        },
    }

    @covers(_REQ)
    def test_every_field_no_edit_may_touch_is_refused_naming_its_route(self) -> None:
        """Criterion 4, over every field of the three record models."""
        editable = {
            Outcome: {
                "statement", "modules", "user_facing", "owner", "depends_on", "governed_by",
                "feature",
            },
            CatalogReq: {
                "statement", "criteria", "member_of", "derives_from", "applies_to",
                "significant", "decided_by",
            },
            RepairReq: {"statement", "criteria", "aligns_to"},
        }  # fmt: skip
        records = {Outcome: _OUT, CatalogReq: _FIRST, RepairReq: self.repair()}
        for model, record in records.items():
            routes = self._ROUTE[model]
            self.assertEqual(set(routes), set(model.model_fields) - editable[model])
            for field, route in routes.items():
                with self.subTest(model=model.__name__, field=field):
                    # given a field criteria 2 and 3 do not name, when it is edited
                    output = self.refused(record, field, "anything")
                    # then the refusal names the field and its route, or that it has none
                    self.assertIn(f"{record}'s {field} is not edited.", output)
                    self.assertIn(route, output)
                    if route != self._NONE:
                        self.assertNotIn(self._NONE, output)

    @covers(_REQ)
    def test_a_field_no_record_has_is_refused_naming_the_editable_ones(self) -> None:
        """Criterion 4: a name outside the model is no editable field either."""
        output = self.refused(_OUT, "colour", "red")
        self.assertIn("colour", output)
        self.assertIn("modules", output)

    @covers(_REQ)
    def test_content_the_check_would_refuse_is_refused_with_its_finding(self) -> None:
        """Criterion 8."""
        self.edit(_OTHER, "depends_on", _OUT)
        for record, field, value, finding in (
            (_FIRST, "member_of", "OUT-0099-ghost", "OUT-0099-ghost"),
            (_OUT, "depends_on", _OTHER, "cycle"),
            (_OUT, "modules", "s*/x.py", "names no literal path"),
            (_OUT, "governed_by", "ADR-9.9.9-ghost", "ADR-9.9.9-ghost"),
            (_FIRST, "decided_by", "ADR-9.9.9-ghost", _FIRST),
        ):
            with self.subTest(field=field, value=value):
                self.assertIn(finding, self.refused(record, field, value))

    @covers(_REQ)
    def test_content_the_record_cannot_hold_is_refused_naming_the_field(self) -> None:
        """Criterion 8: a value off the record's own shape never reaches the store."""
        for record, field, values in (
            (_OUT, "user_facing", ("perhaps",)),
            (_OUT, "owner", ("one", "two")),
            (_OUT, "statement", ()),
            (_FIRST, "criteria", ("only|two",)),
            (_FIRST, "member_of", ("RQW1.1",)),
        ):
            with self.subTest(field=field, values=values):
                named = "criterion" if field == "criteria" else field
                self.assertIn(named, self.refused(record, field, *values))

    @covers(_REQ)
    def test_no_approver_unchanged_content_or_an_unheld_record_is_refused(self) -> None:
        """Criterion 9."""
        before = _bytes()
        owner = ("--field", "owner", "--value", "the crew", "--editor", "claude-code")
        # when no approver is named, or a blank one, or no editor
        self.gz("catalog", "edit", _OUT, *owner, code=1)
        blank = self.gz("catalog", "edit", _OUT, *owner, "--approver", " ", code=3)
        self.assertIn("approver", blank)
        named = ("--field", "owner", "--value", "the crew", "--approver", "g0")
        self.gz("catalog", "edit", _OUT, *named, code=1)
        # when the content is the content held
        self.assertIn("already", self.edit(_OUT, "owner", "g0", code=3))
        # when the catalog holds no such record
        self.assertIn("OUT-0099", self.edit("OUT-0099", "owner", "x", code=1))
        self.assertIn("REQ-0099", self.edit("REQ-0099", "statement", "x", code=1))
        # then nothing is written
        self.assertEqual(_bytes(), before)

    @covers(_REQ)
    def test_a_value_and_a_clear_together_or_neither_is_refused(self) -> None:
        """Criterion 1: the new content is stated once."""
        before = _bytes()
        call = ("catalog", "edit", _OUT, "--field", "depends_on", *_WHO)
        self.gz(*call, code=1)
        self.gz(*call, "--value", _OTHER, "--clear", code=1)
        self.assertEqual(_bytes(), before)

    @covers(_REQ)
    def test_a_record_changed_by_hand_is_not_edited(self) -> None:
        """Statement: an edit builds on the last booked form, never on a hand-written one."""
        text = (_CATALOG / "outcomes.json").read_text(encoding="utf-8")
        (_CATALOG / "outcomes.json").write_text(
            text.replace("Admit an outcome.", "By hand."), encoding="utf-8"
        )
        self.assertIn("statement", self.refused(_OUT, "owner", "the crew"))

    @covers(_REQ)
    def test_a_blank_editor_is_refused(self) -> None:
        """Criterion 1: the event holds who made the edit."""
        before = _bytes()
        call = ("--field", "owner", "--value", "the crew", "--editor", " ", "--approver", "g0")
        self.assertIn("editor", self.gz("catalog", "edit", _OUT, *call, code=3))
        self.assertEqual(_bytes(), before)

    @covers(_REQ)
    def test_an_edit_of_a_record_with_no_start_is_never_composed(self) -> None:
        """Statement: a form is a start as changed since, so an edit needs a start to change."""
        ledger, name = Ledger(_LEDGER), "REQ-0099-unstarted"
        edit = CatalogEdit(
            load_catalog(Path.cwd()), name, "statement", "Old.", "New.", "claude-code", "g0"
        )
        with self.assertRaisesRegex(CatalogLedgerError, f"{name} has no start on the ledger"):
            compose_edit(ledger, edit)


class CureTests(_EditCase):
    """Criteria 1 and 8: an edit is refused for a finding it causes, never for one it cures."""

    _PRD = Path("design/prd/PRD-FIXTURE-1.0.0.md")

    def needs(self, *frs: str) -> None:
        """Hold a PRD whose live requirements are *frs* alone."""
        self._PRD.parent.mkdir(parents=True, exist_ok=True)
        body = "".join(f"### {fr}: Need\n\nNeeded.\n\n" for fr in frs)
        self._PRD.write_text(f"## 6. Requirements\n\n{body}", encoding="utf-8")

    def broken(self, *reqs: str) -> None:
        """Break each requirement from outside: the PRD need it derives from is revised away."""
        self.needs("FR-001")
        for req in reqs:
            self.edit(req, "derives_from", "FR-001")
        self.needs("FR-002")
        (finding,) = audit_catalog(Path.cwd())
        for req in reqs:
            self.assertIn(f"{req} -> FR-001", finding.message)

    @covers(_REQ)
    def test_an_edit_cures_a_requirement_a_revised_prd_broke(self) -> None:
        self.broken(_FIRST)
        self.edit(_FIRST, "derives_from", "FR-002")
        self.assertEqual(self.held(_FIRST)["derives_from"], ["FR-002"])
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_REQ)
    def test_two_requirements_one_change_broke_are_each_cured_by_their_own_edit(self) -> None:
        """One check names both in one message; curing one shortens it, in either order."""
        for order in ((_FIRST, _SECOND), (_SECOND, _FIRST)):
            with self.subTest(order=order):
                self.broken(*order)
                for req in order:
                    self.edit(req, "derives_from", "FR-002")
                self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_REQ)
    def test_a_new_break_is_refused_while_the_check_already_fails_for_another(self) -> None:
        self.broken(_FIRST)
        # when another requirement, or the same one, takes a need no PRD holds
        for req in (_SECOND, _FIRST):
            with self.subTest(req=req):
                self.assertIn(f"{req} -> FR-009", self.refused(req, "derives_from", "FR-009"))
        # and an entry kept beside a new one does not excuse the new one
        self.refused(_FIRST, "derives_from", "FR-001", "FR-009")

    @covers(_REQ)
    def test_an_edit_to_a_field_at_no_fault_is_taken_while_its_record_is_broken(self) -> None:
        self.broken(_FIRST)
        self.edit(_FIRST, "statement", "Clearer.")
        self.assertEqual(self.held(_FIRST)["revision"], 2)

    @covers(_REQ)
    def test_a_record_changed_by_hand_is_still_refused_beside_a_curable_finding(self) -> None:
        """Statement: an edit never launders a hand edit, its own record's or another's."""
        self.broken(_FIRST)
        store = _CATALOG / "reqs.json"
        text = store.read_text(encoding="utf-8")
        for changed in ("The first obligation holds.", "The second obligation holds."):
            with self.subTest(changed=changed):
                self.assertIn(changed, text)
                store.write_text(text.replace(changed, "By hand."), encoding="utf-8")
                output = self.refused(_FIRST, "derives_from", "FR-002")
                self.assertIn("differs from its last booked form in statement", output)
                self.assertIn(changed, output)

    @covers(_REQ)
    def test_an_edit_cures_an_outcome_whose_governing_adr_is_voided(self) -> None:
        for adr in ("ADR-0.9.0-governs", "ADR-0.8.0-holds"):
            _book("adr_created", adr, lane="heavy")
        self.edit(_OUT, "governed_by", "ADR-0.9.0-governs")
        _correct("adr_created", "ADR-0.9.0-governs", "void")
        (finding,) = audit_catalog(Path.cwd())
        self.assertIn("ADR-0.9.0-governs", finding.message)
        self.edit(_OUT, "governed_by", "ADR-0.8.0-holds")
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_REQ)
    def test_two_requirements_a_voided_adr_decided_are_each_cured_by_their_own_edit(self) -> None:
        """The one-value field, where nothing is left of the content that was at fault."""
        for adr in ("ADR-0.9.0-governs", "ADR-0.8.0-holds"):
            _book("adr_created", adr, lane="heavy")
        for req in (_FIRST, _SECOND):
            self.edit(req, "significant", "true")
            self.edit(req, "decided_by", "ADR-0.9.0-governs")
        _correct("adr_created", "ADR-0.9.0-governs", "void")
        self.edit(_FIRST, "decided_by", "ADR-0.8.0-holds")
        self.edit(_SECOND, "decided_by")
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_REQ)
    def test_a_structure_fault_is_refused_with_the_content_that_repairs_it(self) -> None:
        """The later checks do not run over one, so `gz validate --catalog` cannot name it."""
        # given a module changed by hand to one that names no path
        store = _CATALOG / "outcomes.json"
        text = store.read_text(encoding="utf-8")
        store.write_text(text.replace('"src/"', '"s*/x.py"', 1), encoding="utf-8")
        # when another record is edited, then the refusal names the fault and the booked content
        output = self.refused(_FIRST, "statement", "Clearer.")
        self.assertIn("names no literal path", output)
        self.assertIn('{"modules": ["src/"]}', output)
        # and restoring that content is what lets the edit through
        store.write_text(text, encoding="utf-8")
        self.edit(_FIRST, "statement", "Clearer.")

    @covers(_REQ)
    def test_a_writer_refused_for_a_standing_finding_names_the_edit_that_cures_it(self) -> None:
        """`gz catalog req` still refuses while any finding stands; the way out is the edit."""
        self.broken(_FIRST)
        call = (
            "catalog", "req", "--outcome", _OUT, "--slug", "fourth", "--statement", "S.",
            "--criterion", "s|o|e", "--kind", "BEHAVIOR",
        )  # fmt: skip
        self.assertIn("uv run gz catalog edit", self.gz(*call, code=3))
        self.edit(_FIRST, "derives_from", "FR-002")
        self.gz(*call)


class CorrectedActTests(_EditCase):
    """Statement: a discharged act was true when written, and only a voided one never happened."""

    @covers(_REQ)
    def test_a_discharged_edit_still_counts(self) -> None:
        self.edit(_OUT, "owner", "the crew")
        _correct("catalog_edited", _OUT, "discharged")
        self.assertEqual([f.message for f in audit_catalog(Path.cwd())], [])

    @covers(_REQ)
    def test_a_discharged_start_still_counts(self) -> None:
        """A catalog requirement's admission and a repair requirement's start alike."""
        repair = self.repair()
        _correct("catalog_req_admitted", _FIRST, "discharged")
        _correct("repair_req_started", repair, "discharged")
        self.assertEqual([f.message for f in audit_catalog(Path.cwd())], [])
        self.edit(repair, "statement", "Clearer.")

    @covers(_REQ)
    def test_a_discharged_intake_the_store_lacks_is_still_named_and_restored(self) -> None:
        """The start counts in the booked form, so the record it started is still owed."""
        _correct("outcome_transitioned", _OTHER, "discharged")
        payload = json.loads((_CATALOG / "outcomes.json").read_text(encoding="utf-8"))
        payload["outcomes"] = [o for o in payload["outcomes"] if o["id"] != _OTHER]
        (_CATALOG / "outcomes.json").write_text(json.dumps(payload), encoding="utf-8")
        found = " ".join(finding.message for finding in audit_catalog(Path.cwd()))
        self.assertIn(f"gz catalog admit --resume {_OTHER}", found)
        self.gz("catalog", "admit", "--resume", _OTHER)
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_REQ)
    def test_a_discharged_approval_still_wrote_the_specification(self) -> None:
        # given an outcome approved, then renewed at another document
        self.approved()
        later = "docs/design/outcomes/OUT-0001-later.md"
        _commit(Path.cwd(), later)
        row = _rows("outcome_specification_approved")[-1]
        _book(
            "outcome_specification_approved", _OUT, outcome=_OUT, specification=later,
            commit=row["commit"], reqs=row["reqs"], attestor="g0", operator_text="I approve it.",
        )  # fmt: skip
        self.gz("catalog", "approve", _OUT, "--resume")
        self.assertEqual(self.held(_OUT)["specification"], later)
        # when the renewal is discharged
        _correct("outcome_specification_approved", _OUT, "discharged")
        # then the field it wrote is still the booked one, for the check and the resume alike
        self.assertEqual([f.message for f in audit_catalog(Path.cwd())], [])
        self.gz("catalog", "approve", _OUT, "--resume")
        self.assertEqual(self.held(_OUT)["specification"], later)

    @covers(_REQ)
    def test_a_discharged_edit_of_a_promise_still_owes_the_renewal(self) -> None:
        """Criterion 5: the promise reads as edited, so the approval no longer covers it."""
        self.approved()
        self.edit(_OUT, "statement", "A clearer promise.")
        _correct("catalog_edited", _OUT, "discharged")
        self.assertEqual(self.stale(), [_OUT])
        self.approve()
        self.assertEqual(self.stale(), [])

    @covers(_REQ)
    def test_a_voided_edit_does_not_count(self) -> None:
        self.edit(_OUT, "owner", "the crew")
        _correct("catalog_edited", _OUT, "void")
        found = " ".join(finding.message for finding in audit_catalog(Path.cwd()))
        self.assertIn(f"{_OUT} differs from its last booked form in owner", found)
        self.assertIn('{"owner": "g0"}', found)


class RenewalTests(_EditCase):
    #: The rows that bring an outcome from `designing` to each state an approval is taken in.
    _RENEWABLE: ClassVar[dict[str, tuple[str, ...]]] = {
        "designing": ("designing",),
        "specified": (),
        "verified": ("verified",),
    }
    #: Every other state, from `specified`.
    _OTHERWISE = ("queued", "validated", "released", "blocked", "deferred", "withdrawn")

    def edits(self) -> dict[str, Callable[[], None]]:
        """The three edits that change what an approval of OUT-0001-intake covers."""
        return {
            "statement": lambda: self.promise(_OUT, "statement", "A clearer promise."),
            "out": lambda: self.promise(_FIRST, "member_of", _OTHER),
            "into": lambda: self.promise(_THIRD, "member_of", _OUT),
        }

    def promise(self, record: str, field: str, value: str) -> None:
        self.edit(record, field, value)

    @covers(_REQ)
    def test_an_edited_promise_is_due_for_a_renewal_that_is_then_accepted(self) -> None:
        """Criterion 5, for each edit in each state that takes an approval."""
        # given a second REQ in the other outcome, so an edit never empties it
        self.approved()
        self.gz(
            "catalog", "req", "--outcome", _OTHER, "--slug", "fourth", "--statement", "S.",
            "--criterion", "s|o|e", "--kind", "BEHAVIOR",
        )  # fmt: skip
        store, ledger = _CATALOG / "reqs.json", _LEDGER.read_bytes()
        reqs, outcomes = store.read_bytes(), (_CATALOG / "outcomes.json").read_bytes()
        for state, moves in self._RENEWABLE.items():
            for name, edit in self.edits().items():
                with self.subTest(state=state, edit=name):
                    _LEDGER.write_bytes(ledger)
                    store.write_bytes(reqs)
                    (_CATALOG / "outcomes.json").write_bytes(outcomes)
                    _stand(_OUT, *moves)
                    self.assertEqual(self.stale(), [])
                    # when the promise is edited
                    edit()
                    # then the renewal is due, and accepted at the same document and commit
                    self.assertEqual(self.stale(), [_OUT])
                    self.approve()
                    first, last = _rows("outcome_specification_approved")
                    self.assertEqual(first["commit"], last["commit"])
                    self.assertEqual(self.stale(), [])
                    # and with nothing due, the same approval is refused as before
                    self.assertIn("approved already", self.approve(code=3))

    @covers(_REQ)
    def test_a_requirement_moved_out_and_back_still_owes_the_renewal(self) -> None:
        """Criterion 5: the set reads as approved again, and the approval is still due."""
        self.approved()
        self.edit(_FIRST, "member_of", _OTHER)
        self.edit(_FIRST, "member_of", _OUT)
        self.assertEqual(self.stale(), [_OUT])
        self.approve()
        self.assertEqual(self.stale(), [])

    @covers(_REQ)
    def test_an_edit_no_renewal_could_follow_is_refused_naming_the_state(self) -> None:
        """Criterion 6, over every other state; it governs where criterion 5 also fits."""
        self.approved()
        ledger = _LEDGER.read_bytes()
        calls = (
            (_OUT, "statement", "A clearer promise."),
            (_FIRST, "member_of", _OTHER),
            (_THIRD, "member_of", _OUT),
        )
        for state in self._OTHERWISE:
            for record, field, value in calls:
                with self.subTest(state=state, record=record, field=field):
                    # given the approved outcome in a state that takes no approval
                    _LEDGER.write_bytes(ledger)
                    _stand(_OUT, state)
                    if state == "withdrawn":
                        self.retire(_OUT)
                    # when what it promised is edited, then it is refused, naming both
                    output = self.refused(record, field, value)
                    self.assertIn(_OUT, output)
                    self.assertIn(state, output)

    def retire(self, outcome: str) -> None:
        """Set the outcome retired, as its withdrawal does."""
        payload = json.loads((_CATALOG / "outcomes.json").read_text(encoding="utf-8"))
        for entry in payload["outcomes"]:
            entry["retired"] = entry["retired"] or entry["id"] == outcome
        (_CATALOG / "outcomes.json").write_text(json.dumps(payload), encoding="utf-8")

    @covers(_REQ)
    def test_an_approved_outcome_is_never_left_with_no_requirement(self) -> None:
        """Criterion 6."""
        self.approved()
        self.edit(_FIRST, "member_of", _OTHER)
        output = self.refused(_SECOND, "member_of", _OTHER)
        self.assertIn(_OUT, output)
        self.assertIn("specified", output)

    @covers(_REQ)
    def test_a_move_into_an_outcome_that_takes_no_requirement_is_refused(self) -> None:
        """Criterion 7, the outcome never approved."""
        ledger = _LEDGER.read_bytes()
        for state in ("validated", "released", "withdrawn"):
            with self.subTest(state=state):
                _LEDGER.write_bytes(ledger)
                _stand(_OTHER, state)
                if state == "withdrawn":
                    self.retire(_OTHER)
                output = self.refused(_FIRST, "member_of", _OTHER)
                self.assertIn(_OTHER, output)
                self.assertIn(state, output)

    @covers(_REQ)
    def test_an_unapproved_outcome_is_edited_in_any_state_that_takes_requirements(self) -> None:
        """Criterion 5 and 6 bind approved outcomes alone."""
        _stand(_OUT, "blocked")
        self.edit(_OUT, "statement", "A clearer promise.")
        self.edit(_FIRST, "member_of", _OTHER)
        self.assertEqual(self.stale(), [])


class UnverifiedStartTests(_EditCase):
    @override
    def setUp(self) -> None:
        """Hold one repair REQ whose start is booked marked unverified."""
        super().setUp()
        self.req = self.repair()
        rows = [json.loads(line) for line in _LEDGER.read_text("utf-8").splitlines() if line]
        for row in rows:
            if row["event"] == "repair_req_started":
                row |= {"commit": "0" * 40, "unverified": True}
        _LEDGER.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")

    def accept(self, *mark: str, code: int = 0) -> str:
        return self.gz("wp", "req", "accept-start", self.req, *mark, code=code)

    @covers(_REQ)
    def test_an_unverified_record_takes_no_edit(self) -> None:
        """Criterion 15."""
        output = self.refused(self.req, "statement", "It imports again.")
        self.assertIn("unverified", output)
        self.assertIn("gz wp req accept-start", output)

    @covers(_REQ)
    def test_the_operators_words_clear_the_mark_and_change_no_content(self) -> None:
        """Criterion 16."""
        stores = {k: v for k, v in _bytes().items() if k != str(_LEDGER)}
        # when the operator accepts the start
        self.accept("--attestor", "g0", "--operator-text", "It reads as I wrote it.")
        # then both are booked, no content changes, and the record is edited as any other
        (row,) = _rows("repair_req_start_accepted")
        self.assertEqual(
            (row["req"], row["attestor"], row["operator_text"]),
            (self.req, "g0", "It reads as I wrote it."),
        )
        self.assertEqual({k: v for k, v in _bytes().items() if k != str(_LEDGER)}, stores)
        self.edit(self.req, "statement", "It imports again.")
        self.assertEqual(self.held(self.req)["revision"], 2)

    @covers(_REQ)
    def test_an_acceptance_missing_either_mark_is_refused(self) -> None:
        """Criterion 16."""
        before = _bytes()
        for mark in (
            ("--attestor", "g0"),
            ("--operator-text", "Yes."),
            ("--attestor", " ", "--operator-text", "Yes."),
            ("--attestor", "g0", "--operator-text", " "),
        ):
            with self.subTest(mark=mark):
                self.assertIn("--operator-text", self.accept(*mark, code=3))
        self.assertEqual(_bytes(), before)
        self.assertIn("unverified", self.refused(self.req, "statement", "It imports again."))

    @covers(_REQ)
    def test_only_an_unverified_start_is_accepted_and_only_once(self) -> None:
        """Criterion 16: the act clears a mark, so there must be one."""
        mark = ("--attestor", "g0", "--operator-text", "Yes.")
        self.accept(*mark)
        before = _bytes()
        self.accept(*mark, code=3)
        self.gz("wp", "req", "accept-start", _FIRST, *mark, code=1)
        self.assertEqual(_bytes(), before)

    @covers(_REQ)
    def test_a_subagents_stamped_call_never_accepts_a_start(self) -> None:
        """Criterion 16: the acceptance is the operator's act."""
        before = _bytes()
        with patch("gzkit.cli.main.is_stamped", return_value=True):
            output = self.accept("--attestor", "g0", "--operator-text", "Yes.", code=3)
        self.assertIn("subagent", output)
        self.assertEqual(_bytes(), before)


class BookedFormTests(_EditCase):
    """Statement and criterion 17: a freeze or a landed close reads the last booked form.

    A requirement in another form than the ledger holds is never bound: once the store was
    restored it would stand at another counter than the one bound, and locked.
    """

    def freeze_refused(self, *call: str) -> str:
        """Bind REQ-0001-first by *call*, assert the refusal and that nothing was written."""
        return self.bind_refused(*call, "--baseline", f"{_FIRST}@1", *self._FREEZE)

    def bind_refused(self, *call: str) -> str:
        before = _bytes()
        result = self.runner.invoke(main, list(call))
        self.assertEqual(result.exit_code, 3, result.output)
        self.assertEqual(_bytes(), before)
        return " ".join(result.output.split())

    @covers(_REQ)
    def test_an_order_does_not_freeze_a_requirement_whose_edit_is_unwritten(self) -> None:
        # given an opened order, and an edit of its requirement booked and not written
        self.work_package()
        self.open_order("WP-0002-build", "build")
        self.failed_edit(_FIRST, "statement", "Clearer.")
        # when the order freezes the old form, then it is refused, naming record and field
        output = self.freeze_refused("wp", "order", "freeze", "WO-0001-build")
        self.assertIn(f"{_FIRST} differs from its last booked form in revision, statement", output)

    @covers(_REQ)
    def test_a_package_does_not_freeze_a_requirement_whose_edit_is_unwritten(self) -> None:
        self.work_package()
        self.failed_edit(_FIRST, "statement", "Clearer.")
        output = self.freeze_refused("wp", "freeze", "WP-0002-build")
        self.assertIn(f"{_FIRST} differs from its last booked form in revision, statement", output)

    @covers(_REQ)
    def test_a_landed_close_does_not_take_a_requirement_whose_edit_is_unwritten(self) -> None:
        repair, close = self.ready_to_close_landed()
        self.failed_edit(repair, "statement", "Clearer.")
        output = self.bind_refused(*close, f"{repair}@1")
        self.assertIn(f"{repair} differs from its last booked form in revision, statement", output)

    @covers(_REQ)
    def test_an_order_does_not_freeze_what_a_hand_changed_on_the_outcome(self) -> None:
        """The freeze seals the outcome's modules, so its form is read too."""
        self.work_package()
        self.open_order("WP-0002-build", "build")
        store = _CATALOG / "outcomes.json"
        payload = json.loads(store.read_text(encoding="utf-8"))
        payload["outcomes"][0]["modules"] = ["src/", "docs/"]
        store.write_text(json.dumps(payload), encoding="utf-8")
        output = self.freeze_refused("wp", "order", "freeze", "WO-0001-build")
        self.assertIn(f"{_OUT} differs from its last booked form in modules", output)

    @covers(_REQ)
    def test_an_order_does_not_freeze_a_requirement_changed_by_hand(self) -> None:
        self.work_package()
        self.open_order("WP-0002-build", "build")
        store = _CATALOG / "reqs.json"
        text = store.read_text(encoding="utf-8")
        store.write_text(text.replace("The first obligation holds.", "By hand."), encoding="utf-8")
        output = self.freeze_refused("wp", "order", "freeze", "WO-0001-build")
        self.assertIn(f"{_FIRST} differs from its last booked form in statement", output)

    def rewrite_starts(self, change: Callable[[dict[str, Any]], dict[str, Any] | None]) -> None:
        """Rewrite each repair REQ's start row by *change*; None takes the row out."""
        rows = [json.loads(line) for line in _LEDGER.read_text("utf-8").splitlines() if line]
        kept = [change(r) if r["event"] == "repair_req_started" else r for r in rows]
        lines = [json.dumps(row) + "\n" for row in kept if row is not None]
        _LEDGER.write_text("".join(lines), encoding="utf-8")

    @covers(_REQ)
    def test_a_requirement_with_no_start_is_not_bound(self) -> None:
        """Statement: every stored record is read against its form, so one with none fails."""
        repair, close = self.ready_to_close_landed()
        self.rewrite_starts(lambda _row: None)
        output = self.bind_refused(*close, f"{repair}@1")
        self.assertIn(f"{repair} has no start on the ledger", output)
        self.assertIn(f"gz wp req record-start {repair}", output)

    @covers(_REQ)
    def test_an_unverified_start_that_matches_is_no_difference(self) -> None:
        """Criterion 15: the mark is named by the check and holds the edit alone."""
        repair, close = self.ready_to_close_landed()
        self.rewrite_starts(lambda row: row | {"commit": "0" * 40, "unverified": True})
        self.gz(*close, f"{repair}@1")
        self.assertEqual(_rows("order_transitioned")[-1]["to_state"], "closed")

    def by_hand(self, record: str, field: str, content: object) -> None:
        """Change one field of a stored requirement in the file, booking nothing."""
        payload = json.loads((_CATALOG / "reqs.json").read_text(encoding="utf-8"))
        for entry in payload["reqs"]:
            entry[field] = content if entry["id"] == record else entry[field]
        (_CATALOG / "reqs.json").write_text(json.dumps(payload), encoding="utf-8")

    @covers(_REQ)
    def test_a_freeze_names_the_resume_that_writes_an_approved_specification(self) -> None:
        # given an approval booked whose store write failed
        self.work_package()
        self.open_order("WP-0002-build", "build")
        _stand(_OUT, "designing")
        blocker = _CATALOG / "outcomes.json.gz.tmp"
        blocker.mkdir()
        self.approve(code=3)
        blocker.rmdir()
        # when an order freezes the outcome's requirement
        output = self.freeze_refused("wp", "order", "freeze", "WO-0001-build")
        # then the refusal names the approval's resume and not the edit, which refuses the field
        self.assertIn(f"gz catalog approve {_OUT} --resume", output)
        self.assertNotIn("gz catalog edit", output)
        # and that step is what lets the freeze through
        self.gz("catalog", "approve", _OUT, "--resume")
        freeze = ("wp", "order", "freeze", "WO-0001-build", "--baseline", f"{_FIRST}@1")
        self.gz(*freeze, *self._FREEZE)

    @covers(_REQ)
    def test_a_freeze_names_no_edit_for_a_field_no_edit_may_change(self) -> None:
        """The counter is never set, so a hand-raised one is only restored."""
        self.work_package()
        self.open_order("WP-0002-build", "build")
        self.by_hand(_FIRST, "revision", 2)
        output = self.freeze_refused("wp", "order", "freeze", "WO-0001-build")
        self.assertIn('{"revision": 1}: restore it', output)
        self.assertNotIn("gz catalog edit", output)

    @covers(_REQ)
    def test_a_freeze_names_a_step_for_each_field_that_differs(self) -> None:
        """An unwritten approval beside a hand edit: the resume writes the one field alone."""
        self.work_package()
        self.open_order("WP-0002-build", "build")
        self.approved()
        store = _CATALOG / "outcomes.json"
        payload = json.loads(store.read_text(encoding="utf-8"))
        payload["outcomes"][0] |= {"specification": None, "owner": "by hand"}
        store.write_text(json.dumps(payload), encoding="utf-8")
        output = self.freeze_refused("wp", "order", "freeze", "WO-0001-build")
        self.assertIn("restore owner", output)
        self.assertIn(f"gz catalog approve {_OUT} --resume", output)


class RaceTests(_EditCase):
    """Criterion 17: each act checks what the other wrote, under the ledger's one write lock.

    The second writer is put where a race puts it: after the first act's verb read the store and
    before it takes the lock.
    """

    def once(self, act: Callable[[], object]) -> Callable[[], None]:
        waiting = [act]

        def run() -> None:
            if waiting:
                waiting.pop()()

        return run

    def between(self, module: object, name: str, real: Any, act: Callable[[], object]) -> Any:
        """Patch *name* on *module* to run *act* just before the real writer runs."""
        first = self.once(act)

        def raced(*args: Any, **kwargs: Any) -> object:
            first()
            return real(*args, **kwargs)

        return patch.object(module, name, raced)

    @covers(_REQ)
    def test_an_orders_freeze_reads_the_edit_booked_before_it(self) -> None:
        self.work_package()
        self.open_order("WP-0002-build", "build")
        edit = lambda: self.edit(_FIRST, "statement", "Clearer.")  # noqa: E731
        real = record_order_transition
        with self.between(order_commands, "record_order_transition", real, edit):
            output = self.gz(
                "wp", "order", "freeze", "WO-0001-build", "--baseline", f"{_FIRST}@1",
                *self._FREEZE, code=3,
            )  # fmt: skip
        self.assertIn(f"{_FIRST} at revision 1", output)
        self.assertEqual([r["to_state"] for r in _rows("order_transitioned")], ["opened"])

    @covers(_REQ)
    def test_an_orders_freeze_seals_the_modules_an_edit_wrote_before_it(self) -> None:
        self.work_package()
        self.open_order("WP-0002-build", "build")
        edit = lambda: self.edit(_OUT, "modules", "src/", "docs/")  # noqa: E731
        real = record_order_transition
        with self.between(order_commands, "record_order_transition", real, edit):
            self.gz(
                "wp", "order", "freeze", "WO-0001-build", "--baseline", f"{_FIRST}@1",
                *self._FREEZE,
            )  # fmt: skip
        self.assertEqual(_rows("order_transitioned")[-1]["modules"], ["src/", "docs/"])

    @covers(_REQ)
    def test_a_packages_freeze_reads_the_edit_booked_before_it(self) -> None:
        self.work_package()
        edit = lambda: self.edit(_FIRST, "member_of", _OTHER)  # noqa: E731
        real = record_work_package_transition
        with self.between(wp_commands, "record_work_package_transition", real, edit):
            output = self.gz(
                "wp", "freeze", "WP-0002-build", "--baseline", f"{_FIRST}@1", *self._FREEZE, code=3
            )
        self.assertIn(f"{_FIRST} is a member of {_OTHER}", output)
        self.assertEqual([r["to_state"] for r in _rows("work_package_transitioned")], ["initiated"])

    @covers(_REQ)
    def test_a_landed_close_reads_the_edit_booked_before_it(self) -> None:
        # given an opened repair order whose final point is signed for a landed commit
        repair, close = self.ready_to_close_landed()
        # when the requirement is edited after the close read the store and before it books
        edit = lambda: self.edit(repair, "statement", "Clearer.")  # noqa: E731
        real = record_order_transition
        with self.between(order_commands, "record_order_transition", real, edit):
            output = self.gz(*close, f"{repair}@1", code=3)
        # then the close is refused on the counter the edit raised, and nothing is closed
        self.assertIn(f"{repair}@1 is not a REQ the catalog holds at its current", output)
        self.assertEqual([r["to_state"] for r in _rows("order_transitioned")], ["opened"])

    @covers(_REQ)
    def test_an_edit_reads_the_edit_booked_before_it(self) -> None:
        """Two edits of one field: the later's `before` is what the earlier wrote."""
        first = lambda: self.edit(_FIRST, "statement", "Clearer.")  # noqa: E731
        real = catalog_edit.book_edit
        with self.between(catalog_edit, "book_edit", real, first):
            self.edit(_FIRST, "statement", "Clearest.")
        self.assertEqual(
            [r["before"] for r in _rows("catalog_edited")],
            ["The first obligation holds.", "Clearer."],
        )
        self.assertEqual(self.held(_FIRST)["revision"], 3)

    @covers(_REQ)
    def test_an_edit_reads_the_withdrawal_booked_before_it(self) -> None:
        """The withdrawal and the reopening ride `outcome_transitioned`; its row stands for one."""
        real = catalog_edit.book_edit
        withdrawn = lambda: _stand(_OTHER, "withdrawn")  # noqa: E731
        with self.between(catalog_edit, "book_edit", real, withdrawn):
            output = self.edit(_FIRST, "member_of", _OTHER, code=3)
        self.assertIn(_OTHER, output)
        self.assertEqual(_rows("catalog_edited"), [])

    @covers(_LOCK)
    def test_an_edit_reads_the_freeze_booked_before_it(self) -> None:
        """REQ-0025: the lock is read under the ledger's lock, so the race is not lost."""
        self.work_package()
        self.open_order("WP-0002-build", "build")
        freeze = lambda: self.gz(  # noqa: E731
            "wp", "order", "freeze", "WO-0001-build", "--baseline", f"{_FIRST}@1", *self._FREEZE
        )
        real = catalog_edit.book_edit
        with self.between(catalog_edit, "book_edit", real, freeze):
            output = self.edit(_FIRST, "statement", "Clearer.", code=3)
        self.assertIn("WO-0001-build", output)
        self.assertEqual(_rows("catalog_edited"), [])


class OverlapTests(_EditCase):
    """Criterion 17: an act that arrives while an edit holds the one write lock waits for it.

    The edit is stopped between its booking and the end of its store write. The later act runs on
    a second thread, and the edit goes on only once that act is waiting for the lock or has ended,
    so nothing here is timed. An act that ended has not waited.
    """

    #: A guard against a hang, never what an assertion rests on.
    _HANG = 30.0

    def overlapped(self, later: Callable[[], None], record: str = _FIRST) -> str:
        """Run *later* while an edit of *record*'s statement holds the lock.

        Returns:
            What refused the later act, or nothing when it was booked.

        """
        lock, write = ledger_module.exclusive_file_lock, catalog_edit.set_record_fields
        settled, holders, waited, refusals = threading.Event(), [], [], []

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

        def held_write(*args: Any, **kwargs: Any) -> bool:
            if thread.ident is None:
                self.assertEqual(len(_rows("catalog_edited")), 1)
                thread.start()
                self.assertTrue(settled.wait(self._HANG), "the later act neither waited nor ended")
            return write(*args, **kwargs)

        with (
            contextlib.redirect_stdout(io.StringIO()),
            patch.object(ledger_module, "exclusive_file_lock", watched),
            patch.object(catalog_edit, "set_record_fields", held_write),
        ):
            self.edit(record, "statement", "Clearer.")
            thread.join(self._HANG)
        self.assertFalse(thread.is_alive(), "the later act never ended")
        self.assertEqual(waited, [True], f"the later act did not wait for the lock: {refusals}")
        return " ".join(refusals)

    _SEAL: ClassVar[dict[str, object]] = {
        "to_state": "frozen", "risk_note": "R", "review_receipt": "v", "evidence": "E",
    }  # fmt: skip

    @covers(_REQ)
    def test_an_orders_freeze_waits_for_the_edit_and_is_judged_on_what_it_wrote(self) -> None:
        self.work_package()
        self.open_order("WP-0002-build", "build")
        refusal = self.overlapped(
            lambda: order_commands.wp_order_transition_cmd(
                fields={**self._SEAL, "order": "WO-0001-build"},
                baseline=[f"{_FIRST}@1"],
                as_json=True,
            )
        )
        self.assertIn(f"{_FIRST} at revision 1 is not a REQ the catalog holds", refusal)
        self.assertEqual([r["to_state"] for r in _rows("order_transitioned")], ["opened"])

    @covers(_REQ)
    def test_a_packages_freeze_waits_for_the_edit_and_is_judged_on_what_it_wrote(self) -> None:
        self.work_package()
        refusal = self.overlapped(
            lambda: wp_commands.wp_transition_cmd(
                fields={**self._SEAL, "work_package": "WP-0002-build"},
                baseline=[f"{_FIRST}@1"],
                as_json=True,
            )
        )
        self.assertIn(f"{_FIRST} at revision 1 is not a REQ the catalog holds", refusal)
        self.assertEqual([r["to_state"] for r in _rows("work_package_transitioned")], ["initiated"])

    @covers(_REQ)
    def test_an_edit_waits_for_the_edit_and_builds_on_what_it_wrote(self) -> None:
        refusal = self.overlapped(
            lambda: catalog_edit.catalog_edit_cmd(
                record=_FIRST, field="statement", values=["Clearest."], clear=False,
                editor="claude-code", approver="g0", as_json=True,
            )
        )  # fmt: skip
        self.assertEqual(refusal, "")
        self.assertEqual([r["before"] for r in _rows("catalog_edited")][1:], ["Clearer."])
        self.assertEqual(self.held(_FIRST)["statement"], "Clearest.")
        self.assertEqual(self.held(_FIRST)["revision"], 3)

    @covers(_REQ)
    def test_a_landed_close_waits_for_the_edit_and_is_judged_on_what_it_wrote(self) -> None:
        repair, close = self.ready_to_close_landed()
        fields: dict[str, object] = {
            "order": "RO-0001-close", "decision": "proceed", "attestor": "g0",
            "attestation_text": "It holds.", "residual_risk": "none", "evidence": "e",
        }  # fmt: skip
        refusal = self.overlapped(
            lambda: order_commands.wp_order_close_cmd(
                fields=fields,
                called_by_subagent=False,
                as_json=True,
                landed=[close[close.index("--landed") + 1]],
                reqs=[f"{repair}@1"],
            ),
            repair,
        )
        self.assertIn(f"{repair}@1 is not a REQ the catalog holds at its current", refusal)
        self.assertEqual([r["to_state"] for r in _rows("order_transitioned")], ["opened"])


class _LockCase(_EditCase):
    """The acts that bind, close and withdraw, over the two admitted outcomes."""

    @override
    def setUp(self) -> None:
        super().setUp()
        prd = Path("design/prd/PRD-FIXTURE-1.0.0.md")
        prd.parent.mkdir(parents=True, exist_ok=True)
        prd.write_text("## 6. Requirements\n\n### FR-001: Init\n\nInit.\n", encoding="utf-8")
        _book("adr_created", "ADR-0.9.0-governs", lane="heavy")

    def freeze_by(self, kind: str) -> str:
        """Bind REQ-0001-first by an order's freeze or by its package's own.

        Returns:
            The order or package that binds it.

        """
        self.work_package()
        baseline = ("--baseline", f"{_FIRST}@1", *self._FREEZE)
        if kind == "package":
            self.gz("wp", "freeze", "WP-0002-build", *baseline)
            return "WP-0002-build"
        self.open_order("WP-0002-build", "build")
        self.gz("wp", "order", "freeze", "WO-0001-build", *baseline)
        return "WO-0001-build"

    def close(self, kind: str, holder: str, decision: str = "proceed") -> None:
        """Close the holder on the ledger, as its Gate 5 would, by any decision."""
        event = {"order": "order_transitioned", "package": "work_package_transitioned"}[kind]
        named = {"work_package": "WP-0002-build"} | ({"order": holder} if kind == "order" else {})
        _book(event, holder, **named, from_state="accepted", to_state="closed", decision=decision)

    def assert_bound_by(self, holder: str) -> None:
        output = self.refused(_FIRST, "statement", "Clearer.")
        self.assertIn(holder, output)
        self.assertIn("gz catalog reopen", output)

    def withdraw_other(self) -> None:
        """Withdraw OUT-0002-other on the ledger and in the store, as its verb would."""
        _stand(_OTHER, "withdrawn")
        self.retire_other(retired=True)

    def retire_other(self, *, retired: bool) -> None:
        payload = json.loads((_CATALOG / "outcomes.json").read_text(encoding="utf-8"))
        payload["outcomes"][1]["retired"] = retired
        (_CATALOG / "outcomes.json").write_text(json.dumps(payload), encoding="utf-8")


class LockTests(_LockCase):
    """REQ-0025: what is bound is not edited, and only a reopening unlocks it."""

    #: New content for every editable field of a catalog requirement.
    _CONTENT: ClassVar[dict[str, tuple[str, ...]]] = {
        "statement": ("Clearer.",),
        "criteria": ("a state|an outcome|a test",),
        "member_of": (_OTHER,),
        "derives_from": ("FR-001",),
        "applies_to": ("linux",),
        "significant": ("true",),
        "decided_by": ("ADR-0.9.0-governs",),
    }

    @covers(_LOCK)
    def test_no_field_of_a_requirement_an_order_froze_is_edited(self) -> None:
        """Criterion 1, over every field of the record, one no edit may touch among them."""
        self.every_field_is_locked_by("order")

    @covers(_LOCK)
    def test_no_field_of_a_requirement_a_package_froze_is_edited(self) -> None:
        """Criterion 1, bound by a work package's own freeze."""
        self.every_field_is_locked_by("package")

    def every_field_is_locked_by(self, kind: str) -> None:
        holder = self.freeze_by(kind)
        fixed = {
            "id": ("REQ-0009-other",),
            "specialization": ("repair",),
            "supersedes": (_SECOND,),
            "kind": ("SUPPORT",),
            "revision": ("2",),
        }
        contents = self._CONTENT | fixed
        self.assertEqual(set(contents), set(CatalogReq.model_fields))
        for field, values in contents.items():
            with self.subTest(field=field):
                output = self.refused(_FIRST, field, *values)
                self.assertIn(holder, output)
                self.assertIn("gz catalog reopen", output)

    @covers(_LOCK)
    def test_a_bound_requirement_is_locked_whatever_the_content_asked(self) -> None:
        """Criterion 1: unchanged content, or what no record could hold, names the lock too."""
        holder = self.freeze_by("order")
        for field, values in (
            ("statement", (str(self.held(_FIRST)["statement"]),)),
            ("statement", ()),
            ("criteria", ("only|two",)),
            ("significant", ("perhaps",)),
            ("member_of", ("OUT-0099-ghost",)),
        ):
            with self.subTest(field=field, values=values):
                output = self.refused(_FIRST, field, *values)
                self.assertIn(holder, output)
                self.assertIn("gz catalog reopen", output)

    @covers(_LOCK)
    def test_a_locks_refusal_never_says_to_correct_the_call(self) -> None:
        """Criterion 1: it names the reopening, so no other call of the edit is offered."""
        self.freeze_by("order")
        again = "correct the call and re-run"
        locked = self.refused(_FIRST, "statement", "Clearer.")
        self.assertNotIn(again, locked)
        self.assertIn("Nothing was booked or written.", locked)
        self.assertIn(again, self.refused(_SECOND, "statement", "The second obligation holds."))

    @covers(_LOCK)
    def test_an_outcomes_judged_field_is_locked_whatever_the_content_asked(self) -> None:
        """Criterion 3, over unchanged content and content the catalog's rules refuse."""
        self.freeze_by("order")
        for field, values in (
            ("statement", (str(self.held(_OUT)["statement"]),)),
            ("statement", ()),
            ("modules", ("s*/x.py",)),
            ("user_facing", ("perhaps",)),
        ):
            with self.subTest(field=field, values=values):
                self.assertIn(f"gz catalog reopen {_OUT}", self.refused(_OUT, field, *values))

    @covers(_LOCK)
    def test_any_caller_that_composes_a_locked_edit_is_refused_by_the_lock_first(self) -> None:
        """Criterion 1: the lock refuses beneath the verb, and before unchanged content."""
        holder = self.freeze_by("order")
        for after in ("Old.", "New."):
            edit = CatalogEdit(
                load_catalog(Path.cwd()), _FIRST, "statement", "Old.", after, "claude-code", "g0"
            )
            with (
                self.subTest(after=after),
                self.assertRaisesRegex(CatalogLedgerError, f"is locked: order {holder}'s freeze"),
            ):
                compose_edit(Ledger(_LEDGER), edit)

    @covers(_LOCK)
    def test_a_repair_requirement_an_order_froze_is_superseded_never_edited(self) -> None:
        """Criterion 2, and no proceed that delivers it later lets its counter rise."""
        repair = self.repair()
        payload = json.loads((_CATALOG / "work_packages.json").read_text(encoding="utf-8"))
        payload["work_packages"][0]["modules"] = [_SPEC]
        (_CATALOG / "work_packages.json").write_text(json.dumps(payload), encoding="utf-8")
        self.open_order(_PACKAGE, "stamp")
        order = "RO-0001-stamp"
        self.gz("wp", "order", "freeze", order, "--baseline", f"{repair}@1", *self._FREEZE)
        moved = {"order": order, "work_package": _PACKAGE, "from_state": "accepted"}
        for closed in (False, True):
            if closed:
                _book("order_transitioned", order, **moved, to_state="closed", decision="proceed")
            self.assert_superseded_only(repair, order)

    @covers(_LOCK)
    def test_a_bound_repair_requirement_with_no_start_is_superseded_too(self) -> None:
        """Criterion 2, on one bound before the ledger recorded starts."""
        repair, close = self.ready_to_close_landed()
        self.gz(*close, f"{repair}@1")
        lines = _LEDGER.read_text(encoding="utf-8").splitlines(keepends=True)
        kept = [line for line in lines if json.loads(line)["event"] != "repair_req_started"]
        _LEDGER.write_text("".join(kept), encoding="utf-8")
        output = self.refused(repair, "statement", "Clearer.")
        self.assertIn("RO-0001-close", output)
        self.assertIn(f"--supersedes {repair}", output)
        self.assertNotIn("gz catalog reopen", output)

    @covers(_LOCK)
    def test_a_bound_requirement_whose_start_was_voided_names_its_outcomes_reopening(self) -> None:
        """Criteria 1 and 6: a reopening returns an outcome (REQ-0026), so that is what is named."""
        self.gz(
            "catalog", "req", "--outcome", _OUT, "--slug", "late", "--statement", "It is late.",
            "--criterion", "s|o|e", "--kind", "BEHAVIOR",
        )  # fmt: skip
        late, order = "REQ-0004-late", "WO-0001-build"
        self.work_package()
        self.open_order("WP-0002-build", "build")
        self.gz("wp", "order", "freeze", order, "--baseline", f"{late}@1", *self._FREEZE)
        start = next(r for r in _rows("catalog_req_admitted") if r["req"] == late)
        self.gz(
            "ledger", "correct", "--subject-event", start["event"], "--subject-id", start["id"],
            "--subject-ts", start["ts"], "--disposition", "void", "--cause", "agent-error",
            "--reason", "R.", "--attestor", "g0",
        )  # fmt: skip
        reopening = f"`gz catalog reopen {_OUT}`, naming {late}."
        output = self.refused(late, "statement", "Clearer.")
        self.assertIn(order, output)
        self.assertIn(reopening, output)
        # and the replay says the same of an edit booked around the verb
        change = {"field": "statement", "before": "It is late.", "after": "Clearer."}
        _book("catalog_edited", late, subject=late, **change, editor="agent", approver="g0")
        findings = [e.message for e in audit_catalog(Path.cwd()) if "The edit of" in e.message]
        self.assertEqual(len(findings), 1, findings)
        self.assertIn(order, findings[0])
        self.assertIn(reopening, findings[0])

    @covers(_LOCK)
    def test_a_repair_requirement_a_landed_close_named_is_never_edited(self) -> None:
        """Criterion 2, on an order that never froze, closed by its own verb."""
        repair, close = self.ready_to_close_landed()
        self.gz(*close, f"{repair}@1")
        self.assert_superseded_only(repair, "RO-0001-close")

    def assert_superseded_only(self, repair: str, order: str) -> None:
        contents = {
            "statement": "Clearer.",
            "criteria": "a state|an outcome|a test",
            "aligns_to": _FIRST,
            "id": "REQ-0009-other",
            "specialization": "catalog",
            "supersedes": _SECOND,
            "kind": "SUPPORT",
            "revision": "2",
            "held_on": "RP-0009-other",
            "problem_report": "1302",
        }
        self.assertEqual(set(contents), set(RepairReq.model_fields))
        for field, value in contents.items():
            with self.subTest(field=field):
                output = self.refused(repair, field, value)
                self.assertIn(order, output)
                self.assertIn(f"--supersedes {repair}", output)
                self.assertNotIn("gz catalog reopen", output)
        # so the verb never raises the counter past the revision a proceed delivered
        self.assertEqual(self.held(repair)["revision"], 1)

    @covers(_LOCK)
    def test_what_a_bound_member_is_judged_against_is_locked_on_its_outcome(self) -> None:
        """Criterion 3."""
        holder = self.freeze_by("order")
        for field, value in (
            ("statement", "Another deliverable."),
            ("modules", "docs/"),
            ("user_facing", "true"),
        ):
            with self.subTest(field=field):
                output = self.refused(_OUT, field, value)
                self.assertIn(f"gz catalog reopen {_OUT}", output)
                self.assertIn(holder, output)
                self.assertIn(_FIRST, output)

    @covers(_LOCK)
    def test_an_outcomes_other_fields_are_edited_while_a_member_is_bound(self) -> None:
        """Criterion 4."""
        self.freeze_by("order")
        contents = {
            "owner": "the crew",
            "depends_on": _OTHER,
            "governed_by": "ADR-0.9.0-governs",
            "feature": "features/intake.feature",
        }
        locked = {"statement", "modules", "user_facing"}
        self.assertEqual(set(contents) | locked, set(EDITABLE[Outcome]))
        for field, value in contents.items():
            with self.subTest(field=field):
                self.edit(_OUT, field, value)
                self.assertEqual(_rows("catalog_edited")[-1]["field"], field)
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_LOCK)
    def test_the_lock_holds_after_the_order_closes_by_any_decision(self) -> None:
        """Criterion 5."""
        holder = self.freeze_by("order")
        ledger = _LEDGER.read_bytes()
        for decision in ("proceed", "redirect", "pause", "terminate"):
            with self.subTest(decision=decision):
                _LEDGER.write_bytes(ledger)
                self.close("order", holder, decision)
                self.assert_bound_by(holder)
                self.assertIn(holder, self.refused(_OUT, "statement", "Another."))

    @covers(_LOCK)
    def test_the_lock_holds_after_the_package_closes(self) -> None:
        """Criterion 5, the package's own freeze."""
        holder = self.freeze_by("package")
        self.close("package", holder)
        self.assert_bound_by(holder)

    @covers(_LOCK)
    def test_no_requirement_moves_into_a_withdrawn_outcome(self) -> None:
        """Criterion 8."""
        self.withdraw_other()
        output = self.refused(_FIRST, "member_of", _OTHER)
        self.assertIn(f"{_OTHER} is withdrawn, which locks it", output)
        # and the withdrawal locks what it holds, bound or not
        for record, field in ((_OTHER, "owner"), (_THIRD, "statement")):
            with self.subTest(record=record):
                output = self.refused(record, field, "Another.")
                self.assertIn(f"{_OTHER} is withdrawn, which locks it", output)

    @covers(_LOCK)
    def test_a_requirement_nothing_binds_is_edited_beside_one_that_is_bound(self) -> None:
        """Criterion 9."""
        self.freeze_by("order")
        for field, values in self._CONTENT.items():
            with self.subTest(field=field):
                self.edit(_SECOND, field, *values)
        self.assertEqual(self.held(_SECOND)["member_of"], _OTHER)
        self.assertEqual(audit_catalog(Path.cwd()), [])


class WithdrawnDestinationTests(_LockCase):
    """REQ-0025: a move into a withdrawn outcome is refused for its binding, else for that."""

    @covers(_LOCK)
    def test_a_requirement_an_order_froze_names_the_order_when_moved_to_a_withdrawn_outcome(
        self,
    ) -> None:
        """Criterion 1: what binds it locks it, and a reopening is what unlocks it."""
        self.moved_to_withdrawn_names_what_binds("order")

    @covers(_LOCK)
    def test_a_requirement_a_package_froze_names_the_package_when_moved_to_a_withdrawn_outcome(
        self,
    ) -> None:
        """Criterion 1, bound by a work package's own freeze."""
        self.moved_to_withdrawn_names_what_binds("package")

    def moved_to_withdrawn_names_what_binds(self, kind: str) -> None:
        holder = self.freeze_by(kind)
        self.withdraw_other()
        output = self.refused(_FIRST, "member_of", _OTHER)
        self.assertIn(f"{kind} {holder}'s freeze binds {_FIRST}", output)
        self.assertIn(f"gz catalog reopen {_OUT}", output)
        self.assertNotIn("is withdrawn", output)

    @covers(_LOCK)
    def test_a_bound_repair_requirement_names_its_successor_when_moved_to_a_withdrawn_outcome(
        self,
    ) -> None:
        """Criterion 2: its order and a superseding requirement, whatever the destination."""
        repair, close = self.ready_to_close_landed()
        self.gz(*close, f"{repair}@1")
        self.withdraw_other()
        output = self.refused(repair, "member_of", _OTHER)
        self.assertIn("RO-0001-close", output)
        self.assertIn(f"--supersedes {repair}", output)
        self.assertNotIn("is withdrawn", output)

    @covers(_LOCK)
    def test_a_requirement_a_reopening_freed_moves_into_no_withdrawn_outcome(self) -> None:
        """The statement: a withdrawal is for good, and the reopening freed only the binding."""
        self.close("order", self.freeze_by("order"))
        moved = {"outcome": _OUT, "from_state": "queued", "to_state": "designing"}
        _book("outcome_transitioned", _OUT, **moved, evidence="e", reopened=[_FIRST])
        self.withdraw_other()
        output = self.refused(_FIRST, "member_of", _OTHER)
        self.assertIn(f"{_OTHER} is withdrawn, which locks it", output)

    @covers(_LOCK)
    def test_an_unbound_requirement_beside_a_bound_one_moves_into_no_withdrawn_outcome(
        self,
    ) -> None:
        """Criterion 8: the withdrawal is named, and never what binds the other."""
        holder = self.freeze_by("order")
        self.withdraw_other()
        output = self.refused(_SECOND, "member_of", _OTHER)
        self.assertIn(f"{_OTHER} is withdrawn, which locks it", output)
        self.assertNotIn(holder, output)

    @covers(_LOCK)
    def test_a_move_into_a_withdrawn_outcome_is_refused_for_it_beside_a_record_changed_by_hand(
        self,
    ) -> None:
        """Criterion 8: the lock judges the content asked, before the store's own differences."""
        self.withdraw_other()
        path = _CATALOG / "outcomes.json"
        text = path.read_text(encoding="utf-8")
        self.assertIn("Admit an outcome.", text)
        path.write_text(text.replace("Admit an outcome.", "By hand."), encoding="utf-8")
        output = self.refused(_FIRST, "member_of", _OTHER)
        self.assertIn(f"{_OTHER} is withdrawn, which locks it", output)


class CorrectedBindingTests(_LockCase):
    """REQ-0025, as ruled 2026-12-27: only a void unlocks, and a discharged act did happen."""

    @covers(_LOCK)
    def test_a_discharged_freeze_still_binds(self) -> None:
        """Criterion 1, under the ruling of 2026-12-27: a discharged one did happen."""
        holder = self.freeze_by("order")
        _correct("order_transitioned", holder, "discharged")
        self.assert_bound_by(holder)

    @covers(_LOCK)
    def test_a_voided_freeze_binds_nothing(self) -> None:
        """Criterion 9, under the ruling of 2026-12-27: a voided one never happened."""
        holder = self.freeze_by("order")
        _correct("order_transitioned", holder, "void")
        self.edit(_FIRST, "statement", "Clearer.")

    @covers(_LOCK)
    def test_a_discharged_landed_close_still_binds(self) -> None:
        """Criterion 2, under the ruling of 2026-12-27: a discharged one did happen."""
        repair, close = self.ready_to_close_landed()
        self.gz(*close, f"{repair}@1")
        order = "RO-0001-close"
        _correct("order_transitioned", order, "discharged")
        self.assertIn(f"{order}'s landed close", self.refused(repair, "statement", "Clearer."))

    @covers(_LOCK)
    def test_a_voided_landed_close_binds_nothing(self) -> None:
        """Criterion 9, under the ruling of 2026-12-27: a voided one never happened."""
        repair, close = self.ready_to_close_landed()
        self.gz(*close, f"{repair}@1")
        order = "RO-0001-close"
        _correct("order_transitioned", order, "void")
        self.edit(repair, "statement", "Clearer.")

    @covers(_LOCK)
    def test_a_discharged_withdrawal_still_locks(self) -> None:
        """The statement, under the ruling of 2026-12-27: a discharged one did happen."""
        self.withdraw_other()
        _correct("outcome_transitioned", _OTHER, "discharged")
        output = self.refused(_THIRD, "statement", "Another.")
        self.assertIn(f"{_OTHER} is withdrawn, which locks it", output)

    @covers(_LOCK)
    def test_a_voided_withdrawal_locks_nothing(self) -> None:
        """Criterion 9, under the ruling of 2026-12-27: a voided one never happened."""
        self.withdraw_other()
        _correct("outcome_transitioned", _OTHER, "void")
        self.retire_other(retired=False)
        self.edit(_THIRD, "statement", "Another.")

    @covers(_LOCK)
    def test_a_discharged_close_or_reopening_still_happened(self) -> None:
        """Criterion 7's allowed edit, at the verb: once closed and reopened, it is taken."""
        holder = self.freeze_by("order")
        self.close("order", holder)
        moved = {"outcome": _OUT, "from_state": "queued", "to_state": "designing"}
        _book("outcome_transitioned", _OUT, **moved, evidence="e", reopened=[_FIRST])
        ledger, reqs = _LEDGER.read_bytes(), (_CATALOG / "reqs.json").read_bytes()
        for event, name in (("order_transitioned", holder), ("outcome_transitioned", _OUT)):
            with self.subTest(event=event):
                _LEDGER.write_bytes(ledger)
                (_CATALOG / "reqs.json").write_bytes(reqs)
                _correct(event, name, "discharged")
                self.edit(_FIRST, "statement", "Clearer.")

    @covers(_LOCK)
    def test_a_discharged_start_or_move_still_says_which_outcome_locks_a_requirement(self) -> None:
        """The statement: a withdrawal locks what is in the outcome, by its last booked form."""
        self.edit(_FIRST, "member_of", _OTHER)
        self.withdraw_other()
        _correct("catalog_edited", _FIRST, "discharged")
        _correct("catalog_req_admitted", _THIRD, "discharged")
        for record in (_FIRST, _THIRD):
            with self.subTest(record=record):
                output = self.refused(record, "applies_to", "linux")
                self.assertIn(f"{_OTHER} is withdrawn, which locks it", output)


class EditedAfterAdmissionTests(_UnwrittenCase):
    """REQ-0023 criterion 5: an edit through the verb is no alteration of the admission."""

    @covers(_RESUME)
    def test_a_requirement_resumed_then_edited_is_finished_for_every_reader(self) -> None:
        """Admitted with its outcome, its failed write finished by the resume."""
        self.admit_first(alone=False)
        self.gz("catalog", "admit", "--resume", self._OUT)
        self.edited_is_finished()

    @covers(_RESUME)
    def test_a_requirement_written_by_hand_as_admitted_then_edited_is_finished_too(self) -> None:
        """Admitted by itself, and written by hand in exactly the form booked."""
        self.write_by_hand("reqs", self.admit_first(alone=True))
        self.edited_is_finished()

    def edited_is_finished(self) -> None:
        edit = ("catalog", "edit", self._FIRST, "--field", "statement", *_WHO, "--value")
        # when it is edited through the verb
        self.gz(*edit, "Clearer.")
        # then the check reports nothing, and both resumes find the admission finished
        before = _bytes()
        self.gz("validate", "--catalog")
        self.assertEqual(audit_catalog(Path.cwd()), [])
        for resume in (("admit", "--resume", self._OUT), ("req", "--resume", self._FIRST)):
            self.assertIn("admission is finished", self.gz("catalog", *resume))
        self.assertEqual(_bytes(), before)
        # and every writer is usable: an outcome, a requirement and a further edit
        self.gz("catalog", "admit", *_admission("other"))
        self.gz(
            "catalog", "req", "--outcome", self._OUT, "--slug", "later", "--statement", "S.",
            "--criterion", "s|o|e", "--kind", "BEHAVIOR",
        )  # fmt: skip
        self.gz(*edit, "Clearest.")
        self.assertEqual(
            [(r["id"], r["statement"], r["revision"]) for r in _store("reqs")],
            [(self._FIRST, "Clearest.", 3), ("REQ-0002-later", "S.", 1)],
        )
        self.assertEqual(audit_catalog(Path.cwd()), [])


class _ResumeCase(_EditCase):
    def resume(self, record: str, *flags: str, code: int = 0) -> str:
        """Resume an edit, and assert that no act was booked."""
        ledger = _LEDGER.read_bytes()
        output = self.gz("catalog", "edit", record, "--resume", *flags, code=code)
        only_finishes_added(self, ledger)
        return output

    def resume_writes_nothing(self, record: str, *flags: str, code: int = 0) -> str:
        before = _bytes()
        output = self.resume(record, *flags, code=code)
        self.assertEqual(_bytes(), before)
        return output

    def by_hand(self, record: str, **fields: object) -> None:
        """Change fields of one stored record in its file, booking nothing."""
        kind = "outcomes" if record.startswith("OUT-") else "reqs"
        payload = json.loads((_CATALOG / f"{kind}.json").read_text(encoding="utf-8"))
        payload[kind] = [e | fields if e["id"] == record else e for e in payload[kind]]
        (_CATALOG / f"{kind}.json").write_text(json.dumps(payload), encoding="utf-8")


class ResumedEditTests(_ResumeCase):
    """REQ-0023 criterion 8: a booked edit whose store write failed is finished, never rebooked."""

    @covers(_RESUME)
    def test_the_expected_value_is_written_as_booked_and_then_reported_finished(self) -> None:
        """An outcome, a catalog requirement and a repair requirement alike."""
        for record, field, store, fields in (
            (_OUT, "owner", "outcomes", {"owner": "Clearer."}),
            (_FIRST, "statement", "reqs", {"statement": "Clearer.", "revision": 2}),
            (self.repair(), "statement", "reqs", {"statement": "Clearer.", "revision": 2}),
        ):
            with self.subTest(record=record):
                stood = [*_store("outcomes"), *_store("reqs")]
                # given an edit booked whose store write failed
                failed = self.failed_edit(record, field, "Clearer.", store)
                self.assertIn(f"gz catalog edit {record} --resume", failed)
                # then the check names the record, the fields and the resume that finishes it
                found = self.gz("validate", "--catalog", code=3)
                differs = f"{record} differs from its last booked form in"
                self.assertIn(f"{differs} {', '.join(sorted(fields))}", found)
                self.assertIn(f"gz catalog edit {record} --resume", found)
                # when it is resumed, then the booked form is written and no other record touched
                self.resume(record)
                expected = [r | fields if r["id"] == record else r for r in stood]
                self.assertEqual([*_store("outcomes"), *_store("reqs")], expected)
                self.assertEqual(audit_catalog(Path.cwd()), [])
                # and once it is stored, by the short form too, completion alone is reported
                for name in (record, "-".join(record.split("-")[:2])):
                    self.assertIn("finished", self.resume_writes_nothing(name))

    @covers(_RESUME)
    def test_a_booked_form_written_by_hand_is_reported_finished(self) -> None:
        self.failed_edit(_FIRST, "statement", "Clearer.")
        self.by_hand(_FIRST, statement="Clearer.", revision=2)
        stored = (_CATALOG / "reqs.json").read_bytes()
        self.assertIn("its finish is booked now", self.resume(_FIRST))
        self.assertEqual((_CATALOG / "reqs.json").read_bytes(), stored)
        self.assertIn("finished", self.resume_writes_nothing(_FIRST))

    @covers(_RESUME)
    def test_any_other_value_is_refused_naming_the_record_and_the_fields(self) -> None:
        # given two edits written and a third booked whose store write failed
        first = self.held(_FIRST)["statement"]
        self.edit(_FIRST, "statement", "Clearer.")
        self.edit(_FIRST, "applies_to", "linux")
        self.failed_edit(_FIRST, "statement", "Clearest.")
        stood = {"statement": "Clearer.", "revision": 2, "applies_to": ["linux"]}
        for changed, fields in (
            ({"statement": "By hand."}, "revision, statement"),
            # the new content at the old counter, and the old content at the new one
            ({"statement": "Clearest."}, "revision"),
            ({"revision": 3}, "statement"),
            # the value expected, beside a field no edit of the booking touched
            ({"significant": True}, "revision, significant, statement"),
            # the form before an earlier edit than the newest
            ({"applies_to": []}, "applies_to, revision, statement"),
            (
                {"statement": first, "revision": 1, "applies_to": []},
                "applies_to, revision, statement",
            ),
        ):
            with self.subTest(changed=changed):
                self.by_hand(_FIRST, **(stood | {"significant": False} | changed))
                differs = f"{_FIRST} differs from its last booked form in {fields}."
                # when it is resumed, then it is refused and overwrites nothing
                output = self.resume_writes_nothing(_FIRST, code=3)
                self.assertIn(differs, output)
                # and neither it nor the check offers the resume that would refuse
                found = self.gz("validate", "--catalog", code=3)
                self.assertIn(differs, found)
                for message in (output, found):
                    self.assertIn("restore it", message)
                    self.assertNotIn(f"gz catalog edit {_FIRST} --resume", message)

    @covers(_RESUME)
    def test_an_outcome_holding_any_other_value_is_refused(self) -> None:
        self.failed_edit(_OUT, "owner", "the crew", "outcomes")
        self.by_hand(_OUT, owner="by hand", modules=["docs/"])
        output = self.resume_writes_nothing(_OUT, code=3)
        self.assertIn(f"{_OUT} differs from its last booked form in modules, owner.", output)

    @covers(_RESUME)
    def test_a_record_the_store_lacks_names_the_resume_that_restores_it(self) -> None:
        repair = self.repair()
        for record, store, restore in (
            (_OUT, "outcomes", ("catalog", "admit", "--resume", _OUT)),
            (_FIRST, "reqs", ("catalog", "req", "--resume", _FIRST)),
            (repair, "reqs", ("wp", "req", "new", _PACKAGE, "--resume", repair)),
        ):
            with self.subTest(record=record):
                self.failed_edit(record, "statement", "Clearer.", store)
                _drop(record)
                output = self.resume_writes_nothing(record, code=3)
                self.assertIn(f"`uv run gz {' '.join(restore)}`", output)
                # and that resume restores the last booked form, so the edit is finished
                self.gz(*restore)
                self.assertEqual(self.held(record)["statement"], "Clearer.")
                self.assertIn("finished", self.resume_writes_nothing(record))
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_RESUME)
    def test_a_repair_requirements_own_resume_never_says_to_restore_a_failed_edit(self) -> None:
        """`gz wp req new --resume` refuses the unwritten edit; the check names what finishes it."""
        repair = self.repair()
        self.failed_edit(repair, "statement", "Clearer.")
        output = self.gz("wp", "req", "new", _PACKAGE, "--resume", repair, code=3)
        self.assertNotIn("restored to", output)
        self.assertIn("gz validate --catalog", output)
        self.assertIn(
            f"gz catalog edit {repair} --resume", self.gz("validate", "--catalog", code=3)
        )
        self.resume(repair)
        self.assertIn(
            "nothing to restore", self.gz("wp", "req", "new", _PACKAGE, "--resume", repair)
        )

    @covers(_RESUME)
    def test_a_resume_takes_no_other_flag(self) -> None:
        self.failed_edit(_OUT, "owner", "the crew", "outcomes")
        for flags in (
            ("--field", "owner"), ("--value", "the crew"), ("--clear",), ("--editor", "a"),
            ("--approver", "g0"),
        ):  # fmt: skip
            with self.subTest(flags=flags):
                self.assertIn("--resume", self.resume_writes_nothing(_OUT, *flags, code=1))

    @covers(_RESUME)
    def test_only_a_booked_edit_of_a_record_held_is_resumed(self) -> None:
        self.assertIn(_OUT, self.resume_writes_nothing(_OUT, code=3))
        self.assertIn("REQ-0099", self.resume_writes_nothing("REQ-0099", code=1))

    @covers(_RESUME)
    def test_a_discharged_edit_is_finished_and_a_voided_one_never_is(self) -> None:
        """The ledger is read as the replay reads it."""
        self.failed_edit(_OUT, "owner", "the crew", "outcomes")
        _correct("catalog_edited", _OUT, "discharged")
        self.resume(_OUT)
        self.assertEqual(self.held(_OUT)["owner"], "the crew")
        self.failed_edit(_OTHER, "owner", "the crew", "outcomes")
        _correct("catalog_edited", _OTHER, "void")
        self.assertEqual(audit_catalog(Path.cwd()), [])
        self.resume_writes_nothing(_OTHER, code=3)
        self.assertEqual(self.held(_OTHER)["owner"], "g0")

    @covers(_RESUME)
    def test_a_hand_edit_is_still_told_to_restore_the_record(self) -> None:
        """No resume finishes it: the record was edited, and the stored form is no booked one."""
        self.edit(_OUT, "owner", "the crew")
        for record in (_OUT, _FIRST):
            with self.subTest(record=record):
                self.by_hand(record, statement="By hand.")
                found = self.gz("validate", "--catalog", code=3)
                self.assertIn("restore it", found)
                self.assertNotIn("--resume", found)
                self.by_hand(_OUT, statement="Admit an outcome.")

    @covers(_RESUME)
    def test_an_unwritten_approval_after_an_edit_names_its_own_resume(self) -> None:
        self.edit(_OUT, "owner", "the crew")
        _stand(_OUT, "designing")
        blocker = _CATALOG / "outcomes.json.gz.tmp"
        blocker.mkdir()
        self.approve(code=3)
        blocker.rmdir()
        output = self.resume_writes_nothing(_OUT, code=3)
        self.assertIn(f"{_OUT} differs from its last booked form in specification.", output)
        self.assertIn(f"gz catalog approve {_OUT} --resume", output)
        self.assertNotIn(f"gz catalog edit {_OUT} --resume", output)

    @covers(_RESUME)
    def test_a_resume_whose_own_write_fails_names_itself_again(self) -> None:
        self.failed_edit(_OUT, "owner", "the crew", "outcomes")
        blocker = _CATALOG / "outcomes.json.gz.tmp"
        blocker.mkdir()
        held = (_CATALOG / "outcomes.json").read_bytes()
        output = self.resume(_OUT, code=3)
        self.assertEqual((_CATALOG / "outcomes.json").read_bytes(), held)
        blocker.rmdir()
        self.assertIn(f"gz catalog edit {_OUT} --resume", output)
        self.resume(_OUT)
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_RESUME)
    def test_every_writer_an_unwritten_edit_stops_names_the_resume(self) -> None:
        self.failed_edit(_OUT, "owner", "the crew", "outcomes")
        finish = f"gz catalog edit {_OUT} --resume"
        self.assertIn(finish, self.refused(_FIRST, "statement", "Clearer."))
        before = _bytes()
        self.assertIn(finish, self.gz("catalog", "admit", *_admission("later"), code=3))
        self.assertIn(finish, self.gz("catalog", "admit", "--resume", _OUT, code=3))
        self.assertEqual(_bytes(), before)
        self.resume(_OUT)
        self.edit(_FIRST, "statement", "Clearer.")
        self.gz("catalog", "admit", *_admission("later"))

    @covers(_RESUME)
    def test_a_resume_reads_and_writes_the_store_under_the_ledgers_lock(self) -> None:
        self.failed_edit(_OUT, "owner", "the crew", "outcomes")
        lock, held, seen = ledger_module.exclusive_file_lock, [], []

        @contextlib.contextmanager
        def watched(path: Path) -> Generator[None]:
            with lock(path):
                held.append(path)
                try:
                    yield
                finally:
                    held.remove(path)

        def seeing(name: str) -> contextlib.AbstractContextManager[object]:
            real = getattr(catalog_edit, name)

            def called(*args: Any, **kwargs: Any) -> object:
                seen.append((name, [path.name for path in held]))
                return real(*args, **kwargs)

            return patch.object(catalog_edit, name, called)

        with (
            patch.object(ledger_module, "exclusive_file_lock", watched),
            seeing("read_catalog"),
            seeing("set_record_fields"),
        ):
            self.resume(_OUT)
        under = [_LEDGER.name]
        self.assertEqual(seen, [("read_catalog", under), ("set_record_fields", under)])

    @covers(_RESUME)
    def test_human_and_json_modes_print_what_the_resume_wrote(self) -> None:
        # output-contract: docs/user/manpages/catalog-edit.md's example is the verb's output.
        self.failed_edit(_FIRST, "statement", "Clearer.")
        self.assertEqual(
            self.resume(_FIRST),
            f"Wrote {_FIRST}'s revision, statement as last booked; its finish is booked.",
        )
        self.assertEqual(
            self.resume(_FIRST), f"{_FIRST}'s newest edit is finished; nothing to write."
        )
        self.failed_edit(_FIRST, "statement", "Clearest.")
        printed = json.loads(self.resume(_FIRST, "--json"))
        self.assertEqual(
            printed, {"record": _FIRST, "written": ["revision", "statement"], "finished": [_FIRST]}
        )


class ResumedWithdrawalTests(_ResumeCase):
    """REQ-0023 criterion 8: a booked withdrawal whose store write failed is finished once."""

    def withdraw(self, *flags: str, code: int = 0) -> str:
        return self.gz("catalog", "withdraw", _OUT, *flags, code=code)

    def finish(self, code: int = 0) -> str:
        """Resume the withdrawal, and assert that no act was booked."""
        ledger = _LEDGER.read_bytes()
        output = self.withdraw("--resume", code=code)
        only_finishes_added(self, ledger)
        return output

    def finish_writes_nothing(self, code: int = 0) -> str:
        before = _bytes()
        output = self.finish(code)
        self.assertEqual(_bytes(), before)
        return output

    def failed_withdrawal(self) -> str:
        """Withdraw through the verb with the outcome file unwritable."""
        blocker = _CATALOG / "outcomes.json.gz.tmp"
        blocker.mkdir()
        output = self.withdraw("--attestor", "g0", "--operator-text", "Withdraw it.", code=3)
        blocker.rmdir()
        self.assertIn("is booked on the ledger", output)
        self.assertEqual(_rows("outcome_transitioned")[-1]["to_state"], "withdrawn")
        self.assertFalse(self.held(_OUT)["retired"])
        return output

    @covers(_RESUME)
    def test_the_expected_value_is_written_as_booked_and_then_reported_finished(self) -> None:
        # given an outcome edited, then withdrawn, whose store write failed
        self.edit(_OUT, "owner", "the crew")
        stood = [*_store("outcomes"), *_store("reqs")]
        resume = f"gz catalog withdraw {_OUT} --resume"
        self.assertIn(resume, self.failed_withdrawal())
        # then the check names the record, the field and the resume, and no other writer goes on
        found = self.gz("validate", "--catalog", code=3)
        self.assertIn(f"{_OUT} differs from its last booked form in retired.", found)
        self.assertIn(resume, found)
        self.assertIn(resume, self.edit(_THIRD, "statement", "Clearer.", code=3))
        # when it is resumed, then `retired` is written and nothing else is touched
        self.finish()
        expected = [r | {"retired": True} if r["id"] == _OUT else r for r in stood]
        self.assertEqual([*_store("outcomes"), *_store("reqs")], expected)
        self.assertEqual(audit_catalog(Path.cwd()), [])
        # and once it is stored, completion alone is reported
        self.assertIn("finished", self.finish_writes_nothing())

    @covers(_RESUME)
    def test_any_other_value_is_refused_naming_the_record_and_the_fields(self) -> None:
        self.failed_withdrawal()
        for changed, fields in (
            ({"owner": "By hand."}, "owner, retired"),
            ({"owner": "By hand.", "retired": True}, "owner"),
            ({"owner": "g0", "retired": 0}, "retired"),
        ):
            with self.subTest(changed=changed):
                self.by_hand(_OUT, **changed)
                output = self.finish_writes_nothing(code=3)
                self.assertIn(f"{_OUT} differs from its last booked form in {fields}.", output)
                self.assertNotIn("catalog withdraw", output)

    @covers(_RESUME)
    def test_an_outcome_missing_from_the_store_names_the_resume_that_restores_it(self) -> None:
        self.failed_withdrawal()
        _drop(_OUT)
        self.assertIn(f"gz catalog admit --resume {_OUT}", self.finish_writes_nothing(code=3))
        self.gz("catalog", "admit", "--resume", _OUT)
        self.assertTrue(self.held(_OUT)["retired"])
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_RESUME)
    def test_a_resume_with_no_withdrawal_or_with_another_flag_is_refused(self) -> None:
        self.assertIn("no withdrawal on the ledger", self.finish_writes_nothing(code=3))
        before = _bytes()
        self.withdraw("--resume", "--attestor", "g0", code=1)
        self.gz("catalog", "withdraw", "OUT-0099", "--resume", code=1)
        self.assertEqual(_bytes(), before)


class OtherValueTests(_ResumeCase):
    """REQ-0023 criterion 8: another JSON value, another copy, or a file that fails its schema."""

    @covers(_RESUME)
    def test_a_value_that_only_converts_is_any_other_value(self) -> None:
        """The booked form, and the form before the edit, each held as another JSON value."""
        old = self.held(_FIRST)["statement"]
        self.failed_edit(_FIRST, "statement", "Clearer.")
        for changed, fields in (
            ({"statement": "Clearer.", "revision": "2"}, "revision"),
            ({"statement": old, "revision": "1"}, "revision, statement"),
            ({"statement": old, "revision": True}, "revision, statement"),
            (
                {"statement": old, "revision": 1, "significant": 0},
                "revision, significant, statement",
            ),
        ):
            with self.subTest(changed=changed):
                self.by_hand(_FIRST, **({"significant": False} | changed))
                output = self.resume_writes_nothing(_FIRST, code=3)
                self.assertIn(f"{_FIRST} differs from its last booked form in {fields}.", output)

    @covers(_RESUME)
    def test_no_resume_finishes_over_a_file_that_fails_its_schema(self) -> None:
        self.failed_edit(_FIRST, "statement", "Clearer.")
        old = self.held(_FIRST)
        self.by_hand(_SECOND, revision="1")
        for form in (old, old | {"statement": "Clearer.", "revision": 2}):
            with self.subTest(form=form):
                self.by_hand(_FIRST, **form)
                output = self.resume_writes_nothing(_FIRST, code=3)
                self.assertIn("data/catalog/reqs.json does not match its schema", output)

    def hold_twice(self, kind: str, *copies: dict[str, Any]) -> None:
        """Hold *copies* of one record in its file, in order, in place of the one it holds."""
        _drop(copies[0]["id"])
        path = _CATALOG / f"{kind}.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        payload[kind] = [*copies, *payload[kind]]
        path.write_text(json.dumps(payload), encoding="utf-8")

    @covers(_RESUME)
    def test_a_record_held_twice_is_refused_by_every_resume(self) -> None:
        """Whichever copy stands first, and whatever the second holds."""
        old = self.held(_FIRST)
        self.failed_edit(_FIRST, "statement", "Clearer.")
        booked = old | {"statement": "Clearer.", "revision": 2}
        by_hand = old | {"statement": "By hand."}
        for copies in (
            (booked, old), (old, by_hand), (old, booked), (booked, booked), (by_hand, old),
        ):  # fmt: skip
            self.hold_twice("reqs", *copies)
            for resume in (("req", "--resume", _FIRST), ("admit", "--resume", _OUT)):
                with self.subTest(copies=copies, resume=resume):
                    self.assert_held_twice(_FIRST, *resume)
            with self.subTest(copies=copies, resume="edit"):
                self.assert_held_twice(_FIRST, "edit", _FIRST, "--resume")

    @covers(_RESUME)
    def test_an_outcome_held_twice_is_refused(self) -> None:
        old = self.held(_OUT)
        self.failed_edit(_OUT, "owner", "the crew", "outcomes")
        for copies in ((old | {"owner": "the crew"}, old), (old, old)):
            self.hold_twice("outcomes", *copies)
            for resume in (("edit", _OUT, "--resume"), ("admit", "--resume", _OUT)):
                with self.subTest(copies=copies, resume=resume):
                    self.assert_held_twice(_OUT, *resume)

    def assert_held_twice(self, name: str, *resume: str) -> None:
        before = _bytes()
        output = self.gz("catalog", *resume, code=3)
        self.assertEqual(_bytes(), before)
        self.assertIn(f"holds {name} more than once", output)


class UnreadableRecordTests(_ResumeCase):
    """REQ-0023 criteria 1 to 4 and 8: a substitute no model reads is named, with its fields."""

    _CRITERION: ClassVar[dict[str, object]] = {
        "state_or_input": "s", "required_outcome": "o", "evidence": "e",
    }  # fmt: skip

    def assert_named(self, name: str, fields: str, *resumes: tuple[str, ...]) -> None:
        """The check and each resume name the record and the fields; no resume writes."""
        differs = f"{name} differs from its last booked form in {fields}."
        found = self.gz("validate", "--catalog", code=3)
        self.assertIn("does not match its schema", found)
        self.assertIn(differs, found)
        before = _bytes()
        for resume in resumes:
            self.assertIn(differs, self.gz("catalog", *resume, code=3))
        self.assertEqual(_bytes(), before)

    def without(self, record: str, field: str) -> None:
        """Take one key out of a stored record by hand."""
        kind = "outcomes" if record.startswith("OUT-") else "reqs"
        payload = json.loads((_CATALOG / f"{kind}.json").read_text(encoding="utf-8"))
        for entry in payload[kind]:
            if entry["id"] == record:
                del entry[field]
        (_CATALOG / f"{kind}.json").write_text(json.dumps(payload), encoding="utf-8")

    @covers(_RESUME)
    def test_a_requirement_no_model_reads_is_named_by_the_check_and_every_resume(self) -> None:
        self.failed_edit(_FIRST, "statement", "Clearer.")
        stood = self.held(_FIRST)
        resumes = (
            ("admit", "--resume", _OUT), ("req", "--resume", _FIRST), ("edit", _FIRST, "--resume"),
        )  # fmt: skip
        for changed, fields in (
            ({"statement": "A.", "kind": "X", "note": 1}, "kind, note, revision, statement"),
            ({"note": None}, "note, revision, statement"),
            ({"significant": None}, "revision, significant, statement"),
            ({"statement": 5}, "revision, statement"),
            ({"criteria": [self._CRITERION | {"n": 1}]}, "criteria, revision, statement"),
            ({"criteria": [{"evidence": "e"}]}, "criteria, revision, statement"),
        ):
            with self.subTest(changed=changed):
                _drop(_FIRST)
                self.write(stood | changed)
                self.assert_named(_FIRST, fields, *resumes)
        for field in ("significant", "decided_by", "specialization"):
            with self.subTest(missing=field):
                _drop(_FIRST)
                self.write(stood)
                self.without(_FIRST, field)
                fields = ", ".join(sorted((field, "revision", "statement")))
                self.assert_named(_FIRST, fields, *resumes)

    def write(self, record: dict[str, Any]) -> None:
        kind = "outcomes" if record["id"].startswith("OUT-") else "reqs"
        payload = json.loads((_CATALOG / f"{kind}.json").read_text(encoding="utf-8"))
        payload[kind].append(record)
        (_CATALOG / f"{kind}.json").write_text(json.dumps(payload), encoding="utf-8")

    @covers(_RESUME)
    def test_an_outcome_no_model_reads_is_named_by_the_check_and_every_resume(self) -> None:
        self.failed_edit(_OUT, "owner", "the crew", "outcomes")
        stood = self.held(_OUT)
        resumes = (("admit", "--resume", _OUT), ("edit", _OUT, "--resume"))
        for changed, fields in (
            ({"owner": None, "statement": 5}, "owner, statement"),
            ({"modules": "src/"}, "modules, owner"),
            ({"source": stood["source"] | {"x": 1}}, "owner, source"),
            ({"source": {"door": "operator"}}, "owner, source"),
            ({"supersedes": None}, "owner, supersedes"),
        ):
            with self.subTest(changed=changed):
                _drop(_OUT)
                self.write(stood | changed)
                self.assert_named(_OUT, fields, *resumes)
        for field in ("retired", "feature"):
            with self.subTest(missing=field):
                _drop(_OUT)
                self.write(stood)
                self.without(_OUT, field)
                self.assert_named(_OUT, ", ".join(sorted((field, "owner"))), *resumes)

    @covers(_RESUME)
    def test_the_step_named_for_an_unreadable_record_restores_it(self) -> None:
        """An extra key is taken out, never restored to null, and the rest is as booked."""
        stood = self.held(_FIRST)
        self.by_hand(_FIRST, kind="X", note=1)
        found = self.gz("validate", "--catalog", code=3)
        self.assertIn('The ledger holds {"kind": "BEHAVIOR"} and no note: restore kind, and', found)
        self.assertIn("take out note", found)
        self.by_hand(_FIRST, kind="BEHAVIOR")
        found = self.gz("validate", "--catalog", code=3)
        self.assertIn("The ledger holds no note: take out note", found)
        self.without(_FIRST, "note")
        self.assertEqual(self.held(_FIRST), stood)
        self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_RESUME)
    def test_an_approvals_resume_is_named_only_where_it_can_read_the_store(self) -> None:
        self.approved()
        self.by_hand(_OUT, specification=5)
        found = self.gz("validate", "--catalog", code=3)
        self.assertIn(f"{_OUT} differs from its last booked form in specification.", found)
        self.assertIn("restore it", found)
        self.assertNotIn("--resume", found)
        self.by_hand(_OUT, specification=None)
        self.assertIn(f"catalog approve {_OUT} --resume", self.gz("validate", "--catalog", code=3))

    @covers(_RESUME)
    def test_a_file_that_holds_no_records_is_refused_and_never_a_traceback(self) -> None:
        self.failed_edit(_FIRST, "statement", "Clearer.")
        path = _CATALOG / "reqs.json"
        for text in ("{", "[]", '{"reqs": 5}', '{"reqs": [5, null, {"id": 5}, {"id": ["x"]}]}'):
            path.write_text(text, encoding="utf-8")
            with self.subTest(text=text):
                self.assertIn("reqs.json", self.gz("validate", "--catalog", code=3))
                before = _bytes()
                for resume in (
                    ("admit", "--resume", _OUT), ("req", "--resume", _FIRST),
                    ("edit", _FIRST, "--resume"),
                ):  # fmt: skip
                    output = self.gz("catalog", *resume, code=3)
                    self.assertIn("already breaks the catalog's rules", output)
                self.assertEqual(_bytes(), before)


class BesideAStructureFaultTests(_ResumeCase):
    """REQ-0023 criteria 1 and 4: a structure fault hides no difference from the ledger."""

    @covers(_RESUME)
    def test_a_requirement_whose_substitute_also_breaks_the_structure_is_named(self) -> None:
        self.by_hand(_FIRST, statement="Another.", supersedes="REQ-0099-x")
        found = self.gz("validate", "--catalog", code=3)
        self.assertIn(f"{_FIRST} supersedes REQ-0099-x", found)
        differs = f"{_FIRST} differs from its last booked form in statement, supersedes."
        self.assertIn(differs, found)

    @covers(_RESUME)
    def test_an_outcome_whose_substitute_also_breaks_the_structure_is_named(self) -> None:
        self.by_hand(_OUT, statement="Another.", modules=["*"])
        found = self.gz("validate", "--catalog", code=3)
        self.assertIn("RQW1.1 ('*')", found)
        differs = f"{_OUT} differs from its last booked form in modules, statement."
        self.assertIn(differs, found)

    @covers(_RESUME)
    def test_a_missing_record_another_points_at_is_named_with_its_resume(self) -> None:
        """Pointed at by a stored `supersedes`, `aligns_to` and work package in turn."""
        repair = self.repair()
        self.edit(repair, "aligns_to", _SECOND)
        self.gz(
            "catalog", "req", "--outcome", _OTHER, "--slug", "lone", "--statement", "L.",
            "--criterion", "s|o|e", "--kind", "BEHAVIOR", "--supersedes", _FIRST,
        )  # fmt: skip
        self.work_package()
        stood = {name: self.held(name) for name in (_FIRST, _SECOND, _OUT)}
        for name, points, verb in (
            (_FIRST, f"supersedes {_FIRST}", "req"),
            (_SECOND, f"aligns to {_SECOND}", "req"),
            (_OUT, f"names outcome {_OUT}", "admit"),
        ):
            with self.subTest(missing=name):
                _drop(name)
                found = self.gz("validate", "--catalog", code=3)
                self.assertIn(points, found)
                # the check names the admission's resume, which restores the record
                self.assertIn(f"`uv run gz catalog admit --resume {_OUT}`", found)
                self.gz("catalog", verb, "--resume", name)
                self.assertEqual(self.held(name), stood[name])
                self.assertEqual(audit_catalog(Path.cwd()), [])

    @covers(_RESUME)
    def test_the_edge_checks_still_wait_on_the_structure(self) -> None:
        self.by_hand(_OUT, modules=["*"], depends_on=["gate:99"])
        self.assertNotIn("depends_on names nothing", self.gz("validate", "--catalog", code=3))


class BreakingRestoreTests(_LockCase):
    """REQ-0023 criterion 7: a restore that would itself break a rule is refused."""

    def by_hand(self, kind: str, at: int, **fields: object) -> None:
        """Change fields of the entry at *at* in one catalog file, booking nothing."""
        payload = json.loads((_CATALOG / f"{kind}.json").read_text(encoding="utf-8"))
        payload[kind][at] |= fields
        (_CATALOG / f"{kind}.json").write_text(json.dumps(payload), encoding="utf-8")

    def assert_restore_refused(self, *finding: str, verb: str = "admit", name: str = _OUT) -> None:
        before = _bytes()
        output = self.gz("catalog", verb, "--resume", name, code=3)
        self.assertEqual(_bytes(), before)
        for part in finding:
            self.assertIn(part, output)

    @covers(_RESUME)
    def test_an_outcome_whose_capability_is_gone_is_not_restored(self) -> None:
        _drop(_OUT)
        self.by_hand("capabilities", 0, code="RQW2")
        self.by_hand("outcomes", 0, capability="RQW2", code="RQW2.2")
        self.assert_restore_refused("RQW1.1 (capability RQW1)", "name a capability")

    @covers(_RESUME)
    def test_an_outcome_whose_code_another_holds_is_not_restored(self) -> None:
        _drop(_OUT)
        self.by_hand("outcomes", 0, code="RQW1.1")
        self.assert_restore_refused("Outcome codes RQW1.1 appear more than once")

    @covers(_RESUME)
    def test_an_outcome_whose_number_another_holds_is_not_restored(self) -> None:
        _drop(_OUT)
        self.by_hand("outcomes", 0, id="OUT-0001-another")
        self.assert_restore_refused("Outcome id numbers OUT-0001 appear more than once")

    @covers(_RESUME)
    def test_an_approved_outcome_whose_specification_is_gone_is_not_restored(self) -> None:
        self.approved()
        _drop(_OUT)
        Path(_SPEC).unlink()
        self.assert_restore_refused(f"Outcome RQW1.1 names its specification {_SPEC}")

    @covers(_RESUME)
    def test_a_broken_edge_is_found_past_a_standing_structure_fault(self) -> None:
        """The check stops at a structure fault; the restore is still judged on its own edges."""
        self.edit(_OUT, "depends_on", "gate:1")
        _drop(_OUT)
        self.by_hand("outcomes", 0, modules=["*.py"])
        manifest = Path(".gzkit") / "manifest.json"
        held = json.loads(manifest.read_text(encoding="utf-8"))
        manifest.write_text(json.dumps(held | {"gates": {}}), encoding="utf-8")
        self.assert_restore_refused("RQW1.1 -> gate:1")

    @covers(_RESUME)
    def test_a_finding_of_a_longer_code_or_of_a_path_stops_no_restore(self) -> None:
        """`RQW1.10` is not `RQW1.1`, and a path ending in an id names no record."""
        _drop(_OUT)
        self.by_hand("outcomes", 0, code="RQW1.10", modules=[f"*/{_OUT}"])
        self.assertIn("Restored", self.gz("catalog", "admit", "--resume", _OUT))

    @covers(_RESUME)
    def test_a_fault_of_another_record_that_names_the_missing_one_stops_no_restore(self) -> None:
        """Each fault stands with or without the restore, whatever its text names."""
        catalog = {path: path.read_bytes() for path in _CATALOG.glob("*.json")}
        for kind, field, entry, missing in (
            ("outcomes", "depends_on", ["RQW1.1"], _OUT),
            ("outcomes", "depends_on", ["OUT-0001"], _OUT),
            # the restore cures the first entry, so the one message left is a shorter one
            ("outcomes", "depends_on", [_OUT, "RQW1.1"], _OUT),
            ("outcomes", "governed_by", ["RQW1.1"], _OUT),
            ("outcomes", "modules", [f"*{_OUT}"], _OUT),
            ("reqs", "derives_from", [_FIRST], _FIRST),
        ):
            with self.subTest(field=field, entry=entry):
                for path, content in catalog.items():
                    path.write_bytes(content)
                stood = self.held(missing)
                _drop(missing)
                self.by_hand(kind, 0, **{field: entry})
                verb = "admit" if missing == _OUT else "req"
                output = self.runner.invoke(main, ["catalog", verb, "--resume", missing]).output
                self.assertIn("Restored", output)
                self.assertEqual(self.held(missing), stood)

    @covers(_RESUME)
    def test_a_requirement_whose_restore_leaves_its_outcome_owing_proof_is_refused(self) -> None:
        """The finding names the outcome's code alone, and the restore is what makes it owed."""
        self.edit(_OUT, "user_facing", "true")
        proof = {"req": _FIRST, "revision": 1, "commit": "0" * 7, "verdict": "SATISFIED"}
        _book("req_proof_recorded", _FIRST, **proof, evidence="e")
        _drop(_FIRST)
        self.assert_restore_refused(
            "User-facing outcome RQW1.1 names no feature file", verb="req", name=_FIRST
        )

    @covers(_RESUME)
    def test_a_reference_the_restore_turns_into_a_new_fault_is_refused(self) -> None:
        """Another record's hand-edited reference: a cycle, and a `supersedes` of a wrong kind."""
        self.edit(_OUT, "depends_on", _OTHER)
        repair = self.repair()
        _drop(_OUT, _FIRST)
        self.by_hand("outcomes", 0, depends_on=[_OUT])
        self.by_hand("reqs", 2, supersedes=_FIRST)
        self.assert_restore_refused(f"Outcomes {_OUT}, {_OTHER} depend on each other in a cycle")
        self.assert_restore_refused(
            f"{repair} supersedes catalog REQ {_FIRST}", verb="req", name=_FIRST
        )

    @covers(_RESUME)
    def test_a_booked_name_no_admission_restores_stops_no_restore(self) -> None:
        """The check names it beside the missing one, and alone once that is back."""
        proof = {"req": "REQ-0099-gone", "revision": 1, "commit": "0" * 7, "verdict": "SATISFIED"}
        _book("req_proof_recorded", "REQ-0099-gone", **proof, evidence="e")
        _drop(_FIRST)
        self.assertIn("Restored", self.gz("catalog", "req", "--resume", _FIRST))

    @covers(_RESUME)
    def test_every_refused_restore_says_what_to_do_next(self) -> None:
        self.edit(_FIRST, "derives_from", "FR-001")
        _drop(_FIRST)
        Path("design/prd/PRD-FIXTURE-1.0.0.md").write_text("## 6. R\n", encoding="utf-8")
        next_step = "Nothing was written; repair the store and re-run the resume."
        self.assert_restore_refused(next_step, verb="req", name=_FIRST)
        self.assert_restore_refused(next_step)

    @covers(_RESUME)
    def test_an_edit_booked_around_the_lock_stops_no_restore(self) -> None:
        """The check still names the edit; the restore writes the form the ledger holds."""
        self.freeze_by("order")
        edit = {"field": "applies_to", "before": [], "after": ["linux"]}
        _book("catalog_edited", _FIRST, subject=_FIRST, editor="a", approver="g0", **edit)
        _drop(_FIRST)
        self.assertIn("Restored", self.gz("catalog", "req", "--resume", _FIRST))
        self.assertEqual(self.held(_FIRST)["applies_to"], ["linux"])
        self.assertIn("changed a locked record", self.gz("validate", "--catalog", code=3))

    @covers(_RESUME)
    def test_only_the_record_at_fault_is_refused_of_two_missing_together(self) -> None:
        """A finding that names others alone, stored or missing, stops no restore."""
        prd = Path("design/prd/PRD-FIXTURE-1.0.0.md")
        for name in (_FIRST, _THIRD):
            self.edit(name, "derives_from", "FR-001")
        _drop(_FIRST, _SECOND, _OTHER)
        prd.write_text("## 6. Requirements\n", encoding="utf-8")
        self.assertIn("Restored", self.gz("catalog", "admit", "--resume", _OTHER))
        self.assertIn("Restored", self.gz("catalog", "req", "--resume", _SECOND))
        self.assert_restore_refused(f"{_FIRST} -> FR-001", verb="req", name=_FIRST)


class EditSurfaceTests(_EditCase):
    @covers(_REQ)
    def test_human_and_json_modes_print_what_was_recorded(self) -> None:
        # output-contract: docs/user/manpages/catalog-edit.md's example is the verb's output.
        text = self.edit(_FIRST, "statement", "Clearer.")
        self.assertEqual(text, f"Edited {_FIRST}'s statement; its counter is now 2.")
        self.assertEqual(self.edit(_OUT, "owner", "the crew"), f"Edited {_OUT}'s owner.")
        result = self.runner.invoke(
            main,
            ["catalog", "edit", _OUT, "--field", "owner", "--value", "g0", *_WHO, "--json"],
        )
        printed = json.loads(result.output)
        self.assertEqual((printed["event"], printed["after"]), ("catalog_edited", "g0"))
        self.assertEqual(printed["ts"], _rows("catalog_edited")[-1]["ts"])


if __name__ == "__main__":
    unittest.main()
