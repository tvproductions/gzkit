"""The work-package Layer-2 writers (drydock RO-5 tranche 1).

`docs/governance/harbor-ro5-work-packages.md`: a work package's lifecycle lives
only in the ledger, as `work_package_transitioned` (ruling 5 as amended
2026-10-28: `initiated`, `frozen`, `commenced`, `accepted`, `closed`), and every
change to it rides `work_package_changed`, naming its rung on the change ladder
(amendment 3) or the alteration or departure from specification it records
(amendment 4). The shape is the operator's tranche-1 ruling of 2026-10-28,
"Accept as drafted (Recommended)". A repair package moves only `initiated` to
`closed`: its orders freeze, commence, accept and close through Gate 5 (RP-12
ruling 44), and its close keeps the payload every close carries less a decision
of its own, refused until at least one order is closed and while any is not, and
records each order's decision and the REQs a proceed holds (rulings 62, 76, 78,
79).

The `gz wp` verbs call these writers (tranche 2). Both writers take the parsed
catalog and the ledger as parameters, read the current state from the ledger
rather than the caller, and refuse a move or a change the ruled grammar does not
allow, writing nothing.
"""

from typing import TYPE_CHECKING, Literal, NoReturn, TypeGuard, get_args

from pydantic import BaseModel, ConfigDict, Field

from gzkit.attestor import OperatorActRefusal, operator_mark, stamped_act_refusal
from gzkit.catalog_ledger import outcome_state
from gzkit.core.domain.identifiers import same_package
from gzkit.events import (
    ANSWER_EVIDENCE,
    ESCALATED_ANSWERS,
    EVIDENCE,
    INSPECTOR_ESCALATION_ANSWERS,
    STOP_ANSWERS,
    BaselinedReq,
    InspectorStopTrigger,
    StopAnswer,
    StopReach,
    StopResolver,
    StopTrigger,
    WorkPackageChangedEvent,
    WorkPackageDecision,
    WorkPackageIssueClosedEvent,
    WorkPackageRung,
    WorkPackageState,
    WorkPackageTransitionedEvent,
    stop_route,
    stop_trigger,
    unblock_clears,
)
from gzkit.models.catalog import CatalogReq, RepairReq
from gzkit.mx.inspection_points import final_point_id, final_signed, owes_final, unsigned_points
from gzkit.mx.record_rows import open_inspector_lines
from gzkit.mx.tag_rows import order_tags, tag_issues

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from gzkit.events import TagIssuedEvent
    from gzkit.ledger import Ledger, LedgerEvent
    from gzkit.models.catalog import Catalog, WorkPackage

_STOP_ROWS = frozenset({"work_package_blocked", "work_package_unblocked"})
#: The operator's mark on every act of theirs, as a refusal names it (RP-12 ruling 225).
OPERATOR_WORDS_FLAGS = " --attestor g0 --operator-text <words>"
#: The triggers whose remedy is authorized before the stop clears on its evidence (215).
_REMEDIED: frozenset[StopTrigger] = frozenset({"rework", "tag-discrepancy"})
#: The stops that admit their own order's rework: rework once its remedy is authorized
#: (ruling 218), and the inspector's deficiency from its booking, which takes no remedy
#: authorized and is answered by the buy-back alone (rulings 213 and 252).
REWORK_STOPS: frozenset[StopTrigger] = frozenset({"rework", "inspector-deficiency"})


