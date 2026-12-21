"""``gz catalog admit``, RP-11's entry verb (ruling 1; Path 1, 2026-12-20).

Intake is one act, on the operator's word: *"it is just admitting/registering a new
requirement into the requirements catalog, nothing more"* (RP-11 § Scope). The verb admits one
outcome under a capability the catalog holds, with its source, modules and REQs, possibly none
(operator, 2026-12-20: an outcome may enter `queued` with no REQs, approval requiring at least
one). It mints the outcome's `OUT-` id and code and each REQ's id, holds the catalog as it
would stand to every check `gz validate --catalog` runs, and refuses what the check would.

The ledger is written first (operator, 2026-12-20: recovery preserves "the originally
authorized outcome and REQ set"): the intake carries the outcome record and the REQ ids, each
REQ's `catalog_req_admitted` carries its record, and only then are `outcomes.json` and
`reqs.json` written, record by record, inside the same lock. A store write that fails leaves the
admission on the ledger; `--resume` restores exactly what was admitted, never minting and never
booking, and stops and reports when it cannot establish what that was.

A missing store exits 1; a refusal, a store that already breaks the catalog's rules, an
unfinished write, or a recovery that cannot restore as authorized exits 3; each writes nothing
it was not asked to.
"""

import json
import re
from typing import TYPE_CHECKING, Literal, NoReturn

from pydantic import BaseModel, ConfigDict, Field
from pydantic import ValidationError as PydanticValidationError

from gzkit.catalog_ledger import (
    Admission,
    CatalogLedgerError,
    admission_gaps,
    admitted_reqs,
    book_admission,
    booked_outcome_ids,
    intakes,
)
from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.catalog import read_catalog
from gzkit.commands.common import ensure_initialized, get_project_root
from gzkit.core.domain.identifiers import OutRecordId
from gzkit.core.exceptions import PolicyBreachError, ValidationError
from gzkit.governance.trust_audits.catalog import (
    booked_req_ids,
    catalog_findings,
    unfinished_write_findings,
)
from gzkit.ledger import Ledger
from gzkit.models.catalog import Catalog, CatalogReq, Criterion, Outcome
from gzkit.models.catalog_store import RecordConflictError, write_records
from gzkit.req_store import next_req_id

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence
    from pathlib import Path

_RECOVER = (
    "Nothing was booked or written; correct the call and re-run `uv run gz catalog admit "
    '--capability <CAP> --slug <slug> --statement "<text>" --owner <owner> --source '
    "<door>:<record> --module <path> [--reqs <file.json>]`."
)


