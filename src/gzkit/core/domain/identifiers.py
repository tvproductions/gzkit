"""One rule for every record id: one value object per kind (RP-0002).

The requirements model § 13.2 (`docs/governance/ieee/requirements-model.md`) is the rule's one
home, and this module its one implementation (W34, operator: *"yes, A in code, one domain
module"*):

- the form is `PREFIX-<n>-<slug>`; the number is the key, the slug frozen at minting and opening
  with a letter (W17);
- the number is zero-padded to a minimum width, four digits and six for `TASK`, growing past it
  and never wrapping, so a padded id never matches an old bare name such as `RO-5` (W30);
- the short form `PREFIX-<n>` always resolves (W17); ids order by number, never lexicographically;
- `GZ` is keyed by its version (W78), the ADR has an edition reference (W82), and the dispatch id
  is a random nonce, the one named exception (W88).

The table of kinds is derived from the classes (:func:`kind_table`), and `gz validate
--identifier-kinds` holds § 13.2's table to it. Parsing is pure: finding the record a short form
names is the resolver's, handed the store and the ledger.
"""

import re
from enum import StrEnum
from typing import ClassVar, Self, override

from pydantic import Field

from gzkit.kernel import FieldError, ValidationErrors, ValueObject

__all__ = [
    "ADR_FRONTMATTER_ID_PATTERN",
    "ADR_ID_BODY",
    "ADR_ID_PARTS_BODY",
    "ADR_POOL_ID_BODY",
    "ADR_POOL_PREFIX_BODY",
    "ADR_PRD_PREFIX_BODY",
    "ADR_PREFIX_BODY",
    "ADR_SEMVER_COMPONENTS_BODY",
    "ADR_SHORT_ID_BODY",
    "ARTIFACT_PREFIX_BODY",
    "ARTIFACT_REF_BODY",
    "DRYDOCK_PACKAGE_ALIAS_BODY",
    "DRYDOCK_PACKAGE_NUMBERS",
    "ITEM_BODY",
    "KINDS",
    "LEGACY_ORDER_ID_BODY",
    "LEGACY_SLUG_BODY",
    "OBPI_ANY_WIDTH_SHORT_ID_BODY",
    "OBPI_FRONTMATTER_ID_PATTERN",
    "OBPI_ID_BODY",
    "OBPI_ID_PARTS_BODY",
    "OBPI_SHORT_ID_BODY",
    "REQ_ANY_WIDTH_ID_BODY",
    "REQ_ID_BODY",
    "REQ_ID_BODY_PLAIN",
    "REQ_PREFIX_BODY",
    "REQ_SHORT_ID_BODY",
    "RETIRED_WORK_PACKAGE_IDS",
    "SEMVER_BODY",
    "SLUG_BODY",
    "TASK_ID_BODY",
    "TASK_ID_BODY_PLAIN",
    "TASK_SLUG_ID_BODY",
    "AdrEdition",
    "AdrRecordId",
    "DispatchId",
    "DscRecordId",
    "EntRecordId",
    "FixRecordId",
    "FpRecordId",
    "GzRecordId",
    "IdentifierKind",
    "KindRow",
    "OutRecordId",
    "ReqRecordId",
    "RoRecordId",
    "RpRecordId",
    "RtsRecordId",
    "SequentialRecordId",
    "TagRecordId",
    "TaskRecordId",
    "WoRecordId",
    "WpRecordId",
    "kind_table",
    "legacy_order_key",
    "package_aliases",
    "package_short",
]

#: A slug: lower-case words joined by single hyphens, opening with a letter (W17).
SLUG_BODY = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"

_VERSION_BODY = r"(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)"


# ---------------------------------------------------------------------------
# Legacy forms (requirements model § 13.3), frozen for past work
# ---------------------------------------------------------------------------
#
# The ADR, OBPI, REQ and TASK grammars of the semver series, moved here from `core/models.py`,
# which re-exports them for its readers (RP-0002's second task). The catalog REQ is no legacy
# form: it is `ReqRecordId`'s `REQ-nnnn-<slug>` (§ 13.2; the second task's third slice). Widths
# are the two digits the JSON schemas and the REQ grammar pinned (GHI #615);
# `LEGACY_SLUG_BODY` is the seam's slug, which, unlike `SLUG_BODY`, admits a leading digit.

