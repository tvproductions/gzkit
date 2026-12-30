"""The work-package store's one writer (RP-0005).

`data/catalog/work_packages.json` is edited only through `gz` verbs, and this module is
what they call. Every write is checked against the same rules `gz validate --catalog`
reads (`work_package_findings`) before it reaches the file, so a verb can never leave
the store in a state the scope refuses.
"""

from typing import TYPE_CHECKING, Literal, NamedTuple

from gzkit.catalog_fingerprint import save_store, write_store
from gzkit.core.domain.identifiers import DRYDOCK_PACKAGE_NUMBERS, package_short
from gzkit.governance.trust_audits.catalog import work_package_findings
from gzkit.kernel import ValidationErrors
from gzkit.models.catalog import CATALOG_FILES, PACKAGE_ID_KINDS, Catalog, WorkPackage
from gzkit.registries import registry_path

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from pydantic import BaseModel

    from gzkit.ledger import Ledger


class HeldSave(NamedTuple):
    """The ledger as read under a lock the caller holds, and the rows it will book."""

    reading: Ledger
    rows: list[BaseModel]


class WorkPackageStoreError(ValueError):
    """A store edit the RP-0005 rulings refuse; nothing was written."""


#: The first number each kind mints before the minting: `RP-0000` to `RP-0015` are the
#: drydock's packages and `WP-0001` is `RP-0009`'s alias, never reused (requirements model
#: § 13.3; contract § Rulings of 2026-12-07, operator "A").
MINT_FLOORS: dict[str, int] = {"work": 2, "repair": 16}


def next_id(
    catalog: Catalog, slug: str, kind: Literal["work", "repair"], booked: Iterable[str]
) -> str:
    """Return the next id in ``kind``'s own sequence: its highest number plus one, at its floor.

    Each kind is its own sequence in its own prefix, `WP-` or `RP-` (requirements model
    § 13.2). A held legacy id holds no number of either sequence; the floors keep
    every number § 13.3 holds. ``booked`` is every package id the ledger's history names
    (`booked_work_package_ids`), so a number is never reused even if the store has lost its
    record or the row naming it was voided (GHI #1351).

    Returns:
        `WP-nnnn-<slug>` or `RP-nnnn-<slug>`, numbered past every package of its kind the
        store holds or the ledger names.

    Raises:
        ValueError: A slug the kind's form refuses; the verb checks the record first.

    """
    id_kind = PACKAGE_ID_KINDS[kind]
    numbers = [
        held.number
        for package_id in {*(package.id for package in catalog.work_packages), *booked}
        if isinstance(held := id_kind.parse(package_id), id_kind)
    ]
    number = max(MINT_FLOORS[kind], max(numbers, default=0) + 1)
    record = id_kind.create(number=number, slug=slug)
    if isinstance(record, ValidationErrors):
        raise ValueError(record.message)  # noqa: TRY004 -- a refused slug, a value fault
    return record.text


def held_id(catalog: Catalog, slug: str, number: int, booked: Iterable[str]) -> str:
    """Return a held repair package's id at ``number``, a number § 13.3 holds that nothing names.

    The drydock's packages keep their numbers, `RP-0000` to `RP-0015`: a held number is written
    once, by the minting, never by the sequence (requirements model § 13.2 and § 13.3; operator,
    2026-12-09, "A"). ``booked`` is every package id the ledger's history names, and a held
    legacy id keys the number it becomes, so `WP-01-astral-toolchain` holds 9.

    Returns:
        `RP-nnnn-<slug>` at ``number``.

    Raises:
        WorkPackageStoreError: The number is not held, or a stored record or a ledger row
            already names it; nothing is written.
        ValueError: A slug the kind's form refuses.

    """
    kind = PACKAGE_ID_KINDS["repair"]
    if number not in DRYDOCK_PACKAGE_NUMBERS:
        msg = (
            f"{number} is not a number the requirements model § 13.3 holds; `--number` takes 0 "
            "to 15, the drydock's packages, and any other repair package takes the next number "
            "of its sequence (omit --number)."
        )
        raise WorkPackageStoreError(msg)
    short = kind.short_of(number)
    named = sorted(
        {
            package_id
            for package_id in {*(wp.id for wp in catalog.work_packages), *booked}
            if package_short(package_id) == short
        }
    )
    if named:
        msg = (
            f"{short} is already named by {', '.join(named)}; a number is never written twice "
            "(requirements model § 13.2). Read it with `uv run gz wp show " + short + "`."
        )
        raise WorkPackageStoreError(msg)
    record = kind.create(number=number, slug=slug)
    if isinstance(record, ValidationErrors):
        raise ValueError(record.message)  # noqa: TRY004 -- a refused slug, a value fault
    return record.text


def _replaced(catalog: Catalog, package: WorkPackage) -> Catalog:
    others = tuple(wp for wp in catalog.work_packages if wp.id != package.id)
    ordered = sorted((*others, package), key=lambda wp: int(wp.id.split("-")[1]))
    return catalog.model_copy(update={"work_packages": tuple(ordered)})


def stage(catalog: Catalog, package: WorkPackage, issueless: frozenset[str]) -> Catalog:
    """Return the catalog with the package added or replaced, refusing a breach.

    ``issueless`` is the held packages the baseline lets stand with no issue
    (`held_issueless`). It has no default: a writer that left it out judged every held
    package against an empty baseline and refused every write (GHI #1442).

    Returns:
        The catalog as it would read once written.

    Raises:
        WorkPackageStoreError: The edit breaks a rule `gz validate --catalog` reads.

    """
    staged = _replaced(catalog, package)
    findings = work_package_findings(staged, issueless)
    if findings:
        raise WorkPackageStoreError(" ".join(finding.message for finding in findings))
    return staged


def write(project_root: Path, catalog: Catalog, saved: HeldSave | None = None) -> Path:
    """Write the catalog's work packages, keeping its `_doc`, and book its fingerprints.

    ``saved`` is given by a caller that holds the ledger's lock already: the row is added to
    its rows, for the caller to book.

    Returns:
        The path written.

    """
    packages = [package.model_dump(mode="json") for package in catalog.work_packages]
    if saved is None:
        save_store(project_root, "work_packages", packages)
    else:
        saved.rows.append(write_store(project_root, "work_packages", packages, saved.reading))
    return registry_path(project_root, CATALOG_FILES["work_packages"])
