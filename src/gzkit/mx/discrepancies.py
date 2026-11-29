"""The list of discrepancies' writer and reducer (RP-12 O4 task 2).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: the list of discrepancies
is ledger events, rendered as a view (ruling 9). A `discrepancy_recorded` event books
one line, graded *blocks return to service* or *due by a named event*, the event named
in text (ruling 179), always on an order (ruling 178); a `discrepancy_cleared` event
clears it with its evidence. The coordinator's unstamped call records any source but
an inspector's rejection, which waits on O6 (rulings 114 and 172), and may cite a tag
issued on the order (ruling 171); a live `Implementer`, `SingleDriver` or
`Restoration` dispatch's stamped call records a find in the work on its own order,
read from its dispatch record (rulings 1, 130, 172 and 175). The coordinator alone
clears a line, citing an entry or a cleared tag of its package, or an open GitHub
issue the line was filed as (rulings 172 and 180), with root cause and corrective
action on a blocking or recurring line (ruling 181). Each id is `DSC-<NN>-<slug>` in
one series that never reissues a number (rulings 169 and 176).

The writers take the ledger, the catalog, the stamped dispatch id, the open MX
session's id and the clear's witnesses as parameters; `gh` and the insight store sit
behind the `ClearWitnesses` port (`.gzkit/rules/hexagonal-architecture.md` rule 4). A
refusal writes nothing, and every check the ledger can answer runs before `gh` is asked.
"""

import re
from typing import TYPE_CHECKING, NoReturn, Protocol

from pydantic import BaseModel, ConfigDict, Field

from gzkit.attestor import OperatorActRefusal, OperatorMark, operator_mark
from gzkit.events import (
    SLUG_PATTERN,
    DiscrepancyClearedEvent,
    DiscrepancyGrade,
    DiscrepancyRecordedEvent,
    DiscrepancySource,
)
from gzkit.insights.recurrence import check_recurrence
from gzkit.ledger import ledger_row
from gzkit.mx.entries import maintenance_record
from gzkit.mx.record_rows import DUE_BY, INSPECTOR_REJECTION, DiscrepancyError, discrepancy_list
from gzkit.mx.series import next_series_id, next_series_ids
from gzkit.mx.tag_out import tag_log
from gzkit.order_ledger import TERMINATED, carried_tags, order_state
from gzkit.work_package_ledger import standing_stop, work_package_state
from gzkit.work_package_run import PERFORMERS, REVIEW_IMPORT, dispatch_over, find_dispatch

if TYPE_CHECKING:
    from collections.abc import Sequence
    from datetime import datetime

    from gzkit.ledger import Ledger
    from gzkit.models.catalog import Catalog

#: The grade that holds return to service (ruling 9).
BLOCKS: DiscrepancyGrade = "blocks-return-to-service"
#: The source a performer's stamped call records (ruling 172).
FOUND_IN_WORK: DiscrepancySource = "found-in-work"
#: A discrepancy's slug: lowercase words joined by hyphens, as an entry's (ruling 169).
_SLUG = re.compile(f"^{SLUG_PATTERN}$")


class DiscrepancyUnavailableError(DiscrepancyError):
    """The GitHub API gave no answer about an issue a clear cites; nothing was written."""


class ClearWitnesses(Protocol):
    """What a clear reads outside the ledger: an issue's state and a citation's time."""

    @property
    def min_occurrences(self) -> int:
        """The recurrence threshold (`data/recurrence_threshold.json`)."""
        ...

    @property
    def separation_hours(self) -> float:
        """The hours every pair of cited records must lie apart, one session lease."""
        ...

    def issue_state(self, number: int) -> str | None:
        """Return `open`, `closed`, `missing`, or None when the API gives no answer (ruling 182)."""
        ...

    def resolve_cite(self, cite: str) -> tuple[str, datetime] | None:
        """Return a citation's label and full timestamp, or None when it names nothing.

        The label is `gz insights recurrence`'s, so one record cited two ways, ``1412``
        and ``#1412``, is one record (ruling 181). It raises `DiscrepancyUnavailableError`
        when the API gives no answer about a cited GHI, never reading it as naming
        nothing (ruling 182).
        """
        ...


