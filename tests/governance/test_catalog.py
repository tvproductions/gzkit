"""The requirements store, landed empty: RP-0003.

`docs/governance/RP-0003-requirements-store.md` § Tranches row 1: the three
catalog files with their schemas and models, the family legend seeded, and
`gz validate --catalog` with the structure checks. Done when the files validate,
the scope runs in `gz check`, the legend's eleven families pass and a malformed
entry fails.
"""

import contextlib
import io
import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override
from unittest.mock import patch

from pydantic import ValidationError as PydanticValidationError

from gzkit.advisory import advisory_lines
from gzkit.catalog_ledger import admitted_reqs, intakes
from gzkit.commands.catalog_intake import check_staged
from gzkit.core.exceptions import PolicyBreachError
from gzkit.enforcement import _run_single_claim, production_enforcement_registry
from gzkit.governance.trust_audits.catalog import audit_catalog, schema_findings
from gzkit.governance.trust_audits.catalog_sources import heading_anchors
from gzkit.ledger import Ledger
from gzkit.models.catalog import (
    CATALOG_FILES,
    Capability,
    CatalogReq,
    Family,
    Outcome,
    WorkPackage,
    catalog_json_schemas,
    load_catalog,
)
from gzkit.schemas import load_schema
from gzkit.traceability import covers
from tests.test_order_ledger import _raised

if TYPE_CHECKING:
    from collections.abc import Sequence

    from gzkit.core.validation_rules import ValidationError

_REPO = Path(__file__).resolve().parents[2]

#: Decision 8.3 of docs/governance/ieee/requirements-model.md, ruled 2026-10-18, its letters
#: recoded to a fixed three (the contract's § Rulings of 2026-10-30).
_RULED_BANDS = {
    "product": {"AIR", "SES", "CTL", "MNT", "PKG", "DEC"},
    "common": {"RQW", "GAT", "ATT", "LED", "QUA"},
}


def _family(code: str, band: str = "product") -> dict[str, str]:
    return {"code": code, "band": band, "name": f"family {code}", "scope": "One sentence."}


def _capability(code: str, family: str | None = None, **fields: object) -> dict[str, object]:
    base: dict[str, object] = {
        "code": code,
        "family": family if family is not None else code[:3],
        "name": f"capability {code}",
        "scope": "One sentence.",
        "retired": False,
    }
    return {**base, **fields}


#: The operator's ruling a fixture outcome is admitted on: an `insight_recorded` pointer the
#: fixture's ledger books with `source: operator` (the 2026-12-18 ruling on the source's records).
_RULING_TS = "2026-12-18T09:00:00.000000+00:00"


def _out_id(code: str) -> str:
    """`SES1.1` becomes `OUT-0011-ses1-1`: a distinct record id per fixture code."""
    number = int("".join(ch for ch in code if ch.isdigit()) or "0")
    return f"OUT-{number:04d}-{re.sub(r'[^a-z0-9]+', '-', code.lower()).strip('-')}"


def _outcome(code: str, capability: str | None = None, **fields: object) -> dict[str, object]:
    base: dict[str, object] = {
        "id": _out_id(code),
        "code": code,
        "capability": capability if capability is not None else code.partition(".")[0],
        "source": {"door": "operator", "record": _RULING_TS},
        "modules": ["src/gzkit/"],
        "specification": None,
        "statement": "The operator can resume a session.",
        "owner": "g0",
        "user_facing": False,
        "governed_by": [],
        "depends_on": [],
        "feature": None,
        "retired": False,
    }
    return {**base, **fields}


def _req(req_id: str, member_of: str = "OUT-0011-ses1-1") -> dict[str, object]:
    return {
        "id": req_id,
        "specialization": "catalog",
        "member_of": member_of,
        "statement": "Effect, because rationale.",
        "criteria": [
            {
                "state_or_input": "a fresh handoff",
                "required_outcome": "its steps are presented",
                "evidence": "a test id",
            }
        ],
        "kind": "BEHAVIOR",
        "revision": 1,
        "derives_from": ["FR-001"],
        "applies_to": [],
        "significant": False,
        "decided_by": None,
    }


def _wp(wp_id: str, kind: str = "repair", **fields: object) -> dict[str, object]:
    base: dict[str, object] = {
        "id": wp_id,
        "kind": kind,
        "outcome": "OUT-0011-ses1-1" if kind == "work" else None,
        "issues": [] if kind == "work" else [1183],
        "lane": None if kind == "work" else "lite",
        "initial_conditions": "NA",
        "procedure": "Task cards one and two.",
        "test_and_inspection": "NA",
        "system_restoration": "NA",
        "oqe": [],
        "alterations": [],
        "departures": [],
    }
    return {**base, **fields}


def _departure(dfs_id: str, duration: str = "temporary", **fields: object) -> dict[str, object]:
    base: dict[str, object] = {
        "id": dfs_id,
        "description": "The closing test cannot run on Windows yet.",
        "form": "waiver",
        "duration": duration,
        "clear_by": "the Windows runner lands" if duration == "temporary" else None,
        "req": None,
    }
    return {**base, **fields}


#: The stamp of every start `seat_starts` books, by which it finds them to book them again.
_SEATED_TS = "2026-12-18T08:59:59+00:00"


def _start_row(record: dict[str, object]) -> dict[str, object]:
    """Book *record*'s start as the verb that admits its kind of record does."""
    row: dict[str, object] = {"schema": "gzkit.ledger.v1", "ts": _SEATED_TS, "id": record["id"]}
    kind = record.get("specialization")
    if kind is None:
        moved = {"event": "outcome_transitioned", "outcome": record["id"], "to_state": "queued"}
        return row | moved | {"evidence": "e", "record": record, "reqs": []}
    started = row | {"req": record["id"], "record": record}
    if kind == "repair":
        return started | {"event": "repair_req_started"}
    return started | {"event": "catalog_req_admitted", "outcome": record.get("member_of")}


def seat_starts(root: Path) -> None:
    """Book every stored outcome and REQ as it now stands, so none reads as hand-written.

    A fixture writes records a project would have admitted. The starts it booked for records it
    has since replaced are taken out, so a test may write a store more than once.
    """
    records: list[dict[str, object]] = []
    for kind in ("outcomes", "reqs"):
        path = root / "data" / "catalog" / f"{kind}.json"
        if path.is_file():
            records += json.loads(path.read_text(encoding="utf-8"))[kind]
    path = root / ".gzkit" / "ledger.jsonl"
    path.parent.mkdir(exist_ok=True)
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    kept = [line for line in lines if line and json.loads(line).get("ts") != _SEATED_TS]
    starts = [json.dumps(_start_row(record)) for record in records if "id" in record]
    path.write_text("".join(f"{line}\n" for line in [*starts, *kept]), encoding="utf-8")


class _Tree(unittest.TestCase):
    """A temp project with a valid catalog; each test breaks one thing."""

    @override
    def setUp(self) -> None:
        self._tmp = TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "data" / "catalog").mkdir(parents=True)
        self.write("families", [_family("SES"), _family("GAT", "common")])
        self.write("capabilities", [_capability("SES1")])
        self.write("outcomes", [_outcome("SES1.1")])
        self.write("reqs", [_req("REQ-0001-stamp")])
        self.write("externals", [])
        self.write("work_packages", [])
        self.write("orders", [])
        self.write("return_to_service", [])
        # The REQ derives from FR-001, which tranche 3's derives_from check reads
        # from the live PRD under the configured PRD directory.
        prd = self.root / "design" / "prd" / "PRD-FIXTURE-1.0.0.md"
        prd.parent.mkdir(parents=True)
        prd.write_text("## 6. Requirements\n\n### FR-001: Init\n\nInit.\n", encoding="utf-8")
        self.book_row("insight_recorded", _RULING_TS, source="operator")

    def book_row(self, event: str, record_id: str, **fields: object) -> None:
        """Append one ledger row, as the `gz` verb that writes *event* would."""
        ledger = self.root / ".gzkit" / "ledger.jsonl"
        ledger.parent.mkdir(exist_ok=True)
        row: dict[str, object] = {"schema": "gzkit.ledger.v1", "event": event, "id": record_id}
        row |= {"ts": "2026-12-18T09:00:01+00:00", **fields}
        with ledger.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row) + "\n")

    def write(self, kind: str, entries: Sequence[object]) -> None:
        payload = {"_doc": "Fixture catalog.", kind: entries}
        self.write_raw(kind, json.dumps(payload))
        if kind in {"outcomes", "reqs"}:
            seat_starts(self.root)

    def write_raw(self, kind: str, text: str) -> None:
        (self.root / "data" / "catalog" / f"{kind}.json").write_text(text, encoding="utf-8")

    def audit(self) -> list[ValidationError]:
        """Run the audit; a crash in place of its findings fails by assertion."""
        found: list[ValidationError] = []
        raised = _raised(lambda: found.extend(audit_catalog(self.root)))
        self.assertIsNone(raised, f"the audit crashed instead of reporting: {raised!r}")
        return found

    def audit_with(self, outcomes: Sequence[object]) -> list[ValidationError]:
        """Write *outcomes* in place of the fixture's and audit the tree."""
        self.write("outcomes", outcomes)
        return self.audit()

    def fields(self) -> list[str | None]:
        return [error.field for error in self.audit()]


