"""One-home terms scope: a units-of-work term or id grammar is defined only in its home (RP-0002).

The requirements model is the one home of the ruled work, repair and catalog taxonomy, and
*"a units-of-work term or identifier grammar defined anywhere else is a defect"*
(`docs/governance/ieee/requirements-model.md` § 13; W14, operator: *"A, the requirements model is
the one home"*). `gz validate --identifier-kinds` holds the grammar's code half, the module's
classes, to § 13.2; this scope is the term half of the one-home witness, the contract's line under
`RP-0002` (W93, operator: *"accept"*).

**The vocabulary is read from § 13, never listed here.** The terms are § 13.1's level table, each
level and each record of its construction and repair columns, and § 13.5's retired names whose
successor is one of those records (*tranche*, *task card*). The kinds are § 13.2's table, read
through the identifier-kinds scope's own reader. A ruling that changes § 13 changes what this
scope refuses, with no edit here.

**A definition is one of three Markdown shapes** (operator, 2026-12-08, verbatim *"A"*):

- a table row whose first cell is the term, the header row excepted;
- a bold lead, `**Term**` followed by a colon, a dash, *is*, *are* or *means*, or `**Term.**`;
- a heading that is the term, a trailing parenthetical aside, followed by a paragraph.

A plural reads as its term, and a linked term as its text. A backticked subject is a grammar when
it is a § 13.2 kind's form written with placeholders (`RP-nnnn-<slug>`, `TASK-<n>`, a bare `WO-`);
a record's own id (`RO-9`) names a record and is not one. Text inside a code fence is not read. A
shape that links § 13 (`requirements-model.md#13…`) in the same row, line or paragraph points at
the home and passes. A term used in a sentence is not a definition: what is refused is a second
home.

**The files it reads** are the live text, by the prose fences' own convention
(`prose_fence.live_files`): every Markdown file under `docs/` and the canonical `.gzkit` skills,
rules, personas, agents, templates and chores, and the root `AGENTS.md`, `CLAUDE.md` and
`README.md`, and the requirements model outside its home, where a link to § 13 is an in-document
anchor (`](#13…`; operator, 2026-12-09, verbatim *"A"*). Not read: the home itself, § 13 and the
level table of § 12 that § 13 adopts as the canon form of the model (W14); dated records, by the
family's marker (a path part with an ISO date, a `harbor-` record), the pages that close themselves
as dated records, the records of rulings § 13 later superseded, and `proofs`, `archive`, `sources`
and `raw` captures; and the record stores, the R&D runs under `docs/rnd`, the ADR and OBPI records
under `docs/design/adr` (frozen for past work, § 13.3), and the release notes under
`docs/releases`.

**The baseline.** `data/one_home_terms_baseline.json` holds the sites found when the scope was
seeded, keyed by file and term with a site count, never by line. A site it does not hold fails,
and so does a row whose sites are gone or fewer, so it cannot carry dead rows. It is a registered
`shrink-ratchet`, and the term half is whole when it is empty.

**When the project glossary lands** (`data/glossary.json`, RP-12's), its units-of-work entries
point at § 13 rather than define the terms; this scope reads Markdown and does not yet read it.

Registered as ``gz validate --one-home-terms``; runs in ``gz check`` as the "One-home terms" step.
Its mode contract: on at the operational condition, advisory while the vessel is out of service,
as every scope outside the floor.
"""

import re
from collections import Counter
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from gzkit.core.domain.identifiers import RpRecordId
from gzkit.core.validation_rules import ValidationError
from gzkit.governance.trust_audits.identifier_kinds import read_model_kind_rows
from gzkit.governance.trust_audits.prose_fence import live_files, missing_roots
from gzkit.registries import RegistryError, load_registry

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable
    from pathlib import Path

__all__ = [
    "BASELINE_RELPATH",
    "MODEL_RELPATH",
    "DefinitionSite",
    "audit_one_home_terms",
    "check_term_baseline",
    "definition_sites",
    "read_home_vocabulary",
]