SEMVER_BODY = r"\d+\.\d+\.\d+"
LEGACY_SLUG_BODY = r"[a-z0-9-]+"
ITEM_BODY = r"\d{2}"

ADR_SHORT_ID_BODY = rf"ADR-{SEMVER_BODY}"
ADR_ID_BODY = rf"{ADR_SHORT_ID_BODY}-{LEGACY_SLUG_BODY}"
ADR_POOL_ID_BODY = rf"ADR-pool\.{LEGACY_SLUG_BODY}"
OBPI_SHORT_ID_BODY = rf"OBPI-{SEMVER_BODY}-{ITEM_BODY}"
OBPI_ID_BODY = rf"{OBPI_SHORT_ID_BODY}-{LEGACY_SLUG_BODY}"
#: The OBPI short form with its semver and item captured, for readers that need the parts.
OBPI_ID_PARTS_BODY = rf"OBPI-(?P<semver>{SEMVER_BODY})-(?P<item>{ITEM_BODY})"
#: An OBPI or ADR reference read loosely on purpose: a malformed item index (``-2``) is
#: still a reference, so the brief cross-reference audit can report it as drift.
ARTIFACT_REF_BODY = (
    rf"(?P<kind>OBPI|ADR)-(?P<ver>{SEMVER_BODY})"
    r"(?:-(?P<seq>\d+)(?:-(?P<slug>[a-z0-9][a-z0-9-]*))?)?"
)
#: The whole item number whatever its width, for the reader that attested REQ-0.35.0-15-02 binds
#: to it and the justify walkthrough's citations: a run's short form ends where the item number
#: does, so item 7 and item 100 each have one.
OBPI_ANY_WIDTH_SHORT_ID_BODY = rf"OBPI-{SEMVER_BODY}-\d+"
#: The kind prefixes a link or header may open with, read loosely: a parent link may name
#: any PRD, ADR or OBPI, well-formed or not.
ARTIFACT_PREFIX_BODY = r"(?:PRD|ADR|OBPI)-"
#: The ADR short form with its semver captured.
ADR_ID_PARTS_BODY = rf"ADR-(?P<semver>{SEMVER_BODY})"
#: The ADR short form with its semver split into numeric parts, for ordering readers.
ADR_SEMVER_COMPONENTS_BODY = r"ADR-(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)"
#: The ``ADR-`` and ``ADR-pool.`` openers, for readers that scan a loose token after them
#: (a directory name, an H1, a parent line) and so cannot demand a whole id.
ADR_PREFIX_BODY = r"ADR-"
ADR_POOL_PREFIX_BODY = r"ADR-pool\."
#: The ADR or PRD opener a document header may start with.
ADR_PRD_PREFIX_BODY = r"(?:ADR|PRD)-"
REQ_ID_BODY = (
    rf"REQ-(?P<semver>{SEMVER_BODY})-(?P<obpi_item>{ITEM_BODY})-(?P<criterion>{ITEM_BODY})"
)
#: The REQ grammar with no capture groups, for readers that embed it.
REQ_ID_BODY_PLAIN = rf"REQ-{SEMVER_BODY}-{ITEM_BODY}-{ITEM_BODY}"
#: The REQ form with its item and criterion read at any width, for the brief reader that must see
#: a malformed criterion index (``-1``) to report it, as ``OBPI_ANY_WIDTH_SHORT_ID_BODY`` does.
REQ_ANY_WIDTH_ID_BODY = rf"REQ-{SEMVER_BODY}-\d+-\d+"
#: The ``REQ-`` opener, for a reader that marks a REQ's presence in prose and cannot demand a
#: whole id, as ``ADR_PREFIX_BODY`` does for an ADR.
REQ_PREFIX_BODY = r"REQ-"
#: The item-criterion form (``REQ-NN-MM``) a commit message cites, relative to its ADR.
REQ_SHORT_ID_BODY = rf"REQ-{ITEM_BODY}-{ITEM_BODY}"
TASK_ID_BODY = (
    rf"TASK-(?P<semver>{SEMVER_BODY})-(?P<obpi_item>{ITEM_BODY})"
    rf"-(?P<req_index>{ITEM_BODY})-(?P<seq>{ITEM_BODY})"
)
#: The numeric TASK grammar with no capture groups.
TASK_ID_BODY_PLAIN = rf"TASK-{SEMVER_BODY}-{ITEM_BODY}-{ITEM_BODY}-{ITEM_BODY}"
#: The direct-fix TASK form, a kebab slug with an optional GHI anchor (GHI #552).
TASK_SLUG_ID_BODY = r"TASK-[a-z][a-z0-9-]*(?:-#\d+)?"

