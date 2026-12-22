"""The classic ADR's editions on disk: one Markdown file per edition (operator, 2026-12-22).

The classic ADR rulings of 2026-11-08, the settled design's *Form*: the file
`ADR-nnnn-nnn-<slug>.md` (decision number, edition, slug) under `docs/design/decisions/`,
its frontmatter `id`, `title`, `revision`, `state`, `decision_date`, `revision_date`,
`approved_by`, `approved_revision` and `approval_ref` (and on retirement `retired_date`,
`retired_reason`, `replaced_by`), its body scope, context, alternatives, decision and
rationale, and consequences. The state the frontmatter carries mirrors the ledger
(`gzkit.models.decision_ledger`), which alone makes an edition Current; the body is what the
operator approves, so its SHA-256 is booked with the approval.
"""

import hashlib
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from gzkit.content.ownership import write_declaration_atomically
from gzkit.core.domain.identifiers import SLUG_BODY, AdrEdition, AdrRecordId
from gzkit.frontmatter import read_frontmatter
from gzkit.kernel import ValidationErrors

if TYPE_CHECKING:
    from pathlib import Path

#: Where the editions live, relative to the project root.
DECISIONS_DIR = "docs/design/decisions"

#: The frontmatter keys an edition carries, in the order they are written.
FIELD_ORDER = (
    "id",
    "title",
    "revision",
    "state",
    "decision_date",
    "revision_date",
    "approved_by",
    "approved_revision",
    "approval_ref",
    "retired_date",
    "retired_reason",
    "replaced_by",
)

SLUG_PATTERN = rf"^{SLUG_BODY}$"


class Edition(BaseModel):
    """One edition of a decision, as its file holds it."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    number: int = Field(..., ge=1, description="The decision's number")
    edition: int = Field(..., ge=1, description="The edition, counted from 1")
    slug: str = Field(..., pattern=SLUG_PATTERN, description="The decision's frozen slug")
    path: str = Field(..., description="The file, relative to the project root, POSIX form")
    fields: dict[str, str] = Field(..., description="The frontmatter, as written")
    body: str = Field(..., description="The text after the frontmatter: what is approved")

    @property
    def reference(self) -> str:
        """The edition reference, `ADR-nnnn-nnn`."""
        return AdrEdition(number=self.number, edition=self.edition).text

    @property
    def decision(self) -> str:
        """The decision's id, `ADR-nnnn-<slug>`."""
        return AdrRecordId(number=self.number, slug=self.slug).text

    @property
    def short(self) -> str:
        """The decision's short form, `ADR-nnnn`."""
        return AdrRecordId.short_of(self.number)

    @property
    def body_sha256(self) -> str:
        """SHA-256 of the body, the identity of what the operator approves."""
        return hashlib.sha256(self.body.encode("utf-8")).hexdigest()

    def field(self, key: str) -> str | None:
        """Return a frontmatter value, with `null` and empty read as absent."""
        value = self.fields.get(key, "").strip()
        return None if value in {"", "null"} else value


def split(text: str) -> tuple[dict[str, str], str] | None:
    """Split an edition's text into its frontmatter fields and its body; None if unreadable.

    Returns:
        The fields and the body, or None when the frontmatter is absent or malformed.

    """
    read = read_frontmatter(text)
    if not read.is_readable:
        return None
    lines = text.split("\n")
    closing = next(i for i in range(1, len(lines)) if lines[i].rstrip() == "---")
    return dict(read.fields), "\n".join(lines[closing + 1 :])


def render(fields: dict[str, str], body: str) -> str:
    """Write an edition's text from its fields, in their fixed order, and its body.

    Returns:
        The file's text.

    """
    keys = [k for k in FIELD_ORDER if k in fields] + [k for k in fields if k not in FIELD_ORDER]
    head = "\n".join(f"{key}: {fields[key]}" for key in keys)
    return f"---\n{head}\n---\n{body}"


def read_editions(root: Path) -> list[Edition]:
    """Read every edition under `docs/design/decisions/`, ordered by decision and edition.

    A file whose name is not an edition's, or whose frontmatter cannot be read, is skipped:
    it is no edition.

    Returns:
        The editions.

    """
    folder = root / DECISIONS_DIR
    if not folder.is_dir():
        return []
    editions: list[Edition] = []
    for path in folder.glob("ADR-*.md"):
        parsed = AdrEdition.parse_file_name(path.name)
        if isinstance(parsed, ValidationErrors):
            continue
        reference, slug = parsed
        parts = split(path.read_text(encoding="utf-8"))
        if parts is None:
            continue
        fields, body = parts
        editions.append(
            Edition(
                number=reference.number,
                edition=reference.edition,
                slug=slug,
                path=path.relative_to(root).as_posix(),
                fields=fields,
                body=body,
            )
        )
    return sorted(editions, key=lambda e: (e.number, e.edition))


def editions_of(root: Path, decision: str) -> list[Edition]:
    """Return a decision's editions, oldest first, named by its full id or short form.

    Returns:
        The editions; empty when no edition of the decision is on disk.

    """
    full = AdrRecordId.parse(decision)
    if isinstance(full, AdrRecordId):
        return [e for e in read_editions(root) if e.decision == decision]
    number = AdrRecordId.parse_short(decision)
    if isinstance(number, ValidationErrors):
        return []
    return [e for e in read_editions(root) if e.number == number]


def next_number(root: Path) -> int:
    """Return the next decision number: one past the highest on disk, from 1 (H4).

    Returns:
        The number.

    """
    return max((e.number for e in read_editions(root)), default=0) + 1


def write_edition(root: Path, path: str, text: str) -> None:
    """Write one edition's file in one atomic step, creating its folder."""
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    write_declaration_atomically(target, text)


def edition_path(number: int, edition: int, slug: str) -> str:
    """Return an edition's path relative to the project root.

    Returns:
        `docs/design/decisions/ADR-nnnn-nnn-<slug>.md`.

    """
    name = AdrEdition(number=number, edition=edition).file_name(slug)
    return f"{DECISIONS_DIR}/{name}"
