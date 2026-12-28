"""``gz wp order`` commands over the orders (RP-12 O2 task 1).

The verbs the operator named on 2026-11-05 (RP-12 ruling 47, *"a"*): a nested
group on the work-package surface. `accept` waits on the order's own acceptance
(ruling 60), and `close` is Gate 5 at the order (rulings 73 to 77). `new`
writes an order's record with the next `RO-/WO-nnnn-<slug>` (ruling 43) through
`gzkit.order_store`, into a package that is initiated and not closed (rulings 2,
44; a work package by the operator's RP-5 ruling of 2026-12-22); `show` reads it
with the kind of the package it sits in. The record is thin (ruling 46). A refusal of
the rulings exits 3 and writes nothing,
naming the flag at fault and the call to re-run; an unknown package or order
exits 1. `new` books the order's opening on the
operator's words before it writes the record (ruling 52), so a refusal writes
neither.
"""

import re
from typing import NoReturn, get_args

from pydantic import ValidationError as PydanticValidationError

from gzkit.acceptance_store import acceptance_blockers, round_bound_refusal
from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.catalog_intake import read_as_booked
from gzkit.commands.common import ensure_initialized, get_project_root
from gzkit.commands.tag_surfaces import ProjectSurfaces
from gzkit.commands.validate_cmd import dispatch_validator_scope
from gzkit.core.domain.identifiers import SLUG_BODY
from gzkit.core.exceptions import PolicyBreachError, ResourceNotFoundError
from gzkit.events import (
    DECLARED_CONTROL_PATTERN,
    BaselinedReq,
    DeclaredControl,
    DeclaredControlKind,
    OrderTransitionedEvent,
)
from gzkit.ledger import Ledger
from gzkit.models.catalog import Catalog, Order, WorkPackage, load_catalog
from gzkit.mx.git_commits import CommitsUnreadableError, GitCommitReader
from gzkit.mx.record_rows import DiscrepancyError
from gzkit.mx.tag_rows import TagOutError
from gzkit.order_ledger import (
    OrderLedgerError,
    OrderMove,
    booked_order_ids,
    hung_tag_refusal,
    order_baseline,
    order_holds,
    order_move_refusal,
    order_state,
    order_took_stopping_exit,
    record_order_transition,
)
from gzkit.order_store import OrderStoreError, next_order_id, stage_order, write_orders
from gzkit.work_package_ledger import work_package_state
from gzkit.work_package_transit import cross_airlock, footprint_refusal, freeze_refusal


def _package(catalog: Catalog, work_package: str) -> WorkPackage:
    # Its id or an old name (requirements model § 13.3; GHI #1302).
    held = catalog.package_named(work_package)
    if held is None:
        msg = (
            f"Work package {work_package!r} is not in data/catalog/work_packages.json. "
            "An order sits in a package the catalog holds; create one with `gz wp new`."
        )
        raise ResourceNotFoundError(msg)
    return held


def _order(catalog: Catalog, order_id: str) -> Order:
    # Its id, its short form or a retired `ORD-` id (requirements model § 13.3).
    held = catalog.order_named(order_id)
    if held is None:
        msg = (
            f"Order {order_id!r} is not in data/catalog/orders.json. "
            "Write one with `uv run gz wp order new <WP-id> --slug <slug> --purpose <text> "
            "--operator-text <words>`."
        )
        raise ResourceNotFoundError(msg)
    return held


_SLUG = re.compile(f"^{SLUG_BODY}$")
_FLAGS = {
    "purpose": "--purpose",
    "procedure": "--procedure",
    "aliases": "--alias",
    "operator_text": "--operator-text",
    "evidence": "--evidence",
}
_OPEN = "initiated"


def _refuse(failed: str, why: str) -> NoReturn:
    msg = (
        f"{failed} {why} Nothing was written; correct the call and re-run "
        "`uv run gz wp order new <WP-id> --slug <slug> --purpose <text> --operator-text "
        "<words>`."
    )
    raise PolicyBreachError(msg)


def _schema_errors(exc: PydanticValidationError) -> str:
    """Name each refused field by the flag the operator typed, never the model's field.

    Returns:
        One clause per refused field, joined by semicolons.

    """
    return "; ".join(
        f"{_FLAGS.get(str(error['loc'][0]), str(error['loc'][0]))}: {error['msg']}"
        for error in exc.errors()
    )


