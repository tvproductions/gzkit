"""The requirements catalog: families, outcomes and REQs (RP-0003).

The store `docs/governance/ieee/requirements-model.md` rules, laid out as
`docs/governance/RP-0003-requirements-store.md` § The store specifies: three files under
`data/catalog/`, each a list under a `_doc` header, one model and one committed schema
each. Tranche 3 adds a fourth, the roster of external boundaries `depends_on` may name
(operator, "Declared prefixes (Rec.)", 2026-10-22). RP-0005 adds a fifth, the work
packages (`docs/governance/RP-0005-work-packages.md`). RP-0012 adds a sixth, the orders
(`docs/governance/RP-0012-contractor-kit.md`). The minting's act 4 adds a seventh, the
return to service packages (contract § Rulings of 2026-12-10). RP-0011's capability
records add an eighth, the capabilities, each naming its family in a field as an outcome
names its capability (`docs/governance/RP-0011-intake.md`).

What a catalog entry does NOT carry is as ruled as what it does: an outcome has
no lifecycle state (delivery status lives only in the ledger, decision 3) and a
REQ has no proof (proof lives only in the ledger, decision 4). `extra="forbid"`
is what keeps either from creeping back in as a field.
"""

import re
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Any, Literal

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    PrivateAttr,
    ValidationInfo,
    model_validator,
)
from pydantic import ValidationError as PydanticValidationError

from gzkit.core.domain.identifiers import (
    RETIRED_WORK_PACKAGE_IDS,
    OutRecordId,
    ReqRecordId,
    RoRecordId,
    RpRecordId,
    RtsRecordId,
    WoRecordId,
    WpRecordId,
    legacy_order_key,
    package_short,
)
from gzkit.registries import RegistryError, load_registry, registry_path

if TYPE_CHECKING:
    from collections.abc import Collection, Mapping

#: The catalog files, by kind, and the seam name each is read under.
CATALOG_FILES: dict[str, str] = {
    "families": "catalog/families.json",
    "capabilities": "catalog/capabilities.json",
    "outcomes": "catalog/outcomes.json",
    "reqs": "catalog/reqs.json",
    "externals": "catalog/externals.json",
    "work_packages": "catalog/work_packages.json",
    "orders": "catalog/orders.json",
    "return_to_service": "catalog/return_to_service.json",
}

#: The six files gz writes. No gz command writes the others (operator, 2026-12-29: "A").
GZ_WRITTEN_KINDS = (
    "capabilities",
    "outcomes",
    "reqs",
    "orders",
    "work_packages",
    "return_to_service",
)
#: Their paths from the project root.
GZ_WRITTEN = frozenset(f"data/{CATALOG_FILES[kind]}" for kind in GZ_WRITTEN_KINDS)

#: The forward rule's registry, read beside the catalog but not part of it.
DELIVERY_EVENTS_FILE = "catalog/delivery_events.json"

#: A family code: a fixed three capital letters.
FAMILY_CODE_PATTERN = r"^[A-Z]{3}$"

#: A capability code: its family code and a number, `SES1` (requirements model § 13.2).
CAPABILITY_CODE_PATTERN = r"^[A-Z]{3}[1-9][0-9]*$"

#: An outcome code: its family code, its capability's number and its own, `SES1.4`; exactly three
#: catalog levels, so a bare capability code and a fourth level are refused.
OUTCOME_CODE_PATTERN = r"^[A-Z]{3}[1-9][0-9]*\.[1-9][0-9]*$"

#: An outcome's record id, `OUT-nnnn-<slug>`, its code kept beside it (requirements model § 13.6
#: correction 2).
OUTCOME_ID_PATTERN = rf"^{OutRecordId.body()}$"

#: Where an outcome's specification lives: a Markdown file under `docs/design/outcomes/`, null
#: until the outcome is specified (contract § Rulings of 2026-12-17, operator: "A").
OUTCOME_SPECIFICATION_PATTERN = r"^docs/design/outcomes/[A-Za-z0-9][A-Za-z0-9_-]*\.md$"

