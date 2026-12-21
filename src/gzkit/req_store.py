"""The requirement store's minting and staging (RP-12 O2 task 2; RP-11 Path 1).

`data/catalog/reqs.json` holds both specializations in one `REQ-nnnn-<slug>` sequence
(RP-12 ruling 45; requirements model § 13.2). `gz wp req new` mints and stages repair
requirements through this module (ruling 48) and `gz catalog admit` mints catalog ones;
both write record by record through `gzkit.models.catalog_store` inside the ledger's lock.
Every write is checked against the rules `gz validate --catalog` reads (`req_breaches`)
before it reaches the file, and the store only grows: a change to an obligation is a new
REQ carrying `supersedes` (ruling 31).
"""

from typing import TYPE_CHECKING

from gzkit.core.domain.identifiers import ReqRecordId
from gzkit.governance.trust_audits.catalog import req_breaches
from gzkit.kernel import ValidationErrors

if TYPE_CHECKING:
    from gzkit.models.catalog import Catalog, RepairReq


class ReqStoreError(ValueError):
    """A requirement edit RP-12's rulings refuse; nothing was written.

    Carries each breach as a sentence naming its ruling.
    """

    def __init__(self, breaches: list[str], *, in_store: bool = False) -> None:
        """Hold the breaches, and whether the store broke its rules before this edit."""
        super().__init__(" ".join(breaches))
        self.breaches = breaches
        self.in_store = in_store


def next_req_id(catalog: Catalog, booked: set[str], slug: str) -> str:
    """Return the next id in the one sequence (requirements model § 2, § 13.2).

    ``booked`` holds the REQ ids the ledger names, so an id removed from the file is
    never minted again (`booked_req_ids`). The slug is the caller's, frozen at minting (W17).

    Returns:
        `REQ-nnnn-<slug>`, numbered past every REQ of either specialization and every
        booked id.

    Raises:
        ValueError: A slug the form refuses; the verb checks the slug first.

    """
    numbers = [
        held.number
        for req_id in {req.id for req in catalog.reqs} | booked
        if isinstance(held := ReqRecordId.parse(req_id), ReqRecordId)
    ]
    record = ReqRecordId.create(number=max(numbers, default=0) + 1, slug=slug)
    if isinstance(record, ValidationErrors):
        raise ValueError(record.message)  # noqa: TRY004 -- a refused slug, a value fault
    return record.text


def stage_repair_req(catalog: Catalog, req: RepairReq) -> Catalog:
    """Return the catalog with the repair REQ added, refusing a breach.

    Returns:
        The catalog as it would read once written.

    Raises:
        ReqStoreError: The store breaks its rules already, the REQ's id is held, or
            the edit breaks a rule `gz validate --catalog` reads.

    """
    if existing := req_breaches(catalog):
        raise ReqStoreError(existing, in_store=True)
    if any(held.id == req.id for held in catalog.reqs):
        raise ReqStoreError([f"{req.id} is in the store already; an id is never reused."])
    staged = catalog.model_copy(update={"reqs": (*catalog.reqs, req)})
    if breaches := req_breaches(staged):
        raise ReqStoreError(breaches)
    return staged