class TestModels(unittest.TestCase):
    """Each entry is a frozen model that refuses a shape the spec does not allow."""

    def test_a_family_code_is_three_capital_letters(self):
        """Family codes are a fixed three letters."""
        # given
        refused = ("H", "SE", "SESS", "ses", "S1S", "")
        # when
        family = Family.model_validate(_family("SES"))
        # then
        self.assertEqual(family.code, "SES")
        for code in refused:
            with self.subTest(code=code), self.assertRaises(PydanticValidationError):
                Family.model_validate(_family(code))

    def test_a_family_band_is_product_or_common(self):
        with self.assertRaises(PydanticValidationError):
            Family.model_validate(_family("SES", "other"))

    def test_an_outcome_code_is_a_family_code_a_capability_and_one_dotted_part(self):
        """Exactly three catalog levels, `SES1.4`."""
        # given
        admitted = ("SES1.4", "AIR12.3", "QUA1.10")
        refused = (
            "SES1", "SES1.4.2", "H1.4", "SESS1.4", "SES", "ses1.4",
            "SES01.4", "SES1.04", "SES1.", "SES.4", "SES1.0", "SES0.1",
        )  # fmt: skip
        # when
        codes = [Outcome.model_validate(_outcome(code)).code for code in admitted]
        # then
        self.assertEqual(codes, list(admitted))
        for code in refused:
            with self.subTest(code=code), self.assertRaises(PydanticValidationError):
                Outcome.model_validate(_outcome(code))

    def test_a_capability_code_is_a_family_code_and_a_number(self):
        """Requirements model § 13.2: a capability is its family and a number, `SES1`."""
        # given
        admitted = ("SES1", "AIR12", "QUA10")
        refused = ("SES", "SES1.4", "SES0", "SES01", "ses1", "SESS1", "S1", "")
        # when
        codes = [Capability.model_validate(_capability(code, "SES")).code for code in admitted]
        # then
        self.assertEqual(codes, list(admitted))
        for code in refused:
            with self.subTest(code=code), self.assertRaises(PydanticValidationError):
                Capability.model_validate(_capability(code, "SES"))

    def test_a_capability_names_its_family_in_a_field_and_carries_no_work(self):
        """W3: the parent is a field; § Rulings of 2026-10-29: a capability carries no work."""
        # given
        record = _capability("SES1")
        # when
        capability = Capability.model_validate(record)
        # then
        self.assertEqual((capability.family, capability.retired), ("SES", False))
        for field in ("family", "name", "scope", "retired"):
            with self.subTest(missing=field), self.assertRaises(PydanticValidationError):
                Capability.model_validate({k: v for k, v in record.items() if k != field})
        for field, value in (("family", "SE"), ("name", ""), ("scope", "")):
            with self.subTest(bad=field), self.assertRaises(PydanticValidationError):
                Capability.model_validate({**record, field: value})
        with self.assertRaises(PydanticValidationError):
            Capability.model_validate({**record, "outcomes": ["SES1.1"]})

    def test_an_outcome_names_its_capability_in_a_field(self):
        """W3: the outcome carries `capability`, a capability code."""
        # given
        record = _outcome("SES1.1")
        # when
        outcome = Outcome.model_validate(record)
        # then
        self.assertEqual(outcome.capability, "SES1")
        with self.assertRaises(PydanticValidationError):
            Outcome.model_validate({k: v for k, v in record.items() if k != "capability"})
        for value in ("SES", "SES1.1", "ses1"):
            with self.subTest(capability=value), self.assertRaises(PydanticValidationError):
                Outcome.model_validate({**record, "capability": value})

    def test_an_outcome_carries_its_record_id_beside_its_code(self):
        """Requirements model § 13.6 correction 2: `OUT-nnnn-<slug>`, the code kept beside it."""
        # given
        record = _outcome("SES1.1")
        # when
        outcome = Outcome.model_validate(record)
        # then
        self.assertEqual((outcome.id, outcome.code), ("OUT-0011-ses1-1", "SES1.1"))
        for value in ("OUT-11-ses1-1", "OUT-0011", "out-0011-ses1-1", "REQ-0011-ses1-1"):
            with self.subTest(id=value), self.assertRaises(PydanticValidationError):
                Outcome.model_validate({**record, "id": value})

    def test_an_outcome_names_its_source_by_one_of_the_five_doors(self):
        """The ruling and the ruling of 2026-12-17: `source` is `{door, record}`, required."""
        # given
        record = _outcome("SES1.1")
        doors = ("feature_package", "rnd_disposition", "deferred_finding", "operator", "adr")
        # when
        admitted = [
            Outcome.model_validate({**record, "source": {"door": door, "record": "x"}})
            for door in doors
        ]
        # then
        self.assertEqual(tuple(o.source.door for o in admitted), doors)
        for source in (
            {"door": "pool", "record": "x"},
            {"door": "operator", "record": ""},
            {"door": "operator"},
        ):
            with self.subTest(source=source), self.assertRaises(PydanticValidationError):
                Outcome.model_validate({**record, "source": source})
        with self.assertRaises(PydanticValidationError):
            Outcome.model_validate({k: v for k, v in record.items() if k != "source"})

    def test_an_outcome_names_at_least_one_module(self):
        """The ruling and the ruling of 2026-12-18: a footprint from admission on."""
        # given
        record = _outcome("SES1.1")
        # when
        outcome = Outcome.model_validate(record)
        # then
        self.assertEqual(outcome.modules, ("src/gzkit/",))
        with self.assertRaises(PydanticValidationError):
            Outcome.model_validate({**record, "modules": []})
        with self.assertRaises(PydanticValidationError):
            Outcome.model_validate({k: v for k, v in record.items() if k != "modules"})

    def test_an_outcome_specification_is_a_markdown_path_under_the_outcomes_folder(self):
        """The ruling of 2026-12-17: a path under `docs/design/outcomes/`, null until specified."""
        # given
        record = _outcome("SES1.1")
        # when
        specified = Outcome.model_validate(
            {**record, "specification": "docs/design/outcomes/OUT-0011-ses1-1.md"}
        )
        # then
        self.assertIsNone(Outcome.model_validate(record).specification)
        self.assertEqual(specified.specification, "docs/design/outcomes/OUT-0011-ses1-1.md")
        for value in ("docs/design/OUT-0011.md", "docs/design/outcomes/OUT-0011.txt", ""):
            with self.subTest(specification=value), self.assertRaises(PydanticValidationError):
                Outcome.model_validate({**record, "specification": value})

    def test_a_req_id_is_the_area_free_sequential_grammar(self):
        req_id = "REQ-0012-import-name"
        self.assertEqual(CatalogReq.model_validate(_req(req_id)).id, req_id)
        for req_id in (
            "REQ-12",
            "REQ-0012",
            "REQ-12-import",
            "REQ-0012-1import",
            "REQ-0.35.0-01-01",
            "REQ-H1-1",
            "req-0012-import",
        ):
            with self.subTest(req_id=req_id), self.assertRaises(PydanticValidationError):
                CatalogReq.model_validate(_req(req_id))

    def test_a_req_carries_one_kind_of_three(self):
        with self.assertRaises(PydanticValidationError):
            CatalogReq.model_validate({**_req("REQ-0001-stamp"), "kind": "PROSE"})

    def test_a_req_has_at_least_one_criterion_and_a_positive_revision(self):
        with self.assertRaises(PydanticValidationError):
            CatalogReq.model_validate({**_req("REQ-0001-stamp"), "criteria": []})
        with self.assertRaises(PydanticValidationError):
            CatalogReq.model_validate({**_req("REQ-0001-stamp"), "revision": 0})

    def test_a_req_carries_no_proof_and_an_outcome_no_lifecycle_state(self):
        """Proof and delivery status live only in the ledger (decisions 3 and 4)."""
        with self.assertRaises(PydanticValidationError):
            CatalogReq.model_validate({**_req("REQ-0001-stamp"), "verdict": "SATISFIED"})
        with self.assertRaises(PydanticValidationError):
            Outcome.model_validate({**_outcome("SES1.1"), "state": "validated"})

    def test_entries_are_frozen(self):
        family = Family.model_validate(_family("SES"))
        with self.assertRaises(PydanticValidationError):
            family.code = "GAT"  # ty: ignore[invalid-assignment]


class TestSchemas(unittest.TestCase):
    """The committed schemas are the models' projection, so neither drifts alone."""

    def test_each_committed_schema_equals_its_model(self):
        for kind, schema in catalog_json_schemas().items():
            with self.subTest(kind=kind):
                self.assertEqual(load_schema(f"catalog_{kind}"), schema)

    def test_each_kind_is_one_file(self):
        self.assertEqual(set(catalog_json_schemas()), set(CATALOG_FILES))


class TestStructure(_Tree):
    """`audit_catalog`'s tranche-1 structure checks; the edges are tranche 3's tests."""

    def test_a_valid_catalog_passes(self):
        self.assertEqual(audit_catalog(self.root), [])

    def test_the_catalog_loads_as_models(self):
        catalog = load_catalog(self.root)
        self.assertEqual([f.code for f in catalog.families], ["SES", "GAT"])
        self.assertEqual([o.code for o in catalog.outcomes], ["SES1.1"])
        self.assertEqual([r.id for r in catalog.reqs], ["REQ-0001-stamp"])

    def test_a_missing_file_is_a_finding(self):
        (self.root / "data" / "catalog" / "reqs.json").unlink()
        self.assertEqual(self.fields(), ["reqs"])

    def test_malformed_json_is_a_finding(self):
        self.write_raw("outcomes", "{nope")
        self.assertEqual(self.fields(), ["outcomes"])

    def test_a_malformed_entry_fails_against_the_schema(self):
        self.write("families", [_family("SES", "other")])
        errors = audit_catalog(self.root)
        self.assertEqual([e.field for e in errors], ["families"])
        self.assertIn("band", errors[0].message)

    def test_a_finding_names_the_file_the_ruling_and_the_recovery(self):
        """Three-part recovery prose (.gzkit/rules/guardrail-feedback-prose.md)."""
        self.write("families", [_family("SES", "other")])
        (error,) = audit_catalog(self.root)
        self.assertEqual(error.artifact, "data/catalog/families.json")
        self.assertIn("RP-0003-requirements-store.md", error.message)
        self.assertIn("uv run gz validate --catalog", error.message)

    def test_a_file_without_its_doc_header_fails(self):
        self.write_raw("reqs", json.dumps({"reqs": []}))
        self.assertEqual(self.fields(), ["reqs"])

    def test_a_duplicate_family_code_fails(self):
        self.write("families", [_family("SES"), _family("SES", "common")])
        self.assertEqual(self.fields(), ["families"])

    def test_a_duplicate_outcome_code_fails(self):
        self.write("outcomes", [_outcome("SES1.1"), _outcome("SES1.1", id="OUT-0012-twin")])
        self.assertEqual(self.fields(), ["outcomes"])

    def test_a_duplicate_req_id_fails(self):
        self.write("reqs", [_req("REQ-0001-stamp"), _req("REQ-0001-stamp")])
        self.assertEqual(self.fields(), ["reqs"])

    def test_a_duplicate_capability_code_fails_a_retired_one_included(self):
        """A retired capability keeps its record, so its code is never minted again."""
        # given
        self.write("capabilities", [_capability("SES1"), _capability("SES1", retired=True)])
        # when
        fields = self.fields()
        # then
        self.assertEqual(fields, ["capabilities"])

    def test_a_capability_in_a_family_the_legend_lacks_fails(self):
        """W3: the family field is held to a family record."""
        # given
        self.write("capabilities", [_capability("SES1"), _capability("ZZZ1")])
        # when
        errors = self.audit()
        # then
        self.assertEqual([e.field for e in errors], ["capabilities"])
        self.assertIn("ZZZ1", errors[0].message)

    def test_a_capability_whose_code_is_not_its_familys_fails(self):
        """W3: the code is held to its parent, so `GAT1` cannot sit in `SES`."""
        # given
        self.write("capabilities", [_capability("SES1"), _capability("GAT1", "SES")])
        # when
        errors = self.audit()
        # then
        self.assertEqual([e.field for e in errors], ["capabilities"])
        self.assertIn("GAT1", errors[0].message)

    def test_an_outcome_under_a_capability_with_no_record_fails(self):
        """An outcome under a capability that has no record is refused."""
        # given
        self.write("outcomes", [_outcome("SES1.1"), _outcome("SES2.1")])
        # when
        errors = self.audit()
        # then
        self.assertEqual([e.field for e in errors], ["outcomes"])
        self.assertIn("SES2.1", errors[0].message)
        self.assertIn("SES2", errors[0].message.replace("SES2.1", ""))

    def test_an_outcome_whose_code_is_not_its_capabilitys_fails(self):
        """W3: the code is held to its parent, so `SES1.1` cannot sit in `SES2`, nor
        `SES11.1` in `SES1`: the capability's code is the whole part before the dot."""
        # given
        self.write("capabilities", [_capability("SES1"), _capability("SES2"), _capability("SES11")])
        self.write("outcomes", [_outcome("SES1.1", "SES2"), _outcome("SES11.1", "SES1")])
        # when
        errors = self.audit()
        # then
        self.assertEqual([e.field for e in errors], ["outcomes"])
        self.assertIn("SES1.1, SES11.1", errors[0].message)

    def test_the_family_is_read_through_the_records_never_the_spelling(self):
        """W3 and decision 2: a code's spelling proves nothing. An outcome whose code opens
        with a legend family is still refused when its capability has no record."""
        # given
        self.write("capabilities", [])
        # when
        fields = self.fields()
        # then
        self.assertEqual(fields, ["outcomes"])

    def test_a_retired_outcome_still_holds_its_code(self):
        """A retired code stays in the file so it is never reused."""
        retired = _outcome("SES1.1", id="OUT-0012-twin", retired=True)
        self.write("outcomes", [_outcome("SES1.1"), retired])
        self.assertEqual(self.fields(), ["outcomes"])


