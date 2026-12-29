"""Acceptance on a work package: the contract a package gives the reducer (RO-14 act 5).

Ruling 4 makes acceptance one runtime, and the operator's direction for this act,
verbatim: "we will adapt, as much as possible, the current gz-obpi-pipeline". So a
package supplies what a brief supplies, the contract dictionary the acceptance
modules already read, and proofs, reviews, closures and readiness run unchanged.

A work package's obligations are its frozen REQs at their frozen revisions, less
any a `departure` exit moved out (ruling 12). A repair package runs no acceptance of
its own: its run is its orders' (RP-12 ruling 44), and a carried issue is never an
obligation (RP-12 ruling 64). An order's are its own frozen REQs, less those a
`departure` exit on the order moved out, and its records are kept under the order's
id (RP-12 ruling 60). Neither has the `@covers` scan the legacy grammar has, so their
proofs bind through the mutation sweep: the named tests must kill the named mutants.

Mode contract: a read of the catalog and the ledger, on at the operational condition
and at both standby levels. It reads no marker; the refusals it raises are the
acceptance gate's, whose contract is in the RO-14 specification.
"""

import re
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, ConfigDict, Field

from gzkit.models.catalog import ORDER_ID_PATTERN, REQ_ID_PATTERN, is_package_id
from gzkit.order_ledger import order_baseline, order_rows, order_state
from gzkit.work_package_ledger import frozen_baseline, package_rows, work_package_state

if TYPE_CHECKING:
    from gzkit.ledger import Ledger
    from gzkit.models.catalog import Catalog, WorkPackage

STORE_PATH = "data/catalog/work_packages.json"
ORDER_STORE_PATH = "data/catalog/orders.json"
_ACCEPTABLE_STATES = frozenset({"commenced", "accepted", "closed"})
#: A frozen repair order's acceptance opens for its inspections alone, the hanging
#: point preceding commencement (RP-12 rulings 243 and 248).
_INSPECTABLE_STATES = _ACCEPTABLE_STATES | {"frozen"}