#: The five doors an outcome enters by, a closed set: the ruling's pool entry (a draft
#: feature package), R&D disposition, deferred finding, operator's word and accepted ADR,
#: named as the contract's § Rulings of 2026-12-17 rules them (operator: "A").
OutcomeDoor = Literal["feature_package", "rnd_disposition", "deferred_finding", "operator", "adr"]

#: A requirement's id, in the identifier module's form `REQ-nnnn-<slug>`, one sequence for both
#: specializations (requirements model § 13.2).
REQ_ID_PATTERN = rf"^{ReqRecordId.body()}$"

#: A package's id, in the identifier module's forms: `WP-nnnn-<slug>` for a work package,
#: `RP-nnnn-<slug>` for a repair package, each kind its own sequence (requirements model § 13.2;
#: superseding the ruling's one series).
WORK_PACKAGE_ID_PATTERN = rf"^(?:{WpRecordId.body()}|{RpRecordId.body()})$"

#: An order's id, in the identifier module's forms: `WO-nnnn-<slug>` in a work package,
#: `RO-nnnn-<slug>` in a repair package (§ 13.2, § 13.3; superseding the ruling's `ORD-`).
ORDER_ID_PATTERN = rf"^(?:{WoRecordId.body()}|{RoRecordId.body()})$"

#: A return to service package's id, `RTS-nnnn-<slug>`, one per opening of the flag.
RTS_ID_PATTERN = rf"^{RtsRecordId.body()}$"

#: Each package kind's id class, then its order's (W29: the prefix agrees with the kind).
PACKAGE_ID_KINDS: dict[str, type[WpRecordId | RpRecordId]] = {
    "work": WpRecordId,
    "repair": RpRecordId,
}
ORDER_ID_KINDS: dict[str, type[WoRecordId | RoRecordId]] = {
    "work": WoRecordId,
    "repair": RoRecordId,
}

#: The package ids from before the identifier module that the store's reader and `is_package_id`
#: still admit: `WP-01-astral-toolchain`, re-identified `RP-0009-astral-toolchain` by the
#: minting's act 3 (requirements model § 13.3; contract § Rulings of 2026-12-09). Ledger rows and
#: verb inputs still name it; a record stored under it would collide with `RP-0009` in the
#: series check. The identifier module's table is the one home of the mapping.
HELD_LEGACY_PACKAGE_IDS = frozenset(RETIRED_WORK_PACKAGE_IDS)

#: The validation-context key under which the store's reader passes the held ids.
HELD_LEGACY_CONTEXT = "held_legacy_package_ids"

#: The store file's id pattern, its committed schema's: either kind's form or a held id, since
#: the schema reads the store as its reader does (`gz validate --catalog`).
STORE_PACKAGE_ID_PATTERN = (
    f"^(?:{WpRecordId.body()}|{RpRecordId.body()}|"
    + "|".join(re.escape(held) for held in sorted(HELD_LEGACY_PACKAGE_IDS))
    + ")$"
)

#: An order's alias: one word, a specification's short name such as `O2`.
ORDER_ALIAS_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._-]*$"


class Family(BaseModel):
    """One family in the legend (decision 8.3)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    code: str = Field(..., pattern=FAMILY_CODE_PATTERN, description="The family's three letters.")
    band: Literal["product", "common"] = Field(
        ..., description="Product element or common element (MIL-STD-881's compromise)."
    )
    name: str = Field(..., min_length=1, description="The family's name.")
    scope: str = Field(..., min_length=1, description="The family's scope, one sentence.")


class Capability(BaseModel):
    """One capability: a named grouping of outcomes with a scope, which never carries work.

    the rulings and the record shape the operator ruled on 2026-12-17 ("a"). Its
    parent is the `family` field, never the spelling of its code.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    code: str = Field(
        ..., pattern=CAPABILITY_CODE_PATTERN, description="Family code and capability number."
    )
    family: str = Field(..., pattern=FAMILY_CODE_PATTERN, description="Its family's code.")
    name: str = Field(..., min_length=1, description="The capability's name.")
    scope: str = Field(..., min_length=1, description="The capability's scope, one sentence.")
    retired: bool = Field(..., description="A retired code stays, so it is never reused.")