class DiscrepancyRecord(BaseModel):
    """One requested `discrepancy_recorded` act."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    slug: str = Field(..., description="The last part of the line's id, DSC-<NN>-<slug>")
    grade: DiscrepancyGrade = Field(..., description="Blocks return to service, or due by")
    source: DiscrepancySource = Field(..., description="Where the line comes from (ruling 9)")
    description: str = Field(..., description="What is wrong")
    due_by: str | None = Field(None, description="The event a due-by line is due by")
    order: str | None = Field(None, description="The order, the coordinator's call alone")
    dispatch: str | None = Field(None, description="The performer's dispatch, a find in the work")
    tag: str | None = Field(None, description="A tag issued on the order, the coordinator's")


class InspectorFinding(BaseModel):
    """One finding of a refuted (I) review, as its import books it (RP-12 ruling 251)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    finding_id: str = Field(..., description="The review's own id for the finding")
    description: str = Field(..., description="What is wrong, the inspector's words unedited")


class InspectorRejection(BaseModel):
    """A refuted (I) review's findings and their provenance (RP-12 rulings 251 and 256)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    order: str = Field(..., description="The order the point is on")
    work_package: str = Field(..., description="The order's repair package")
    point: str = Field(..., description="The (I) point inspected")
    review_id: str = Field(..., description="The refuted review's id, its receipt's digest")
    dispatch_id: str = Field(..., description="The review's bound QAI dispatch, the finder")
    findings: tuple[InspectorFinding, ...] = Field(..., description="The findings, in order")


class DiscrepancyClear(BaseModel):
    """One requested `discrepancy_cleared` act."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    discrepancy: str = Field(..., description="The line cleared, DSC-<NN>-<slug>")
    entry: str | None = Field(None, description="An entry of the line's package")
    tag: str | None = Field(None, description="A cleared tag of the line's package")
    ghi: int | None = Field(None, description="The open issue the line was filed as")
    root_cause: str | None = Field(None, description="Its root cause (ruling 181)")
    corrective_action: str | None = Field(None, description="Its corrective action")
    recurs: tuple[str, ...] = Field((), description="Citations the recurrence check reads")
    attestor: str | None = Field(None, description="The operator, on an inspector's line")
    operator_text: str | None = Field(None, description="Their words, on an inspector's line")


def _refuse(message: str) -> NoReturn:
    raise DiscrepancyError(message)


def next_discrepancy_id(ledger: Ledger, slug: str) -> str:
    """Return the next id in the one series (ruling 169), past every number (ruling 176).

    Returns:
        `DSC-<NN>-<slug>`, numbered past every line the ledger's history names.

    """
    return next_series_id(ledger, "discrepancy_recorded", "DSC", slug)


def _check_session(mx_session_id: str | None, act: str) -> None:
    if not (mx_session_id or "").strip():
        _refuse(
            f"No MX session is open, and a discrepancy's {act} records the MX session it was "
            "made under (RP-12 rulings 9 and 114). Have the operator open one through the "
            f"gz-mx skill (`uv run gz mx enter`), then {act} it again."
        )


