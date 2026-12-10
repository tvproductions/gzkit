"""The return to service store's one writer (the minting's act 4, task 3).

`data/catalog/return_to_service.json` is edited only through `gz mx rts` (contract
§ Rulings of 2026-12-10, act 4 decision 3), and this module is what it calls. Every
write is checked against the rules `gz validate --catalog` reads
(`return_to_service_breaches`) before it reaches the file, and a carry against the
ledger's closures, so a verb can never leave the store in a state the scope refuses.
The carried set only grows.
"""

import json
from typing import TYPE_CHECKING

from gzkit.core.domain.identifiers import RtsRecordId
from gzkit.governance.trust_audits.catalog import return_to_service_breaches
from gzkit.kernel import ValidationErrors
from gzkit.models.catalog import CATALOG_FILES, Catalog, ReturnToServicePackage
from gzkit.registries import load_registry, registry_path

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path


class RtsStoreError(ValueError):
    """A store edit act 4's rulings refuse; nothing was written.

    Carries each breach as a sentence naming its ruling, so the verb can say what failed
    and why.
    """

    def __init__(self, breaches: list[str]) -> None:
        """Hold the breaches."""
        super().__init__(" ".join(breaches))
        self.breaches = breaches


def next_rts_id(catalog: Catalog, slug: str, booked: Iterable[str]) -> str:
    """Return the next `RTS-nnnn-<slug>`: the highest number held or booked, plus one.

    ``booked`` is every RTS id the ledger's history names (`booked_rts_ids`), so a number
    is never reused even if the store has lost its record (requirements model § 2;
    GHI #1351). The sequence starts at `0001` (§ 13.2).

    Returns:
        The id.

    Raises:
        ValueError: A slug the form refuses.

    """
    numbers = [
        held.number
        for rts_id in {*(rts.id for rts in catalog.return_to_service), *booked}
        if isinstance(held := RtsRecordId.parse(rts_id), RtsRecordId)
    ]
    record = RtsRecordId.create(number=max(numbers, default=0) + 1, slug=slug)
    if isinstance(record, ValidationErrors):
        raise ValueError(record.message)  # noqa: TRY004 -- a refused slug, a value fault
    return record.text


def carry_refusals(
    catalog: Catalog, rts_id: str, packages: Iterable[str], closed: set[str]
) -> list[str]:
    """Refuse carrying a package another RTS not closed carries, or into a closed RTS.

    Act 4 decision 3: the carried set is add-only, and a package rides one RTS at a time;
    an RTS closes on its close event (decision 5), after which it takes nothing more.

    Returns:
        Each refusal as a sentence naming its ruling, empty when the carry may proceed.

    """
    ruling = "(contract § Rulings of 2026-12-10, act 4 decision 3)"
    if rts_id in closed:
        return [
            (
                f"{rts_id} has closed; a closed return to service package carries nothing "
                f"more {ruling}."
            )
        ]
    refusals = []
    for package in packages:
        holders = sorted(
            rts.id
            for rts in catalog.return_to_service
            if rts.id != rts_id and package in rts.packages and rts.id not in closed
        )
        if holders:
            refusals.append(
                f"{package} is carried by {', '.join(holders)}, which has not closed; a "
                f"package rides one return to service package at a time {ruling}."
            )
    return refusals


def stage_rts(catalog: Catalog, record: ReturnToServicePackage, project_root: Path) -> Catalog:
    """Return the catalog with the record added or replaced, refusing a breach.

    Returns:
        The catalog as it would read once written.

    Raises:
        RtsStoreError: The edit breaks a rule `gz validate --catalog` reads.

    """
    others = tuple(rts for rts in catalog.return_to_service if rts.id != record.id)
    ordered = tuple(sorted((*others, record), key=lambda rts: int(rts.id.split("-")[1])))
    staged = catalog.model_copy(update={"return_to_service": ordered})
    if breaches := return_to_service_breaches(staged, project_root):
        raise RtsStoreError(breaches)
    return staged


def write_rts(project_root: Path, catalog: Catalog) -> Path:
    """Write the catalog's return to service packages, keeping the file's `_doc` header.

    Returns:
        The path written.

    """
    name = CATALOG_FILES["return_to_service"]
    doc = load_registry(project_root, name)["_doc"]
    records = [record.model_dump(mode="json") for record in catalog.return_to_service]
    path = registry_path(project_root, name)
    text = json.dumps({"_doc": doc, "return_to_service": records}, indent=2, ensure_ascii=False)
    path.write_text(text + "\n", encoding="utf-8")
    return path
