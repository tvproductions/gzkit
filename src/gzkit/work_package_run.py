"""The run of a work package: dispatch, block and unblock (drydock RO-14 tranche 1).

`docs/governance/harbor-ro14-obpi-forward-migration.md`: one runtime, the
package's `kind` selecting the procedure (ruling 4). This module is GHI #1200's
repair: the bound the pipeline only declared is held here, on the production
path, from `work_package_dispatched` rows.

The bound counts against a frozen subject, never a free label (ruling 14): a
REQ of the package's or the order's baseline. A repair package's run is its orders'
(RP-12 ruling 44), so its dispatch, block and unblock name the order, and a carried
issue is never a subject (RP-12 ruling 64).
The count follows the requirement across packages (ruling 15) and at every counter:
a raised `revision` is an editorial clarification and resets no count (REQ-0024), so
a new package starts where the last one stopped. Past the bound new work is a REQ
that supersedes it, whose count starts clean (RP-12 rulings 83 and 89). A subject's
first dispatch is free, a review anywhere in its package arms it, and each later
implementing dispatch is a fix cycle (ruling 16). The cycle past
`MAX_REVIEW_FIX_CYCLES` is refused whatever was ruled (ruling 6).

An unblock must name an exit when its block found a subject newly at the bound
(ruling 12). A hold stops only those subjects (ruling 17) and leaves them open to
a later exit; `terminate` is the full stop. `reopen` is usable once per
requirement, across packages, and stops the package, as `terminate` does. The exits
name the act and do not perform
it: `gz wp change` records a departure before the unblock, and the close follows. A
`reopen` needs its act on record since the stop too (REQ-0026): for a catalog
requirement a `gz catalog reopen` naming it, for a repair one a requirement that
supersedes it.

A run's position is replayed from those same rows (the specification's ruling
18), so the row that books a dispatch is the row that records the boundary and
no cache stands in front of it (GHI #1203, #1208). A package's run is in flight
from commencement until it closes, and `gz wp runs` reads every one.

Mode contract: the bound and the exits are on at the operational condition and
at both standby levels. They read no marker: a repair loop under safe mode is
the case they exist for. Their self-test is `ledger_producer_probe`. The position
is a read of the ledger and refuses nothing, so it is on at all three.
"""

import re
import secrets
from datetime import UTC, datetime
from functools import cache
from itertools import starmap
from pathlib import PurePosixPath, PureWindowsPath
from typing import TYPE_CHECKING, NamedTuple, NoReturn, Protocol, cast, get_args

from pydantic import BaseModel, ConfigDict, Field

