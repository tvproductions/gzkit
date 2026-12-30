"""``gz wp req``: the repair requirement's writer and its start (REQ-0024).

The verb the operator ruled on 2026-11-05 (*"a"*): it writes one repair REQ with the
next `REQ-nnnn-<slug>`, held on its repair package, carrying its statement, criteria,
kind and problem report, into `data/catalog/reqs.json` beside the catalog's REQs,
through `gzkit.req_store`. It writes repair REQs only; catalog REQs stay RP-0011's
intake. A refusal exits 3 and writes nothing, naming the flag at fault and the call to
re-run; an unknown package exits 1. The slug is the caller's, frozen at minting, as `gz
wp order new` takes its own (requirements model § 13.2; contract § Rulings of
2026-12-08, operator "A").

Each repair requirement's start is on the ledger, the form every later one is read against
(REQ-0024-catalog-edit-on-record). `new` books it, `repair_req_started`, before the store is
written, inside the ledger's one lock; `--resume` finishes a store write that failed, from what
was booked and booking nothing. `record-start` books the start of a requirement written before
starts were booked, read from the commit named and never from the store; one its history cannot
substantiate is marked unverified, and `accept-start` clears the mark on the operator's words.
The names are the operator's (2026-12-27).
"""

import json
import re
from typing import TYPE_CHECKING, NoReturn

from pydantic import ValidationError as PydanticValidationError

from gzkit.attestor import OperatorActRefusal, operator_mark
from gzkit.catalog_ledger import (
    CatalogLedgerError,
    ReqStart,
    book_req_start,
    book_resume,
    book_start_acceptance,
    booked_forms,
    differing_fields,
)
from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.catalog_intake import refuse_unfinished, resolve_booked
from gzkit.commands.catalog_lifecycle import read_git
from gzkit.commands.common import ensure_initialized, get_project_root
from gzkit.commands.wp_order import open_package_refusal, store_broken
from gzkit.core.domain.identifiers import SLUG_BODY
from gzkit.core.exceptions import PolicyBreachError, ResourceNotFoundError, ValidationError
from gzkit.governance.trust_audits.catalog import booked_req_ids
from gzkit.ledger import Ledger
from gzkit.models.catalog import CATALOG_FILES, Catalog, Criterion, RepairReq, load_catalog
from gzkit.models.catalog_store import (
    RecordConflictError,
    StoreWriteError,
    refuse_strangers,
    write_records,
)
from gzkit.req_store import ReqStoreError, next_req_id, stage_repair_req

if TYPE_CHECKING:
    from pathlib import Path


_FLAGS = {
    "statement": "--statement",
    "criteria": "--criterion",
    "kind": "--kind",
    "problem_report": "--problem-report",
    "aligns_to": "--aligns-to",
    "supersedes": "--supersedes",
}
_CRITERION_PARTS = ("state or input", "required outcome", "evidence")
_SLUG = re.compile(f"^{SLUG_BODY}$")


def _refuse(failed: str, why: str) -> NoReturn:
    msg = (
        f"{failed} {why} Nothing was written; correct the call and re-run "
        "`uv run gz wp req new <WP-id> --slug <slug> --statement <text> --criterion "
        "'<state>|<outcome>|<evidence>' --kind <kind> --problem-report <issue>`."
    )
    raise PolicyBreachError(msg)


def _criterion(spec: str) -> Criterion:
    """Read `STATE|OUTCOME|EVIDENCE` into one criterion.

    Returns:
        The criterion.

    """
    parts = [part.strip() for part in spec.split("|")]
    if len(parts) != len(_CRITERION_PARTS) or not all(parts):
        _refuse(
            f"--criterion {spec!r} is not three non-empty parts joined by '|'.",
            f"A criterion names its {', '.join(_CRITERION_PARTS)} (requirements model § The "
            "records).",
        )
    state, outcome, evidence = parts
    return Criterion(state_or_input=state, required_outcome=outcome, evidence=evidence)


def _schema_errors(exc: PydanticValidationError) -> str:
    """Name each refused field by the flag the operator typed, never the model's field.

    Returns:
        One clause per refused field, joined by semicolons.

    """
    return "; ".join(
        f"{_FLAGS.get(str(error['loc'][0]), str(error['loc'][0]))}: {error['msg']}"
        for error in exc.errors()
    )


