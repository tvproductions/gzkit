"""An outcome's source and specification, each held to a record that exists.

RP-11 ruling 2 makes `source` required, one of five doors; the contract's § Rulings of
2026-12-17 shapes it `{door, record}` and puts the specification under
`docs/design/outcomes/`, checked to exist once set; § Rulings of 2026-12-18 gives each door
its record's form and has `gz validate --catalog` read each where it lives (operator: "A"):

* a feature package's `FP-nnnn-<slug>`, held by the feature package store, which RP-4 lands;
  until it does, no feature package can be named;
* an R&D disposition's run record, `docs/rnd/<run>.md#<decision>`, the anchor a heading of
  that file as the docs build spells it;
* a deferred finding's `DSC-nnnn-<slug>`, booked by `discrepancy_recorded`;
* the operator's word, the timestamp of an `insight_recorded` pointer whose source is the
  operator;
* an ADR, by `ADR-nnnn-<slug>` or a legacy `ADR-x.y.z-<slug>`, booked by `adr_created`.
"""

import re
import unicodedata
from datetime import datetime
from typing import TYPE_CHECKING

from gzkit.core.domain.identifiers import (
    ADR_ID_BODY,
    AdrRecordId,
    DscRecordId,
    FpRecordId,
    SequentialRecordId,
)
from gzkit.kernel import ValidationErrors

if TYPE_CHECKING:
    from pathlib import Path

    from gzkit.ledger import Ledger
    from gzkit.models.catalog import Catalog, Outcome

#: An R&D disposition's record: a run record under `docs/rnd/` and its decision's anchor.
_RND_RECORD = re.compile(r"docs/rnd/(?P<path>[^#\s]+\.md)#(?P<anchor>[a-z0-9_-]+)")

#: Each door's record form, in words, for a refusal to name.
_FORMS = {
    "feature_package": "a feature package id, `FP-nnnn-<slug>`",
    "rnd_disposition": "an R&D run record and its decision, `docs/rnd/<run>.md#<decision>`",
    "deferred_finding": "a discrepancy line's id, `DSC-nnnn-<slug>`",
    "operator": "the timestamp of the operator's `insight_recorded` pointer",
    "adr": "an ADR id, `ADR-nnnn-<slug>` or a legacy `ADR-x.y.z-<slug>`",
}

_WHY = (
    "An outcome names the door it entered by and the record behind it, in that door's form and "
    "held where that record lives (RP-11 ruling 2; the contract's § Rulings of 2026-12-17 and "
    "2026-12-18)."
)
_SPECIFICATION_WHY = (
    "An outcome's specification is a Markdown file under docs/design/outcomes/, checked to exist "
    "once set (the contract's § Rulings of 2026-12-17)."
)


def _parses(kind: type[SequentialRecordId], record: str) -> bool:
    return not isinstance(kind.parse(record), ValidationErrors)


def _is_timestamp(record: str) -> bool:
    try:
        return datetime.fromisoformat(record).tzinfo is not None
    except ValueError:
        return False


def _in_form(door: str, record: str) -> bool:
    match door:
        case "feature_package":
            return _parses(FpRecordId, record)
        case "rnd_disposition":
            return _RND_RECORD.fullmatch(record) is not None
        case "deferred_finding":
            return _parses(DscRecordId, record)
        case "operator":
            return _is_timestamp(record)
        case _:
            return _parses(AdrRecordId, record) or re.fullmatch(ADR_ID_BODY, record) is not None


def heading_anchor(heading: str) -> str:
    """Spell a heading's anchor as the docs build does: the Markdown toc extension's default.

    Returns:
        The heading folded to ASCII, its punctuation dropped, lowercased, and each run of
        spaces and hyphens one hyphen.

    """
    folded = unicodedata.normalize("NFKD", heading).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[-\s]+", "-", re.sub(r"[^\w\s-]", "", folded).strip().lower())


def _anchors(path: Path) -> set[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError, UnicodeDecodeError:
        return set()
    headings = re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", text, flags=re.MULTILINE)
    return {heading_anchor(heading) for heading in headings}


class _Held:
    """The records the ledger and the tree hold, read once for every outcome."""

    def __init__(self, project_root: Path, ledger: Ledger) -> None:
        self.root = project_root
        self.adrs = {row.id for row in ledger.query(event_type="adr_created")}
        self.findings = {row.id for row in ledger.query(event_type="discrepancy_recorded")}
        self.rulings = {
            row.id
            for row in ledger.query(event_type="insight_recorded")
            if row.model_dump().get("source") == "operator"
        }

    def holds(self, door: str, record: str) -> bool:
        match door:
            case "feature_package":
                return False
            case "rnd_disposition":
                found = _RND_RECORD.fullmatch(record)
                if found is None:
                    return False
                return found["anchor"] in _anchors(self.root / "docs" / "rnd" / found["path"])
            case "deferred_finding":
                return record in self.findings
            case "operator":
                return record in self.rulings
            case _:
                return record in self.adrs


def _source_breach(outcome: Outcome, held: _Held) -> str | None:
    door, record = outcome.source.door, outcome.source.record
    if not _in_form(door, record):
        return (
            f"Outcome {outcome.code} names {record!r} through the {door} door, whose record is "
            f"{_FORMS[door]}. {_WHY}"
        )
    if held.holds(door, record):
        return None
    where = (
        "no feature package store exists yet to hold it; RP-4 lands the store"
        if door == "feature_package"
        else "no such record is held"
    )
    return f"Outcome {outcome.code} names {record!r} through the {door} door, and {where}. {_WHY}"


def outcome_record_breaches(catalog: Catalog, project_root: Path, ledger: Ledger) -> list[str]:
    """Hold each outcome's source record and specification to what exists.

    Returns:
        Each breach, a sentence naming the outcome, what it names and why it is refused.

    """
    held = _Held(project_root, ledger)
    breaches = [
        breach
        for outcome in catalog.outcomes
        if (breach := _source_breach(outcome, held)) is not None
    ]
    breaches += [
        f"Outcome {o.code} names its specification {o.specification}, and no such file exists. "
        f"{_SPECIFICATION_WHY}"
        for o in catalog.outcomes
        if o.specification is not None and not (project_root / o.specification).is_file()
    ]
    return breaches
