"""The one verb that mints a QAI dispatch, against an owed (I) point (RP-12 O6 task 2).

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings: the coordinator dispatches
no inspector (A5, refusal 3), so `gz wp dispatch` refuses `--role QAI` (ruling 236)
and the runtime mints a QAI dispatch only against an (I) point the order's record
owes, its subject that point (rulings 236 and 245). The runtime composes the
inspector's brief from the point's own events, the check the point owes and the
return contract, and prints it whole for the coordinator to relay unaltered; nothing
in it is the coordinator's (ruling 246). A relayed prompt could still be edited, so
this stops mistakes and shortcuts, not forgery (ruling 1's limit).

The writer takes the catalog, the ledger and the order's current acceptance input
digest as parameters and reads no file itself (`.gzkit/rules/hexagonal-architecture.md`
rule 4). A refusal writes nothing.
"""

import json
from functools import cache
from typing import TYPE_CHECKING, NoReturn

from pydantic import BaseModel, ConfigDict, Field

from gzkit.acceptance import REVIEW_SCHEMA
from gzkit.arb.pair_reporter import PairReceipt
from gzkit.events import BaselinedReq, WorkPackageDispatchedEvent
from gzkit.mx.inspection_points import (
    InspectionPoint,
    final_point,
    final_point_id,
    final_signed,
    is_point_id,
    landed_final,
    owed_points,
    signed_points,
    unsigned_points,
)
from gzkit.mx.record_rows import open_inspector_lines
from gzkit.mx.reinspection import ReinspectionTerms, reinspection_terms
from gzkit.order_ledger import (
    carried_tags_hung,
    order_paused,
    order_state,
    order_took_stopping_exit,
    paused_carried_tags,
)
from gzkit.work_package_ledger import hold_refusal, work_package_state
from gzkit.work_package_run import (
    QAI,
    dispatch_line,
    dispatch_over,
    new_dispatch_id,
    normalized_root,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from gzkit.ledger import Ledger
    from gzkit.models.catalog import Catalog

#: The order state each kind of (I) point is inspected in: a hanging before commencement,
#: a clearing while the order is commenced (rulings 14, 131, 132 and 243), a carried tag's
#: clearing and red witness also on the order Gate 5 paused for it, a paused order's final
#: once no carried tag hangs, and a stopped order's every point in any state (rulings 249,
#: 250, 266 and 267, read in `_owed_point`).
_INSPECTABLE: dict[str, str] = {
    "hang": "frozen",
    "clear": "commenced",
    "red": "commenced",
    "final": "accepted",
}
#: What each kind of point is, as a brief and a refusal name it (rulings 14 and 266 to 271).
_KIND_NAMES: dict[str, str] = {
    "hang": "a tag's hanging",
    "clear": "a tag's clearing",
    "red": "a control's red witness",
    "final": "the order's final inspection",
}


class InspectionError(ValueError):
    """`gz wp inspect` is refused; nothing is booked."""


class InspectRequest(BaseModel):
    """One requested QAI dispatch against an owed (I) point (ruling 245)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    work_package: str = Field(..., description="The repair package, RP-/WP-nnnn-<slug>")
    order: str = Field(..., description="The order that owes the point, RO-/WO-nnnn-<slug>")
    point: str = Field(..., description="The point, as `gz wp inspect --point` takes it")
    model: str = Field(..., description="The model tier the inspector runs on")
    root: str = Field(..., description="The absolute project root the dispatch is for")
    pair_receipt: PairReceipt | None = Field(
        None, description="A red witness's pair receipt, read by the command (ruling 274)"
    )
    landed_commits: tuple[str, ...] = Field(
        (), description="A landed final point's commits, on an opened order (REQ-0010)"
    )
    landed_reqs: tuple[BaselinedReq, ...] = Field(
        (), description="The repair REQ@revisions a landed final point reads them against"
    )

    @property
    def landed(self) -> bool:
        """Say whether the request records a landed final point (REQ-0010)."""
        return bool(self.landed_commits or self.landed_reqs)


class Inspection(BaseModel):
    """A minted QAI dispatch, its point, and the brief composed for it (ruling 246)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    event: WorkPackageDispatchedEvent = Field(..., description="The QAI dispatch booked")
    point: InspectionPoint = Field(..., description="The point it inspects")
    brief: str = Field(..., description="The brief, for the coordinator to relay unaltered")


def _refuse(message: str) -> NoReturn:
    raise InspectionError(message)


def _check_order(catalog: Catalog, ledger: Ledger, request: InspectRequest) -> None:
    """Refuse a package or order that takes no inspection (rulings 2, 13, 44, 59 and 245)."""
    package = next((wp for wp in catalog.work_packages if wp.id == request.work_package), None)
    if package is None or package.kind != "repair":
        what = "not in data/catalog/work_packages.json" if package is None else "not a repair one"
        _refuse(
            f"Work package {request.work_package!r} is {what}; an (I) point is owed by a repair "
            "package's order alone (RP-12 rulings 14 and 245)."
        )
    order = next((held for held in catalog.orders if held.id == request.order), None)
    if order is None or order.work_package != package.id:
        _refuse(
            f"Order {request.order!r} is not one of {package.id}'s orders; read it with "
            f"`uv run gz wp order show {request.order}` (RP-12 rulings 57 and 245)."
        )
    if (state := work_package_state(ledger, package.id)) != "initiated":
        _refuse(
            f"Work package {package.id} is {state or 'not initiated'}; an order works only "
            "while its repair package is initiated (RP-12 rulings 2 and 44)."
        )
    # Rulings 253 and 254: the buy-back is the accepted re-inspection of the point the refuted
    # review left unsigned, minted while the order's deficiency stands, so that stop admits
    # the QAI dispatch where the re-inspection's terms admit a `buy_back` or a `stop`, the
    # terms its brief and its import read (ruling 265), and nothing else. The lines are read
    # only when such a stop is weighed, and once.

    @cache
    def terms() -> ReinspectionTerms:
        lines = open_inspector_lines(ledger, order.id)
        return reinspection_terms(ledger, order.id, request.point, lines)

    refusal = hold_refusal(
        ledger,
        package.id,
        order.id,
        own=lambda hold: (
            f"Order {order.id} is blocked on the {hold.resolver}; it takes no dispatch until "
            f"{hold.lift()} records its resolution (RP-12 rulings 13 and 59)."
        ),
        acts="dispatches",
        admits=lambda hold: (
            hold.stands_on(package.id, order.id) and (terms().buy_back or terms().stop)
        ),
    )
    if refusal is not None:
        _refuse(refusal)


def _live_inspection(ledger: Ledger, order: str, point: str) -> str | None:
    """Read a QAI dispatch on the point still live: not over, and signing no booked review.

    A dispatch bound to a booked review is spent (ruling 241), so a refuted inspection
    leaves its point unsigned and open to a new dispatch.

    Returns:
        The live dispatch's id, or None.

    """
    spent = {
        str(row.extra["dispatch_id"])
        for row in ledger.query(event_type="acceptance_recorded")
        if row.extra.get("dispatch_id")
    }
    minted = [
        str(row.extra["dispatch_id"])
        for row in ledger.query(event_type="work_package_dispatched")
        if row.extra.get("dispatch_id")
        and (row.extra.get("role"), row.extra.get("order"), row.extra.get("subject"))
        == (QAI, order, point)
    ]
    return next(
        (held for held in minted if held not in spent and dispatch_over(ledger, held) is None),
        None,
    )


def _check_pair(point: InspectionPoint, pair: PairReceipt | None) -> None:
    """Refuse a red witness's dispatch without a paired receipt for it (rulings 270, 274).

    A skill's or rule's pair is its declared self-test's receipt, which RP-13 builds; no
    code pair signs one, whatever receipt is passed, so its point waits (ruling 270).
    """
    if point.control is not None and point.control.kind in {"skill", "rule"}:
        _refuse(
            f"Point {point.point_id} is a {point.control.kind}'s red witness, inspected on its "
            "declared self-test's receipt, which RP-13 builds; no `gz arb pair` code pair "
            "signs it, so the point waits (RP-12 ruling 270). Inspect it once RP-13's "
            "self-test channel lands; the order's final inspection refuses meanwhile."
        )
    if pair is None:
        _refuse(
            f"Point {point.point_id} is a red witness, inspected on its control's red-green "
            "pair; pass its pair receipt with --pair-receipt, written by `uv run gz arb pair "
            f"--commit <sha> --point {point.point_id}` (RP-12 rulings 272 and 274)."
        )
    if pair.point != point.point_id:
        _refuse(
            f"The pair receipt {pair.run_id} is for {pair.point}, not {point.point_id}; a "
            "red witness is inspected on its own pair (RP-12 ruling 274)."
        )
    if pair.verdict != "paired":
        _refuse(
            f"The pair receipt {pair.run_id} is not paired (red: {pair.red_verdict}, green "
            f"exit: {pair.green_exit_status}), so it witnesses nothing an inspection can sign "
            "(RP-12 rulings 267 and 274)."
        )


def _check_inspectable_state(ledger: Ledger, order: str, point: InspectionPoint) -> None:
    """Refuse a point its order's state does not admit (rulings 14, 243, 249, 250, 267 and 271).

    A point is inspected in the state `_INSPECTABLE` names; a carried tag's clearing and red
    witness also on its paused order, a paused order's final once no carried tag hangs, and a
    stopped order's every point in any state.
    """
    wanted, state = _INSPECTABLE[point.kind], order_state(ledger, order)
    # Ruling 249: a carried tag clears on its paused order (ruling 187) and is inspected there,
    # its clearing and the red witness that clearing owes on a control surface (ruling 266).
    carried = (
        point.kind in {"clear", "red"}
        and point.issue is not None
        and point.issue.tag_id in paused_carried_tags(ledger, order)
    )
    # Ruling 273: the final checks every tag cleared, so a tag its acceptance carried, still
    # hung, holds it on the accepted order and on the pause alike (rulings 171 and 187).
    if point.kind == "final" and (hung := carried_tags_hung(ledger, order)):
        still = ", ".join(f"carried tag {carry.tag_id} still hangs" for carry in hung)
        _refuse(
            f"Order {order}'s final inspection waits on its carried tags: {still}, and a "
            "final minted now would judge a record its clear changes (RP-12 rulings 187, "
            "267, 273 and 281). Close the order's Gate 5 as a pause, clear each tag on the "
            "paused order through its Restoration dispatch (ruling 187), then mint the final."
        )
    # Ruling 267: a paused order closed without its final, which its package's return to
    # service reads, so its final is minted on the pause.
    paused_final = point.kind == "final" and order_paused(ledger, order)
    # Ruling 250: a stopped order's points stay inspectable in any state until its package closes.
    if (
        state != wanted
        and not carried
        and not paused_final
        and not order_took_stopping_exit(ledger, order)
    ):
        _refuse(
            f"Order {order} is {state or 'not opened'}; {_KIND_NAMES[point.kind]} is "
            f"inspected while its order is {wanted}: a hanging before commencement, a clearing "
            "and a red witness while it is commenced, or either paused with the tag "
            "carried, the final inspection once it is accepted or paused, and any point of a "
            "stopped order (RP-12 rulings 14, 243, 249, 250, 266, 267 and 271)."
        )


def _landed_point(ledger: Ledger, request: InspectRequest) -> InspectionPoint:
    """Read an opened order's landed final point, refusing one the REQ does not admit.

    REQ-0010: an opened, never-frozen order's own final point reads the landed commits
    against the repair REQs its landed close will name; at least one of each, proceeding
    from opened only.

    Returns:
        The landed final point.

    """
    final = final_point_id(request.order)
    if request.point != final:
        _refuse(
            f"--landed and --req record a landed final point, {final}, not {request.point} "
            "(REQ-0010-landed-close-on-final-point)."
        )
    if (state := order_state(ledger, request.order)) != "opened":
        _refuse(
            f"Order {request.order} is {state or 'not opened'}; a landed final point is "
            "recorded on an opened, never-frozen order alone, since a landed close proceeds "
            "from opened only (REQ-0010-landed-close-on-final-point). A frozen order closes "
            "on its own final inspection once it is accepted (RP-12 rulings 271 and 273)."
        )
    if not request.landed_commits or not request.landed_reqs:
        _refuse(
            f"A landed final point reads at least one landed commit (--landed) against at "
            f"least one repair REQ (--req REQ-nnnn-<slug>@<revision>); {final} was given "
            f"{len(request.landed_commits)} commit(s) and {len(request.landed_reqs)} REQ(s) "
            "(REQ-0010-landed-close-on-final-point)."
        )
    if landed_final(ledger, request.order) is not None:
        _refuse(
            f"Point {final} is signed already, by an accepted inspection with no finding; it "
            "takes no second QAI dispatch (RP-12 rulings 241 and 245)."
        )
    if request.pair_receipt is not None:
        _refuse(f"Point {final} is a final inspection; it takes no pair receipt.")
    if (live := _live_inspection(ledger, request.order, final)) is not None:
        _refuse(
            f"Point {final} holds QAI dispatch {live}, live and signing no review; "
            "relay its brief, or void it with `uv run gz wp dispatch "
            f"{request.work_package} --void {live} --reason <why>` (RP-12 ruling 245)."
        )
    return InspectionPoint(
        point_id=final, kind="final", order=request.order, work_package=request.work_package
    )


def _owed_point(ledger: Ledger, request: InspectRequest) -> InspectionPoint:
    """Read the point the request names, refusing one not owed, signed or held (ruling 245).

    Returns:
        The owed point.

    """
    if request.landed:
        return _landed_point(ledger, request)
    if not is_point_id(request.point):
        _refuse(
            f"--point {request.point!r} names no (I) point; a point is <TAG-id>/hang, "
            "<TAG-id>/clear, <TAG-id>/red, <order-id>/red/<kind>:<name> or <order-id>/final "
            "(RP-12 rulings 245, 268 and 271)."
        )
    owed = {point.point_id: point for point in owed_points(ledger, request.order)}
    if (final := final_point(ledger, request.order)) is not None:
        owed[final.point_id] = final
    point = owed.get(request.point)
    if point is None and request.point == final_point_id(request.order):
        unsigned = ", ".join(p.point_id for p in unsigned_points(ledger, request.order))
        _refuse(
            f"Order {request.order}'s final inspection is owed once the order was frozen and "
            "every other (I) point it owes is signed (RP-12 rulings 271 and 273); "
            f"unsigned: {unsigned or 'none, but the order was never frozen'}."
        )
    if point is None:
        named = ", ".join(owed) or "none yet"
        _refuse(
            f"Order {request.order} owes no point {request.point}: it owes one at each tag it "
            "hung and each it cleared, and a red witness at each validator, check or hook tag "
            "it cleared and each control its freeze declared (RP-12 rulings 14, 242, 266 and "
            f"268). Owed: {named}."
        )
    if point.kind == "red":
        _check_pair(point, request.pair_receipt)
    elif request.pair_receipt is not None:
        _refuse(
            f"Point {point.point_id} is {_KIND_NAMES[point.kind]}, not a red witness, so it "
            "takes no pair receipt (RP-12 ruling 274)."
        )
    _check_inspectable_state(ledger, request.order, point)
    # Ruling 281: a final counts only after the order's last tag-out row, so a stale one
    # leaves the new final owed and open to its own QAI dispatch.
    if (
        final_signed(ledger, request.order)
        if point.kind == "final"
        else point.point_id in signed_points(ledger, request.order)
    ):
        _refuse(
            f"Point {point.point_id} is signed already, by an accepted inspection with no "
            "finding; it takes no second QAI dispatch (RP-12 rulings 241 and 245)."
        )
    if (live := _live_inspection(ledger, request.order, point.point_id)) is not None:
        _refuse(
            f"Point {point.point_id} holds QAI dispatch {live}, live and signing no review; "
            "relay its brief, or void it with `uv run gz wp dispatch "
            f"{request.work_package} --void {live} --reason <why>` (RP-12 ruling 245)."
        )
    return point


def _buy_back_lines(terms: ReinspectionTerms) -> list[str]:
    """Write the buy-back's part of the brief: the point's open lines and rework (254, 260, 262).

    Its lines, its `buy_back` and `stop` offers and what it says a refuted return books are
    *terms*', the ones the dispatch and the import read, so it offers what they admit (265).

    Returns:
        The brief's lines, none when the point holds no open inspector's line.

    """
    if not terms.held:
        return []
    written = [
        f"- {open_line.line.discrepancy_id}: {open_line.line.description} Rework cited: "
        f"{', '.join(open_line.entries) or 'none'}."
        for open_line in terms.own_lines
    ]
    if not terms.buy_back:
        return [
            "",
            (
                "This is a re-inspection of a point holding open inspector's lines, but no "
                "inspector's deficiency stands on the order, so the operator clears each line "
                "(RP-12 rulings 261, 263 and 264):"
            ),
            *written,
            (
                'Return no "buy_back" and no "stop"; either is refused at its import (RP-12 '
                f"rulings 258 and 265). {_refuted_return(terms)}"
            ),
        ]
    others = (
        [
            (
                "Lines open at other points keep the order's stop standing after this "
                "buy-back; their own re-inspections buy them back (RP-12 ruling 260)."
            )
        ]
        if len(terms.own_lines) < len(terms.lines)
        else []
    )
    return [
        "",
        (
            "This is a re-inspection: the order's deficiency stop stands on this point's open "
            "lines, and the entries citing each (RP-12 rulings 251, 252, 254 and 260):"
        ),
        *written,
        *others,
        (
            'To buy back, return "accepted" with no finding and "buy_back": one '
            '{"discrepancy_id", "entry_ids", "root_cause", "corrective_action"} per line above, '
            "each naming every entry citing it, having judged the rework stayed within its "
            "finding (rulings 16 and 255). Its root cause and corrective action are your "
            "judgment of the rework you inspected, never blank, and the line's clear books them "
            "as given (rulings 181 and 262)."
        ),
        _stop_offer(terms),
    ]


def _refuted_return(terms: ReinspectionTerms) -> str:
    """Say what a refuted review with no `stop` books, as its import does (252, 263, 264).

    Returns:
        The sentence.

    """
    if terms.refuted_books == "new-deficiency":
        return (
            'A "refuted" review books its findings as lines and a new inspector\'s '
            "deficiency, which puts every open line back under the buy-back (rulings 251 and "
            "252)."
        )
    if terms.refuted_books == "alone":
        return (
            'A "refuted" review books its findings as lines alone, the operator clearing each '
            "(rulings 263 and 264)."
        )
    return (
        'A "refuted" review is refused while another stop stands on the order, which its '
        "resolver answers first (RP-12 ruling 59)."
    )


def _stop_offer(terms: ReinspectionTerms) -> str:
    """Write the brief's `stop` sentence: offered while the deficiency stands unescalated (258).

    Returns:
        The sentence.

    """
    if terms.stop_bar == "escalated":
        return (
            "The deficiency stands escalated to the operator on an inspector's stop already, "
            'so a "stop" is refused until the operator\'s answer hands it back, and the '
            "buy-back's unblock waits for that answer (RP-12 ruling 258)."
        )
    if not terms.stop:
        return 'Return no "stop"; it is refused at its import (RP-12 rulings 257 and 258).'
    return (
        'Rework past its finding is not bought back: return "refuted" with its findings and '
        '"stop": {"trigger": "unclear-procedure" or "scope-change", "reason"}, which its '
        "import escalates to the operator on the standing deficiency (rulings 257 and 258)."
    )


def _events(
    point: InspectionPoint, pair: PairReceipt | None = None, landed: InspectRequest | None = None
) -> list[str]:
    if landed is not None:
        return [
            f"landed commits: {', '.join(landed.landed_commits)}",
            "repair REQs: " + ", ".join(f"{req.req}@{req.revision}" for req in landed.landed_reqs),
        ]
    if point.kind == "final":
        return [
            "None of its own: the final inspection reads the order's whole record (ruling 271)."
        ]
    booked = [point.issue, point.hang, point.clearance, point.clear]
    lines = [
        f"{event.event}: "
        f"{json.dumps(event.model_dump(mode='json', exclude_unset=True), sort_keys=True)}"
        for event in booked
        if event is not None
    ]
    if point.control is not None:
        declared = json.dumps(point.control.model_dump(mode="json"), sort_keys=True)
        lines.append(f"declared at the order's freeze: {declared}")
    if pair is not None:
        lines.append(f"pair receipt: {json.dumps(pair.model_dump(mode='json'), sort_keys=True)}")
    return lines


def _red_check(point: InspectionPoint, pair: PairReceipt | None) -> str:
    surface = point.issue.surface if point.issue is not None else None
    control = surface or (point.control.control if point.control is not None else point.point_id)
    red = pair.red_receipt if pair is not None else "unrecorded"
    green = pair.green_receipt if pair is not None else "unrecorded"
    return (
        f"Check that the red-green pair above witnesses the control {control}: its red run "
        f"(receipt {red}) reverted the production hunks of the commit that restores it and "
        f"each failed the commit's own tests, its green run (receipt {green}) passed those "
        "tests on the commit's own tree, and those hunks are this control's, not another's; "
        "read both receipts under artifacts/receipts/ (RP-12 rulings 18, 267 and 274)"
    )


def _check(
    point: InspectionPoint, pair: PairReceipt | None = None, landed: InspectRequest | None = None
) -> str:
    if landed is not None:
        return (
            f"Check that the landed commits above, read with `git show <sha>`, satisfy each "
            f"repair REQ above at its revision, every criterion of each read in "
            f"data/catalog/reqs.json, and that order {point.order}'s landed close may name "
            "exactly those commits against exactly those REQs (REQ-0010-landed-close-on-"
            "final-point)"
        )
    if point.kind == "red":
        return _red_check(point, pair)
    if point.kind == "final":
        return (
            f"Check that order {point.order}'s record is complete, every tag it hung is cleared "
            "and each surface restored by its removal procedure, and every (I) point it owes is "
            f"signed, reading `uv run gz wp order show {point.order}`, `uv run gz wp tag show "
            f"--all` and `uv run gz wp acceptance {point.order} status` (RP-12 rulings 14, 267 "
            "and 271)"
        )
    issue = point.issue
    if issue is None:
        _refuse(f"Point {point.point_id} is no tag's point, so no tag check is composed for it.")
    if point.kind == "hang":
        return (
            f"Check that the surface {issue.surface} is isolated in the position the tag "
            f"declares, {issue.position}, guarding against the hazard it names: "
            f"{issue.hazard.rstrip('.')}"
        )
    found = point.clear.position_found if point.clear is not None else "unrecorded"
    return (
        f"Check that the surface {issue.surface} is restored by the tag's removal procedure, "
        f"{issue.removal_procedure.rstrip('.')}, under the clearance authorized above, the clear "
        f"having found it in the position {found}"
    )


def compose_brief(
    point: InspectionPoint,
    dispatch_id: str,
    root: str,
    digest: str,
    *,
    terms: ReinspectionTerms,
    pair: PairReceipt | None = None,
    landed: InspectRequest | None = None,
) -> str:
    """Compose the QAI's brief from the point's own events, its check and the return contract.

    A red witness's brief quotes its pair receipt among its events (ruling 274).

    Nothing in it is written by the coordinator; the QAI persona joins it at O8
    (rulings 20 to 24 and 246). A re-inspection's brief adds its point's open inspector's
    lines and the entries citing each, and the `buy_back` and `stop` fields while the order's
    inspector's deficiency stands, read from *terms* as the import reads them (254, 258, 265).

    Returns:
        The brief, its first line the dispatch line (ruling 1).

    """
    kind = _KIND_NAMES[point.kind]
    envelope = {
        "schema": REVIEW_SCHEMA,
        "stage": "inspection",
        "input_digest": digest,
        "obligation_ids": [],
        "proof_ids": [],
        "reviewer_id": "<your reviewer id>",
        "verdict": "accepted",
        "findings": [],
    }
    return "\n".join(
        [
            dispatch_line(dispatch_id),
            "",
            (
                f"You are the inspector (QAI) the runtime dispatched on order {point.order} of "
                f"repair package {point.work_package}, for the project at {root}."
            ),
            f"Your subject is one (I) point: {point.point_id}, {kind} (RP-12 rulings 14, 236).",
            "",
            "The point's events, as the ledger booked them:",
            *_events(point, pair, landed),
            "",
            f"The check this point owes: {_check(point, pair, landed)}.",
            *_buy_back_lines(terms),
            "",
            "Read only; make no edit. Return exactly one review object:",
            json.dumps(envelope),
            (
                'A verdict of "accepted" with no finding signs the point. A verdict of "refuted" '
                'leaves it unsigned, each finding written {"id", "kind": "counterexample", '
                '"description"}, naming no obligation. Your findings reach the operator unedited.'
            ),
        ]
    )


def record_inspection_dispatch(
    catalog: Catalog, ledger: Ledger, request: InspectRequest, *, input_digest: Callable[[], str]
) -> Inspection:
    """Mint one QAI dispatch against an owed (I) point and compose its brief (ruling 236).

    *input_digest* reads the order's current acceptance input digest, the one the
    review envelope names; it is read only once every refusal has passed.

    Returns:
        The dispatch booked, its point and its brief.

    """
    _check_order(catalog, ledger, request)
    if not request.model.strip():
        _refuse("A dispatch names its model tier; it is empty.")
    point = _owed_point(ledger, request)
    digest = input_digest()
    dispatch_id, root = new_dispatch_id(), normalized_root(request.root)
    event = WorkPackageDispatchedEvent.model_validate(
        {
            "event": "work_package_dispatched",
            "id": request.work_package,
            "work_package": request.work_package,
            "role": QAI,
            "model": request.model.strip(),
            "subject": point.point_id,
            "reason": None,
            "dispatch_id": dispatch_id,
            "intended_root": root,
            "order": request.order,
            "landed_commits": request.landed_commits,
            "landed_reqs": request.landed_reqs,
        }
    )
    # Composed before the append, so a dispatch is never booked without its brief.
    lines = open_inspector_lines(ledger, request.order)
    brief = compose_brief(
        point,
        dispatch_id,
        root,
        digest,
        terms=reinspection_terms(ledger, request.order, point.point_id, lines),
        pair=request.pair_receipt,
        landed=request if request.landed else None,
    )
    return Inspection(event=ledger.book(event), point=point, brief=brief)
