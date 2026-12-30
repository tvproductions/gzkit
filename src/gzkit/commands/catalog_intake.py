"""``gz catalog admit``, RP-0011's entry verb (Path 1, 2026-12-20).

Intake is one act, on the operator's word: *"it is just admitting/registering a new
requirement into the requirements catalog, nothing more"* (RP-0011 § Scope). The verb admits one
outcome under a capability the catalog holds, with its source, modules and REQs, possibly none
(operator, 2026-12-20: an outcome may enter `queued` with no REQs, approval requiring at least
one). It mints the outcome's `OUT-` id and code and each REQ's id, holds the catalog as it
would stand to every check `gz validate --catalog` runs, and refuses what the check would.

The ledger is written first (operator, 2026-12-20: recovery preserves "the originally
authorized outcome and REQ set"): the intake carries the outcome record and the REQ ids, each
REQ's `catalog_req_admitted` carries its record, and only then are `outcomes.json` and
`reqs.json` written, record by record, inside the same lock. A store write that fails leaves the
admission on the ledger; `--resume` restores exactly what was admitted, as changed since by the
catalog's own verbs, never minting and never booking. It stops and reports when it cannot
establish what that was, or when the store holds a record in another form (REQ-0023).

A missing store exits 1; a refusal, a store that already breaks the catalog's rules, an
unfinished write, or a recovery that cannot restore as authorized exits 3; each writes nothing
it was not asked to.
"""

import json
import re
from collections import Counter
from typing import TYPE_CHECKING, Any, Literal, NoReturn

from pydantic import BaseModel, ConfigDict, Field
from pydantic import ValidationError as PydanticValidationError

from gzkit.catalog_ledger import (
    Admission,
    CatalogLedgerError,
    admission_gaps,
    admitted_reqs,
    book_admission,
    book_resume,
    booked_forms,
    booked_outcome_ids,
    catalog_forms,
    intakes,
)
from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.catalog import read_catalog
from gzkit.commands.common import ensure_initialized, get_project_root
from gzkit.core.domain.identifiers import OutRecordId
from gzkit.core.exceptions import PolicyBreachError, ValidationError
from gzkit.governance.trust_audits.catalog import (
    booked_form_findings,
    booked_req_ids,
    catalog_findings,
    ledger_findings,
    reference_findings,
    schema_findings,
    unfinished_write_findings,
)
from gzkit.ledger import Ledger
from gzkit.models.catalog import Catalog, CatalogReq, Criterion, Outcome, RepairReq, load_catalog
from gzkit.models.catalog_store import (
    RecordConflictError,
    StoreWriteError,
    refuse_strangers,
    stored_entries,
    write_records,
)
from gzkit.req_store import next_req_id

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence
    from pathlib import Path

    from gzkit.events import BaselinedReq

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
    built on and a re-run of the first call cannot mint a duplicate.

    Raises:
        PolicyBreachError: An admission or approval is unfinished; nothing is written.

    """
    if findings := unfinished_write_findings(catalog, ledger):
        msg = " ".join(finding.message for finding in findings) + " Then re-run the call."
        raise PolicyBreachError(msg)


def other_forms(stored: Iterable[Mapping[str, Any]], ledger: Ledger, names: Iterable[str]) -> str:
    """Say which of the records *names* holds are not in their last booked form.

    ``stored`` is each record's form, as `form_gaps` reads it.

    Returns:
        Each finding `gz validate --catalog` reports of them, naming the record, the fields that
        differ and the recovery; empty when every one held is as booked.

    """
    named = set(names)
    read = [form for form in stored if form["id"] in named]
    return " ".join(finding.message for finding in booked_form_findings(read, ledger))


def held_twice(stored: Iterable[Mapping[str, Any]], names: Iterable[str]) -> str:
    """Say which of the records *names* holds the store holds more than once (REQ-0023).

    Returns:
        A sentence naming each id, empty when the store holds each once at most.

    """
    count = Counter(form["id"] for form in stored)
    if not (twice := sorted(name for name in set(names) if count[name] > 1)):
        return ""
    return (
        f"data/catalog/ holds {', '.join(twice)} more than once, so a resume cannot tell which "
        "copy is the record. Keep one copy of each and take out the rest."
    )


def broken_files(root: Path) -> str:
    """Say which catalog files fail their schema, over which no resume finishes (REQ-0023).

    Returns:
        Each finding, empty when every file matches.

    """
    return " ".join(finding.message for finding in schema_findings(root))


def altered_records(root: Path, ledger: Ledger, names: set[str]) -> str:
    """Say which of the records *names* holds stop their resume (REQ-0023).

    Each is read as its file holds it, before any model reads the catalog, so a value that only
    converts to the booked one is another value, and a record no model reads is still named.

    Returns:
        The records held twice, else those not in their last booked form; empty when none.

    """
    stored = stored_entries(root)
    return held_twice(stored, names) or other_forms(stored, ledger, names)


def read_as_booked(root: Path, ledger: Ledger, bound: Iterable[BaselinedReq]) -> Catalog:
    """Read the catalog for an act that binds requirements, each and its outcome as last booked.

    A freeze and a landed close call it inside the ledger's lock, so neither binds a form the
    ledger does not hold: a hand edit, or an edit booked whose store write failed (REQ-0024
    criterion 17). A requirement the store lacks is left to the act's own checks.

    Returns:
        The catalog as the store holds it.

    Raises:
        PolicyBreachError: A requirement named, or its outcome, is in another form; nothing is
            written.

    """
    catalog = load_catalog(root)
    named = {entry.req for entry in bound}
    joined = {req.member_of for req in catalog.catalog_reqs() if req.id in named}
    if differ := other_forms(catalog_forms(catalog), ledger, named | joined):
        msg = (
            f"{differ} Nothing was written; once `uv run gz validate --catalog` passes, re-run "
            "the call."
        )
        raise PolicyBreachError(msg)
    return catalog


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
    """Mint the outcome's `OUT-` id and its code under its capability (§ 13.2).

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
            + " Correct an outcome or requirement whose content is at fault with `uv run gz "
            "catalog edit`, and take the step named for any other record; verify with `uv run "
            "gz validate --catalog`, then re-run."
        )
        raise PolicyBreachError(msg)
    if findings := catalog_findings(root, staged, staged=True):
        _refuse(
            " ".join(f.message for f in findings),
            "The catalog's rules refuse the write (`gz validate --catalog`).",
            recover,
        )