def _check_line(request: DiscrepancyRecord) -> None:
    """Refuse a line the grammar refuses before the ledger is read (rulings 9, 169, 172, 179)."""
    if not _SLUG.match(request.slug):
        _refuse(
            f"--slug {request.slug!r} is not lowercase words joined by hyphens. It is the "
            "last part of the line's id, DSC-<NN>-<slug>, the grammar of orders, tags and "
            "entries (RP-12 ruling 169). Record it again with a slug such as `hook-left-off`."
        )
    if not request.description.strip():
        _refuse(
            "--description is blank. A discrepancy says what is wrong (RP-12 ruling 9). "
            "Record it again with the description written out."
        )
    due_by = (request.due_by or "").strip()
    if request.grade == DUE_BY and not due_by:
        _refuse(
            "--due-by is required on a line graded due by a named event, and names the event "
            "in text, such as `O9's carry` (RP-12 ruling 179). Record it again with the event."
        )
    if request.grade == BLOCKS and request.due_by is not None:
        _refuse(
            "--due-by names the event a line is due by, and this line blocks return to "
            "service, which waits on no event (RP-12 rulings 9 and 179). Record it again "
            "without --due-by, or grade it --grade due-by-event."
        )
    if request.source == "inspector-rejection":
        _refuse(
            "An inspector's rejection is booked by the import of the refuted (I) review alone, "
            "one line per finding, from its bound QAI dispatch; `gz wp discrepancy record` "
            "books it from no caller (RP-12 rulings 172 and 251). Import the inspector's "
            f"review: `{REVIEW_IMPORT}`."
        )


def _refuse_unstamped(dispatch_id: str, stamped_id: str | None) -> NoReturn:
    """Refuse a performer's line whose call is not stamped as the dispatch it names."""
    if stamped_id not in {None, ""}:
        stamp = f"stamped with {stamped_id}"
        step = (
            f"If {stamped_id} found it, name it: `uv run gz wp discrepancy record --dispatch "
            f"{stamped_id} ...`; otherwise the line belongs to {dispatch_id}'s own subagent."
        )
    else:
        stamp = "not stamped with a dispatch id"
        step = (
            f"A find in the work is recorded from {dispatch_id}'s own subagent, its prompt "
            "carrying the dispatch line; the coordinator records its own line with --order "
            "and no --dispatch."
        )
    _refuse(
        f"This call is {stamp}, and a performer's line is the stamped call of the dispatch "
        f"that found it, {dispatch_id} (RP-12 rulings 172 and 175). {step}"
    )


def _performer_order(ledger: Ledger, request: DiscrepancyRecord, stamped_id: str) -> str:
    """Read a performer's order from its dispatch, refusing what it may not record.

    Returns:
        The order the live performing dispatch is bound to.

    """
    if request.dispatch is None:
        _refuse(
            f"This call is stamped with {stamped_id} and names no --dispatch; a performer's "
            "line names the dispatch that found it, the one its call is stamped with (RP-12 "
            f"rulings 172 and 175). Record it again with --dispatch {stamped_id}."
        )
    if request.dispatch != stamped_id:
        _refuse_unstamped(request.dispatch, stamped_id)
    if request.source != FOUND_IN_WORK:
        _refuse(
            f"A stamped call records a find in the work alone, and this line's source is "
            f"{request.source} (RP-12 ruling 172). The coordinator's unstamped call records "
            "any other source; report it in the handback."
        )
    if request.order is not None:
        _refuse(
            "--order is read from the performer's dispatch record, never typed (RP-12 rulings "
            "1, 130 and 178). Record the line again without --order."
        )
    if request.tag is not None:
        _refuse(
            "--tag is the coordinator's: a line carrying a hung tag is recorded by its "
            "unstamped call (RP-12 ruling 171). Record the find without --tag and report the "
            "tag in the handback."
        )
    dispatch = find_dispatch(ledger, stamped_id)
    over = dispatch_over(ledger, stamped_id)
    if dispatch is None or over is not None:
        _refuse(
            f"Dispatch {stamped_id} is not a live dispatch in the ledger "
            f"({over or 'not booked'}), so the ledger says it may do nothing (RP-12 rulings "
            "1, 42, 115 and 160). A find in the work is recorded by the live dispatch that "
            "found it."
        )
    if dispatch.role not in PERFORMERS or dispatch.order is None:
        has_order = dispatch.order not in {None, ""}
        _refuse(
            f"Dispatch {stamped_id} is a {dispatch.role} dispatch"
            f"{'' if has_order else ' on no order'}; a find in the work is recorded by a "
            "dispatch that performs maintenance on an order, Implementer, SingleDriver or "
            "Restoration (RP-12 rulings 172 and 175)."
        )
    return dispatch.order