class OutcomeSource(BaseModel):
    """The door an outcome entered by and the record behind it, in that door's form.

    The record forms (contract § Rulings of 2026-12-18, operator: "A"): a feature package's
    `FP-` id, an R&D run record's `docs/rnd/<run>.md#<decision>`, a deferred finding's `DSC-`
    line, the timestamp of the operator's `insight_recorded` pointer, an ADR's id in either
    form. `gz validate --catalog` reads each where it lives.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    door: OutcomeDoor = Field(..., description="Which of the five doors.")
    record: str = Field(..., min_length=1, description="The record behind it, in its door's form.")


class Outcome(BaseModel):
    """One outcome: a stable capability a family delivers."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(
        ...,
        pattern=OUTCOME_ID_PATTERN,
        description="`OUT-nnnn-<slug>`, the record id (requirements model § 13.6).",
    )
    code: str = Field(
        ..., pattern=OUTCOME_CODE_PATTERN, description="Family code, capability and outcome number."
    )
    capability: str = Field(
        ..., pattern=CAPABILITY_CODE_PATTERN, description="Its capability's code."
    )
    source: OutcomeSource = Field(..., description="The door it entered by.")
    modules: tuple[str, ...] = Field(
        ...,
        min_length=1,
        description="Its footprint, in a repair package's shape; a work package reads it.",
    )
    specification: str | None = Field(
        ...,
        pattern=OUTCOME_SPECIFICATION_PATTERN,
        description="Its Markdown specification under docs/design/outcomes/, null until specified.",
    )
    statement: str = Field(..., min_length=1, description="What the outcome delivers.")
    owner: str = Field(..., min_length=1, description="Who owns the outcome.")
    user_facing: bool = Field(..., description="Decision 10's test: a user observes it.")
    governed_by: tuple[str, ...] = Field(..., description="ADR ids whose decisions govern it.")
    depends_on: tuple[str, ...] = Field(
        ..., description="Outcome `OUT-` ids, gates or named external boundaries it relies on."
    )
    feature: str | None = Field(
        ..., description="Feature file carrying the outcome's code as a tag, when user-facing."
    )
    retired: bool = Field(..., description="A retired code stays, so it is never reused.")


class Criterion(BaseModel):
    """One acceptance criterion, on the `ghi-close` closure-contract precedent."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    state_or_input: str = Field(..., min_length=1, description="The state or input.")
    required_outcome: str = Field(..., min_length=1, description="What must then hold.")
    evidence: str = Field(..., min_length=1, description="The semantic evidence that shows it.")


class ReqBase(BaseModel):
    """What every requirement carries (requirements model § 12).

    Statement, criteria, kind and revision, and `supersedes`: a change to the
    obligation is a new REQ superseding the prior, which stays whole.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(..., pattern=REQ_ID_PATTERN, description="`REQ-nnnn-<slug>`, never reused.")
    statement: str = Field(..., min_length=1, description="Effect and rationale.")
    criteria: tuple[Criterion, ...] = Field(..., min_length=1, description="Acceptance criteria.")
    kind: Literal["BEHAVIOR", "SUPPORT", "STRUCTURAL-FENCE"] = Field(
        ..., description="Which proof channel binds it (ADR-0.0.59)."
    )
    revision: int = Field(..., ge=1, description="Editorial amendments only; never resets proof.")
    supersedes: str | None = Field(
        None, pattern=REQ_ID_PATTERN, description="The REQ this one supersedes, which stays whole."
    )


class CatalogReq(ReqBase):
    """A catalog requirement: a member of exactly one outcome."""

    specialization: Literal["catalog"] = Field(..., description="Which requirement this is.")
    member_of: str = Field(
        ..., pattern=OUTCOME_ID_PATTERN, description="Its outcome's `OUT-` id, never its code."
    )
    derives_from: tuple[str, ...] = Field(..., description="PRD FR ids or section 7 attributes.")
    applies_to: tuple[str, ...] = Field(..., description="Targets, for a Q-family NFR only.")
    significant: bool = Field(
        ...,
        description="Architecturally significant: a requirement that forces an architecture "
        "decision (contract § Rulings of 2026-12-17 and 2026-12-20).",
    )
    decided_by: str | None = Field(
        ...,
        description="The ADR that decides it, resolved through the identity seam; named only "
        "on a significant REQ, null until its decision is made.",
    )