class Hold(BaseModel):
    """One standing stop and the run it stands on (RP-12 rulings 11, 12 and 210).

    A stop stands on one run, its order or, with none, its package (ruling 59), until
    its resolver's clearing answer on that run lifts it (ruling 13); its reach says
    what else it holds. An escalate or a remedy authorized clears nothing and is
    carried here (rulings 215 and 216).
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    work_package: str = Field(..., description="The package the stop is booked on")
    order: str | None = Field(None, description="The order it stands on; None on the package")
    trigger: StopTrigger = Field(..., description="Its trigger, a pre-206 block's read (206)")
    reach: StopReach = Field(..., description="What it holds, read from its trigger (11, 207)")
    surface: str | None = Field(None, description="The surface a surface stop holds (ruling 11)")
    resolver: StopResolver = Field(
        ..., description="Who answers it now: its trigger's, the operator once escalated (216)"
    )
    escalated: bool = Field(
        default=False, description="Escalated by the coordinator (216) or an import (258)"
    )
    escalated_for: InspectorStopTrigger | None = Field(
        None, description="The inspector's typed stop its import escalated it for (258)"
    )
    remedy_since: str | None = Field(
        None, description="The ts its remedy was authorized at; None before (ruling 215)"
    )
    booked_at: str = Field(..., description="The ts the stop was booked at")

    def stands_on(self, work_package: str, order: str | None) -> bool:
        """Say whether the stop stands on this run itself, not reaching it from another.

        Returns:
            True when the run is the stop's own.

        """
        return (self.work_package, self.order) == (work_package, order or None)

    def next_answers(self) -> tuple[StopAnswer, ...]:
        """Read the answers the stop takes now (RP-12 rulings 13, 215 and 216).

        Returns:
            The operator's two once escalated, or the one an inspector's typed stop fits
            (ruling 258); for rework and a tag discrepancy the remedy's authorization, then
            its clearing answer; else the trigger's own.

        """
        if self.escalated_for is not None:
            return (INSPECTOR_ESCALATION_ANSWERS[self.escalated_for],)
        if self.escalated:
            return ESCALATED_ANSWERS
        answers = STOP_ANSWERS[self.trigger]
        if self.trigger in _REMEDIED:
            return answers[1:] if self.remedy_since is not None else answers[:1]
        return answers

    def lift(self) -> str:
        """Compose the unblocks that answer the stop next, on the run it stands on.

        Returns:
            Each next answer's command, its evidence and the operator's words where the
            resolver is the operator, joined with " or ".

        """
        on = "" if self.order is None else f" --order {self.order}"
        words = OPERATOR_WORDS_FLAGS if self.resolver == "operator" else ""
        return " or ".join(
            f"`uv run gz wp unblock {self.work_package}{on} --answer {answer}"
            f"{_typed(answer)}{words}`"
            for answer in self.next_answers()
        )

    def operator_lift(self) -> str:
        """Compose the operator's lift of the stop, without a resolution (rulings 222, 223).

        Returns:
            The `gz wp unblock --lift` command on the run the stop stands on.

        """
        on = "" if self.order is None else f" --order {self.order}"
        return f"`uv run gz wp unblock {self.work_package}{on} --lift{OPERATOR_WORDS_FLAGS}`"

    def describe(self) -> str:
        """Say what the stop is and what it holds.

        Returns:
            One clause naming the trigger, the run it stands on and its reach.

        """
        run = (
            self.work_package
            if self.order is None
            else f"order {self.order} of {self.work_package}"
        )
        held = {
            "surface": f"{self.surface} across every order that touches it",
            "package": f"{self.work_package} and every order in it",
            "order": "that order",
        }[self.reach]
        return f"the {self.trigger} stop on {run}, which holds {held}"


def _typed(answer: StopAnswer) -> str:
    cited = ANSWER_EVIDENCE[answer]
    return "" if cited is None else EVIDENCE[cited].typed()


def _hold(row: LedgerEvent) -> Hold:
    order = row.extra.get("order") or None
    trigger = stop_trigger(row.extra)
    reach, resolver = stop_route(trigger, order)
    return Hold(
        work_package=str(row.extra["work_package"]),
        order=order,
        trigger=trigger,
        reach=reach,
        surface=row.extra.get("surface") or None,
        resolver=resolver,
        booked_at=row.ts,
    )


def _standing(ledger: Ledger) -> dict[tuple[str, str | None], Hold]:
    """Read each run's standing stop, with the answers that cleared nothing carried on it.

    A block seats a stop on its run; a clearing answer lifts it; an escalate or a remedy
    authorized keeps it standing, re-seated at that row (RP-12 rulings 13, 215 and 216),
    an import's escalation with the inspector's typed stop it carries, and the operator's
    answer to it hands the stop back to the inspector (ruling 258).

    Returns:
        Each standing stop, keyed by its package and its order or None, in the order
        their runs last moved.

    """
    standing: dict[tuple[str, str | None], Hold] = {}
    for row in ledger.query():
        if row.event not in _STOP_ROWS:
            continue
        run = (str(row.extra.get("work_package")), row.extra.get("order") or None)
        held = standing.pop(run, None)
        if row.event == "work_package_blocked":
            standing[run] = _hold(row)
        elif held is not None and not unblock_clears(row.extra):
            standing[run] = held.model_copy(update=_reseated(held, row))
    return standing


def _reseated(held: Hold, row: LedgerEvent) -> dict[str, object]:
    """Read how an answer that clears nothing re-seats the stop it stands on (13, 215, 216).

    An escalate hands it to the operator, an import's with the inspector's typed stop it
    carries; the operator's answer to that escalation hands it back as the inspector's
    deficiency, its trigger's resolver again (ruling 258); a buy-back leaving another
    point's lines open leaves it as it stood (ruling 260); a remedy authorized dates it.

    Returns:
        The hold's fields the row changes.

    """
    if row.extra.get("handed_back"):
        _reach, resolver = stop_route(held.trigger, held.order)
        return {"escalated": False, "escalated_for": None, "resolver": resolver}
    if row.extra.get("stop_stands"):
        return {}
    if row.extra.get("answer") == "escalate":
        inspector_stop = row.extra.get("inspector_stop") or {}
        return {
            "escalated": True,
            "resolver": "operator",
            "escalated_for": inspector_stop.get("trigger"),
        }
    return {"remedy_since": row.ts}


def standing_stop(ledger: Ledger, work_package: str, order: str | None = None) -> Hold | None:
    """Read the stop standing on one run itself, its order or its package (RP-12 ruling 59).

    What an unblock answers and a second block is refused on: the run's own record, not
    the stops that reach it from other runs (`holds`).

    Returns:
        The run's standing stop, or None when no stop stands on the run itself.

    """
    return _standing(ledger).get((work_package, order or None))


def is_inspector_deficiency(hold: Hold | None) -> TypeGuard[Hold]:
    """Read whether *hold* is an order's inspector's deficiency, escalated or not (252, 258).

    The one test the buy-back's brief, its import and the import's stop share (ruling 265).

    Returns:
        True when the stop stands and its trigger is `inspector-deficiency`.

    """
    return hold is not None and hold.trigger == "inspector-deficiency"


def _order_surfaces(issues: Sequence[TagIssuedEvent], order: str) -> set[tuple[str, str]]:
    return {(issue.surface_kind, issue.surface_name) for issue in issues if issue.order == order}


def _stop_surfaces(issues: Sequence[TagIssuedEvent], surface: str) -> set[tuple[str, str]]:
    """Read a surface stop's surface as the registry named it, from the tags written so.

    Returns:
        Each (kind, registry name) a tag issued on the surface as written carries, or the
        surface's own split when no tag was written that way.

    """
    keys: set[tuple[str, str]] = {
        (issue.surface_kind, issue.surface_name) for issue in issues if issue.surface == surface
    }
    kind, _, name = surface.partition(":")
    return keys or {(kind, name)}


def _is_live(ledger: Ledger, order: str) -> bool:
    """Say whether an order can still act, as ruling 210's "live" reads (RP-12 ruling 211).

    Every order not closed, and one Gate 5 paused while a tag its acceptance carried
    still hangs, which still clears that tag (ruling 187).

    Returns:
        True when the order is live.

    """
    # Cycle avoidance: `gzkit.order_ledger` imports this module.
    from gzkit.order_ledger import holds_paused_carry, order_state  # noqa: PLC0415

    return order_state(ledger, order) != "closed" or holds_paused_carry(ledger, order)


#: The characters that make a footprint entry a glob (`fnmatch`'s, which the fence reads).
_WILDCARDS = frozenset("*?[")


def _bare_path(path: str) -> str:
    """Normalize a path or footprint entry: forward slashes, no leading `./`, no trailing `/`.

    Returns:
        The path as the reach compares it.

    """
    bare = path.strip().replace("\\", "/")
    while bare.startswith("./"):
        bare = bare[2:]
    return bare.rstrip("/")


def _literal_prefix(entry: str) -> str:
    """Read a footprint entry's literal prefix: its whole segments before the first wildcard.

    Returns:
        The prefix, empty when the first segment holds a wildcard.

    """
    segments = entry.split("/")
    literal = next(
        (i for i, segment in enumerate(segments) if _WILDCARDS & set(segment)), len(segments)
    )
    return "/".join(segments[:literal])


def _entry_reaches(entry: str, surface: str) -> bool:
    """Say whether one footprint entry works at or under a directory surface (ruling 231).

    A path entry reaches when it is at or under the surface; a glob when its literal
    prefix is at, above or below it, so `src/**/*.py` reaches `src/gzkit/sub`.

    Returns:
        True when the entry reaches the surface.

    """
    if not _WILDCARDS & set(entry):
        return entry == surface or entry.startswith(f"{surface}/")
    prefix = _literal_prefix(entry)
    return (
        not prefix
        or prefix == surface
        or prefix.startswith(f"{surface}/")
        or surface.startswith(f"{prefix}/")
    )


def _footprint_reaches(ledger: Ledger, work_package: str, path: str) -> bool:
    """Say whether a package's sealed footprint works at a `path:` surface (rulings 210, 231).

    The footprint covers the path, or holds an entry at or under it, so a stop on a
    directory reaches an order whose seal is a file inside that directory; a glob entry
    reaches when its literal prefix is at, above or below the path.

    Returns:
        True when the footprint covers the path or has an entry that reaches it.

    """
    footprint = sealed_footprint(ledger, work_package)
    if footprint is None or len(footprint) == 0:
        return False
    # The matcher brings git_sync with it, so it is read only for a path surface stop,
    # keeping every other read light, as the fence reads it (`FencedPackage.holds`).
    from gzkit.hooks.obpi import allow_pattern, path_is_allowlisted  # noqa: PLC0415

    surface = _bare_path(path)
    entries = [_bare_path(m) for m in footprint]
    if path_is_allowlisted(surface, [allow_pattern(m) for m in footprint]):
        return True
    # Ruling 231: an entry at or under the surface's path, compared by whole segments.
    return any(_entry_reaches(entry, surface) for entry in entries if entry)


def _reaches(
    ledger: Ledger,
    hold: Hold,
    run: tuple[str, str | None],
    issues: Sequence[TagIssuedEvent],
) -> bool:
    """Say whether a standing stop holds a run (RP-12 rulings 11, 44, 59, 209 to 211).

    Its own run always. A package stop holds its package and every order in it, the
    package's run being its orders' (ruling 44). A surface stop holds every live order
    (ruling 211) with a tag issued on its surface and, on a `path:` surface, every live
    order whose package's sealed footprint covers the path or holds an entry at or under
    it (ruling 231); a control surface reaches by its tags alone (ruling 210).

    Returns:
        True when the stop holds the run.

    """
    work_package, order = run
    if hold.stands_on(work_package, order):
        return True
    if hold.reach == "package":
        return hold.work_package == work_package
    if hold.reach != "surface" or order is None or hold.surface is None:
        return False
    keys = _stop_surfaces(issues, hold.surface)
    touches = bool(keys & _order_surfaces(issues, order)) or any(
        kind == "path" and _footprint_reaches(ledger, work_package, name) for kind, name in keys
    )
    return touches and _is_live(ledger, order)


def holds(ledger: Ledger, work_package: str, order: str | None = None) -> tuple[Hold, ...]:
    """Read every standing stop that holds a run: the one holding read (RP-12 O5 task 2).

    Dispatch, the lifecycle moves, the tag verbs, the maintenance record's entries and
    both arms of the production-write fence read a run as held through this alone, so a
    stop's reach (ruling 11) holds the same acts everywhere. ``order`` names an order of
    ``work_package``; None reads the package's own run.

    Returns:
        The holding stops, the run's own first, then in the order their runs last moved.

    """
    run = (work_package, order or None)
    standing = list(_standing(ledger).values())
    reaching = [hold for hold in standing if hold.reach == "surface" and not hold.stands_on(*run)]
    # The tag rows are read once, and only when a surface stop could reach the run.
    issues = tag_issues(ledger) if reaching and order is not None else []
    held = [hold for hold in standing if _reaches(ledger, hold, run, issues)]
    return tuple(sorted(held, key=lambda hold: not hold.stands_on(*run)))


def is_held(ledger: Ledger, work_package: str, order: str | None = None) -> bool:
    """Read whether any standing stop holds a run (`holds`).

    Returns:
        True while a stop on the run, or one whose reach covers it, stands.

    """
    return bool(holds(ledger, work_package, order))


def hold_refusal(
    ledger: Ledger,
    work_package: str,
    order: str | None,
    *,
    own: Callable[[Hold], str],
    acts: str,
    admits: Callable[[Hold], bool] | None = None,
) -> str | None:
    """Say that a held run does not act, or None when nothing holds the act.

    ``admits`` names the holds that admit this act, a remedy's acts under its
    authorization (RP-12 rulings 215 and 218): the act passes only when every hold
    on the run admits it, and the refusal names the holds that do not. ``own`` writes
    the act's refusal for a stop on the run itself; a stop reaching it from another
    run is named with the unblock that answers it, on that run (ruling 210), after
    ``own`` when both stand, so answering the run's own stop is not read as the whole
    way. A rework stop on an order a stopping exit stopped takes no answer that can
    clear it, so its refusal says so in place of ``own``'s unblock (ruling 219).

    Returns:
        The refusal, or None.

    """
    held = tuple(
        hold for hold in holds(ledger, work_package, order) if admits is None or not admits(hold)
    )
    if not held:
        return None
    own_stop = held[0].stands_on(work_package, order)
    reaching = held[1:] if own_stop else held
    named = f"Work package {work_package}" if order is None else f"Order {order}"
    first = (
        f"{named} is blocked on the {held[0].resolver}, and a blocked run's {acts} are held. "
        f"{stopped_rework_stands(held[0])}."
        if own_stop and rework_on_a_stopped_order(ledger, held[0])
        else own(held[0])
    )
    if not reaching:
        return first
    by = "; and by ".join(hold.describe() for hold in reaching)
    lifts = " and ".join(hold.lift() for hold in reaching)
    if own_stop:
        return (
            f"{first} It is also held by {by} (RP-12 rulings 11 and 210), until {lifts} "
            "records its resolution."
        )
    return (
        f"{named} is held by {by}, and a held run's acts are held, its {acts} among them "
        f"(RP-12 rulings 11 and 210). Act again once {lifts} records its resolution."
    )


def remedies_rework(
    ledger: Ledger,
    hold: Hold,
    work_package: str,
    order: str | None,
    *,
    stopped: bool | None = None,
) -> bool:
    """Say whether a stop admits its own order's rework (rulings 218 and 252).

    A rework stop once its remedy is authorized, and an inspector's deficiency from its
    booking (ruling 252), admit the performer's dispatch on the stopped order, its entries
    and the production writes inside its sealed footprint; every other act stays held. An
    order that took a stopping exit takes no further repair, so the remedy admits nothing
    there: the stopping exit outranks it, failing closed (ruling 219). ``stopped`` is that
    exit as a caller reading many holds on the order has read it once; None reads it here.

    Returns:
        True when the hold is a rework stop on this run with its remedy authorized, or an
        inspector's deficiency on it, on an order that took no stopping exit.

    """
    admitting = hold.trigger == "inspector-deficiency" or (
        hold.trigger == "rework" and hold.remedy_since is not None
    )
    if order is None or not (admitting and hold.stands_on(work_package, order)):
        return False
    return not (_took_stopping_exit(ledger, order) if stopped is None else stopped)


def _took_stopping_exit(ledger: Ledger, order: str) -> bool:
    # Cycle avoidance: `gzkit.order_ledger` imports this module.
    from gzkit.order_ledger import order_took_stopping_exit  # noqa: PLC0415

    return order_took_stopping_exit(ledger, order)


def rework_on_a_stopped_order(ledger: Ledger, hold: Hold) -> bool:
    """Say whether a rework stop stands on an order a stopping exit stopped (ruling 219).

    An inspector's deficiency is one too (ruling 252): its buy-back cites rework entries,
    which a stopped order cannot book.

    Returns:
        True when no answer can clear the stop: its remedy admits nothing on that order,
        so no entry can be booked for rework done or the buy-back.

    """
    return (
        hold.trigger in REWORK_STOPS
        and hold.order is not None
        and _took_stopping_exit(ledger, hold.order)
    )


def stopped_rework_stands(hold: Hold) -> str:
    """Say why a rework stop on a stopped order cannot clear by answer (rulings 219 and 223).

    Returns:
        The sentence, unpunctuated at its end, naming the operator's lift without a
        resolution and no answer, since none can succeed.

    """
    return (
        f"Order {hold.order} took a stopping exit and takes no further repair, so ruling 219 "
        "holds it and the rework remedy admits nothing there: no entry can be booked for "
        "rework done or a buy-back, so no answer clears the stop, and it stands until the "
        "operator lifts "
        f"it without a resolution, {hold.operator_lift()} (RP-12 rulings 222 and 223)"
    )


def _remedied_surface(hold: Hold, issues: Sequence[TagIssuedEvent]) -> set[tuple[str, str]]:
    if hold.trigger != "tag-discrepancy" or hold.remedy_since is None or hold.surface is None:
        return set()
    return _stop_surfaces(issues, hold.surface)


def remedies_restoration(hold: Hold, order: str | None, issues: Sequence[TagIssuedEvent]) -> bool:
    """Say whether a tag discrepancy's remedy admits a Restoration dispatch on an order.

    Its order holds a tag issued on the stopped surface (RP-12 rulings 215 and 218).
    ``issues`` is the ledger's tag issues, read once by the caller (`tag_issues`).

    Returns:
        True when the remedy is authorized and the order is tagged on the surface.

    """
    keys = _remedied_surface(hold, issues)
    if not keys or order is None:
        return False
    return bool(keys & _order_surfaces(issues, order))


def remedies_tag_clear(hold: Hold, issue: TagIssuedEvent, issues: Sequence[TagIssuedEvent]) -> bool:
    """Say whether a tag discrepancy's remedy admits the clear of one tag (rulings 215, 218).

    The clear of a tag on the stopped surface; the coordinator's clearance is not
    admitted, the clear reusing the one already authorized. ``issues`` is the ledger's
    tag issues, read once by the caller (`tag_issues`).

    Returns:
        True when the remedy is authorized and the tag is issued on the surface.

    """
    return (issue.surface_kind, issue.surface_name) in _remedied_surface(hold, issues)


STATES: tuple[str, ...] = get_args(WorkPackageState)
#: Each kind's lifecycle: a work package's five states, a repair package's two (ruling 44).
LIFECYCLES: dict[str, tuple[str, ...]] = {"work": STATES, "repair": ("initiated", "closed")}
RUNGS: tuple[str, ...] = get_args(WorkPackageRung)

#: The payload fields each target state carries; any other is refused.
_STATE_FIELDS: dict[str, frozenset[str]] = {
    "initiated": frozenset({"operator_text"}),
    "frozen": frozenset({"baseline", "risk_note", "review_receipt", "approved_alterations"}),
    "commenced": frozenset(),
    "accepted": frozenset(),
    "closed": frozenset(
        {"decision", "residual_risk", "configuration_changes", "open_departures", "operator_text"}
    ),
}
_MOVE_FIELDS = frozenset({"work_package", "to_state", "evidence", "attestor"})


class IssueClosure(BaseModel):
    """One requested `work_package_issue_closed` record (ruling 10)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    work_package: str = Field(..., description="The repair package's id")
    issue: int = Field(..., description="The GitHub issue closed")
    commit: str = Field(..., description="The fix's commit SHA")
    reviewer: str = Field(..., description="The reviewer who confirmed the fix")


