"""An outcome's lifecycle: ``gz catalog transition``, ``reopen``, ``withdraw`` and ``approve``.

The lifecycle is requirements model § 13.6 correction 4's, under the operator's
"Return-to-origin (Rec.)" grammar of 2026-10-22. This verb books `designing` and the side
states `blocked` and `deferred`, and the return from a side state to its origin; every other
state has its own writer: `queued` the admission, `specified` the approval, `verified` the work
path (operator, 2026-12-20: "Defer verified to Path 3"), `validated` never, being
derived, `released` the release path, `withdrawn` the withdrawal below. The operator's words are
booked as the move's evidence. It writes no store file; the read, the check and the booking
share the ledger's lock.

``gz catalog reopen`` returns an outcome with a bound requirement to `designing`, from
any state but `withdrawn`, on the operator's words (REQ-0026). It names the requirements
to change and why, and unlocks those and the outcome's own locked fields until a later
binding. It writes no store file: `gz catalog edit` makes each change.

``gz catalog withdraw`` moves an outcome never released to the terminal `withdrawn`, on the
operator's words, once no open package names it, and sets it `retired` (REQ-0027). It books first;
`--resume` writes `retired` after a failed store write, booking nothing, and refuses a record that
stands in any other form (REQ-0023).

``gz catalog approve`` books the operator's approval of an outcome's specification
(requirements model § 13.6 correction 2; the event's shape ruled 2026-12-17, operator "A";
working name, operator 2026-12-20): the specification's path, the commit of the approved
document, the outcome's REQ set at revisions (at least one), the attestor and the words. A first
approval also books the move from `designing` into `specified`, citing it; a renewal books the
approval alone. The approval is booked before the outcome's `specification` field is written,
so a failed write never loses the operator's words; `--resume` writes the field from the newest
approval, booking nothing and asking for no words (approved as drafted, operator 2026-12-20).
"""

import re
import subprocess
from typing import TYPE_CHECKING, Any, NoReturn

from gzkit.catalog_ledger import (
    Approval,
    CatalogLedgerError,
    Reopening,
    Withdrawal,
    approved_req_set,
    book_approval,
    book_reopening,
    book_resume,
    book_withdrawal,
    booked_forms,
    form_gaps,
    intakes,
    newest_approval,
    record_outcome_transition,
)
from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.catalog import read_catalog
from gzkit.commands.catalog_intake import (
    altered_records,
    broken_files,
    check_staged,
    held_twice,
    refuse_unfinished,
    resolve_booked,
)
from gzkit.commands.common import ensure_initialized, get_project_root
from gzkit.core.exceptions import PolicyBreachError, ResourceNotFoundError, ValidationError
from gzkit.executables import resolve_argv
from gzkit.ledger import Ledger
from gzkit.models.catalog import OUTCOME_SPECIFICATION_PATTERN
from gzkit.models.catalog_store import StoreWriteError, set_record_fields, stored_entries
from gzkit.work_package_ledger import open_work_naming

if TYPE_CHECKING:
    from pathlib import Path

    from gzkit.models.catalog import Catalog, Outcome


