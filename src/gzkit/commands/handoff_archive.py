"""gz handoff archive — operator surface over the retention runtime.

Thin adapter over :mod:`gzkit.handoff_archive` (ADR-0.0.65 § Decision #3,
OBPI-0.0.65-05). NO domain logic lives here: the command parses ``--older-than``,
calls the runtime plan/execute functions, and renders human or ``--json`` output.
``--dry-run`` computes the plan and mutates nothing.

@covers ADR-0.0.65 (OBPI-0.0.65-05)
"""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from gzkit.cli.helpers.durations import parse_older_than_days
from gzkit.commands.common import GzCliError, console, get_project_root
from gzkit.core.exceptions import PolicyBreachError
from gzkit.handoff_archive import (
    ArchivePlan,
    ArchiveResult,
    HandoffArchiveError,
    execute_archive,
    plan_archive,
    plan_archive_one,
)

_SKIP_LABELS: tuple[str, ...] = (
    "skipped_locked",
    "skipped_chained",
    "skipped_recent",
    "skipped_undatable",
    "skipped_conflict",
)


def _parse_older_than(raw: str) -> int:
    """Parse an ``--older-than`` duration like ``30d`` or ``30`` into a day count.

    Delegates to the shared grammar in :mod:`gzkit.cli.helpers.durations` so this
    verb and ``gz arb archive`` cannot drift into accepting different values under
    the same flag name (GHI #594). Retained as a named local so this module's call
    sites and tests keep their existing shape.

    Returns:
        The number of days.

    """
    return parse_older_than_days(raw)


def _payload(plan: ArchivePlan, result: ArchiveResult | None, *, dry_run: bool) -> dict[str, Any]:
    payload: dict[str, Any] = {"dry_run": dry_run}
    payload.update({label: getattr(plan, label) for label in _SKIP_LABELS})
    if dry_run:
        payload["would_move"] = plan.eligible
    else:
        payload["moved"] = result.moved if result is not None else []
        # merge any race-time conflict (dest appeared after planning) into the
        # plan-time conflict bucket so the outcome is never silent.
        if result is not None and result.skipped_conflict:
            payload["skipped_conflict"] = [*plan.skipped_conflict, *result.skipped_conflict]
    return payload


def _kept_message(handoff: str, payload: dict[str, Any]) -> str:
    """Name why the named handoff was not moved, and what the operator does next (299).

    The plan checks the lock guard before the destination, so a named handoff in
    ``skipped_locked`` was kept by the lock; one in no skipped list was gone from
    ``.gzkit/handoffs/`` when the move ran.

    Returns:
        The refusal: a lock-coupled handoff is cited by a booked release on the append-only
        ledger, so nothing lifts its guard and it is recorded instead; an occupied
        destination clears when the archive's same-name file is moved; a handoff gone
        before the move is named as gone.

    """
    if payload["skipped_locked"]:
        return (
            f"{handoff} was not moved: it is lock-coupled, cited by a booked "
            "obpi_lock_released row, and nothing lifts that guard, since the ledger is "
            "append-only (RP-12 rulings 291 and 299). It stays in .gzkit/handoffs/; if a "
            "check refuses it, record it on the contract's list of discrepancies."
        )
    if not payload["skipped_conflict"]:
        return (
            f"{handoff} was not moved: it was no longer in .gzkit/handoffs/ when the move "
            "ran, so no guard kept it. Read `uv run gz handoff list`, then re-run on the "
            "handoff it shows."
        )
    return (
        f"{handoff} was not moved: its archive destination is occupied by a same-name file, "
        "as the plan's skipped_conflict list names. Move or remove the archive's same-name "
        "file, then re-run."
    )


def _render(payload: dict[str, Any], *, dry_run: bool) -> None:
    key, verb = ("would_move", "would move") if dry_run else ("moved", "moved")
    entries = payload[key]
    console.print(f"{verb}: {len(entries)}")
    for rel in entries:
        console.print(f"  {rel}")
    for label in _SKIP_LABELS:
        skipped = payload.get(label, [])
        if skipped:
            console.print(f"SKIPPED ({label.removeprefix('skipped_')}): {len(skipped)}")
            for rel in skipped:
                console.print(f"  {rel}")


def handoff_archive_cmd(
    *,
    older_than: str | None = None,
    handoff: str | None = None,
    dry_run: bool = False,
    as_json: bool = False,
    base_path: Path = Path(),
    now: datetime | None = None,
) -> None:
    """Archive handoffs older than ``--older-than``, or one ``--handoff`` (move-not-delete).

    ``--handoff`` moves one named handoff aside, a chained one too (RP-12 rulings 291, 292);
    ``--older-than`` moves every handoff past the age threshold (REQ-01..05). ``--dry-run``
    reports the would-move set and mutates nothing. ``now`` is injectable so age
    classification can be asserted deterministically; the CLI path leaves it ``None``.

    Raises:
        GzCliError: *handoff* names no handoff in the canonical store, or neither or both
            of *older_than* and *handoff* is given.
        PolicyBreachError: The handoff *handoff* names is not moved, a guard keeping it (exit
            3); under ``--json`` the payload is still printed whole on stdout first.

    """
    root = get_project_root() if base_path == Path() else base_path
    if (older_than is None) == (handoff is None):
        msg = "Name exactly one of --older-than or --handoff."
        raise GzCliError(msg)
    if handoff is not None:
        try:
            plan = plan_archive_one(base_path=root, handoff=handoff)
        except HandoffArchiveError as exc:
            raise GzCliError(str(exc)) from exc
    else:
        days = _parse_older_than(older_than or "")
        resolved_now = now if now is not None else datetime.now(UTC)
        plan = plan_archive(base_path=root, older_than_days=days, now=resolved_now)
    result = None if dry_run else execute_archive(plan, base_path=root)
    payload = _payload(plan, result, dry_run=dry_run)
    if as_json:
        print(json.dumps(payload, indent=2))  # noqa: T201
    else:
        _render(payload, dry_run=dry_run)
    moved = payload["would_move"] if dry_run else payload["moved"]
    if handoff is not None and not moved:
        # The one act the operator named was not done (RP-12 ruling 292): a policy refusal,
        # reported on stderr by the CLI's boundary, so --json's stdout stays one payload.
        raise PolicyBreachError(_kept_message(handoff, payload))