class TestOutcomeRecords(_Tree):
    """The outcome record: its `OUT-` id, modules, source and specification (§ 13.6)."""

    def test_an_outcome_id_or_its_number_is_never_reused(self):
        """W17: a record id's number keys it, so neither the id nor its number repeats."""
        # given
        twin = _outcome("SES1.2", id="OUT-0011-ses1-1")
        renamed = _outcome("SES1.2", id="OUT-0011-another-slug")
        # when
        found = {
            name: self.audit_with(outcomes)
            for name, outcomes in (
                ("id", [_outcome("SES1.1"), twin]),
                ("number", [_outcome("SES1.1"), renamed]),
            )
        }
        # then
        for name, errors in found.items():
            with self.subTest(reused=name):
                self.assertEqual({e.field for e in errors}, {"outcomes"})
                self.assertIn("appear more than once", errors[0].message)
                self.assertIn("OUT-0011", errors[0].message)
        # and the second copy of one id is in another form than the one booked, which the check
        # names beside the repeated id (REQ-0023 criterion 4)
        self.assertEqual([len(found["id"]), len(found["number"])], [2, 1])
        self.assertIn("OUT-0011-ses1-1 differs from its last booked form", found["id"][1].message)

    def test_an_outcome_module_that_names_no_literal_path_fails(self):
        """The repair footprint's shape: each module names a literal path."""
        # given
        self.write("outcomes", [_outcome("SES1.1", modules=["src/gzkit/", "s*/x.py"])])
        # when
        errors = self.audit()
        # then
        self.assertEqual([e.field for e in errors], ["outcomes"])
        self.assertIn("s*/x.py", errors[0].message)

    def test_a_specification_names_a_file_that_exists(self):
        """The ruling of 2026-12-17: once set, the specification path is checked to exist."""
        # given
        path = "docs/design/outcomes/OUT-0011-ses1-1.md"
        self.write("outcomes", [_outcome("SES1.1", specification=path)])
        # when
        missing = self.audit()
        (self.root / path).parent.mkdir(parents=True)
        (self.root / path).write_text("# SES1.1\n", encoding="utf-8")
        present = self.audit()
        # then
        self.assertEqual([e.field for e in missing], ["outcomes"])
        self.assertIn(path, missing[0].message)
        self.assertEqual(present, [])

    def test_each_door_names_a_record_in_its_own_form(self):
        """The ruling of 2026-12-18: each door's record is that door's record kind."""
        # given
        malformed = {
            "feature_package": "WP-0001-x",
            "deferred_finding": "DSC-1-x",
            "adr": "ADR-pool.x",
            "rnd_disposition": "docs/governance/x.md#a",
            "operator": "yesterday",
        }
        # when
        found = {
            door: self.audit_with([_outcome("SES1.1", source={"door": door, "record": record})])
            for door, record in malformed.items()
        }
        # then
        for door, errors in found.items():
            with self.subTest(door=door):
                self.assertEqual([e.field for e in errors], ["outcomes"])
                self.assertIn(malformed[door], errors[0].message)

    def test_each_door_names_a_record_that_exists(self):
        """The ruling of 2026-12-18: `gz validate --catalog` reads each record where it lives."""
        # given
        self.book_row("insight_recorded", "2026-12-18T09:30:00.000000+00:00", source="agent")
        absent = {
            "feature_package": "FP-0001-sessions",
            "deferred_finding": "DSC-0007-unbooked",
            "adr": "ADR-0.1.0-unbooked",
            "rnd_disposition": "docs/rnd/missing-run.md#decision",
            "operator": "2026-12-18T09:30:00.000000+00:00",
        }
        # when
        found = {
            door: self.audit_with([_outcome("SES1.1", source={"door": door, "record": record})])
            for door, record in absent.items()
        }
        # then
        for door, errors in found.items():
            with self.subTest(door=door):
                self.assertEqual([e.field for e in errors], ["outcomes"])
                self.assertIn(absent[door], errors[0].message)

    def test_a_door_whose_record_exists_passes(self):
        """Each door passes once its record is where that door's kind lives."""
        # given
        self.book_row("discrepancy_recorded", "DSC-0007-booked")
        self.book_row("adr_created", "ADR-0.1.0-booked")
        run = self.root / "docs" / "rnd" / "a-run.md"
        run.parent.mkdir(parents=True)
        run.write_text("# A run\n\n## decision · keep the door\n", encoding="utf-8")
        present = {
            "deferred_finding": "DSC-0007-booked",
            "adr": "ADR-0.1.0-booked",
            "rnd_disposition": "docs/rnd/a-run.md#decision-keep-the-door",
            "operator": _RULING_TS,
        }
        # when
        found = {
            door: self.audit_with([_outcome("SES1.1", source={"door": door, "record": record})])
            for door, record in present.items()
        }
        # then
        self.assertEqual(found, {door: [] for door in present})

    def test_an_rnd_record_names_a_heading_its_run_record_holds(self):
        """The ruling of 2026-12-18: the anchor is a heading of the run record, as the docs
        build spells it, so a run record that exists does not stand for a decision it lacks."""
        # given
        run = self.root / "docs" / "rnd" / "a-run.md"
        run.parent.mkdir(parents=True)
        run.write_text("# A run\n\n## decision · keep the door\n", encoding="utf-8")
        record = "docs/rnd/a-run.md#decision-close-the-door"
        # when
        errors = self.audit_with(
            [_outcome("SES1.1", source={"door": "rnd_disposition", "record": record})]
        )
        # then
        self.assertEqual([e.field for e in errors], ["outcomes"])
        self.assertIn(record, errors[0].message)

    def test_a_renamed_adr_is_named_by_its_current_id(self):
        """The ruling of 2026-12-18: an ADR is read where it lives, which for a renamed or
        promoted ADR is the ledger's rename map, so its current id passes and its old one fails."""
        # given
        self.book_row("adr_created", "ADR-pool.first-name")
        self.book_row("artifact_renamed", "ADR-pool.first-name", new_id="ADR-0.2.0-first-name")
        self.book_row("adr_created", "ADR-0.1.0-before")
        self.book_row("artifact_renamed", "ADR-0.1.0-before", new_id="ADR-0.1.0-after")
        # when
        found = {
            record: self.audit_with([_outcome("SES1.1", source={"door": "adr", "record": record})])
            for record in ("ADR-0.2.0-first-name", "ADR-0.1.0-after", "ADR-0.1.0-before")
        }
        # then
        self.assertEqual(found["ADR-0.2.0-first-name"], [])
        self.assertEqual(found["ADR-0.1.0-after"], [])
        self.assertEqual([e.field for e in found["ADR-0.1.0-before"]], ["outcomes"])

    def test_a_path_out_of_its_folder_is_refused(self):
        """The ruling of 2026-12-18: a run record is a file directly under docs/rnd/, and a
        specification one directly under docs/design/outcomes/; neither path climbs out."""
        # given
        target = self.root / "docs" / "governance" / "x.md"
        target.parent.mkdir(parents=True)
        target.write_text("# Rulings\n", encoding="utf-8")
        climbing = {"door": "rnd_disposition", "record": "docs/rnd/../governance/x.md#rulings"}
        # when
        errors = self.audit_with([_outcome("SES1.1", source=climbing)])
        # then
        self.assertEqual([e.field for e in errors], ["outcomes"])
        for value in ("docs/design/outcomes/../../README.md", "docs/design/outcomes/sub/x.md"):
            with self.subTest(specification=value), self.assertRaises(PydanticValidationError):
                Outcome.model_validate(_outcome("SES1.1", specification=value))

    def test_a_run_record_heading_reads_as_the_docs_build_reads_it(self):
        """The anchor is the docs build's (toc and attr_list): a fenced comment is no heading,
        a repeat takes `_1`, and quoted, setext, list-item and `{#id}` headings all count."""
        # given
        text = (
            "# Probe\n\n## decision · pick A\n\n## decision · pick A\n\n"
            "```python\n# decision fake\n```\n\n> ## decision quoted\n\n"
            "## With an attr {#custom-id}\n\nDecision setext\n---------------\n\n"
            "- #42 in a list\n"
        )
        # when
        anchors = heading_anchors(text)
        # then
        expected = {
            "probe",
            "decision-pick-a",
            "decision-pick-a_1",
            "decision-quoted",
            "custom-id",
            "decision-setext",
            "42-in-a-list",
        }
        self.assertEqual(anchors, expected)


class TestOutcomeNames(_Tree):
    """A record names an outcome by its `OUT-` id, its code a label (§ Rulings of 2026-12-17)."""

    def test_a_req_and_a_work_package_name_their_outcome_by_its_id(self):
        # given
        req, package = _req("REQ-0001-stamp"), _wp("WP-0001-x", "work")
        # when
        named = (CatalogReq.model_validate(req), WorkPackage.model_validate(package))
        # then
        self.assertEqual([named[0].member_of, named[1].outcome], ["OUT-0011-ses1-1"] * 2)
        for value in ("SES1.1", "OUT-0011", "OUT-11-ses1-1"):
            with self.subTest(value=value), self.assertRaises(PydanticValidationError):
                CatalogReq.model_validate({**req, "member_of": value})
            with self.subTest(value=value), self.assertRaises(PydanticValidationError):
                WorkPackage.model_validate({**package, "outcome": value})

    def test_a_req_names_an_outcome_id_the_catalog_holds(self):
        # given
        self.write("reqs", [_req("REQ-0001-stamp", member_of="OUT-0012-ses1-2")])
        # when
        errors = self.audit()
        # then
        self.assertEqual([e.field for e in errors], ["member_of"])
        self.assertIn("OUT-0012-ses1-2", errors[0].message)

    def test_an_outcome_depends_on_another_by_its_id(self):
        # given
        named_by_id = _outcome("SES1.2", depends_on=["OUT-0011-ses1-1"])
        named_by_code = _outcome("SES1.2", depends_on=["SES1.1"])
        # when
        by_id = self.audit_with([_outcome("SES1.1"), named_by_id])
        by_code = self.audit_with([_outcome("SES1.1"), named_by_code])
        # then
        self.assertEqual(by_id, [])
        self.assertEqual([e.field for e in by_code], ["depends_on"])
        self.assertIn("SES1.2 -> SES1.1", by_code[0].message)

    def test_a_user_facing_outcome_counts_the_reqs_its_id_names(self):
        # given a user-facing outcome whose REQ is SATISFIED, so its proof is owed (decision 10)
        facing = _outcome("SES1.1", user_facing=True, feature="features/resume.feature")
        feature = self.root / "features" / "resume.feature"
        feature.parent.mkdir()
        feature.write_text("@SES1.1\nFeature: Resume\n", encoding="utf-8")
        proof: dict[str, object] = {"schema": "gzkit.ledger.v1"}
        proof |= {"event": "req_proof_recorded"}
        proof |= {"id": "REQ-0001-stamp", "req": "REQ-0001-stamp", "revision": 1}
        proof |= {"ts": "2026-12-22T09:00:00+00:00", "commit": "0" * 7}
        proof |= {"verdict": "SATISFIED", "evidence": "e"}
        ledger = self.root / ".gzkit" / "ledger.jsonl"
        ledger.parent.mkdir(exist_ok=True)
        with ledger.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(proof) + "\n")
        # when
        errors = self.audit_with([facing])
        # then
        self.assertEqual([e.field for e in errors], ["scenario", "covers"])
        self.assertIn("REQ-0001-stamp", errors[0].message)