from gzkit.acceptance import BuyBack
from gzkit.attestor import OperatorActRefusal, OperatorMark, operator_mark, stamped_act_refusal
from gzkit.catalog_ledger import (
    catalog_forms,
    form_gaps,
    reopened_since,
    successors_started_since,
    unfinished_starts,
    unwritten_successors,
)
from gzkit.core.domain.identifiers import DispatchId, same_package
from gzkit.events import (
    ANSWER_EVIDENCE,
    DISPATCH_ID_PATTERN,
    ESCALATED_ANSWERS,
    EVIDENCE,
    STOP_ANSWERS,
    DiscrepancyClearedEvent,
    DispatchClaimedEvent,
    DispatchEndedEvent,
    DispatchOver,
    DispatchVoidedEvent,
    StopAnswer,
    StopTrigger,
    WorkPackageBlockedEvent,
    WorkPackageDispatchedEvent,
    WorkPackageExit,
    WorkPackageUnblockedEvent,
    stop_route,
)
from gzkit.governance.trust_audits.catalog import booked_form_findings
from gzkit.models.catalog import RepairReq
from gzkit.mx.inspection_points import BookedReview, booked_review
from gzkit.mx.record_rows import open_inspector_lines
from gzkit.mx.tag_rows import tag_issues
from gzkit.order_ledger import (
    STOPPING_EXITS,
    holds_paused_carry,
    order_baseline,
    order_rows,
    order_state,
)
from gzkit.pipeline_dispatch import MAX_REVIEW_FIX_CYCLES
from gzkit.work_package_ledger import (
    OPERATOR_WORDS_FLAGS,
    Hold,
    WorkPackageLedgerError,
    frozen_baseline,
    hold_refusal,
    is_held,
    package_rows,
    remedies_restoration,
    remedies_rework,
    remedies_tag_clear,
    standing_stop,
    work_package_state,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Mapping

    from gzkit.ledger import Ledger, LedgerEvent
    from gzkit.models.catalog import Catalog, Order, WorkPackage

IMPLEMENTER = "Implementer"
SINGLE_DRIVER = "SingleDriver"
REPAIR = "Repair"
RESTORATION = "Restoration"
#: The inspector's role (RP-12 ruling 236): a role a dispatch record can carry, never one
#: `gz wp dispatch` takes, so it stands outside ROLES; the coordinator dispatches no
#: inspector (A5, refusal 3), and a QAI dispatch is minted only against an owed (I) point
#: by `gz wp inspect` (rulings 237 and 245, `gzkit.mx.inspection`).
QAI = "QAI"
# The closed set of roles widened by Repair and Restoration, the craftsman's two
# positions (RP-12 ruling 109, operator, 2026-11-16).
ROLES: tuple[str, ...] = (
    IMPLEMENTER,
    "SpecReviewer",
    "QualityReviewer",
    SINGLE_DRIVER,
    REPAIR,
    RESTORATION,
)
EXITS: tuple[str, ...] = get_args(WorkPackageExit)
#: The roles that perform maintenance on an order (rulings 175 and 207): they book
#: its entries, record its finds and stop it.
PERFORMERS: tuple[str, ...] = (IMPLEMENTER, SINGLE_DRIVER, RESTORATION)
#: The triggers a performer's stamped call raises on its own order (ruling 207).
PERFORMER_TRIGGERS: frozenset[StopTrigger] = frozenset(
    {"unclear-procedure", "rework", "out-of-specification", "destructive", "scope-change"}
)
#: The triggers the coordinator's unstamped call raises: a performer's and the operator's
#: decision owed (rulings 207 and 209).
_OPERATOR_DECISION: frozenset[StopTrigger] = frozenset({"operator-decision"})
COORDINATOR_TRIGGERS: frozenset[StopTrigger] = PERFORMER_TRIGGERS | _OPERATOR_DECISION
#: The positions whose stops wait on an order not yet built (ruling 207).
_UNBUILT_TRIGGERS: dict[str, str] = {
    "surveillance-hold": "O8 builds the surveillant's position (RP-12 ruling 24)",
}
#: The stops only an import books, never `gz wp block` (RP-12 rulings 252 and 257): the
#: inspector's deficiency, booked from the refuted (I) review's bound QAI dispatch.
_IMPORTED_TRIGGERS: frozenset[StopTrigger] = frozenset({"inspector-deficiency"})
#: The import of a refuted (I) review, the inspector's stops' one booking (rulings 252, 257).
REVIEW_IMPORT = "uv run gz wp acceptance <order-id> review --receipt <arb-run-id>"
_IMPLEMENTING = frozenset({IMPLEMENTER, SINGLE_DRIVER})
_REVIEWING = frozenset({"SpecReviewer", "QualityReviewer"})
_CRAFTSMAN = frozenset({REPAIR, RESTORATION})
_REQ_EXITS = frozenset({"reopen", "departure"})
_IN_FLIGHT = frozenset({"commenced", "accepted"})
# A Repair dispatch is booked on a frozen order (RP-12 ruling 108), so ruling 40's
# guard reads a frozen order's dispatch as open too.
_ORDER_DISPATCH_OPEN = _IN_FLIGHT | {"frozen"}
_DISPATCHED = "work_package_dispatched"
_CLAIMED = "dispatch_claimed"
_VOIDED = "dispatch_voided"
_ENDED = "dispatch_ended"
DISPATCH_LINE_PREFIX = "GZKIT-DISPATCH: "
_DISPATCH_LINE = re.compile(
    rf"^{re.escape(DISPATCH_LINE_PREFIX)}({DISPATCH_ID_PATTERN})\s*$", re.MULTILINE
)
_HISTORY_EVENTS = frozenset(
    {
        "work_package_transitioned",
        "work_package_changed",
        "work_package_issue_closed",
        _DISPATCHED,
        "work_package_blocked",
        "work_package_unblocked",
    }
)


class DispatchRequest(BaseModel):
    """One requested `work_package_dispatched` record."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    work_package: str = Field(..., description="The work package's id")
    role: str = Field(..., description="The role dispatched, one of ROLES")
    model: str = Field(..., description="The model tier")
    req: str | None = Field(None, description="The frozen REQ dispatched against")
    reason: str | None = Field(None, description="Why the run is single-driver")
    root: str = Field(..., description="The absolute project root the dispatch is for")
    order: str | None = Field(None, description="The order dispatched on (RP-12 ruling 57)")


class DispatchRecord(BaseModel):
    """What the ledger says one dispatch may do (RP-12 ruling 1)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    dispatch_id: str = Field(..., description="The id the runtime minted")
    work_package: str = Field(..., description="The work package's id")
    role: str = Field(..., description="The position dispatched")
    subject: str = Field(..., description="The subject dispatched against")
    intended_root: str = Field(..., description="The absolute project root the dispatch is for")
    order: str | None = Field(
        None, description="The order dispatched on, None for a package's dispatch (ruling 57)"
    )


class BlockRequest(BaseModel):
    """One requested `work_package_blocked` record, a stop (RP-12 rulings 12 and 206)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    work_package: str = Field(..., description="The work package's id")
    reason: str = Field(..., description="Why the package cannot proceed")
    next_action: str = Field(..., description="The decision the stop's resolver owes")
    trigger: StopTrigger = Field(..., description="The stop's trigger (RP-12 ruling 206)")
    order: str | None = Field(None, description="The order held alone (RP-12 ruling 59)")
    dispatch: str | None = Field(
        None, description="The performer stopping its own order, its stamped id (ruling 207)"
    )
    surface: str | None = Field(
        None, description="The surface a tag discrepancy holds, the tag clear's (ruling 137)"
    )


class UnblockRequest(BaseModel):
    """One requested `work_package_unblocked` record, a stop's resolution (RP-12 ruling 13)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    work_package: str = Field(..., description="The work package's id")
    answer: str | None = Field(
        None, description="One answer from the closed list; the operator's decision's by default"
    )
    lift: bool = Field(
        default=False, description="The operator's lift, no resolution (rulings 222, 223)"
    )
    operator_text: str | None = Field(None, description="The operator's words, verbatim (225)")
    attestor: str | None = Field(None, description="Who ruled, the operator (ruling 225)")
    exit_taken: str | None = Field(None, description="The exit named at the bound")
    req: str | None = Field(None, description="The requirement a reopen or departure names")
    order: str | None = Field(None, description="The order unblocked (RP-12 ruling 59)")
    commit: str | None = Field(None, description="The pen-and-ink change's commit (ruling 217)")
    entries: tuple[str, ...] = Field((), description="The rework's entries (rulings 13, 215)")
    tags: tuple[str, ...] = Field((), description="The tags that correct it (ruling 215)")
    departure: str | None = Field(None, description="The accepted departure's id (ruling 13)")
    review: str | None = Field(None, description="The buy-back's accepted (I) review (253, 254)")


class CommitRead(BaseModel):
    """One commit as git reads it, the pen-and-ink change's evidence (RP-12 ruling 217)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    sha: str = Field(..., description="The commit's full id")
    committed_at: str = Field(..., description="Its committer date, ISO 8601 with an offset")
    on_head: bool = Field(..., description="Whether it is an ancestor of HEAD, HEAD included")
    paths: tuple[str, ...] = Field(..., description="The paths it touches, forward-slashed")


class CommitReader(Protocol):
    """The port git is read through for a pen-and-ink change (RP-12 ruling 217).

    A git that cannot be read raises `gzkit.mx.git_commits.CommitsUnreadableError`, never
    reads as no commit (ruling 193).
    """

    def read(self, ref: str) -> CommitRead | None:
        """Read one commit, or None when the repository holds no commit by that ref."""
        ...


class CommitReaderNotWiredError(RuntimeError):
    """An answer that reads git was given no `CommitReader`: a wiring fault, not a refusal."""


class RunPosition(BaseModel):
    """What the ledger says a run in flight has reached."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    work_package: str = Field(..., description="The work package's id")
    kind: str = Field(..., description="work or repair, which selects the procedure")
    state: str = Field(
        ..., description="The lifecycle state: commenced or accepted, or an order's frozen"
    )
    blocked: bool = Field(..., description="Whether the package awaits the operator")
    event: str = Field(..., description="The run's last ledger event")
    move: str = Field(..., description="What that event recorded")
    at: str = Field(..., description="When that event was recorded")
    subject: str | None = Field(None, description="The subject last dispatched against")
    order: str | None = Field(None, description="The order whose run this is (RP-12 ruling 57)")


def _refuse(message: str) -> NoReturn:
    raise WorkPackageLedgerError(message)


def _package(catalog: Catalog, work_package: str) -> WorkPackage:
    held = next((wp for wp in catalog.work_packages if wp.id == work_package), None)
    if held is None:
        _refuse(f"Work package {work_package!r} is not in data/catalog/work_packages.json.")
    return held


def package_history(ledger: Ledger, work_package: str) -> list[LedgerEvent]:
    """Read every lifecycle, change and run row of one package.

    Returns:
        The rows in ledger order.

    """
    return [
        row
        for row in ledger.query()
        if row.event in _HISTORY_EVENTS
        and same_package(row.extra.get("work_package"), work_package)
    ]


def history_move(row: LedgerEvent) -> str:
    """Say what one row of a package's history recorded.

    Returns:
        A dispatch's role and subject, `lifted` for the operator's lift so a reader
        tells it from a resolution (RP-12 ruling 222), or the row's own state, rung,
        exit or reason.

    """
    held = row.extra
    if row.event == _DISPATCHED:
        return f"{held['role']} {held['subject']}"
    if row.event == "work_package_unblocked" and held.get("lift"):
        return "lifted"
    named = (
        held.get("to_state")
        or held.get("rung")
        or held.get("exit_taken")
        or held.get("answer")
        or held.get("reason")
    )
    if named:
        return str(named)
    return f"#{held['issue']}" if held.get("issue") else "cleared"


def run_position(catalog: Catalog, ledger: Ledger, work_package: str) -> RunPosition | None:
    """Replay what a package's run has reached from its ledger rows alone.

    Returns:
        The position, or None when the package has no run in flight.

    """
    package = _package(catalog, work_package)
    state = work_package_state(ledger, package.id)
    if state not in _IN_FLIGHT:
        return None
    history = package_history(ledger, package.id)
    last = history[-1]
    dispatches = [row for row in history if row.event == _DISPATCHED]
    return RunPosition(
        work_package=package.id,
        kind=package.kind,
        state=state,
        blocked=is_held(ledger, package.id),
        event=last.event,
        move=history_move(last),
        at=last.ts,
        subject=str(dispatches[-1].extra["subject"]) if dispatches else None,
    )


def _order_history(ledger: Ledger, order: str) -> list[LedgerEvent]:
    """Read one order's lifecycle and run rows, in ledger order.

    Returns:
        Its `order_transitioned` rows and the dispatches, blocks and unblocks naming it.

    """
    kinds = {"order_transitioned", _DISPATCHED, "work_package_blocked", "work_package_unblocked"}
    return [row for row in ledger.query() if row.event in kinds and row.extra.get("order") == order]


def _holds_live_dispatch(ledger: Ledger, history: list[LedgerEvent]) -> bool:
    """Whether an order's rows hold a dispatch booked and not voided (rulings 42, 136).

    Returns:
        True when at least one dispatch row's id is not voided.

    """
    voided = _voided(ledger)
    return any(
        row.extra.get("dispatch_id") not in voided
        for row in history
        if row.event == _DISPATCHED and row.extra.get("dispatch_id")
    )


def order_run_position(catalog: Catalog, ledger: Ledger, order: Order) -> RunPosition | None:
    """Replay what an order's run has reached, as a package's is (RP-12 ruling 57).

    A frozen order is in flight while it holds a live dispatch, booked and not
    voided, as ruling 134's guard reads it open (RP-12 ruling 136).

    Returns:
        The position, or None when the order is neither commenced, accepted, nor
        frozen with a live dispatch.

    """
    state = order_state(ledger, order.id)
    history = _order_history(ledger, order.id)
    if state not in _IN_FLIGHT and not (
        state == "frozen" and _holds_live_dispatch(ledger, history)
    ):
        return None
    last = history[-1]
    dispatches = [row for row in history if row.event == _DISPATCHED]
    return RunPosition(
        work_package=order.work_package,
        order=order.id,
        kind=_package(catalog, order.work_package).kind,
        state=state,
        blocked=is_held(ledger, order.work_package, order.id),
        event=last.event,
        move=history_move(last),
        at=last.ts,
        subject=str(dispatches[-1].extra["subject"]) if dispatches else None,
    )


def run_positions(catalog: Catalog, ledger: Ledger) -> list[RunPosition]:
    """Read every run in flight, packages then orders, in the catalog's order.

    An order runs while its repair package stays initiated (RP-12 ruling 44), so a
    reader of packages alone would miss every repair run.

    Returns:
        One position per package or order commenced or accepted and not yet closed,
        and per order frozen with a live dispatch (RP-12 ruling 136).

    """
    packages = (run_position(catalog, ledger, wp.id) for wp in catalog.work_packages)
    orders = (order_run_position(catalog, ledger, order) for order in catalog.orders)
    return [position for position in (*packages, *orders) if position is not None]


def count_fix_cycles(rows: Iterable[tuple[str, str, str]]) -> dict[str, int]:
    """Count each requirement's fix cycles from `(package, subject, role)` rows, oldest first.

    A subject `REQ-id@revision` is counted as its requirement, since a raised counter resets
    no count (REQ-0024); an order, which carries no counter, is its own subject.

    A subject's first implementing dispatch is free. After it, a review anywhere in
    the package arms every subject that package has started (ruling 16), a review of
    the subject itself arms it in any package (ruling 15), and each later implementing
    dispatch on an armed subject counts. A single-driver run has no review, so its first dispatch
    arms its own subject, and a later change of role keeps the count. A Repair or Restoration
    dispatch is not a review and arms nothing (RP-12 ruling 132).

    Returns:
        Each requirement's fix cycles, keyed by its id without a revision.

    """
    cycles: dict[str, int] = {}
    started: set[str] = set()
    armed: set[str] = set()
    in_package: dict[str, set[str]] = {}
    for package, named, role in rows:
        subject = _requirement(named)
        cycles.setdefault(subject, 0)
        started_here = in_package.setdefault(package, set())
        if role in _REVIEWING:
            armed |= started_here
            if subject in started:
                armed.add(subject)
            continue
        if role not in _IMPLEMENTING:
            continue
        if subject in armed:
            cycles[subject] += 1
        started.add(subject)
        started_here.add(subject)
        if role == SINGLE_DRIVER:
            armed.add(subject)
    return cycles


def _req_subject(req: str, revision: int) -> str:
    return f"{req}@{revision}"


def _requirement(subject: str) -> str:
    return subject.partition("@")[0]


def _require_order(package: WorkPackage, order: str | None, verb: str) -> None:
    """Refuse a repair package's run verb that names no order (RP-12 ruling 44)."""
    if package.kind == "repair" and order is None:
        _refuse(
            f"{package.id} is a repair package; its run is its orders' (RP-12 ruling 44). "
            f"Name the order: `uv run gz wp {verb} {package.id} --order <order-id> ...`."
        )


def _dispatch_rows(ledger: Ledger) -> list[tuple[str, str, str]]:
    """Read every dispatch as `(package, subject, role)`, across packages (ruling 15).

    Returns:
        The rows, oldest first.

    """
    return [
        (str(row.extra["work_package"]), str(row.extra["subject"]), str(row.extra["role"]))
        for row in ledger.query(event_type="work_package_dispatched")
    ]


def _package_order(catalog: Catalog, package: WorkPackage, order_id: str) -> Order:
    if package.kind != "repair":
        _refuse(
            f"Package {package.id} is a work package, and a work order's dispatch, block "
            "and unblock are not built yet: its order opens and freezes only (RP-5, the "
            f"operator's ruling of 2026-12-22). Leave {order_id} as it stands until they "
            "land."
        )
    held = next((order for order in catalog.orders if order.id == order_id), None)
    if held is None or held.work_package != package.id:
        where = f"an order of {held.work_package}" if held else "not in data/catalog/orders.json"
        step = (
            f"Read its package with `uv run gz wp order show {order_id}`, and re-run with an "
            f"order of {package.id}."
            if held
            else f"Check the id; an order is written with `uv run gz wp order new {package.id} "
            "--slug <slug> --purpose <text> --operator-text <words>`."
        )
        _refuse(
            f"Order {order_id!r} is {where}; it is not one of {package.id}'s orders; a run verb's "
            f"--order takes an order of the package it names (RP-12 rulings 57 and 59). {step}"
        )
    return held


def _craftsman_subject(
    ledger: Ledger, order: Order, request: DispatchRequest, state: str | None
) -> str:
    """Bind the craftsman's dispatch to its order, naming no REQ (RP-12 ruling 130).

    A Repair dispatch takes a frozen order, to hang its tags before commencement
    (rulings 108 and 131); a Restoration dispatch takes a commenced one (ruling 132),
    or a paused one whose acceptance carried a tag still hung (ruling 187).

    Returns:
        The subject, the order's id.

    """
    wanted, cited, step = (
        (
            "frozen",
            "rulings 108 and 131",
            f"Read the order's state with `uv run gz wp order show {order.id}`.",
        )
        if request.role == REPAIR
        else (
            "commenced",
            "ruling 132",
            f"Commence the order first: `uv run gz wp order commence {order.id} --evidence <ref>`.",
        )
    )
    # Ruling 187: a paused order still holding a carried tag takes the Restoration that clears it.
    paused_restoration = request.role != REPAIR and holds_paused_carry(ledger, order.id)
    if state != wanted and not paused_restoration:
        _refuse(
            f"Order {order.id} is {state or 'not opened'}; a {request.role} dispatch takes a "
            f"{wanted} order alone (RP-12 {cited}). {step}"
        )
    if request.req is not None:
        _refuse(
            f"A {request.role} dispatch is bound to its order and names no REQ (RP-12 ruling "
            f"130 and {cited}). Re-run the call without --req {request.req}."
        )
    return order.id


def _order_subject(ledger: Ledger, order: Order, request: DispatchRequest) -> str:
    """Ruling 57: an order's dispatch takes a REQ its freeze holds, at the frozen revision.

    Returns:
        The subject, ``REQ-nnnn-<slug>@<rev>``.

    """
    state = order_state(ledger, order.id)
    if request.role in _CRAFTSMAN:
        return _craftsman_subject(ledger, order, request, state)
    if state != "commenced":
        _refuse(f"Order {order.id} is {state or 'not opened'}, not commenced.")
    if request.req is None:
        _refuse(f"A dispatch on order {order.id} names a REQ its freeze holds (RP-12 ruling 57).")
    revision = order_baseline(ledger, order.id).get(request.req)
    if revision is None:
        _refuse(
            f"{request.req} is not in order {order.id}'s frozen baseline; a REQ found "
            "mid-repair waits for a new order or a re-freeze (RP-12 ruling 57)."
        )
    return _req_subject(request.req, revision)


def _dispatch_subject(
    catalog: Catalog, ledger: Ledger, package: WorkPackage, request: DispatchRequest
) -> str:
    state = work_package_state(ledger, package.id)
    if request.order is not None:
        if state != "initiated":
            _refuse(
                f"Work package {package.id} is {state or 'not initiated'}; an order works only "
                "while its repair package is initiated (RP-12 rulings 2 and 44)."
            )
        return _order_subject(ledger, _package_order(catalog, package, request.order), request)
    if state != "commenced":
        _refuse(f"Work package {package.id} is {state or 'not initiated'}, not commenced.")
    if request.req is None:
        _refuse("A dispatch names its subject, a frozen REQ.")
    revision = frozen_baseline(ledger, package.id).get(str(request.req))
    if revision is None:
        _refuse(f"{request.req} is not in {package.id}'s frozen baseline.")
    return _req_subject(str(request.req), revision)


def _check_role(package: WorkPackage, request: DispatchRequest) -> None:
    if request.role == QAI:
        _refuse(
            "The coordinator dispatches no inspector (A5, refusal 3): `gz wp dispatch` takes "
            "no QAI role. A QAI dispatch is minted by the runtime only against an (I) point "
            "the order's record owes: `uv run gz wp inspect <WP-id> --order <order-id> --point "
            "<TAG-id>/hang --model <tier>` (RP-12 rulings 236, 237 and 245)."
        )
    if request.role not in ROLES:
        _refuse(f"Dispatch role {request.role!r} is not one of {', '.join(ROLES)}.")
    if not request.model.strip():
        _refuse("A dispatch names its model tier; it is empty.")
    single_driver = request.role == SINGLE_DRIVER
    if single_driver and package.kind == "repair":
        _refuse(f"{package.id} is a repair package: nobody inspects their own work.")
    if single_driver != bool((request.reason or "").strip()):
        _refuse("A single-driver dispatch carries its reason, and only it does.")
    if request.role in _CRAFTSMAN and (package.kind != "repair" or request.order is None):
        _refuse(
            f"A {request.role} dispatch is taken only on a repair package's order; "
            f"{package.id} is a {package.kind} package (RP-12 ruling 109). Dispatch it on an "
            "order of a repair package: `uv run gz wp dispatch <WP-id> --order <order-id> "
            f"--role {request.role} --model <tier>`."
        )


def took_stopping_exit(ledger: Ledger, work_package: str) -> bool:
    """Read whether an exit has stopped the package; an order's exit stops that order alone.

    Returns:
        True once a `reopen` or `terminate` exit on the package is on the ledger.

    """
    return any(
        row.extra.get("exit_taken") in STOPPING_EXITS
        for row in package_rows(ledger, "work_package_unblocked", work_package)
    )


def _run_rows(
    ledger: Ledger, event_type: str, work_package: str, order: str | None
) -> list[LedgerEvent]:
    """Read the rows of the run a request names: its order's, or its package's own.

    Returns:
        The rows, oldest first.

    """
    if order is not None:
        return order_rows(ledger, event_type, order)
    return package_rows(ledger, event_type, work_package)


def _check_not_stopped(ledger: Ledger, work_package: str, order: str | None) -> None:
    named = f"Order {order}" if order is not None else f"Work package {work_package}"
    for row in _run_rows(ledger, "work_package_unblocked", work_package, order):
        if row.extra.get("exit_taken") in STOPPING_EXITS:
            _refuse(
                f"{named} took the {row.extra['exit_taken']} exit; it takes no further "
                "repair and closes through Gate 5."
            )


def new_dispatch_id() -> str:
    """Mint a dispatch id, `D-<16 hex>`, from a fresh nonce (W88).

    The identifier module reads and checks the nonce and never makes one, since the
    domain holds no randomness; the nonce is drawn here, outside it.

    Returns:
        The id's text.

    Raises:
        TypeError: The nonce failed the id's form, which sixteen hex digits never do: a fault.

    """
    dispatch = DispatchId.create(nonce=secrets.token_hex(8))
    if not isinstance(dispatch, DispatchId):
        raise TypeError(dispatch.message)  # sixteen hex digits always parse: a fault
    return dispatch.text


def normalized_root(root: str) -> str:
    """Read a dispatch's root as one absolute, normal, forward-slash path.

    A root is absolute on either platform, a drive-rooted Windows path or a
    POSIX one, so a dispatch booked on one host reads the same on another.

    Returns:
        The root, forward-slashed and without a trailing slash.

    """
    windows = PureWindowsPath(root.strip())
    path = windows if windows.drive else PurePosixPath(root.strip())
    if not root.strip() or not path.is_absolute() or ".." in path.parts:
        _refuse(f"A dispatch's intended root is an absolute, normal path; {root!r} is not.")
    text = path.as_posix()
    # A bare UNC share renders with a trailing slash; a drive or POSIX root keeps its own.
    return text.rstrip("/") if path.drive.startswith(("\\\\", "//")) else text


def _remedy_admits_dispatch(ledger: Ledger, request: DispatchRequest) -> Callable[[Hold], bool]:
    """Read which holds an authorized remedy lets this order's dispatch through (ruling 218).

    A rework remedy admits a performer's dispatch on the stopped order, while the order
    took no stopping exit (ruling 219), a tag discrepancy's a Restoration dispatch on an
    order tagged on the stopped surface.

    Returns:
        The admission, one hold at a time.

    """
    # The tag rows are read once, and only when a Restoration dispatch is held.
    issues = cache(lambda: tag_issues(ledger))

    def admits(hold: Hold) -> bool:
        order = request.order
        if request.role in PERFORMERS and remedies_rework(
            ledger, hold, request.work_package, order
        ):
            return True
        return request.role == RESTORATION and remedies_restoration(hold, order, issues())

    return admits


def record_work_package_dispatch(
    catalog: Catalog, ledger: Ledger, request: DispatchRequest
) -> WorkPackageDispatchedEvent:
    """Book one dispatch on a package's or an order's run, or refuse it and write nothing.

    Returns:
        The event booked.

    """
    package = _package(catalog, request.work_package)
    _require_order(package, request.order, "dispatch")
    _check_role(package, request)
    subject = _dispatch_subject(catalog, ledger, package, request)
    # An order's holds include every stop on its package (`holds`), so an order's
    # dispatch reads the order alone and its refusal names every stop at once.
    run = f"Work package {package.id}" if request.order is None else f"Order {request.order}"
    refusal = hold_refusal(
        ledger,
        package.id,
        request.order,
        own=lambda hold: (
            f"{run} is blocked on the {hold.resolver}; it takes no dispatch until "
            f"{hold.lift()} records its resolution (RP-12 rulings 13 and 59)."
        ),
        acts="dispatches",
        admits=None if request.order is None else _remedy_admits_dispatch(ledger, request),
    )
    if refusal is not None:
        _refuse(refusal)
    intended_root = normalized_root(request.root)
    if request.role in _IMPLEMENTING:
        _check_not_stopped(ledger, package.id, None)
        if request.order is not None:
            _check_not_stopped(ledger, package.id, request.order)
        rows = [*_dispatch_rows(ledger), (package.id, subject, request.role)]
        if count_fix_cycles(rows)[_requirement(subject)] > MAX_REVIEW_FIX_CYCLES:
            _refuse(
                f"{subject} has used the bound of {MAX_REVIEW_FIX_CYCLES} fix cycles; no "
                f"further repair cycle runs. Block and take an exit: {', '.join(EXITS)}."
            )
    event = WorkPackageDispatchedEvent.model_validate(
        {
            "event": "work_package_dispatched",
            "id": package.id,
            "work_package": package.id,
            "role": request.role,
            "model": request.model.strip(),
            "subject": subject,
            "reason": request.reason,
            "dispatch_id": new_dispatch_id(),
            "intended_root": intended_root,
            "order": request.order,
        }
    )
    return ledger.book(event)


def dispatch_line(dispatch_id: str) -> str:
    """Compose the line the runtime puts in a dispatched agent's prompt (ruling 35).

    Returns:
        The line, which the stamp hook reads from the subagent's prompt, its transcript's
        first record past any attachments.

    """
    return f"{DISPATCH_LINE_PREFIX}{dispatch_id}"


def read_dispatch_id(prompt: str) -> str | None:
    """Read the one dispatch a prompt names.

    Returns:
        The dispatch id, or None when the prompt names none or two different ones.

    """
    named = set(_DISPATCH_LINE.findall(prompt))
    return named.pop() if len(named) == 1 else None


def find_dispatch(ledger: Ledger, dispatch_id: str) -> DispatchRecord | None:
    """Read what the ledger says one dispatch may do.

    Returns:
        The dispatch's record, or None when no row carries that id, when rows
        carrying it disagree on what it may do (ids are minted unique, so a
        ledger that says two things of one says neither), or when it is voided
        (ruling 42).

    """
    if dispatch_id in _voided(ledger):
        return None
    return _booked_dispatch(ledger, dispatch_id)


def _booked_dispatch(ledger: Ledger, dispatch_id: str) -> DispatchRecord | None:
    """Read the dispatch one row booked, voided or not: what it was, not what it may still do.

    Returns:
        The dispatch's record, or None when no row carries that id or rows carrying it disagree.

    """
    found = {
        DispatchRecord(
            dispatch_id=dispatch_id,
            work_package=str(held["work_package"]),
            role=str(held["role"]),
            subject=str(held["subject"]),
            intended_root=str(held["intended_root"]),
            order=str(held["order"]) if held.get("order") else None,
        )
        for held in (row.extra for row in ledger.query(event_type=_DISPATCHED))
        if held.get("dispatch_id") == dispatch_id and held.get("intended_root")
    }
    return found.pop() if len(found) == 1 else None


def record_dispatch_claim(
    ledger: Ledger, dispatch_id: str, agent_id: str, source: str
) -> DispatchClaimedEvent | None:
    """Book that a subagent carries a dispatch (rulings 1, 40).

    A pair already booked is not booked again, but the check reads outside the
    ledger's append lock, so two hooks racing on one pair may book it twice;
    every reader takes the claims as a set, so a second row changes nothing.

    Returns:
        The event booked, or None when the ledger holds no such dispatch or the
        pair is already booked.

    """
    if find_dispatch(ledger, dispatch_id) is None:
        return None
    for row in ledger.query(event_type=_CLAIMED):
        if row.extra.get("dispatch_id") == dispatch_id and row.extra.get("agent_id") == agent_id:
            return None
    event = DispatchClaimedEvent.model_validate(
        {
            "event": _CLAIMED,
            "id": dispatch_id,
            "dispatch_id": dispatch_id,
            "agent_id": agent_id,
            "source": source,
        }
    )
    return ledger.book(event)


def claiming_agents(ledger: Ledger, dispatch_id: str) -> set[str]:
    """Read every subagent that claimed one dispatch, by its `dispatch_claimed` agent id.

    Returns:
        The agent ids, empty when no subagent claimed it (rulings 35, 139).

    """
    return {
        str(row.extra["agent_id"])
        for row in ledger.query(event_type=_CLAIMED)
        if row.extra.get("dispatch_id") == dispatch_id and row.extra.get("agent_id")
    }


def record_dispatch_end(
    ledger: Ledger, dispatch_id: str, agent_id: str
) -> DispatchEndedEvent | None:
    """Book that a dispatched subagent ended on its own (RP-12 ruling 115).

    The `SubagentStop` hook books it, as the stamp hook books a claim (ruling 35).
    No claim is required first: a foreground subagent's claim on the Agent tool's
    return is booked after its `SubagentStop` (§ The `SubagentStop` probe, run 2).
    A pair already booked is not booked again, read outside the ledger's append
    lock as a claim is, so every reader takes the ends as a set. Once the dispatch is
    claimed, only its first claimant's stop ends it: another agent prompted with the
    same line would otherwise end it under its live subagent (ruling 162).

    Returns:
        The event booked, or None when the ledger holds no live dispatch of that id,
        none booked or voided (ruling 118), the stopping agent is not the dispatch's
        first claimant, or the pair is already booked.

    """
    if find_dispatch(ledger, dispatch_id) is None:
        return None
    claimants = [
        row.extra.get("agent_id")
        for row in ledger.query(event_type=_CLAIMED)
        if row.extra.get("dispatch_id") == dispatch_id
    ]
    if claimants and claimants[0] != agent_id:
        return None
    for row in ledger.query(event_type=_ENDED):
        if row.extra.get("dispatch_id") == dispatch_id and row.extra.get("agent_id") == agent_id:
            return None
    event = DispatchEndedEvent.model_validate(
        {"event": _ENDED, "id": dispatch_id, "dispatch_id": dispatch_id, "agent_id": agent_id}
    )
    return ledger.book(event)


def dispatch_over(ledger: Ledger, dispatch_id: str) -> DispatchOver | None:
    """Read whether a dispatch is over: ended on its own (ruling 115) or voided (ruling 118).

    An end is read first, the record of the subagent's own finish, when a later void
    also names the dispatch.

    Returns:
        ``ended`` or ``voided``, or None while the dispatch is live.

    """
    if any(row.extra.get("dispatch_id") == dispatch_id for row in ledger.query(event_type=_ENDED)):
        return "ended"
    return "voided" if dispatch_id in _voided(ledger) else None


def open_unclaimed_dispatches(ledger: Ledger, project_root: str) -> list[str]:
    """Read the dispatches no subagent has claimed that are still open (ruling 40).

    Open: booked for a root other than ``project_root``, on a package or an order
    whose run is in flight; a dispatch on an order reads the order's state, since its
    repair package stays initiated (RP-12 rulings 44 and 57), and a frozen order's
    counts, where a Repair dispatch is booked (ruling 108). While one is open, an
    undispatched subagent may be that dispatch's, its line lost, so it is held to no
    root. A dispatch claimed, voided or ended is closed: no new subagent can take one
    whose subagent has stopped (ruling 161).

    Returns:
        Their dispatch ids, oldest first.

    """
    claimed = {row.extra.get("dispatch_id") for row in ledger.query(event_type=_CLAIMED)}
    claimed |= _voided(ledger)
    claimed |= {row.extra.get("dispatch_id") for row in ledger.query(event_type=_ENDED)}
    in_flight: dict[tuple[str, str], bool] = {}
    found: list[str] = []
    for row in ledger.query(event_type=_DISPATCHED):
        held = row.extra
        dispatch_id, root = held.get("dispatch_id"), held.get("intended_root")
        if not dispatch_id or not root or dispatch_id in claimed or root == project_root:
            continue
        run = (
            ("order", str(held["order"]))
            if held.get("order")
            else ("package", str(held["work_package"]))
        )
        if run not in in_flight:
            if run[0] == "order":
                in_flight[run] = order_state(ledger, run[1]) in _ORDER_DISPATCH_OPEN
            else:
                in_flight[run] = work_package_state(ledger, run[1]) in _IN_FLIGHT
        if in_flight[run] and dispatch_id not in found:
            found.append(str(dispatch_id))
    return found


def _voided(ledger: Ledger) -> set[str]:
    return {str(row.extra.get("dispatch_id")) for row in ledger.query(event_type=_VOIDED)}


def record_dispatch_void(
    ledger: Ledger, work_package: str, dispatch_id: str, reason: str
) -> DispatchVoidedEvent:
    """Book that the coordinator abandoned a dispatch (RP-12 ruling 42).

    Returns:
        The event booked.

    """
    record = find_dispatch(ledger, dispatch_id)
    if record is None:
        _refuse(f"No live dispatch {dispatch_id} is booked; nothing to void.")
    if record.work_package != work_package:
        _refuse(f"Dispatch {dispatch_id} was booked on {record.work_package}, not {work_package}.")
    event = DispatchVoidedEvent.model_validate(
        {
            "event": _VOIDED,
            "id": dispatch_id,
            "dispatch_id": dispatch_id,
            "work_package": work_package,
            "reason": reason,
        }
    )
    return ledger.book(event)


def _settled(unblocks: list[LedgerEvent]) -> tuple[set[str], set[str]]:
    """Read the subjects a run's exits settled, split by the exit's reach.

    Returns:
        The subjects covered by any exit, and those a hold alone covers. A hold
        leaves its subject open to a later exit.

    """
    covered: set[str] = set()
    final: set[str] = set()
    for row in unblocks:
        subjects = {str(subject) for subject in row.extra.get("covered") or ()}
        covered |= subjects
        if row.extra.get("exit_taken") != "hold":
            final |= subjects
    return covered, covered - final


def _reopened(ledger: Ledger, req: str) -> bool:
    return any(
        row.extra.get("exit_taken") == "reopen" and row.extra.get("req") == req
        for row in ledger.query(event_type="work_package_unblocked")
    )


def _performer_stop_order(
    ledger: Ledger, package: WorkPackage, request: BlockRequest, stamped_id: str
) -> str:
    """Read the order a performer's stamped call stops, refusing what it may not stop.

    Returns:
        The order the live performing dispatch is bound to (RP-12 ruling 207).

    """
    if request.dispatch != stamped_id:
        _refuse(
            f"This call is stamped with {stamped_id} and names "
            f"{request.dispatch or 'no --dispatch'}; a performer stops its own order by "
            "naming the dispatch its call is stamped with (RP-12 rulings 1 and 207). Book it "
            f"again with --dispatch {stamped_id}."
        )
    if request.trigger not in PERFORMER_TRIGGERS:
        _refuse(
            f"A performer stops its own order on {', '.join(sorted(PERFORMER_TRIGGERS))}, and "
            f"this stop's trigger is {request.trigger} (RP-12 ruling 207). Report it in the "
            "handback; the coordinator books it."
        )
    if request.order is not None:
        _refuse(
            "--order is read from the performer's dispatch record, never typed (RP-12 rulings "
            "1 and 207). Book the stop again without --order."
        )
    dispatch = find_dispatch(ledger, stamped_id)
    over = dispatch_over(ledger, stamped_id)
    if dispatch is None or over is not None:
        _refuse(
            f"Dispatch {stamped_id} is not a live dispatch in the ledger "
            f"({over or 'not booked'}), so the ledger says it may do nothing (RP-12 rulings "
            "1, 115 and 160). A stop is booked by the live dispatch that found it."
        )
    if (
        dispatch.role not in PERFORMERS
        or dispatch.order is None
        or (dispatch.work_package != package.id)
    ):
        _refuse(
            f"Dispatch {stamped_id} is a {dispatch.role} dispatch on "
            f"{dispatch.order or 'no order'} of {dispatch.work_package}; a stop on "
            f"{package.id} is booked by a dispatch performing maintenance on one of its "
            "orders, Implementer, SingleDriver or Restoration (RP-12 ruling 207)."
        )
    return dispatch.order


def _stop_order(
    ledger: Ledger,
    package: WorkPackage,
    request: BlockRequest,
    *,
    stamped_id: str | None,
    by_tag_clear: bool,
) -> str | None:
    """Check who books the stop, and read the order it arose on (RP-12 ruling 207).

    Returns:
        The stop's order, None for the operator's decision owed on a package.

    """
    trigger = request.trigger
    if trigger in _IMPORTED_TRIGGERS:
        _refuse(
            f"The {trigger} stop is booked by the import of a refuted (I) review alone, from "
            f"its bound QAI dispatch, the finder; `gz wp block` books it from no caller (RP-12 "
            f"rulings 207 and 252). Import the inspector's review: `{REVIEW_IMPORT}`."
        )
    if trigger in _UNBUILT_TRIGGERS:
        _refuse(
            f"The {trigger} stop is booked by a position not yet built: "
            f"{_UNBUILT_TRIGGERS[trigger]}. Until then the coordinator books what it found "
            "under another trigger, or reports it in the handback (RP-12 ruling 207)."
        )
    if (trigger == "tag-discrepancy") != by_tag_clear:
        _refuse(
            "A tag discrepancy is booked by the tag clear that finds the tag out of "
            "position, and the clear books no other stop (RP-12 rulings 137 and 207)."
        )
    if by_tag_clear:
        if not (request.surface or "").strip():
            _refuse("A tag discrepancy names the surface it holds (RP-12 ruling 11).")
        return request.order
    if stamped_id not in {None, ""}:
        return _performer_stop_order(ledger, package, request, stamped_id)
    if trigger not in COORDINATOR_TRIGGERS:
        _refuse(
            f"The coordinator books {', '.join(sorted(COORDINATOR_TRIGGERS))}, and this "
            f"stop's trigger is {trigger} (RP-12 rulings 207 and 209)."
        )
    if request.dispatch is not None:
        _refuse(
            f"This call is not stamped, and it names dispatch {request.dispatch}; a "
            "performer's stop is the stamped call of the dispatch that found it, and the "
            "coordinator books its own with --order and no --dispatch (RP-12 ruling 207)."
        )
    if trigger != "operator-decision" and request.order is None:
        _refuse(
            f"The {trigger} stop holds what it arose on, so it names its order: book it again "
            "with --order <order-id> (RP-12 rulings 11, 207 and 209)."
        )
    return request.order


def record_work_package_block(
    catalog: Catalog,
    ledger: Ledger,
    request: BlockRequest,
    *,
    refutations: Mapping[str, int],
    paused_find: bool = False,
    stamped_id: str | None = None,
    by_tag_clear: bool = False,
    prepare: Callable[[Ledger], Catalog] | None = None,
) -> WorkPackageBlockedEvent:
    """Book a stop: the package or order awaits its resolver, with the runtime's own facts.

    ``paused_find`` is set by the tag clear alone, for the block an out-of-position
    find books on an order Gate 5 paused with a carried tag still hung (ruling 188);
    every other block of a closed order stays refused. ``by_tag_clear`` marks the tag
    clear's own stop, the tag discrepancy (ruling 137), and ``stamped_id`` the call's
    dispatch stamp, a performer stopping its own order (ruling 207).

    The counts come from the ledger, never the caller, so an escalation's
    recommendation sits beside facts the agent did not frame (ruling 8).
    `refutations` is the acceptance runtime's own count, keyed by obligation.
    The stop's reach and resolver are read from its trigger, never typed (ruling 207).

    The reading and the booking are one act under the ledger's write lock, so what the stop
    says the store did not hold is so when it is booked (REQ-0026). *prepare* reads the
    catalog again inside the lock; without it the stop is composed on *catalog*.

    Returns:
        The event booked.

    """

    def compose(reading: Ledger) -> WorkPackageBlockedEvent:
        held = catalog if prepare is None else prepare(reading)
        package = _package(held, request.work_package)
        order = _stop_order(
            reading, package, request, stamped_id=stamped_id, by_tag_clear=by_tag_clear
        )
        return _block_event(
            held,
            reading,
            package,
            request,
            order,
            refutations=refutations,
            paused_find=paused_find,
            finder=stamped_id or None,
        )

    return ledger.book_checked(compose)


def inspector_stop_event(
    catalog: Catalog,
    ledger: Ledger,
    request: BlockRequest,
    *,
    dispatch_id: str,
    refutations: Mapping[str, int],
) -> WorkPackageBlockedEvent:
    """Build the stop a refuted (I) review's import books, or refuse it; nothing is written.

    The import is the one booking of the inspector's deficiency (ruling 252) and of the
    inspector's stop on rework past its finding (ruling 257), booked from the review's bound
    QAI dispatch, the finder (ruling 207); its reach and resolver are read from its trigger.
    The caller appends the event once every other row the import books is built.

    Returns:
        The stop's event, not yet appended.

    """
    package = _package(catalog, request.work_package)
    if request.order is None:
        _refuse("An inspector's stop names the order its point is on (RP-12 rulings 207, 252).")
    return _block_event(
        catalog,
        ledger,
        package,
        request,
        request.order,
        refutations=refutations,
        finder=dispatch_id,
    )


def _block_event(
    catalog: Catalog,
    ledger: Ledger,
    package: WorkPackage,
    request: BlockRequest,
    order: str | None,
    *,
    refutations: Mapping[str, int],
    paused_find: bool = False,
    finder: str | None,
) -> WorkPackageBlockedEvent:
    """Build a stop's event with the runtime's own facts, refusing a run that takes none.

    Returns:
        The event, not yet appended.

    """
    _check_blockable(catalog, ledger, package, order, paused_find=paused_find)
    if not request.reason.strip() or not request.next_action.strip():
        _refuse("A block names its reason and the decision its resolver owes.")
    baseline = (
        order_baseline(ledger, order)
        if order not in {None, ""}
        else frozen_baseline(ledger, package.id)
    )
    subjects = list(starmap(_req_subject, sorted(baseline.items())))
    counted = count_fix_cycles(_dispatch_rows(ledger))
    cycles = {subject: counted.get(_requirement(subject), 0) for subject in subjects}
    unblocks = _run_rows(ledger, "work_package_unblocked", package.id, order)
    covered, held = _settled(unblocks)
    reach, resolver = stop_route(request.trigger, order)
    # The operator's decision owed is the one stop an exit answers (`_check_exits`).
    takes_exit = request.trigger == "operator-decision"
    return WorkPackageBlockedEvent.model_validate(
        {
            "event": "work_package_blocked",
            "id": order or package.id,
            "work_package": package.id,
            "order": order,
            "reason": request.reason.strip(),
            "next_operator_action": request.next_action.strip(),
            "fix_cycles": cycles,
            "refutations": {
                subject: refutations.get(_requirement(subject), 0) for subject in cycles
            },
            "bound": MAX_REVIEW_FIX_CYCLES,
            "at_bound": [
                s for s, n in cycles.items() if n >= MAX_REVIEW_FIX_CYCLES and s not in covered
            ],
            "held": sorted(held),
            "exits_used": [
                str(row.extra["exit_taken"]) for row in unblocks if row.extra.get("exit_taken")
            ],
            "reopened": [r for r in baseline if _reopened(ledger, r)],
            "trigger": request.trigger,
            "reach": reach,
            "resolver": resolver,
            "surface": (request.surface or "").strip() or None if reach == "surface" else None,
            "dispatch_id": finder,
            "unwritten": unwritten_successors(catalog, ledger, baseline) if takes_exit else (),
        }
    )


#: The states that take no block: not open, accepted (ruling 69), or closed.
_UNBLOCKABLE = frozenset({None, "accepted", "closed"})
_ACCEPTED_NOTE = (
    "; final inspection is done, so it closes through Gate 5's own outcomes (RP-12 ruling 69)."
)


def _check_blockable(
    catalog: Catalog,
    ledger: Ledger,
    package: WorkPackage,
    order: str | None,
    *,
    paused_find: bool = False,
) -> None:
    """Refuse a block on a package or order not open, accepted, or already blocked.

    Rulings 59 and 69: an accepted run's final inspection is done, so what remains is
    Gate 5's own outcomes at the close, not an exit.
    """
    _require_order(package, order, "block")
    if order is None:
        state = work_package_state(ledger, package.id)
        if state in _UNBLOCKABLE:
            _refuse(
                f"Work package {package.id} is {state or 'not initiated'}; it takes no block"
                f"{_ACCEPTED_NOTE if state == 'accepted' else '.'}"
            )
        if (standing := standing_stop(ledger, package.id)) is not None:
            _refuse(
                f"Work package {package.id} is already blocked on the {standing.resolver}: one "
                "stop stands on a run at a time (RP-12 ruling 59)."
            )
        return
    _package_order(catalog, package, order)
    _check_order_blockable(ledger, package.id, order, paused_find=paused_find)


def order_takes_no_block(ledger: Ledger, order: str) -> bool:
    """Read whether an order takes no block: not opened, accepted (ruling 69), or closed.

    Returns:
        True for an order in a state no block reaches, a paused order included.

    """
    return order_state(ledger, order) in _UNBLOCKABLE


def _check_order_blockable(
    ledger: Ledger, work_package: str, order: str, *, paused_find: bool
) -> None:
    """Refuse a block on an order not open, accepted, or already blocked (rulings 59, 69).

    Ruling 188: an order Gate 5 paused with a carried tag still hung takes the block
    its out-of-position find books, and no other block.
    """
    state = order_state(ledger, order)
    paused_carry = paused_find and holds_paused_carry(ledger, order)
    if order_takes_no_block(ledger, order) and not paused_carry:
        _refuse(
            f"Order {order} is {state or 'not opened'}; it takes no block"
            f"{_ACCEPTED_NOTE if state == 'accepted' else '.'}"
        )
    if (standing := standing_stop(ledger, work_package, order)) is not None:
        _refuse(
            f"Order {order} is already blocked on the {standing.resolver}: one stop stands "
            "on a run at a time (RP-12 ruling 59)."
        )


def _departure_recorded(ledger: Ledger, work_package: str, items: set[str], since: str) -> bool:
    """Read whether one of these departures is recorded on the package since a ts.

    Returns:
        True when a `departure` rung naming one of ``items`` is booked after ``since``.

    """
    return any(
        row.extra.get("rung") == "departure" and row.extra.get("item") in items and row.ts > since
        for row in package_rows(ledger, "work_package_changed", work_package)
    )


def _check_departure(package: WorkPackage, ledger: Ledger, req: str, blocked_at: str) -> None:
    """Refuse a departure exit with no waiver on this REQ recorded since the block."""
    waivers = {d.id for d in package.departures if d.req == req and d.form == "waiver"}
    if not _departure_recorded(ledger, package.id, waivers, blocked_at):
        _refuse(f"No waiver on {req} is recorded since the block; `gz wp change` records it.")


def _check_superseded(
    catalog: Catalog, ledger: Ledger, held: RepairReq, block: LedgerEvent
) -> None:
    """Refuse a reopen exit with no requirement superseding *held* written since the block.

    A start is booked before the store is written, so a successor counts once the store
    holds it too, in its last booked form. One started before the block counts so only where
    the block says the store did not hold it then; a block before REQ-0026 says so of none.
    """
    unwritten = block.extra.get("unwritten") or ()
    started = successors_started_since(ledger, held.id, block.ts, unwritten)
    if not started:
        _refuse(
            f"No requirement superseding {held.id} is written since the block, and a repair "
            "requirement changes only so (REQ-0026). On the operator's word, write it with "
            f"`uv run gz wp req new {held.held_on} --supersedes {held.id}`, then take the exit."
        )
    stored = [form for form in catalog_forms(catalog) if form["id"] in started]
    differing = {gap.name for gap in form_gaps(stored, ledger)}
    if {form["id"] for form in stored} - differing:
        return
    successor = started[-1]
    if successor in differing:
        findings = booked_form_findings([f for f in stored if f["id"] == successor], ledger)
        _refuse(
            f"{' '.join(finding.message for finding in findings)} Until then no requirement "
            f"superseding {held.id} is written since the block (REQ-0026); once `uv run gz "
            "validate --catalog` passes, take the exit."
        )
    held_on = unfinished_starts(catalog, ledger)[successor]
    _refuse(
        f"{successor}, superseding {held.id}, has its start on the ledger and no record in "
        "the store, so it is not written yet (REQ-0026). Finish it with `uv run gz wp req "
        f"new {held_on} --resume {successor}`, then take the exit."
    )


def _check_reopening(catalog: Catalog, ledger: Ledger, req: str, block: LedgerEvent) -> None:
    """Refuse a reopen exit whose act is not on record since the block (REQ-0026).

    A repair requirement has no outcome to reopen: its act is one that supersedes it.
    """
    if _reopened(ledger, req):
        _refuse(f"{req} has reopened once; only departure, hold and terminate remain.")
    held = next((entry for entry in catalog.reqs if entry.id == req), None)
    if isinstance(held, RepairReq):
        _check_superseded(catalog, ledger, held, block)
    elif not reopened_since(ledger, req, block.ts):
        outcome = held.member_of if held is not None else "<OUT-id>"
        _refuse(
            f"No reopening naming {req} is on record since the block, and the exit reports one "
            f"(REQ-0026). On the operator's words, run `uv run gz catalog reopen {outcome} "
            f'--req {req} --reason "<why>" --attestor <human> --operator-text "<words>"`, then '
            "take the exit."
        )


def _check_exit_applies(package: WorkPackage, exit_taken: str, subjects: list[str]) -> None:
    """Refuse an exit with nothing at the bound, `terminate` excepted.

    `terminate` is the full stop (ruling 17), so the operator holds it on any block:
    the review-round limit stops a package with no subject at the fix-cycle bound.
    """
    if not subjects and exit_taken != "terminate":
        _refuse(f"Nothing is at the bound on {package.id}; exit {exit_taken!r} does not apply.")


def _exit_subjects(
    package: WorkPackage, request: UnblockRequest, pending: list[str], held: list[str]
) -> list[str]:
    """Check the exit against the block's subjects at the bound.

    Returns:
        The subjects the exit covers. `pending` subjects need an exit; `held` ones
        may still take one, because a hold is not the operator's last word.

    """
    exit_taken, req = request.exit_taken, request.req
    if exit_taken is None:
        if pending:
            _refuse(f"{', '.join(pending)} at the bound; name an exit: {', '.join(EXITS)}.")
        if req is not None:
            _refuse("Only a reopen or a departure names a REQ.")
        return []
    subjects = [*pending, *held]
    _check_exit_applies(package, exit_taken, subjects)
    if exit_taken not in EXITS:
        _refuse(f"Exit {exit_taken!r} is not one of {', '.join(EXITS)}.")
    if (exit_taken in _REQ_EXITS) != (req is not None):
        _refuse("A reopen or a departure names its REQ, and only those exits do.")
    if exit_taken == "hold" and not pending:
        _refuse(f"{', '.join(held)} is already held on {package.id}.")
    if req is None:
        return pending if exit_taken == "hold" else subjects
    subject = next((s for s in subjects if s.startswith(f"{req}@")), None)
    if subject is None:
        _refuse(f"{req} is not at the bound; {', '.join(subjects)} is.")
    return [subject]


def _check_paused_find_exit(ledger: Ledger, hold: Hold) -> None:
    """Refuse an exit on a paused order's find block (RP-12 ruling 199).

    A closed order takes one block, the out-of-position find on a carried tag (ruling
    188), and a stop there stops nothing, so it is answered with no exit.
    """
    order = hold.order
    if order is not None and order_state(ledger, order) == "closed":
        _refuse(
            f"Order {order} is paused by Gate 5; its block is the out-of-position find "
            "on a carried tag (RP-12 ruling 188), and it takes no exit, since a stop on a "
            "closed order stops nothing (RP-12 ruling 199). Answer it with no exit, "
            f"{hold.lift()}, and a Restoration dispatch then clears the tag in position."
        )


#: The answers seated and refused until their order builds the evidence (RP-12 ruling 213);
#: O6 task 3 lifted the buy-back's (rulings 251 to 255).
_UNBUILT_ANSWERS: dict[str, str] = {
    "surveillance-resolved": "O8 builds the surveillant's position and the evidence events "
    "its resolution cites (RP-12 rulings 24 and 213)",
}
#: The tag-out log's events, a tag correction's evidence (rulings 4 to 6 and 215).
_TAG_OUT_EVENTS = ("tag_issued", "tag_hung", "tag_clearance_authorized", "tag_cleared")


def _out_of_turn(hold: Hold, answer: str) -> str:
    """Say why an answer the trigger allows is not the stop's next (rulings 215 and 216).

    Returns:
        The reason, cited.

    """
    if hold.escalated_for is not None:
        return (
            f"the inspector's {hold.escalated_for} stop escalated it, and the operator now "
            f"answers it with {hold.next_answers()[0]} alone, which hands it back to the "
            "inspector for the buy-back (RP-12 ruling 258)"
        )
    if hold.escalated:
        return (
            "it is escalated, once, and the operator now answers it with the pen-and-ink "
            "change or a change order (RP-12 ruling 216)"
        )
    if answer == "change-order":
        return "a change order answers it once the coordinator escalates it (RP-12 ruling 216)"
    if answer == "remedy-authorized":
        return f"its remedy was authorized at {hold.remedy_since}, once (RP-12 ruling 215)"
    return "its remedy is authorized first, and the evidence booked since clears it (ruling 215)"


def _check_answer(hold: Hold, answer: str | None) -> StopAnswer:
    """Read the answer, refusing one the trigger or the stop's state does not take (ruling 13).

    Returns:
        The answer; the operator's ruling when none is named on the operator's decision.

    """
    if answer is None:
        if hold.trigger == "operator-decision":
            return "operator-ruling"
        _refuse(
            f"The {hold.trigger} stop is answered from the closed list: "
            f"{', '.join(hold.next_answers())} (RP-12 ruling 13). Name the answer: {hold.lift()}."
        )
    fits = STOP_ANSWERS[hold.trigger]
    if "escalate" in fits:
        # Ruling 216: a trigger that escalates takes the operator's answers once escalated.
        fits = (*fits, *ESCALATED_ANSWERS)
    if hold.escalated_for is not None:
        # Ruling 258: an inspector's escalated deficiency takes the one its trigger fits.
        fits = (*fits, *hold.next_answers())
    if answer not in fits:
        _refuse(
            f"The {hold.trigger} stop takes {', '.join(dict.fromkeys(fits))}, and not {answer!r} "
            f"(RP-12 rulings 13 and 213). Answer it with {hold.lift()}."
        )
    if answer in _UNBUILT_ANSWERS:
        _refuse(
            f"The {answer} answer is seated and refused until {_UNBUILT_ANSWERS[answer]}. "
            "Until then the stop stands; report it in the handback."
        )
    if answer not in hold.next_answers():
        _refuse(
            f"The {hold.trigger} stop takes {', '.join(hold.next_answers())} now, not "
            f"{answer}: {_out_of_turn(hold, answer)}. Answer it with {hold.lift()}."
        )
    return answer


def _check_mark(
    ledger: Ledger,
    hold: Hold,
    answer: str,
    request: UnblockRequest,
    *,
    stamped: bool,
    mx_session_id: str | None,
) -> tuple[dict[str, str], BuyBackRead | None]:
    """Check the resolver's mark: the operator's words, the MX session or the QAI dispatch.

    The resolver is the trigger's, the operator once escalated (rulings 12, 13 and 216);
    the coordinator's mark is the open MX session read from the marker, its call
    unstamped (ruling 214); the inspector's is the buy-back review's bound QAI dispatch,
    read from the ledger and never typed (ruling 253), the buy-back resolved here once for
    the unblock's mark, evidence and clears.

    Returns:
        The mark's fields for the event, and the buy-back the inspector's mark is read from,
        None for any other resolver.

    """
    named = f"The {answer} answer on the {hold.trigger} stop"
    if hold.resolver == "inspector":
        read = _inspectors_mark(ledger, hold, request, stamped=stamped, mx_session_id=mx_session_id)
        return {"dispatch_id": read.dispatch_id}, read
    if hold.resolver == "operator":
        escalated = (
            "It is escalated, so the coordinator no longer answers it (RP-12 ruling 216). "
            if hold.escalated
            else ""
        )
        words = operator_mark(
            named,
            request.attestor,
            request.operator_text,
            stamped=stamped,
            recovery=f"{escalated}Run {hold.lift()}.",
        )
        return _stored_words(words), None
    if hold.resolver != "coordinator":
        _refuse(
            f"{named} is the {hold.resolver}'s, and no mark is read for that resolver: a "
            "resolver's mark is read for the operator and the coordinator alone, so an answer "
            "never passes on another's mark (RP-12 ruling 234). The operator may lift the "
            f"stop instead: {hold.operator_lift()}."
        )
    if stamped:
        _refuse(
            f"{named} is the coordinator's, and this call is stamped as a subagent's; the "
            "coordinator answers from its own unstamped call (RP-12 rulings 17 and 214). "
            "Report the stop in the handback; the coordinator answers it."
        )
    if (request.operator_text or "").strip() or (request.attestor or "").strip():
        _refuse(
            f"{named} is the coordinator's, whose mark is the open MX session read from the "
            "marker, never the operator's words (RP-12 ruling 214). Run it again without "
            f"--operator-text and --attestor: {hold.lift()}."
        )
    if not (mx_session_id or "").strip():
        _refuse(
            f"{named} is the coordinator's, and no MX session is open to carry its mark "
            "(RP-12 rulings 3 and 214). Have the operator open one through the gz-mx skill "
            "(`uv run gz mx enter`), then answer it again."
        )
    return {"mx_session_id": str(mx_session_id).strip()}, None


def _stored_words(mark: OperatorMark | OperatorActRefusal) -> dict[str, str]:
    """Refuse a refused mark, or store the operator's under the event's names (ruling 225).

    The words keep the stored names ``ruling`` and ``operator`` that rows before RP-12 O5
    task 4 carry.

    Returns:
        The mark's fields for the event.

    """
    if isinstance(mark, OperatorActRefusal):
        _refuse(mark.message)
    return {"ruling": mark.operator_text, "operator": mark.attestor}


def _check_exits(
    package: WorkPackage,
    ledger: Ledger,
    hold: Hold,
    answer: str,
    request: UnblockRequest,
    *,
    catalog: Catalog,
) -> list[str]:
    """Check the exit, the operator's ruling at the fix-cycle bound alone (RO-14 ruling 12).

    Returns:
        The at-bound subjects the exit settles; none on any other answer.

    """
    if answer != "operator-ruling" or hold.trigger != "operator-decision":
        if request.exit_taken is not None or request.req is not None:
            _refuse(
                "An exit is the operator's ruling on the operator's decision owed, the "
                f"fix-cycle bound escalated (RP-12 ruling 206; RO-14 ruling 12); a {answer} "
                f"answer on a {hold.trigger} stop takes none. Run it again without --exit and "
                f"--req: {hold.lift()}."
            )
        return []
    block = _run_rows(ledger, "work_package_blocked", package.id, hold.order)[-1]
    covered = _exit_subjects(
        package, request, list(block.extra["at_bound"]), list(block.extra["held"])
    )
    if request.exit_taken == "departure":
        _check_departure(package, ledger, str(request.req), block.ts)
    if request.exit_taken == "reopen":
        _check_reopening(catalog, ledger, str(request.req), block)
    return covered


def _instant(stamp: str) -> datetime:
    moment = datetime.fromisoformat(stamp)
    return moment if moment.tzinfo is not None else moment.replace(tzinfo=UTC)


def _pen_and_ink(hold: Hold, ref: str | None, commits: CommitReader | None) -> str:
    """Resolve the pen-and-ink change's commit through git (RP-12 ruling 217).

    Returns:
        The commit's full id.

    Raises:
        CommitReaderNotWiredError: The caller passed no `CommitReader`, a wiring fault.

    """
    if commits is None:
        msg = (
            "A pen-and-ink change is resolved by git, and no CommitReader was passed to "
            "the unblock: the caller wires one (RP-12 ruling 217; `gzkit.mx.git_commits`)."
        )
        raise CommitReaderNotWiredError(msg)
    if not (ref or "").strip():
        _refuse(
            "A pen-and-ink change cites the commit that amends the procedure (RP-12 rulings "
            f"13 and 217). Run {hold.lift()}."
        )
    read = commits.read(str(ref).strip())
    if read is None:
        _refuse(f"Commit {ref} does not exist in this repository (RP-12 ruling 217).")
    if not read.on_head:
        _refuse(
            f"Commit {read.sha} is not an ancestor of HEAD, so the procedure it amends is not "
            "the one this tree carries (RP-12 ruling 217). Cite a commit on HEAD's history."
        )
    if _instant(read.committed_at) <= _instant(hold.booked_at):
        _refuse(
            f"Commit {read.sha} was committed at {read.committed_at}, not after the stop was "
            f"booked at {hold.booked_at}, so it cannot be the amendment the stop asked for "
            "(RP-12 ruling 217). Commit the amendment, then cite it."
        )
    if all(path.startswith("src/") for path in read.paths):
        _refuse(
            f"Commit {read.sha} touches no file outside src/: a pen-and-ink change amends a "
            "procedure, not product code (RP-12 ruling 217). Cite the commit that amends the "
            "procedure."
        )
    return read.sha


def _rework_entries(ledger: Ledger, hold: Hold, entries: tuple[str, ...]) -> tuple[str, ...]:
    """Resolve rework done's entries: each booked on the stopped order since the remedy (215).

    Returns:
        The entries cited, once each.

    """
    if not entries:
        _refuse(
            "Rework done cites its maintenance record entries (RP-12 rulings 8, 13 and 215). "
            f"Run {hold.lift()}."
        )
    booked = {row.extra.get("entry_id"): row for row in ledger.query(event_type="entry_booked")}
    for entry in entries:
        row = booked.get(entry)
        if row is None or row.extra.get("order") != hold.order:
            where = "not booked" if row is None else f"booked on {row.extra.get('order')}"
            _refuse(
                f"Entry {entry} is {where}; rework done cites entries on the stopped order "
                f"{hold.order} (RP-12 rulings 13 and 215). `uv run gz wp entry show` reads them."
            )
        if row.ts <= str(hold.remedy_since):
            _refuse(
                f"Entry {entry} was booked at {row.ts}, before the remedy was authorized at "
                f"{hold.remedy_since}; rework done cites the entries booked since (ruling 215)."
            )
    return tuple(dict.fromkeys(entries))


def _corrected_tags(ledger: Ledger, hold: Hold, tags: tuple[str, ...]) -> tuple[str, ...]:
    """Resolve tag corrected's tags: on the stopped surface, a tag-out event since (215).

    Returns:
        The tags cited, once each.

    """
    if not tags:
        _refuse(
            "Tag corrected cites the tag-out events that correct it (RP-12 rulings 13 and "
            f"215). Run {hold.lift()}."
        )
    issued = tag_issues(ledger)
    issues = {issue.tag_id: issue for issue in issued}
    since = {
        str(row.extra.get("tag_id"))
        for event_type in _TAG_OUT_EVENTS
        for row in ledger.query(event_type=event_type)
        if row.ts > str(hold.remedy_since)
    }
    for tag in tags:
        issue = issues.get(tag)
        if issue is None or not remedies_tag_clear(hold, issue, issued):
            where = "not issued" if issue is None else f"issued on {issue.surface}"
            _refuse(
                f"Tag {tag} is {where}; tag corrected cites tags on the stopped surface "
                f"{hold.surface} (RP-12 rulings 11 and 215). `uv run gz wp tag show --all` "
                "reads them."
            )
        if tag not in since:
            _refuse(
                f"Tag {tag} has no tag-out event since the remedy was authorized at "
                f"{hold.remedy_since}; tag corrected cites the events booked since (ruling 215)."
            )
    return tuple(dict.fromkeys(tags))


def _answers_stop(row: LedgerEvent, rung: str, hold: Hold) -> bool:
    """Read whether a change on this rung names this stop by its booking (rulings 13, 232).

    The write admitted the booking only while the stop stood, which already orders the
    change after it, so no clock comparison is made here: one would refuse a change
    booked in the stop's own clock tick that the write accepted (`_check_stop`).

    Returns:
        True when the row names the stop's booking; a row naming another stop, or none
        as one booked before ruling 232 does, answers nothing.

    """
    return row.extra.get("rung") == rung and row.extra.get("stop") == hold.booked_at


def _change_order(ledger: Ledger, package: WorkPackage, hold: Hold) -> str:
    """Read the change order the answer cites, naming the stop by its booking (13, 232).

    Returns:
        The change order's ts.

    """
    rows = [
        row
        for row in package_rows(ledger, "work_package_changed", package.id)
        if _answers_stop(row, "change_order", hold)
    ]
    if not rows:
        _refuse(
            f"No change order is recorded on {package.id} for the stop booked at "
            f"{hold.booked_at}: a change order amends the package's scope first, and answers "
            "only the stop it names by its booking (RP-12 rulings 13 and 232). Record it: "
            f"`uv run gz wp change {package.id} --rung change_order --stop {hold.booked_at}"
            f"{OPERATOR_WORDS_FLAGS} --change <text> --superseded <text> --work-stopped`, then "
            "answer the stop."
        )
    return rows[-1].ts


def _accepted_departure(
    ledger: Ledger, package: WorkPackage, hold: Hold, departure: str | None
) -> str:
    """Resolve the accepted departure: a waiver recorded naming the stop (rulings 13, 232).

    Returns:
        The departure's id.

    """
    waivers = {item.id for item in package.departures if item.form == "waiver"}
    if departure not in waivers:
        _refuse(
            f"An accepted departure from specification cites a waiver of {package.id}, and "
            f"{departure or 'none'} is not one ({', '.join(sorted(waivers)) or 'none held'}) "
            f"(RP-12 ruling 13). Run {hold.lift()}."
        )
    if not any(
        _answers_stop(row, "departure", hold) and row.extra.get("item") == departure
        for row in package_rows(ledger, "work_package_changed", package.id)
    ):
        _refuse(
            f"Departure {departure} is not recorded for the stop booked at {hold.booked_at}: "
            "a departure answers only the stop it names by its booking (RP-12 rulings 13 and "
            f"232). Record it: `uv run gz wp change {package.id} --rung departure --item "
            f"{departure} --stop {hold.booked_at}{OPERATOR_WORDS_FLAGS} --change <text>`, then "
            "answer the stop."
        )
    return str(departure)


class BuyBackRead(BaseModel):
    """A buy-back as the unblock reads it from the ledger (RP-12 rulings 16, 253 to 255)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    review_id: str = Field(..., description="The accepted (I) review that buys back")
    dispatch_id: str = Field(..., description="Its bound QAI dispatch, the inspector's mark")
    items: tuple[BuyBack, ...] = Field(
        ...,
        description=(
            "The inspector's lines it clears, by line, each with the inspector's root cause "
            "and corrective action (rulings 255 and 262)"
        ),
    )
    stop_stands: bool = Field(
        ..., description="Another point's open lines leave the stop standing (ruling 260)"
    )

    @property
    def lines(self) -> tuple[str, ...]:
        """The inspector's lines the buy-back clears, in `discrepancy_id` order."""
        return tuple(sorted(item.discrepancy_id for item in self.items))


def _buy_back_review(ledger: Ledger, hold: Hold, wanted: str | None) -> BookedReview:
    """Read the buy-back's review: an accepted inspection on the stop's order (16, 253).

    Returns:
        The review as booked.

    """
    order = str(hold.order)
    if not (wanted or "").strip():
        _refuse(
            "The buy-back names the accepted (I) review that buys back, the re-inspection of "
            f"the point left unsigned (RP-12 rulings 253 and 254). Run {hold.lift()}."
        )
    review = booked_review(ledger, order, str(wanted).strip())
    if review is None:
        _refuse(
            f"Order {order} books no review {wanted}; the buy-back names a review its "
            f"acceptance booked (RP-12 ruling 253). `uv run gz wp acceptance {order} status` "
            "reads them."
        )
    if review.check_tier != "inspection":
        _refuse(
            f"Review {review.review_id} is a {review.check_tier or 'second-person'} review; a "
            "buy-back is an (I) review, refused from a second-person review (RP-12 ruling 16)."
        )
    _check_buy_back_dispatch(ledger, review, order)
    if review.judgment.verdict != "accepted":
        _refuse(
            f"Review {review.review_id} is refuted; a buy-back is the accepted re-inspection "
            "of the point the refuted review left unsigned (RP-12 ruling 254)."
        )
    if review.judgment.findings:
        _refuse(
            f"Review {review.review_id} is accepted with findings, so it signs no point; "
            "signing the point and buying back are one act (RP-12 ruling 254). Mint a new "
            f"re-inspection with `uv run gz wp inspect {hold.work_package} --order {order} "
            f"--point {review.point or '<point>'} --model <tier>` and import its review, "
            "accepted with no finding."
        )
    return review


def _check_buy_back_dispatch(ledger: Ledger, review: BookedReview, order: str) -> None:
    """Refuse a buy-back's review bound to anything but a QAI dispatch on its order (253).

    The binding is the one the import booked, so a later void of the spent dispatch leaves
    the review standing (ruling 240): the dispatch is read voided or not.
    """
    dispatch = _booked_dispatch(ledger, review.dispatch_id or "")
    if dispatch is not None and dispatch.role == QAI and dispatch.order == order:
        return
    bound = (
        f"{review.dispatch_id or 'no dispatch'}, which no dispatch row books"
        if dispatch is None
        else f"a {dispatch.role} dispatch on {dispatch.order}"
    )
    _refuse(
        f"Review {review.review_id} is bound to {bound}; a buy-back is signed by a QAI "
        f"dispatch on {order}, never the craftsman's own dispatch (RP-12 rulings 16 and 253)."
    )


def bought_back(ledger: Ledger, hold: Hold, wanted: str | None) -> BuyBackRead:
    """Resolve a buy-back against the ledger, or refuse it (RP-12 rulings 16, 251 to 260).

    The review names each open inspector's line of the point it re-inspects, none left out
    and none of another point, each with exactly the entries on the order whose rework
    cites it, and at least one; lines open at other points leave the stop standing (260).

    Returns:
        The review, its mark, the lines it clears and whether the stop stands after it.

    """
    review = _buy_back_review(ledger, hold, wanted)
    order = str(hold.order)
    named, citing = check_buy_back(
        ledger, order, review.review_id, review.point, review.judgment.buy_back
    )
    return BuyBackRead(
        review_id=review.review_id,
        dispatch_id=str(review.dispatch_id),
        items=tuple(sorted(review.judgment.buy_back, key=lambda item: item.discrepancy_id)),
        stop_stands=bool(set(citing) - set(named)),
    )


def check_buy_back(
    ledger: Ledger, order: str, review: str, point: str | None, items: Iterable[BuyBack]
) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """Refuse a re-inspection's `buy_back` its point's open lines refute (251, 255, 260).

    The one check of a buy-back's lines and entries: the unblock runs it on the review it
    names, and the import of an accepted re-inspection runs it before signing the point,
    signing the point and buying back being one act (RP-12 ruling 254).

    Returns:
        The lines *items* name, each with its entries, and each open inspector's line of
        *order* with the entries citing it.

    """
    open_lines = open_inspector_lines(ledger, order)
    citing = {item.line.discrepancy_id: set(item.entries) for item in open_lines}
    at = {item.line.discrepancy_id: item.line.point for item in open_lines}
    named = {item.discrepancy_id: set(item.entry_ids) for item in items}
    reviewed = _Reviewed(review, point)
    _check_buy_back_lines(reviewed, order, named, at)
    _check_buy_back_entries(reviewed, order, named, citing)
    return named, citing


class _Reviewed(NamedTuple):
    """The review a buy-back's check names: its id and the point it re-inspects."""

    review_id: str
    point: str | None


def _check_buy_back_lines(
    review: _Reviewed, order: str, named: dict[str, set[str]], at: dict[str, str | None]
) -> None:
    """Refuse a buy-back whose lines are not exactly its point's open ones (251, 255, 260).

    *at* maps each open inspector's line of the order to the point it was found at.
    """
    if stray := sorted(set(named) - set(at)):
        _refuse(
            f"Review {review.review_id} buys back {', '.join(stray)}, not an open inspector's "
            f"line of {order}; a buy-back names the open lines its order's deficiency stands on "
            "(RP-12 rulings 251 and 255). `uv run gz wp discrepancy show` reads them."
        )
    own = {line for line, point in at.items() if point == review.point}
    if not own:
        _refuse(
            f"Review {review.review_id} re-inspects {review.point}, which holds no open "
            f"inspector's line of {order}; a buy-back is the re-inspection of a point holding "
            "one (RP-12 ruling 260)."
        )
    for line in sorted(set(named) - own):
        _refuse(
            f"Review {review.review_id} buys back {line}, an open inspector's line of {at[line]}; "
            f"a buy-back names the lines of the point it re-inspects, {review.point}, alone "
            "(RP-12 ruling 260)."
        )
    if missing := sorted(own - set(named)):
        _refuse(
            f"Review {review.review_id} leaves out {', '.join(missing)}, an open inspector's "
            f"line of {review.point}; the buy-back signs its point and clears its lines "
            "together, so it names every one (RP-12 rulings 254 and 260)."
        )


def _check_buy_back_entries(
    review: _Reviewed, order: str, named: dict[str, set[str]], citing: dict[str, set[str]]
) -> None:
    """Refuse a line no entry cites, or one named with other entries than those citing it."""
    for line, entries in sorted(named.items()):
        cited = citing.get(line, set())
        if not cited:
            _refuse(
                f"No entry on {order} cites {line}: no rework cited, and a buy-back is refused "
                "with no rework cited (RP-12 rulings 16 and 255). The rework's entries cite the "
                "line with `gz wp entry book --discrepancy`."
            )
        if entries != cited:
            _refuse(
                f"Review {review.review_id} names {', '.join(sorted(entries)) or 'no entry'} for "
                f"{line}, and the entries citing it are {', '.join(sorted(cited))}; the buy-back "
                "names each entry that cites its line, and only those (RP-12 ruling 255)."
            )


def _inspectors_mark(
    ledger: Ledger,
    hold: Hold,
    request: UnblockRequest,
    *,
    stamped: bool,
    mx_session_id: str | None,
) -> BuyBackRead:
    """Check the buy-back is the coordinator's unstamped call, its mark the review's dispatch.

    Returns:
        The buy-back, resolved after the call's own refusals; its bound QAI dispatch is the
        inspector's mark for the event.

    """
    named = f"The buy-back on the {hold.trigger} stop"
    if stamped:
        _refuse(
            f"{named} is the coordinator's unstamped call naming the review that buys back, and "
            "this call is stamped as a subagent's; the inspector runs no verb (RP-12 ruling "
            "253). Report it in the handback; the coordinator answers it."
        )
    if (request.operator_text or "").strip() or (request.attestor or "").strip():
        _refuse(
            f"{named} is marked by the review's bound QAI dispatch, read from the ledger, never "
            f"by the operator's words (RP-12 ruling 253). Run it again without --operator-text "
            f"and --attestor: {hold.lift()}."
        )
    if not (mx_session_id or "").strip():
        _refuse(
            f"{named} clears the inspector's lines, and each clear records the open MX session "
            "(RP-12 rulings 9 and 251). Have the operator open one through the gz-mx skill "
            "(`uv run gz mx enter`), then answer it again."
        )
    return bought_back(ledger, hold, request.review)


def _buy_back_clears(
    hold: Hold, read: BuyBackRead, mx_session_id: str
) -> list[DiscrepancyClearedEvent]:
    """Build each named line's clear, its evidence the buy-back review (RP-12 ruling 251).

    Each clear carries the inspector's root cause and corrective action of its line, as
    the review gave them (rulings 181 and 262).

    Returns:
        One `discrepancy_cleared` per line the buy-back names.

    """
    return [
        DiscrepancyClearedEvent.model_validate(
            {
                "event": "discrepancy_cleared",
                "id": item.discrepancy_id,
                "discrepancy_id": item.discrepancy_id,
                "order": hold.order,
                "work_package": hold.work_package,
                "review_id": read.review_id,
                "root_cause": item.root_cause,
                "corrective_action": item.corrective_action,
                "mx_session_id": mx_session_id,
            }
        )
        for item in read.items
    ]


#: Each evidence field's resolver, keyed on `gzkit.events.EVIDENCE` (rulings 13, 215 and
#: 217): the ledger, the package, the stop, the request and git's reader in, the field's
#: value out. `_evidence` reads the cited field's resolver from here, so a field the table
#: lacks raises rather than resolving to nothing, and `tests/test_stop_resolution.py` holds
#: its keys to `EVIDENCE`'s.
EVIDENCE_RESOLVERS: dict[
    str,
    Callable[[Ledger, WorkPackage, Hold, UnblockRequest, CommitReader | None], object],
] = {
    "commit": lambda _ledger, _package, hold, request, commits: _pen_and_ink(
        hold, request.commit, commits
    ),
    "entries": lambda ledger, _package, hold, request, _commits: _rework_entries(
        ledger, hold, request.entries
    ),
    "tags": lambda ledger, _package, hold, request, _commits: _corrected_tags(
        ledger, hold, request.tags
    ),
    "change_booked_at": lambda ledger, package, hold, _request, _commits: _change_order(
        ledger, package, hold
    ),
    "departure": lambda ledger, package, hold, request, _commits: _accepted_departure(
        ledger, package, hold, request.departure
    ),
    "review": lambda ledger, _package, hold, request, _commits: (
        bought_back(ledger, hold, request.review).review_id
    ),
}


def _evidence(
    ledger: Ledger,
    package: WorkPackage,
    hold: Hold,
    answer: StopAnswer,
    request: UnblockRequest,
    *,
    commits: CommitReader | None,
    resolved: dict[str, object] | None = None,
) -> dict[str, object]:
    """Resolve the evidence the answer cites against the ledger, or git (rulings 13, 217).

    *resolved* holds a field this unblock has resolved already, its value: the buy-back's
    review, read once by the inspector's mark, is taken from it, never resolved again.

    Returns:
        The evidence field for the event, or none for an answer that cites none.

    """
    cited = ANSWER_EVIDENCE[answer]
    for name, field in EVIDENCE.items():
        if field.flag is None or name == cited:
            continue
        if getattr(request, name) not in {None, ()}:
            _refuse(
                f"The {answer} answer cites no {field.flag} (RP-12 ruling 13). Run {hold.lift()}."
            )
    if cited is None:
        return {}
    if resolved is not None and cited in resolved:
        return {cited: resolved[cited]}
    return {cited: EVIDENCE_RESOLVERS[cited](ledger, package, hold, request, commits)}


def _lift_event(
    package: WorkPackage, hold: Hold, request: UnblockRequest
) -> WorkPackageUnblockedEvent:
    """Compose the operator's lift of a stop, without a resolution (RP-12 rulings 222 and 223).

    Any standing stop, whatever its trigger or resolver, the commander's override: on the
    attestor and the operator's words alone, refused beside an answer, an exit or any
    evidence; a call stamped as a subagent's is refused before this is reached (ruling 17).

    Returns:
        The event to book, its lift mark in place of an answer.

    """
    named = f"The operator's lift of the {hold.trigger} stop"
    typed = [
        flag
        for flag, given in (
            ("--answer", request.answer is not None),
            ("--exit", request.exit_taken is not None),
            ("--req", request.req is not None),
            *(
                (field.flag, getattr(request, name) not in {None, ()})
                for name, field in EVIDENCE.items()
                if field.flag is not None
            ),
        )
        if given
    ]
    if typed:
        _refuse(
            f"{named} carries the operator's words alone, never {', '.join(typed)}: a lift "
            "ends the stop without a resolution, so it takes no answer and cites no evidence "
            f"(RP-12 rulings 222 and 223). Run {hold.operator_lift()}."
        )
    words = _stored_words(
        operator_mark(
            named,
            request.attestor,
            request.operator_text,
            stamped=False,
            recovery=f"Run {hold.operator_lift()}.",
        )
    )
    return WorkPackageUnblockedEvent.model_validate(
        {
            "event": "work_package_unblocked",
            "id": hold.order or package.id,
            "work_package": package.id,
            "order": hold.order,
            "lift": True,
            **words,
            "covered": (),
        }
    )


def _open_stop(ledger: Ledger, package: WorkPackage, order: str | None) -> Hold:
    """Read the stop an unblock answers, or refuse: one stands on a run (RP-12 ruling 59).

    Returns:
        The standing stop on *order*, or on the package when no order is named.

    """
    hold = standing_stop(ledger, package.id, order)
    if hold is None:
        named = order not in {None, ""}
        why = "RP-12 ruling 59" if named else "RP-14 specification ruling 13"
        _refuse(
            f"{f'Order {order}' if named else f'Work package {package.id}'} is not blocked; an "
            f"unblock records the resolver's answer on an open stop ({why}). Read the run's "
            "position with `uv run gz wp runs`."
        )
    return hold


def record_work_package_unblock(
    catalog: Catalog,
    ledger: Ledger,
    request: UnblockRequest,
    *,
    stamped: bool = False,
    mx_session_id: str | None = None,
    commits: CommitReader | None = None,
    prepare: Callable[[Ledger], Catalog] | None = None,
) -> WorkPackageUnblockedEvent:
    """Book a stop's resolution, or refuse and write nothing (RP-12 rulings 13, 213 to 217).

    One answer from the closed list fitted to the trigger, the resolver's mark and the
    evidence the ledger resolves; a pen-and-ink change's commit is resolved by git
    through ``commits``. ``stamped`` marks a subagent's call and ``mx_session_id`` is
    the open MX session the command read from the marker, the coordinator's mark. An
    escalate or a remedy authorized clears nothing; every other answer clears the stop.
    ``request.lift`` books the operator's lift instead, which ends any stop without a
    resolution (rulings 222 and 223).

    The reading, the checks and the booking are one act under the ledger's write lock, so
    no evidence changes between its check and the row that rests on it (REQ-0026).
    *prepare* reads the catalog again inside the lock; without it the unblock is checked
    against *catalog*. A buy-back's unblock and its clears are booked in one ledger write.

    Returns:
        The event booked.

    """
    call = _UnblockCall(request, stamped, mx_session_id, commits)

    def compose(reading: Ledger) -> list[WorkPackageUnblockedEvent | DiscrepancyClearedEvent]:
        held = catalog if prepare is None else prepare(reading)
        return _unblock_events(held, reading, call)

    unblock, *_clears = ledger.book_checked_act(compose)
    return cast("WorkPackageUnblockedEvent", unblock)


class _UnblockCall(NamedTuple):
    """The unblock's request and the marks the command read, carried to its helpers."""

    request: UnblockRequest
    stamped: bool
    mx_session_id: str | None
    commits: CommitReader | None


def _unblock_events(
    catalog: Catalog, ledger: Ledger, call: _UnblockCall
) -> list[WorkPackageUnblockedEvent | DiscrepancyClearedEvent]:
    """Check an unblock and compose its rows. Called under the ledger's lock.

    Returns:
        The unblock, then the clears a buy-back books with it: an unblock without its
        clears would end the stop and strand the lines.

    """
    package, hold = _unblock_hold(catalog, ledger, call)
    if call.request.lift:
        return [_lift_event(package, hold, call.request)]
    fields, bought = _resolution(catalog, ledger, package, hold, call)
    event = WorkPackageUnblockedEvent.model_validate(fields)
    # The buy-back answer is the inspector's alone (STOP_ANSWERS, unescalated), so its read
    # is the one the mark resolved.
    clears = (
        _buy_back_clears(hold, bought, str(call.mx_session_id))
        if event.answer == "buy-back" and bought is not None
        else []
    )
    return [event, *clears]


def _unblock_hold(catalog: Catalog, ledger: Ledger, call: _UnblockCall) -> tuple[WorkPackage, Hold]:
    """Read the package and the stop an unblock answers, refusing a call that takes none.

    Returns:
        The package and the standing stop.

    """
    request, stamped = call.request, call.stamped
    if stamped and request.lift:
        _refuse(stamped_act_refusal("The operator's lift of a stop"))
    package = _package(catalog, request.work_package)
    order = request.order
    # A subagent's stamped call is refused before any other refusal when the act is the
    # operator's: their answer, read from the stop's resolver (RP-12 rulings 17 and 32).
    early = standing_stop(ledger, package.id, order)
    if stamped and early is not None and early.resolver == "operator":
        _refuse(stamped_act_refusal(f"The answer on the {early.trigger} stop"))
    _require_order(package, order, "unblock")
    if order is not None:
        _package_order(catalog, package, order)
    return package, _open_stop(ledger, package, order)


def _resolution(
    catalog: Catalog, ledger: Ledger, package: WorkPackage, hold: Hold, call: _UnblockCall
) -> tuple[dict[str, object], BuyBackRead | None]:
    """Check an answer's mark, exits and evidence against the stop it resolves.

    Returns:
        The unblock event's fields, and the buy-back's read when the answer is one.

    """
    request, order = call.request, call.request.order
    if request.exit_taken is not None:
        _check_paused_find_exit(ledger, hold)
    answer = _check_answer(hold, request.answer)
    mark, bought = _check_mark(
        ledger, hold, answer, request, stamped=call.stamped, mx_session_id=call.mx_session_id
    )
    covered = _check_exits(package, ledger, hold, answer, request, catalog=catalog)
    evidence = _evidence(
        ledger,
        package,
        hold,
        answer,
        request,
        commits=call.commits,
        resolved=None if bought is None else {"review": bought.review_id},
    )
    fields = {
        "event": "work_package_unblocked",
        "id": order or package.id,
        "work_package": package.id,
        "order": order,
        "answer": answer,
        **mark,
        "exit_taken": request.exit_taken,
        "req": request.req,
        "covered": covered,
        **evidence,
        # Ruling 258: the operator's answer to an escalated inspector's deficiency hands
        # the stop back to the inspector, clearing nothing.
        "handed_back": hold.escalated_for is not None,
        # Ruling 260: a buy-back leaving another point's lines open leaves the stop standing.
        "stop_stands": bought is not None and bought.stop_stands,
    }
    return fields, bought
