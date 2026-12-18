"""An outcome's source and specification, each held to a record that exists.

RP-11 ruling 2 makes `source` required, one of five doors; the contract's § Rulings of
2026-12-17 shapes it `{door, record}` and puts the specification under
`docs/design/outcomes/`, checked to exist once set; § Rulings of 2026-12-18 gives each door
its record's form and has `gz validate --catalog` read each where it lives (operator: "A"):

* a feature package's `FP-nnnn-<slug>`, held by the feature package store, which RP-4 lands;
  until it does, no feature package can be named;
* an R&D disposition's run record, `docs/rnd/<run>.md#<decision>`, the run record a file
  directly under `docs/rnd/` and the anchor one of its headings as the docs build spells it;
* a deferred finding's `DSC-nnnn-<slug>`, booked by `discrepancy_recorded`;
* the operator's word, the timestamp of an `insight_recorded` pointer whose source is the
  operator;
* an ADR, by `ADR-nnnn-<slug>` or a legacy `ADR-x.y.z-<slug>`, booked by `adr_created` and
  still its own name: a renamed or promoted ADR is named by its current id, never its old one.

These checks read the ledger and the tree, so they run in the audit's second phase, after the
store's schema and structure hold, as the other ledger-reading checks do: a structure finding
is repaired first, and the source checks then run on a store that parses.
"""

import re
import unicodedata
from collections import Counter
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
    from collections.abc import Iterator
    from pathlib import Path

    from gzkit.ledger import Ledger
    from gzkit.models.catalog import Catalog, Outcome

#: An R&D disposition's record: a run record under `docs/rnd/` and its decision's anchor.
_RND_RECORD = re.compile(r"docs/rnd/(?P<path>[a-z0-9][a-z0-9-]*\.md)#(?P<anchor>[a-z0-9_-]+)")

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


#: The Markdown the docs build reads a heading through: a fence opening or closing, a block
#: quote's markers, a list item's marker, an ATX heading (no space needed after its hashes), a
#: setext underline, an attribute list, and the inline links and tags its text renders away.
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_QUOTE = re.compile(r"^(?: {0,3}>[ ]?)+")
_ITEM = re.compile(r"^ {0,3}(?:[-*+]|\d+[.)])[ \t]+")
_ATX = re.compile(r"^#{1,6}(?!#)\s*(?P<text>.*?)[ \t]*#*[ \t]*$")
_SETEXT = re.compile(r"^ {0,3}(=+|-+)[ \t]*$")
_ATTRS = re.compile(r"[ \t]*\{:?(?P<attrs>[^}]*)\}[ \t]*$")
_LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
_TAG = re.compile(r"<[^>]+>")


def _fence_after(fence: str | None, opened: re.Match[str] | None) -> str | None:
    if fence is None:
        return opened.group(1) if opened is not None else None
    marker = opened.group(1) if opened is not None else ""
    closes = marker[:1] == fence[0] and len(marker) >= len(fence)
    return None if closes else fence


def _headings(text: str) -> Iterator[str]:
    """Yield each heading's text, read as python-markdown reads it outside fenced code."""
    fence: str | None = None
    previous: str | None = None
    for raw in text.splitlines():
        line = _QUOTE.sub("", raw)
        opened = _FENCE.match(line)
        if fence is not None or opened is not None:
            fence, previous = _fence_after(fence, opened), None
            continue
        atx = _ATX.match(_ITEM.sub("", line))
        heading = "" if atx is None else str(atx["text"])
        if heading:
            yield heading
            previous = None
        elif previous is not None and _SETEXT.match(line):
            yield previous.strip()
            previous = None
        else:
            indented = line.startswith(("    ", "\t"))
            previous = line if line.strip() and not indented else None


def heading_anchors(text: str) -> set[str]:
    """Read every anchor the docs build gives a document's headings (toc and attr_list).

    Returns:
        Each heading's `{#id}` where its attribute list names one, else its spelled anchor,
        a repeat suffixed `_1`, `_2` and on, as the toc extension numbers them.

    """
    anchors: set[str] = set()
    seen: Counter[str] = Counter()
    for heading in _headings(text):
        attrs = _ATTRS.search(heading)
        custom = re.search(r"#([\w-]+)", attrs["attrs"]) if attrs is not None else None
        if custom is not None:
            anchors.add(custom.group(1))
            continue
        bare = heading[: attrs.start()] if attrs is not None else heading
        anchor = heading_anchor(_TAG.sub("", _LINK.sub(r"\1", bare)))
        anchors.add(f"{anchor}_{seen[anchor]}" if seen[anchor] else anchor)
        seen[anchor] += 1
    return anchors


def _anchors(path: Path) -> set[str]:
    try:
        return heading_anchors(path.read_text(encoding="utf-8"))
    except OSError, UnicodeDecodeError:
        return set()


class _Held:
    """The records the ledger and the tree hold, read once for every outcome."""

    def __init__(self, project_root: Path, ledger: Ledger) -> None:
        self.root = project_root
        self.canonical = ledger.canonicalize_id
        self.adrs = {self.canonical(row.id) for row in ledger.query(event_type="adr_created")}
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
                return record in self.adrs and self.canonical(record) == record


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
