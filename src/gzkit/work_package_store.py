"""The work-package store's one writer (drydock RO-5 tranche 2).

`data/catalog/work_packages.json` is edited only through `gz` verbs (RO-5 ruling
3), and this module is what they call. Every write is checked against the same
rules `gz validate --catalog` reads (`work_package_findings`) before it reaches
the file, so a verb can never leave the store in a state the scope refuses.
"""

import json
from typing import TYPE_CHECKING, Literal

from gzkit.governance.trust_audits.catalog import work_package_findings
from gzkit.kernel import ValidationErrors
from gzkit.models.catalog import CATALOG_FILES, PACKAGE_ID_KINDS, Catalog, WorkPackage
from gzkit.registries import load_registry, registry_path

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path


class WorkPackageStoreError(ValueError):
    """A store edit the RO-5 rulings refuse; nothing was written."""


#: The first number each kind mints before the minting: `RP-0000` to `RP-0015` are the
#: drydock's packages and `WP-0001` is `RP-0009`'s alias, never reused (requirements model
#: § 13.3; contract § Rulings of 2026-12-07, operator "A").
MINT_FLOORS: dict[str, int] = {"delivery": 2, "repair": 16}


def next_id(
    catalog: Catalog, slug: str, kind: Literal["delivery", "repair"], booked: Iterable[str]
) -> str:
    """Return the next id in ``kind``'s own sequence: its highest number plus one, at its floor.

    Each kind is its own sequence in its own prefix, `WP-` or `RP-` (requirements model
    § 13.2, W29, W30). A held legacy id holds no number of either sequence; the floors keep
    every number § 13.3 holds. ``booked`` is every package id the ledger's history names
    (`booked_work_package_ids`), so a number is never reused even if the store has lost its
    record or the row naming it was voided (GHI #1351; RO-5 ruling 6).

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


def _replaced(catalog: Catalog, package: WorkPackage) -> Catalog:
    others = tuple(wp for wp in catalog.work_packages if wp.id != package.id)
    ordered = sorted((*others, package), key=lambda wp: int(wp.id.split("-")[1]))
    return catalog.model_copy(update={"work_packages": tuple(ordered)})


def stage(catalog: Catalog, package: WorkPackage) -> Catalog:
    """Return the catalog with the package added or replaced, refusing a breach.

    Returns:
        The catalog as it would read once written.

    Raises:
        WorkPackageStoreError: The edit breaks a rule `gz validate --catalog` reads.

    """
    staged = _replaced(catalog, package)
    findings = work_package_findings(staged)
    if findings:
        raise WorkPackageStoreError(" ".join(finding.message for finding in findings))
    return staged


def write(project_root: Path, catalog: Catalog) -> Path:
    """Write the catalog's work packages, keeping the file's `_doc` header.

    Returns:
        The path written.

    """
    name = CATALOG_FILES["work_packages"]
    doc = load_registry(project_root, name)["_doc"]
    packages = [package.model_dump(mode="json") for package in catalog.work_packages]
    path = registry_path(project_root, name)
    text = json.dumps({"_doc": doc, "work_packages": packages}, indent=2, ensure_ascii=False)
    path.write_text(text + "\n", encoding="utf-8")
    return path