def _write_admitted(root: Path, admission: Admission, ledger: Ledger) -> None:
    write_records(root, "outcomes", [admission.outcome.model_dump(mode="json")], ledger, new=True)
    write_records(
        root, "reqs", [req.model_dump(mode="json") for req in admission.reqs], ledger, new=True
    )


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
            "with `uv run gz catalog capability` on the operator's word.",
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
    """Admit one outcome with its REQs on the operator's word.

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
        _refuse(
            f"--source {source!r} is not <door>:<record>.",
            "An outcome comes through one of five doors.",
        )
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
        _write_admitted(root, admission, ledger)

    try:
        book_admission(ledger, prepare, then=write)
    except CatalogLedgerError as exc:
        _refuse(str(exc), "RP-11 Path 1 rules the admission.")
    except (OSError, RecordConflictError, StoreWriteError) as exc:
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


def _restorable(root: Path, ledger: Ledger, outcome: str) -> tuple[Catalog, list[dict], list[dict]]:
    """Read the catalog, and the records to restore for the outcome's unfinished admission.

    Returns:
        The catalog, the missing outcome record (or none) and the missing REQ records, each in
        its last booked form (REQ-0023).

    Raises:
        PolicyBreachError: The authorized set cannot be established, or a record is held in
            another form than its last booked one or more than once, or a catalog file fails its
            schema (REQ-0023); nothing is written.

    """
    admitted = admitted_reqs(ledger)
    members = {req for req, record in admitted.items() if record["member_of"] == outcome}
    refuse_altered(root, ledger, {outcome, *members}, outcome)
    catalog = read_catalog(root)
    refuse_broken(root, outcome)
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
    forms = booked_forms(ledger)
    outcomes = [forms[outcome].record] if outcome in missing else []
    reqs = [forms[r].record for r in sorted(missing - {outcome})]
    return catalog, outcomes, reqs


def refuse_altered(root: Path, ledger: Ledger, names: set[str], admitted: str) -> None:
    """Refuse the resume of *admitted* for the records *names* holds, before the catalog is read.

    Raises:
        PolicyBreachError: A record is held twice, or in another form than its last booked one;
            nothing is written.

    """
    if differ := altered_records(root, ledger, names):
        msg = f"The admission of {admitted} is not finalized: {differ} Nothing was written."
        raise PolicyBreachError(msg)


def refuse_broken(root: Path, admitted: str) -> None:
    """Refuse the resume of *admitted* over a catalog file that fails its schema.

    Raises:
        PolicyBreachError: A file fails its schema; nothing is written.

    """
    if broken := broken_files(root):
        msg = f"The admission of {admitted} is not finalized: {broken} Nothing was written."
        raise PolicyBreachError(msg)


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


def _with_every_booked_record(catalog: Catalog, ledger: Ledger) -> Catalog:
    """Return the catalog with each booked record the store lacks, in its last booked form."""
    held = {record.id for record in (*catalog.outcomes, *catalog.reqs)}
    missing = [form.record for name, form in booked_forms(ledger).items() if name not in held]
    outcomes = [Outcome.model_validate(r) for r in missing if "specialization" not in r]
    kinds = {"catalog": CatalogReq, "repair": RepairReq}
    reqs = [kinds[r["specialization"]].model_validate(r) for r in missing if "specialization" in r]
    return catalog.model_copy(
        update={
            "outcomes": (*catalog.outcomes, *outcomes),
            "reqs": (*catalog.reqs, *reqs),
        }
    )


def new_breaches(root: Path, ledger: Ledger, catalog: Catalog, names: Iterable[str]) -> list[str]:
    """Return the breaches restoring the records *names* holds would itself make.

    One rule, by comparison and never by what a message names. The catalog is read whole: with
    every booked record the store lacks back, in its last booked form, so a reference to a
    record still missing breaks nothing. A restore is refused for each finding of the whole
    catalog, every check read though a structure fault stands, that is neither

    * a finding of the whole catalog without the restored records, nor
    * for the edge and decision checks alone, a finding of the whole catalog with the restored
      outcomes' own edges taken out and the restored requirements left out: one message may name
      several records, and a restore that cures one entry shortens it.

    Where the store and the ledger still differ is no finding of the restore.

    Returns:
        The breaches' messages.

    """
    whole, restored = _with_every_booked_record(catalog, ledger), set(names)
    others = tuple(outcome for outcome in whole.outcomes if outcome.id not in restored)
    reqs = tuple(req for req in whole.reqs if req.id not in restored)
    without = whole.model_copy(update={"outcomes": others, "reqs": reqs})
    bare = tuple(
        o.model_copy(update={"depends_on": (), "governed_by": ()}) if o.id in restored else o
        for o in whole.outcomes
    )
    edgeless = whole.model_copy(update={"outcomes": bare, "reqs": reqs})
    stands = [
        *ledger_findings(whole, ledger),
        *catalog_findings(root, without, past_structure=True),
        *reference_findings(root, edgeless),
    ]
    stood = {finding.message for finding in stands}
    found = catalog_findings(root, whole, past_structure=True)
    return [finding.message for finding in found if finding.message not in stood]


def catalog_admit_resume_cmd(*, outcome: str, as_json: bool) -> None:
    """Finish an unfinished admission from the ledger: never mint, and book the finish alone.

    A recovery that cannot restore as authorized, or would leave the catalog breaking its
    rules, exits 3 and writes nothing.
    """
    config = ensure_initialized()
    root = get_project_root()
    ledger = Ledger(root / config.paths.ledger)
    restored: list[str] = []
    named: list[str] = []

    def resume(reading: Ledger) -> tuple[list[str], list[str]]:
        booked = resolve_booked(intakes(reading), outcome)
        if booked is None:
            read_catalog(root)
            _refuse(
                f"{outcome} has no intake on the ledger.",
                "Only a booked admission is resumed.",
                "Nothing was written; name the OUT- id `gz validate --catalog` reports.",
            )
        named.append(booked)
        admitted = [
            req for req, record in admitted_reqs(reading).items() if record["member_of"] == booked
        ]
        catalog, outcomes, reqs = _restorable(root, reading, booked)
        refuse_strangers(root, reading, [booked, *admitted])
        restoring = [str(record["id"]) for record in (*outcomes, *reqs)]
        if restoring and (breaches := new_breaches(root, reading, catalog, restoring)):
            msg = (
                f"Restoring {booked}'s admission would leave the catalog breaking its rules: "
                + " ".join(breaches)
                + " Nothing was written; repair the store and re-run the resume."
            )
            raise PolicyBreachError(msg)
        restored.extend(write_records(root, "outcomes", outcomes, reading))
        restored.extend(write_records(root, "reqs", reqs, reading))
        return restored, [booked, *admitted]

    finished = book_resume(ledger, resume, root)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit({"outcome": named[0], "restored": restored, "finished": finished})
        return
    fmt.emit(
        f"Restored {', '.join(restored)} as last booked; its finish is booked."
        if restored
        else f"{named[0]} was written as booked already; its finish is booked now."
        if finished
        else f"{named[0]}'s admission is finished; nothing to restore."
    )