def _coordinator_order(request: DiscrepancyRecord) -> str:
    if request.dispatch is not None:
        _refuse_unstamped(request.dispatch, None)
    if request.order is None:
        _refuse(
            "--order is required: every discrepancy is recorded against an order, a line "
            "with no order waiting on O9's carry (RP-12 ruling 178). Record it again with "
            "--order <ORD-id>."
        )
    return request.order


def _check_order(catalog: Catalog, ledger: Ledger, order_id: str) -> str:
    """Refuse an order not held, not a repair package's, not initiated, opened or closed.

    Returns:
        The order's repair package.

    """
    order = next((held for held in catalog.orders if held.id == order_id), None)
    if order is None:
        _refuse(
            f"Order {order_id!r} is not in data/catalog/orders.json, and a discrepancy is "
            "recorded against an order the store holds (RP-12 rulings 47 and 178). Name an "
            "order `uv run gz wp order show <ORD-id>` finds."
        )
    package = next((held for held in catalog.work_packages if held.id == order.work_package), None)
    if package is not None and package.kind != "repair":
        _refuse(
            f"Order {order_id} sits in {package.id}, a {package.kind} package. A line is "
            "recorded on an order of a repair package (RP-12 rulings 2, 44 and 178). Record "
            "it on an order of the repair package that owns the work."
        )
    package_state = work_package_state(ledger, order.work_package)
    if package_state != "initiated":
        _refuse(
            f"Work package {order.work_package} is {package_state or 'not initiated'}; a line "
            "is recorded on an order of a repair package initiated and not closed (RP-12 "
            f"rulings 2, 44 and 178). `uv run gz wp show {order.work_package}` shows its state."
        )
    order_now = order_state(ledger, order_id)
    if order_now is None or order_now in TERMINATED:
        _refuse(
            f"Order {order_id} is {order_now or 'not opened'}; a line is recorded on an "
            "order in any state but closed, and an order never opened has none (RP-12 ruling "
            f"178). `uv run gz wp order show {order_id}` reads its state."
        )
    return order.work_package


def _check_tag(ledger: Ledger, tag_id: str, order_id: str) -> None:
    tag = next((tag for tag in tag_log(ledger) if tag.issue.tag_id == tag_id), None)
    if tag is None:
        _refuse(
            f"Tag {tag_id!r} is not issued in the ledger, and a line cites a tag issued on "
            "its own order (RP-12 ruling 171). Read the log with `uv run gz wp tag show --all`."
        )
    if tag.issue.order != order_id:
        _refuse(
            f"Tag {tag_id} is issued on {tag.issue.order}, and this line is on {order_id}; a "
            "line cites a tag of its own order, the carry reading the tag and the order "
            "together (RP-12 ruling 171). Record the line on the tag's order."
        )


def record_discrepancy(
    catalog: Catalog,
    ledger: Ledger,
    request: DiscrepancyRecord,
    *,
    stamped_id: str | None,
    mx_session_id: str | None,
) -> DiscrepancyRecordedEvent:
    """Record one line of the list of discrepancies, or refuse it and write nothing.

    Returns:
        The event booked.

    """
    _check_session(mx_session_id, "record")
    _check_line(request)
    if stamped_id not in {None, ""}:
        order_id = _performer_order(ledger, request, stamped_id)
    else:
        order_id = _coordinator_order(request)
    work_package = _check_order(catalog, ledger, order_id)
    if request.tag is not None:
        _check_tag(ledger, request.tag, order_id)
    discrepancy_id = next_discrepancy_id(ledger, request.slug)
    event = DiscrepancyRecordedEvent.model_validate(
        {
            "event": "discrepancy_recorded",
            "id": discrepancy_id,
            "discrepancy_id": discrepancy_id,
            "order": order_id,
            "work_package": work_package,
            "grade": request.grade,
            "due_by": request.due_by,
            "source": request.source,
            "description": request.description,
            "tag_id": request.tag,
            "dispatch_id": stamped_id or None,
            "mx_session_id": mx_session_id,
        }
    )
    ledger.append(ledger_row(event))
    return event