#: The drydock's packages by their old names, `RP-n` and its older alias `RO-n`, at any width, so
#: a reader of commit subjects still sees them beside the § 13.2 forms they open (requirements
#: model § 13.3).
DRYDOCK_PACKAGE_ALIAS_BODY = r"(?:RP|RO)-\d+"

#: An order's id in the retired one series, `ORD-<NN>-<slug>`, both kinds sharing it (RP-12
#: ruling 43); § 13.3 maps it to a `WO-` or `RO-` id of the same number by its package's kind.
LEGACY_ORDER_ID_BODY = rf"ORD-(?P<number>\d{{2,}})(?:-(?P<slug>{LEGACY_SLUG_BODY}))?"

#: The frontmatter ``id`` patterns the JSON schemas carry byte for byte.
ADR_FRONTMATTER_ID_PATTERN = rf"^(?:{ADR_POOL_ID_BODY}|{ADR_ID_BODY})$"
OBPI_FRONTMATTER_ID_PATTERN = rf"^{OBPI_SHORT_ID_BODY}(-{LEGACY_SLUG_BODY})?$"


class IdentifierKind(StrEnum):
    """The closed set of record kinds, in the requirements model § 13.2's order.

    `OUT` widened 2026-12-16 by the requirements model § 13.6 (operator: "approve", "yes, proceed").
    """

    OUT = "OUT"
    REQ = "REQ"
    FIX = "FIX"
    TASK = "TASK"
    WP = "WP"
    RP = "RP"
    WO = "WO"
    RO = "RO"
    RTS = "RTS"
    FP = "FP"
    GZ = "GZ"
    ADR = "ADR"
    TAG = "TAG"
    ENT = "ENT"
    DSC = "DSC"
    D = "D"


def _refusal(location: str, message: str) -> ValidationErrors:
    return ValidationErrors(
        message=f"{location}: {message}",
        errors=(FieldError(location=(location,), message=message),),
    )


class KindRow(ValueObject):
    """One row of the table of kinds: a kind, its written forms and its minimum widths."""

    kind: IdentifierKind = Field(..., description="The record kind")
    forms: tuple[str, ...] = Field(..., min_length=1, description="Each form, as § 13.2 writes it")
    widths: tuple[int, ...] = Field(..., description="Each minimum width; empty for none")