class ReqDraft(BaseModel):
    """One catalog REQ as the operator drafts it for admission; the verb mints its id."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    slug: str = Field(..., min_length=1, description="The id's last part, frozen at minting.")
    statement: str = Field(..., min_length=1, description="Effect and rationale.")
    criteria: tuple[Criterion, ...] = Field(..., min_length=1, description="Acceptance criteria.")
    kind: Literal["BEHAVIOR", "SUPPORT", "STRUCTURAL-FENCE"] = Field(..., description="Its kind.")
    derives_from: tuple[str, ...] = Field((), description="PRD FR ids or section 7 attributes.")
    applies_to: tuple[str, ...] = Field((), description="Targets, for a Q-family NFR only.")
    significant: bool = Field(..., description="Architecturally significant (2026-12-20).")
    decided_by: str | None = Field(None, description="The deciding ADR, on a significant REQ.")
    supersedes: str | None = Field(None, description="The REQ this one supersedes.")


def _refuse(failed: str, why: str, recover: str = _RECOVER) -> NoReturn:
    msg = f"{failed} {why} {recover}"
    raise PolicyBreachError(msg)


def refuse_unfinished(catalog: Catalog, ledger: Ledger) -> None:
    """Refuse new work while the catalog holds a write the ledger booked and the store lacks.

    Every writer of `outcomes.json` and `reqs.json` calls it first, so a half-write is never
    built on and a re-run of the first call cannot mint a duplicate (RP-11 Path 1).

    Raises:
        PolicyBreachError: An admission or approval is unfinished; nothing is written.

    """
    if findings := unfinished_write_findings(catalog, ledger):
        msg = " ".join(finding.message for finding in findings) + " Then re-run the call."
        raise PolicyBreachError(msg)


def read_req_drafts(path: Path) -> tuple[ReqDraft, ...]:
    """Read a REQ draft file: a JSON list of REQs, each without its id.

    Returns:
        The drafts, in the file's order.

    """
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        _refuse(f"--reqs {path} cannot be read as JSON ({exc}).", "It is a list of REQ drafts.")
    if not isinstance(payload, list):
        _refuse(f"--reqs {path} is not a JSON list.", "It is a list of REQ drafts.")
    try:
        return tuple(ReqDraft.model_validate(entry) for entry in payload)
    except PydanticValidationError as exc:
        detail = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors())
        _refuse(f"--reqs {path}: {detail}.", "A catalog REQ is ruled in requirements model § 12.")


def _number(identifier: str) -> int:
    parsed = OutRecordId.parse(identifier)
    return parsed.number if isinstance(parsed, OutRecordId) else 0


def _next_outcome(catalog: Catalog, ledger: Ledger, capability: str, slug: str) -> tuple[str, str]:
    """Mint the outcome's `OUT-` id and its code under its capability (§ 13.2; RP-11 ruling 3).

    Every outcome the store or the ledger names counts, a retired one included, so neither a
    number nor a code is reused.

    Returns:
        The record id and the code.

    """
    booked = intakes(ledger)
    named = {o.id for o in catalog.outcomes} | booked_outcome_ids(ledger)
    number = max((_number(identifier) for identifier in named), default=0) + 1
    record = OutRecordId.create(number=number, slug=slug)
    if not isinstance(record, OutRecordId):
        _refuse(f"--slug {slug!r}: {record.message}", "It is the last part of OUT-nnnn-<slug>.")
    codes = [o.code for o in catalog.outcomes if o.capability == capability]
    codes += [
        str(i["record"]["code"]) for i in booked.values() if i["record"]["capability"] == capability
    ]
    taken = [int(code.rpartition(".")[2]) for code in codes if code.rpartition(".")[2].isdigit()]
    return record.text, f"{capability}.{max(taken, default=0) + 1}"


def _build_reqs(
    catalog: Catalog, ledger: Ledger, outcome: str, drafts: Sequence[ReqDraft]
) -> tuple[CatalogReq, ...]:
    booked = booked_req_ids(ledger, stream="history") | set(admitted_reqs(ledger))
    reqs: list[CatalogReq] = []
    for draft in drafts:
        try:
            identifier = next_req_id(catalog, booked, draft.slug)
        except ValueError as exc:
            _refuse(f"--reqs slug {draft.slug!r}: {exc}", "It is the last part of REQ-nnnn-<slug>.")
        booked.add(identifier)
        fields = draft.model_dump(exclude={"slug"})
        reqs.append(
            CatalogReq.model_validate(
                {
                    **fields,
                    "id": identifier,
                    "specialization": "catalog",
                    "member_of": outcome,
                    "revision": 1,
                }
            )
        )
    return tuple(reqs)


def check_staged(root: Path, catalog: Catalog, staged: Catalog, recover: str = _RECOVER) -> None:
    """Refuse a write when the store already breaks the catalog's rules, or the write would.

    Raises:
        PolicyBreachError: The store already breaks a rule `gz validate --catalog` reads.

    """
    if held := catalog_findings(root, catalog):
        msg = (
            "data/catalog/ already breaks the catalog's rules: "
            + " ".join(f.message for f in held)
            + " Repair the store, verify it with `uv run gz validate --catalog`, then re-run."
        )
        raise PolicyBreachError(msg)
    if findings := catalog_findings(root, staged):
        _refuse(
            " ".join(f.message for f in findings),
            "The catalog's rules refuse the write (`gz validate --catalog`).",
            recover,
        )


def _write_admitted(root: Path, admission: Admission) -> None:
    write_records(root, "outcomes", [admission.outcome.model_dump(mode="json")])
    write_records(root, "reqs", [req.model_dump(mode="json") for req in admission.reqs])


_ADMISSION_FLAGS = ("--capability", "--slug", "--statement", "--owner", "--source", "--module")


def catalog_admit_cmd(
    *,
    resume: str | None,
    capability: str | None,
    slug: str | None,
    outcome: dict[str, object],
    source: str | None,
    reqs_file: Path | None,
    as_json: bool,
) -> None:
    """Admit one outcome with its REQs, or with ``resume`` finish an unfinished admission.

    ``resume`` names the `OUT-` id whose booked admission the store does not yet hold; it
    takes no other admission flag. Without it, every admission flag is required.

    Raises:
        ValidationError: The flags mix a resume and an admission, or an admission lacks one.

    """
    given = [capability, slug, outcome.get("statement"), outcome.get("owner"), source]
    given.append(outcome.get("modules") or None)
    if resume is not None:
        flags = [capability, slug, source, reqs_file, *outcome.values()]
        if any(value not in (None, [], False) for value in flags):
            msg = (
                "--resume takes no admission flag; re-run `uv run gz catalog admit --resume <id>`."
            )
            raise ValidationError(msg)
        catalog_admit_resume_cmd(outcome=resume, as_json=as_json)
        return
    if missing := [
        flag for flag, value in zip(_ADMISSION_FLAGS, given, strict=True) if value is None
    ]:
        msg = f"An admission needs {', '.join(missing)}. {_RECOVER}"
        raise ValidationError(msg)
    _admit(
        capability=str(capability),
        slug=str(slug),
        outcome=outcome,
        source=str(source),
        reqs_file=reqs_file,
        as_json=as_json,
    )


def _require_capability(catalog: Catalog, capability: str) -> None:
    held = next((c for c in catalog.capabilities if c.code == capability), None)
    if held is None:
        _refuse(
            f"--capability {capability!r} is not in data/catalog/capabilities.json.",
            "An outcome is admitted under a capability the catalog holds, written first "
            "with `uv run gz catalog capability` on the operator's word (RP-11 ruling 7).",
        )
    if held.retired:
        _refuse(f"Capability {capability} is retired.", "A retired capability takes no outcome.")


def _prepare_admission(
    root: Path,
    reading: Ledger,
    *,
    capability: str,
    slug: str,
    outcome: dict[str, object],
    source: tuple[str, str],
    drafts: Sequence[ReqDraft],
) -> Admission:
    """Read, mint and check one admission inside the ledger's lock.

    Returns:
        The admission to book: the outcome, its REQs and its warrant.

    """
    catalog = read_catalog(root)
    refuse_unfinished(catalog, reading)
    _require_capability(catalog, capability)
    door, record = source
    identifier, code = _next_outcome(catalog, reading, capability, slug)
    try:
        admitted = Outcome.model_validate(
            {
                **outcome,
                "id": identifier,
                "code": code,
                "capability": capability,
                "source": {"door": door, "record": record},
                "specification": None,
                "retired": False,
            }
        )
        reqs = _build_reqs(catalog, reading, identifier, drafts)
    except PydanticValidationError as exc:
        detail = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors())
        _refuse(f"{detail}.", "The outcome record is ruled in requirements model § 13.6.")
    staged = catalog.model_copy(
        update={"outcomes": (*catalog.outcomes, admitted), "reqs": (*catalog.reqs, *reqs)}
    )
    check_staged(root, catalog, staged)
    return Admission(admitted, reqs, f"admitted through the {door} door: {record}")


def _admit(
    *,
    capability: str,
    slug: str,
    outcome: dict[str, object],
    source: str,
    reqs_file: Path | None,
    as_json: bool,
) -> None:
    """Admit one outcome with its REQs on the operator's word (RP-11 ruling 1; Path 1).

    ``outcome`` carries the record's fields bar its id, code, capability, source and
    specification: the statement, owner, modules, `user_facing`, `governed_by`, `depends_on`
    and feature. ``source`` is `<door>:<record>`. ``reqs_file`` is a JSON list of REQ drafts.
    A refusal exits 3 and books and writes nothing.

    Raises:
        PolicyBreachError: The store write failed after the booking; `--resume` finishes it.

    """
    config = ensure_initialized()
    root = get_project_root()
    ledger = Ledger(root / config.paths.ledger)
    door, sep, record = source.partition(":")
    if not sep or not record:
        _refuse(f"--source {source!r} is not <door>:<record>.", "RP-11 ruling 2 names five doors.")
    drafts = read_req_drafts(reqs_file) if reqs_file is not None else ()

    def prepare(reading: Ledger) -> Admission:
        return _prepare_admission(
            root,
            reading,
            capability=capability,
            slug=slug,
            outcome=outcome,
            source=(door, record),
            drafts=drafts,
        )

    admitted: list[Admission] = []

    def write(admission: Admission) -> None:
        admitted.append(admission)
        _write_admitted(root, admission)

    try:
        book_admission(ledger, prepare, then=write)
    except CatalogLedgerError as exc:
        _refuse(str(exc), "RP-11 Path 1 rules the admission.")
    except (OSError, RecordConflictError) as exc:
        identifier = admitted[0].outcome.id if admitted else "<OUT-id>"
        msg = (
            f"The admission is booked on the ledger, and the store write failed ({exc}). "
            f"Finish it with `uv run gz catalog admit --resume {identifier}`, which restores "
            "exactly what was admitted or stops."
        )
        raise PolicyBreachError(msg) from exc
    done = admitted[0]
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit(
            {
                "outcome": done.outcome.model_dump(mode="json"),
                "reqs": [req.id for req in done.reqs],
            }
        )
        return
    reqs = ", ".join(req.id for req in done.reqs) or "no REQ yet"
    fmt.emit(f"Admitted {done.outcome.id} ({done.outcome.code}), queued, with {reqs}.")


def _restorable(catalog: Catalog, ledger: Ledger, outcome: str) -> tuple[list[dict], list[dict]]:
    """Return the outcome and REQ records to restore for the outcome's unfinished admission.

    Returns:
        The missing outcome record (or none) and the missing REQ records, as admitted.

    Raises:
        PolicyBreachError: The authorized set cannot be established, or a record is held
            otherwise than admitted; nothing is written.

    """
    gaps = [gap for gap in admission_gaps(catalog, ledger) if gap.outcome == outcome]
    if blocked := [gap for gap in gaps if gap.unestablished or gap.divergent]:
        findings = unfinished_write_findings(catalog, ledger)
        detail = " ".join(f.message for f in findings if outcome in f.message)
        msg = (
            f"The admission of {outcome} is incomplete and is not finalized: {detail} "
            f"({len(blocked)} gap(s)). Nothing was written."
        )
        raise PolicyBreachError(msg)
    missing = {identifier for gap in gaps for identifier in gap.missing}
    intake = intakes(ledger).get(outcome)
    outcomes = [dict(intake["record"])] if intake is not None and outcome in missing else []
    records = admitted_reqs(ledger)
    reqs = [records[r] for r in sorted(missing) if r in records]
    return outcomes, reqs


def resolve_booked(names: Iterable[str], name: str) -> str | None:
    """Return the booked id a full id or its short form `PREFIX-nnnn` names, or None.

    A bare prefix names nothing, so `--resume OUT` never picks the first admission (the Path 1
    re-review, 2026-12-21).

    Returns:
        The one booked id the name keys.

    """
    short = re.fullmatch(r"[A-Z]+-\d+", name) is not None
    return next(
        (held for held in names if held == name or (short and held.startswith(f"{name}-"))),
        None,
    )


def new_breaches(root: Path, catalog: Catalog, staged: Catalog) -> list[str]:
    """Return the breaches the staged catalog shows that the held one does not.

    A recovery stops only on what restoring would itself break, compared finding for finding
    rather than by the text of a message (the Path 1 review, 2026-12-21); the unfinished
    write's own finding leaves with the restore.

    Returns:
        The new breaches' messages.

    """
    before = {finding.message for finding in catalog_findings(root, catalog)}
    return [f.message for f in catalog_findings(root, staged) if f.message not in before]


def catalog_admit_resume_cmd(*, outcome: str, as_json: bool) -> None:
    """Finish an unfinished admission from the ledger: restore, never mint, never book.

    A recovery that cannot restore as authorized, or would leave the catalog breaking its
    rules, exits 3 and writes nothing.
    """
    config = ensure_initialized()
    root = get_project_root()
    ledger = Ledger(root / config.paths.ledger)
    restored: list[str] = []
    named: list[str] = []

    def compose(reading: Ledger) -> list[BaseModel]:
        catalog = read_catalog(root)
        booked = resolve_booked(intakes(reading), outcome)
        if booked is None:
            _refuse(
                f"{outcome} has no intake on the ledger.",
                "Only a booked admission is resumed.",
                "Nothing was written; name the OUT- id `gz validate --catalog` reports.",
            )
        named.append(booked)
        outcomes, reqs = _restorable(catalog, reading, booked)
        staged = catalog.model_copy(
            update={
                "outcomes": (*catalog.outcomes, *(Outcome.model_validate(o) for o in outcomes)),
                "reqs": (*catalog.reqs, *(CatalogReq.model_validate(r) for r in reqs)),
            }
        )
        if breaches := new_breaches(root, catalog, staged):
            msg = (
                f"Restoring {booked}'s admission would leave the catalog breaking its rules: "
                + " ".join(breaches)
                + " Nothing was written; repair the store and re-run the resume."
            )
            raise PolicyBreachError(msg)
        restored.extend(write_records(root, "outcomes", outcomes))
        restored.extend(write_records(root, "reqs", reqs))
        return []

    ledger.book_checked_act(compose)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit({"outcome": named[0], "restored": restored})
        return
    fmt.emit(
        f"Restored {', '.join(restored)} as admitted; nothing was booked."
        if restored
        else f"{named[0]}'s admission is finished; nothing to restore."
    )