def _finding_slug(finding_id: str) -> str:
    """Read a line's slug from its finding's id: lowercase words joined by hyphens (169).

    Returns:
        The slug, ``inspector-rejection`` when the id holds no letter or digit.

    """
    words = re.findall(r"[a-z0-9]+", finding_id.lower())
    return "-".join(words)[:40].strip("-") or "inspector-rejection"


def inspector_rejection_lines(
    ledger: Ledger, rejection: InspectorRejection, *, mx_session_id: str | None
) -> list[DiscrepancyRecordedEvent]:
    """Build one line per finding of a refuted (I) review, or refuse; nothing is written.

    Each line's source is `inspector-rejection`, its grade blocks return to service
    (ruling 256), and it carries the point, the review, the finding and the QAI dispatch
    (ruling 251). The import that calls this appends the lines with the review.

    Returns:
        The lines' events, numbered on in the one series (rulings 169 and 176).

    """
    _check_session(mx_session_id, "record")
    slugs = tuple(_finding_slug(finding.finding_id) for finding in rejection.findings)
    ids = next_series_ids(ledger, "discrepancy_recorded", "DSC", slugs)
    return [
        DiscrepancyRecordedEvent.model_validate(
            {
                "event": "discrepancy_recorded",
                "id": discrepancy_id,
                "discrepancy_id": discrepancy_id,
                "order": rejection.order,
                "work_package": rejection.work_package,
                "grade": BLOCKS,
                "source": INSPECTOR_REJECTION,
                "description": finding.description,
                "dispatch_id": rejection.dispatch_id,
                "mx_session_id": mx_session_id,
                "point": rejection.point,
                "review_id": rejection.review_id,
                "finding_id": finding.finding_id,
            }
        )
        for discrepancy_id, finding in zip(ids, rejection.findings, strict=True)
    ]


def _open_line(ledger: Ledger, discrepancy_id: str) -> DiscrepancyRecordedEvent:
    line = next(
        (line for line in discrepancy_list(ledger) if line.record.discrepancy_id == discrepancy_id),
        None,
    )
    if line is None:
        _refuse(
            f"Discrepancy {discrepancy_id!r} is not recorded in the ledger, so there is nothing "
            "to clear (RP-12 ruling 9). Read the list with `uv run gz wp discrepancy show`."
        )
    if line.clear is not None:
        _refuse(
            f"Discrepancy {discrepancy_id} is already cleared, by MX session "
            f"{line.clear.mx_session_id}; a line is cleared once (RP-12 ruling 9)."
        )
    return line.record


def _check_evidence(ledger: Ledger, request: DiscrepancyClear, package: str) -> None:
    """Refuse a clear whose ledger evidence does not resolve in the line's package (ruling 172)."""
    if request.entry is None and request.tag is None and request.ghi is None:
        _refuse(
            f"The clear of {request.discrepancy} cites no evidence; a line is cleared with "
            "evidence the ledger resolves, an entry (--entry), a cleared tag (--tag) or the "
            "open issue it was filed as (--ghi) (RP-12 rulings 9, 172 and 180)."
        )
    if request.ghi is not None and request.ghi < 1:
        _refuse(
            f"--ghi {request.ghi} is not an issue number; an issue is numbered from 1, and the "
            "clear cites the open issue the line was filed as (RP-12 ruling 180). Clear it "
            "again with that issue's number."
        )
    if request.entry is not None:
        _check_entry_evidence(ledger, request.entry, package)
    if request.tag is not None:
        _check_tag_evidence(ledger, request.tag, package)