MODEL_RELPATH = "docs/governance/ieee/requirements-model.md"
#: Read through :func:`gzkit.registries.load_registry`, the one config read seam.
BASELINE_NAME = "one_home_terms_baseline.json"
BASELINE_RELPATH = f"data/{BASELINE_NAME}"

ROOTS = (
    ".gzkit/skills",
    ".gzkit/rules",
    ".gzkit/personas",
    ".gzkit/agents",
    ".gzkit/templates",
    ".gzkit/chores",
    "docs",
)
ROOT_FILES = ("AGENTS.md", "CLAUDE.md", "README.md")
SKIPPED_PARTS = ("proofs", "archive", "sources", "raw")
#: The record stores: R&D runs, the ADR and OBPI records, the release notes.
RECORD_STORES = ("docs/rnd", "docs/design/adr", "docs/releases")
#: A path part naming a dated record: an ISO date, or a drydock `harbor-` record.
DATED_RECORD = re.compile(rf"\d{{4}}-\d{{2}}-\d{{2}}|^harbor-|^{RpRecordId.body()}")
#: Dated records with no date in their name: the closed taxonomy walk and W35's amendment, and
#: the two governance records the size-limit fence's boundary placed (GHI #1366); and three
#: records of rulings § 13 later superseded, the closed architecture planning memo and the
#: engineering-method questions and design grounding (operator, 2026-12-09: "A").
DATED_RECORD_FILES = (
    "docs/design/ARCHITECTURE-PLANNING-MEMO.md",
    "docs/governance/drydock-taxonomy.md",
    "docs/governance/drydock-w35-amendment.md",
    "docs/governance/ieee/OPEN-QUESTIONS.md",
    "docs/governance/ieee/design-candidates.md",
    "docs/governance/rule-version-history.md",
    "docs/governance/rules-tools-audits-refactors-alignment.md",
)

_TYPE = "one_home_terms"
_PREFIX = "[one-home-terms]"
_SCOPE = "one-home-terms"
_HOME = "the requirements model § 13 (docs/governance/ieee/requirements-model.md)"
_POINTER = "requirements-model.md#13"

_SECTION_13 = "### 13. "
_SECTION_12 = "### 12. "
#: Inside the model, a link to § 13 is an in-document anchor.
_IN_DOCUMENT_POINTER = "](#13"
_SECTION_HEADING = re.compile(r"^#{1,3} ")
_LEVELS = "#### 13.1 "
_LEVEL_HEADER = re.compile(r"^\|\s*Level\s*\|\s*Construction\s*\|\s*Repair\s*\|")
_TERMS = "#### 13.5 "
_RETIRED = "**Retired terms.**"
#: `*tranche* → repair or work order`: a retired name and what replaces it.
_RETIREMENT = re.compile(r"\*([^*]+)\*\s*→\s*([^;(\n]+)")

_FENCE = re.compile(r"^\s*(```|~~~)")
_ROW = re.compile(r"^\s*\|([^|]*)\|")
_SEPARATOR = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
_LEAD = r"^\s*(?:>\s*)?(?:[-*+]\s+|\d+\.\s+)?"
#: A colon, an em or en dash, a spaced hyphen, or *is*, *are* or *means* after the bold term.
_BOLD = re.compile(_LEAD + r"\*\*([^*]+?)\*\*\s*(?::|\u2014|\u2013|-\s|(?:is|are|means)\b)")
_BOLD_DOT = re.compile(_LEAD + r"\*\*([^*]+?)\.\*\*")
_HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
_NOT_PROSE = re.compile(r"^\s*(?:#|\||[-*+]\s|\d+\.\s|```|~~~)")
_ASIDE = re.compile(r"\s*\([^)]*\)$")
#: A Markdown link, read as its text: a linked term is still the term it names.
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")


