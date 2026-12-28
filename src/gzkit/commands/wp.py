"""``gz wp`` commands over the work packages (drydock RO-5 tranche 2).

The verbs the operator named on 2026-10-28 ("gz wp <verb> (Recommended)"):
`new` and `attach` edit `data/catalog/work_packages.json` through
`gzkit.work_package_store`; `initiate`, `freeze`, `commence`, `accept` and
`close` book `work_package_transitioned`; `change` books `work_package_changed`;
`show` reads a package and its ledger history. A refusal of the ruled grammar
exits 3 and writes nothing; an unknown package exits 1.

Tranche 3 (ruling 7 and the operator's rulings of 2026-10-28): `new` and
`attach` check the store edit, then label and comment each issue they add on
GitHub, then write, so a failed `gh` call exits 2 and writes nothing; `resolve`
books `work_package_issue_closed` (ruling 10) and never closes the package.

RO-14 tranche 1: `dispatch`, `block` and `unblock` book the run's events through
`gzkit.work_package_run`, which holds the fix-cycle bound (GHI #1200). `runs`
reads every run in flight from the ledger (GHI #1203).

RO-14 act 6: `commence` and `accept` cross the airlock through
`gzkit.work_package_transit`, and `accept` refuses a file outside a declared
footprint (GHI #1185).
"""

from pathlib import Path
from typing import TYPE_CHECKING, Literal

from pydantic import BaseModel, ConfigDict

from gzkit.acceptance_store import (
    acceptance_blockers,
    refutation_counts,
    round_bound_refusal,
)
from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.catalog_intake import read_as_booked
from gzkit.commands.common import ensure_initialized, get_project_root
from gzkit.commands.open_session import open_session_id
from gzkit.commands.validate_cmd import dispatch_validator_scope
from gzkit.core.exceptions import (
    PolicyBreachError,
    ResourceNotFoundError,
    TransientError,
    ValidationError,
)
from gzkit.events import BaselinedReq, WorkPackageTransitionedEvent
from gzkit.governance.trust_audits.catalog import footprint_breaches, held_issueless
from gzkit.ledger import Ledger
from gzkit.legacy_units import (
    LegacyUnitNotFoundError,
    LegacyUnitRetiredError,
    withdraw_legacy_unit,
)
from gzkit.models.catalog import Alteration, Catalog, Departure, WorkPackage, load_catalog
from gzkit.mx.git_commits import CommitsUnreadableError, GitCommitReader
from gzkit.work_package_github import WorkPackageGithubError, tag_issues
from gzkit.work_package_ledger import (
    ChangeRequest,
    IssueClosure,
    TransitionRequest,
    WorkPackageLedgerError,
    block_refusal,
    booked_work_package_ids,
    declared_modules,
    footprint_sealed,
    is_held,
    lifecycle_refusal,
    open_issues,
    record_work_package_change,
    record_work_package_issue_closed,
    record_work_package_transition,
    stamped_change_refusal,
    standing_stop,
    withdrawn_outcome_refusal,
    work_package_lane,
    work_package_state,
)
from gzkit.work_package_run import (
    BlockRequest,
    DispatchRequest,
    RunPosition,
    UnblockRequest,
    dispatch_line,
    find_dispatch,
    history_move,
    package_history,
    record_dispatch_void,
    record_work_package_block,
    record_work_package_dispatch,
    record_work_package_unblock,
    run_position,
    run_positions,
    took_stopping_exit,
)
from gzkit.work_package_store import WorkPackageStoreError, held_id, next_id, stage, write
from gzkit.work_package_transit import (
    NEW_FILE_ROUTE,
    cross_airlock,
    footprint_refusal,
    freeze_refusal,
    module_gaps,
    package_changes,
)

if TYPE_CHECKING:
    from collections.abc import Mapping


def _context() -> tuple[Path, Catalog, Ledger]:
    config = ensure_initialized()
    root = get_project_root()
    return root, load_catalog(root), Ledger(root / config.paths.ledger)


def _held(catalog: Catalog, work_package: str) -> WorkPackage:
    """Find the package a name keys, its id or an old name (requirements model § 13.3).

    Returns:
        The record; a caller books under its stored id, never the name it was given.

    Raises:
        ResourceNotFoundError: No record answers to the name.

    """
    held = catalog.package_named(work_package)
    if held is None:
        msg = (
            f"Work package {work_package!r} is not in data/catalog/work_packages.json. "
            "List the store with `uv run gz wp show <id>` or create one with `gz wp new`."
        )
        raise ResourceNotFoundError(msg)
    return held


def _resolved[V](catalog: Catalog, fields: Mapping[str, V]) -> dict[str, V | str]:
    """Read the package and order a call names to the ids the store holds them under.

    An old name, `RO-9` or an `ORD-` id among them, resolves to its record (requirements
    model § 13.3; GHI #1302), so the ledger books the stored id. An order no record answers
    is left as named, for the writer's own refusal.

    Returns:
        The fields, the package's and the order's names replaced by their stored ids.

    """
    _held(catalog, str(fields["work_package"]))
    return catalog.stored_ids(fields)


