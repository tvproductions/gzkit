"""The production-write fence on a work package (RO-14 act 4, GHI #1206).

A control that holds at launch must hold at re-entry. `gz wp dispatch` refuses all
work on a package that is blocked on the operator or accepted, and implementing
work on one stopped by an exit. This fence refuses a production write in those
same states, so that those refusals are not walked around by writing the code
without a dispatch. Operator rulings 2026-11-01, by selection: "Fence on the WP
surface (Recommended)" and "Drop bound state, land (Recommended)".

The rule lives here so the two loci that observe it cannot drift apart, the
generated PreToolUse hook and the pre-commit guard, as
:mod:`gzkit.pipeline_stage_fence` does for an OBPI run. State is read from the
ledger alone: there is no marker to lose, and a damaged or edited catalog lifts
nothing. A ledger that cannot be read fences the tree, since no state can be
shown. A package names no paths, so one fenced package fences the whole tree.

An order fences as a package does (RP-12 ruling 58): one commenced or accepted
that is held, accepted, or stopped by an exit holds every write in the tree, and
its refusal names the order. Held is the one holding read,
`gzkit.work_package_ledger.holds`: a stop on the run itself, or one whose reach
covers it, a package stop holding its orders and a surface stop every order that
touches its surface (RP-12 rulings 11 and 210). An order frozen and not yet
commenced holds its repair package's sealed footprint alone, blocked or not, so
no work lands on a surface before its tag hangs (rulings 116 and 145); a frozen
order whose seal names nothing holds the whole tree, failing closed (ruling 147).
An order closed, or only opened, does not fence. A rework stop whose remedy is
authorized admits the production writes inside its order's sealed footprint, by both
arms, while it alone holds the order (RP-12 ruling 218); a write outside it stays held,
and an order that took a stopping exit is held whole whatever remedy stands (ruling 219).

Three refusals of `gz wp dispatch` are not fenced. A package not yet commenced has
not been worked, so nothing re-enters; it is fenced only while blocked or stopped.
The other two cannot be told from admitted work. A subject at the fix-cycle bound:
the ledger shows the same rows while the last admitted cycle runs and after it
ends. A held subject: ruling 17 stops only that subject, and a write names none.

Mode contract: the commit arm is on at the operational condition and at both
standby levels, under the `post-authoring-src-commits` pin. The write arm is on at
the operational condition and advisory at both standby levels, under the
`pipeline-gate` demotion, except the frozen-order footprint and the hold arm, a
stop's hold on a package or an order, which the hook checks before that demotion
and so are on at every level (rulings 146 and 230), an unreadable ledger holding
the write there too (ruling 148); the accepted and stopped arms keep the demotion.
MEL entry:
`docs/governance/harbor-ro14-obpi-forward-migration.md` § Act 4's reading. Self-test:
`tests/commands/test_wp_fence.py`.
"""

from typing import TYPE_CHECKING, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from gzkit.config import GzkitConfig
from gzkit.ledger import Ledger
from gzkit.mx.tag_rows import TagOutError
from gzkit.order_ledger import OrderLedgerError, order_took_stopping_exit
from gzkit.work_package_ledger import (
    REWORK_STOPS,
    Hold,
    holds,
    remedies_rework,
    sealed_footprint,
    stopped_rework_stands,
)
from gzkit.work_package_run import took_stopping_exit

if TYPE_CHECKING:
    from pathlib import Path

_UNREADABLE = "the ledger"