def open_package_refusal(
    ledger: Ledger, package: WorkPackage, what: str, why: str
) -> tuple[str, str] | None:
    """Read whether a package is open to take ``what``, an order or a repair REQ.

    ``why`` is the ruling that keeps the package open for it.

    Returns:
        What failed and why, or None when the package is initiated and not closed.

    """
    state = work_package_state(ledger, package.id)
    if state == _OPEN:
        return None
    return (
        f"Work package {package.id} is {state or 'not initiated'}.",
        (
            f"{what} is written into a {package.kind} package that is initiated and not closed, "
            f"{why}; `uv run gz wp initiate {package.id} --operator-text <words>` initiates one."
        ),
    )


def store_broken(breaches: list[str], store: str) -> NoReturn:
    """Refuse a write into a store that breaks its rules before the call (exit 3).

    Raises:
        PolicyBreachError: Always; nothing is written.

    """
    msg = (
        f"{' '.join(breaches)} data/catalog/{store} breaks its rules already, before this "
        "call, so nothing was written. Run `uv run gz validate --catalog`, which names each "
        "finding, and repair the store before writing again."
    )
    raise PolicyBreachError(msg)


def _booked_lost(catalog: Catalog, ledger: Ledger) -> None:
    """Refuse every write while the store has lost an order the ledger names (ruling 52)."""
    if missing := sorted(booked_order_ids(ledger) - {order.id for order in catalog.orders}):
        store_broken(
            [
                (
                    f"Orders {', '.join(missing)} have ledger events but no record; an order "
                    "is born on the ledger and its id is never reused (RP-12 rulings 43, 52)."
                )
            ],
            "orders.json",
        )


def wp_order_new_cmd(
    *, work_package: str, record: dict[str, object], opening: dict[str, str], as_json: bool
) -> None:
    """Write a new order's record and book its opening (RP-12 rulings 43 and 52).

    ``record`` carries the verb's fields bar the id and the package: the slug, the
    purpose, the procedure and the aliases. ``opening`` carries the operator's words
    and the evidence its `order_transitioned` to `opened` books.

    A refusal of the slug, a field, the package's state, the opening or a rule `gz
    validate --catalog` reads exits 3 through `_refuse` and writes nothing.
    """
    config = ensure_initialized()
    root = get_project_root()
    catalog = load_catalog(root)
    ledger = Ledger(root / config.paths.ledger)
    package = _package(catalog, work_package)
    _booked_lost(catalog, ledger)
    for field, value in opening.items():
        if not value.strip():
            _refuse(
                f"{_FLAGS[field]} is empty.",
                "An order is opened on the operator's words and booked on the ledger "
                "(RP-12 ruling 52).",
            )
    slug = str(record["slug"])
    if not _SLUG.match(slug):
        _refuse(
            f"--slug {slug!r} is not lowercase words joined by hyphens.",
            "It is the last part of the order's id, RO-nnnn-<slug> (requirements model § 13.2).",
        )
    try:
        order = Order.model_validate(
            {
                **{key: value for key, value in record.items() if key != "slug"},
                "id": next_order_id(
                    catalog, slug, booked_order_ids(ledger, stream="history"), package.kind
                ),
                "work_package": package.id,
            }
        )
    except PydanticValidationError as exc:
        _refuse(f"{_schema_errors(exc)}.", "The order record is ruled by RP-12 ruling 46.")
    try:
        staged = stage_order(catalog, order)
    except OrderStoreError as exc:
        if exc.in_store:
            store_broken(exc.breaches, "orders.json")
        _refuse(
            " ".join(exc.breaches),
            "The rulings are in docs/governance/harbor-ro12-contractor-kit.md.",
        )
    why = "since its close reads every order's Gate 5 (RP-12 rulings 2 and 44)"
    if refusal := open_package_refusal(ledger, package, "An order", why):
        _refuse(*refusal)
    move = OrderMove(
        order=order.id,
        to_state="opened",
        evidence=opening["evidence"],
        operator_text=opening["operator_text"],
    )
    try:
        record_order_transition(staged, ledger, move)
    except OrderLedgerError as exc:
        _refuse(str(exc), "The rulings are in docs/governance/harbor-ro12-contractor-kit.md.")
    write_orders(root, staged)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(order if as_json else f"Wrote {order.id} in {package.id} ({package.kind}).")


_RERUN = {
    "frozen": (
        "`uv run gz wp order freeze <order-id> --baseline REQ-nnnn-<slug>@<revision> "
        "--risk-note <text> "
        "--review-receipt <id> [--approve-alteration <id>] [--declare <kind>:<name>] "
        "--evidence <text>`"
    ),
    "commenced": (
        "`uv run gz wp order commence <order-id> --evidence <text> [--no-isolation <why>]`"
    ),
    "accepted": "`uv run gz wp order accept <order-id> --evidence <text>`",
    "closed": (
        "`uv run gz wp order close <order-id> --decision <proceed|redirect|pause|terminate> "
        "--attestor g0 --attestation-text <words> --evidence <text> [--residual-risk <text> | "
        "--superseded-by <order-id> | --revisit-condition <text>] "
        "[--landed <sha> --req REQ-nnnn-<slug>@<revision>]`"
    ),
}


