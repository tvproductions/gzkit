"""``gz mx rts`` commands over the return to service packages (the minting's act 4).

The verbs the operator ruled on 2026-12-10 (contract § Rulings of 2026-12-10, act 4
decision 3, *"A"*): `new` writes the next `RTS-nnnn-<slug>` with its why, its
specification and the packages it carries; `carry` adds packages, add-only; and `bind`
books `mx_session_bound`, once, for the open session whose opening cites no RTS
(decision 4). Records are written through `gzkit.mx.rts_store`, and the ledger is read
through `gzkit.mx.rts`. A refusal of the rulings exits 3 and writes nothing, naming the
call to re-run; an unknown RTS, or no open session to bind, exits 1.
"""

import re
from typing import NoReturn

from pydantic import ValidationError as PydanticValidationError

from gzkit.attestor import OperatorActRefusal, operator_mark
from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.common import ensure_initialized, get_project_root
from gzkit.core.domain.identifiers import SLUG_BODY, RtsRecordId
from gzkit.core.exceptions import PolicyBreachError, ResourceNotFoundError, ValidationError
from gzkit.ledger import Ledger
from gzkit.models.catalog import Catalog, ReturnToServicePackage, load_catalog
from gzkit.mx.rts import (
    BindingRefusedError,
    NoOpenSessionError,
    booked_rts_ids,
    closed_rts_ids,
    record_binding,
)
from gzkit.mx.rts_store import RtsStoreError, carry_refusals, next_rts_id, stage_rts, write_rts

_SLUG = re.compile(f"^{SLUG_BODY}$")
_RULINGS = "The rulings are the contract's § Rulings of 2026-12-10, act 4."


def _refuse(failed: str, rerun: str) -> NoReturn:
    msg = f"{failed} Nothing was written; correct the call and re-run `uv run {rerun}`."
    raise PolicyBreachError(msg)


def _context() -> tuple[Catalog, Ledger]:
    config = ensure_initialized()
    root = get_project_root()
    return load_catalog(root), Ledger(root / config.paths.ledger)


def _held(catalog: Catalog, name: str) -> ReturnToServicePackage:
    """Find the RTS a name keys: its id or its short form, `RTS-0001`.

    Returns:
        The record the name keys.

    Raises:
        ResourceNotFoundError: No record answers to the name.

    """
    parsed = RtsRecordId.parse(name)
    number = parsed.number if isinstance(parsed, RtsRecordId) else RtsRecordId.parse_short(name)
    held = next(
        (
            rts
            for rts in catalog.return_to_service
            if isinstance(number, int)
            and isinstance(own := RtsRecordId.parse(rts.id), RtsRecordId)
            and own.number == number
        ),
        None,
    )
    if held is None:
        msg = (
            f"Return to service package {name!r} is not in "
            "data/catalog/return_to_service.json. Write one with `uv run gz mx rts new --slug "
            "<slug> --why <text> (--contract <path> | --check C|D)`."
        )
        raise ResourceNotFoundError(msg)
    return held


def _stage(catalog: Catalog, record: ReturnToServicePackage, ledger: Ledger, rerun: str) -> Catalog:
    """Stage a record against the store's rules and the ledger's closures, or refuse it.

    Returns:
        The catalog as it would read once written.

    """
    root = get_project_root()
    if refusals := carry_refusals(catalog, record.id, record.packages, closed_rts_ids(ledger)):
        _refuse(" ".join(refusals), rerun)
    try:
        return stage_rts(catalog, record, root)
    except RtsStoreError as exc:
        _refuse(" ".join(exc.breaches), rerun)


