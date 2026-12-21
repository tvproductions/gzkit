"""``gz catalog req``, a catalog REQ admitted into an admitted outcome (RP-11 Path 1).

Intake admits requirements into the catalog (RP-11 § Scope); an outcome admitted with no REQ,
or with fewer than its specification comes to need, takes more here (operator, 2026-12-20: an
outcome may enter `queued` with no REQs, approval requiring at least one). The REQ is minted
`REQ-nnnn-<slug>` at revision 1, a member of the outcome, and the catalog as it would stand is
read through every check `gz validate --catalog` runs.

As admission does, the verb books first: `catalog_req_admitted`, carrying the REQ as admitted
(operator, 2026-12-20: "I approve catalog_req_admitted as the event for adding a REQ"), then
the record is written inside the same lock. A REQ added to an approved outcome makes the
approval stale until it is renewed (requirements model § 13.6 correction 2). A failed store
write is finished by `--resume`, which writes exactly the admitted record or stops.
"""

import re
from typing import NoReturn

from pydantic import ValidationError as PydanticValidationError

from gzkit.catalog_ledger import CatalogLedgerError, admitted_reqs, book_req_admission
from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.catalog import read_catalog
from gzkit.commands.catalog_intake import check_staged, refuse_unfinished
from gzkit.commands.common import ensure_initialized, get_project_root
from gzkit.core.domain.identifiers import SLUG_BODY
from gzkit.core.exceptions import PolicyBreachError, ResourceNotFoundError, ValidationError
from gzkit.governance.trust_audits.catalog import booked_req_ids, catalog_findings
from gzkit.ledger import Ledger
from gzkit.models.catalog import CatalogReq, Criterion
from gzkit.models.catalog_store import RecordConflictError, write_records
from gzkit.req_store import next_req_id

_SLUG = re.compile(f"^{SLUG_BODY}$")
_RECOVER = (
    "Nothing was booked or written; correct the call and re-run `uv run gz catalog req "
    "--outcome <OUT-id> --slug <slug> --statement <text> --criterion "
    "'<state>|<outcome>|<evidence>' --kind <kind>`."
)
_REQ_FLAGS = ("--outcome", "--slug", "--statement", "--criterion", "--kind")


def _refuse(failed: str, why: str) -> NoReturn:
    msg = f"{failed} {why} {_RECOVER}"
    raise PolicyBreachError(msg)


def _criteria(specs: list[str]) -> list[Criterion]:
    criteria = []
    for spec in specs:
        parts = [part.strip() for part in spec.split("|")]
        if len(parts) != 3 or not all(parts):  # noqa: PLR2004 -- the three parts ruled
            _refuse(
                f"--criterion {spec!r} is not three non-empty parts joined by '|'.",
                "A criterion names its state or input, required outcome and evidence.",
            )
        state, outcome, evidence = parts
        criteria.append(
            Criterion(state_or_input=state, required_outcome=outcome, evidence=evidence)
        )
    return criteria


def catalog_req_cmd(
    *,
    resume: str | None,
    outcome: str | None,
    slug: str | None,
    record: dict[str, object],
    criteria: list[str],
    as_json: bool,
) -> None:
    """Admit one catalog REQ into an admitted outcome, or with ``resume`` finish one.

    ``record`` carries the statement, kind, significance, deciding ADR, PRD needs, targets
    and superseded REQ. A refusal exits 3 and books and writes nothing; an outcome the store
    does not hold exits 1.

    Raises:
        ValidationError: The flags mix a resume and an admission, or an admission lacks one.

    """
    given = [outcome, slug, record.get("statement"), criteria or None, record.get("kind")]
    if resume is not None:
        flags = [outcome, slug, *criteria, *record.values()]
        if any(value not in (None, [], False) for value in flags):
            msg = "--resume takes no other flag; re-run `uv run gz catalog req --resume <id>`."
            raise ValidationError(msg)
        _resume(resume, as_json=as_json)
        return
    if missing := [flag for flag, value in zip(_REQ_FLAGS, given, strict=True) if value is None]:
        msg = f"A REQ needs {', '.join(missing)}. {_RECOVER}"
        raise ValidationError(msg)
    if not _SLUG.match(str(slug)):
        _refuse(f"--slug {slug!r} is not lowercase words joined by hyphens.", "See § 13.2.")
    _admit(str(outcome), str(slug), record, _criteria(criteria), as_json=as_json)