class WorkPackageLedgerError(ValueError):
    """A work-package event the ruled grammar refuses; nothing was written."""


class TransitionRequest(BaseModel):
    """One requested `work_package_transitioned` move and its state-specific fields."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    work_package: str = Field(..., description="The work package's id")
    to_state: str = Field(..., description="The state to move to")
    evidence: str = Field(..., description="What justifies the move")
    attestor: str | None = Field(None, description="The Gate 5 attestor, at closed")
    operator_text: str | None = Field(None, description="The operator's words, at initiated")
    baseline: tuple[BaselinedReq, ...] = Field((), description="The frozen REQ baseline")
    risk_note: str | None = Field(None, description="The short risk note, at frozen")
    review_receipt: str | None = Field(None, description="The nine-criteria review receipt")
    approved_alterations: tuple[str, ...] = Field((), description="Alterations approved")
    decision: WorkPackageDecision | None = Field(None, description="The Gate 5 decision")
    residual_risk: str | None = Field(None, description="The residual risk, at closed")
    configuration_changes: tuple[str, ...] = Field((), description="Alterations accounted")
    open_departures: tuple[str, ...] = Field((), description="Departures still open")


class ChangeRequest(BaseModel):
    """One requested `work_package_changed` change."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    work_package: str = Field(..., description="The work package's id")
    rung: str = Field(..., description="The ladder rung, which decides who approves (221)")
    attestor: str | None = Field(None, description="The operator, on the operator's rungs")
    operator_text: str | None = Field(None, description="The operator's words, verbatim (225)")
    change: str = Field(..., description="The change made")
    superseded: str | None = Field(None, description="The superseded content, kept")
    work_stopped: bool = Field(default=False, description="True on a change order")
    supplement: str | None = Field(None, description="The supplement's work package id")
    item: str | None = Field(None, description="The alteration or departure id")
    modules: tuple[str, ...] = Field((), description="Paths a change order adds to the footprint")
    stop: str | None = Field(
        None, description="The booking of the stop it answers, on two rungs (RP-12 ruling 232)"
    )


