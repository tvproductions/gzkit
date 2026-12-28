"""The forward rule, its delivery-event registry and cutover: RO-3 tranche 4.

`docs/governance/harbor-ro3-requirements-store.md` § Tranches row 4: an undeclared
delivery event after the cutover is refused; legacy events are not read. Ruling
4 kept it advisory until RO-5; RO-5 tranche 4 made it fail-closed with frozen
legacy exempt (operator, 2026-10-28: "Fail-closed, legacy exempt (Recommended)"):
an event naming an OBPI or ADR id passes, and any other names a REQ, an outcome
or a held work package. Rulings of 2026-10-22: the nine measured types, naming
by the identity seam's grammars over the event's values, and the cutover as a
timestamp in `data/catalog/delivery_events.json`.
"""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override
from unittest.mock import patch

from gzkit.governance.trust_audits.catalog import audit_catalog
from gzkit.governance.trust_audits.catalog_forward import (
    forward_rule_reading,
    is_frozen_legacy,
    names_req_or_outcome,
)
from gzkit.models.catalog import (
    DELIVERY_EVENTS_FILE,
    DeliveryEventsFile,
    delivery_events_json_schema,
    load_delivery_events,
)
from gzkit.schemas import load_schema

_REPO = Path(__file__).resolve().parents[2]
_CUTOVER = "2026-10-22T12:00:00+00:00"
_BEFORE = "2026-10-22T11:59:59+00:00"
_AFTER = "2026-10-22T12:00:01+00:00"

_MEASURED_NINE = {
    "task_started",
    "task_completed",
    "obpi_receipt_emitted",
    "gate_checked",
    "attested",
    "acceptance_recorded",
    "red_receipt_emitted",
    "stage2_dispatch_recorded",
    "closeout_initiated",
}


def _registry(*types: str) -> DeliveryEventsFile:
    return DeliveryEventsFile.model_validate(
        {"_doc": "Fixture.", "cutover": _CUTOVER, "event_types": list(types or ["task_started"])}
    )


def _row(event: str, ts: str, **fields: object) -> dict[str, object]:
    return {"schema": "gzkit.ledger.v1", "event": event, "id": "TASK-0.1.0-01-01-01", "ts": ts} | (
        fields
    )


class TestNaming(unittest.TestCase):
    """An event names a REQ by either grammar anywhere in its values, or an outcome it holds."""

    def test_a_legacy_req_in_a_nested_payload_names_one(self):
        row = _row(
            "acceptance_recorded", _AFTER, payload={"obligations": [{"id": "REQ-0.1.0-01-02"}]}
        )
        self.assertTrue(names_req_or_outcome(row, frozenset()))

    def test_a_catalog_req_in_any_field_names_one(self):
        self.assertTrue(
            names_req_or_outcome(
                _row("gate_checked", _AFTER, evidence="REQ-0007-carry"), frozenset()
            )
        )

    def test_an_outcome_field_names_one_only_when_the_catalog_holds_its_id(self):
        held = frozenset({"OUT-0011-ses1-1"})
        self.assertTrue(
            names_req_or_outcome(_row("attested", _AFTER, outcome="OUT-0011-ses1-1"), held)
        )
        self.assertFalse(
            names_req_or_outcome(_row("attested", _AFTER, outcome="OUT-0091-ses9-1"), held)
        )

    def test_a_task_id_never_names_its_req_by_spelling(self):
        self.assertFalse(names_req_or_outcome(_row("task_started", _AFTER), frozenset()))

    def test_a_req_lookalike_inside_a_longer_token_is_not_a_name(self):
        row = _row(
            "gate_checked", _AFTER, evidence="see PREREQ-0012-x and REQ-0012-x_y and REQ-0012-x.y"
        )
        self.assertFalse(names_req_or_outcome(row, frozenset()))