def mx_rts_new_cmd(
    *,
    slug: str,
    why: str,
    contract: str | None,
    check: str | None,
    packages: list[str],
    as_json: bool,
) -> None:
    """Write a new return to service package with the next `RTS-nnnn-<slug>` (W32).

    Exactly one of ``contract`` and ``check`` is the specification (decision 2), which
    the parser holds; ``packages`` are carried from the start. A refused slug, field or
    carry, or a rule `gz validate --catalog` reads, exits 3 and writes nothing.
    """
    rerun = "gz mx rts new --slug <slug> --why <text> (--contract <path> | --check C|D)"
    catalog, ledger = _context()
    if not _SLUG.match(slug):
        _refuse(
            f"--slug {slug!r} is not lowercase words joined by hyphens; it is the last part "
            "of the id, RTS-nnnn-<slug> (requirements model § 13.2).",
            rerun,
        )
    specification = {"contract": contract} if contract is not None else {"check": check}
    try:
        record = ReturnToServicePackage.model_validate(
            {
                "id": next_rts_id(catalog, slug, booked_rts_ids(ledger)),
                "why": why.strip(),
                "specification": specification,
                "packages": packages,
            }
        )
    except PydanticValidationError as exc:
        fields = "; ".join(f"{e['loc'][0]}: {e['msg']}" for e in exc.errors())
        _refuse(f"{fields}. {_RULINGS}", rerun)
    write_rts(get_project_root(), _stage(catalog, record, ledger, rerun))
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(record if as_json else f"Wrote {record.id}, carrying {len(record.packages)}.")


def mx_rts_carry_cmd(*, rts: str, packages: list[str], as_json: bool) -> None:
    """Add packages to a return to service package's carried set, add-only (decision 3).

    An unknown RTS exits 1. A package the store does not hold, one already carried, one
    another RTS not closed carries, or a closed RTS exits 3 and writes nothing.
    """
    rerun = "gz mx rts carry <RTS-id> <package-id> ..."
    catalog, ledger = _context()
    held = _held(catalog, rts)
    record = held.model_copy(update={"packages": (*held.packages, *packages)})
    write_rts(get_project_root(), _stage(catalog, record, ledger, rerun))
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(record if as_json else f"{record.id} carries {', '.join(record.packages)}.")


def _refuse_mark(attestor: str, operator_text: str, *, called_by_subagent: bool) -> None:
    """Refuse a binding that is not the operator's act (RP-12 rulings 17, 32 and 225).

    Raises:
        PolicyBreachError: The call is stamped as a subagent's.
        ValidationError: The attestor or the words are blank.

    """
    mark = operator_mark(
        "Binding a session to its return to service package, `gz mx rts bind`,",
        attestor,
        operator_text,
        stamped=called_by_subagent,
        recovery=(
            "Run it again through the gz-mx skill: `uv run gz mx rts bind <RTS-id> "
            "--attestor g0 --operator-text <the operator's words>`."
        ),
    )
    if isinstance(mark, OperatorActRefusal):
        if mark.stamped:
            raise PolicyBreachError(mark.message)
        raise ValidationError(mark.message)


def mx_rts_bind_cmd(
    *,
    rts: str,
    attestor: str,
    operator_text: str,
    called_by_subagent: bool = False,
    as_json: bool,
) -> None:
    """Bind the open session to its return to service package, once (decision 4).

    For the session open since before `gz mx enter` required an RTS. A subagent's call
    exits 3; blank words, an unknown RTS or no open session exit 1; an opening that cites
    an RTS, a session already bound, an RTS that backs another opening or a closed RTS
    exits 3. Nothing is booked on a refusal.

    Raises:
        ResourceNotFoundError: No MX session is open to bind.

    """
    _refuse_mark(attestor, operator_text, called_by_subagent=called_by_subagent)
    rerun = "gz mx rts bind <RTS-id> --attestor g0 --operator-text <words>"
    catalog, ledger = _context()
    held = _held(catalog, rts)
    try:
        row = record_binding(
            get_project_root(), ledger, held.id, attestor.strip(), operator_text.strip()
        )
    except NoOpenSessionError as exc:
        raise ResourceNotFoundError(str(exc)) from exc
    except BindingRefusedError as exc:
        _refuse(str(exc), rerun)
    session_id = str(row.extra["session_id"])
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(
        {"session_id": session_id, "rts": held.id, "ts": row.ts}
        if as_json
        else f"Bound session {session_id} to {held.id}."
    )