#: The events that name a package: a package any of them names is booked (RO-5 ruling 6).
BOOKING_EVENTS = (
    "work_package_transitioned",
    "work_package_changed",
    "work_package_issue_closed",
    "work_package_dispatched",
    "work_package_blocked",
    "work_package_unblocked",
    "order_transitioned",
)


def booked_work_package_ids(
    ledger: Ledger, *, stream: Literal["live", "history"] = "live"
) -> set[str]:
    """Read every package the ledger names, so none is dropped from the store or reused.

    The store keeps every package the live stream names (`gz validate --catalog`); the minter
    reads ``history``, a voided row included, so a number never returns (GHI #1351; RO-5
    ruling 6; RP-12 ruling 176).

    Returns:
        The package ids.

    """
    return {
        str(row.extra.get("work_package"))
        for event_type in BOOKING_EVENTS
        for row in ledger.query(event_type=event_type, stream=stream)
        if row.extra.get("work_package")
    }


def _refuse(message: str) -> NoReturn:
    raise WorkPackageLedgerError(message)


def _package(catalog: Catalog, work_package: str) -> WorkPackage:
    held = next((wp for wp in catalog.work_packages if wp.id == work_package), None)
    if held is None:
        _refuse(f"Work package {work_package!r} is not in data/catalog/work_packages.json.")
    return held


def work_package_lane(catalog: Catalog, work_package: str) -> str:
    """Read a package's lane, held once (ruling 4, RO-5 tranche 4).

    Returns:
        A repair package's stored lane; for a work package, `heavy` exactly
        when its outcome is user-facing (requirements model decision 10).

    """
    package = _package(catalog, work_package)
    if package.kind == "repair":
        return str(package.lane)
    outcome = next(o for o in catalog.outcomes if o.id == package.outcome)
    return "heavy" if outcome.user_facing else "lite"


def work_package_state(
    ledger: Ledger, work_package: str, *, stream: Literal["live", "evidence"] = "live"
) -> str | None:
    """Read the package's lifecycle state from the ledger.

    ``live`` reads the state in force. ``evidence`` counts a discharged move too, since that
    move did happen and only a void takes it away (operator, 2026-12-27).

    Returns:
        The state its last `work_package_transitioned` moved it to, or None before
        it is initiated.

    """
    moves = [
        row
        for row in ledger.query(event_type="work_package_transitioned", stream=stream)
        if same_package(row.extra.get("work_package"), work_package)
    ]
    return moves[-1].extra["to_state"] if moves else None


def package_rows(ledger: Ledger, event_type: str, work_package: str) -> list[LedgerEvent]:
    """Read one package's own rows of one event type.

    A row naming an order is that order's, never its package's: a block on an order
    holds that order alone (RP-12 ruling 59).

    Returns:
        The rows, oldest first.

    """
    return [
        row
        for row in ledger.query(event_type=event_type)
        if same_package(row.extra.get("work_package"), work_package) and not row.extra.get("order")
    ]