def _admit(
    outcome: str, slug: str, record: dict[str, object], criteria: list[Criterion], *, as_json: bool
) -> None:
    config = ensure_initialized()
    root = get_project_root()
    ledger = Ledger(root / config.paths.ledger)

    def prepare(reading: Ledger) -> CatalogReq:
        catalog = read_catalog(root)
        refuse_unfinished(catalog, reading)
        held = catalog.outcome_named(outcome)
        if held is None:
            msg = (
                f"--outcome {outcome!r} is no outcome data/catalog/outcomes.json holds. A REQ is "
                "admitted into an admitted outcome; admit it first with `uv run gz catalog admit`."
            )
            raise ResourceNotFoundError(msg)
        booked = booked_req_ids(reading, stream="history") | set(admitted_reqs(reading))
        try:
            req = CatalogReq.model_validate(
                {
                    **record,
                    "criteria": criteria,
                    "id": next_req_id(catalog, booked, slug),
                    "specialization": "catalog",
                    "member_of": held.id,
                    "revision": 1,
                }
            )
        except PydanticValidationError as exc:
            detail = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors())
            _refuse(f"{detail}.", "A catalog REQ is ruled in requirements model § 12.")
        staged = catalog.model_copy(update={"reqs": (*catalog.reqs, req)})
        check_staged(root, catalog, staged, _RECOVER)
        return req

    written: list[CatalogReq] = []

    def write(req: CatalogReq) -> None:
        written.append(req)
        write_records(root, "reqs", [req.model_dump(mode="json")])

    try:
        book_req_admission(ledger, prepare, then=write)
    except CatalogLedgerError as exc:
        _refuse(str(exc), "RP-11 Path 1 rules the admission of a REQ.")
    except (OSError, RecordConflictError) as exc:
        name = written[0].id if written else "<REQ-id>"
        msg = (
            f"The REQ's admission is booked on the ledger, and the store write failed ({exc}). "
            f"Finish it with `uv run gz catalog req --resume {name}`, which writes exactly the "
            "admitted record or stops."
        )
        raise PolicyBreachError(msg) from exc
    req = written[0]
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(req if as_json else f"Admitted {req.id} into {req.member_of}.")


def _resume(req: str, *, as_json: bool) -> None:
    """Write a booked REQ admission's record the store lacks: never minting, never booking."""
    config = ensure_initialized()
    root = get_project_root()
    ledger = Ledger(root / config.paths.ledger)
    restored: list[str] = []

    def compose(reading: Ledger) -> list[CatalogReq]:
        admitted = admitted_reqs(reading).get(req)
        if admitted is None:
            msg = f"{req} has no admission on the ledger; only a booked admission is resumed."
            raise PolicyBreachError(msg)
        catalog = read_catalog(root)
        held = {r.id: r.model_dump(mode="json") for r in catalog.catalog_reqs()}
        if req in held and held[req] != admitted:
            msg = (
                f"The admission of {req} is incomplete and is not finalized: the store holds it "
                "otherwise than admitted. Restore the admitted record or put it to the operator. "
                "Nothing was written."
            )
            raise PolicyBreachError(msg)
        if req not in held:
            staged = catalog.model_copy(
                update={"reqs": (*catalog.reqs, CatalogReq.model_validate(admitted))}
            )
            if findings := [
                f.message for f in catalog_findings(root, staged) if req not in f.message
            ]:
                msg = f"Restoring {req} would break the catalog's rules: {' '.join(findings)}"
                raise PolicyBreachError(msg)
            restored.extend(write_records(root, "reqs", [admitted]))
        return []

    ledger.book_checked_act(compose)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit({"req": req, "restored": restored})
        return
    fmt.emit(
        f"Restored {req} as admitted; nothing was booked."
        if restored
        else f"{req}'s admission is finished; nothing to restore."
    )