def _check_entry_evidence(ledger: Ledger, entry_id: str, package: str) -> None:
    """Refuse an entry not in the maintenance record or not of the line's package."""
    entry = next((e for e in maintenance_record(ledger) if e.entry_id == entry_id), None)
    if entry is None:
        _refuse(
            f"Entry {entry_id!r} is not in the maintenance record, so it cannot clear "
            "the line (RP-12 ruling 172). Read the record with `uv run gz wp entry show`."
        )
    if entry.work_package != package:
        _refuse(
            f"{entry_id} is an entry of {entry.work_package}, and the line is "
            f"{package}'s; a line is cleared by work in its own package, and one that "
            "leaves it is filed as an issue (RP-12 rulings 9 and 180)."
        )


def _check_tag_evidence(ledger: Ledger, tag_id: str, package: str) -> None:
    """Refuse a tag not issued in the line's package, or not yet cleared."""
    tag = next((t for t in tag_log(ledger) if t.issue.tag_id == tag_id), None)
    if tag is None or tag.issue.work_package != package:
        _refuse(
            f"Tag {tag_id!r} is not issued in {package} in the ledger, so it cannot "
            "clear the line (RP-12 ruling 172). Read the log with "
            "`uv run gz wp tag show --all`."
        )
    if tag.clear is None:
        _refuse(
            f"Tag {tag_id} is not cleared; a tag clears a line once its Restoration "
            "dispatch has cleared it (RP-12 rulings 6 and 172)."
        )


def _check_cause(
    request: DiscrepancyClear, grade: DiscrepancyGrade, witnesses: ClearWitnesses
) -> tuple[str, ...]:
    """Refuse a clear whose root cause and corrective action ruling 181 requires and lacks.

    Returns:
        The records ``--recurs`` cites, each by its label once, or none.

    """
    for flag, given in (
        ("--root-cause", request.root_cause),
        ("--corrective-action", request.corrective_action),
    ):
        if given is not None and not given.strip():
            _refuse(f"{flag} is blank. A field given is written out (RP-12 ruling 181).")
    required = grade == BLOCKS
    labels: tuple[str, ...] = ()
    if request.recurs:
        if grade != DUE_BY:
            _refuse(
                "--recurs is read on a line graded due by a named event; a line that blocks "
                "return to service carries its root cause and corrective action whether it "
                "recurs or not (RP-12 ruling 181). Clear it again without --recurs."
            )
        labels = _recurs(request.recurs, witnesses)
        required = True
    if required and (request.root_cause in {None, ""} or request.corrective_action in {None, ""}):
        why = "blocks return to service" if grade == BLOCKS else "recurs"
        _refuse(
            f"--root-cause and --corrective-action are required: the line {why}, and such a "
            "line carries the fuller record (RP-12 rulings 9 and 181; JFMM I-9.3.1.a). Clear "
            "it again with both written out."
        )
    return labels


def _recurs(cites: Sequence[str], witnesses: ClearWitnesses) -> tuple[str, ...]:
    """Read the recurrence threshold over *cites*, refusing a shortfall (ruling 181).

    Each record is keyed by its label, as `gz insights recurrence` keys it, so one
    record cited two ways counts once.

    Returns:
        The records cited, each by its label once, in the order first cited; the
        threshold is met, so the line recurs.

    """
    resolved: dict[str, datetime] = {}
    for cite in cites:
        found = witnesses.resolve_cite(cite)
        if found is None:
            _refuse(
                f"--recurs {cite} names no insight record or resolvable GHI, so the "
                "recurrence check cannot read it (RP-12 ruling 181; `gz insights recurrence`)."
            )
        resolved.setdefault(found[0], found[1])
    verdict = check_recurrence(
        resolved,
        min_occurrences=witnesses.min_occurrences,
        separation_hours=witnesses.separation_hours,
    )
    if not verdict.met:
        close = (
            f"; {len(verdict.too_close)} pair(s) closer than {verdict.separation_hours:g}h"
            if verdict.too_close
            else ""
        )
        _refuse(
            f"--recurs does not meet the recurrence threshold: {verdict.cited} cited of "
            f"{verdict.required} required{close} (RP-12 ruling 181; "
            "data/recurrence_threshold.json). "
            "Clear it again without --recurs, or cite records of the same failure a lease apart."
        )
    return tuple(resolved)