class RepairReq(ReqBase):
    """A repair requirement: held on its repair package, naming its problem report."""

    specialization: Literal["repair"] = Field(..., description="Which requirement this is.")
    held_on: str = Field(
        ..., pattern=WORK_PACKAGE_ID_PATTERN, description="The repair package it is held on."
    )
    problem_report: int = Field(..., ge=1, description="The GitHub issue it answers.")
    aligns_to: str | None = Field(
        None, pattern=REQ_ID_PATTERN, description="A catalog REQ of design it aligns to."
    )


#: One requirement, specialized; the mark selects which.
Req = Annotated[CatalogReq | RepairReq, Field(discriminator="specialization")]


class External(BaseModel):
    """One external boundary an outcome may depend on, as `external:<slug>`.

    The roster is the operator's "Declared prefixes (Rec.)" ruling of 2026-10-22:
    a boundary is named only if the catalog declares it.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    slug: str = Field(..., pattern=r"^[a-z][a-z0-9-]*$", description="The name after `external:`.")
    name: str = Field(..., min_length=1, description="The boundary's name.")
    scope: str = Field(..., min_length=1, description="What crosses it, one sentence.")


class Alteration(BaseModel):
    """A planned remodel, approved at freeze and accounted for at close (RP-0005 amendment 4)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(..., min_length=1, description="Unique within its package.")
    description: str = Field(..., min_length=1, description="What the remodel changes.")
    configuration_change: Literal["reconnected", "replaced", "retired"] = Field(
        ..., description="The maintenance-record line it is accounted as."
    )


class Departure(BaseModel):
    """A departure from the package's own approved specification (RP-0005 amendment 4)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(..., min_length=1, description="Unique within its package.")
    description: str = Field(..., min_length=1, description="What the work cannot meet.")
    form: Literal["deviation", "waiver"] = Field(
        ..., description="Requested before the work, or after the nonconformance is found."
    )
    duration: Literal["temporary", "permanent"] = Field(..., description="How long it stands.")
    clear_by: str | None = Field(
        ..., description="The clear-by condition; required when temporary, absent when permanent."
    )
    req: str | None = Field(
        ..., pattern=REQ_ID_PATTERN, description="The REQ it departs on, as its scope disposition."
    )


class WorkPackage(BaseModel):
    """One work package: its formal work package and its objective quality evidence.

    the rulings and the 2026-10-28 amendment, the shape ruled by the
    operator at tranche 1 ("Accept as drafted (Recommended)"). A work package
    names its outcome and holds no lane, which the outcome derives; a repair
    package names its issues and holds its lane. Lifecycle state lives only in
    the ledger, so no field carries it.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(
        ...,
        json_schema_extra={"pattern": STORE_PACKAGE_ID_PATTERN},
        description="`WP-nnnn-<slug>` or `RP-nnnn-<slug>`, by kind.",
    )
    kind: Literal["work", "repair"] = Field(..., description="Agrees with the id's prefix.")
    outcome: str | None = Field(
        ...,
        pattern=OUTCOME_ID_PATTERN,
        description="The `OUT-` id of the outcome a work package delivers.",
    )
    issues: tuple[int, ...] = Field(..., description="The GitHub issues a repair package carries.")
    lane: Literal["lite", "heavy"] | None = Field(
        ..., description="Stored on a repair package only."
    )
    modules: tuple[str, ...] = Field(
        default=(),
        description="A repair package's footprint; a work package reads its outcome's.",
    )
    initial_conditions: str = Field(..., min_length=1, description="Tag-out line items, or NA.")
    procedure: str = Field(..., min_length=1, description="The tasks, or NA.")
    test_and_inspection: str = Field(
        ..., min_length=1, description="The REQ baseline, closing test and dock trial, or NA."
    )
    system_restoration: str = Field(..., min_length=1, description="The restoration, or NA.")
    oqe: tuple[str, ...] = Field(
        ..., description="Objective quality evidence: receipts, commits, paths."
    )
    alterations: tuple[Alteration, ...] = Field(..., description="The planned remodels.")
    departures: tuple[Departure, ...] = Field(..., description="Departures from specification.")

    @model_validator(mode="before")
    @classmethod
    def _id_agrees_with_kind(cls, data: object, info: ValidationInfo) -> object:
        """Hold a record's id to its kind's form, or to the store reader's held ids (§ 13.3).

        Read on the raw record, so a package already validated passes through a catalog
        that holds it.

        Returns:
            The record, unchanged.

        Raises:
            ValueError: The id is no form of its kind and not a held id the reader passed.

        """
        if not isinstance(data, dict):
            return data
        identifier, kind = data.get("id"), data.get("kind")
        if not isinstance(identifier, str) or kind not in PACKAGE_ID_KINDS:
            return data
        if identifier in (info.context or {}).get(HELD_LEGACY_CONTEXT, frozenset()):
            return data
        id_kind = PACKAGE_ID_KINDS[kind]
        if isinstance(id_kind.parse(identifier), id_kind):
            return data
        msg = (
            f"{identifier} is not a {kind} package's id: a {kind} package is "
            f"{id_kind.forms()[0]} (requirements model § 13.2)"
        )
        raise ValueError(msg)