def frozen_baseline(ledger: Ledger, work_package: str) -> dict[str, int]:
    """Read the package's frozen baseline, REQ to revision.

    Returns:
        The baseline its `frozen` move recorded.

    """
    return {
        str(entry["req"]): int(entry["revision"])
        for row in package_rows(ledger, "work_package_transitioned", work_package)
        if row.extra.get("to_state") == "frozen"
        for entry in row.extra.get("baseline") or ()
    }


def _seals(ledger: Ledger, work_package: str) -> list[LedgerEvent]:
    """Read the freezes that seal a package's footprint, oldest first.

    The package's own `frozen` move, and each `frozen` move of an order in it, since an
    order's freeze seals its repair package's footprint (RP-12 ruling 56).

    Returns:
        The sealing rows, in ledger order.

    """
    kinds = {"work_package_transitioned", "order_transitioned"}
    return [
        row
        for row in ledger.query()
        if row.event in kinds
        and same_package(row.extra.get("work_package"), work_package)
        and row.extra.get("to_state") == "frozen"
    ]


def footprint_sealed(ledger: Ledger, work_package: str) -> bool:
    """Read whether a freeze, the package's or one of its orders', has sealed its footprint.

    Returns:
        True once the ledger holds the footprint, so a path no longer drops.

    """
    return bool(_seals(ledger, work_package))


def sealed_footprint(ledger: Ledger, work_package: str) -> tuple[str, ...] | None:
    """Read a package's sealed footprint from the ledger alone: the latest seal and later orders.

    The latest freeze's `modules`, the package's own or an order's (RP-12 ruling 56),
    plus each change order booked after it. Read by the frozen-order fence, which has
    no catalog (ruling 116).

    Returns:
        The paths, in the order they were declared; None before any freeze seals it.

    """
    frozen = _seals(ledger, work_package)
    if not frozen:
        return None
    seal = frozen[-1]
    orders = [
        row
        for row in package_rows(ledger, "work_package_changed", work_package)
        if row.ts > seal.ts and row.extra.get("rung") == "change_order"
    ]
    rows = (seal, *orders)
    return tuple(dict.fromkeys(str(m) for row in rows for m in row.extra.get("modules") or ()))


def declared_modules(ledger: Ledger, package: WorkPackage) -> tuple[str, ...]:
    """Read a package's footprint: what the latest freeze sealed, plus later change orders.

    Once frozen the ledger holds it, so an edited store moves nothing, as it lifts no
    fence (GHI #1206), and only a later change order adds to it. An order's freeze seals
    its repair package's footprint as the package's own does (RP-12 ruling 56). Before
    any freeze the record is the only declaration there is.

    Returns:
        The paths, in the order they were declared.

    """
    sealed = sealed_footprint(ledger, package.id)
    return package.modules if sealed is None else sealed


def store_modules(catalog: Catalog, package: WorkPackage) -> tuple[str, ...]:
    """Read the footprint the store declares for a package, which an order's freeze seals.

    A repair package declares its own; a work package reads its outcome's (RO-14 act 6,
    `gzkit.work_package_transit`), since an empty seal fences the whole tree (RP-12 ruling 147).

    Returns:
        The paths, in the order they were declared.

    """
    if package.kind == "repair":
        return package.modules
    return next(o.modules for o in catalog.outcomes if o.id == package.outcome)


def _check_baselined(
    held: dict[str, CatalogReq | RepairReq], package: WorkPackage, entry: BaselinedReq
) -> None:
    """One baseline entry: a catalog REQ of the work package's outcome, at that revision.

    Only a work package freezes; a repair package's orders freeze its repair REQs
    (RP-12 rulings 44 and 45).
    """
    req = held.get(entry.req)
    if req is None or req.revision != entry.revision:
        _refuse(f"{entry.req} at revision {entry.revision} is not a REQ the catalog holds.")
    if not isinstance(req, CatalogReq):
        _refuse(
            f"{entry.req} is a repair REQ held on {req.held_on}; a work package freezes "
            f"catalog REQs of its outcome {package.outcome} (RP-12 ruling 45). Freeze it "
            "without that REQ."
        )
    if req.member_of != package.outcome:
        _refuse(f"{entry.req} is a member of {req.member_of}, not {package.outcome}.")


def _check_frozen(
    catalog: Catalog, ledger: Ledger, package: WorkPackage, move: TransitionRequest
) -> None:
    """Freeze: risk note and receipt, a baseline at the catalog's revisions, every alteration.

    A work package that holds an order never freezes: it has two states, `initiated` and
    `closed`, and the freeze is its order's (operator, RP-5, 2026-12-22).
    """
    if orders := package_order_moves(ledger, package.id):
        _refuse(
            f"Work package {package.id} holds {', '.join(orders)}, so it stays initiated and "
            "its orders freeze their own REQs (the operator's RP-5 ruling of 2026-12-22). Run "
            "`uv run gz wp order freeze <order-id>` on the order instead."
        )
    if not (move.risk_note or "").strip() or not (move.review_receipt or "").strip():
        _refuse("A freeze carries the risk note and the reviewer's nine-criteria receipt.")
    if package.kind == "work" and not move.baseline:
        _refuse(f"Work package {package.id} freezes a REQ baseline; it is empty.")
    held = {req.id: req for req in catalog.reqs}
    for entry in move.baseline:
        _check_baselined(held, package, entry)
    planned = {alteration.id for alteration in package.alterations}
    if set(move.approved_alterations) != planned:
        _refuse(
            f"The operator approves each alteration at freeze: {sorted(planned)} are planned, "
            f"{sorted(move.approved_alterations)} were approved."
        )


def package_order_moves(
    ledger: Ledger, work_package: str, *, stream: Literal["live", "evidence"] = "live"
) -> dict[str, dict[str, object]]:
    """Read the latest move of each order in a package, from its `order_transitioned` rows.

    Every order is born on the ledger (RP-12 ruling 52), so the rows alone name them.
    ``stream`` selects the reading as `work_package_state`'s does.

    Returns:
        Each order's id to its latest move's fields, in the order the orders were opened.

    """
    latest: dict[str, dict[str, object]] = {}
    for row in ledger.query(event_type="order_transitioned", stream=stream):
        if same_package(row.extra.get("work_package"), work_package):
            latest[str(row.extra["order"])] = row.extra
    return latest


def open_work_naming(catalog: Catalog, ledger: Ledger, outcome: str) -> tuple[str, ...]:
    """Name each open package that delivers an outcome, with its orders still open (REQ-0027).

    A package is open from its initiation to its close, so one never initiated holds nothing.
    Both are acts, so a discharged one still counts and a voided one does not (operator,
    2026-12-27); its orders are read the same way.

    Returns:
        One phrase per open package, empty when none is open.

    """
    named = []
    for package in catalog.work_packages:
        if package.outcome != outcome:
            continue
        if work_package_state(ledger, package.id, stream="evidence") in {None, "closed"}:
            continue
        moves = package_order_moves(ledger, package.id, stream="evidence")
        orders = [order for order, move in moves.items() if move["to_state"] != "closed"]
        held = f"its open orders {', '.join(orders)}" if orders else "none of its orders open"
        named.append(f"package {package.id}, {held}")
    return tuple(named)