def catalog_transition_cmd(
    *, outcome: str, to_state: str, operator_text: str, as_json: bool
) -> None:
    """Book one lifecycle move for an admitted outcome, on the operator's words.

    Raises:
        ResourceNotFoundError: The store holds no such outcome; nothing is booked.
        PolicyBreachError: The outcome was never admitted, the grammar refuses the move, or the
            words are empty; nothing is booked.

    """
    config = ensure_initialized()
    root = get_project_root()
    catalog = read_catalog(root)
    held = catalog.outcome_named(outcome)
    if held is None:
        msg = (
            f"{outcome!r} is no outcome data/catalog/outcomes.json holds. Name an admitted "
            "outcome by its OUT- id or short form, then re-run `uv run gz catalog transition`."
        )
        raise ResourceNotFoundError(msg)
    ledger = Ledger(root / config.paths.ledger)
    if held.id not in intakes(ledger):
        msg = (
            f"{held.id} has no intake on the ledger: it was never admitted. An outcome moves "
            "once `uv run gz catalog admit` has admitted it. Nothing was booked."
        )
        raise PolicyBreachError(msg)
    if not operator_text.strip():
        msg = (
            "--operator-text is empty. A move is booked on the operator's words, recorded as its "
            "evidence. Re-run with their words, verbatim."
        )
        raise PolicyBreachError(msg)
    try:
        event = record_outcome_transition(
            catalog,
            ledger,
            held.id,
            to_state,
            evidence=f"operator: {operator_text}",
        )
    except CatalogLedgerError as exc:
        msg = (
            f"{exc} The lifecycle is requirements model § 13.6 correction 4's. Nothing was "
            "booked; re-run `uv run gz catalog transition <OUT-id> --to <state> --operator-text "
            '"<words>"` with a move the grammar allows.'
        )
        raise PolicyBreachError(msg) from exc
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(event if as_json else f"Moved {held.id} from {event.from_state} to {event.to_state}.")


def _named_reqs(catalog: Catalog, names: list[str]) -> tuple[str, ...]:
    """Resolve each requirement named, by its id or its short form, once each and in order."""
    held = [req.id for req in catalog.reqs]
    named = {name: resolve_booked(held, name) for name in names}
    if unheld := [name for name, req in named.items() if req is None]:
        msg = (
            f"{', '.join(map(repr, unheld))} is no requirement data/catalog/reqs.json holds. "
            "Nothing was booked; name each by its REQ- id or short form, then re-run `uv run "
            "gz catalog reopen`."
        )
        raise ResourceNotFoundError(msg)
    return tuple(dict.fromkeys(req for req in named.values() if req is not None))


def catalog_reopen_cmd(
    *,
    outcome: str,
    reqs: list[str],
    reason: str,
    attestor: str,
    operator_text: str,
    as_json: bool,
) -> None:
    """Return an outcome to `designing` and unlock the bound requirements named (REQ-0026).

    Raises:
        PolicyBreachError: The outcome is withdrawn or never admitted, a requirement named is
            another outcome's or is not bound, or a fact is empty; nothing is booked.

    """
    config = ensure_initialized()
    root = get_project_root()

    def prepare(_reading: Ledger) -> Reopening:
        catalog = read_catalog(root)
        held = _held_outcome(catalog, outcome)
        return Reopening(held.id, _named_reqs(catalog, reqs), reason, attestor, operator_text)

    try:
        event = book_reopening(Ledger(root / config.paths.ledger), prepare)
    except CatalogLedgerError as exc:
        msg = (
            f"{exc} REQ-0026 rules the reopening. Nothing was booked; `uv run gz catalog reopen "
            '<OUT-id> --req <REQ-id> --reason "<why>" --attestor <human> --operator-text '
            '"<words>"` takes a requirement of that outcome which something binds.'
        )
        raise PolicyBreachError(msg) from exc
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    named = ", ".join(event.reopened or ())
    fmt.emit(
        event
        if as_json
        else f"Reopened {event.outcome} from {event.from_state} to designing, naming {named}."
    )


_WITHDRAW_RECOVER = (
    "Nothing was booked; correct what is named and re-run `uv run gz catalog withdraw <OUT-id> "
    '--attestor <human> --operator-text "<words>"`.'
)


def catalog_withdraw_cmd(
    *,
    outcome: str,
    resume: bool,
    attestor: str | None,
    operator_text: str | None,
    as_json: bool,
) -> None:
    """Withdraw an outcome never released, for good, or finish one with resume (REQ-0027).

    Raises:
        ValidationError: A resume carries another flag, or a withdrawal lacks one.

    """
    if resume:
        if attestor is not None or operator_text is not None:
            msg = "--resume takes no other flag; re-run `uv run gz catalog withdraw <id> --resume`."
            raise ValidationError(msg)
        _resume_withdrawal(outcome, as_json=as_json)
        return
    flags = (("--attestor", attestor), ("--operator-text", operator_text))
    if missing := [flag for flag, value in flags if value is None]:
        msg = f"A withdrawal needs {', '.join(missing)}. {_WITHDRAW_RECOVER}"
        raise ValidationError(msg)
    _withdraw(outcome, str(attestor), str(operator_text), as_json=as_json)


