"""``gz adr new|revise|approve|retire|show``: the classic ADR (operator, 2026-12-22).

The ADR returned to its true purpose: one architecture decision, the catalog's peer
(requirements model § 13.1; the classic ADR rulings of 2026-11-08). ``new`` writes a proposed
decision's first edition from the classic template, taking the next number; ``revise`` writes
the next edition for an editorial change (a different choice is a new ADR); ``approve`` books
the operator's approval of one identified edition, which alone makes the decision Current;
``retire`` books its retirement with a reason and a replacement; ``show`` reads the decision,
its state from the ledger, its editions, and the ASRs whose ``decided_by`` names it (operator,
2026-12-22: "flag on the requirement is enough, close those two gaps").

``approve`` and ``retire`` book on the ledger first and then write the edition's frontmatter,
which mirrors the ledger; if that write fails, ``--resume`` writes it from the ledger,
booking nothing.
"""

import re
import subprocess
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.common import ensure_initialized, get_project_root
from gzkit.core.domain.identifiers import SLUG_BODY, AdrRecordId
from gzkit.core.exceptions import PolicyBreachError, ResourceNotFoundError, ValidationError
from gzkit.executables import resolve_argv
from gzkit.ledger import Ledger
from gzkit.models.catalog import CATALOG_FILES, load_catalog
from gzkit.models.decision import (
    Edition,
    edition_path,
    editions_of,
    next_number,
    read_editions,
    render,
    split,
    write_edition,
)
from gzkit.models.decision_ledger import (
    DecisionLedgerError,
    EditionApproval,
    Retirement,
    book_edition_approval,
    book_retirement,
    decision_state,
)
from gzkit.registries import registry_path
from gzkit.templates import render_template

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

_NEW_RECOVER = 'Nothing was written; re-run `uv run gz adr new --title "<title>" --slug <slug>`.'


def _today() -> str:
    return datetime.now(UTC).date().isoformat()


def _emit(*, as_json: bool, payload: object, text: str) -> None:
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(payload if as_json else text)


def _editions(root: Path, decision: str) -> list[Edition]:
    held = editions_of(root, decision)
    if not held:
        msg = (
            f"{decision!r} names no ADR under docs/design/decisions/. Name a decision by its "
            "ADR-nnnn-<slug> id or ADR-nnnn short form; `uv run gz adr new` writes a new one."
        )
        raise ResourceNotFoundError(msg)
    return held


def adr_new_cmd(*, title: str, slug: str, as_json: bool) -> None:
    """Write a proposed classic ADR's first edition from the template, taking the next number.

    Raises:
        ValidationError: The title is empty or the slug is not a record slug.

    """
    ensure_initialized()
    root = get_project_root()
    if not title.strip():
        msg = "A decision needs a title. " + _NEW_RECOVER
        raise ValidationError(msg)
    if not re.fullmatch(SLUG_BODY, slug):
        msg = f"--slug {slug!r} is not a slug: lowercase words joined by hyphens, opening with a "
        raise ValidationError(msg + "letter (requirements model § 13.2). " + _NEW_RECOVER)
    number = next_number(root)
    decision = AdrRecordId(number=number, slug=slug)
    path = edition_path(number, 1, slug)
    text = render_template(
        "decision", id=decision.text, title=title.strip(), short=decision.short, date=_today()
    )
    write_edition(root, path, text)
    _emit(
        as_json=as_json,
        payload={"decision": decision.text, "edition": f"{decision.short}-001", "path": path},
        text=f"Wrote {decision.text}, proposed, edition 001: {path}. Fill in its sections, "
        f"commit it, and put it to the operator: `uv run gz adr approve {decision.short} "
        "--edition 001`.",
    )


def adr_revise_cmd(*, decision: str, as_json: bool) -> None:
    """Write the next edition of a decision for an editorial change, from its newest edition.

    Raises:
        PolicyBreachError: The decision is Retired; nothing is written.

    """
    config = ensure_initialized()
    root = get_project_root()
    held = _editions(root, decision)
    newest = held[-1]
    if decision_state(Ledger(root / config.paths.ledger), newest.decision).state == "Retired":
        msg = (
            f"{newest.decision} is Retired, so it takes no new edition. A different choice is "
            'a new ADR: `uv run gz adr new --title "<title>" --slug <slug>`.'
        )
        raise PolicyBreachError(msg)
    edition = newest.edition + 1
    fields = {**newest.fields, "revision": str(edition), "revision_date": _today()}
    path = edition_path(newest.number, edition, newest.slug)
    write_edition(root, path, render(fields, newest.body))
    reference = f"{newest.short}-{edition:03d}"
    _emit(
        as_json=as_json,
        payload={"decision": newest.decision, "edition": reference, "path": path},
        text=f"Wrote {reference}, an editorial edition of {newest.decision}: {path}. A materially "
        "different choice is a new ADR, not an edition (the classic ADR rulings of 2026-11-08).",
    )