def withdrawn_outcome_refusal(ledger: Ledger, package: WorkPackage) -> str | None:
    """Say that a package's outcome is withdrawn, so none is written or initiated (REQ-0027).

    Returns:
        The refusal, or None.

    """
    if package.outcome is None or outcome_state(ledger, package.outcome)[0] != "withdrawn":
        return None
    return (
        f"Outcome {package.outcome} is withdrawn, so no package delivers it (REQ-0027). What "
        "is still wanted is a new outcome, admitted with `uv run gz catalog admit`."
    )


def package_held_reqs(ledger: Ledger, work_package: str) -> tuple[str, ...]:
    """Read the repair REQs that hold in a package (RP-12 ruling 78).

    A repair REQ holds at the revision an order of the package closed as `proceed`
    froze it, read from that order's latest `frozen` and its `closed` events, and at
    each REQ@revision a landed close named, read from its `closed` event's
    ``landed_reqs`` (REQ-0006-landed-close-credit-two).

    Returns:
        Each ``REQ@revision`` that holds, in the order the orders closed.

    """
    frozen: dict[str, list[dict[str, object]]] = {}
    held: list[str] = []
    for row in ledger.query(event_type="order_transitioned"):
        if not same_package(row.extra.get("work_package"), work_package):
            continue
        order = str(row.extra["order"])
        if row.extra.get("to_state") == "frozen":
            frozen[order] = list(row.extra.get("baseline") or [])
        elif row.extra.get("to_state") == "closed" and row.extra.get("decision") == "proceed":
            entries = [*frozen.get(order, []), *list(row.extra.get("landed_reqs") or [])]
            held += [f"{entry['req']}@{entry['revision']}" for entry in entries]
    return tuple(dict.fromkeys(held))


def _check_repair_close(ledger: Ledger, package: WorkPackage, move: TransitionRequest) -> None:
    """Refuse a repair close with its own decision, no order, an open one or a hung tag.

    Rulings 76 and 79 hold the close on its orders; ruling 30 and refusal 6 hold it on
    every tag its orders hung and nobody cleared, read through the leaf `order_tags`
    (ruling 141); ruling 249 on every (I) point they owe and no inspection signs; ruling 267
    on each frozen order's final inspection, signed after its last tag-out row (ruling 281);
    rulings 263 and 282 on every inspector's line its orders booked and nobody cleared.
    """
    if move.decision is not None:
        _refuse(
            f"Repair package {package.id} books no Gate 5 decision of its own: Gate 5 sits at "
            "each order, `uv run gz wp order close` (RP-12 rulings 30 and 76). Close it "
            "without --decision."
        )
    moves = package_order_moves(ledger, package.id)
    if not moves:
        _refuse(
            f"Repair package {package.id} has no order, so no Gate 5 is recorded for it; it "
            "closes once at least one order is closed through `uv run gz wp order close`. A "
            "package with no work is withdrawn by opening an order and closing it as "
            "terminate (RP-12 ruling 79)."
        )
    if open_orders := [order for order, row in moves.items() if row.get("to_state") != "closed"]:
        _refuse(
            f"Repair package {package.id} closes once every order is closed; "
            f"{', '.join(open_orders)} still stands open. Close each through Gate 5 with "
            "`uv run gz wp order close <order-id>` first (RP-12 ruling 76)."
        )
    if hung := [
        f"{tag} ({order})" for order in moves for tag in order_tags(ledger, order).hung_uncleared
    ]:
        _refuse(
            f"Repair package {package.id} closes only once every tag its orders hung is "
            f"cleared; {', '.join(hung)} still hangs (refusal 6, RP-12 rulings 30, 142 "
            "and 171). A closed order holds one when its acceptance carried the tag on an "
            "open due-by line and its Gate 5 paused it: the paused order clears it (ruling "
            "187). The coordinator authorizes the clearance (`uv run gz wp tag authorize "
            "<TAG-id>`), books a Restoration dispatch on the order (`uv run gz wp dispatch "
            f"{package.id} --order <order-id> --role Restoration --model <tier>`), its subagent "
            "runs `uv run gz wp tag clear <TAG-id> --dispatch D-<id> --position-found "
            "<position>`, and the carrying line is cleared citing that tag. The package stays "
            "open until then."
        )
    if unsigned := [point.point_id for order in moves for point in unsigned_points(ledger, order)]:
        _refuse(
            f"Repair package {package.id} closes only once every (I) point its orders owe "
            f"carries an accepted inspection with no finding; {', '.join(unsigned)} is "
            "unsigned (RP-12 rulings 14 and 249). Mint each point's QAI dispatch with `uv run "
            f"gz wp inspect {package.id} --order <order-id> --point <point> --model <tier>`, "
            "relay its brief, and import the review with `uv run gz wp acceptance <order-id> "
            "review --receipt <path>`."
        )
    if lines := [
        f"{open_line.line.discrepancy_id} ({order})"
        for order in moves
        for open_line in open_inspector_lines(ledger, order)
    ]:
        _refuse(
            f"Repair package {package.id} closes only once every inspector's line its orders "
            f"booked is cleared; {', '.join(lines)} still stands open (RP-12 rulings 263 and "
            "282). While an order's deficiency stands its buy-back clears them (`uv run gz wp "
            "unblock <WP-id> --order <order-id> --answer buy-back --review <id>`); otherwise the "
            "operator clears each on their words with `uv run gz wp discrepancy clear "
            "<DSC-id> --attestor <id> --operator-text <words> --root-cause <cause> "
            "--corrective-action <action>`."
        )
    if unfinal := [o for o in moves if owes_final(ledger, o) and not final_signed(ledger, o)]:
        _refuse(
            f"Repair package {package.id} returns to service on a read of its orders' final "
            f"inspections, and {', '.join(final_point_id(o) for o in unfinal)} carries no "
            "accepted inspection with no finding after its order's last tag hung or cleared "
            "(RP-12 rulings 14, 267 and 281). Mint each one, on the pause for a paused order "
            "and again for one a later tag hung or cleared: "
            f"`uv run gz wp inspect {package.id} --order <order-id> --point <order-id>/final "
            "--model <tier>`, then import the review with `uv run gz wp acceptance <order-id> "
            "review --receipt <path>`."
        )


def _check_closed(ledger: Ledger, package: WorkPackage, move: TransitionRequest) -> None:
    """Close: Gate 5's attestor and decision, the residual, every alteration accounted.

    A repair package's Gate 5 is its orders' (RP-12 ruling 76), so it carries no
    decision and waits for every order to close; its close is the operator's act, on the
    attestor and their words (rulings 32, 221 and 225). A work package's close is
    unchanged until RP-14 (ruling 76), so it takes no words.
    """
    if package.kind == "repair":
        _check_repair_close(ledger, package, move)
        mark = operator_mark(
            f"Repair package {package.id}'s close",
            move.attestor,
            move.operator_text,
            stamped=False,
            recovery="Close it again with both.",
        )
        if isinstance(mark, OperatorActRefusal):
            _refuse(mark.message)
    elif move.operator_text is not None:
        _refuse(
            f"Work package {package.id}'s close is Gate 5 as it stands until RP-14 moves "
            "construction onto the order (RP-12 ruling 76), and it takes no --operator-text, "
            "which a repair package's close carries (ruling 225). Close it without it."
        )
    if not (move.attestor or "").strip() or (package.kind != "repair" and move.decision is None):
        _refuse(
            f"Work package {package.id} closes only through Gate 5: an attestor and a decision."
        )
    if not (move.residual_risk or "").strip():
        _refuse(f"Work package {package.id} closes with its residual risk recorded.")
    if set(move.configuration_changes) != {a.id for a in package.alterations}:
        _refuse(
            f"Every alteration of {package.id} is accounted at close as a configuration change."
        )
    if not set(move.open_departures) <= {d.id for d in package.departures}:
        _refuse(f"An open departure named at close is not one of {package.id}'s departures.")