_NEEDED = ("--slug", "--statement", "--criterion", "--kind", "--problem-report")


def wp_req_new_cmd(
    *,
    work_package: str,
    resume: str | None,
    slug: str | None,
    record: dict[str, object],
    criteria: list[str],
    as_json: bool,
) -> None:
    """Write one repair REQ with the next id, or with ``resume`` finish one.

    ``record`` carries the verb's fields bar the id, the package and the criteria:
    the statement, the kind, the problem report, and the optional design REQ it
    aligns to and REQ it supersedes. ``criteria`` are `STATE|OUTCOME|EVIDENCE`
    specs. ``slug`` is the id's last part, frozen at minting. ``resume`` names a REQ
    whose start is booked and whose store write failed, and takes no other flag. A refusal
    exits 3 and writes nothing; an unknown package or a missing flag exits 1.

    Raises:
        ValidationError: The flags mix a resume and a new REQ, or a new REQ lacks one.

    """
    if resume is not None:
        if any(value not in (None, []) for value in (slug, criteria, *record.values())):
            msg = (
                "--resume takes no other flag; re-run `uv run gz wp req new <WP-id> --resume "
                "<REQ-id>`."
            )
            raise ValidationError(msg)
        _resume(work_package, resume, as_json=as_json)
        return
    given = (slug, record["statement"], criteria or None, record["kind"], record["problem_report"])
    if missing := [flag for flag, value in zip(_NEEDED, given, strict=True) if value is None]:
        msg = (
            f"A repair REQ needs {', '.join(missing)}. Nothing was written; re-run `uv run gz wp "
            "req new <WP-id>` with them, or with `--resume <REQ-id>` alone to finish one."
        )
        raise ValidationError(msg)
    _new(work_package, str(slug), record, criteria, as_json=as_json)


def _new(
    work_package: str,
    slug: str,
    record: dict[str, object],
    criteria: list[str],
    *,
    as_json: bool,
) -> None:
    """Read, mint, check, book the start and write, inside the ledger's one lock.

    An unfinished catalog write refuses the call.
    """
    config = ensure_initialized()
    root = get_project_root()
    ledger = Ledger(root / config.paths.ledger)
    if not _SLUG.match(slug):
        _refuse(
            f"--slug {slug!r} is not lowercase words joined by hyphens, opening with a letter.",
            "It is the last part of the REQ's id, REQ-nnnn-<slug> (requirements model § 13.2).",
        )
    booked: list[RepairReq] = []

    def prepare(reading: Ledger) -> ReqStart:
        catalog = load_catalog(root)
        refuse_unfinished(catalog, reading)
        fields = {**record, "criteria": [_criterion(spec) for spec in criteria]}
        return ReqStart(_minted(catalog, reading, work_package, slug, fields))

    def write(start: ReqStart) -> None:
        req = start.req
        try:
            write_records(root, "reqs", [req.model_dump(mode="json")], ledger, new=True)
        except (OSError, RecordConflictError, StoreWriteError) as exc:
            msg = (
                f"The REQ's start is booked on the ledger, and the store write failed ({exc}). "
                f"Finish it with `uv run gz wp req new {req.held_on} --resume {req.id}`, which "
                "writes exactly the booked record or stops."
            )
            raise PolicyBreachError(msg) from exc
        booked.append(req)

    book_req_start(ledger, prepare, then=write)
    (req,) = booked
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(req if as_json else f"Wrote {req.id}, a repair REQ held on {req.held_on}.")


def _minted(
    catalog: Catalog, reading: Ledger, work_package: str, slug: str, fields: dict[str, object]
) -> RepairReq:
    """Mint the repair REQ and hold it to its package and the store's rules.

    Returns:
        The REQ to book and write.

    Raises:
        ResourceNotFoundError: The catalog holds no such package.

    """
    package = catalog.package_named(work_package)
    if package is None:
        msg = (
            f"Work package {work_package!r} is not in data/catalog/work_packages.json. A "
            "repair REQ is held on a package the catalog holds; create one with `gz wp new`."
        )
        raise ResourceNotFoundError(msg)
    try:
        req = RepairReq.model_validate(
            {
                **fields,
                "id": next_req_id(catalog, booked_req_ids(reading, stream="history"), slug),
                "specialization": "repair",
                "held_on": package.id,
                "revision": 1,
            }
        )
    except PydanticValidationError as exc:
        _refuse(f"{_schema_errors(exc)}.", "The repair requirement takes these fields alone.")
    try:
        stage_repair_req(catalog, req)
    except ReqStoreError as exc:
        if exc.in_store:
            store_broken(exc.breaches, "reqs.json")
        _refuse(
            " ".join(exc.breaches),
            "The rulings are in docs/governance/RP-0012-contractor-kit.md.",
        )
    why = "since the package stays open while its REQs are found"
    if refusal := open_package_refusal(reading, package, "A repair REQ", why):
        _refuse(*refusal)
    return req