def _store(
    root: Path, catalog: Catalog, package: WorkPackage, added: tuple[int, ...] = ()
) -> Catalog:
    """Check the edit, tag the issues it adds on GitHub, then write (tranche 3).

    Returns:
        The catalog as written.

    Raises:
        PolicyBreachError: The edit breaks a rule `gz validate --catalog` reads.
        TransientError: A `gh` call failed; nothing was written.

    """
    try:
        staged = stage(catalog, package, held_issueless(root))
    except WorkPackageStoreError as exc:
        raise PolicyBreachError(str(exc)) from exc
    try:
        if added:
            tag_issues(package.id, added)
    except WorkPackageGithubError as exc:
        msg = f"{exc} Nothing was written; re-run once gh works."
        raise TransientError(msg) from exc
    write(root, staged)
    return staged


def _parse_alteration(spec: str) -> Alteration:
    """Read `ID:reconnected|replaced|retired:description`.

    Returns:
        The alteration.

    Raises:
        PolicyBreachError: The spec is not three colon-separated parts of the ruled kinds.

    """
    parts = spec.split(":", 2)
    if len(parts) != len(("id", "change", "description")):
        msg = f"Alteration {spec!r} is not ID:reconnected|replaced|retired:description."
        raise PolicyBreachError(msg)
    alteration_id, change, description = parts
    try:
        return Alteration.model_validate(
            {"id": alteration_id, "description": description, "configuration_change": change}
        )
    except ValueError as exc:
        msg = f"Alteration {spec!r}: {exc}"
        raise PolicyBreachError(msg) from exc


def _kind(record: dict[str, object]) -> Literal["work", "repair"]:
    """Read the record's kind, which names its id's sequence (W29).

    Returns:
        The kind; a value outside the two is refused by the record's schema after.

    """
    return "repair" if record.get("kind") == "repair" else "work"


def _new_id(
    catalog: Catalog, record: dict[str, object], number: int | None, booked: set[str]
) -> str:
    """Return the new record's id: the next of its kind's sequence, or a held number.

    Returns:
        The id.

    Raises:
        PolicyBreachError: ``number`` is given for a work package, or `held_id` refuses it.

    """
    slug, kind = str(record["slug"]), _kind(record)
    if number is None:
        return next_id(catalog, slug, kind, booked)
    if kind != "repair":
        msg = (
            "--number takes a held drydock package's number, a repair package's; a work "
            "package takes the next number of its sequence (requirements model § 13.3)."
        )
        raise PolicyBreachError(msg)
    try:
        return held_id(catalog, slug, number, booked)
    except WorkPackageStoreError as exc:
        raise PolicyBreachError(str(exc)) from exc


def wp_new_cmd(
    *,
    record: dict[str, object],
    alterations: list[str],
    as_json: bool,
    number: int | None = None,
) -> None:
    """Write a new work-package record with the next id in the one series (RO-5 ruling 6).

    ``record`` carries the verb's fields bar the id, the evidence and the alterations,
    which arrive as ``ID:change:description`` specs. ``number`` writes a held drydock
    package at the number § 13.3 holds (the minting's act 3).

    A work package is read, checked and written under the ledger's one lock, so a withdrawal of
    its outcome is seen or waits (REQ-0027 criterion 7). A repair package names no outcome, and
    its `gh` calls would hold the lock, so it is written outside it.
    """
    root, _, ledger = _context()
    written: list[tuple[Catalog, WorkPackage]] = []

    def compose(reading: Ledger) -> list[BaseModel]:
        written.append(_write_new(root, reading, record, alterations, number))
        return []

    if _kind(record) == "work":
        ledger.book_checked_act(compose)
    else:
        compose(ledger)
    catalog, package = written[0]
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    # The confirmation shows the resolved outcome, its code beside its id (operator,
    # 2026-12-20, "A"); the JSON record stays as stored.
    outcome = catalog.outcome_named(package.outcome) if package.outcome is not None else None
    delivers = f", delivering {outcome.id} ({outcome.code})" if outcome is not None else ""
    fmt.emit(package if as_json else f"Wrote {package.id} ({package.kind}){delivers}.")


def _write_new(
    root: Path,
    ledger: Ledger,
    record: dict[str, object],
    alterations: list[str],
    number: int | None,
) -> tuple[Catalog, WorkPackage]:
    """Read the catalog, then mint, check and write one new package's record.

    Returns:
        The catalog as read, and the package written.

    Raises:
        PolicyBreachError: The record breaks its schema or a rule `gz validate --catalog`
            reads, or its outcome is withdrawn; nothing is written.

    """
    catalog = load_catalog(root)
    record = _outcome_by_id(catalog, record)
    booked = booked_work_package_ids(ledger, stream="history")
    try:
        identifier = _new_id(catalog, record, number, booked)
    except ValueError as exc:
        msg = f"The record does not match its schema: {exc}"
        raise PolicyBreachError(msg) from exc
    try:
        package = WorkPackage.model_validate(
            {
                **{key: value for key, value in record.items() if key != "slug"},
                "id": identifier,
                "oqe": [],
                "alterations": [_parse_alteration(spec) for spec in alterations],
                "departures": [],
            }
        )
    except ValueError as exc:
        msg = f"The record does not match its schema: {exc}"
        raise PolicyBreachError(msg) from exc
    gaps = module_gaps(root, package.modules) if package.kind == "repair" else []
    if gaps and not footprint_breaches(package):
        raise PolicyBreachError(_gaps_message(gaps))
    if (refusal := withdrawn_outcome_refusal(ledger, package)) is not None:
        raise PolicyBreachError(refusal)
    _store(root, catalog, package, package.issues)
    return catalog, package