def _check_move(
    catalog: Catalog, ledger: Ledger, package: WorkPackage, move: TransitionRequest
) -> None:
    stray = sorted(move.model_fields_set - _MOVE_FIELDS - _STATE_FIELDS[move.to_state])
    if stray:
        _refuse(f"A move to {move.to_state} does not carry {', '.join(stray)}.")
    if move.attestor is not None and move.to_state != "closed":
        _refuse(f"A move to {move.to_state} carries no Gate 5 attestor.")
    if move.to_state == "initiated" and not (move.operator_text or "").strip():
        _refuse(f"Work package {package.id} is initiated on the operator's words; none were given.")
    if move.to_state == "initiated":
        refusal = withdrawn_outcome_refusal(ledger, package)
        if refusal is not None:
            _refuse(refusal)
    if move.to_state == "frozen":
        _check_frozen(catalog, ledger, package, move)
    if move.to_state == "closed":
        _check_closed(ledger, package, move)


def record_work_package_transition(
    catalog: Catalog,
    ledger: Ledger,
    move: TransitionRequest,
    *,
    prepare: Callable[[Ledger], Catalog] | None = None,
) -> WorkPackageTransitionedEvent:
    """Book one lifecycle move for a work package, or refuse it and write nothing.

    The checks and the write are one act under the ledger's write lock. *prepare* reads the
    catalog again inside it, so a freeze is checked against an edit booked since the caller
    read the store (REQ-0024 criterion 17); without it the move is checked against *catalog*.

    Returns:
        The event booked.

    """
    return ledger.book_checked(
        lambda current: _transition_event(
            catalog if prepare is None else prepare(current), current, move
        )
    )


def _transition_event(
    catalog: Catalog, ledger: Ledger, move: TransitionRequest
) -> WorkPackageTransitionedEvent:
    """Check *move* against the ledger as it stands and compose its event; refuse by raising.

    Returns:
        The event to book.

    """
    package = _package(catalog, move.work_package)
    if not move.evidence.strip():
        _refuse("A transition names what justifies it; evidence is empty.")
    current = work_package_state(ledger, move.work_package)
    if (refusal := lifecycle_refusal(package, current, move.to_state)) not in {None, ""}:
        _refuse(refusal)
    if (refusal := block_refusal(ledger, package.id)) not in {None, ""}:
        _refuse(refusal)
    _check_move(catalog, ledger, package, move)
    fields = move.model_dump(exclude_unset=True)
    return WorkPackageTransitionedEvent.model_validate(
        {
            **fields,
            "event": "work_package_transitioned",
            "id": package.id,
            "from_state": current,
            "evidence": move.evidence.strip(),
            "modules": package.modules if move.to_state == "frozen" else (),
            "attestor": (move.attestor.strip() if move.attestor not in {None, ""} else None),
            "operator_text": (
                move.operator_text.strip() if move.operator_text is not None else None
            ),
            "lane": work_package_lane(catalog, package.id) if move.to_state == "closed" else None,
            "order_decisions": (
                {
                    order: row["decision"]
                    for order, row in package_order_moves(ledger, package.id).items()
                }
                if move.to_state == "closed" and package.kind == "repair"
                else {}
            ),
            "held_reqs": (
                package_held_reqs(ledger, package.id)
                if move.to_state == "closed" and package.kind == "repair"
                else ()
            ),
        }
    )


def block_refusal(ledger: Ledger, work_package: str) -> str | None:
    """Say that a blocked package does not move, or None when it is not blocked.

    Read after `lifecycle_refusal` and before the move's own checks, by the writer
    and by the verbs, so a blocked package's refusal names its block first.

    Returns:
        The refusal, or None.

    """
    return hold_refusal(
        ledger,
        work_package,
        None,
        own=lambda hold: (
            f"Work package {work_package} is blocked on the {hold.resolver}; it does not move "
            f"until {hold.lift()} records its resolution (RP-12 rulings 13 and 59)."
        ),
        acts="moves",
    )


def lifecycle_refusal(package: WorkPackage, current: str | None, to_state: str) -> str | None:
    """Say why the package's lifecycle refuses the move, or None when it is the next step.

    A repair package moves only `initiated` to `closed`; its orders carry the run's
    states (RP-12 ruling 44).

    Returns:
        The refusal, naming the order's verb for a repair package's run state, or None.

    """
    states = LIFECYCLES[package.kind]
    following = states[states.index(current) + 1 :] if current not in {None, ""} else states
    expected = following[0] if following else None
    if to_state == expected:
        return None
    if package.kind == "repair" and to_state in {"frozen", "commenced", "accepted"}:
        verb = {"frozen": "freeze", "commenced": "commence", "accepted": "accept"}[to_state]
        return (
            f"Repair package {package.id} moves only initiated -> closed; its orders carry "
            f"the run's states (RP-12 ruling 44). Run `uv run gz wp order {verb} <order-id>` "
            "on the order instead."
        )
    return (
        f"Work package {package.id} cannot move from {current or 'nothing'} to "
        f"{to_state!r}; the lifecycle allows {expected or 'no move'} from here."
    )


def _rung_fields(
    catalog: Catalog, package: WorkPackage, change: ChangeRequest
) -> dict[str, object]:
    """Check the rung's own subject against the store.

    Returns:
        A departure's form, duration and clear-by condition, copied from the store;
        empty for every other rung.

    """
    rung, item, supplement = change.rung, change.item, change.supplement
    if (rung == "supplement") != (supplement is not None):
        _refuse("A supplement names its new work package, and only a supplement does.")
    if supplement is not None and (
        supplement == package.id or supplement not in {wp.id for wp in catalog.work_packages}
    ):
        _refuse(f"Supplement {supplement!r} is not another work package the store holds.")
    if (rung in {"alteration", "departure"}) != (item is not None):
        _refuse("An alteration or a departure names its item, and only those rungs do.")
    if rung == "alteration" and item not in {a.id for a in package.alterations}:
        _refuse(f"Alteration {item!r} is not one {package.id} plans.")
    if rung != "departure":
        return {}
    departure = next((d for d in package.departures if d.id == item), None)
    if departure is None:
        _refuse(f"Departure {item!r} is not one {package.id} records.")
    return {"form": departure.form, "duration": departure.duration, "clear_by": departure.clear_by}


def stamped_change_refusal(rung: str) -> str:
    """Say that a change is refused on a subagent's stamped call, before any other (221, 226).

    Read by the writer and by `gz wp change`, which refuses it before it stages the store.

    Returns:
        The refusal: pen and ink the coordinator's, every other rung the operator's act.

    """
    if rung == "pen_and_ink":
        return (
            "A pen_and_ink change is the coordinator's, and this call is stamped as a "
            "subagent's; the coordinator records it from its own unstamped call (RP-12 rulings "
            "17 and 226). Report the change in the handback."
        )
    return stamped_act_refusal(f"A {rung} change")