def is_package_id(identifier: str) -> bool:
    """Say whether an id names a package: either kind's form, or a held id the store keeps.

    Returns:
        True for `WP-nnnn-<slug>`, `RP-nnnn-<slug>` or a held legacy id.

    """
    return (
        re.fullmatch(WORK_PACKAGE_ID_PATTERN, identifier) is not None
        or identifier in HELD_LEGACY_PACKAGE_IDS
    )


class Order(BaseModel):
    """One order: the unit Gate 5 sits at, inside its work package.

    The ruling sets the id and reads the order's kind from its package, never from a
    field; the ruling keeps the record thin, since the order's `frozen` event carries
    its REQ baseline and its tasks bind by their own events. Lifecycle state lives
    only in the ledger, so no field carries it.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(..., pattern=ORDER_ID_PATTERN, description="`WO-` or `RO-nnnn-<slug>`.")
    work_package: str = Field(
        ..., pattern=WORK_PACKAGE_ID_PATTERN, description="The package the order sits in."
    )
    aliases: tuple[Annotated[str, Field(pattern=ORDER_ALIAS_PATTERN)], ...] = Field(
        ..., description="Short names such as `O2`, each unique within the package."
    )
    purpose: str = Field(..., min_length=1, description="What the order delivers or restores.")
    procedure: str = Field(..., min_length=1, description="Its procedure in prose, or NA.")


class ContractSpecification(BaseModel):
    """An incident's specification: the contract written from its diagnosis."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    contract: str = Field(..., min_length=1, description="The contract's project-relative path.")


class CheckSpecification(BaseModel):
    """A scheduled check's specification: its level, one of the two out of service.

    `safe-mode-doctrine.md` § The four check levels: A and B are line work under no flag,
    so only C and D open one (contract § Rulings of 2026-12-10).
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    check: Literal["C", "D"] = Field(..., description="The check level.")


class ReturnToServicePackage(BaseModel):
    """One return to service package, `RTS-nnnn-<slug>`: why the vessel is out of service.

    W32 and W80, the shape ruled in the contract's § Rulings of 2026-12-10: one per
    opening of the out-of-service flag, naming its specification, exactly one of a
    contract or a check level, and the work and repair packages it carries. Its opening,
    binding and close live only in the ledger, so no field carries them.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(..., pattern=RTS_ID_PATTERN, description="`RTS-nnnn-<slug>`.")
    why: str = Field(..., min_length=1, description="Why the vessel is out of service.")
    specification: ContractSpecification | CheckSpecification = Field(
        ..., description="The contract for an incident, or the level for a scheduled check."
    )
    packages: tuple[Annotated[str, Field(pattern=WORK_PACKAGE_ID_PATTERN)], ...] = Field(
        ..., description="The `WP-` and `RP-` packages it carries."
    )


class FamiliesFile(BaseModel):
    """`data/catalog/families.json`."""

    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    doc: str = Field(..., alias="_doc", min_length=1, description="What the file is.")
    families: tuple[Family, ...] = Field(..., description="The family legend.")