class SequentialRecordId(ValueObject):
    """A record id under W17: `PREFIX-<n>-<slug>`, its number padded to a minimum width."""

    KIND: ClassVar[IdentifierKind]
    MIN_WIDTH: ClassVar[int] = 4

    number: int = Field(..., ge=0, description="The key; its sequence never reuses one")
    slug: str = Field(..., pattern=f"^{SLUG_BODY}$", description="Frozen at minting")

    @classmethod
    def _digits(cls) -> str:
        return rf"(?P<number>\d{{{cls.MIN_WIDTH},}})"

    @classmethod
    def _number(cls, digits: str, text: str) -> int | ValidationErrors:
        number = int(digits)
        if digits != f"{number:0{cls.MIN_WIDTH}d}":
            return _refusal(
                text,
                f"{cls.KIND}'s number is padded to {cls.MIN_WIDTH} digits and no further "
                "(requirements model § 13.2)",
            )
        return number

    @classmethod
    def parse(cls, text: str) -> Self | ValidationErrors:
        """Read a full id, `PREFIX-<n>-<slug>`, in its canonical spelling only.

        Returns:
            The id, or a ``ValidationErrors`` value naming why *text* is not one.

        """
        match = re.fullmatch(rf"{cls.KIND}-{cls._digits()}-(?P<slug>{SLUG_BODY})", text)
        if match is None:
            return _refusal(text, f"not a {cls.KIND} id of the form {cls.forms()[0]}")
        number = cls._number(match["number"], text)
        if isinstance(number, ValidationErrors):
            return number
        return cls.create(number=number, slug=match["slug"])

    @classmethod
    def parse_short(cls, text: str) -> int | ValidationErrors:
        """Read a short form, `PREFIX-<n>`, to the number it keys.

        Returns:
            The number, or a ``ValidationErrors`` value naming why *text* is not one.

        """
        match = re.fullmatch(rf"{cls.KIND}-{cls._digits()}", text)
        if match is None:
            return _refusal(text, f"not a {cls.KIND} short form")
        return cls._number(match["number"], text)

    @classmethod
    def body(cls) -> str:
        """Return the full id's grammar for a reader to embed: no groups, no anchors.

        Returns:
            The pattern; its number is the minimum width exactly, or longer with no leading
            zero, so only the canonical spelling `parse` reads is admitted.

        """
        width = cls.MIN_WIDTH
        return rf"{cls.KIND}-(?:\d{{{width}}}|[1-9]\d{{{width},}})-{SLUG_BODY}"

    @classmethod
    def forms(cls) -> tuple[str, ...]:
        """Return the forms § 13.2 writes for this kind."""
        return (f"{cls.KIND}-{'n' * cls.MIN_WIDTH}-<slug>",)

    @classmethod
    def widths(cls) -> tuple[int, ...]:
        """Return the minimum widths § 13.2 states for this kind."""
        return (cls.MIN_WIDTH,)

    @classmethod
    def short_of(cls, number: int) -> str:
        """Return the short form, `PREFIX-<n>`, that a number keys in this kind."""
        return f"{cls.KIND}-{number:0{cls.MIN_WIDTH}d}"

    @property
    def short(self) -> str:
        """The short form, `PREFIX-<n>`, which always resolves."""
        return self.short_of(self.number)

    @property
    def text(self) -> str:
        """The full id."""
        return f"{self.short}-{self.slug}"

    def __lt__(self, other: object) -> bool:
        """Order by number, never by text."""
        if not isinstance(other, SequentialRecordId) or type(other) is not type(self):
            return NotImplemented
        return self.number < other.number


class OutRecordId(SequentialRecordId):
    """An outcome, `OUT-nnnn-<slug>`, its catalog code beside it (requirements model § 13.6)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.OUT


class ReqRecordId(SequentialRecordId):
    """A catalog requirement, `REQ-nnnn-<slug>` (W6, W17, W30)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.REQ


class FixRecordId(SequentialRecordId):
    """A repair requirement, `FIX-nnnn-<slug>` (W6, W13, W16, W17)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.FIX


class TaskRecordId(SequentialRecordId):
    """A task, `TASK-nnnnnn-<slug>`, six digits (W22, W30)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.TASK
    MIN_WIDTH: ClassVar[int] = 6


class WpRecordId(SequentialRecordId):
    """A work package, `WP-nnnn-<slug>` (W29, W30, W46)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.WP


class RpRecordId(SequentialRecordId):
    """A repair package, `RP-nnnn-<slug>` (W29, W30)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.RP


class WoRecordId(SequentialRecordId):
    """A work order, `WO-nnnn-<slug>` (W30)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.WO


class RoRecordId(SequentialRecordId):
    """A repair order, `RO-nnnn-<slug>` (W30)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.RO


class RtsRecordId(SequentialRecordId):
    """A return to service package, `RTS-nnnn-<slug>` (W32)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.RTS


class FpRecordId(SequentialRecordId):
    """A feature package, `FP-nnnn-<slug>` (W33, W73)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.FP