def _resume(work_package: str, name: str, *, as_json: bool) -> None:
    """Write a booked repair REQ the store lacks: never minting, booking its finish."""
    config = ensure_initialized()
    root = get_project_root()
    ledger = Ledger(root / config.paths.ledger)
    restored: list[str] = []
    named: list[str] = []

    def resume(reading: Ledger) -> tuple[list[str], list[str]]:
        forms = {
            req: form.record
            for req, form in booked_forms(reading).items()
            if form.record.get("specialization") == "repair"
        }
        catalog = load_catalog(root)
        req = resolve_booked(forms, name)
        package = catalog.package_named(work_package)
        if req is None or package is None or forms[req]["held_on"] != package.id:
            msg = (
                f"{name} has no start booked on {work_package}, so there is nothing to finish. "
                "Nothing was written; name the package and the REQ `uv run gz validate "
                "--catalog` reports."
            )
            raise PolicyBreachError(msg)
        named.append(req)
        refuse_strangers(root, reading, [req])
        stored = next((r for r in catalog.reqs if r.id == req), None)
        if stored is None:
            _check_restorable(catalog, RepairReq.model_validate(forms[req]))
            restored.extend(write_records(root, "reqs", [forms[req]], reading))
        elif fields := differing_fields(stored.model_dump(mode="json"), forms[req]):
            msg = (
                f"The store holds {req} in another form than the one booked: "
                f"{', '.join(fields)} differ. A resume writes the booked record and overwrites "
                "no other (REQ-0024). Nothing was written; `uv run gz validate --catalog` names "
                "the booked content and the step that brings the record to it."
            )
            raise PolicyBreachError(msg)
        return restored, named

    finished = book_resume(ledger, resume, root)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    if as_json:
        fmt.emit({"req": named[0], "restored": restored, "finished": finished})
        return
    fmt.emit(
        f"Restored {named[0]} as booked; its finish is booked."
        if restored
        else f"{named[0]} was written as booked already; its finish is booked now."
        if finished
        else f"{named[0]} is written as booked; nothing to restore."
    )


def _check_restorable(catalog: Catalog, req: RepairReq) -> None:
    try:
        stage_repair_req(catalog, req)
    except ReqStoreError as exc:
        if exc.in_store:
            store_broken(exc.breaches, "reqs.json")
        msg = f"Restoring {req.id} would break the catalog's rules: {' '.join(exc.breaches)}"
        raise PolicyBreachError(msg) from exc


_REQS_PATH = f"data/{CATALOG_FILES['reqs']}"


def _refuse_start(failed: str, why: str) -> NoReturn:
    msg = (
        f"{failed} {why} Nothing was booked; correct the call and re-run `uv run gz wp req "
        "record-start <REQ-id> --commit <sha> [--unverified]`."
    )
    raise PolicyBreachError(msg)


def _committed(root: Path, commit: str, req: str) -> dict[str, object] | None:
    """Read a requirement's record as *commit* holds it.

    Returns:
        The record, or None when the commit holds no such record or no readable store.

    """
    # `./` reads from the project, which may sit below its repository's root.
    shown = read_git(root, ["show", f"{commit}:./{_REQS_PATH}"])
    if shown.returncode != 0:
        return None
    try:
        entries = json.loads(shown.stdout)["reqs"]
    except json.JSONDecodeError, KeyError, TypeError:
        return None
    return next((entry for entry in entries if entry.get("id") == req), None)