class DefinitionSite(BaseModel):
    """One definition of a units-of-work term or id grammar outside its home."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    file: str = Field(..., description="Repository-relative POSIX path")
    line: int = Field(..., description="Line of the definition, for messages only")
    term: str = Field(..., description="The § 13 term or § 13.2 grammar it defines")
    text: str = Field(..., description="The defining line, for messages only")


def _subsection(text: str, heading: str) -> str | None:
    start = text.find(heading)
    if start < 0:
        return None
    body = text[start:]
    depth = len(heading) - len(heading.lstrip("#"))
    end = re.search(rf"\n#{{1,{depth}}} ", body[len(heading) :])
    return body if end is None else body[: len(heading) + end.start()]


def read_home_vocabulary(text: str) -> tuple[frozenset[str], tuple[str, ...]] | None:
    """Read § 13's units-of-work terms and § 13.2's kinds from the requirements model's text.

    Returns:
        The lowercased terms and the kinds in table order, or None when § 13.1's level table,
        § 13.5's retired terms or § 13.2's table of kinds is absent.

    """
    section = _subsection(text, _SECTION_13)
    if section is None:
        return None
    levels = _subsection(section, _LEVELS)
    retired = _subsection(section, _TERMS)
    kind_rows = read_model_kind_rows(text)
    if levels is None or retired is None or _RETIRED not in retired:
        return None
    if kind_rows is None or len(kind_rows) == 0:
        return None
    lines = levels.splitlines()
    header = next((i for i, line in enumerate(lines) if _LEVEL_HEADER.match(line)), None)
    if header is None:
        return None
    terms: set[str] = set()
    records: set[str] = set()
    for line in lines[header + 2 :]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        terms.add(cells[0].lower())
        records.update(cell.split(",")[0].strip().lower() for cell in cells[1:3])
    terms |= records
    for match in _RETIREMENT.finditer(retired[retired.index(_RETIRED) :]):
        successor = match.group(2).strip().lower()
        if any(successor.endswith(record) for record in records):
            terms.add(match.group(1).strip().lower())
    return frozenset(terms), tuple(kind for kind, _forms, _widths in kind_rows)


def _subject(raw: str, terms: frozenset[str], grammar: re.Pattern[str]) -> str | None:
    """Return the term or grammar *raw* names as a definition's subject, or None."""
    text = re.sub(r"[*_]", "", _LINK.sub(r"\1", raw)).strip().rstrip(".:").strip()
    if len(text) > 1 and text.startswith("`") and text.endswith("`"):
        form = text.strip("`")
        return form if grammar.match(form) else None
    word = _ASIDE.sub("", text).lower()
    if word in terms:
        return word
    if word.endswith("s") and word[:-1] in terms:
        return word[:-1]
    return None


def _paragraph(lines: list[str], start: int) -> tuple[str, str]:
    """Return the first non-blank line from *start* and the paragraph it opens."""
    index = next((i for i in range(start, len(lines)) if lines[i].strip()), len(lines))
    end = next((i for i in range(index, len(lines)) if not lines[i].strip()), len(lines))
    first = lines[index] if index < len(lines) else ""
    return first, "\n".join(lines[index:end])


def _row_definition(
    lines: list[str], index: int, subject: Callable[[str], str | None]
) -> tuple[str, str] | None:
    """Return a table row's subject and the row, the header row and separators excepted."""
    line = lines[index]
    row = _ROW.match(line)
    if row is None or _SEPARATOR.match(line):
        return None
    following = lines[index + 1] if index + 1 < len(lines) else ""
    if _SEPARATOR.match(following):
        return None
    found = subject(row.group(1))
    return None if found is None else (found, line)


def _bold_definition(line: str, subject: Callable[[str], str | None]) -> tuple[str, str] | None:
    """Return a bold lead's subject and the line."""
    for pattern in (_BOLD, _BOLD_DOT):
        bold = pattern.match(line)
        found = None if bold is None else subject(bold.group(1))
        if found is not None:
            return found, line
    return None