def _refuse_unretired(outcome: str, exc: Exception) -> NoReturn:
    """Say that a booked withdrawal's store write failed, and what finishes it (REQ-0023)."""
    msg = (
        f"The withdrawal is booked on the ledger, and the store write failed ({exc}). Finish it "
        f"with `uv run gz catalog withdraw {outcome} --resume`."
    )
    raise PolicyBreachError(msg) from exc


#: The one field a withdrawal sets.
_RETIRED = {"retired": True}


def _withdraw(outcome: str, attestor: str, operator_text: str, *, as_json: bool) -> None:
    config = ensure_initialized()
    root = get_project_root()
    ledger = Ledger(root / config.paths.ledger)
    read: list[dict[str, Any]] = []

    def prepare(reading: Ledger) -> Withdrawal:
        catalog = read_catalog(root)
        refuse_unfinished(catalog, reading)
        held = _held_outcome(catalog, outcome)
        outcomes = tuple(
            o.model_copy(update={"retired": True}) if o.id == held.id else o
            for o in catalog.outcomes
        )
        staged = catalog.model_copy(update={"outcomes": outcomes})
        check_staged(root, catalog, staged, _WITHDRAW_RECOVER)
        open_work = open_work_naming(catalog, reading, held.id)
        read.append(catalog.held_entry("outcomes", held.id))
        return Withdrawal(held.id, attestor, operator_text, open_work)

    def write(name: str) -> None:
        try:
            set_record_fields(root, "outcomes", name, _RETIRED, read=read[0], ledger=ledger)
        except (OSError, StoreWriteError) as exc:
            _refuse_unretired(name, exc)

    try:
        event = book_withdrawal(ledger, prepare, then=write)
    except CatalogLedgerError as exc:
        msg = f"{exc} REQ-0027 rules the withdrawal. {_WITHDRAW_RECOVER}"
        raise PolicyBreachError(msg) from exc
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(
        event
        if as_json
        else f"Withdrew {event.outcome} from {event.from_state}; it is retired, and it and its "
        "requirements are locked for good."
    )


def _withdrawn_name(root: Path, reading: Ledger, outcome: str) -> str:
    """Find the booked withdrawal a resume names, or refuse: none is booked."""
    forms = booked_forms(reading)
    name = resolve_booked(forms, outcome)
    if name is None or forms[name].record.get("retired") is not True:
        held = _held_outcome(read_catalog(root), outcome)
        msg = f"{held.id} has no withdrawal on the ledger; only a booked withdrawal is resumed."
        raise PolicyBreachError(msg)
    return name


def _withdrawal_to_write(root: Path, reading: Ledger, name: str) -> dict[str, Any] | None:
    """Read whether a booked withdrawal's `retired` is still to write, or refuse to finish it.

    Returns:
        The outcome as the store holds it when `retired` is all it lacks; None when it holds
        the booked form.

    Raises:
        PolicyBreachError: The store lacks the outcome, holds it twice or in any other form, or
            is broken; nothing is written.

    """
    stored = stored_entries(root)
    entries = [entry for entry in stored if entry["id"] == name]
    if not entries:
        msg = (
            f"The store lacks {name} altogether. Nothing was written; `uv run gz catalog "
            f"admit --resume {name}` restores it as last booked, the withdrawal included."
        )
        raise PolicyBreachError(msg)
    gap = next(iter(form_gaps(entries, reading)), None)
    resumable = gap is None or gap.withdrawal_unwritten
    stops = held_twice(stored, {name}) if resumable else altered_records(root, reading, {name})
    if not stops:
        read_catalog(root)
        stops = broken_files(root)
    if stops:
        msg = f"The withdrawal of {name} is not finished: {stops} Nothing was written."
        raise PolicyBreachError(msg)
    return entries[0] if gap is not None else None