def _outcome_by_id(catalog: Catalog, record: dict[str, object]) -> dict[str, object]:
    """Read ``--outcome`` to the `OUT-` id of the outcome it names: the id or its short form.

    The code is a label, never a name the record points by (contract § Rulings of 2026-12-17;
    operator, 2026-12-18, "A").

    Returns:
        The record, its outcome the full `OUT-` id; a record naming none, unchanged.

    Raises:
        PolicyBreachError: The name keys no outcome the catalog holds; nothing is written.

    """
    name = record.get("outcome")
    if not isinstance(name, str):
        return record
    outcome = catalog.outcome_named(name)
    if outcome is None:
        msg = (
            f"--outcome {name} names no outcome data/catalog/outcomes.json holds. Name it by "
            "its OUT- id or its short form, OUT-nnnn; its code is a label."
        )
        raise PolicyBreachError(msg)
    return {**record, "outcome": outcome.id}


def wp_attach_cmd(*, work_package: str, issues: list[int], as_json: bool) -> None:
    """Attach GitHub issues to a repair package; each issue belongs to one package (ruling 2).

    Raises:
        PolicyBreachError: The package is closed; nothing is written.

    """
    root, catalog, ledger = _context()
    held = _held(catalog, work_package)
    work_package = held.id
    if (state := work_package_state(ledger, work_package)) not in {None, "initiated"}:
        msg = (
            f"Work package {work_package} is {state}; it carries no further issue. Another "
            "issue is a new package."
        )
        raise PolicyBreachError(msg)
    package = held.model_copy(update={"issues": (*held.issues, *issues)})
    _store(root, catalog, package, tuple(issues))
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    attached = ", ".join(f"#{issue}" for issue in issues)
    fmt.emit(package if as_json else f"Attached {attached} to {package.id}.")


def _refuse_subagent_gate_5(fields: dict[str, object], *, called_by_subagent: bool) -> None:
    """Refuse a close from a subagent's call: it is the operator's act (rulings 77, 225).

    A work package's close is Gate 5; a repair package's books no Gate 5 of its own
    and is the operator's act on their words.

    Raises:
        PolicyBreachError: The call is a close and the dispatch stamp marks it a subagent's.

    """
    if called_by_subagent and fields.get("to_state") == "closed":
        msg = (
            "A package's close is refused from a subagent's call: it is the operator's act, "
            "Gate 5 on a work package and the operator's words on a repair package (RP-12 "
            "ruling 77, with ruling 225; AGENTS.md § Attestation). Run it from the main session."
        )
        raise PolicyBreachError(msg)


def wp_transition_cmd(
    *,
    fields: dict[str, object],
    baseline: list[str] | None = None,
    called_by_subagent: bool = False,
    as_json: bool,
) -> None:
    """Book one lifecycle move: initiate, freeze, commence, accept or close (ruling 5).

    ``fields`` are the ``TransitionRequest`` fields the verb's flags supplied; a freeze's
    ``baseline`` arrives as ``REQ-nnnn-<slug>@<revision>`` strings.

    A close is Gate 5, the operator's act, so a call the dispatch stamp marks as a
    subagent's is refused (RP-12 ruling 77).

    Raises:
        PolicyBreachError: A subagent's close, or the lifecycle or the move's own rules
            refuse it; nothing is written.

    """
    _refuse_subagent_gate_5(fields, called_by_subagent=called_by_subagent)
    root, catalog, ledger = _context()
    fields = _resolved(catalog, fields)
    held = _held(catalog, str(fields["work_package"]))
    current = work_package_state(ledger, held.id)
    if (refusal := lifecycle_refusal(held, current, str(fields["to_state"]))) not in {None, ""}:
        raise PolicyBreachError(refusal)
    if (refusal := block_refusal(ledger, held.id)) not in {None, ""}:
        raise PolicyBreachError(refusal)
    if fields.get("to_state") == "frozen" and current == "initiated":
        refusal = freeze_refusal(root, held, ledger)
        if refusal not in {None, ""}:
            raise PolicyBreachError(refusal)
    if fields.get("to_state") == "accepted":
        _refuse_unready(root, ledger, str(fields["work_package"]))
        _refuse_outside_footprint(root, ledger, held)
    if fields.get("to_state") == "closed" and fields.get("decision") == "proceed":
        _refuse_undelivered_proceed(root, ledger, str(fields["work_package"]))
    if baseline is not None:
        fields = {**fields, "baseline": [_baselined(entry) for entry in baseline]}
    try:
        move = TransitionRequest.model_validate(fields)
        event = record_work_package_transition(
            catalog,
            ledger,
            move,
            prepare=lambda reading: read_as_booked(root, reading, move.baseline),
        )
    except (WorkPackageLedgerError, ValueError) as exc:
        raise PolicyBreachError(str(exc)) from exc
    crossed = cross_airlock(root, ledger, held, event.to_state)
    _emit_transition(event, held, crossed, as_json=as_json)