def _refuse_move(to_state: str, failed: str) -> NoReturn:
    msg = f"{failed} Nothing was written; correct the call and re-run {_RERUN[to_state]}."
    raise PolicyBreachError(msg)


def _baseline_entry(to_state: str, entry: str, flag: str = "--baseline") -> BaselinedReq:
    req, _, revision = entry.partition("@")
    if not req or not revision.isdigit():
        _refuse_move(to_state, f"{flag} {entry!r} is not REQ-nnnn-<slug>@<revision>.")
    return BaselinedReq(req=req, revision=int(revision))


#: The kinds a freeze declares a control of, a closed set (RP-12 ruling 269).
_DECLARED_KINDS: tuple[str, ...] = get_args(DeclaredControlKind)


def _declared_control(surfaces: ProjectSurfaces, written: str) -> DeclaredControl:
    """Resolve one ``--declare <kind>:<name>`` against today's registries (ruling 268).

    A hook is written as its registry's own name, `hook:settings:<script>` or
    `hook:pre-commit:<id>`, so one control has one red-witness point however it was
    spelled; every other kind keeps the name it was written with.

    Returns:
        The declared control.

    """
    kind, colon, name = written.partition(":")
    if not colon or kind not in _DECLARED_KINDS or not name:
        _refuse_move(
            "frozen",
            f"--declare {written!r} is not <kind>:<name>, <kind> one of "
            f"{', '.join(_DECLARED_KINDS)} (RP-12 rulings 268 and 269).",
        )
    if re.fullmatch(DECLARED_CONTROL_PATTERN, written) is None:
        _refuse_move(
            "frozen",
            f"--declare {written!r} names a {kind} whose name the point grammar does not "
            "admit: a name starts with a letter or digit and holds only letters, digits, "
            "`.`, `_`, `:` and `-`, since it becomes <order-id>/red/<kind>:<name> (RP-12 "
            "ruling 268). Rename the control, or declare one whose name the grammar admits.",
        )
    resolved = surfaces.resolve(kind, name)
    if resolved is None:
        _refuse_move(
            "frozen",
            f"--declare {written!r} names no {kind} the project holds; a declared control "
            "resolves against the registry that holds its kind, as a tag's surface does "
            "(RP-12 rulings 112, 123 and 268).",
        )
    key = resolved if kind == "hook" else name
    return DeclaredControl.model_validate(
        {"control": f"{kind}:{key}", "kind": kind, "surface_name": resolved}
    )


def wp_order_transition_cmd(
    *,
    fields: dict[str, object],
    baseline: list[str] | None,
    as_json: bool,
    declared: list[str] | None = None,
    called_by_subagent: bool = False,
) -> None:
    """Move an order one step, `frozen` or `commenced` (RP-12 O2 task 3).

    ``fields`` are the ``OrderMove`` fields the verb's flags supplied; a freeze's
    ``baseline`` arrives as ``REQ-nnnn-<slug>@<revision>`` strings and its ``declared``
    controls as ``<kind>:<name>``, each resolved against the project's registries
    (rulings 266, 268 and 269). A freeze seals the
    package's footprint (ruling 56), a work package's being its outcome's modules, so a
    repair package's is refused while its footprint does not hold, and approves the
    package's alterations no earlier freeze approved (ruling
    63); a commencement crosses the airlock inward on the package's slice (ruling 65).
    Commencement is the coordinator's unstamped call (ruling 144), refused from a
    subagent's call before anything is read; it waits on every tag issued on the
    order being hung, or with none on ``no_isolation`` (rulings 108, 117 and 143).
    An unknown order exits 1; any refusal exits 3 and writes nothing.
    """
    to_state = str(fields["to_state"])
    if called_by_subagent and to_state == "commenced":
        _refuse_move(
            to_state,
            "A commencement is refused from a subagent's call: commencement is the "
            "coordinator's act (record C1), from the unstamped operator-facing session "
            "(RP-12 rulings 114 and 144). Run it from the main session.",
        )
    config = ensure_initialized()
    root = get_project_root()
    catalog = load_catalog(root)
    ledger = Ledger(root / config.paths.ledger)
    _booked_lost(catalog, ledger)
    order = _order(catalog, str(fields["order"]))
    fields = catalog.stored_ids({**fields, "order": order.id})
    package = _package(catalog, order.work_package)
    if (refusal := order_move_refusal(ledger, order, to_state)) not in {None, ""}:
        _refuse_move(to_state, refusal)
    if to_state == "frozen" and (refusal := freeze_refusal(root, package, ledger)) not in {
        None,
        "",
    }:
        _refuse_move(to_state, f"{refusal} An order's freeze seals it (RP-12 ruling 56).")
    entries = [_baseline_entry(to_state, entry) for entry in baseline or ()]
    surfaces = ProjectSurfaces(root)
    controls = [_declared_control(surfaces, written) for written in declared or ()]
    move = OrderMove.model_validate(
        {
            **fields,
            **({"baseline": entries} if entries else {}),
            **({"declared_controls": controls} if controls else {}),
        }
    )
    try:
        event = record_order_transition(
            catalog,
            ledger,
            move,
            prepare=lambda reading: read_as_booked(root, reading, move.baseline),
        )
    except (OrderLedgerError, TagOutError, DiscrepancyError) as exc:
        _refuse_move(to_state, str(exc))
    _emit_move(event, cross_airlock(root, ledger, package, event.to_state), as_json=as_json)