class AdrRecordId(SequentialRecordId):
    """An architecture decision, `ADR-nnnn-<slug>`, counted by edition (W71, W82).

    The edition reference is :class:`AdrEdition`. Legacy `ADR-x.y.z-<slug>` ids are frozen
    for past work (§ 13.3) and never parse here.
    """

    KIND: ClassVar[IdentifierKind] = IdentifierKind.ADR

    @override
    @classmethod
    def forms(cls) -> tuple[str, ...]:
        """Return the decision's id, the edition reference and the edition's file."""
        return ("ADR-nnnn-<slug>", "ADR-nnnn-nnn", "ADR-nnnn-nnn-<slug>.md")

    @override
    @classmethod
    def widths(cls) -> tuple[int, ...]:
        """Return the decision's width, then the edition's."""
        return (cls.MIN_WIDTH, AdrEdition.EDITION_WIDTH)


class AdrEdition(ValueObject):
    """One edition of a decision, `ADR-nnnn-nnn`; approval makes an identified edition Current."""

    EDITION_WIDTH: ClassVar[int] = 3

    number: int = Field(..., ge=1, description="The decision's number")
    edition: int = Field(..., ge=1, description="The edition, counted from 1")

    @classmethod
    def parse(cls, text: str) -> Self | ValidationErrors:
        """Read an edition reference, `ADR-nnnn-nnn`, in its canonical spelling only.

        Returns:
            The edition, or a ``ValidationErrors`` value naming why *text* is not one.

        """
        match = re.fullmatch(r"ADR-(?P<number>\d{4,})-(?P<edition>\d{3,})", text)
        if match is None:
            return _refusal(text, "not an ADR edition reference of the form ADR-nnnn-nnn")
        number, edition = int(match["number"]), int(match["edition"])
        if (
            match["number"] != f"{number:04d}"
            or match["edition"] != f"{edition:0{cls.EDITION_WIDTH}d}"
        ):
            return _refusal(text, "an edition reference is padded to 4 and 3 digits and no further")
        return cls.create(number=number, edition=edition)

    @classmethod
    def body(cls) -> str:
        """Return the edition reference's grammar for a reader to embed: no groups, no anchors.

        Returns:
            The pattern, admitting only the canonical spelling `parse` reads.

        """
        width = cls.EDITION_WIDTH
        return rf"ADR-(?:\d{{4}}|[1-9]\d{{4,}})-(?:\d{{{width}}}|[1-9]\d{{{width},}})"

    @property
    def decision_short(self) -> str:
        """The short form of the decision this edition belongs to."""
        return f"ADR-{self.number:04d}"

    @property
    def text(self) -> str:
        """The edition reference."""
        return f"{self.decision_short}-{self.edition:0{self.EDITION_WIDTH}d}"

    def file_name(self, slug: str) -> str:
        """Return the edition's file name, `ADR-nnnn-nnn-<slug>.md`."""
        return f"{self.text}-{slug}.md"

    @classmethod
    def parse_file_name(cls, name: str) -> tuple[Self, str] | ValidationErrors:
        """Read an edition's file name, `ADR-nnnn-nnn-<slug>.md`, to its edition and slug.

        Returns:
            The edition and the decision's slug, or a ``ValidationErrors`` value naming why
            *name* is not an edition's file name.

        """
        match = re.fullmatch(rf"(?P<ref>ADR-\d{{4,}}-\d{{3,}})-(?P<slug>{SLUG_BODY})\.md", name)
        if match is None:
            return _refusal(name, "not an ADR edition's file name, ADR-nnnn-nnn-<slug>.md")
        edition = cls.parse(match["ref"])
        if isinstance(edition, ValidationErrors):
            return edition
        return edition, match["slug"]

    def decision_id(self, slug: str) -> str:
        """Return the decision's full id, `ADR-nnnn-<slug>`, that this edition belongs to."""
        return f"{self.decision_short}-{slug}"


class TagRecordId(SequentialRecordId):
    """A tag-out line item, `TAG-nnnn-<slug>` (RP-12 ruling 111; W30)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.TAG


class EntRecordId(SequentialRecordId):
    """A maintenance record entry, one per task, `ENT-nnnn-<slug>` (W30, W37, W50)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.ENT