def _emit_transition(
    event: WorkPackageTransitionedEvent, held: WorkPackage, crossed: str | None, *, as_json: bool
) -> None:
    """Print the move, what the airlock read, and a repair close's orders and holds."""
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit(event)
        return
    fmt.emit(f"{event.id}: {event.from_state or 'nothing'} -> {event.to_state}")
    if crossed not in {None, ""}:
        fmt.emit(f"  {crossed}")
    if event.to_state == "closed" and held.kind == "repair":
        # Ruling 78: the repair close shows its orders' Gate 5 and what holds.
        decided = ", ".join(f"{o} {d}" for o, d in event.order_decisions.items())
        fmt.emit(f"  orders: {decided or 'none'}")
        fmt.emit(f"  holds: {', '.join(event.held_reqs) or 'none'}")


def _refuse_outside_footprint(root: Path, ledger: Ledger, package: WorkPackage) -> None:
    """Refuse final inspection of a file outside a declared footprint (RO-14 act 6).

    A package stopped by an exit is excused, as it is from readiness: it claims no
    delivery. The exit still books what it changed.

    Raises:
        PolicyBreachError: The refusal names the files and the governed next step.

    """
    if took_stopping_exit(ledger, package.id):
        return
    refusal = footprint_refusal(root, package, ledger)
    if refusal not in {None, ""}:
        raise PolicyBreachError(refusal)


def _refuse_unready(root: Path, ledger: Ledger, work_package: str) -> None:
    """Refuse final inspection until the acceptance reducer reads ready (RO-14 act 5).

    A package stopped by an exit is excused: it claims no delivery, and Gate 5 is
    how it closes (ruling 12), so requiring proof would leave it fenced for good.

    Raises:
        PolicyBreachError: Acceptance reports its blockers.

    """
    if took_stopping_exit(ledger, work_package):
        return
    refusal = round_bound_refusal(root, work_package)
    blockers = [
        *acceptance_blockers(root, work_package, dispatch_scope=dispatch_validator_scope),
        *([refusal] if refusal not in {None, ""} else []),
    ]
    if blockers:
        raise PolicyBreachError("\n".join(blockers))


def _refuse_undelivered_proceed(root: Path, ledger: Ledger, work_package: str) -> None:
    """Refuse `proceed` on a stopped package that acceptance never read ready.

    Raises:
        PolicyBreachError: The package was excused at acceptance, so it claims no delivery.

    """
    if took_stopping_exit(ledger, work_package) and acceptance_blockers(
        root, work_package, dispatch_scope=dispatch_validator_scope
    ):
        msg = (
            f"{work_package} took a stopping exit and acceptance does not read ready, so it "
            "delivered nothing to proceed with. Close it as `redirect`, `pause` or `terminate`."
        )
        raise PolicyBreachError(msg)


def wp_withdraw_legacy_cmd(
    *, unit: str, reason: str, attestor: str, dry_run: bool, as_json: bool
) -> None:
    """Withdraw a legacy unit, the successor to `gz obpi withdraw` (RO-14 act 7).

    Raises:
        PolicyBreachError: The reason or the witness is blank, or the unit is terminal;
            nothing is written.
        ResourceNotFoundError: The ledger holds no such unit.

    """
    ledger = Ledger(get_project_root() / ensure_initialized().paths.ledger)
    if not reason.strip() or not attestor.strip():
        msg = (
            "A withdrawal names why, and a human witnesses it (OBPI state machine, the "
            "`withdrawn` transition). Re-run with a non-empty --reason and --attestor."
        )
        raise PolicyBreachError(msg)
    try:
        event = withdraw_legacy_unit(ledger, unit, reason, attestor, book=not dry_run)
    except LegacyUnitNotFoundError as exc:
        raise ResourceNotFoundError(str(exc)) from exc
    except LegacyUnitRetiredError as exc:
        msg = f"{exc}. A withdrawal is permanent, so nothing is owed."
        raise PolicyBreachError(msg) from exc
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit(event.model_dump())
    elif dry_run:
        fmt.emit(f"Dry run, nothing booked:\n{event.model_dump_json(indent=2)}")
    else:
        fmt.emit(f"{event.id}: withdrawn.")


def _baselined(entry: str) -> BaselinedReq:
    req, _, revision = entry.partition("@")
    if not revision.isdigit():
        msg = f"Baseline entry {entry!r} is not REQ-nnnn-<slug>@<revision>."
        raise PolicyBreachError(msg)
    return BaselinedReq(req=req, revision=int(revision))


def _new_item(fields: dict[str, object], item: dict[str, object]) -> dict[str, object] | None:
    """Read a new alteration or departure from the change's flags.

    Returns:
        The item's fields, or None when the change names an item already recorded.

    """
    base = {"id": fields["item"], "description": fields["change"]}
    if item["configuration_change"] is not None:
        return {**base, "configuration_change": item["configuration_change"]}
    if item["form"] is not None:
        departure = ("form", "duration", "clear_by", "req")
        return {**base, **{key: item[key] for key in departure}}
    return None