def _heading_definition(
    lines: list[str], index: int, subject: Callable[[str], str | None]
) -> tuple[str, str] | None:
    """Return a glossary heading's subject and the paragraph it opens."""
    heading = _HEADING.match(lines[index])
    found = None if heading is None else subject(heading.group(1))
    if found is None:
        return None
    first, paragraph = _paragraph(lines, index + 1)
    if not first or _NOT_PROSE.match(first):
        return None
    return found, paragraph


def _shape(
    lines: list[str], index: int, subject: Callable[[str], str | None]
) -> tuple[str, str] | None:
    """Return (subject, the text a pointer is read in) for a definition at *index*, or None."""
    if _ROW.match(lines[index]):
        return _row_definition(lines, index, subject)
    return _bold_definition(lines[index], subject) or _heading_definition(lines, index, subject)


def definition_sites(
    text: str,
    file: str,
    terms: frozenset[str],
    kinds: Iterable[str],
    pointers: tuple[str, ...] = (_POINTER,),
) -> list[DefinitionSite]:
    """Return each definition of a term or a kind's grammar in *text* that does not point home.

    Returns:
        One site per definition shape, in line order.

    """
    grammar = re.compile(r"^(?:" + "|".join(map(re.escape, kinds)) + r")-(?:$|n+(?:-|$)|<[^>]+>)")

    def subject(raw: str) -> str | None:
        return _subject(raw, terms, grammar)

    lines = text.splitlines()
    sites: list[DefinitionSite] = []
    fenced = False
    for index, line in enumerate(lines):
        if _FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        found = _shape(lines, index, subject)
        if found and not any(pointer in found[1] for pointer in pointers):
            sites.append(
                DefinitionSite(file=file, line=index + 1, term=found[0], text=line.strip()[:160])
            )
    return sites


def model_outside_home(text: str) -> str:
    """Return the requirements model's text with its home blanked, its line numbers kept.

    The home is § 13 and the level table of § 12, which § 13 adopts as the canon form of the
    model; the rest of the model is read like any live page (operator, 2026-12-09: "A").

    Returns:
        The text, each line of § 13 and of § 12's level table empty.

    """
    out: list[str] = []
    section = ""
    fenced = False
    in_levels = False
    for line in text.splitlines():
        if _FENCE.match(line):
            fenced = not fenced
        elif not fenced and _SECTION_HEADING.match(line):
            section = line
        if section.startswith(_SECTION_12) and _LEVEL_HEADER.match(line):
            in_levels = True
        in_levels = in_levels and line.startswith("|")
        out.append("" if section.startswith(_SECTION_13) or in_levels else line)
    return "\n".join(out)


def _err(artifact: str, message: str) -> ValidationError:
    return ValidationError(type=_TYPE, artifact=artifact, message=message)