def _resume_withdrawal(outcome: str, *, as_json: bool) -> None:
    """Write a booked withdrawal's `retired` over the form it was booked on, and book its finish."""
    config = ensure_initialized()
    root = get_project_root()
    named: list[str] = []
    written: list[str] = []

    def resume(reading: Ledger) -> tuple[list[str], list[str]]:
        name = _withdrawn_name(root, reading, outcome)
        named.append(name)
        if (held := _withdrawal_to_write(root, reading, name)) is not None:
            try:
                set_record_fields(root, "outcomes", name, _RETIRED, read=held, ledger=reading)
            except (OSError, StoreWriteError) as exc:
                _refuse_unretired(name, exc)
            written.append("retired")
        return named if written else [], named

    finished = book_resume(Ledger(root / config.paths.ledger), resume, root)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit({"outcome": named[0], "written": written, "finished": finished})
        return
    fmt.emit(
        f"Wrote {named[0]} as retired; its finish is booked."
        if written
        else f"{named[0]} was written as booked already; its finish is booked now."
        if finished
        else f"{named[0]}'s withdrawal is finished; nothing to write."
    )


_APPROVE_RECOVER = (
    "Nothing was booked; correct the call and re-run `uv run gz catalog approve <OUT-id> "
    '--specification docs/design/outcomes/<file>.md --attestor <you> --operator-text "<words>"`.'
)