class TestWorkPackages(_Tree):
    """The work-package store's structure (amendment 4)."""

    def test_a_repair_and_a_delivery_package_pass(self):
        self.write(
            "work_packages",
            [_wp("RP-0001-astral"), _wp("WP-0002-resume", "work")],
        )
        self.assertEqual(audit_catalog(self.root), [])
        catalog = load_catalog(self.root)
        self.assertEqual([wp.kind for wp in catalog.work_packages], ["repair", "work"])

    def test_the_id_is_one_series_never_the_kinds_spelling(self):
        for wp_id in ("RO-9", "WP-1-x", "WP-01", "WP-01-Astral", "wp-01-astral"):
            with self.subTest(wp_id=wp_id), self.assertRaises(PydanticValidationError):
                WorkPackage.model_validate(_wp(wp_id))

    def test_a_package_carries_no_lifecycle_state(self):
        """State lives only in the ledger."""
        with self.assertRaises(PydanticValidationError):
            WorkPackage.model_validate({**_wp("RP-0001-x"), "state": "frozen"})

    def test_an_id_or_its_number_is_never_reused(self):
        for second in ("RP-0001-astral", "RP-0001-other"):
            with self.subTest(second=second):
                self.write("work_packages", [_wp("RP-0001-astral"), _wp(second, issues=[7])])
                self.assertEqual(self.fields(), ["work_packages"])

    def test_a_delivery_package_names_its_outcome_and_holds_no_lane_or_issue(self):
        for fields in ({"outcome": None}, {"lane": "heavy"}, {"issues": [12]}):
            with self.subTest(fields=fields):
                self.write("work_packages", [_wp("WP-0001-x", "work", **fields)])
                self.assertEqual(self.fields(), ["work_packages"])

    def test_a_repair_package_names_its_issues_and_stores_its_lane(self):
        for fields in ({"issues": []}, {"lane": None}, {"outcome": "OUT-0011-ses1-1"}):
            with self.subTest(fields=fields):
                self.write("work_packages", [{**_wp("RP-0001-x"), **fields}])
                self.assertEqual(self.fields(), ["work_packages"])

    def hold_without_issues(self, *ids: str) -> None:
        payload = {"_doc": "Fixture baseline.", "packages": list(ids)}
        path = self.root / "data" / "held_package_issue_baseline.json"
        path.write_text(json.dumps(payload), encoding="utf-8")

    def test_a_held_package_the_baseline_lists_may_carry_no_issue_yet(self):
        """The minting's act 3 (operator, 2026-12-09, "A"): issues arrive at act 5."""
        self.hold_without_issues("RP-0000-drydock")
        self.write("work_packages", [_wp("RP-0000-drydock", issues=[])])
        self.assertEqual(self.fields(), [])

    def test_a_held_package_the_baseline_does_not_list_still_names_an_issue(self):
        self.hold_without_issues("RP-0001-cut-measurement")
        self.write("work_packages", [_wp("RP-0000-drydock", issues=[])])
        errors = self.audit()
        self.assertEqual([e.field for e in errors], ["work_packages"])
        self.assertIn("names no issue", errors[0].message)

    def test_the_baseline_lists_held_numbers_only(self):
        self.hold_without_issues("RP-0016-later")
        self.write("work_packages", [_wp("RP-0016-later", issues=[])])
        messages = [e.message for e in self.audit() if e.field == "work_packages"]
        self.assertTrue(any("RP-0016-later" in m and "held" in m for m in messages), messages)
        self.assertTrue(any("names no issue" in m for m in messages), messages)

    def test_a_listed_package_that_carries_an_issue_is_a_dead_row(self):
        self.hold_without_issues("RP-0000-drydock")
        self.write("work_packages", [_wp("RP-0000-drydock", issues=[7])])
        messages = [e.message for e in self.audit() if e.field == "work_packages"]
        self.assertTrue(any("RP-0000-drydock" in m and "carries" in m for m in messages), messages)

    def test_a_delivery_package_names_an_outcome_the_catalog_holds(self):
        self.write("work_packages", [_wp("WP-0001-x", "work", outcome="OUT-0091-ses9-1")])
        errors = audit_catalog(self.root)
        self.assertEqual([e.field for e in errors], ["work_packages"])
        self.assertIn("OUT-0091-ses9-1", errors[0].message)

    def test_each_issue_belongs_to_one_repair_package(self):
        self.write("work_packages", [_wp("RP-0001-a"), _wp("RP-0002-b")])
        errors = audit_catalog(self.root)
        self.assertEqual([e.field for e in errors], ["work_packages"])
        self.assertIn("#1183", errors[0].message)
        self.assertIn("Each issue belongs to exactly one repair package", errors[0].message)

    def test_an_old_name_resolves_to_one_package(self):
        """The held package keys RP-0009, so a record minted there would share its old names.

        § 13.3: `WP-01-astral-toolchain` becomes `RP-0009-astral-toolchain`, and `RO-9`,
        `WP-01` and `WP-0001` resolve to it; a second record keying `RP-0009` would make each
        of them name two packages (GHI #1302).
        """
        self.write(
            "work_packages",
            [_wp("WP-01-astral-toolchain"), _wp("RP-0009-other", issues=[7])],
        )
        self.assertEqual(self.fields(), ["work_packages"])

    def test_a_temporary_departure_has_a_clear_by_condition_and_a_permanent_one_none(self):
        for departure in (
            _departure("DFS-1", clear_by=None),
            _departure("DFS-1", "permanent", clear_by="never"),
        ):
            with self.subTest(departure=departure):
                self.write("work_packages", [_wp("RP-0001-x", departures=[departure])])
                self.assertEqual(self.fields(), ["work_packages"])

    def test_a_departure_on_a_req_names_one_the_catalog_holds(self):
        self.write(
            "work_packages",
            [_wp("RP-0001-x", departures=[_departure("DFS-1", req="REQ-0001-stamp")])],
        )
        self.assertEqual(audit_catalog(self.root), [])
        self.write(
            "work_packages",
            [_wp("RP-0001-x", departures=[_departure("DFS-1", req="REQ-0002-import")])],
        )
        self.assertEqual(self.fields(), ["work_packages"])

    def test_alteration_and_departure_ids_are_unique_within_their_package(self):
        alteration = {"id": "ALT-1", "description": "Rekey.", "configuration_change": "replaced"}
        for fields in (
            {"alterations": [alteration, alteration]},
            {"departures": [_departure("DFS-1"), _departure("DFS-1")]},
        ):
            with self.subTest(fields=fields):
                self.write("work_packages", [{**_wp("RP-0001-x"), **fields}])
                self.assertEqual(self.fields(), ["work_packages"])

    def test_a_section_left_empty_fails_where_na_passes(self):
        self.write("work_packages", [_wp("RP-0001-x", system_restoration="")])
        self.assertEqual(self.fields(), ["work_packages"])

    def test_a_package_the_ledger_has_booked_stays_in_the_store(self):
        """An id the ledger names is never reused, so its record is never dropped."""
        row = {
            "schema": "gzkit.ledger.v1",
            "event": "work_package_transitioned",
            "id": "RP-0007-gone",
            "ts": "2026-10-28T08:00:00+00:00",
            "work_package": "RP-0007-gone",
            "to_state": "initiated",
            "evidence": "evt-1",
            "operator_text": "start",
        }
        ledger = self.root / ".gzkit" / "ledger.jsonl"
        ledger.parent.mkdir(exist_ok=True)
        with ledger.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row) + "\n")
        errors = audit_catalog(self.root)
        self.assertEqual([e.field for e in errors], ["work_packages"])
        self.assertIn("RP-0007-gone", errors[0].message)
        self.write("work_packages", [_wp("RP-0007-gone")])
        self.assertEqual(audit_catalog(self.root), [])


_ON_RECORD = "REQ-0024-catalog-edit-on-record"
_REPAIR_ID = "REQ-0002-import"


class _BookedTree(_Tree):
    """A tree whose every record's start is booked, changed by an edit's row or by hand."""

    @override
    def setUp(self) -> None:
        """Hold an outcome, a catalog REQ and a repair REQ, each with its start booked."""
        super().setUp()
        self.write("work_packages", [_wp("RP-0001-x")])
        catalog_fields = {"member_of", "derives_from", "applies_to", "significant", "decided_by"}
        repair = {k: v for k, v in _req(_REPAIR_ID).items() if k not in catalog_fields}
        repair |= {"specialization": "repair", "held_on": "RP-0001-x", "problem_report": 1183}
        repair |= {"aligns_to": None, "supersedes": None}
        self.records = {"outcomes": [_outcome("SES1.1")], "reqs": [_req("REQ-0001-stamp"), repair]}
        self.write("reqs", self.records["reqs"])
        self.assertEqual(self.audit(), [])

    def by_hand(self, name: str, **fields: object) -> None:
        """Change a stored record and book nothing, as an editor on the file would."""
        for kind, records in self.records.items():
            changed = [r | fields if r["id"] == name else r for r in records]
            self.records[kind] = changed
            self.write_raw(kind, json.dumps({"_doc": "Fixture catalog.", kind: changed}))

    def edit(self, name: str, field: str, after: object, **stamp: str) -> None:
        """Book an edit's row and write what it changed, as `gz catalog edit` does."""
        self.book_row(
            "catalog_edited", name, subject=name, field=field, before=None, after=after,
            editor="agent", approver="g0", **stamp,
        )  # fmt: skip
        self.by_hand(name, **{field: after})

    def only_finding(self) -> ValidationError:
        """Audit the tree and return its one finding; any other count fails, never errors."""
        found = self.audit()
        self.assertEqual(len(found), 1, [error.message for error in found])
        return found[0]