def wp_change_cmd(
    *,
    fields: dict[str, object],
    item_fields: dict[str, object],
    modules: list[str] | None = None,
    dropped: list[str] | None = None,
    called_by_subagent: bool = False,
    as_json: bool,
) -> None:
    """Book one change on the ladder; a new alteration or departure joins the store with it.

    A departure (or alteration) not yet in the record is written to the store only once
    the event is booked, so a refused change leaves both the ledger and the store as they
    were. `modules` are the paths a change order adds to a repair package's footprint,
    written on the same terms, and `dropped` the paths one removes before the freeze.

    The rung decides who approves (RP-12 rulings 221 and 226): the operator's five rungs
    on the attestor and their words, pen and ink on the open MX session read from the
    marker once the writer's own refusals pass, as the coordinator's unblock answers are.
    A subagent's call is refused before anything else, the store staged or the marker read.

    Raises:
        PolicyBreachError: The rung, its approver's mark or package state refuses the
            change; nothing is written.

    """
    if called_by_subagent:
        raise PolicyBreachError(stamped_change_refusal(str(fields["rung"])))
    root, catalog, ledger = _context()
    fields = _resolved(catalog, fields)
    held = _held(catalog, str(fields["work_package"]))
    staged = catalog
    new_item = _new_item(fields, item_fields)
    if new_item is not None:
        staged = _with_item(root, catalog, held, str(fields["rung"]), new_item)
    added: tuple[str, ...] = ()
    if (modules is not None and len(modules) > 0) or (dropped is not None and len(dropped) > 0):
        move = _FootprintMove(
            rung=str(fields["rung"]), added=tuple(modules or ()), dropped=tuple(dropped or ())
        )
        staged, added = _with_modules(root, staged, ledger, held, move)
    try:
        request = ChangeRequest.model_validate({**fields, "modules": added})
        event = record_work_package_change(
            staged,
            ledger,
            request,
            read_session=lambda: _mx_mark(
                root,
                ledger,
                act="to carry the coordinator's pen-and-ink change",
                again="record the change",
            ),
        )
    except (WorkPackageLedgerError, ValueError) as exc:
        raise PolicyBreachError(str(exc)) from exc
    if staged is not catalog:
        write(root, staged)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(event if as_json else f"{event.id}: {event.rung} recorded ({event.approver}).")


def _gaps_message(gaps: list[str]) -> str:
    return (
        f"{'; '.join(gaps)}. A footprint takes the check Allowed Paths take (GHI #393). Re-run "
        f"naming an existing path, {NEW_FILE_ROUTE}."
    )


class _FootprintMove(BaseModel):
    """The paths one change order adds to or drops from a footprint."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    rung: str
    added: tuple[str, ...]
    dropped: tuple[str, ...]


def _with_modules(
    root: Path, catalog: Catalog, ledger: Ledger, held: WorkPackage, move: _FootprintMove
) -> tuple[Catalog, tuple[str, ...]]:
    """Stage what a change order does to the footprint, which keeps what it supersedes.

    A freeze seals the footprint, so a path can be dropped only before one, and a path
    the package changed may be added though it is gone, as a brief's created path may.

    Returns:
        The staged catalog and the paths added.

    Raises:
        PolicyBreachError: The rung is not a change order, a path does not hold, a frozen
            path is dropped, or the store refuses the record.

    """
    if move.rung != "change_order":
        msg = (
            f"A {move.rung} change does not move a footprint: scope is the operator's, and only a "
            "change order keeps what it supersedes. Re-run with `--rung change_order`."
        )
        raise PolicyBreachError(msg)
    if move.dropped and work_package_state(ledger, held.id) != "initiated":
        state = work_package_state(ledger, held.id) or "not initiated"
        msg = (
            f"{held.id} is {state}, and a path drops only while a package is initiated: a "
            "frozen footprint only grows, so a dropped path cannot hide what was allowed. "
            "Initiate the package first, or once frozen add what is missing with `--module`."
        )
        raise PolicyBreachError(msg)
    if move.dropped and footprint_sealed(ledger, held.id):
        msg = (
            f"{held.id}'s footprint is sealed by an order's freeze (RP-12 ruling 56), and a "
            "sealed footprint only grows, so a dropped path cannot hide what was allowed. "
            "Add what is missing with `--module`."
        )
        raise PolicyBreachError(msg)
    declared = declared_modules(ledger, held)
    added = tuple(module for module in move.added if module not in declared)
    kept = tuple(module for module in held.modules if module not in move.dropped)
    try:
        staged = stage(
            catalog,
            held.model_copy(update={"modules": (*kept, *added)}),
            held_issueless(root),
        )
    except WorkPackageStoreError as exc:
        raise PolicyBreachError(str(exc)) from exc
    changes = package_changes(root, held.id)
    gaps = module_gaps(root, added, frozenset(changes.files) if changes else frozenset())
    if gaps:
        raise PolicyBreachError(_gaps_message(gaps))
    return staged, added


def _with_item(
    root: Path, catalog: Catalog, held: WorkPackage, rung: str, item: dict[str, object]
) -> Catalog:
    """Stage a new alteration or departure on the package for the change that records it.

    Returns:
        The staged catalog.

    Raises:
        PolicyBreachError: The rung carries no new item, or the item breaks the store's rules.

    """
    if rung not in {"alteration", "departure"}:
        msg = f"A {rung} change adds no alteration or departure to the record."
        raise PolicyBreachError(msg)
    try:
        if rung == "alteration":
            update = {"alterations": (*held.alterations, Alteration.model_validate(item))}
        else:
            update = {"departures": (*held.departures, Departure.model_validate(item))}
        return stage(catalog, held.model_copy(update=update), held_issueless(root))
    except (WorkPackageStoreError, ValueError) as exc:
        raise PolicyBreachError(str(exc)) from exc


def wp_show_cmd(*, work_package: str, as_json: bool) -> None:
    """Show a package's record, its lifecycle state and its ledger history."""
    _, catalog, ledger = _context()
    package = _held(catalog, work_package)
    work_package = package.id
    history = package_history(ledger, work_package)
    position = run_position(catalog, ledger, work_package)
    state = work_package_state(ledger, work_package)
    lane = work_package_lane(catalog, work_package)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        record = package.model_dump(mode="json")
        fmt.emit(
            {
                "record": record,
                "state": state,
                "lane": lane,
                "footprint": list(declared_modules(ledger, package)),
                "position": position.model_dump() if position else None,
                "history": [row.model_dump() for row in history],
            }
        )
        return
    fmt.emit(f"{package.id} ({package.kind}), state: {state or 'not initiated'}")
    outcome = catalog.outcome_named(package.outcome) if package.outcome is not None else None
    target = (
        f"{outcome.id} ({outcome.code})"
        if outcome is not None
        else package.outcome or ", ".join(f"#{issue}" for issue in package.issues)
    )
    fmt.emit(f"  delivers: {target}  lane: {lane}")
    fmt.emit(f"  footprint: {', '.join(declared_modules(ledger, package)) or 'undeclared'}")
    if position:
        for line in _position_lines(position):
            fmt.emit(f"  {line}")
    for row in history:
        fmt.emit(f"  {row.ts}  {row.event}  {history_move(row)}")