class DscRecordId(SequentialRecordId):
    """A discrepancy, `DSC-nnnn-<slug>` (RP-12 ruling 169; W30)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.DSC


class GzRecordId(ValueObject):
    """A Release Package, `GZ-<maj>.<min>.<patch>-<slug>`, the version its key (W78)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.GZ

    major: int = Field(..., ge=0, description="The major version")
    minor: int = Field(..., ge=0, description="The minor version")
    patch: int = Field(..., ge=0, description="The patch version")
    slug: str = Field(..., pattern=f"^{SLUG_BODY}$", description="Frozen at minting")

    @classmethod
    def parse(cls, text: str) -> Self | ValidationErrors:
        """Read a Release Package id.

        Returns:
            The id, or a ``ValidationErrors`` value naming why *text* is not one.

        """
        match = re.fullmatch(rf"GZ-{_VERSION_BODY}-(?P<slug>{SLUG_BODY})", text)
        if match is None:
            return _refusal(text, "not a GZ id of the form GZ-<maj>.<min>.<patch>-<slug>")
        return cls.create(
            major=int(match["major"]),
            minor=int(match["minor"]),
            patch=int(match["patch"]),
            slug=match["slug"],
        )

    @classmethod
    def forms(cls) -> tuple[str, ...]:
        """Return the full form and the version short form."""
        return ("GZ-<maj>.<min>.<patch>-<slug>", "GZ-<version>")

    @classmethod
    def widths(cls) -> tuple[int, ...]:
        """Return no minimum width: the version is the key."""
        return ()

    @property
    def short(self) -> str:
        """The short form, `GZ-<version>`, which always resolves."""
        return f"GZ-{self.major}.{self.minor}.{self.patch}"

    @property
    def text(self) -> str:
        """The full id."""
        return f"{self.short}-{self.slug}"

    def __lt__(self, other: object) -> bool:
        """Order by version, never by text."""
        if not isinstance(other, GzRecordId):
            return NotImplemented
        return (self.major, self.minor, self.patch) < (other.major, other.minor, other.patch)


class DispatchId(ValueObject):
    """A dispatch, `D-<16 hex>`: a nonce the runtime mints, never sequential (W88).

    The one named exception to W17. Minting needs randomness, which the domain does not
    have, so this class reads and checks the nonce and never makes one.
    """

    KIND: ClassVar[IdentifierKind] = IdentifierKind.D

    nonce: str = Field(..., pattern=r"^[0-9a-f]{16}$", description="Sixteen lower-case hex digits")

    @classmethod
    def parse(cls, text: str) -> Self | ValidationErrors:
        """Read a dispatch id.

        Returns:
            The id, or a ``ValidationErrors`` value naming why *text* is not one.

        """
        match = re.fullmatch(r"D-(?P<nonce>[0-9a-f]{16})", text)
        if match is None:
            return _refusal(text, "not a dispatch id of the form D-<16 hex>")
        return cls.create(nonce=match["nonce"])

    @classmethod
    def body(cls) -> str:
        """Return the dispatch id's grammar for a reader to embed: no groups, no anchors."""
        return r"D-[0-9a-f]{16}"

    @classmethod
    def forms(cls) -> tuple[str, ...]:
        """Return the nonce form."""
        return ("D-<16 hex>",)

    @classmethod
    def widths(cls) -> tuple[int, ...]:
        """Return no minimum width: a nonce is not a sequence."""
        return ()

    @property
    def text(self) -> str:
        """The full id."""
        return f"D-{self.nonce}"


#: One class per kind, in § 13.2's order; the table of kinds is derived from it.
KINDS: tuple[type[SequentialRecordId | GzRecordId | DispatchId], ...] = (
    OutRecordId,
    ReqRecordId,
    FixRecordId,
    TaskRecordId,
    WpRecordId,
    RpRecordId,
    WoRecordId,
    RoRecordId,
    RtsRecordId,
    FpRecordId,
    GzRecordId,
    AdrRecordId,
    TagRecordId,
    EntRecordId,
    DscRecordId,
    DispatchId,
)


def kind_table() -> tuple[KindRow, ...]:
    """Derive the table of kinds from the classes, in § 13.2's order.

    Returns:
        One row per kind: its forms and minimum widths, as each class declares them.

    """
    return tuple(KindRow(kind=cls.KIND, forms=cls.forms(), widths=cls.widths()) for cls in KINDS)