class FencedPackage(BaseModel):
    """One package that holds the tree against production writes."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    work_package: str = Field(..., description="The package's id, or the ledger itself")
    # "frozen" widens the closed set by RP-12 ruling 116.
    reason: Literal["blocked", "accepted", "stopped", "unreadable", "frozen"] = Field(
        ..., description="Why it holds the fence"
    )
    order: str | None = Field(None, description="The order that holds it (RP-12 ruling 58)")
    footprint: tuple[str, ...] | None = Field(
        None, description="The paths a frozen order holds; None holds the whole tree (116, 147)"
    )
    held_by: tuple[Hold, ...] = Field(
        (), description="The stops that hold a blocked run, its own first (rulings 11, 210)"
    )
    cause: str | None = Field(
        None, description="An unreadable row's own refusal, naming its repair (ruling 212)"
    )
    admits: tuple[str, ...] | None = Field(
        None, description="The footprint a rework remedy admits writes inside (ruling 218)"
    )
    stopped: bool = Field(
        default=False, description="Its order took a stopping exit (rulings 59 and 219)"
    )

    @model_validator(mode="after")
    def _frozen_names_its_order(self) -> Self:
        if self.reason == "frozen" and self.order is None:
            msg = "A frozen fence is an order's: it names the order (RP-12 ruling 116)."
            raise ValueError(msg)
        if self.reason == "blocked" and not self.held_by:
            msg = "A blocked fence names the stops that hold it (RP-12 rulings 11 and 210)."
            raise ValueError(msg)
        return self

    def holds(self, rel_path: str) -> bool:
        """Say whether this fence holds a path: every path, or one in a frozen footprint.

        Returns:
            True when a write to ``rel_path`` is held by this fence.

        """
        if self.admits is not None:
            # Ruling 218: the rework remedy admits the order's footprint, nothing past it.
            return not _covers(self.admits, rel_path)
        if self.footprint is None:
            return True
        return _covers(self.footprint, rel_path)


def _covers(footprint: tuple[str, ...], rel_path: str) -> bool:
    # The matcher brings git_sync with it, so it is read only for a footprint, keeping
    # every other write's hook import light.
    from gzkit.hooks.obpi import allow_pattern, path_is_allowlisted  # noqa: PLC0415

    return path_is_allowlisted(rel_path, [allow_pattern(m) for m in footprint])


def fenced_packages(project_root: Path) -> tuple[FencedPackage, ...]:
    """Read which packages hold the fence.

    Returns:
        Each package in a refused state, oldest first; or one `unreadable` entry
        when the ledger cannot be read, because no state can then be shown.

    """
    try:
        config = GzkitConfig.load(project_root / ".gzkit.json")
        return _read_fence(Ledger(project_root / config.paths.ledger))
    except (TagOutError, OrderLedgerError) as exc:
        # Ruling 212: a row the holding read cannot parse still holds the tree, and the
        # read's own refusal names the void that recovers it.
        return (FencedPackage(work_package=_UNREADABLE, reason="unreadable", cause=str(exc)),)
    except OSError, ValueError, TypeError, KeyError, RecursionError:
        return (FencedPackage(work_package=_UNREADABLE, reason="unreadable"),)


def _read_fence(ledger: Ledger) -> tuple[FencedPackage, ...]:
    states = {
        str(row.extra["work_package"]): str(row.extra["to_state"])
        for row in ledger.query(event_type="work_package_transitioned")
    }
    fenced = []
    for work_package, state in states.items():
        if state == "closed":
            continue
        held = holds(ledger, work_package)
        if held:
            reason = "blocked"
        elif state == "accepted":
            reason = "accepted"
        elif took_stopping_exit(ledger, work_package):
            reason = "stopped"
        else:
            continue
        fenced.append(FencedPackage(work_package=work_package, reason=reason, held_by=held))
    return (*fenced, *_read_order_fence(ledger))


#: An order commenced or accepted holds the tree in a refused state (ruling 58).
_ORDER_FENCEABLE = frozenset({"commenced", "accepted"})


def _read_order_fence(ledger: Ledger) -> list[FencedPackage]:
    """Read the orders that hold the fence, as a package does (RP-12 rulings 58 and 116).

    Returns:
        Each frozen order with its sealed footprint, and each commenced or accepted
        order that is blocked, accepted or stopped, oldest first.

    """
    latest = {
        str(row.extra["order"]): row.extra for row in ledger.query(event_type="order_transitioned")
    }
    fenced = []
    for order, move in latest.items():
        state = str(move["to_state"])
        package = str(move["work_package"])
        if state == "frozen":
            footprint = sealed_footprint(ledger, package)
            fenced.append(
                FencedPackage(
                    work_package=package, order=order, reason="frozen", footprint=footprint or None
                )
            )
            continue
        if state in _ORDER_FENCEABLE and (fence := _fenced_order(ledger, package, order, state)):
            fenced.append(fence)
    return fenced


def _fenced_order(ledger: Ledger, package: str, order: str, state: str) -> FencedPackage | None:
    """Read whether a commenced or accepted order holds the fence (rulings 58, 218 and 219).

    Returns:
        The order's fence when it is blocked, accepted or stopped, else None.

    """
    held = holds(ledger, package, order)
    # One read of the stopping exit per order, none for an accepted order nothing holds.
    stopped = (bool(held) or state != "accepted") and order_took_stopping_exit(ledger, order)
    if held:
        reason = "blocked"
    elif state == "accepted":
        reason = "accepted"
    elif stopped:
        reason = "stopped"
    else:
        return None
    # Ruling 218: a rework remedy standing alone on the order admits its footprint, and
    # ruling 219: never on an order a stopping exit stopped, so no remedy is read there.
    remedied = (
        bool(held)
        and not stopped
        and all(remedies_rework(ledger, hold, package, order, stopped=False) for hold in held)
    )
    return FencedPackage(
        work_package=package,
        order=order,
        reason=reason,
        held_by=held,
        admits=(sealed_footprint(ledger, package) or ()) if remedied else None,
        stopped=stopped,
    )


def _close(work_package: str) -> str:
    return (
        f"`uv run gz wp close {work_package} --decision <decision> --attestor <who> "
        "--residual-risk <text> --evidence <text>`"
    )


def _order_recovery(fence: FencedPackage) -> str:
    wp, order = fence.work_package, fence.order
    if fence.reason == "frozen":
        return (
            f"read the order's tags with `uv run gz wp tag show`, have its Repair dispatch "
            f"hang each (`uv run gz wp tag hang <TAG-id> --dispatch D-<id>`), then commence "
            f"it with `uv run gz wp order commence {order} --evidence <text>`, which lifts "
            "this fence; if the order is blocked, the resolution its stop's refusal names "
            f"comes first (`uv run gz wp runs` reads {wp}'s runs). A write outside the "
            "footprint is not held"
        )
    close = (
        f"the operator closes it through Gate 5 at the order with `uv run gz wp order close "
        f"{order} --decision <decision> --attestor g0 --attestation-text <words> --evidence "
        "<text>`, which lifts this fence (RP-12 rulings 58 and 73)"
    )
    if fence.reason == "blocked":
        return _blocked_recovery(fence)
    return {
        "accepted": f"acceptance has ended the order's work, so {close}",
        "stopped": (
            f"the order takes no further repair: run `uv run gz wp order accept {order} "
            f"--evidence <text>`, which excuses a stopped order its proof, then {close}"
        ),
    }[fence.reason]


def _blocked_recovery(fence: FencedPackage) -> str:
    """Name the answer the run's own stop takes next, and its resolver (RP-12 ruling 13).

    Returns:
        The recovery; an exit is named only on the operator's decision owed, the bound's,
        and no answer on a rework stop whose order took a stopping exit (ruling 219).

    """
    hold = fence.held_by[0]
    if fence.stopped and hold.trigger in REWORK_STOPS:
        return (
            f"{stopped_rework_stands(hold)}; if the fence still holds, its next refusal names "
            "the next step"
        )
    bound = (
        ", adding `--exit <exit>` if the block found a subject at the bound"
        if hold.trigger == "operator-decision"
        else ""
    )
    remedy = (
        "; its authorized remedy admits writes inside the order's sealed footprint alone "
        "(RP-12 ruling 218)"
        if fence.admits is not None
        else ""
    )
    return (
        f"the {hold.resolver} answers the {hold.trigger} stop and {hold.lift()} records it"
        f"{bound}{remedy}; if the fence still holds, its next refusal names the next step"
    )


def _reached(fence: FencedPackage) -> tuple[Hold, ...]:
    """Read the stops that hold a blocked run from another run, when none stands on it.

    Returns:
        The reaching stops, or none when the run's own stop leads (rulings 59 and 210).

    """
    held = fence.held_by
    if fence.reason != "blocked" or not held or held[0].stands_on(fence.work_package, fence.order):
        return ()
    return held


def _recovery(fence: FencedPackage) -> str:
    """Name the fence's next step, and every other stop a run held twice still waits on.

    Returns:
        The recovery.

    """
    base = _first_recovery(fence)
    also = fence.held_by[1:]
    if fence.reason != "blocked" or not also or _reached(fence):
        return base
    by = "; and by ".join(hold.describe() for hold in also)
    lifts = " and ".join(hold.lift() for hold in also)
    return (
        f"{base}; it is also held by {by}, until {lifts} records its resolution (RP-12 ruling 210)"
    )


def _first_recovery(fence: FencedPackage) -> str:
    if reached := _reached(fence):
        lifts = " and ".join(hold.lift() for hold in reached)
        return (
            f"the stop's resolver answers and {lifts} records it, on the run the stop stands on, "
            "since this run has no block of its own to lift (RP-12 rulings 59 and 210); if "
            "the fence still holds, its next refusal names the next step"
        )
    if fence.order is not None:
        return _order_recovery(fence)
    if fence.cause is not None:
        cause = fence.cause.rstrip(".")
        return f"repair the row the holding read names, then write again: {cause}"
    if fence.reason == "blocked":
        return _blocked_recovery(fence)
    wp = fence.work_package
    return {
        "accepted": (
            "acceptance has ended the work, so the operator closes the package through "
            f"Gate 5: {_close(wp)}"
        ),
        "stopped": (
            "the package takes no further repair: commence it if it never commenced, run "
            f"`uv run gz wp accept {wp} --evidence <text>`, then the operator closes it "
            f"through Gate 5: {_close(wp)}"
        ),
        "unreadable": (
            "run `uv run gz validate --ledger`, repair what it names, and write again; the "
            "ledger is written only through `gz` verbs"
        ),
    }[fence.reason]


def _why(fence: FencedPackage) -> str:
    if fence.reason == "unreadable" and fence.cause is not None:
        return (
            "a ledger row the holding read cannot parse leaves no stop's reach showable, so "
            "every production write is held (RP-12 rulings 148, 157 and 212)"
        )
    if fence.reason == "unreadable":
        return "the ledger or `.gzkit.json` cannot be read, so no work package's state can be shown"
    if fence.reason == "frozen":
        held = (
            "its sealed footprint"
            if fence.footprint is not None and len(fence.footprint) > 0
            else "the whole tree, its seal empty"
        )
        return (
            f"order {fence.order} of work package {fence.work_package} is frozen and not "
            f"commenced, and it holds {held}: work before commencement lands on a surface "
            "before its tag hangs (refusal 2; RP-12 rulings 108, 116 and 147)"
        )
    if reached := _reached(fence):
        run = (
            f"work package {fence.work_package}"
            if fence.order is None
            else f"order {fence.order} of work package {fence.work_package}"
        )
        by = "; and by ".join(hold.describe() for hold in reached)
        return (
            f"{run} is held by {by}, and `gz wp dispatch` refuses implementing work on a held "
            "run, so a write here would step around that refusal (RP-12 rulings 58 and 210)"
        )
    if fence.order is not None:
        return (
            f"order {fence.order} of work package {fence.work_package} is {fence.reason}, and "
            "`gz wp dispatch --order` refuses implementing work on it, so a write here would "
            "step around that refusal (RP-12 ruling 58)"
        )
    return (
        f"work package {fence.work_package} is {fence.reason}, and `gz wp dispatch` refuses "
        "implementing work on it, so a write here would step around that refusal"
    )


def work_package_write_message(fence: FencedPackage, rel_path: str) -> str:
    """Render why a production WRITE is refused while a package holds the fence.

    Returns:
        The refusal, with the governed next step.

    """
    return (
        f"BLOCKED: `{rel_path}` is a production write.\n\n"
        f"WHY: {_why(fence)} (GHI #1206).\n\n"
        f"NEXT STEP: {_recovery(fence)}. Do not work around this gate (AGENTS.md § Behavior "
        "Rules: a blocking hook is diagnosed, never worked around). `tests/**` stays open."
    )


def work_package_commit_message(fence: FencedPackage, rel_paths: list[str]) -> str:
    """Render why a COMMIT carrying production code is refused while a package holds the fence.

    Returns:
        The refusal, with the governed next step.

    """
    listed = "\n".join(f"  - {path}" for path in sorted(rel_paths))
    return (
        f"BLOCKED: this commit carries production code.\n\nStaged production paths:\n{listed}\n\n"
        f"WHY: {_why(fence)} (GHI #1206).\n\n"
        f"NEXT STEP: {_recovery(fence)}. Unstage the paths above to commit anything else; "
        "`tests/**` stays committable. Do not pass `--no-verify`."
    )