class CapabilitiesFile(BaseModel):
    """`data/catalog/capabilities.json`, to be written only by the ruling's capability verb.

    The verb is not built yet; until it lands the store stays empty.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    doc: str = Field(..., alias="_doc", min_length=1, description="What the file is.")
    capabilities: tuple[Capability, ...] = Field(..., description="The capabilities.")


class OutcomesFile(BaseModel):
    """`data/catalog/outcomes.json`."""

    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    doc: str = Field(..., alias="_doc", min_length=1, description="What the file is.")
    outcomes: tuple[Outcome, ...] = Field(..., description="The outcomes.")


class ReqsFile(BaseModel):
    """`data/catalog/reqs.json`."""

    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    doc: str = Field(..., alias="_doc", min_length=1, description="What the file is.")
    reqs: tuple[Req, ...] = Field(..., description="The requirements.")


class ExternalsFile(BaseModel):
    """`data/catalog/externals.json`."""

    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    doc: str = Field(..., alias="_doc", min_length=1, description="What the file is.")
    externals: tuple[External, ...] = Field(..., description="The external boundaries.")


class WorkPackagesFile(BaseModel):
    """`data/catalog/work_packages.json`, edited only through `gz` verbs."""

    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    doc: str = Field(..., alias="_doc", min_length=1, description="What the file is.")
    work_packages: tuple[WorkPackage, ...] = Field(..., description="The work packages.")


class OrdersFile(BaseModel):
    """`data/catalog/orders.json`, edited only through `gz wp order`."""

    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    doc: str = Field(..., alias="_doc", min_length=1, description="What the file is.")
    orders: tuple[Order, ...] = Field(..., description="The orders.")


class ReturnToServiceFile(BaseModel):
    """`data/catalog/return_to_service.json`, edited only through `gz mx rts`."""

    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    doc: str = Field(..., alias="_doc", min_length=1, description="What the file is.")
    return_to_service: tuple[ReturnToServicePackage, ...] = Field(
        ..., description="The return to service packages."
    )


FILE_MODELS: dict[str, type[BaseModel]] = {
    "families": FamiliesFile,
    "capabilities": CapabilitiesFile,
    "outcomes": OutcomesFile,
    "reqs": ReqsFile,
    "externals": ExternalsFile,
    "work_packages": WorkPackagesFile,
    "orders": OrdersFile,
    "return_to_service": ReturnToServiceFile,
}


class Catalog(BaseModel):
    """The catalog files, parsed."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    families: tuple[Family, ...]
    capabilities: tuple[Capability, ...] = ()
    outcomes: tuple[Outcome, ...]
    reqs: tuple[Req, ...]
    externals: tuple[External, ...] = ()
    work_packages: tuple[WorkPackage, ...] = ()
    orders: tuple[Order, ...] = ()
    return_to_service: tuple[ReturnToServicePackage, ...] = ()

    _held: dict[str, dict[str, Any]] = PrivateAttr(default_factory=dict)

    def keep_held(self, held: dict[str, dict[str, Any]]) -> None:
        """Keep each file's payload as it was read, for :meth:`held_entry`."""
        self._held.update(held)

    def held_entry(self, kind: str, name: str) -> dict[str, Any]:
        """Return a record as its file held it when this catalog was read, unconverted.

        A model reads `"2"` as 2, so only this tells whether an editor changed the field since.

        Returns:
            The record's fields; none where the file held no such record.

        """
        entries = self._held.get(kind, {}).get(kind, [])
        named = [e for e in entries if name in {e.get("id"), e.get("code")}]
        return dict(named[-1]) if named else {}

    def catalog_reqs(self) -> tuple[CatalogReq, ...]:
        """Return the catalog requirements, the members of an outcome.

        Returns:
            Every REQ marked `catalog`, in the store's order.

        """
        return tuple(req for req in self.reqs if isinstance(req, CatalogReq))

    def repair_reqs(self) -> tuple[RepairReq, ...]:
        """Return the repair requirements, each held on its repair package.

        Returns:
            Every REQ marked `repair`, in the store's order.

        """
        return tuple(req for req in self.reqs if isinstance(req, RepairReq))

    def package_named(self, name: str) -> WorkPackage | None:
        """Find the package a name keys: its id, its short form or an old name (§ 13.3).

        The identifier module reads the name to the package's short form, and the record
        that keys the same is found, a held legacy id through the record it becomes.

        Returns:
            The package, or None when no record answers to the name.

        """
        key = package_short(name)
        if key is None:
            return None
        return next((wp for wp in self.work_packages if package_short(wp.id) == key), None)

    def outcome_named(self, name: str) -> Outcome | None:
        """Find the outcome a name keys: its `OUT-` id or its short form, `OUT-nnnn`.

        Its code is a label, never a name a record points by (contract § Rulings of
        2026-12-17, *how an outcome is named elsewhere*; operator, 2026-12-18, "A").

        Returns:
            The outcome, or None when no record answers to the name.

        """
        full = OutRecordId.parse(name)
        if isinstance(full, OutRecordId):
            return next((o for o in self.outcomes if o.id == full.text), None)
        number = OutRecordId.parse_short(name)
        if not isinstance(number, int):
            return None
        held = ((o, OutRecordId.parse(o.id)) for o in self.outcomes)
        return next((o for o, i in held if isinstance(i, OutRecordId) and i.number == number), None)

    def rts_named(self, name: str) -> ReturnToServicePackage | None:
        """Find the return to service package a name keys: its id or its short form.

        Returns:
            The record, or None when no record answers to the name.

        """
        parsed = RtsRecordId.parse(name)
        number = parsed.number if isinstance(parsed, RtsRecordId) else RtsRecordId.parse_short(name)
        if not isinstance(number, int):
            return None
        return next(
            (
                rts
                for rts in self.return_to_service
                if isinstance(own := RtsRecordId.parse(rts.id), RtsRecordId)
                and own.number == number
            ),
            None,
        )

    def order_named(self, name: str) -> Order | None:
        """Find the order a name keys: its id, its short form or a retired `ORD-` id (§ 13.3).

        An `ORD-` id keeps its number in the `WO-` or `RO-` sequence its package's kind gives,
        and its slug; an `ORD-` short form two orders share keys neither.

        Returns:
            The order, or None when no one record answers to the name.

        """
        legacy = legacy_order_key(name)
        matches = [order for order in self.orders if _order_answers(order, name, legacy)]
        return matches[0] if len(matches) == 1 else None

    def stored_ids[V](self, fields: Mapping[str, V]) -> dict[str, V | str]:
        """Read every package and order a call names to the ids the store holds them under.

        The fields that name a package (`work_package`, `supplement`), an order (`order`,
        `superseded_by`) or an order's inspection point (`point`, `<order>/...`) each resolve
        an old name to its record (§ 13.3; GHI #1302), so a writer books the stored id. A name
        no record answers is left as given, for the writer's own refusal.

        Returns:
            The fields, each name a record answers replaced by that record's id.

        """
        resolved: dict[str, V | str] = dict(fields)
        for key, value in fields.items():
            if not isinstance(value, str):
                continue
            if key in _PACKAGE_FIELDS and (package := self.package_named(value)) is not None:
                resolved[key] = package.id
            elif key in _ORDER_FIELDS and (order := self.order_named(value)) is not None:
                resolved[key] = order.id
            elif key == "point" and "/" in value:
                named, rest = value.split("/", 1)
                if (order := self.order_named(named)) is not None:
                    resolved[key] = f"{order.id}/{rest}"
        return resolved