def read_git(root: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    """Run one read-only git command in the project.

    Returns:
        The finished process, whatever its exit code.

    Raises:
        PolicyBreachError: git could not run.

    """
    try:
        return subprocess.run(  # noqa: S603 -- a read-only git argv this module builds
            resolve_argv(["git", *args]),
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as exc:
        msg = f"git could not run ({exc}); the call reads committed history. Re-run once it does."
        raise PolicyBreachError(msg) from exc


def approved_commit(root: Path, specification: str) -> str:
    """Return the commit the specification stands at: committed, and unchanged since.

    Returns:
        The full id of the last commit that touched the document.

    Raises:
        PolicyBreachError: The path is not under docs/design/outcomes/, is not committed, or
            differs from its last commit; nothing is booked.

    """
    if not re.fullmatch(OUTCOME_SPECIFICATION_PATTERN, specification):
        msg = f"--specification {specification!r} is not docs/design/outcomes/<file>.md. "
        raise PolicyBreachError(msg + _APPROVE_RECOVER)
    tracked = read_git(root, ["ls-files", "--error-unmatch", "--", specification])
    changed = read_git(root, ["status", "--porcelain", "--", specification]).stdout.strip()
    if tracked.returncode != 0 or changed:
        msg = (
            f"{specification} is not committed as it stands. The operator approves a committed "
            "document, and the ledger records its commit (requirements model § 13.6 correction "
            "2): commit the specification, then re-run."
        )
        raise PolicyBreachError(msg)
    return read_git(root, ["log", "-1", "--format=%H", "--", specification]).stdout.strip()


def _held_outcome(catalog: Catalog, outcome: str) -> Outcome:
    held = catalog.outcome_named(outcome)
    if held is None:
        msg = (
            f"{outcome!r} is no outcome data/catalog/outcomes.json holds. Name an admitted "
            "outcome by its OUT- id or short form, then re-run."
        )
        raise ResourceNotFoundError(msg)
    return held


def catalog_approve_cmd(
    *,
    outcome: str,
    resume: bool,
    specification: str | None,
    attestor: str | None,
    operator_text: str | None,
    as_json: bool,
) -> None:
    """Book the operator's approval of an outcome's specification, or finish one with resume.

    Raises:
        ValidationError: A resume carries approval flags, or an approval lacks one.

    """
    if resume:
        if any(value is not None for value in (specification, attestor, operator_text)):
            msg = "--resume takes no other flag; re-run `uv run gz catalog approve <id> --resume`."
            raise ValidationError(msg)
        _resume_approval(outcome, as_json=as_json)
        return
    flags = (("--specification", specification), ("--attestor", attestor))
    flags += (("--operator-text", operator_text),)
    if missing := [flag for flag, value in flags if value is None]:
        msg = f"An approval needs {', '.join(missing)}. {_APPROVE_RECOVER}"
        raise ValidationError(msg)
    _approve(outcome, str(specification), str(attestor), str(operator_text), as_json=as_json)


def _set_specification(root: Path, catalog: Catalog, name: str, path: str, ledger: Ledger) -> bool:
    """Write an approved specification over the one the command read."""
    read, fields = catalog.held_entry("outcomes", name), {"specification": path}
    return set_record_fields(root, "outcomes", name, fields, read=read, ledger=ledger)


def _approve(
    outcome: str, specification: str, attestor: str, operator_text: str, *, as_json: bool
) -> None:
    config = ensure_initialized()
    root = get_project_root()
    ledger = Ledger(root / config.paths.ledger)
    commit = approved_commit(root, specification)

    def prepare(reading: Ledger) -> Approval:
        catalog = read_catalog(root)
        refuse_unfinished(catalog, reading)
        held = _held_outcome(catalog, outcome)
        staged = catalog.model_copy(
            update={
                "outcomes": tuple(
                    o.model_copy(update={"specification": specification}) if o.id == held.id else o
                    for o in catalog.outcomes
                )
            }
        )
        check_staged(root, catalog, staged, _APPROVE_RECOVER)
        return Approval(catalog, held.id, specification, commit, attestor, operator_text)

    approved: list[Approval] = []

    def write(asked: Approval) -> None:
        approved.append(asked)
        _set_specification(root, asked.catalog, asked.outcome, asked.specification, ledger)

    try:
        booked = book_approval(ledger, prepare, then=write)
    except CatalogLedgerError as exc:
        msg = f"{exc} {_APPROVE_RECOVER}"
        raise PolicyBreachError(msg) from exc
    except (OSError, StoreWriteError) as exc:
        name = approved[0].outcome if approved else outcome
        msg = (
            f"The approval is booked on the ledger, and the specification field was not written "
            f"({exc}). Write it with `uv run gz catalog approve {name} --resume`."
        )
        raise PolicyBreachError(msg) from exc
    asked = approved[0]
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit([event.model_dump() for event in booked])
        return
    moved = " and moved it into specified" if len(booked) > 1 else ", a renewal"
    reqs = approved_req_set(asked.catalog, asked.outcome)
    fmt.emit(
        f"Approved {asked.outcome}'s specification at {commit[:12]} with {len(reqs)} REQ(s){moved}."
    )


def _resume_approval(outcome: str, *, as_json: bool) -> None:
    """Write the outcome's specification field from its newest approval, and book its finish."""
    config = ensure_initialized()
    root = get_project_root()
    ledger = Ledger(root / config.paths.ledger)
    written: list[str] = []
    named: list[str] = []

    def resume(reading: Ledger) -> tuple[list[str], list[str]]:
        catalog = read_catalog(root)
        held = _held_outcome(catalog, outcome)
        named.append(held.id)
        approval = newest_approval(reading, held.id, stream="evidence")
        if approval is None:
            msg = f"{held.id} has no approval on the ledger; only a booked approval is resumed."
            raise PolicyBreachError(msg)
        path = str(approval["specification"])
        if _set_specification(root, catalog, held.id, path, reading):
            written.append(path)
        return named if written else [], named

    finished = book_resume(ledger, resume, root)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit({"outcome": named[0], "written": written, "finished": finished})
        return
    fmt.emit(
        f"Wrote {named[0]}'s specification field, {written[0]}, from its approval; its "
        "finish is booked."
        if written
        else f"{named[0]} was written as booked already; its finish is booked now."
        if finished
        else f"{named[0]}'s specification field already holds its approval's path."
    )