def check_term_baseline(sites: Iterable[DefinitionSite], rows: list[dict]) -> list[ValidationError]:
    """Compare today's sites with the baseline, which may only shrink and must stay exact.

    Returns:
        One error per site the baseline does not hold, per dead or lowered row, and per doubled row.

    """
    listed = list(sites)
    current = Counter((site.file, site.term) for site in listed)
    first = {(site.file, site.term): site for site in reversed(listed)}
    seeded: dict[tuple[str, str], int] = {}
    errors: list[ValidationError] = []
    for row in rows:
        key = (str(row["file"]), str(row["term"]))
        if key in seeded:
            errors.append(
                _err(
                    "::".join(key),
                    f"{_PREFIX} {BASELINE_RELPATH} holds this site twice. The baseline is keyed "
                    f"by file and term. Merge the rows into one and re-run "
                    f"`uv run gz validate --{_SCOPE}`.",
                )
            )
        seeded[key] = int(row["sites"])
    for key, count in sorted(current.items()):
        allowed = seeded.get(key, 0)
        if count > allowed:
            site = first[key]
            errors.append(
                _err(
                    "::".join(key),
                    f"{_PREFIX} {site.file}:{site.line} defines '{site.term}' ({site.text!r}), "
                    f"{count - allowed} definition(s) {BASELINE_RELPATH} does not hold. A "
                    f"units-of-work term or identifier grammar is defined only in {_HOME}, and "
                    "one defined anywhere else is a defect (W14; RP-0002's one-home line). Link "
                    f"the row, line or paragraph to § 13 ({_POINTER}…), qualify or reword the "
                    "word so it names something else, or move the definition into § 13 by "
                    f"ruling; then re-run `uv run gz validate --{_SCOPE}`.",
                )
            )
    for key, count in sorted(seeded.items()):
        have = current.get(key, 0)
        if have < count:
            action = "Delete the row" if have == 0 else f"Lower its sites to {have}"
            errors.append(
                _err(
                    "::".join(key),
                    f"{_PREFIX} {BASELINE_RELPATH} holds {count} definition(s) here and the scan "
                    f"finds {have}. The baseline only shrinks and may not carry dead rows. "
                    f"{action}, set the registry's baseline_count in "
                    "data/waiver_ratchet_registry.json to the row count, and re-run "
                    f"`uv run gz validate --{_SCOPE}`.",
                )
            )
    return errors


def scan_definition_sites(
    root: Path, terms: frozenset[str], kinds: tuple[str, ...]
) -> list[DefinitionSite]:
    """Return every definition site in the live files the scope reads.

    Returns:
        The sites, in path and line order.

    """
    paths = live_files(
        root,
        ROOTS,
        suffixes=(".md",),
        root_files=ROOT_FILES,
        skip_parts=SKIPPED_PARTS,
        skip_under=RECORD_STORES,
        exclude=(MODEL_RELPATH, *DATED_RECORD_FILES),
        skip_part_matching=DATED_RECORD,
    )
    sites: list[DefinitionSite] = []
    for path in paths:
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        sites.extend(definition_sites(text, rel, terms, kinds))
    model = root / MODEL_RELPATH
    if model.is_file():
        text = model_outside_home(model.read_text(encoding="utf-8", errors="replace"))
        pointers = (_POINTER, _IN_DOCUMENT_POINTER)
        sites.extend(definition_sites(text, MODEL_RELPATH, terms, kinds, pointers))
    return sites


def audit_one_home_terms(root: Path) -> list[ValidationError]:
    """Refuse a units-of-work term or id grammar defined outside the requirements model.

    Returns:
        Every site beyond the baseline and every dead row, or one error naming a missing home
        or an unreadable baseline.

    """
    try:
        text = (root / MODEL_RELPATH).read_text(encoding="utf-8")
    except OSError:
        text = ""
    vocabulary = read_home_vocabulary(text)
    if vocabulary is None:
        return [
            _err(
                MODEL_RELPATH,
                f"{_PREFIX} {MODEL_RELPATH} has no § 13 with its level table (§ 13.1), its "
                "retired terms (§ 13.5) and its table of kinds (§ 13.2), so no units-of-work "
                "term has a home to be held to (W14). Restore § 13 from git and re-run "
                f"`uv run gz validate --{_SCOPE}`.",
            )
        ]
    try:
        rows = load_registry(root, BASELINE_NAME)["sites"]
    except (RegistryError, KeyError, TypeError) as exc:
        return [
            _err(
                BASELINE_RELPATH,
                f"{_PREFIX} {BASELINE_RELPATH} cannot be read ({exc}), so no definition outside "
                "the home is accounted for. Restore it from git and re-run "
                f"`uv run gz validate --{_SCOPE}`.",
            )
        ]
    terms, kinds = vocabulary
    errors = missing_roots(
        root, (*ROOTS, *ROOT_FILES), error_type=_TYPE, prefix=_PREFIX, scope=_SCOPE
    )
    errors.extend(check_term_baseline(scan_definition_sites(root, terms, kinds), rows))
    return errors