def _check_issue(number: int, witnesses: ClearWitnesses) -> None:
    state = witnesses.issue_state(number)
    if state is None:
        msg = (
            f"Issue #{number} could not be read through `gh`, so the clear cannot confirm the "
            "line was filed as it (RP-12 ruling 180). Check `gh auth status` and the network, "
            "then clear it again; nothing was written."
        )
        raise DiscrepancyUnavailableError(msg)
    if state == "missing":
        _refuse(
            f"Issue #{number} does not exist in this repository, or is a pull request, so the "
            "line cannot have been filed as it (RP-12 rulings 180 and 182). Cite the open "
            "issue the line was filed as, or the entry that fixed it."
        )
    if state != "open":
        _refuse(
            f"Issue #{number} is {state}; a line filed as an issue leaves the list as an open "
            "problem report (RP-12 rulings 9 and 180). Cite the open issue it was filed as, "
            "or the entry that fixed it."
        )


def _check_carry_clear(
    ledger: Ledger, line: DiscrepancyRecordedEvent, request: DiscrepancyClear
) -> None:
    """Refuse a carrying line's clear on any evidence but its carried tag's clear (ruling 185)."""
    carry = next(
        (c for c in carried_tags(ledger, line.order) if c.discrepancy_id == line.discrepancy_id),
        None,
    )
    if carry is None:
        return
    if request.tag != carry.tag_id or request.ghi is not None:
        _refuse(
            f"{line.discrepancy_id} carries {carry.tag_id} past {line.order}'s acceptance, so "
            "it stays on the list while the surface is isolated and is cleared only by that "
            f"tag's clear (RP-12 ruling 185). Once {carry.tag_id} is cleared, clear the line "
            f"with `uv run gz wp discrepancy clear {line.discrepancy_id} --tag {carry.tag_id}`."
        )


def record_discrepancy_clear(
    ledger: Ledger,
    request: DiscrepancyClear,
    *,
    stamped_id: str | None,
    mx_session_id: str | None,
    witnesses: ClearWitnesses,
) -> DiscrepancyClearedEvent:
    """Clear one line on its evidence, or refuse it and write nothing.

    Every check the ledger answers runs first; `gh` is asked last, and only for a
    clear that cites an issue (ruling 180).

    Returns:
        The event booked.

    """
    if stamped_id not in {None, ""}:
        _refuse(
            f"This call is stamped with {stamped_id}, and a discrepancy is cleared by the "
            "coordinator's unstamped call alone (RP-12 rulings 114 and 172). Report the "
            "evidence in the handback; the coordinator clears the line."
        )
    _check_session(mx_session_id, "clear")
    line = _open_line(ledger, request.discrepancy)
    words = _check_inspector_clear(ledger, line, request)
    if words is not None:
        recurs = _check_cause(request, line.grade, witnesses)
        return _book_clear(
            ledger, line, request, recurs=recurs, mx_session_id=mx_session_id, words=words
        )
    _check_carry_clear(ledger, line, request)
    _check_evidence(ledger, request, line.work_package)
    recurs = _check_cause(request, line.grade, witnesses)
    if request.ghi is not None:
        _check_issue(request.ghi, witnesses)
    return _book_clear(
        ledger, line, request, recurs=recurs, mx_session_id=mx_session_id, words=None
    )