def _git(root: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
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
        msg = f"git could not run ({exc}); an approval names the committed edition. Re-run."
        raise PolicyBreachError(msg) from exc


def _committed(root: Path, path: str) -> str:
    """Return the commit an edition's file stands at: committed, and unchanged since.

    Returns:
        The full id of the last commit that touched the file.

    Raises:
        PolicyBreachError: The file is not committed as it stands; nothing is booked.

    """
    tracked = _git(root, ["ls-files", "--error-unmatch", "--", path])
    changed = _git(root, ["status", "--porcelain", "--", path]).stdout.strip()
    if tracked.returncode != 0 or changed:
        msg = (
            f"{path} is not committed as it stands. The operator approves an identified, "
            "committed edition (the classic ADR rulings of 2026-11-08, Approval): commit it, "
            "then re-run."
        )
        raise PolicyBreachError(msg)
    return _git(root, ["log", "-1", "--format=%H", "--", path]).stdout.strip()


def _set_fields(root: Path, edition: Edition, updates: dict[str, str]) -> None:
    text = (root / edition.path).read_text(encoding="utf-8")
    parts = split(text)
    if parts is None:
        msg = f"{edition.path}'s frontmatter cannot be read; its fields were not written."
        raise OSError(msg)
    fields, body = parts
    write_edition(root, edition.path, render({**fields, **updates}, body))


def _write_mirror(root: Path, ledger: Ledger, decision: str) -> str:
    """Write a decision's frontmatter from the ledger: approval fields, then retirement's.

    Returns:
        The state the ledger holds.

    """
    reading = decision_state(ledger, decision)
    held = editions_of(root, decision)
    for edition in held:
        if edition.field("state") != reading.state:
            _set_fields(root, edition, {"state": reading.state})
    held = editions_of(root, decision)
    if reading.approval is not None:
        approval = reading.approval
        approved = next(e for e in held if e.reference == approval.edition)
        first_date = approved.field("decision_date") or approval.ts[:10]
        _set_fields(
            root,
            approved,
            {
                "state": reading.state,
                "decision_date": first_date,
                "approved_by": approval.attestor,
                "approved_revision": str(approved.edition),
                "approval_ref": f"adr_edition_approved@{approval.ts}",
            },
        )
    if reading.retirement is not None:
        retirement = reading.retirement
        _set_fields(
            root,
            editions_of(root, decision)[-1],
            {
                "state": "Retired",
                "retired_date": retirement.ts[:10],
                "retired_reason": retirement.reason,
                "replaced_by": retirement.replaced_by or "null",
            },
        )
    return reading.state


def _booked_but_unwritten(verb: str, decision: str, exc: Exception) -> PolicyBreachError:
    msg = (
        f"The {verb} is booked on the ledger, the record; the edition's frontmatter, its "
        f"mirror, was not written ({exc}). Write it with `uv run gz adr {verb} {decision} "
        "--resume`."
    )
    return PolicyBreachError(msg)


def _resume(decision: str, *, as_json: bool) -> None:
    config = ensure_initialized()
    root = get_project_root()
    full = _editions(root, decision)[-1].decision
    state = _write_mirror(root, Ledger(root / config.paths.ledger), full)
    _emit(
        as_json=as_json,
        payload={"decision": full, "state": state},
        text=f"Wrote {full}'s frontmatter from the ledger: {state}. Nothing was booked.",
    )


def _refuse_resume_flags(flags: Mapping[str, object], *, resume: bool) -> bool:
    if resume and any(value is not None for value in flags.values()):
        msg = "--resume takes no other flag; re-run with the decision alone."
        raise ValidationError(msg)
    return resume


def _require(verb: str, flags: Mapping[str, object]) -> None:
    if missing := [flag for flag, value in flags.items() if value is None]:
        msg = f"`gz adr {verb}` needs {', '.join(missing)}; nothing was booked. Re-run with them."
        raise ValidationError(msg)


def adr_approve_cmd(
    *,
    decision: str,
    edition: str | None,
    attestor: str | None,
    operator_text: str | None,
    resume: bool,
    as_json: bool,
) -> None:
    """Book the operator's approval of one committed edition, then write its fields.

    Raises:
        ResourceNotFoundError: The decision or the edition is not on disk; nothing is booked.
        PolicyBreachError: The edition is uncommitted, the decision Retired, the words empty,
            or the frontmatter write failed after the booking.

    """
    flags = {"--edition": edition, "--attestor": attestor, "--operator-text": operator_text}
    if _refuse_resume_flags(flags, resume=resume):
        _resume(decision, as_json=as_json)
        return
    _require("approve", flags)
    config = ensure_initialized()
    root = get_project_root()
    held = _editions(root, decision)
    wanted = f"{held[0].short}-{int(str(edition)):03d}" if str(edition).isdigit() else edition
    target = next((e for e in held if e.reference == wanted), None)
    if target is None:
        msg = f"{held[0].decision} has no edition {edition!r}; its editions: "
        raise ResourceNotFoundError(msg + ", ".join(e.reference for e in held) + ".")
    asked = EditionApproval(
        target.decision,
        target.reference,
        target.path,
        _committed(root, target.path),
        target.body_sha256,
        str(attestor),
        str(operator_text),
    )
    ledger = Ledger(root / config.paths.ledger)
    try:
        booked = book_edition_approval(
            ledger, lambda _r: asked, then=lambda _e: _write_mirror(root, ledger, asked.decision)
        )
    except DecisionLedgerError as exc:
        msg = f"{exc} Nothing was booked."
        raise PolicyBreachError(msg) from exc
    except OSError as exc:
        unwritten = _booked_but_unwritten("approve", asked.decision, exc)
        raise unwritten from exc
    _emit(
        as_json=as_json,
        payload=booked.model_dump(),
        text=f"Approved {asked.edition} of {asked.decision} at {asked.commit[:12]}: Current.",
    )


def _standing(root: Path, decision: str | None) -> str | None:
    if decision is None:
        return None
    return _editions(root, decision)[-1].decision


def adr_retire_cmd(
    *,
    decision: str,
    reason: str | None,
    replaced_by: str | None,
    attestor: str | None,
    operator_text: str | None,
    resume: bool,
    as_json: bool,
) -> None:
    """Book a decision's retirement with its reason and replacement, then write its fields.

    The decision and its replacement are resolved on disk first; an unknown one exits 1.

    Raises:
        PolicyBreachError: The decision is already Retired, the words are empty, or the
            frontmatter write failed after the booking.

    """
    flags = {"--reason": reason, "--attestor": attestor, "--operator-text": operator_text}
    if _refuse_resume_flags({**flags, "--replaced-by": replaced_by}, resume=resume):
        _resume(decision, as_json=as_json)
        return
    _require("retire", flags)
    config = ensure_initialized()
    root = get_project_root()
    full = _editions(root, decision)[-1].decision
    asked = Retirement(
        full, str(reason), _standing(root, replaced_by), str(attestor), str(operator_text)
    )
    ledger = Ledger(root / config.paths.ledger)
    try:
        booked = book_retirement(
            ledger, lambda _r: asked, then=lambda _e: _write_mirror(root, ledger, full)
        )
    except DecisionLedgerError as exc:
        msg = f"{exc} Nothing was booked."
        raise PolicyBreachError(msg) from exc
    except OSError as exc:
        unwritten = _booked_but_unwritten("retire", full, exc)
        raise unwritten from exc
    replaced = f", replaced by {asked.replaced_by}" if asked.replaced_by is not None else ""
    _emit(as_json=as_json, payload=booked.model_dump(), text=f"Retired {full}{replaced}.")


def _asrs(root: Path, decision: Edition) -> list[str]:
    """Return the significant catalog REQs whose `decided_by` names the decision."""
    if not registry_path(root, CATALOG_FILES["reqs"]).is_file():
        return []
    names = {decision.decision, decision.short}
    return [
        req.id
        for req in load_catalog(root).catalog_reqs()
        if req.significant and req.decided_by in names
    ]


def adr_show_cmd(*, decision: str, as_json: bool) -> None:
    """Show a decision: its state from the ledger, its editions, and the ASRs it decides."""
    config = ensure_initialized()
    root = get_project_root()
    held = _editions(root, decision)
    newest = held[-1]
    reading = decision_state(Ledger(root / config.paths.ledger), newest.decision)
    asrs = _asrs(root, newest)
    payload: dict[str, Any] = {
        "decision": newest.decision,
        "title": newest.field("title"),
        "state": reading.state,
        "approved_edition": reading.approval.edition if reading.approval else None,
        "editions": [{"edition": e.reference, "path": e.path} for e in held],
        "asrs": asrs,
    }
    if reading.retirement is not None:
        payload["retired"] = {
            "reason": reading.retirement.reason,
            "replaced_by": reading.retirement.replaced_by,
        }
    lines = [
        f"{newest.decision}: {newest.field('title')}",
        f"  state: {reading.state}"
        + (f" (edition {payload['approved_edition']} approved)" if reading.approval else ""),
        "  editions: " + ", ".join(e.reference for e in held),
        "  decides: " + (", ".join(asrs) if asrs else "no ASR names it in decided_by"),
    ]
    if reading.retirement is not None:
        lines.append(f"  retired: {reading.retirement.reason}")
    _emit(as_json=as_json, payload=payload, text="\n".join(lines))


def all_decisions(root: Path) -> list[str]:
    """Return every classic ADR's decision id on disk, in number order."""
    return list(dict.fromkeys(e.decision for e in read_editions(root)))