def _emit_move(event: OrderTransitionedEvent, crossed: str | None, *, as_json: bool) -> None:
    """Print the move and, for a move across the airlock, what it read (RP-12 ruling 65)."""
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(
        event if as_json else f"{event.id}: {event.from_state or 'nothing'} -> {event.to_state}"
    )
    if not as_json:
        # Ruling 171: acceptance names each carry; its Gate 5 then takes a pause alone.
        for carry in event.carried:
            fmt.emit(f"  carried: {carry.tag_id} on {carry.discrepancy_id} (Gate 5: pause alone)")
    if crossed not in {None, ""} and not as_json:
        fmt.emit(f"  {crossed}")


def wp_order_show_cmd(*, order_id: str, as_json: bool) -> None:
    """Show an order's record, its package's kind, its state, baseline and holds (44, 78)."""
    config = ensure_initialized()
    root = get_project_root()
    catalog = load_catalog(root)
    ledger = Ledger(root / config.paths.ledger)
    order = _order(catalog, order_id)
    package = _package(catalog, order.work_package)
    state = order_state(ledger, order.id)
    baseline = order_baseline(ledger, order.id)
    holds = order_holds(ledger, order.id)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit(
            {
                "record": order.model_dump(mode="json"),
                "kind": package.kind,
                "state": state,
                "baseline": baseline,
                "holds": holds,
            }
        )
        return
    fmt.emit(f"{order.id} in {package.id} ({package.kind})")
    fmt.emit(f"  state: {state or 'not opened'}")
    fmt.emit(f"  baseline: {', '.join(f'{r}@{n}' for r, n in baseline.items()) or 'none'}")
    fmt.emit(f"  holds: {', '.join(f'{r}@{n}' for r, n in holds.items()) or 'none'}")
    fmt.emit(f"  aliases: {', '.join(order.aliases) or 'none'}")
    fmt.emit(f"  purpose: {order.purpose}")
    fmt.emit(f"  procedure: {order.procedure}")