def _operators_mark(change: ChangeRequest) -> dict[str, str]:
    """Check the operator's mark on one of their five rungs (RP-12 rulings 221 and 225).

    Returns:
        The approver and the stripped mark, the event's fields.

    """
    mark = operator_mark(
        f"A {change.rung} change",
        change.attestor,
        change.operator_text,
        stamped=False,
        recovery=(
            f"Record it with `uv run gz wp change {change.work_package} --rung {change.rung}"
            f"{OPERATOR_WORDS_FLAGS} --change <text>`."
        ),
    )
    if isinstance(mark, OperatorActRefusal):
        _refuse(mark.message)
    return {"approver": "operator", **mark.model_dump()}


def _coordinators_mark(read_session: Callable[[], str | None] | None) -> dict[str, str]:
    """Read pen and ink's mark, the open MX session, once the change's refusals pass (226).

    Returns:
        The approver and the session's id, the event's fields.

    """
    session = (read_session() if read_session is not None else None) or ""
    if not session.strip():
        _refuse(
            "A pen_and_ink change is the coordinator's, and no MX session is open to carry "
            "its mark (RP-12 rulings 3 and 226). Have the operator open one through the gz-mx "
            "skill (`uv run gz mx enter`), then record the change again."
        )
    return {"approver": "coordinator", "mx_session_id": session.strip()}


def record_work_package_change(
    catalog: Catalog,
    ledger: Ledger,
    change: ChangeRequest,
    *,
    stamped: bool = False,
    read_session: Callable[[], str | None] | None = None,
) -> WorkPackageChangedEvent:
    """Book one change on a live work package, or refuse it and write nothing.

    The rung decides who approves (RP-12 rulings 221 and 226): pen and ink is the
    coordinator's, marked with the open MX session ``read_session`` reads from the
    marker, called only once every other refusal has passed, as ruling 214 reads the
    coordinator's answers; every other rung is the operator's, on the attestor and
    their words. ``stamped`` marks a subagent's call, refused before anything else. A
    change order stops work, and pen and ink and a change order keep what they supersede.

    Returns:
        The event booked.

    """
    if stamped:
        _refuse(stamped_change_refusal(change.rung))
    package = _package(catalog, change.work_package)
    state = work_package_state(ledger, package.id)
    if state in {None, "closed"}:
        _refuse(f"Work package {package.id} is {state or 'not initiated'}; it takes no change.")
    if change.rung not in RUNGS:
        _refuse(f"Rung {change.rung!r} is not one of {', '.join(RUNGS)}.")
    pen_and_ink = change.rung == "pen_and_ink"
    if pen_and_ink and (change.attestor is not None or change.operator_text is not None):
        _refuse(
            "A pen_and_ink change is the coordinator's, whose mark is the open MX session read "
            "from the marker, never the operator's words (RP-12 ruling 226). Run it again "
            "without --attestor and --operator-text."
        )
    words = {} if pen_and_ink else _operators_mark(change)
    if not change.change.strip():
        _refuse("A change records what it changed; it is empty.")
    if change.rung in {"pen_and_ink", "change_order"} and not (change.superseded or "").strip():
        _refuse(f"A {change.rung} change keeps the content it supersedes; none was given.")
    if change.work_stopped != (change.rung == "change_order"):
        _refuse("Work stops on a change order, and only a change order stops it.")
    stop = _check_stop(ledger, package.id, change)
    fields = _rung_fields(catalog, package, change)
    mark = _coordinators_mark(read_session) if pen_and_ink else words
    event = WorkPackageChangedEvent.model_validate(
        {
            **change.model_dump(exclude={"attestor", "operator_text"}),
            **mark,
            **fields,
            "event": "work_package_changed",
            "id": package.id,
            "change": change.change.strip(),
            "stop": stop,
        }
    )
    return ledger.book(event)


#: The rungs whose change answers a stop, naming it by its booking (RP-12 ruling 232).
STOP_RUNGS: frozenset[str] = frozenset({"change_order", "departure"})


def _check_stop(ledger: Ledger, work_package: str, change: ChangeRequest) -> str | None:
    """Refuse a stop named off its two rungs, empty, or one no standing stop was booked at (232).

    Returns:
        The booking named, stripped once for matching and for the stored row, or None.

    """
    if change.stop is None:
        return None
    stop = change.stop.strip()
    if change.rung not in STOP_RUNGS:
        _refuse(
            f"The {change.rung} rung answers no stop: a change order and a departure alone "
            "name the stop they answer, by its booking (RP-12 ruling 232). Run it again "
            "without --stop."
        )
    if not stop:
        _refuse(
            f"--stop is empty: a {change.rung} on {work_package} names the stop it answers "
            "by its booking, and an empty one names no stop (RP-12 ruling 232). `uv run gz "
            "wp runs` prints each stop with its booking; run it again with that booking."
        )
    bookings = sorted(
        hold.booked_at
        for (package, _), hold in _standing(ledger).items()
        if package == work_package
    )
    if stop not in bookings:
        _refuse(
            f"No standing stop on {work_package} was booked at {stop}; a change order "
            "or a departure names the stop it answers by its booking (RP-12 ruling 232). The "
            f"standing stops' bookings: {', '.join(bookings) or 'none'}. `uv run gz wp runs` "
            "prints each stop with its booking."
        )
    return stop


def _closed_issues(ledger: Ledger, work_package: str) -> set[int]:
    return {
        int(row.extra["issue"])
        for row in ledger.query(event_type="work_package_issue_closed")
        if same_package(row.extra.get("work_package"), work_package)
    }


def open_issues(catalog: Catalog, ledger: Ledger, work_package: str) -> tuple[int, ...]:
    """Return the package's issues the ledger has not yet recorded closed.

    Returns:
        The open issues, in the order the record carries them.

    """
    closed = _closed_issues(ledger, work_package)
    return tuple(i for i in _package(catalog, work_package).issues if i not in closed)


def record_work_package_issue_closed(
    catalog: Catalog, ledger: Ledger, closure: IssueClosure
) -> WorkPackageIssueClosedEvent:
    """Book an issue's close against its repair package, or refuse it and write nothing.

    Ruling 10: the close of a package's last issue never closes the package, which
    closes only through Gate 5, so this writer never moves its state.

    Returns:
        The event booked.

    """
    package = _package(catalog, closure.work_package)
    if package.kind != "repair":
        _refuse(f"Package {package.id} is a work package; it carries no issue.")
    if closure.issue not in package.issues:
        _refuse(f"Issue #{closure.issue} is not one {package.id} carries.")
    state = work_package_state(ledger, package.id)
    if state in {None, "closed"}:
        _refuse(
            f"Work package {package.id} is {state or 'not initiated'}; it takes no issue close."
        )
    if closure.issue in _closed_issues(ledger, package.id):
        _refuse(f"Issue #{closure.issue} is already recorded closed against {package.id}.")
    if not closure.commit.strip() or not closure.reviewer.strip():
        _refuse("An issue close names the fix's commit and the reviewer who confirmed it.")
    event = WorkPackageIssueClosedEvent.model_validate(
        {
            **closure.model_dump(),
            "event": "work_package_issue_closed",
            "id": package.id,
            "commit": closure.commit.strip(),
            "reviewer": closure.reviewer.strip(),
        }
    )
    return ledger.book(event)