def _started_at(root: Path, commit: str, req: str) -> ReqStart:
    """Read a requirement's start from *commit*, held to its earliest committed form.

    The store is never read for it: a start copied from the current value would make any hand
    edit the starting form (REQ-0024 criterion 14).

    Returns:
        The start, naming the full commit id.

    """
    resolved = read_git(root, ["rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}"])
    if resolved.returncode != 0:
        _refuse_start(
            f"--commit {commit!r} is no commit this repository holds.",
            "A start is read from history.",
        )
    if read_git(root, ["rev-parse", "--is-shallow-repository"]).stdout.strip() == "true":
        _refuse_start(
            "This clone is shallow, so its earliest commit is not the history's.",
            "Fetch the whole history with `git fetch --unshallow` first.",
        )
    sha = resolved.stdout.strip()
    record = _committed(root, sha, req)
    if record is None:
        _refuse_start(
            f"Commit {sha[:12]} holds no {req} in {_REQS_PATH}.",
            "A start is read from a commit that holds the record.",
        )
    history = read_git(root, ["log", "--reverse", "--format=%H", "--", _REQS_PATH]).stdout.split()
    first = next((c for c in history if _committed(root, c, req) is not None), sha)
    if _committed(root, first, req) != record:
        _refuse_start(
            f"Commit {sha[:12]} holds {req} in another form than {first[:12]}, the first to "
            "hold it.",
            "A start is the requirement's earliest committed form (REQ-0024 criterion 14).",
        )
    try:
        return ReqStart(RepairReq.model_validate(record), sha)
    except PydanticValidationError as exc:
        _refuse_start(f"{_schema_errors(exc)}.", "The committed record is no repair REQ.")


def _held_req(catalog: Catalog, name: str) -> str:
    held = resolve_booked([req.id for req in catalog.repair_reqs()], name)
    if held is None:
        msg = (
            f"{name!r} is no repair REQ {_REQS_PATH} holds. A catalog REQ starts with its "
            "admission. Name a repair REQ by its id, then re-run."
        )
        raise ResourceNotFoundError(msg)
    return held


def wp_req_record_start_cmd(*, req: str, commit: str, unverified: bool, as_json: bool) -> None:
    """Book an existing repair REQ's start from the commit that holds it (REQ-0024 criterion 14).

    The record is read from ``commit`` and never from the store, and is refused unless it is the
    REQ's earliest committed form. ``unverified`` marks a start its history cannot substantiate.
    An unknown REQ exits 1; any refusal exits 3 and books nothing.
    """
    config = ensure_initialized()
    root = get_project_root()
    named = _held_req(load_catalog(root), req)
    start = _started_at(root, commit, named)._replace(unverified=unverified)
    try:
        event = book_req_start(
            Ledger(root / config.paths.ledger), lambda _reading: start, then=lambda _start: None
        )
    except CatalogLedgerError as exc:
        _refuse_start(str(exc), "Read its history with `uv run gz validate --catalog`.")
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    marked = ", marked unverified" if unverified else ""
    fmt.emit(event if as_json else f"Booked {named}'s start from {str(event.commit)[:12]}{marked}.")


def wp_req_accept_start_cmd(
    *,
    req: str,
    attestor: str | None,
    operator_text: str | None,
    called_by_subagent: bool,
    as_json: bool,
) -> None:
    """Accept an unverified start on the operator's words, changing no content (criterion 16).

    The operator's act, so a call stamped as a subagent's is refused.
    An unknown REQ exits 1; any refusal exits 3 and books nothing.

    Raises:
        PolicyBreachError: A mark is missing, the call is stamped, or the REQ's start is not
            marked unverified.

    """
    recovery = (
        "Nothing was booked; re-run `uv run gz wp req accept-start <REQ-id> --attestor <human> "
        '--operator-text "<words>"`.'
    )
    mark = operator_mark(
        "The acceptance of an unverified start",
        attestor,
        operator_text,
        stamped=called_by_subagent,
        recovery=recovery,
    )
    if isinstance(mark, OperatorActRefusal):
        raise PolicyBreachError(mark.message)
    config = ensure_initialized()
    root = get_project_root()
    named = _held_req(load_catalog(root), req)
    try:
        event = book_start_acceptance(
            Ledger(root / config.paths.ledger),
            named,
            attestor=mark.attestor,
            operator_text=mark.operator_text,
        )
    except CatalogLedgerError as exc:
        msg = f"{exc} {recovery}"
        raise PolicyBreachError(msg) from exc
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(event if as_json else f"Accepted {named}'s start; its unverified mark is cleared.")