class TestBookedForm(_BookedTree):
    """REQ-0024: every stored record is read against its last booked form."""

    def advisories(self, *, clean: bool = True) -> list[str]:
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            found = self.audit()
            if clean:
                self.assertEqual(found, [])
        return [line for line in advisory_lines(stderr.getvalue()) if "catalog-start" in line]

    @covers(_ON_RECORD)
    def test_a_hand_edit_fails_naming_the_record_and_each_field(self) -> None:
        """Criterion 11, a hand-raised counter and a repair REQ among them."""
        for name, changed in (
            ("OUT-0011-ses1-1", {"owner": "by hand"}),
            ("OUT-0011-ses1-1", {"statement": "By hand.", "modules": ["docs/"]}),
            ("REQ-0001-stamp", {"revision": 2}),
            ("REQ-0001-stamp", {"derives_from": []}),
            (_REPAIR_ID, {"statement": "By hand."}),
            (_REPAIR_ID, {"revision": 2}),
        ):
            with self.subTest(record=name, fields=sorted(changed)):
                held = {kind: list(records) for kind, records in self.records.items()}
                self.by_hand(name, **changed)
                finding = self.only_finding()
                self.assertTrue(finding.message.startswith(f"{name} differs"), finding.message)
                self.assertIn(f"in {', '.join(sorted(changed))}.", finding.message)
                self.assertEqual(finding.field, "outcomes" if "OUT-" in name else "reqs")
                self.records = held
                self.by_hand(name)

    @covers(_ON_RECORD)
    def test_a_stored_record_with_no_start_on_the_ledger_fails(self) -> None:
        """The statement: *every* stored record, one written by hand or before starts included."""
        path = self.root / ".gzkit" / "ledger.jsonl"
        lines = path.read_text(encoding="utf-8").splitlines()
        routes = {
            "OUT-0011-ses1-1": "gz catalog admit",
            "REQ-0001-stamp": "gz catalog req",
            _REPAIR_ID: "gz wp req record-start",
        }
        for name, route in routes.items():
            with self.subTest(record=name):
                kept = [line for line in lines if json.loads(line)["id"] != name]
                path.write_text("".join(f"{line}\n" for line in kept), encoding="utf-8")
                finding = self.only_finding()
                self.assertTrue(finding.message.startswith(f"{name} has no start"))
                self.assertIn(route, finding.message)

    @covers(_ON_RECORD)
    def test_an_edit_on_the_record_passes_and_the_next_hand_edit_fails(self) -> None:
        """The statement: the form is the start *as changed since* by the recorded acts."""
        self.edit("OUT-0011-ses1-1", "owner", "the crew")
        self.edit("REQ-0001-stamp", "derives_from", [])
        self.edit(_REPAIR_ID, "statement", "Clearer.")
        # a clarification that did not raise the counter is not the form the ledger holds
        finding = self.only_finding()
        self.assertIn(f"{_REPAIR_ID} differs from its last booked form in revision.",
                      finding.message)  # fmt: skip
        self.by_hand(_REPAIR_ID, revision=2)
        self.assertEqual(self.audit(), [])
        self.by_hand("OUT-0011-ses1-1", owner="g0")
        finding = self.only_finding()
        self.assertIn("OUT-0011-ses1-1 differs from its last booked form in owner.",
                      finding.message)  # fmt: skip

    @covers(_ON_RECORD)
    def test_a_field_an_approval_or_a_withdrawal_wrote_is_no_finding(self) -> None:
        """Criterion 12, and its converse: the same value with no act behind it fails."""
        name, path = "OUT-0011-ses1-1", "docs/design/outcomes/OUT-0011-ses1-1.md"
        (self.root / path).parent.mkdir(parents=True)
        (self.root / path).write_text("# SES1.1\n", encoding="utf-8")
        for field, value in (("specification", path), ("retired", True)):
            with self.subTest(field=field, act="none"):
                self.by_hand(name, **{field: value})
                finding = self.only_finding()
                self.assertIn(f"in {field}.", finding.message)
                self.by_hand(name, **{field: _outcome("SES1.1")[field]})
        self.book_row(
            "outcome_specification_approved", name, outcome=name, specification=path,
            commit="0" * 7, reqs=["REQ-0001-stamp@1"], attestor="g0", operator_text="Yes.",
        )  # fmt: skip
        self.by_hand(name, specification=path)
        self.assertEqual(self.audit(), [])
        # The withdrawal's row stands for its verb, which REQ-0027 builds.
        self.book_row(
            "outcome_transitioned", name, outcome=name, from_state="specified",
            to_state="withdrawn", evidence="e",
        )  # fmt: skip
        self.by_hand(name, retired=True)
        self.assertEqual(self.audit(), [])

    def mark_unverified(self) -> None:
        path = self.root / ".gzkit" / "ledger.jsonl"
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        for row in rows:
            if row["event"] == "repair_req_started":
                row |= {"commit": "0" * 40, "unverified": True}
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")

    @covers(_ON_RECORD)
    def test_an_unverified_start_is_named_on_every_run_and_fails_none(self) -> None:
        """Criterion 15."""
        self.assertEqual(self.advisories(), [])
        self.mark_unverified()
        for _run in range(2):
            (line,) = self.advisories()
            self.assertIn(_REPAIR_ID, line)
        self.book_row(
            "repair_req_start_accepted", _REPAIR_ID, req=_REPAIR_ID, attestor="g0",
            operator_text="Yes.",
        )  # fmt: skip
        self.assertEqual(self.advisories(), [])

    @covers("REQ-0030-malformed-catalog-still-advises")
    def test_an_unverified_start_is_named_though_a_catalog_file_is_malformed(self) -> None:
        """REQ-0030: a file that breaks its schema, and one that is not JSON."""
        self.mark_unverified()
        for broken in (json.dumps({"_doc": "d", "families": [{"code": "SES"}]}), "{nope"):
            with self.subTest(broken=broken):
                self.write_raw("families", broken)
                (line,) = self.advisories(clean=False)
                self.assertIn(_REPAIR_ID, line)
                self.assertIn("families", self.fields())

    @covers("REQ-0030-malformed-catalog-still-advises")
    @covers("REQ-0031-hand-value-names-record")
    def test_a_file_that_fails_its_schema_is_never_read_by_its_model(self) -> None:
        """A package kind of `[]` crashes a model that is asked to read it."""
        self.mark_unverified()
        path = self.root / "data" / "catalog" / "work_packages.json"
        packages = json.loads(path.read_text(encoding="utf-8"))
        packages["work_packages"][0]["kind"] = []
        self.write_raw("work_packages", json.dumps(packages))
        self.by_hand("REQ-0001-stamp", member_of="OUT-0011-ses1-1\n")
        (line,) = self.advisories(clean=False)
        self.assertIn(_REPAIR_ID, line)
        found = audit_catalog(self.root)
        self.assertEqual({f.field for f in found}, {"reqs", "work_packages"})
        self.assertTrue(any("refuses, in REQ-0001-stamp" in f.message for f in found))

    @covers("REQ-0031-hand-value-names-record")
    def test_a_value_the_schema_passes_and_the_model_refuses_names_the_record(self) -> None:
        """REQ-0031 criterion 1: the schema's `$` admits a last newline and the model does not."""
        self.by_hand("REQ-0001-stamp", member_of="OUT-0011-ses1-1\n")
        self.assertEqual(schema_findings(self.root), [])
        messages = [finding.message for finding in audit_catalog(self.root)]
        self.assertTrue(
            any("REQ-0001-stamp differs from its last booked form in member_of." in m
                for m in messages)
        )  # fmt: skip
        self.assertTrue(any("refuses, in REQ-0001-stamp" in m for m in messages))

    @covers("REQ-0031-hand-value-names-record")
    def test_a_refused_value_with_no_booked_form_or_in_another_file_names_the_file(self) -> None:
        """REQ-0031 criterion 2."""
        # given a requirement never booked, then a package whose id is not its kind's
        unbooked = _req("REQ-0077-unbooked", member_of="OUT-0011-ses1-1\n")
        path = self.root / "data" / "catalog" / "reqs.json"
        held = path.read_text(encoding="utf-8")
        payload = json.loads(held)
        payload["reqs"].append(unbooked)
        path.write_text(json.dumps(payload), encoding="utf-8")
        (finding,) = audit_catalog(self.root)
        self.assertEqual(finding.artifact, "data/catalog/reqs.json")
        self.assertIn("in REQ-0077-unbooked (", finding.message)
        self.assertIn("member_of", finding.message)
        path.write_text(held, encoding="utf-8")
        packages = json.loads(
            (self.root / "data" / "catalog" / "work_packages.json").read_text(encoding="utf-8")
        )
        packages["work_packages"][0] |= {"id": "WP-0042-import", "kind": "repair"}
        self.write_raw("work_packages", json.dumps(packages))
        self.assertEqual(schema_findings(self.root), [])
        (finding,) = audit_catalog(self.root)
        self.assertEqual(finding.artifact, "data/catalog/work_packages.json")
        self.assertIn("WP-0042-import", finding.message)
        # and both files are named when both hold one
        path.write_text(json.dumps(payload), encoding="utf-8")
        self.assertEqual(
            {finding.artifact for finding in audit_catalog(self.root)},
            {"data/catalog/reqs.json", "data/catalog/work_packages.json"},
        )
        # and a third file that is not JSON, or breaks its schema, hides neither
        for broken in ("{nope", json.dumps({"_doc": "d", "families": [{"code": "SES"}]})):
            with self.subTest(broken=broken):
                self.write_raw("families", broken)
                named = {finding.artifact for finding in audit_catalog(self.root)}
                self.assertEqual(
                    named,
                    {f"data/catalog/{f}.json" for f in ("families", "reqs", "work_packages")},
                )

    @covers(_ON_RECORD)
    def test_a_hand_edit_to_an_unverified_record_fails_accepted_or_not(self) -> None:
        """Criterion 15; an acceptance changes no content, so it clears no hand edit."""
        self.mark_unverified()
        self.by_hand(_REPAIR_ID, statement="By hand.")
        finding = self.only_finding()
        self.assertIn(f"{_REPAIR_ID} differs", finding.message)
        self.book_row(
            "repair_req_start_accepted", _REPAIR_ID, req=_REPAIR_ID, attestor="g0",
            operator_text="Yes.",
        )  # fmt: skip
        finding = self.only_finding()
        self.assertIn(f"{_REPAIR_ID} differs", finding.message)

    @covers(_ON_RECORD)
    def test_every_catalog_writer_stays_usable_beside_an_unverified_start(self) -> None:
        """Criterion 15: a writer refuses what the check finds, and the check finds nothing."""
        self.mark_unverified()
        catalog = load_catalog(self.root)
        self.assertIsNone(_raised(lambda: check_staged(self.root, catalog, catalog)))
        # and the same writer is refused on the hand edit the mark does not excuse
        self.by_hand(_REPAIR_ID, statement="By hand.")
        held = load_catalog(self.root)
        raised = _raised(lambda: check_staged(self.root, held, held))
        self.assertIsInstance(raised, PolicyBreachError)

    @covers(_ON_RECORD)
    def test_every_stored_repair_req_needs_its_own_start_and_is_read_against_it(self) -> None:
        """Criterion 14: however many, each is held to its own start, none to the store's value."""
        base = self.records["reqs"][1]
        many = [base | {"id": f"REQ-{n:04d}-import"} for n in range(2, 7)]
        self.records["reqs"] = [self.records["reqs"][0], *many]
        self.write_raw("reqs", json.dumps({"_doc": "F.", "reqs": self.records["reqs"]}))
        unstarted = [e.message.split()[0] for e in self.audit()]
        self.assertEqual(unstarted, [str(req["id"]) for req in many[1:]])
        for req in many[1:]:
            self.book_row(
                "repair_req_started", str(req["id"]), req=req["id"], record=req, commit="1" * 40
            )
        self.assertEqual(self.audit(), [])
        self.by_hand("REQ-0006-import", statement="By hand.")
        self.assertEqual([e.message.split()[0] for e in self.audit()], ["REQ-0006-import"])

    @covers(_ON_RECORD)
    def test_the_control_catches_its_fixture(self) -> None:
        claims = {r.claim_id: r for r in production_enforcement_registry()}
        result = _run_single_claim(claims["requirements-catalog-booked-form"])
        self.assertEqual(result.outcome, "PASS", result.message)


