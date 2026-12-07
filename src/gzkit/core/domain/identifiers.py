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
    "KINDS",
    "SLUG_BODY",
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
    "ReqRecordId",
    "RoRecordId",
    "RpRecordId",
    "RtsRecordId",
    "TagRecordId",
    "TaskRecordId",
    "WoRecordId",
    "WpRecordId",
    "kind_table",
]

#: A slug: lower-case words joined by single hyphens, opening with a letter (W17).
SLUG_BODY = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"

_VERSION_BODY = r"(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)"


class IdentifierKind(StrEnum):
    """The closed set of record kinds, in the requirements model § 13.2's order."""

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


class _SequentialId(ValueObject):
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
    def forms(cls) -> tuple[str, ...]:
        """Return the forms § 13.2 writes for this kind."""
        return (f"{cls.KIND}-{'n' * cls.MIN_WIDTH}-<slug>",)

    @classmethod
    def widths(cls) -> tuple[int, ...]:
        """Return the minimum widths § 13.2 states for this kind."""
        return (cls.MIN_WIDTH,)

    @property
    def short(self) -> str:
        """The short form, `PREFIX-<n>`, which always resolves."""
        return f"{self.KIND}-{self.number:0{self.MIN_WIDTH}d}"

    @property
    def text(self) -> str:
        """The full id."""
        return f"{self.short}-{self.slug}"

    def __lt__(self, other: object) -> bool:
        """Order by number, never by text."""
        if type(other) is not type(self):
            return NotImplemented
        return self.number < other.number  # type: ignore[attr-defined]


class ReqRecordId(_SequentialId):
    """A catalog requirement, `REQ-nnnn-<slug>` (W6, W17, W30)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.REQ


class FixRecordId(_SequentialId):
    """A repair requirement, `FIX-nnnn-<slug>` (W6, W13, W16, W17)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.FIX


class TaskRecordId(_SequentialId):
    """A task, `TASK-nnnnnn-<slug>`, six digits (W22, W30)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.TASK
    MIN_WIDTH: ClassVar[int] = 6


class WpRecordId(_SequentialId):
    """A work package, `WP-nnnn-<slug>` (W29, W30, W46)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.WP


class RpRecordId(_SequentialId):
    """A repair package, `RP-nnnn-<slug>` (W29, W30)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.RP


class WoRecordId(_SequentialId):
    """A work order, `WO-nnnn-<slug>` (W30)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.WO


class RoRecordId(_SequentialId):
    """A repair order, `RO-nnnn-<slug>` (W30)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.RO


class RtsRecordId(_SequentialId):
    """A return to service package, `RTS-nnnn-<slug>` (W32)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.RTS


class FpRecordId(_SequentialId):
    """A feature package, `FP-nnnn-<slug>` (W33, W73)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.FP


class AdrRecordId(_SequentialId):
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


class TagRecordId(_SequentialId):
    """A tag-out line item, `TAG-nnnn-<slug>` (RP-12 ruling 111; W30)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.TAG


class EntRecordId(_SequentialId):
    """A maintenance record entry, one per task, `ENT-nnnn-<slug>` (W30, W37, W50)."""

    KIND: ClassVar[IdentifierKind] = IdentifierKind.ENT


class DscRecordId(_SequentialId):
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
KINDS: tuple[type[_SequentialId | GzRecordId | DispatchId], ...] = (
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