class PackageContract(BaseModel):
    """What a package gives acceptance in place of a brief."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    contract: dict[str, Any] = Field(..., description="The acceptance contract dictionary")


def is_work_package_id(identifier: str) -> bool:
    """Say whether an acceptance id names a work package.

    Returns:
        True for `WP-nnnn-<slug>`, `RP-nnnn-<slug>` or a package id the store holds from
        before the identifier module.

    """
    return is_package_id(identifier)


def is_order_id(identifier: str) -> bool:
    """Say whether an acceptance id names an order (RP-12 ruling 60).

    Returns:
        True for `WO-nnnn-<slug>` or `RO-nnnn-<slug>`.

    """
    return re.fullmatch(ORDER_ID_PATTERN, identifier) is not None


def is_work_id(identifier: str) -> bool:
    """Say whether an acceptance id names a package or an order, never an OBPI.

    Returns:
        True for `RP-/WP-nnnn-<slug>` and `RO-/WO-nnnn-<slug>`.

    """
    return is_work_package_id(identifier) or is_order_id(identifier)


def binds_by_mutation(obligation_id: str) -> bool:
    """Say whether an obligation is a catalog REQ, which no `@covers` scan binds to a test.

    The name predates the operator's ruling of 2026-12-29: no mutant is run for a proof.

    Returns:
        True for a catalog REQ, `REQ-nnnn-<slug>`.

    """
    return re.fullmatch(REQ_ID_PATTERN, obligation_id) is not None


def departed_reqs(ledger: Ledger, work_id: str) -> set[str]:
    """Read the REQs a `departure` exit moved out of the package or order (ruling 12).

    An order's exits are its own, as its block is (RP-12 ruling 59).

    Returns:
        Those REQ ids, which the package or order no longer owes.

    """
    reader = order_rows if is_order_id(work_id) else package_rows
    return {
        str(row.extra["req"])
        for row in reader(ledger, "work_package_unblocked", work_id)
        if row.extra.get("exit_taken") == "departure" and row.extra.get("req")
    }


def _delivery_requirements(
    catalog: Catalog, ledger: Ledger, package: WorkPackage
) -> list[dict[str, Any]]:
    held = {req.id: req for req in catalog.reqs}
    requirements = []
    departed = departed_reqs(ledger, package.id)
    for req_id, revision in sorted(frozen_baseline(ledger, package.id).items()):
        if req_id in departed:
            continue
        req = held.get(req_id)
        if req is None or req.revision != revision:
            msg = f"{req_id} is no longer at the frozen revision {revision}."
            raise ValueError(msg)
        requirements.append(
            {
                "id": req.id,
                "kind": req.kind,
                "statement": req.statement,
                "criteria": [item.model_dump(mode="json") for item in req.criteria],
            }
        )
    return requirements


def _baseline_requirements(
    catalog: Catalog, baseline: dict[str, int], departed: set[str]
) -> list[dict[str, Any]]:
    """Read a frozen baseline as acceptance obligations, at the revisions frozen.

    Returns:
        One requirement per baseline REQ a departure did not move out.

    Raises:
        ValueError: A REQ is no longer at its frozen revision.

    """
    held = {req.id: req for req in catalog.reqs}
    requirements = []
    for req_id, revision in sorted(baseline.items()):
        if req_id in departed:
            continue
        req = held.get(req_id)
        if req is None or req.revision != revision:
            msg = f"{req_id} is no longer at the frozen revision {revision}."
            raise ValueError(msg)
        requirements.append(
            {
                "id": req.id,
                "kind": req.kind,
                "statement": req.statement,
                "criteria": [item.model_dump(mode="json") for item in req.criteria],
            }
        )
    return requirements


def order_contract(catalog: Catalog, ledger: Ledger, order_id: str) -> PackageContract:
    """Build the acceptance contract of a commenced order (RP-12 ruling 60).

    A frozen repair order's contract is built too, for its inspections alone (ruling 248).

    Returns:
        The contract: the order's record and its frozen REQs at their revisions.

    Raises:
        ValueError: The order is unknown, not commenced, or owes no obligation.

    """
    order = next((item for item in catalog.orders if item.id == order_id), None)
    if order is None:
        msg = f"Order {order_id!r} is not in {ORDER_STORE_PATH}."
        raise ValueError(msg)
    state = order_state(ledger, order.id)
    repair = any(
        held.id == order.work_package and held.kind == "repair" for held in catalog.work_packages
    )
    if state not in (_INSPECTABLE_STATES if repair else _ACCEPTABLE_STATES):
        msg = f"Order {order.id} is {state or 'not opened'}, not commenced."
        raise ValueError(msg)
    baseline = order_baseline(ledger, order.id)
    requirements = _baseline_requirements(catalog, baseline, departed_reqs(ledger, order.id))
    if not requirements:
        msg = f"Order {order.id} holds no acceptance obligation."
        raise ValueError(msg)
    return PackageContract(
        contract={
            "brief": ORDER_STORE_PATH,
            "authority": f"{ORDER_STORE_PATH}#{order.id}",
            "id": order.id,
            "record": order.model_dump(mode="json"),
            "requirements": requirements,
        }
    )


def inspections_only(ledger: Ledger, work_id: str) -> bool:
    """Say whether acceptance on *work_id* admits its inspections alone (RP-12 ruling 248).

    Returns:
        True for a frozen order, whose acceptance opens only for an (I) review.

    """
    return is_order_id(work_id) and order_state(ledger, work_id) == "frozen"


def run_contract(catalog: Catalog, ledger: Ledger, work_id: str) -> PackageContract:
    """Build the acceptance contract of a package or an order.

    Returns:
        The contract.

    """
    if is_order_id(work_id):
        return order_contract(catalog, ledger, work_id)
    return package_contract(catalog, ledger, work_id)


def package_contract(catalog: Catalog, ledger: Ledger, work_package: str) -> PackageContract:
    """Build the acceptance contract of a commenced package.

    The contract holds the whole record but its evidence, as a brief's contract
    holds every normative section: appending objective quality evidence must not
    make a review stale, and any other edit must.

    Returns:
        The contract.

    Raises:
        ValueError: The package is unknown, a repair package, not commenced, or holds no
            obligation.

    """
    package = next((item for item in catalog.work_packages if item.id == work_package), None)
    if package is None:
        msg = f"Work package {work_package!r} is not in {STORE_PATH}."
        raise ValueError(msg)
    if package.kind == "repair":
        msg = (
            f"{package.id} is a repair package; acceptance runs on each of its orders, "
            "`uv run gz wp acceptance <order-id>` (RP-12 rulings 44, 60 and 64)."
        )
        raise ValueError(msg)
    state = work_package_state(ledger, package.id)
    if state not in _ACCEPTABLE_STATES:
        msg = f"Work package {package.id} is {state or 'not initiated'}, not commenced."
        raise ValueError(msg)
    requirements = _delivery_requirements(catalog, ledger, package)
    if not requirements:
        msg = f"Work package {package.id} holds no acceptance obligation."
        raise ValueError(msg)
    return PackageContract(
        contract={
            "brief": STORE_PATH,
            "authority": f"{STORE_PATH}#{package.id}",
            "id": package.id,
            "record": package.model_dump(mode="json", exclude={"oqe"}),
            "requirements": requirements,
        }
    )