#: The fields a `gz wp` call carries that name a package, and those that name an order.
_PACKAGE_FIELDS = frozenset({"work_package", "supplement"})
_ORDER_FIELDS = frozenset({"order", "superseded_by"})


def _order_answers(order: Order, name: str, legacy: tuple[int, str | None] | None) -> bool:
    """Say whether an order answers to a name: its id, its short form or its `ORD-` id."""
    parsed = next(
        (
            parsed
            for parsed in (WoRecordId.parse(order.id), RoRecordId.parse(order.id))
            if isinstance(parsed, WoRecordId | RoRecordId)
        ),
        None,
    )
    if parsed is None:
        return False
    if legacy is None:
        return name in {parsed.text, parsed.short}
    number, slug = legacy
    return parsed.number == number and slug in {None, parsed.slug}


def catalog_json_schemas() -> dict[str, dict[str, Any]]:
    """Project each file model to its committed `src/gzkit/schemas/catalog_<kind>.json`."""
    return {kind: model.model_json_schema() for kind, model in FILE_MODELS.items()}


def _require_files(project_root: Path) -> None:
    """Refuse a catalog missing a file, naming the repair that seeds it.

    Raises:
        RegistryError: A catalog file is absent.

    """
    missing = [
        f"data/{name}"
        for name in CATALOG_FILES.values()
        if not registry_path(project_root, name).is_file()
    ]
    if missing:
        msg = (
            f"The requirements catalog lacks {', '.join(missing)}. Every catalog file is "
            "read together, and a missing one is a tree defect, never an empty store "
            "(GHI #1067). Run `uv run gz init`: its repair mode seeds each absent "
            "data/catalog/ file and overwrites none."
        )
        raise RegistryError(msg)