# ---------------------------------------------------------------------------
# Old names (requirements model § 13.3), resolving as aliases
# ---------------------------------------------------------------------------
#
# An old name resolves to its record, keeping its number; no record is minted in one. The old
# names are derived here from the number, never stored beside the record (operator, 2026-12-08,
# "A: Derive, retire field"). Finding the record a name keys is the store reader's.

#: The numbers the drydock's packages keep as repair packages: `RP-0000` to `RP-0015` (W29,
#: W30, W32).
DRYDOCK_PACKAGE_NUMBERS = range(16)

#: The work package the drydock flew as `WP-01-astral-toolchain`: the record it becomes, and its
#: short names, each an alias of `RP-0009` and never reused (W29, W30).
RETIRED_WORK_PACKAGE_IDS: dict[str, str] = {"WP-01-astral-toolchain": "RP-0009-astral-toolchain"}
_RETIRED_WORK_PACKAGE_SHORTS = ("WP-01", "WP-0001")
_ASTRAL_NUMBER = 9

#: A drydock package's old name as written: unpadded, so a padded `RO-` short form, a repair
#: order's, never matches one (W30).
_DRYDOCK_NAME = re.compile(r"(?:RP|RO)-(?P<number>0|[1-9]\d?)")


def package_short(name: str) -> str | None:
    """Return the short form of the package a name keys, `RP-nnnn` or `WP-nnnn`.

    A package's id and short form key it, and so do the old names § 13.3 keeps: `RP-n` and
    `RO-n` for the drydock's packages, and `WP-01`, `WP-0001` and `WP-01-astral-toolchain` for
    `RP-0009`.

    Returns:
        The short form, or None when the name keys no package.

    """
    name = RETIRED_WORK_PACKAGE_IDS.get(name, name)
    if name in _RETIRED_WORK_PACKAGE_SHORTS:
        return RpRecordId.short_of(_ASTRAL_NUMBER)
    drydock = _DRYDOCK_NAME.fullmatch(name)
    if drydock is not None:
        number = int(drydock["number"])
        return RpRecordId.short_of(number) if number in DRYDOCK_PACKAGE_NUMBERS else None
    for kind in (WpRecordId, RpRecordId):
        full = kind.parse(name)
        if isinstance(full, kind):
            return full.short
        short = kind.parse_short(name)
        if isinstance(short, int):
            return kind.short_of(short)
    return None


def same_package(named: object, package_id: str) -> bool:
    """Read whether a value a ledger row carries names the package ``package_id`` identifies.

    The spent ledger is never rewritten (W5), so a row written under a package's held id
    names the record it becomes: both key the same short form, the key the old names resolve
    through (requirements model § 13.3; contract § Rulings of 2026-12-09, the re-identified
    package's ledger, operator "A").

    Returns:
        True when the two are equal or key one package.

    """
    if named == package_id:
        return True
    if not isinstance(named, str):
        return False
    short = package_short(named)
    return short is not None and short == package_short(package_id)


def package_aliases(short: str) -> tuple[str, ...]:
    """Return the old names that resolve to the package a short form keys.

    Returns:
        `RP-n` and `RO-n` for a drydock package, then `WP-01` and `WP-0001` for `RP-0009`;
        none for a package minted after them.

    """
    number = RpRecordId.parse_short(short)
    if isinstance(number, ValidationErrors) or number not in DRYDOCK_PACKAGE_NUMBERS:
        return ()
    names = (f"RP-{number}", f"RO-{number}")
    return names + _RETIRED_WORK_PACKAGE_SHORTS if number == _ASTRAL_NUMBER else names


def legacy_order_key(name: str) -> tuple[int, str | None] | None:
    """Read an order's id of the retired one series, `ORD-<NN>-<slug>` or `ORD-<NN>`.

    Returns:
        Its number and slug, which its `WO-` or `RO-` id keeps; None when it is no such id.

    """
    match = re.fullmatch(LEGACY_ORDER_ID_BODY, name)
    if match is None:
        return None
    return int(match["number"]), match["slug"]