def _check_words_alone(
    line: DiscrepancyRecordedEvent, request: DiscrepancyClear, recovery: str
) -> None:
    """Refuse the operator's clear of an inspector's line citing any evidence (261, 263)."""
    cited = [
        flag
        for flag, given in (
            ("--entry", request.entry),
            ("--tag", request.tag),
            ("--ghi", request.ghi),
        )
        if given is not None
    ]
    if cited:
        _refuse(
            f"The operator's clear of {line.discrepancy_id}, an inspector's rejection, rests on "
            f"the operator's words alone, never {', '.join(cited)} (RP-12 rulings 261 and 263). "
            f"{recovery}"
        )


def _check_inspector_clear(
    ledger: Ledger, line: DiscrepancyRecordedEvent, request: DiscrepancyClear
) -> OperatorMark | None:
    """Read the operator's clear of an inspector's line, or refuse it (rulings 251, 261, 263).

    While the order's inspector's deficiency stands, the buy-back is the one clearing
    path; once it is lifted (ruling 261), or on an order that took none (ruling 263), the
    operator clears the line on their verbatim words alone. Any other line is the
    coordinator's clear on its evidence, which carries no operator's words.

    Returns:
        The operator's mark on an inspector's line, or None for any other line.

    """
    worded = any((given or "").strip() for given in (request.attestor, request.operator_text))
    if line.source != INSPECTOR_REJECTION:
        if worded:
            _refuse(
                f"{line.discrepancy_id} is cleared on its evidence by the coordinator, and the "
                "operator's words clear an inspector's line alone (RP-12 rulings 172 and 261). "
                "Clear it again without --attestor and --operator-text."
            )
        return None
    standing = standing_stop(ledger, line.work_package, line.order)
    if standing is not None and standing.trigger == "inspector-deficiency":
        _refuse(
            f"{line.discrepancy_id} is an inspector's rejection, and {line.order}'s deficiency "
            "stop stands, so the buy-back that resolves it is the one clearing path (RP-12 "
            f"rulings 251, 252 and 261): `uv run gz wp unblock {line.work_package} --order "
            f"{line.order} --answer buy-back --review <review-id>`."
        )
    clear = f"uv run gz wp discrepancy clear {line.discrepancy_id} --attestor g0 --operator-text"
    recovery = f"Clear it again: `{clear} '<words>' --root-cause <r> --corrective-action <c>`."
    _check_words_alone(line, request, recovery)
    mark = operator_mark(
        f"The clear of {line.discrepancy_id}, an inspector's rejection with no deficiency "
        "standing (RP-12 rulings 261 and 263),",
        request.attestor,
        request.operator_text,
        stamped=False,
        recovery=recovery,
    )
    if isinstance(mark, OperatorActRefusal):
        _refuse(mark.message)
    return mark


def _book_clear(
    ledger: Ledger,
    line: DiscrepancyRecordedEvent,
    request: DiscrepancyClear,
    *,
    recurs: tuple[str, ...],
    mx_session_id: str | None,
    words: OperatorMark | None,
) -> DiscrepancyClearedEvent:
    """Append the clear, the operator's words on an inspector's line (ruling 261).

    Returns:
        The event booked.

    """
    event = DiscrepancyClearedEvent.model_validate(
        {
            "event": "discrepancy_cleared",
            "id": line.discrepancy_id,
            "discrepancy_id": line.discrepancy_id,
            "order": line.order,
            "work_package": line.work_package,
            "entry_id": request.entry,
            "tag_id": request.tag,
            "ghi": request.ghi,
            "root_cause": request.root_cause,
            "corrective_action": request.corrective_action,
            "recurs": list(recurs),
            "mx_session_id": mx_session_id,
            "attestor": words.attestor if words is not None else None,
            "operator_text": words.operator_text if words is not None else None,
        }
    )
    ledger.append(ledger_row(event))
    return event