_LOCK = "REQ-0025-catalog-lock-on-binding"
_BOUND, _FREE, _ELSEWHERE = "REQ-0001-stamp", "REQ-0003-free", "REQ-0004-elsewhere"
_HOME, _AWAY = "OUT-0011-ses1-1", "OUT-0012-ses1-2"
_ORDER, _OWN = "WO-0001-build", "WP-0002-build"


class _LockTree(_BookedTree):
    """Records, orders and packages the lock is replayed over.

    The rows stand for the verbs that book them; the reopening's and the withdrawal's are the
    form REQ-0026 and REQ-0027 build.
    """

    @override
    def setUp(self) -> None:
        """Hold two outcomes, an unbound REQ beside each bound one, and the orders that bind."""
        super().setUp()
        self.write("work_packages", [_wp("RP-0001-x"), _wp(_OWN, "work")])
        order = {"aliases": [], "purpose": "P.", "procedure": "NA"}
        orders = {_ORDER: _OWN, "WO-0003-later": _OWN, "RO-0002-stamp": "RP-0001-x"}
        self.write("orders", [order | {"id": o, "work_package": p} for o, p in orders.items()])
        self.records["outcomes"].append(_outcome("SES1.2"))
        self.records["reqs"] += [_req(_FREE), _req(_ELSEWHERE, _AWAY)]
        for kind, records in self.records.items():
            self.write(kind, records)
        self.assertEqual(self.audit(), [])
        self.seated = (self.root / ".gzkit" / "ledger.jsonl").read_bytes()
        self.seated_records = {kind: list(records) for kind, records in self.records.items()}

    def order(self, state: str, *reqs: str, name: str = _ORDER, **fields: object) -> None:
        """Book an order's move: a freeze on *reqs*, or a close that names them landed."""
        field = {"frozen": "baseline", "closed": "landed_reqs"}[state]
        package = "RP-0001-x" if name.startswith("RO-") else _OWN
        named = [{"req": req, "revision": 1} for req in reqs]
        moved = {"order": name, "work_package": package, "to_state": state, "evidence": "e"}
        self.book_row("order_transitioned", name, **(moved | {field: named} | fields))

    def package(self, state: str, *reqs: str, name: str = _OWN) -> None:
        named = [{"req": req, "revision": 1} for req in reqs]
        self.book_row(
            "work_package_transitioned", name, work_package=name, to_state=state, evidence="e",
            baseline=named,
        )  # fmt: skip

    def reopen(self, *reqs: str, outcome: str = _HOME) -> None:
        self.book_row(
            "outcome_transitioned", outcome, outcome=outcome, from_state="specified",
            to_state="designing", evidence="e", reopened=list(reqs), attestor="g0",
            operator_text="Reopen it.",
        )  # fmt: skip

    def withdraw(self, outcome: str) -> None:
        self.book_row(
            "outcome_transitioned", outcome, outcome=outcome, from_state="queued",
            to_state="withdrawn", evidence="e", attestor="g0", operator_text="Withdraw it.",
        )  # fmt: skip
        self.by_hand(outcome, retired=True)

    def void_last(self, event: str) -> None:
        self.correct_last(event, "void")

    def correct_last(self, event: str, disposition: str) -> None:
        """Correct the newest row of *event*, as `gz ledger correct` does."""
        text = (self.root / ".gzkit" / "ledger.jsonl").read_text(encoding="utf-8")
        row = [r for r in map(json.loads, text.splitlines()) if r["event"] == event][-1]
        self.book_row(
            "ledger_event_corrected", row["id"], ts="2099-01-01T00:00:00+00:00",
            subject_event=event, subject_id=row["id"], subject_ts=row["ts"],
            disposition=disposition, cause="agent-error", attestor="g0", reason="booked in error",
        )  # fmt: skip

    def assert_locked(self, name: str, field: str, *locks: str) -> None:
        """Assert one finding, on that edit, naming what locked the record."""
        finding = self.only_finding()
        self.assertTrue(
            finding.message.startswith(f"The edit of {name}'s {field} booked at 2026-12-18T"),
            finding.message,
        )
        self.assertEqual(finding.field, "outcomes" if name.startswith("OUT-") else "reqs")
        for lock in locks:
            self.assertIn(lock, finding.message)

    def restart(self) -> None:
        """Put the tree back as it was set up, for a test's next case."""
        (self.root / ".gzkit" / "ledger.jsonl").write_bytes(self.seated)
        self.records = {kind: list(records) for kind, records in self.seated_records.items()}
        for name in (_HOME, _BOUND):
            self.by_hand(name)

    def unstarted(self, name: str) -> list[str]:
        """Drop the start of *name* from the ledger, as one no verb recorded.

        Returns:
            The findings that name a booked edit.

        """
        path = self.root / ".gzkit" / "ledger.jsonl"
        lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        kept = [r for r in lines if (json.loads(r).get("record") or {}).get("id") != name]
        path.write_text("".join(kept), encoding="utf-8")
        return [error.message for error in self.audit() if "The edit of" in error.message]

    def move(self, kind: str, state: str) -> None:
        """Book the frozen order's or package's own move into a state past its freeze."""
        named = {"work_package": _OWN} | ({"order": _ORDER} if kind == "order" else {})
        event = {"order": "order_transitioned", "package": "work_package_transitioned"}[kind]
        holder = named.get("order", _OWN)
        self.book_row(event, holder, **named, to_state=state, evidence="e")