def _position_lines(position: RunPosition) -> list[str]:
    event = position.event.removeprefix("work_package_")
    return [
        f"last: {event} {position.move}",
        f"at: {position.at}",
        f"subject: {position.subject or 'none dispatched'}",
        f"blocked: {'yes' if position.blocked else 'no'}",
    ]


def wp_runs_cmd(*, as_json: bool) -> None:
    """Report what the ledger says every run in flight has reached (GHI #1203)."""
    _, catalog, ledger = _context()
    runs = run_positions(catalog, ledger)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit([run.model_dump() for run in runs])
        return
    if not runs:
        fmt.emit("No work package is in flight.")
    for run in runs:
        on = f"order {run.order} of " if run.order not in {None, ""} else ""
        fmt.emit(f"{on}{run.work_package} ({run.kind}), state: {run.state}")
        for line in _position_lines(run):
            fmt.emit(f"  {line}")
        hold = standing_stop(ledger, run.work_package, run.order)
        if hold is not None:
            # The booking a change order or a departure names with --stop (RP-12 235).
            fmt.emit(f"  stop: {hold.trigger}, booked at {hold.booked_at}")


def wp_resolve_cmd(
    *, work_package: str, issue: int, commit: str, reviewer: str, as_json: bool
) -> None:
    """Book an issue's close against its repair package (ruling 10).

    The close of the package's last issue never closes the package, which closes
    only through Gate 5 (`gz wp close`).

    Raises:
        PolicyBreachError: The close is one ruling 10 refuses; nothing is booked.

    """
    _, catalog, ledger = _context()
    work_package = _held(catalog, work_package).id
    closure = IssueClosure(work_package=work_package, issue=issue, commit=commit, reviewer=reviewer)
    try:
        event = record_work_package_issue_closed(catalog, ledger, closure)
    except WorkPackageLedgerError as exc:
        raise PolicyBreachError(str(exc)) from exc
    still_open = open_issues(catalog, ledger, work_package)
    state = work_package_state(ledger, work_package)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit(
            {
                "event": event.model_dump(mode="json"),
                "open_issues": list(still_open),
                "state": state,
            }
        )
        return
    fmt.emit(f"Recorded #{issue} closed against {work_package} at {event.commit}.")
    if still_open:
        fmt.emit(f"  still open: {', '.join(f'#{i}' for i in still_open)}")
    else:
        fmt.emit(
            f"  every issue is closed; {work_package} stays {state} and closes only "
            "through Gate 5 (gz wp close)."
        )


def wp_evidence_cmd(*, work_package: str, items: list[str], as_json: bool) -> None:
    """Append objective quality evidence to a live package (amendment 1).

    The OQE is required from initiation, so a package not yet initiated or
    already closed takes none; an entry is never edited, removed or repeated.

    Raises:
        PolicyBreachError: The package is not live, or an entry is empty or repeated.

    """
    root, catalog, ledger = _context()
    held = _held(catalog, work_package)
    work_package = held.id
    state = work_package_state(ledger, work_package)
    if state in {None, "closed"}:
        msg = f"Work package {work_package} is {state or 'not initiated'}; it takes no evidence."
        raise PolicyBreachError(msg)
    added = [item.strip() for item in items]
    if not all(added) or len(set(added)) != len(added) or set(added) & set(held.oqe):
        msg = "Each evidence entry is non-empty and recorded once; nothing was written."
        raise PolicyBreachError(msg)
    package = held.model_copy(update={"oqe": (*held.oqe, *added)})
    _store(root, catalog, package)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(
        package
        if as_json
        else f"Recorded {len(added)} OQE entr{'y' if len(added) == 1 else 'ies'} on {work_package}."
    )