class TestLegacyAndWorkPackage(unittest.TestCase):
    """RO-5 tranche 4: frozen OBPI and ADR work passes; new work names its package."""

    def test_an_obpi_or_adr_id_in_any_value_marks_frozen_legacy(self):
        for fields in (
            {"obpi_id": "OBPI-0.23.0-04"},
            {"adr_id": "ADR-0.23.0"},
            {"evidence": "closeout of ADR-0.0.3-hexagonal-architecture-tune-up"},
            {"adr_id": "ADR-pool.contractor-kit"},
        ):
            with self.subTest(fields=fields):
                self.assertTrue(is_frozen_legacy(_row("task_started", _AFTER, **fields)))

    def test_a_task_id_and_lookalikes_are_not_legacy(self):
        for fields in ({}, {"evidence": "PREADR-0.1.0 and XOBPI-0.1.0-01"}):
            with self.subTest(fields=fields):
                self.assertFalse(is_frozen_legacy(_row("task_started", _AFTER, **fields)))

    def test_legacy_and_a_held_work_package_are_not_unnamed(self):
        rows = [
            _row("task_started", _AFTER, obpi_id="OBPI-0.23.0-04"),
            _row("task_started", _AFTER, work_package="RP-0001-astral"),
            _row("task_started", _AFTER, work_package="RP-0009-ghost"),
        ]
        reading = forward_rule_reading(
            rows, _registry(), frozenset(), frozenset({"RP-0001-astral"})
        )
        self.assertEqual(
            (reading.read, reading.legacy, reading.unnamed), (3, 1, {"task_started": 1})
        )

    def test_an_event_on_a_held_order_names_its_package(self):
        # given an order the catalog holds in a held package, one in a package it does not
        # hold, an order it does not hold at all, and an order field no id can be (GHI #1454)
        orders = {"RO-0002-close": "RP-0012-kit", "RO-0003-stray": "RP-0099-gone"}
        cases = (
            ({"id": "RO-0002-close", "point": "RO-0002-close/final"}, {}),
            ({"order": "RO-0002-close"}, {}),
            ({"id": "RO-0003-stray"}, {"acceptance_recorded": 1}),
            ({"id": "RO-0009-ghost"}, {"acceptance_recorded": 1}),
            ({"order": ["RO-0002-close"]}, {"acceptance_recorded": 1}),
        )
        for fields, unnamed in cases:
            with self.subTest(fields=fields):
                # when the forward rule reads the one row
                reading = forward_rule_reading(
                    [_row("acceptance_recorded", _AFTER, **fields)],
                    _registry("acceptance_recorded"),
                    frozenset(),
                    frozenset({"RP-0012-kit"}),
                    orders,
                )
                # then only a row on the held order in the held package names it
                self.assertEqual(reading.unnamed, unnamed)


class TestReading(unittest.TestCase):
    """Only listed types after the cutover are read; legacy events never are."""

    def test_an_unnamed_listed_event_after_the_cutover_is_counted(self):
        reading = forward_rule_reading([_row("task_started", _AFTER)], _registry(), frozenset())
        self.assertEqual(
            (reading.read, reading.legacy, reading.unnamed), (1, 0, {"task_started": 1})
        )

    def test_a_legacy_event_is_not_read(self):
        rows = [_row("task_started", _BEFORE), _row("task_started", _CUTOVER)]
        reading = forward_rule_reading(rows, _registry(), frozenset())
        self.assertEqual((reading.read, reading.unnamed), (0, {}))

    def test_an_unlisted_type_and_a_named_event_are_not_counted(self):
        rows = [
            _row("insight_recorded", _AFTER),
            _row("task_started", _AFTER, req_id="REQ-0003-other"),
        ]
        reading = forward_rule_reading(rows, _registry(), frozenset())
        self.assertEqual((reading.read, reading.unnamed), (1, {}))

    def test_an_event_without_a_readable_timestamp_is_not_read(self):
        rows = [_row("task_started", ""), _row("task_started", "not a time")]
        self.assertEqual(forward_rule_reading(rows, _registry(), frozenset()).read, 0)


class TestRegistry(unittest.TestCase):
    """`data/catalog/delivery_events.json` is a declared registry with its committed schema."""

    def test_the_committed_schema_equals_the_model(self):
        self.assertEqual(load_schema("catalog_delivery_events"), delivery_events_json_schema())

    def test_the_cutover_must_carry_a_timezone_and_the_list_is_not_empty(self):
        for cutover, types in (("2026-10-22T12:00:00", ["task_started"]), (_CUTOVER, [])):
            with self.subTest(cutover=cutover, types=types), self.assertRaises(ValueError):
                DeliveryEventsFile.model_validate(
                    {"_doc": "d", "cutover": cutover, "event_types": types}
                )

    def test_the_live_registry_lists_the_nine_ruled_types(self):
        registry = load_delivery_events(_REPO)
        self.assertEqual(set(registry.event_types), _MEASURED_NINE)

    def test_the_registry_is_a_declared_config_registry(self):
        declared = json.loads((_REPO / "data" / "config_registry.json").read_text("utf-8"))
        self.assertIn(DELIVERY_EVENTS_FILE, declared["registries"])