class TestLockReplay(_LockTree):
    """REQ-0025: each booked edit is judged against the ledger as it stood at its own row."""

    @covers(_LOCK)
    def test_an_edit_of_a_bound_requirement_no_reopening_names_fails(self) -> None:
        """Criterion 6, its first case, by either freeze."""
        cases = (
            ("order", lambda: self.order("frozen", _BOUND)),
            ("package", lambda: self.package("frozen", _BOUND)),
            ("closed", lambda: (self.order("frozen", _BOUND), self.order("closed"))),
            ("reopened before", lambda: (self.reopen(_BOUND), self.order("frozen", _BOUND),
                                         self.order("closed"))),
            ("another named", lambda: (self.order("frozen", _BOUND, _FREE), self.order("closed"),
                                       self.reopen(_FREE))),
            ("a plain move", lambda: (self.order("frozen", _BOUND), self.order("closed"),
                                      self.reopen())),
            ("bound again", lambda: (self.order("frozen", _BOUND), self.order("closed"),
                                     self.reopen(_BOUND),
                                     self.order("frozen", _BOUND, name="WO-0003-later"),
                                     self.order("closed", name="WO-0003-later"))),
        )  # fmt: skip
        for name, rows in cases:
            with self.subTest(case=name):
                self.restart()
                rows()
                self.edit(_BOUND, "applies_to", ["linux"])
                holder = {"package": _OWN, "bound again": "WO-0003-later"}.get(name, _ORDER)
                self.assert_locked(_BOUND, "applies_to", holder, "gz catalog reopen")

    @covers(_LOCK)
    def test_an_edit_of_a_bound_repair_requirement_fails(self) -> None:
        """Criterion 6: by a freeze or a landed close, and no reopening ever opens one."""
        stamp = "RO-0002-stamp"
        cases = (
            ("frozen", lambda: self.order("frozen", _REPAIR_ID, name=stamp)),
            ("landed", lambda: self.order("closed", _REPAIR_ID, name=stamp, decision="proceed")),
            ("reopened", lambda: (self.order("frozen", _REPAIR_ID, name=stamp),
                                  self.order("closed", name=stamp), self.reopen(_REPAIR_ID))),
        )  # fmt: skip
        for name, rows in cases:
            with self.subTest(case=name):
                self.restart()
                rows()
                self.edit(_REPAIR_ID, "aligns_to", _BOUND)
                self.assert_locked(_REPAIR_ID, "aligns_to", stamp, f"--supersedes {_REPAIR_ID}")

    @covers(_LOCK)
    def test_an_edit_of_a_bound_repair_requirement_with_no_start_names_its_successor(self) -> None:
        """Criteria 2 and 6: the store says what kind it is when the ledger holds no start."""
        self.order("frozen", _REPAIR_ID, name="RO-0002-stamp")
        self.edit(_REPAIR_ID, "aligns_to", _BOUND)
        (locked,) = self.unstarted(_REPAIR_ID)
        self.assertIn(f"--supersedes {_REPAIR_ID}", locked)
        self.assertNotIn("gz catalog reopen", locked)

    @covers(_LOCK)
    def test_an_edit_of_a_bound_catalog_requirement_with_no_start_names_the_reopening(
        self,
    ) -> None:
        """Criteria 1 and 6: having no start makes it no repair requirement."""
        self.order("frozen", _BOUND)
        self.edit(_BOUND, "applies_to", ["linux"])
        (locked,) = self.unstarted(_BOUND)
        self.assertIn(f"`gz catalog reopen {_HOME}`, naming {_BOUND}.", locked)
        self.assertNotIn("--supersedes", locked)

    @covers(_LOCK)
    def test_an_edit_of_an_outcomes_judged_fields_with_a_member_bound_fails(self) -> None:
        """Criterion 6: no later reopening of that outcome, another's among them."""
        cases = tuple(
            (f"{field} {when}", lambda f=field, v=value, r=reopened: (
                self.order("frozen", _BOUND), self.order("closed"),
                *([self.reopen(_ELSEWHERE, outcome=_AWAY)] if r else []), self.edit(_HOME, f, v)))
            for field, value in (("statement", "Other."), ("modules", ["docs/"]),
                                 ("user_facing", True))
            for when, reopened in (("bound", False), ("another reopened", True))
        )  # fmt: skip
        for name, rows in cases:
            with self.subTest(case=name):
                self.restart()
                rows()
                field = name.partition(" ")[0]
                if field == "user_facing":
                    locked = [e.message for e in self.audit() if "The edit of" in e.message]
                    self.assertEqual(len(locked), 1, locked)
                    self.assertIn(f"{_HOME}'s user_facing", locked[0])
                    continue
                self.assert_locked(_HOME, field, _ORDER, _BOUND, f"gz catalog reopen {_HOME}")

    @covers(_LOCK)
    def test_a_move_into_designing_that_names_no_requirement_is_no_reopening(self) -> None:
        """Criterion 6: an outcome back from `blocked` is not reopened."""
        self.order("frozen", _BOUND)
        self.order("closed")
        self.reopen()
        self.edit(_HOME, "statement", "Other.")
        self.assert_locked(_HOME, "statement", _ORDER, f"gz catalog reopen {_HOME}")

    @covers(_LOCK)
    def test_an_edit_after_a_reopening_fails_while_live_work_holds_the_requirement(self) -> None:
        """Criterion 6: an order, one a stopping exit stopped, or a package not yet closed."""
        stopped = {"order": _ORDER, "work_package": _OWN, "exit_taken": "terminate"}
        cases = (
            ("order", lambda: self.order("frozen", _BOUND)),
            ("stopped", lambda: (self.order("frozen", _BOUND),
                                 self.book_row("work_package_unblocked", _OWN, **stopped))),
            ("package", lambda: self.package("frozen", _BOUND)),
        )  # fmt: skip
        for name, rows in cases:
            with self.subTest(case=name):
                self.restart()
                rows()
                self.reopen(_BOUND)
                self.edit(_BOUND, "applies_to", ["linux"])
                holder = _OWN if name == "package" else _ORDER
                self.assert_locked(_BOUND, "applies_to", holder, "not yet closed")

    @covers(_LOCK)
    def test_an_outcomes_edit_after_its_reopening_fails_while_live_work_holds_any_member(
        self,
    ) -> None:
        """Criterion 6: the member held is one the reopening did not name."""
        self.order("frozen", _BOUND)
        self.order("closed")
        self.order("frozen", _FREE, name="WO-0003-later")
        self.reopen(_BOUND)
        self.edit(_HOME, "statement", "Other.")
        self.assert_locked(_HOME, "statement", "WO-0003-later", _FREE, "not yet closed")

    @covers(_LOCK)
    def test_an_order_or_package_past_its_freeze_is_not_yet_closed(self) -> None:
        """Criterion 6: after a reopening, one `commenced` or `accepted` holds what it froze."""
        for kind, holder in (("order", _ORDER), ("package", _OWN)):
            for states in (("commenced",), ("commenced", "accepted")):
                with self.subTest(kind=kind, state=states[-1]):
                    self.restart()
                    {"order": self.order, "package": self.package}[kind]("frozen", _BOUND)
                    for state in states:
                        self.move(kind, state)
                    self.reopen(_BOUND)
                    self.edit(_BOUND, "applies_to", ["linux"])
                    self.assert_locked(_BOUND, "applies_to", holder, "not yet closed")

    @covers(_LOCK)
    def test_an_outcomes_edit_after_its_reopening_fails_while_a_live_package_holds_a_member(
        self,
    ) -> None:
        """Criterion 6: a package's own freeze holds the outcome's three fields as an order's."""
        fields = {"statement": "Other.", "modules": ["docs/"], "user_facing": True}
        for field, after in fields.items():
            with self.subTest(field=field):
                self.restart()
                self.package("frozen", _FREE)
                self.reopen(_BOUND)
                self.edit(_HOME, field, after)
                locked = [e.message for e in self.audit() if "The edit of" in e.message]
                self.assertEqual(len(locked), 1, locked)
                for named in (f"{_HOME}'s {field}", _OWN, _FREE, "not yet closed"):
                    self.assertIn(named, locked[0])

    @covers(_LOCK)
    def test_a_requirement_moved_into_an_outcome_is_locked_by_its_later_withdrawal(self) -> None:
        """Criterion 6: the outcome it is in when the edit is booked, not the one it entered."""
        self.edit(_FREE, "member_of", _AWAY)
        self.withdraw(_AWAY)
        self.assertEqual(self.audit(), [])
        self.edit(_FREE, "applies_to", ["linux"])
        self.assert_locked(_FREE, "applies_to", f"{_AWAY} is withdrawn")

    @covers(_LOCK)
    def test_a_later_reopening_row_lifts_no_withdrawal(self) -> None:
        """Criterion 6 and the statement: a withdrawal locks for good."""
        for record, field, after in (
            (_AWAY, "owner", "the crew"),
            (_ELSEWHERE, "applies_to", ["linux"]),
        ):
            with self.subTest(record=record):
                self.restart()
                self.withdraw(_AWAY)
                self.reopen(_ELSEWHERE, outcome=_AWAY)
                self.edit(record, field, after)
                self.assert_locked(record, field, f"{_AWAY} is withdrawn")

    @covers(_LOCK)
    def test_an_edit_of_a_withdrawn_outcome_or_what_is_in_it_fails(self) -> None:
        """Criterion 6: any field of either, bound or not, and a requirement moved into it."""
        cases = (
            ("outcome", _AWAY, "owner", "the crew"),
            ("requirement", _ELSEWHERE, "applies_to", ["linux"]),
            ("moved in", _FREE, "member_of", _AWAY),
        )
        for name, record, field, after in cases:
            with self.subTest(case=name):
                self.restart()
                self.withdraw(_AWAY)
                self.edit(record, field, after)
                self.assert_locked(record, field, f"{_AWAY} is withdrawn")

    @covers(_LOCK)
    def test_a_bound_requirement_moved_into_a_withdrawn_outcome_names_what_binds_it(self) -> None:
        """Criterion 6: what locked the record is its binding, by either freeze."""
        for kind, holder in (("order", _ORDER), ("package", _OWN)):
            with self.subTest(kind=kind):
                self.restart()
                {"order": self.order, "package": self.package}[kind]("frozen", _BOUND)
                self.withdraw(_AWAY)
                self.edit(_BOUND, "member_of", _AWAY)
                binds = f"{kind} {holder}'s freeze binds {_BOUND}"
                self.assert_locked(_BOUND, "member_of", binds, f"gz catalog reopen {_HOME}")

    @covers(_LOCK)
    def test_a_freed_requirement_moved_into_a_withdrawn_outcome_names_the_withdrawal(self) -> None:
        """Criterion 6: a reopening frees it of its binding, and of no withdrawal."""
        self.order("frozen", _BOUND)
        self.order("closed")
        self.reopen(_BOUND)
        self.withdraw(_AWAY)
        self.edit(_BOUND, "member_of", _AWAY)
        self.assert_locked(_BOUND, "member_of", f"{_AWAY} is withdrawn")

    @covers(_LOCK)
    def test_a_reopened_requirement_moved_away_locks_the_outcome_it_joins(self) -> None:
        """Carried from the third review: until that outcome is reopened too."""
        self.order("frozen", _BOUND)
        self.order("closed")
        self.reopen(_BOUND)
        self.edit(_BOUND, "member_of", _AWAY)
        self.edit(_HOME, "statement", "Other.")
        self.assertEqual(self.audit(), [])
        path = self.root / ".gzkit" / "ledger.jsonl"
        ledger = path.read_bytes()
        self.edit(_AWAY, "statement", "Other.")
        self.assert_locked(_AWAY, "statement", _ORDER, _BOUND, f"gz catalog reopen {_AWAY}")
        path.write_bytes(ledger)
        self.reopen(_BOUND, outcome=_AWAY)
        self.edit(_AWAY, "statement", "Other.")
        self.assertEqual(self.audit(), [])

    @covers(_LOCK)
    def test_an_edit_the_lock_allowed_is_no_finding_whatever_binds_it_later(self) -> None:
        """Criterion 7."""
        fields = {"owner": "the crew", "depends_on": [_AWAY], "governed_by": [], "feature": None}
        opened = lambda: (self.order("frozen", _BOUND), self.order("closed"),  # noqa: E731
                          self.reopen(_BOUND))  # fmt: skip
        cases = (
            ("criterion 4", lambda: (self.order("frozen", _BOUND),
                                     *(self.edit(_HOME, f, v) for f, v in fields.items()))),
            ("criterion 9", lambda: self.edit(_BOUND, "applies_to", ["linux"])),
            ("beside a bound one", lambda: (self.order("frozen", _FREE),
                                            self.edit(_BOUND, "applies_to", ["linux"]))),
            ("the outcome before", lambda: (self.edit(_HOME, "statement", "Other."),
                                            self.edit(_HOME, "modules", ["docs/"]))),
            ("reopened", lambda: (opened(), self.edit(_BOUND, "applies_to", ["linux"]))),
            ("package reopened", lambda: (self.package("frozen", _BOUND), self.package("closed"),
                                          self.reopen(f"{_BOUND}@1"),
                                          self.edit(_BOUND, "applies_to", ["linux"]))),
            ("package closed by its short name", lambda: (
                self.package("frozen", _BOUND), self.package("closed", name="WP-0002"),
                self.reopen(_BOUND), self.edit(_BOUND, "applies_to", ["linux"]))),
            ("the outcome reopened", lambda: (opened(), self.edit(_HOME, "statement", "Other."),
                                              self.edit(_HOME, "modules", ["docs/"]))),
        )  # fmt: skip
        for name, rows in cases:
            with self.subTest(case=name):
                self.restart()
                rows()
                self.assertEqual(self.audit(), [])
                # when the record is bound afterwards, on a row whose clock reads earlier
                self.order("frozen", _BOUND, name="WO-0003-later", ts="2020-01-01T00:00:00+00:00")
                # then the edit still stands
                self.assertEqual(self.audit(), [])

    @covers(_LOCK)
    def test_an_edit_is_judged_by_what_stood_at_its_row_not_by_a_later_correction(self) -> None:
        """Criteria 6 and 7: a correction booked after the edit changes neither answer."""
        reopened = lambda: (self.order("frozen", _BOUND), self.order("closed"),  # noqa: E731
                            self.reopen(_BOUND), self.edit(_BOUND, "applies_to", ["linux"]),
                            self.void_last("outcome_transitioned"))  # fmt: skip
        frozen = lambda: (self.order("frozen", _BOUND),  # noqa: E731
                          self.edit(_BOUND, "applies_to", ["linux"]),
                          self.void_last("order_transitioned"))  # fmt: skip
        freed = lambda: (self.order("frozen", _BOUND),  # noqa: E731
                         self.void_last("order_transitioned"),
                         self.edit(_BOUND, "applies_to", ["linux"]))  # fmt: skip
        cases = (("reopening voided", reopened), ("freeze voided before", freed))
        for name, rows in cases:
            with self.subTest(case=name):
                self.restart()
                rows()
                self.assertEqual(self.audit(), [])
        with self.subTest(case="freeze voided after"):
            self.restart()
            frozen()
            self.assert_locked(_BOUND, "applies_to", _ORDER)

    @covers(_LOCK)
    def test_the_finding_is_cleared_by_the_correction_it_names(self) -> None:
        """Criterion 6: the recovery is runnable, and it leaves the record as it was bound."""
        self.order("frozen", _BOUND)
        self.edit(_BOUND, "applies_to", ["linux"])
        self.assert_locked(
            _BOUND, "applies_to",
            f"gz ledger correct --subject-event catalog_edited --subject-id {_BOUND}",
        )  # fmt: skip
        self.void_last("catalog_edited")
        self.by_hand(_BOUND, applies_to=[])
        self.assertEqual(self.audit(), [])

    @covers(_LOCK)
    def test_the_control_catches_its_fixture(self) -> None:
        claims = {r.claim_id: r for r in production_enforcement_registry()}
        self.assertIn("requirements-catalog-lock", claims)
        result = _run_single_claim(claims["requirements-catalog-lock"])
        self.assertEqual(result.outcome, "PASS", result.message)