def load_catalog(project_root: Path) -> Catalog:
    """Read and parse the catalog files through the registry seam.

    Raises `RegistryError` for a file that is missing, naming `gz init`'s repair, or
    not JSON, and Pydantic's `ValidationError` for one that does not match its model.

    Returns:
        The catalog assembled from the eight validated catalog files.

    """
    _require_files(project_root)
    held = {kind: load_registry(project_root, CATALOG_FILES[kind]) for kind in CATALOG_FILES}
    packages = WorkPackagesFile.model_validate(
        held["work_packages"], context={HELD_LEGACY_CONTEXT: HELD_LEGACY_PACKAGE_IDS}
    )
    catalog = Catalog(
        families=FamiliesFile.model_validate(held["families"]).families,
        capabilities=CapabilitiesFile.model_validate(held["capabilities"]).capabilities,
        outcomes=OutcomesFile.model_validate(held["outcomes"]).outcomes,
        reqs=ReqsFile.model_validate(held["reqs"]).reqs,
        externals=ExternalsFile.model_validate(held["externals"]).externals,
        work_packages=packages.work_packages,
        orders=OrdersFile.model_validate(held["orders"]).orders,
        return_to_service=ReturnToServiceFile.model_validate(
            held["return_to_service"]
        ).return_to_service,
    )
    catalog.keep_held(held)
    return catalog


def refused_files(
    project_root: Path, *, broken: Collection[str]
) -> dict[str, PydanticValidationError]:
    """Read each catalog file by its own model, so one refusal hides no other.

    A file in *broken* fails its schema, so its model is not asked: a model reads shapes the
    schema has passed.

    Returns:
        What each refused file's model says, by file kind; empty when every file is read.

    """
    refused = {}
    for kind, model in FILE_MODELS.items():
        if kind in broken:
            continue
        try:
            model.model_validate(
                load_registry(project_root, CATALOG_FILES[kind]),
                context={HELD_LEGACY_CONTEXT: HELD_LEGACY_PACKAGE_IDS},
            )
        except PydanticValidationError as exc:
            refused[kind] = exc
    return refused


class DeliveryEventsFile(BaseModel):
    """`data/catalog/delivery_events.json`: the forward rule's event types and cutover.

    Rulings of 2026-10-22: the nine measured types ("All nine (Rec.)") and the
    cutover as a timestamp held here ("Timestamp in registry (Rec.)"); events
    before it are legacy and never read.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    doc: str = Field(..., alias="_doc", min_length=1, description="What the file is.")
    cutover: AwareDatetime = Field(..., description="Events with a later `ts` are read.")
    event_types: tuple[str, ...] = Field(
        ..., min_length=1, description="The delivery event types the forward rule reads."
    )


def delivery_events_json_schema() -> dict[str, Any]:
    """Project the registry model to its committed `catalog_delivery_events.json` schema."""
    return DeliveryEventsFile.model_json_schema()


def load_delivery_events(project_root: Path) -> DeliveryEventsFile:
    """Read and parse the forward rule's registry through the registry seam."""
    return DeliveryEventsFile.model_validate(load_registry(project_root, DELIVERY_EVENTS_FILE))