def wp_dispatch_cmd(*, fields: dict[str, object], as_json: bool) -> None:
    """Book one dispatch on a package's or an order's run, holding the bound (GHI #1200).

    The dispatch is bound to a minted id and its intended root, by default this
    project's, and the line naming the id goes in the dispatched agent's prompt
    (RP-12 rulings 1 and 35).

    Raises:
        PolicyBreachError: The dispatch is refused, the bound included; nothing is booked.
        ResourceNotFoundError: The intended root is not an existing directory.
        ValidationError: ``--root`` was given empty.

    """
    root, catalog, ledger = _context()
    fields = _resolved(catalog, fields)
    named = fields.get("root")
    if named is not None and not str(named).strip():
        msg = "--root names a directory; it is empty. Omit it to dispatch for this project."
        raise ValidationError(msg)
    intended = Path(str(root if named is None else named)).expanduser().resolve()
    if not intended.is_dir():
        msg = f"The intended root {intended.as_posix()} is not an existing directory."
        raise ResourceNotFoundError(msg)
    try:
        runs = [
            str(fields["work_package"]),
            *([str(fields["order"])] if fields.get("order") else []),
        ]
        for run in runs:
            if (refusal := round_bound_refusal(root, run)) not in {None, ""}:
                raise PolicyBreachError(refusal)
        request = DispatchRequest.model_validate({**fields, "root": intended.as_posix()})
        event = record_work_package_dispatch(catalog, ledger, request)
    except ValueError as exc:
        raise PolicyBreachError(str(exc)) from exc
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit(event)
        return
    on = f"order {event.order} of " if event.order not in {None, ""} else ""
    # A craftsman's dispatch is subject to its order itself (RP-12 ruling 130): name it once.
    subject = "" if event.subject == event.order else f"{event.subject} of "
    fmt.emit(
        f"Recorded {event.role} on {subject}{on}{event.work_package} as dispatch "
        f"{event.dispatch_id}, for {event.intended_root}."
    )
    fmt.emit("Put this line in the dispatched agent's prompt:")
    fmt.emit(dispatch_line(str(event.dispatch_id)))


def wp_dispatch_void_cmd(
    *,
    work_package: str,
    dispatch_id: str,
    reason: str | None,
    called_by_subagent: bool,
    as_json: bool,
) -> None:
    """Abandon a booked dispatch, so it is never open (RP-12 ruling 42).

    Raises:
        PolicyBreachError: The call is a subagent's, or the void is refused.
        ValidationError: ``--reason`` is missing or empty.

    """
    if called_by_subagent:
        msg = (
            "A dispatch void is refused from a subagent's call: it releases the guard "
            "that holds undispatched subagents while a dispatch is open, so only the "
            "coordinator voids (RP-12 ruling 42). Run it from the main session."
        )
        raise PolicyBreachError(msg)
    if reason is None or not reason.strip():
        msg = "--void needs --reason, why the dispatch is abandoned."
        raise ValidationError(msg)
    _root, catalog, ledger = _context()
    work_package = _held(catalog, work_package).id
    try:
        event = record_dispatch_void(ledger, work_package, dispatch_id, reason.strip())
    except ValueError as exc:
        raise PolicyBreachError(str(exc)) from exc
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit(event)
        return
    fmt.emit(f"Voided dispatch {event.dispatch_id} on {event.work_package}: {event.reason}.")


def _read_refutations(root: Path, work_package: str, reason: str) -> tuple[dict[str, int], str]:
    """Read the count, never letting a bad acceptance row cost the escalation.

    Returns:
        The refutations, and the reason, which says when they could not be read.

    """
    try:
        return refutation_counts(root, work_package), reason
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        return {}, f"{reason} (acceptance history unreadable, refutations not counted: {exc})"


def _stop_holder(ledger: Ledger, request: dict[str, str | None], work_package: str) -> str:
    """Read whose refutations a stop counts: its order's, a performer's read from its dispatch.

    The writer refuses a dispatch that may not stop; this only picks the count's key.

    Returns:
        The order the stop names or its performer is dispatched on, else the package.

    """
    dispatch = request.get("dispatch")
    record = find_dispatch(ledger, dispatch) if dispatch not in {None, ""} else None
    return request.get("order") or (record.order if record else None) or work_package