class TestAuditRefuses(unittest.TestCase):
    """The audit refuses the unnamed events as one finding (RO-5 tranche 4)."""

    @override
    def setUp(self) -> None:
        self._tmp = TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        catalog = self.root / "data" / "catalog"
        catalog.mkdir(parents=True)
        for kind in (
            "families",
            "capabilities",
            "outcomes",
            "reqs",
            "externals",
            "work_packages",
            "orders",
            "return_to_service",
        ):
            (catalog / f"{kind}.json").write_text(
                json.dumps({"_doc": "Fixture.", kind: []}), encoding="utf-8"
            )
        registry = {"_doc": "Fixture.", "cutover": _CUTOVER, "event_types": ["task_started"]}
        (catalog / "delivery_events.json").write_text(json.dumps(registry), encoding="utf-8")
        ledger = self.root / ".gzkit" / "ledger.jsonl"
        ledger.parent.mkdir()
        rows = [
            _row("task_started", _BEFORE),
            _row("task_started", _AFTER),
            _row("task_started", _AFTER, req_id="REQ-0.1.0-01-01"),
        ]
        ledger.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")

    def test_one_unnamed_event_of_two_read_is_a_finding(self):
        errors = audit_catalog(self.root)
        findings = [e for e in errors if e.field == "delivery_events"]
        self.assertEqual(len(findings), 1)
        finding = findings[0]
        self.assertIn(f"1 of 2 delivery events since {_CUTOVER}", finding.message)
        self.assertIn("task_started 1", finding.message)

    def test_a_legacy_event_after_the_cutover_is_no_finding(self):
        ledger = self.root / ".gzkit" / "ledger.jsonl"
        row = _row("task_started", _AFTER, obpi_id="OBPI-0.23.0-04")
        ledger.write_text(json.dumps(row) + "\n", encoding="utf-8")
        self.assertEqual(audit_catalog(self.root), [])

    def test_a_project_without_the_registry_reads_no_delivery_events(self):
        (self.root / "data" / "catalog" / "delivery_events.json").unlink()
        self.assertEqual(audit_catalog(self.root), [])

    def test_an_inspection_on_a_held_order_is_no_finding(self):
        # given the catalog holding repair package RP-0016-stamp and its order RO-0001-close,
        # and one inspection recorded on the order, naming no REQ (GHI #1454)
        catalog = self.root / "data" / "catalog"
        package = {
            "id": "RP-0016-stamp", "kind": "repair", "outcome": None, "issues": [1183],
            "lane": "lite", "initial_conditions": "NA", "procedure": "NA",
            "test_and_inspection": "NA", "system_restoration": "NA",
            "oqe": [], "alterations": [], "departures": [],
        }  # fmt: skip
        order = {
            "id": "RO-0001-close", "work_package": "RP-0016-stamp", "aliases": [],
            "purpose": "p", "procedure": "NA",
        }  # fmt: skip
        for kind, record in (("work_packages", package), ("orders", order)):
            (catalog / f"{kind}.json").write_text(
                json.dumps({"_doc": "Fixture.", kind: [record]}), encoding="utf-8"
            )
        registry = {"_doc": "F.", "cutover": _CUTOVER, "event_types": ["acceptance_recorded"]}
        (catalog / "delivery_events.json").write_text(json.dumps(registry), encoding="utf-8")
        row = _row("acceptance_recorded", _AFTER, id="RO-0001-close", point="RO-0001-close/final")
        (self.root / ".gzkit" / "ledger.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
        # when the catalog is audited
        findings = audit_catalog(self.root)
        # then the structure checks pass, so the forward rule ran, and it refuses nothing:
        # the event names the order's package
        self.assertEqual(findings, [])

    def test_an_event_names_an_outcome_by_the_id_the_catalog_holds(self):
        """The audit reads the catalog's `OUT-` ids, never its codes (8aba472f8 review's F3).

        Contract § Rulings of 2026-12-17: an event points at an outcome by its id, the code a
        label; the forward rule's set of held outcomes is built from the catalog's ids.
        """
        # given the catalog holding outcome OUT-0011-ses1-1 (code SES1.1), admitted on an
        # operator ruling the ledger books, as tests/governance/test_catalog.py's tree is
        ruling = "2026-12-18T09:00:00.000000+00:00"
        catalog = self.root / "data" / "catalog"
        records = {
            "families": {"code": "SES", "band": "product", "name": "f", "scope": "s"},
            "capabilities": {
                "code": "SES1", "family": "SES", "name": "c", "scope": "s", "retired": False,
            },
            "outcomes": {
                "id": "OUT-0011-ses1-1", "code": "SES1.1", "capability": "SES1",
                "source": {"door": "operator", "record": ruling}, "modules": ["src/gzkit/"],
                "specification": None, "statement": "The operator can resume a session.",
                "owner": "g0", "user_facing": False, "governed_by": [], "depends_on": [],
                "feature": None, "retired": False,
            },
        }  # fmt: skip
        for kind, record in records.items():
            (catalog / f"{kind}.json").write_text(
                json.dumps({"_doc": "Fixture.", kind: [record]}), encoding="utf-8"
            )
        booked = {"schema": "gzkit.ledger.v1", "event": "insight_recorded", "id": ruling}
        booked |= {"ts": "2026-12-18T09:00:01+00:00", "source": "operator"}
        # its admission on the ledger, the start the audit reads the stored record against
        admitted = _row("outcome_transitioned", "2026-12-18T09:00:02+00:00", id="OUT-0011-ses1-1")
        admitted |= {"outcome": "OUT-0011-ses1-1", "to_state": "queued", "evidence": "e"}
        admitted |= {"record": records["outcomes"], "reqs": []}
        ledger = self.root / ".gzkit" / "ledger.jsonl"
        findings: dict[str, list[str | None]] = {}
        for name in ("OUT-0011-ses1-1", "SES1.1"):
            rows = [booked, admitted, _row("task_started", _AFTER, outcome=name)]
            ledger.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
            # when the catalog is audited with one delivery event naming the outcome by name
            findings[name] = [e.field for e in audit_catalog(self.root)]
        # then the event naming the held id passes, and the one naming the code is refused
        self.assertEqual(findings, {"OUT-0011-ses1-1": [], "SES1.1": ["delivery_events"]})

    def test_nothing_is_refused_when_every_event_is_named(self):
        ledger = self.root / ".gzkit" / "ledger.jsonl"
        row = _row("task_started", _AFTER, req_id="REQ-0.1.0-01-01")
        ledger.write_text(json.dumps(row) + "\n", encoding="utf-8")
        self.assertEqual(audit_catalog(self.root), [])


class TestNegativeControl(unittest.TestCase):
    def test_the_control_catches_its_fixture(self):
        from gzkit.enforcement import (
            EXEMPTS_NONE,
            _run_single_claim,
            production_enforcement_registry,
        )

        records = {r.claim_id: r for r in production_enforcement_registry()}
        record = records["requirements-catalog-forward-rule"]
        result = _run_single_claim(record)
        self.assertEqual(result.outcome, "PASS", result.message)
        self.assertEqual(record.exempts, EXEMPTS_NONE)
        self.assertIsNotNone(record.population)

    def test_reading_the_legacy_event_changes_the_count(self):
        """Moving the cutover before the pre-cutover event changes the count the control expects."""
        from gzkit.governance.trust_audits import _qc_nc_entrypoints as ep
        from gzkit.governance.trust_audits import _qc_negative_controls as nc

        tmp = Path(self.enterContext(TemporaryDirectory()))
        with patch.object(nc, "_mkroot", lambda slug: tmp / slug):
            root = nc._build_catalog_forward_rule()
        registry = root / "data" / "catalog" / "delivery_events.json"
        payload = json.loads(registry.read_text(encoding="utf-8"))
        payload["cutover"] = "2000-01-01T00:00:00+00:00"
        registry.write_text(json.dumps(payload), encoding="utf-8")
        (finding,) = ep._ep_catalog_forward_rule(root)
        self.assertIn("2 of 4 delivery events", finding.message)


if __name__ == "__main__":
    unittest.main()