class TestLockCorrections(_LockTree):
    """REQ-0025, as ruled 2026-12-27: only a void unlocks, and a discharged act did happen."""

    @covers(_LOCK)
    def test_a_discharged_freeze_still_binds(self) -> None:
        """Criterion 6, under the ruling of 2026-12-27: a discharged one did happen."""
        self.order("frozen", _BOUND)
        self.correct_last("order_transitioned", "discharged")
        self.edit(_BOUND, "applies_to", ["linux"])
        self.assert_locked(_BOUND, "applies_to", _ORDER)

    @covers(_LOCK)
    def test_a_voided_freeze_binds_nothing(self) -> None:
        """Criterion 7, under the ruling of 2026-12-27: a voided one never happened."""
        self.order("frozen", _BOUND)
        self.void_last("order_transitioned")
        self.edit(_BOUND, "applies_to", ["linux"])
        self.assertEqual(self.audit(), [])

    @covers(_LOCK)
    def test_a_discharged_landed_close_still_binds(self) -> None:
        """Criterion 6, under the ruling of 2026-12-27: a discharged one did happen."""
        stamp = "RO-0002-stamp"
        self.order("closed", _REPAIR_ID, name=stamp, decision="proceed")
        self.correct_last("order_transitioned", "discharged")
        self.edit(_REPAIR_ID, "aligns_to", _BOUND)
        self.assert_locked(_REPAIR_ID, "aligns_to", stamp)

    @covers(_LOCK)
    def test_a_voided_landed_close_binds_nothing(self) -> None:
        """Criterion 7, under the ruling of 2026-12-27: a voided one never happened."""
        stamp = "RO-0002-stamp"
        self.order("closed", _REPAIR_ID, name=stamp, decision="proceed")
        self.void_last("order_transitioned")
        self.edit(_REPAIR_ID, "aligns_to", _BOUND)
        self.assertEqual(self.audit(), [])

    @covers(_LOCK)
    def test_a_discharged_withdrawal_still_locks(self) -> None:
        """Criterion 6, under the ruling of 2026-12-27: a discharged one did happen."""
        self.withdraw(_AWAY)
        self.correct_last("outcome_transitioned", "discharged")
        self.edit(_ELSEWHERE, "applies_to", ["linux"])
        self.assert_locked(_ELSEWHERE, "applies_to", f"{_AWAY} is withdrawn")

    @covers(_LOCK)
    def test_a_voided_withdrawal_locks_nothing(self) -> None:
        """Criterion 7, under the ruling of 2026-12-27: a voided one never happened."""
        self.withdraw(_AWAY)
        self.void_last("outcome_transitioned")
        self.by_hand(_AWAY, retired=False)
        self.edit(_ELSEWHERE, "applies_to", ["linux"])
        self.assertEqual(self.audit(), [])

    @covers(_LOCK)
    def test_a_discharged_reopening_still_unlocked(self) -> None:
        """Criterion 7: the reopening did happen."""
        self.order("frozen", _BOUND)
        self.order("closed")
        self.reopen(_BOUND)
        self.correct_last("outcome_transitioned", "discharged")
        self.edit(_BOUND, "applies_to", ["linux"])
        self.assertEqual(self.audit(), [])

    @covers(_LOCK)
    def test_a_discharged_close_still_closed_the_order(self) -> None:
        """Criterion 7: nothing live holds a requirement whose order did close."""
        self.order("frozen", _BOUND)
        self.order("closed", ts="2026-12-18T09:00:02+00:00")
        self.correct_last("order_transitioned", "discharged")
        self.reopen(_BOUND)
        self.edit(_BOUND, "applies_to", ["linux"])
        self.assertEqual(self.audit(), [])

    @covers(_LOCK)
    def test_a_discharged_start_still_says_which_outcome_a_requirement_is_in(self) -> None:
        """Criterion 6: the withdrawal of that outcome locks it."""
        self.correct_last("catalog_req_admitted", "discharged")
        self.withdraw(_AWAY)
        self.edit(_ELSEWHERE, "applies_to", ["linux"])
        self.assert_locked(_ELSEWHERE, "applies_to", f"{_AWAY} is withdrawn")

    @covers(_LOCK)
    def test_a_discharged_move_still_says_which_outcome_a_requirement_is_in(self) -> None:
        """Criterion 6: the withdrawal of the outcome it moved into locks it."""
        self.edit(_FREE, "member_of", _AWAY)
        self.correct_last("catalog_edited", "discharged")
        self.withdraw(_AWAY)
        self.edit(_FREE, "applies_to", ["linux"], ts="2026-12-18T09:00:02+00:00")
        self.assert_locked(_FREE, "applies_to", f"{_AWAY} is withdrawn")

    @covers(_LOCK)
    def test_a_discharged_edit_is_still_judged(self) -> None:
        """Criterion 6: it did change a locked record, and a voided one changed nothing."""
        self.order("frozen", _BOUND)
        self.edit(_BOUND, "applies_to", ["linux"])
        self.correct_last("catalog_edited", "discharged")
        self.assert_locked(_BOUND, "applies_to", _ORDER)


class TestLiveTree(unittest.TestCase):
    """The repository's own catalog: the legend seeded, every record in it admitted."""

    def test_the_repository_passes_its_own_scope(self):
        self.assertEqual(audit_catalog(_REPO), [])

    def test_the_legend_is_decision_8_3s_eleven_families_in_their_bands(self):
        families = load_catalog(_REPO).families
        self.assertEqual(len(families), 11)
        by_band: dict[str, set[str]] = {"product": set(), "common": set()}
        for family in families:
            by_band[family.band].add(family.code)
        self.assertEqual(by_band, _RULED_BANDS)

    def test_no_outcome_or_catalog_req_is_authored_before_admission(self):
        """Outcomes and catalog REQs enter only through admission,
        which the ledger books before the store is written. Repair REQs are authored on
        their packages from RP-0012 on (GHI #1441). The stores land empty in a fresh
        project (`tests/test_catalog_seed.py`)."""
        # given
        ledger = Ledger(_REPO / ".gzkit" / "ledger.jsonl")
        # when
        catalog = load_catalog(_REPO)
        # then
        outcomes = {outcome.id for outcome in catalog.outcomes}
        reqs = {req.id for req in catalog.reqs if isinstance(req, CatalogReq)}
        self.assertEqual(outcomes - set(intakes(ledger)), set())
        self.assertEqual(reqs - set(admitted_reqs(ledger)), set())

    def test_each_file_is_a_declared_config_registry(self):
        from gzkit.governance.trust_audits.config_registry import audit_config_registry

        declared = json.loads((_REPO / "data" / "config_registry.json").read_text("utf-8"))
        for kind in CATALOG_FILES:
            with self.subTest(kind=kind):
                self.assertIn(f"catalog/{kind}.json", declared["registries"])
        findings = [e for e in audit_config_registry(_REPO) if "catalog" in e.artifact]
        self.assertEqual(findings, [])


class TestDispatch(unittest.TestCase):
    """A scope reachable only behind a remembered flag, or exiting 1, is not a gate."""

    def _invoke(self, band: str):
        from gzkit.cli import main
        from tests.commands.common import CliRunner, _quick_init

        runner = CliRunner()
        with runner.isolated_filesystem():
            _quick_init()
            catalog = Path("data") / "catalog"
            catalog.mkdir(parents=True, exist_ok=True)
            for kind, entries in (
                ("families", [_family("SES", band)]),
                ("capabilities", []),
                ("outcomes", []),
                ("reqs", []),
                ("externals", []),
                ("work_packages", []),
                ("orders", []),
                ("return_to_service", []),
            ):
                text = json.dumps({"_doc": "Fixture catalog.", kind: entries})
                (catalog / f"{kind}.json").write_text(text, encoding="utf-8")
            return runner.invoke(main, ["validate", "--catalog"])

    def test_the_flag_reaches_the_scope_and_a_breach_is_a_policy_breach(self):
        result = self._invoke("other")
        self.assertEqual(result.exit_code, 3, result.output)
        self.assertIn("families", result.output)

    def test_the_flag_passes_a_valid_catalog(self):
        result = self._invoke("product")
        self.assertEqual(result.exit_code, 0, result.output)

    def test_the_audit_is_part_of_the_packages_declared_surface(self):
        from gzkit.governance import trust_audits

        self.assertIn("audit_catalog", trust_audits.__all__)
        self.assertIs(trust_audits.audit_catalog, audit_catalog)

    def test_gz_check_shells_the_scope_as_its_own_bound_step(self):
        from gzkit import quality
        from gzkit.commands.quality import _STEP_GUARD_META, _build_check_steps
        from gzkit.qc_binding import build_qc_registry

        runner = dict(_build_check_steps())["Requirements catalog"]
        with patch.object(quality, "run_command", return_value="ran") as shelled:
            self.assertEqual(runner(_REPO), "ran")
        self.assertEqual(shelled.call_args.args[0], "uv run gz validate --catalog")
        self.assertEqual(_STEP_GUARD_META["Requirements catalog"][0], "requirements-catalog")
        step = {s.name: s for s in build_qc_registry()}["Requirements catalog"]
        self.assertEqual((step.binding, step.subject), ("bound", "data/"))


class TestNegativeControl(unittest.TestCase):
    """The refuse control is registered and catches its fixture for its own reason."""

    def test_the_refuse_control_catches_its_fixture(self):
        from gzkit.enforcement import (
            EXEMPTS_NONE,
            _run_single_claim,
            production_enforcement_registry,
        )

        record = {r.claim_id: r for r in production_enforcement_registry()}["requirements-catalog"]
        result = _run_single_claim(record)
        self.assertEqual(result.outcome, "PASS", result.message)
        self.assertEqual(record.exempts, EXEMPTS_NONE)
        self.assertIsNotNone(record.population)

    def test_the_work_package_control_catches_its_fixture(self):
        claims = {r.claim_id: r for r in production_enforcement_registry()}
        result = _run_single_claim(claims["requirements-catalog-work-packages"])
        self.assertEqual(result.outcome, "PASS", result.message)

    def test_the_refuse_entrypoint_reports_no_catch_when_a_decoy_fires(self):
        """A finding against anything but the planted duplicate is a decoy firing."""
        from gzkit.governance.trust_audits import _qc_nc_entrypoints as ep

        with TemporaryDirectory() as tmp:
            catalog = Path(tmp) / "data" / "catalog"
            catalog.mkdir(parents=True)
            for kind, entries in (
                ("families", [_family("SES"), _family("SES")]),
                ("capabilities", []),
                ("outcomes", []),
                ("reqs", []),
                ("externals", []),
                ("work_packages", []),
                ("orders", []),
                ("return_to_service", []),
            ):
                text = json.dumps({"_doc": "Fixture catalog.", kind: entries})
                (catalog / f"{kind}.json").write_text(text, encoding="utf-8")
            caught = ep._ep_catalog(Path(tmp))
            (catalog / "reqs.json").write_text("{nope", encoding="utf-8")
            with_decoy_firing = ep._ep_catalog(Path(tmp))
        self.assertEqual([e.field for e in caught], ["families"])
        self.assertEqual(with_decoy_firing, [])


if __name__ == "__main__":
    unittest.main()