def wp_block_cmd(
    *,
    request: dict[str, str | None],
    called_by_subagent: bool,
    stamped_dispatch_id: str | None,
    as_json: bool,
) -> None:
    """Book a stop on a package, or on the order it names or its performer's dispatch is on.

    The runtime writes its own count, never the caller's (RP-12 ruling 59), and the
    stop's reach and resolver from its trigger (ruling 207). ``stamped_dispatch_id`` is
    the id the call was stamped with, None for the coordinator's unstamped call.

    Raises:
        PolicyBreachError: A subagent's call stamped with no dispatch id, or the stop is
            refused; nothing is booked.

    """
    if called_by_subagent and stamped_dispatch_id in {None, ""}:
        msg = (
            "This call is a subagent's and is stamped with no dispatch id. A stop is booked "
            "by the coordinator's unstamped call or by a dispatched performer naming its "
            "dispatch (RP-12 rulings 1 and 207). Report the stop in the handback; the "
            "coordinator books it."
        )
        raise PolicyBreachError(msg)
    root, catalog, ledger = _context()
    request = _resolved(catalog, request)
    work_package = str(request["work_package"])
    refutations, reason = _read_refutations(
        root, _stop_holder(ledger, request, work_package), str(request["reason"])
    )
    try:
        block = BlockRequest.model_validate({**request, "reason": reason})
        event = record_work_package_block(
            catalog,
            ledger,
            block,
            refutations=refutations,
            stamped_id=stamped_dispatch_id,
            prepare=lambda _reading: _context()[1],
        )
    except ValueError as exc:
        raise PolicyBreachError(str(exc)) from exc
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit(event)
        return
    order = event.order
    fmt.emit(
        f"Blocked {f'order {order} of ' if order not in {None, ''} else ''}{work_package} "
        f"on the {event.resolver}: {event.next_operator_action}"
    )
    fmt.emit(f"  trigger: {event.trigger}, holding the {event.reach}")
    # The ledger's own stamp is the booking (RP-12 ruling 235); the event carries it (GHI #1420).
    hold = standing_stop(ledger, work_package, order)
    if hold is not None:
        fmt.emit(f"  stop booked at: {hold.booked_at}")
    cycles = ", ".join(f"{subject}: {n}" for subject, n in event.fix_cycles.items())
    fmt.emit(f"  fix cycles (bound {event.bound}): {cycles or 'none'}")
    refuted = ", ".join(f"{subject}: {n}" for subject, n in event.refutations.items())
    fmt.emit(f"  refutations: {refuted or 'none'}")
    fmt.emit(f"  at the bound: {', '.join(event.at_bound) or 'none'}")
    fmt.emit(f"  held: {', '.join(event.held) or 'none'}")
    fmt.emit(f"  exits used: {', '.join(event.exits_used) or 'none'}")
    fmt.emit(f"  reopened: {', '.join(event.reopened) or 'none'}")


def _coordinator_mark(root: Path, ledger: Ledger, fields: dict[str, object]) -> str | None:
    """Read the coordinator's mark, the open MX session, when the stop's resolver is it.

    The marker is read only for a stop standing on the run whose resolver, its trigger's
    or the operator once escalated, is the coordinator (RP-12 rulings 214 and 216), so an
    operator's answer and an unblock on a run with no stop never wait on a marker the
    hangar's state leaves unreadable: the writer's own refusals answer them.

    Returns:
        The open session's id, or None when no marker is present or the answer is not
        the coordinator's.

    """
    order = str(fields.get("order") or "") or None
    hold = standing_stop(ledger, str(fields["work_package"]), order)
    # The buy-back's clears record the open MX session too (RP-12 rulings 9 and 251).
    if fields.get("lift") or hold is None or hold.resolver not in {"coordinator", "inspector"}:
        return None
    return _mx_mark(root, ledger, act="to carry the coordinator's answer", again="answer the stop")


def _mx_mark(root: Path, ledger: Ledger, *, act: str, again: str) -> str | None:
    """Read the coordinator's mark, the open MX session's id, from the marker (214, 226).

    One reader for the coordinator's unblock answers and its pen-and-ink change.

    Returns:
        The open session's id, or None when no marker is present.

    """
    return open_session_id(
        root,
        ledger.path,
        why=(
            f"{act}. Its mark is the open MX session's id, read from the marker (RP-12 "
            "rulings 214 and 226)"
        ),
        again=f"{again} again",
    )


def wp_unblock_cmd(*, fields: dict[str, object], called_by_subagent: bool, as_json: bool) -> None:
    """Book a stop's resolution: one answer fitted to its trigger, its mark and its evidence.

    The coordinator's answer is marked with the open MX session read from the marker,
    the operator's with their words (RP-12 rulings 13 and 214); a pen-and-ink change's
    commit is resolved by git (ruling 217). At the bound the operator's ruling names an
    exit. ``--lift`` books the operator's lift of any stop, without a resolution (rulings
    222 and 223).

    Raises:
        PolicyBreachError: The unblock is refused; nothing is booked.

    """
    root, catalog, ledger = _context()
    fields = _resolved(catalog, fields)
    work_package = str(fields["work_package"])
    try:
        request = UnblockRequest.model_validate(fields)
        event = record_work_package_unblock(
            catalog,
            ledger,
            request,
            stamped=called_by_subagent,
            mx_session_id=None if called_by_subagent else _coordinator_mark(root, ledger, fields),
            commits=GitCommitReader(root),
            prepare=lambda _reading: _context()[1],
        )
    except (ValueError, CommitsUnreadableError) as exc:
        raise PolicyBreachError(str(exc)) from exc
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    order = event.order
    blocked = is_held(ledger, work_package, order or None)
    if as_json:
        fmt.emit({"event": event.model_dump(mode="json"), "blocked": blocked})
        return
    named = f" by exit {event.exit_taken}" if event.exit_taken not in {None, ""} else ""
    order_of = f"order {order} of " if order not in {None, ""} else ""
    if event.lift:
        still = " It is still held by another stop's reach." if blocked else ""
        fmt.emit(f"Lifted the stop on {order_of}{work_package}, without a resolution.{still}")
        return
    standing = standing_stop(ledger, work_package, order or None)
    if standing is not None:
        fmt.emit(
            f"Answered {order_of}{work_package}: {event.answer}; the {standing.trigger} stop "
            f"still stands, its next answer {', '.join(standing.next_answers())}."
        )
        return
    still = " It is still held by another stop's reach." if blocked else ""
    fmt.emit(f"Unblocked {order_of}{work_package}: {event.answer}{named}.{still}")