def wp_order_accept_cmd(*, order_id: str, evidence: str, as_json: bool) -> None:
    """Accept a commenced order once its acceptance reads ready (RP-12 ruling 60).

    The lifecycle and the order's block are read first, so a refusal names them
    (ruling 59) before readiness. Then the order's own readiness is read, its
    obligations its frozen REQs and its proofs and reviews under its id, with the
    review-round limit of GHI #1028, and the repair package's sealed footprint
    (ruling 56), all on every order, so a refusal names each blocker (ruling 88).
    An order stopped by an exit is excused them, and Gate 5 is how it closes; the
    move books whether the order read ready as ``acceptance_ready``, which its
    Gate 5 reads, so a stopped order that read ready may still proceed (rulings
    80 and 84). A tag the order hung and nobody cleared holds every order, a
    stopped one included, named beside the other blockers (refusal 6, ruling
    142), unless one open due-by line of the coordinator's carries it; the move
    books each carry and the verb prints it (rulings 171, 184 and 186). The
    move crosses the airlock outward on the package's slice (ruling 65). An
    unknown order exits 1; any refusal exits 3 and books nothing.

    Raises:
        PolicyBreachError: The lifecycle or the block refuses the move, acceptance
            reports its blockers, or a file lies outside the footprint.

    """
    config = ensure_initialized()
    root = get_project_root()
    catalog = load_catalog(root)
    ledger = Ledger(root / config.paths.ledger)
    _booked_lost(catalog, ledger)
    order = _order(catalog, order_id)
    package = _package(catalog, order.work_package)
    if (refusal := order_move_refusal(ledger, order, "accepted")) not in {None, ""}:
        _refuse_move("accepted", refusal)
    refusal = round_bound_refusal(root, order.id)
    blockers = [
        *acceptance_blockers(root, order.id, dispatch_scope=dispatch_validator_scope),
        *([refusal] if refusal not in {None, ""} else []),
    ]
    # Ruling 88: the footprint is read on every order, beside any other blocker.
    if (outside := footprint_refusal(root, package, ledger)) not in {None, ""}:
        blockers.append(outside)
    # Ruling 84: a stopped order is excused its blockers, so none is named as refusing it,
    # but whether it read ready is booked.
    refusing = [] if order_took_stopping_exit(ledger, order.id) else blockers
    ready = not blockers
    move = OrderMove(order=order.id, to_state="accepted", evidence=evidence, acceptance_ready=ready)
    try:
        # Refusal 6 and rulings 142, 171 and 186: a hung tag neither cleared nor carried by
        # one open due-by line holds every order, a stopped one included; a tag or line row
        # the leaf readers cannot read is refused with its void (rulings 141 and 184).
        if (hung := hung_tag_refusal(ledger, order)) not in {None, ""} or refusing:
            raise PolicyBreachError(
                "\n".join([*refusing, *([hung] if hung not in {None, ""} else [])])
            )
        event = record_order_transition(catalog, ledger, move)
    except (OrderLedgerError, TagOutError, DiscrepancyError) as exc:
        _refuse_move("accepted", str(exc))
    _emit_move(event, cross_airlock(root, ledger, package, event.to_state), as_json=as_json)


def wp_order_close_cmd(
    *,
    fields: dict[str, object],
    called_by_subagent: bool,
    as_json: bool,
    landed: list[str] | None = None,
    reqs: list[str] | None = None,
) -> None:
    """Close an order through Gate 5 at the order (RP-12 rulings 30 and 73 to 77).

    ``fields`` are the ``OrderMove`` fields the verb's flags supplied, those not given
    left out so a decision's refusal of another decision's field reads them. Gate 5
    is the operator's act, so a call the dispatch stamp marks as a subagent's is
    refused (ruling 77). The order closes from `accepted`, or from `opened` as a
    terminate alone (ruling 74), with the decision, the attestor, the operator's
    verbatim words and the field the decision names (ruling 73); a redirect names an
    order of the same package already opened and not frozen (ruling 75). An opened
    order proceeds on ``landed`` commits naming ``reqs``, ``REQ-nnnn-<slug>@<revision>``,
    once its own final point is signed for exactly them, git read in the project's root
    (REQ-0010). An unknown order exits 1; any refusal exits 3 and books nothing.

    Raises:
        PolicyBreachError: The call is a subagent's, a booked order lost its record,
            the lifecycle, the block or Gate 5's own rules refuse the close, or git
            cannot be read for a landed close.

    """
    if called_by_subagent:
        msg = (
            "Gate 5 is refused from a subagent's call: it is the operator's act, recorded "
            "on the operator's own words (RP-12 ruling 77, AGENTS.md § Attestation). Run "
            "it from the main session."
        )
        raise PolicyBreachError(msg)
    config = ensure_initialized()
    root = get_project_root()
    catalog = load_catalog(root)
    ledger = Ledger(root / config.paths.ledger)
    _booked_lost(catalog, ledger)
    order = _order(catalog, str(fields["order"]))
    fields = catalog.stored_ids({**fields, "order": order.id})
    if (refusal := order_move_refusal(ledger, order, "closed")) not in {None, ""}:
        _refuse_move("closed", refusal)
    entries = [_baseline_entry("closed", entry, "--req") for entry in reqs or ()]
    scope = {
        **({"landed_commits": tuple(landed)} if landed not in (None, []) else {}),
        **({"landed_reqs": tuple(entries)} if entries else {}),
    }
    move = OrderMove.model_validate({**fields, **scope, "to_state": "closed"})
    try:
        # Git is read for a landed close alone (REQ-0010); every other close reads none.
        reader = {"commits": GitCommitReader(root)} if move.landed else {}
        event = record_order_transition(
            catalog,
            ledger,
            move,
            prepare=lambda reading: read_as_booked(root, reading, move.landed_reqs),
            **reader,
        )
    except (OrderLedgerError, CommitsUnreadableError) as exc:
        _refuse_move("closed", str(exc))
    _emit_move(event, None, as_json=as_json)
