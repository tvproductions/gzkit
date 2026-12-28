#!/usr/bin/env python3
"""Session-start orientation digest (GHI #326, SPEC-uplift CAP-13).

Aggregates the session-relevant state sections into a markdown digest
for SessionStart hook context injection. Honors the gz-session-handoff
freshness windows (Fresh / Slightly-Stale / Stale / Very-Stale). The
active campaign (Magna Carta — operator ruling, 2026-06-10) is surfaced
first: it is the one canonical plan and rules every session.

Sources are tolerant: missing inputs degrade into "(no data)" lines so a
SessionStart hook never fails the boot. Stdlib + git + gh + `gz` read verbs at
module level; gzkit is imported only inside guarded collectors that degrade to
"(no data)" when it cannot be imported.

The `gz` dependency is deliberate and narrow: OBPI counts are resolved through
`gz adr status --json`, never recomputed here. Re-deriving a count the CLI
already computes would stand up a second count authority in a boot hook, which
is the drift class this script exists to surface, automated. One authority, read
out-of-process, degrading to silence when unavailable.
"""

import contextlib
import io
import json
import os
import re
import subprocess
import sys
from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent

# Bare ADR ids only — the slug-bearing form is matched by prefix on the CLI side.
_ADR_REF_RE = re.compile(r"\bADR-\d+\.\d+\.\d+\b")
# Which plan governs is read from `data/active_campaign.json`, never parsed out
# of a plan's `Status:` prose — see `collect_campaign`.
# One `gz adr status` per ADR named in the sequencing line. Three keeps the added
# boot cost near 3.6s at ~1.2s each (measured 2026-11-20, after GHI #1334 batched
# the drilldown's `gh` reads; it was ~21s before and timed out); raising it raises
# session-start latency linearly, so it is a budget, not a formality.
CAMPAIGN_ADR_REF_LIMIT = 3
ADR_STATUS_TIMEOUT_SEC = 15
# Commits named individually in the account before it summarizes the remainder.
# The count above it is always the true total, and the overflow is stated rather
# than dropped. Three since 2026-11-28 (was ten): the orientation was over its
# budget, and the position block it gained that day carries the drydock's state,
# so the subjects `git log` already gives were the cut (AGENTS.md § Behavior Rules,
# compress before growth).
ACCOUNT_COMMIT_LIMIT = 3

SECTION_HEADINGS: tuple[str, ...] = (
    # CONDITIONAL — emitted only when gzkit imports and the position reads a fact.
    "Position (computed from the record)",
    "Active campaign — Magna Carta",
    "Git remote state",
    # CONDITIONAL — emitted only when a declared hook is not installed (GHI #1330).
    "Hooks not delivered",
    "Most-recent handoff",
    # CONDITIONAL — emitted only when an AUTHORED handoff exists to anchor on.
    "Account since the last authored handoff",
    # CONDITIONAL — emitted only when unprocessed floor bookmarks exist. Every
    # other entry here is unconditional; do not assert this one's presence
    # against an arbitrary corpus.
    "Session-exit bookmarks awaiting sensemaking",
    "Open session-handoff GHIs",
    "Active OBPI claims",
    "Active ADR pipeline state",
    # CONDITIONAL — emitted only when a chore is due or overdue (GHI #936).
    "Chores due or overdue",
    # CONDITIONAL — emitted only when an MX hardening guard found something (GHI #1257).
    "MX hangar",
    # CONDITIONAL — emitted only when a guard canary awaits operator review (GHI #1154).
    "Guard canaries awaiting operator review",
    "Skill-awareness re-injection",
)

# `gz chores status --json` reads every chore's band in about a second; the band
# is computed there and only rendered here. Chores named individually in the
# announcement before it summarizes the remainder — the count is always the true
# total and the overflow is stated, as with ACCOUNT_COMMIT_LIMIT.
CHORE_STATUS_TIMEOUT_SEC = 15
CHORE_ANNOUNCE_LIMIT = 3
# Unreviewed guard canaries named before the announcement summarizes the rest.
CANARY_ANNOUNCE_LIMIT = 10

REMOTE_FETCH_TIMEOUT_SEC = 8
REMOTE_QUERY_TIMEOUT_SEC = 4

# The orientation measures its own size at render, because running it reaps locks
# and appends ledger rows, so the budget validator cannot (operator ruling A,
# 2026-10-18, GHI #1249). The budget lives in the budget file; this is the floor
# used only when that file is absent or unreadable.
BUDGET_FILE = Path("data") / "instructions_files_budget.json"
SESSION_START_BUDGET_FALLBACK = 4000

# Pointers, not restatement (drydock RO-1 act a): the rulings themselves live in
# the plan and in `gz-obpi-pipeline`, which carries them verbatim.
CAMPAIGN_AUTHORITY_NOTE = (
    "The campaign rules the sequencing (operator rulings, 2026-06-10): work the "
    "topmost unchecked item whose gate is met, through its governed path. "
    "Handoffs and triage advise; the campaign governs what is pulled next."
)

POST_COMPACTION_NOTE = (
    "Below 50% context, re-read AGENTS.md § Behavior Rules and the active OBPI brief."
)

# While the drydock's page stands in for AGENTS.md, session start names that page.
DRYDOCK_PAGE = "AGENTS.override.md"
DRYDOCK_NOTE = f"Below 50% context, re-read {DRYDOCK_PAGE}."

# The agent picks skills on its own; the flow guide helps only if it is named at
# the moment of choosing (GHI #1106).
SKILL_SELECTION_NOTE = "When no skill clearly matches, or two look alike, consult `gz-how` first."


def collect_campaign(repo_root: Path) -> dict[str, Any] | None:
    """Read the ACTIVE campaign plan named by the registry and extract its state.

    ``data/active_campaign.json`` is the authority (operator ruling 2026-08-16 —
    execution reads state from JSON, never from prose). This function previously
    recovered the governing plan by regex over each plan's ``Status:`` line,
    which put a second copy of that pattern in a boot hook: the drift class the
    module docstring says this script exists to surface, reproduced by the
    script itself.

    Reading it costs no gzkit import — ``json`` is stdlib — so the campaign
    still resolves when the package is broken, which is the property that made
    the shared-implementation fix unavailable while the discriminator was a
    regex. Returns ``None`` when the registry is missing, unreadable, or names a
    file that is gone; orientation must never crash the boot hook.

    Returns:
        Dict of the plan's repo-relative path, done/total checkbox counts, first three unchecked
        items, topmost marker text, workflow-fronts text and ADR refs; None when the registry is
        missing, unreadable or invalid, or the named plan file is absent or unreadable.

    """
    registry = repo_root / "data" / "active_campaign.json"
    try:
        # errors="replace" for the same reason the plan itself is read that way:
        # a bare encoding="utf-8" raises UnicodeDecodeError -- a ValueError, so
        # `except OSError` misses it and the boot hook dies (GHI #688).
        declared = json.loads(registry.read_text(encoding="utf-8", errors="replace"))["active"]
        if not isinstance(declared, str) or not declared.strip():
            return None
        path = (repo_root / declared).resolve()
        path.relative_to(repo_root.resolve())
    except OSError, ValueError, KeyError, TypeError:
        return None
    if path.is_file():
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None
        unchecked = re.findall(r"^- \[ \] (.+?)$", text, re.MULTILINE)
        done = len(re.findall(r"^- \[[xX~]\] ", text, re.MULTILINE))
        # The ratified pull-order lives in a machine-readable marker, not in
        # document order: prose amendments reorder the spine (e.g. B.1 reopens
        # behind ADR-0.0.73), so the first unchecked checkbox is NOT what is
        # pulled next. When the marker is present it is authoritative; absent,
        # the renderer falls back to document order with an honest caveat.
        topmost = re.search(r"^>?\s*\*\*Topmost \(sequenced\):\*\*\s*(.+?)\s*$", text, re.MULTILINE)
        topmost_text = topmost.group(1).strip() if topmost else None
        # Narrative only: the registry chooses the campaign; ledger/GitHub
        # reads still establish progress. Keep this bounded projection aligned
        # with gzkit.commands.status._read_workflow_fronts without importing
        # gzkit into the boot hook.
        fronts = re.search(
            r"^## Workflow fronts[ \t]*\r?\n(.*?)(?=^ {0,3}#{1,2}(?:[ \t]|\r?$)|\Z)",
            text,
            re.MULTILINE | re.DOTALL,
        )
        return {
            "path": str(path.relative_to(repo_root.resolve())).replace(os.sep, "/"),
            "done": done,
            "total": done + len(unchecked),
            "next_items": [item.strip() for item in unchecked[:3]],
            "topmost": topmost_text,
            "workflow_fronts": fronts.group(1).strip() if fronts else None,
            # Refs only — resolution is a subprocess and belongs in
            # `collect_state`, so this parser stays filesystem-only and cheap.
            "adr_refs": _campaign_adr_refs(topmost_text),
        }
    return None


def collect_live_adr_counts(adr_ids: list[str]) -> list[dict[str, Any]]:
    """Resolve each ADR's OBPI count from the governed read, never from prose.

    The campaign plan hand-carries counts like ``ADR-0.34.0`` *2/5* in text that
    :func:`render` quotes verbatim, so a completed OBPI staled the top of every
    session until an operator ruling cleared it — twice on the same line inside
    four days. The prose is left untouched (operator-ratified canon; a banner
    silently disagreeing with the document it quotes would be the worse defect)
    and Layer-2 truth is rendered beside it.

    One subprocess per ADR, bounded by ``CAMPAIGN_ADR_REF_LIMIT``. The batch
    alternative was measured and rejected: ``gz status --json`` walks every ADR
    (~9.6s when this was written; ~4.9s on 2026-11-20), while a single
    ``gz adr status`` is ~1.2s (2026-11-20). That figure is a dated record, not a
    budget: before GHI #1334 batched its ``gh`` reads, ``gz adr status`` on the
    campaign ADR took ~21s, past ``ADR_STATUS_TIMEOUT_SEC``, and this line was
    silently dropped at every session start for about a month.

    Every failure shape — missing binary, timeout, non-zero exit, unparseable or
    unexpected JSON — drops that ADR from the result. A boot hook must never
    crash the session, and an absent count must never be rendered as a real one.

    Returns:
        One dict per ADR whose status resolved (adr id, completed and total OBPI counts, lifecycle);
        ADRs whose lookup failed in any way are omitted.

    """
    resolved: list[dict[str, Any]] = []
    for adr_id in adr_ids:
        try:
            proc = subprocess.run(  # noqa: S603 — uv argv this script builds
                ["uv", "run", "gz", "adr", "status", adr_id, "--json"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=ADR_STATUS_TIMEOUT_SEC,
                check=False,
            )
        except FileNotFoundError, subprocess.SubprocessError:
            continue
        if proc.returncode != 0:
            continue
        try:
            payload = json.loads(proc.stdout)
        except ValueError:
            continue
        summary = payload.get("obpi_summary") if isinstance(payload, dict) else None
        if not isinstance(summary, dict):
            continue
        resolved.append(
            {
                "adr": adr_id,
                "completed": summary.get("completed", 0),
                "total": summary.get("total", 0),
                "lifecycle": payload.get("lifecycle_status"),
            }
        )
    return resolved


def _campaign_adr_refs(topmost: str | None, limit: int = CAMPAIGN_ADR_REF_LIMIT) -> list[str]:
    """Bare ADR ids named in the sequencing line, de-duplicated, order preserved.

    Scoped to the topmost line rather than the whole plan on purpose: that line
    is what governs what is pulled next, and it bounds the subprocess count to
    something a boot hook can afford. ``dict`` rather than ``set`` because the
    order is the sequencing order, and truncation must drop the tail, not an
    arbitrary member.

    Returns:
        The distinct ADR ids in first-seen order, capped at ``limit``; empty when ``topmost`` is
        None or empty.

    """
    if topmost in {None, ""}:
        return []
    ordered: dict[str, None] = {}
    for ref in _ADR_REF_RE.findall(topmost):
        ordered.setdefault(ref, None)
    return list(ordered)[:limit]


CAMPAIGN_TOPMOST_HEAD_CHARS = 160
CAMPAIGN_CHECKBOX_HEAD_CHARS = 48
_CAMPAIGN_FRONT_NAME_RE = re.compile(r"^- \*\*(.+?)\*\*", re.MULTILINE)


def _campaign_head(text: str, limit: int = CAMPAIGN_TOPMOST_HEAD_CHARS) -> str:
    """Return the first sentence of ``text``, or its first ``limit`` characters.

    The orientation points at the plan; it does not reproduce it. A Topmost
    line or checkbox is amendment history, and its head is enough to name the
    item a session is oriented to (GHI #1242).

    Returns:
        The first sentence when it ends within ``limit`` characters, else the whole
        whitespace-collapsed text if it fits, else its first ``limit`` characters followed by an
        ellipsis.

    """
    flat = " ".join(text.split())
    end = flat.find(". ")
    if 0 <= end < limit:
        return flat[: end + 1]
    if len(flat) <= limit:
        return flat
    return flat[:limit].rstrip() + " …"


def _campaign_front_names(fronts: str | None) -> list[str]:
    """Return the bold front names from a ``## Workflow fronts`` section body."""
    return _CAMPAIGN_FRONT_NAME_RE.findall(fronts or "")


def classify_freshness(now: datetime, ts: datetime) -> str:
    """Map handoff age onto the gz-session-handoff bucket vocabulary."""
    age = now - ts
    if age < timedelta(hours=24):
        return "Fresh"
    if age < timedelta(hours=72):
        return "Slightly-Stale"
    if age < timedelta(days=7):
        return "Stale"
    return "Very-Stale"


def parse_frontmatter_timestamp(text: str) -> datetime | None:
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if match is None:
        return None
    fm = match.group(1)
    ts_match = re.search(r"^timestamp:\s*['\"]?([^'\"\n]+?)['\"]?\s*$", fm, re.MULTILINE)
    if ts_match is None:
        return None
    raw = ts_match.group(1).strip()
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed


def parse_frontmatter_agent(text: str) -> str | None:
    """Return the frontmatter ``agent`` value, or None.

    The writer identity is what distinguishes a mechanical floor bookmark from an
    authored handoff. ``mode`` cannot: both are ``CHECKPOINT`` once an operator
    authors a mid-flight checkpoint, so a mode test would discard the authored
    document (GHI #758).

    Returns:
        The stripped ``agent`` value, or None when there is no frontmatter block or no ``agent:``
        line in it.

    """
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if match is None:
        return None
    agent_match = re.search(r"^agent:\s*['\"]?([^'\"\n]+?)['\"]?\s*$", match.group(1), re.MULTILINE)
    return agent_match.group(1).strip() if agent_match else None


def floor_bookmark_agent() -> str | None:
    """Return the exit beat's writer identity, or None when gzkit is unavailable.

    Read from `gzkit.session_exit` rather than restated, so this script and the
    resume gate cannot come to disagree about what a floor bookmark is — the
    second-copy failure GHI #758's fix existed to avoid.

    Guarded like the lock-reaping block below: this module is stdlib-only by
    design and must render orientation even when the package will not import. A
    None here degrades to the pre-GHI-#758 behavior (pure newest-first), which is
    the honest fallback — never a hardcoded duplicate of the identity.

    Returns:
        ``gzkit.handoff_selection.FLOOR_BOOKMARK_AGENT``, or None when the import fails.

    """
    try:
        from gzkit.handoff_selection import FLOOR_BOOKMARK_AGENT
    except Exception:
        return None
    return FLOOR_BOOKMARK_AGENT


def handoff_delta_rule() -> tuple[str, Callable[[str | None], str]] | None:
    """Return `(exclusion pathspec, commits_since_range)`, or None without gzkit.

    Imported for the same reason as the writer identity above, and guarded the
    same way: this script must render orientation even when the package will not
    import. The honest degradation is to render NO account rather than to restate
    the rule locally — a local copy is precisely the drift the shared module
    exists to prevent, and it would be invisible until the two answers disagreed.

    Composes with `_scan_handoffs`, which already returns None on the same
    condition, so a gzkit that will not import drops the account section whole
    rather than rendering half of one.

    Returns:
        Tuple of ``HANDOFF_PATHSPEC_EXCLUDE`` and ``commits_since_range`` from
        ``gzkit.handoff_selection``, or None when the import fails.

    """
    try:
        from gzkit.handoff_selection import HANDOFF_PATHSPEC_EXCLUDE, commits_since_range
    except Exception:
        return None
    return HANDOFF_PATHSPEC_EXCLUDE, commits_since_range


def extract_first_next_step(text: str) -> str | None:
    section = re.search(
        r"^## Immediate Next Steps\s*\n(.*?)(?=^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    if section is None:
        return None
    item = re.search(r"^\s*(?:\d+\.|[-*])\s+(.+?)$", section.group(1), re.MULTILINE)
    return item.group(1).strip() if item else None


def _looks_like_handoff(text: str) -> bool:
    """True only for markdown carrying handoff frontmatter (a ``mode:`` key).

    Excludes non-handoff ``*.md`` that share a handoffs directory — notably
    the generated ``.gzkit/handoffs/AGENTS.md`` subtree-rules file, which has
    no frontmatter and would otherwise win the newest-by-mtime race and be
    surfaced as "the most-recent handoff".

    Discriminates on ``mode``, not ``adr_id`` (GHI #709): ``adr_id`` is optional
    because a handoff carries continuity for any work, so keying discovery to it
    would make ADR-less handoffs invisible to session orientation. ``mode`` is
    required by ``HandoffFrontmatter`` and absent from the AGENTS.md file this
    check exists to exclude.

    Returns:
        True when the text opens with a frontmatter block containing a non-empty ``mode:`` key,
        False otherwise.

    """
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if match is None:
        return False
    return re.search(r"^mode:\s*\S", match.group(1), re.MULTILINE) is not None


def _candidate_handoff_dirs(repo_root: Path) -> list[Path]:
    """The single canonical handoff location — ``.gzkit/handoffs/``.

    Token-block doctrine (ADR-0.0.41 / OBPI-0.0.41-03) names ``.gzkit/handoffs/``
    the canonical store, and OBPI-0.0.65-01 migrated every per-ADR handoff into
    it, so orientation scans that one location.

    Returns:
        A one-element list holding ``<repo_root>/.gzkit/handoffs``.

    """
    return [repo_root / ".gzkit" / "handoffs"]


def collect_handoff(repo_root: Path, now: datetime) -> dict[str, str] | None:
    candidates: list[tuple[datetime, Path, str]] = []
    for handoffs_dir in _candidate_handoff_dirs(repo_root):
        if not handoffs_dir.is_dir():
            continue
        for path in handoffs_dir.glob("*.md"):
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if not _looks_like_handoff(text):
                continue
            ts = parse_frontmatter_timestamp(text)
            if ts is None:
                ts = datetime.fromtimestamp(path.stat().st_mtime, tz=UTC)
            candidates.append((ts, path, text))
    if not candidates:
        return None
    # Rank an AUTHORED handoff above a mechanical floor bookmark (GHI #758). A
    # floor bookmark is written at every session end, so under a plain
    # newest-first max() it always wins — the precaution out-competing the
    # artifact it backs up. Observed 2026-08-05: this function surfaced a
    # 1,765-byte bookmark reading "Unknown to the writer" as "Most-recent
    # handoff" while a 24,877-byte authored handoff sat 48 minutes beneath it.
    #
    # Deprioritize, never drop: a session that crashed or `/clear`ed before
    # authoring leaves nothing else, and covering that is why the exit beat
    # exists. Sorting by (is_authored, ts) keeps recency inside each class.
    floor_agent = floor_bookmark_agent()
    ts, latest, text = max(
        candidates,
        key=lambda candidate: (
            floor_agent is not None and parse_frontmatter_agent(candidate[2]) != floor_agent,
            candidate[0],
        ),
    )
    try:
        rel = str(latest.relative_to(REPO_ROOT))
    except ValueError:
        rel = str(latest)
    result: dict[str, str] = {
        "path": rel.replace(os.sep, "/"),
        "freshness": classify_freshness(now, ts),
    }
    first_action = extract_first_next_step(text)
    if first_action not in {None, ""}:
        result["first_action"] = first_action
    return result


def _scan_handoffs(
    repo_root: Path,
) -> tuple[list[tuple[datetime, Path]], list[tuple[datetime, Path]]] | None:
    """One pass over the handoff corpus, split into (authored, floor bookmarks).

    Shared by the two surfaces that ask "what has happened since the last
    authored handoff" — the bookmark sensemaking section and the account. They
    read ONE scan rather than each running their own, because a disagreement
    between them about which document is the anchor is GHI #758's shadowing
    defect in a second costume: one would report bookmarks as unprocessed while
    the other counted them as already covered, and neither would fail. Pinned by
    a differential test.

    None when the corpus cannot be classified at all — no floor-bookmark
    identity to split on, or no handoffs directory.

    Returns:
        Tuple of (authored handoffs, floor bookmarks), each a list of (timestamp, path); None when
        gzkit is unavailable or the handoffs directory does not exist.

    """
    handoffs_dir = repo_root / ".gzkit" / "handoffs"
    floor_agent = floor_bookmark_agent()
    if floor_agent is None or not handoffs_dir.is_dir():
        return None

    authored: list[tuple[datetime, Path]] = []
    bookmarks: list[tuple[datetime, Path]] = []
    for path in sorted(handoffs_dir.glob("*.md")):
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if not _looks_like_handoff(text):
            continue
        ts = parse_frontmatter_timestamp(text)
        if ts is None:
            ts = datetime.fromtimestamp(path.stat().st_mtime, tz=UTC)
        bucket = bookmarks if parse_frontmatter_agent(text) == floor_agent else authored
        bucket.append((ts, path))
    return authored, bookmarks


def _commits_since_handoff(repo_root: Path, rel_path: str) -> dict[str, object] | None:
    """Commits postdating the handoff, excluding the commit that landed it.

    The anchor rule is IMPORTED, never restated — `gzkit.handoff_selection` owns
    both the range form and the exclusion pathspec, and owns the reason for each
    (GHI #760/#762). This module's own subprocess wrapper and boot-hook timeout
    stay local: what the two readers must share is the question's grammar, not how
    each of them is allowed to spend the session's boot budget.

    None when git cannot answer OR when gzkit will not import — each distinct from
    an empty list, which means git answered and nothing has landed. Collapsing
    them would render an unreachable git as a clean account, which is the answer
    that makes a gap look fine.

    Returns:
        Dict with the landing commit's short sha (``landed``, None when git prints none), up to
        ``ACCOUNT_COMMIT_LIMIT`` commit sha/subject dicts and the total commit count; None when
        gzkit is unavailable or either git query fails.

    """
    rule = handoff_delta_rule()
    if rule is None:
        return None
    pathspec, commits_since_range = rule
    landed = _git_run(
        ["git", "-C", str(repo_root), "log", "-1", "--format=%h", "--", rel_path],
        timeout=REMOTE_QUERY_TIMEOUT_SEC,
    )
    if landed is None or landed.returncode != 0:
        return None
    sha = landed.stdout.strip()
    completed = _git_run(
        [
            "git",
            "-C",
            str(repo_root),
            "log",
            commits_since_range(sha),
            "--format=%h\t%s",
            "--",
            ".",
            pathspec,
        ],
        timeout=REMOTE_QUERY_TIMEOUT_SEC,
    )
    if completed is None or completed.returncode != 0:
        return None
    rows = [line for line in completed.stdout.splitlines() if line.strip()]
    commits: list[dict[str, str]] = []
    for line in rows[:ACCOUNT_COMMIT_LIMIT]:
        short_sha, _, subject = line.partition("\t")
        commits.append({"sha": short_sha.strip(), "subject": subject.strip()})
    return {"landed": sha or None, "commits": commits, "total": len(rows)}


def _events_since(ledger_path: Path, anchor: datetime) -> tuple[list[tuple[str, int]], int]:
    """Ledger events postdating the anchor, counted by type, busiest first.

    Measured from the handoff, not from a fixed clock. The `last 24h` section
    answers a different question and cannot answer this one: an event three hours
    BEFORE the handoff sits inside a 24h window and outside the account, and a
    handoff written four days ago has its whole delta outside the window.

    Returns:
        Tuple of (event type, count) pairs sorted by count descending then type, and the total event
        count; ``([], 0)`` when the ledger is missing or unreadable.

    """
    counts: dict[str, int] = {}
    total = 0
    if not ledger_path.exists():
        return [], 0
    try:
        text = ledger_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return [], 0
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        ts_raw = event.get("timestamp") or event.get("ts")
        if not ts_raw:
            continue
        try:
            ts = datetime.fromisoformat(str(ts_raw).replace("Z", "+00:00"))
        except ValueError:
            continue
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=UTC)
        if ts <= anchor:
            continue
        kind = str(event.get("event") or event.get("event_type") or event.get("type") or "unknown")
        counts[kind] = counts.get(kind, 0) + 1
        total += 1
    return sorted(counts.items(), key=lambda item: (-item[1], item[0])), total


def _tree_is_dirty(repo_root: Path) -> bool | None:
    """Whether uncommitted non-handoff work exists. None when git cannot answer.

    Handoffs are excluded for the reason the exit beat's skip predicate excludes
    them: this session's own staged bookmark is not work the previous handoff
    failed to account for. Same imported pathspec, so the two cannot come to
    disagree about what "the corpus is not the work" means.

    Returns:
        True when non-handoff changes are uncommitted, False when the tree is clean, None when gzkit
        is unavailable or git status fails.

    """
    rule = handoff_delta_rule()
    if rule is None:
        return None
    pathspec, _ = rule
    completed = _git_run(
        [
            "git",
            "-C",
            str(repo_root),
            "status",
            "--porcelain",
            "--",
            ".",
            pathspec,
        ],
        timeout=REMOTE_QUERY_TIMEOUT_SEC,
    )
    if completed is None or completed.returncode != 0:
        return None
    return bool(completed.stdout.strip())


def collect_handoff_account(repo_root: Path, now: datetime) -> dict[str, object] | None:
    """Assemble what has happened since the last authored handoff (GHI #761).

    The operator ruled that SessionStart *"looks for those, looks at ledger, and
    develops a handoff account based on all evidence"*. Half of that shipped: the
    bookmarks are found and flagged. This is the join — bookmarks, ledger, and
    commits resolved against one anchor into one claim: is the handoff still an
    accurate account of the tree, and if not, what is it missing.

    "Since" is measured in each source's own units — a commit range for git, the
    anchor timestamp for the ledger — because those are what each source can
    answer precisely. Nothing here narrates; the account is assembled evidence
    plus a mechanical verdict, and an agent that wants meaning still has to read.

    None when no AUTHORED handoff exists to anchor on. That corpus is already
    covered by the bookmarks section, which is the only record it has.

    Returns:
        Dict describing the anchor handoff, its age, its landing commit, commits and ledger events
        since it, git availability, unprocessed bookmarks, tree dirtiness and the ``current``
        verdict (true only when git answered and every channel is empty and the tree clean); None
        when the scan is unavailable or no authored handoff exists.

    """
    scan = _scan_handoffs(repo_root)
    if scan is None:
        return None
    authored, bookmarks = scan
    if not authored:
        return None

    anchor_ts, anchor_path = max(authored)
    try:
        rel = str(anchor_path.relative_to(repo_root)).replace(os.sep, "/")
    except ValueError:
        rel = str(anchor_path)

    git_side = _commits_since_handoff(repo_root, rel)
    events, events_total = _events_since(repo_root / ".gzkit" / "ledger.jsonl", anchor_ts)
    unprocessed = sum(1 for ts, _ in bookmarks if ts > anchor_ts)
    dirty = _tree_is_dirty(repo_root)

    commits = git_side["commits"] if git_side not in (None, {}) else []
    commits_total = git_side["total"] if git_side not in (None, {}) else 0
    return {
        "anchor": rel,
        "anchor_age": classify_freshness(now, anchor_ts),
        "landed": git_side["landed"] if git_side not in (None, {}) else None,
        "git_unavailable": git_side is None,
        "commits": commits,
        "commits_total": commits_total,
        "events": events,
        "events_total": events_total,
        "bookmarks": unprocessed,
        "dirty": dirty,
        # Every channel must be both readable and empty. An unreachable git or a
        # dirty tree is not a current account — it is an unknown one, and those
        # are the same to a reader deciding whether to trust the anchor.
        "current": (
            git_side is not None
            and commits_total == 0
            and events_total == 0
            and unprocessed == 0
            and dirty is False
        ),
    }


def _render_handoff_account(lines: list[str], payload: object) -> None:
    """Render the account, or nothing when there is no anchor to account from."""
    if not isinstance(payload, dict):
        return
    lines.append("")
    lines.append("## Account since the last authored handoff")
    landed = payload.get("landed")
    anchor_note = f"landed `{landed}`" if landed else "not yet committed"
    age = payload.get("anchor_age", "?")
    lines.append(f"- Anchor: `{payload.get('anchor', '?')}` ({age}, {anchor_note})")

    if payload.get("git_unavailable"):
        lines.append("- Commits since: UNKNOWN — git could not be queried, not verified clean.")
    else:
        total = payload.get("commits_total", 0)
        raw_commits = payload.get("commits")
        commits: Sequence[object] = raw_commits if isinstance(raw_commits, list) else []
        lines.append(f"- Commits since: {total}")
        for commit in commits:
            if isinstance(commit, dict):
                lines.append(f"  - `{commit.get('sha', '?')}` {commit.get('subject', '')}")
        # Never truncate silently — a capped list reads as "this is everything".
        if isinstance(total, int) and total > len(commits):
            lines.append(f"  - … {total - len(commits)} older commit(s) not shown")

    raw_events = payload.get("events")
    events: Sequence[object] = raw_events if isinstance(raw_events, list) else []
    lines.append(f"- Ledger events since: {payload.get('events_total', 0)}")
    for entry in events:
        if isinstance(entry, (list, tuple)) and len(entry) == 2:
            lines.append(f"  - {entry[0]}: {entry[1]}")
    lines.append(f"- Exit bookmarks since: {payload.get('bookmarks', 0)}")
    dirty = payload.get("dirty")
    tree = "UNKNOWN (git unreachable)" if dirty is None else ("dirty" if dirty else "clean")
    lines.append(f"- Working tree (excluding handoffs): {tree}")

    if payload.get("current"):
        lines.append(
            "- VERDICT: the anchor is still current; nothing has landed, "
            "run, or been left uncommitted since."
        )
    else:
        lines.append(
            "- VERDICT: the anchor is NOT a current account; read the delta and fold "
            "it into a successor."
        )


def collect_exit_bookmarks(repo_root: Path, now: datetime) -> dict[str, object] | None:
    """Floor bookmarks written since the last authored handoff, with git status.

    The exit beat books a bookmark at every session end and cannot commit one —
    it fires after the session's last chance to do so. So bookmarks accumulate
    unread and untracked unless something at the NEXT session start looks for
    them. Nothing did: `collect_handoff` surfaces exactly one document, and once
    GHI #758 stopped that being the bookmark, the bookmarks became invisible
    rather than merely misleading. This is the sensemaking half.

    Scoped to bookmarks NEWER than the newest authored handoff. An older one was
    already covered by the authoring that superseded it, so including it would
    grow this section without bound and train the reader to skip it.

    Returns None when there is nothing to say — an empty section is noise every
    session, and this one is only actionable when it has entries.

    Returns:
        Dict of bookmark ``entries`` (path, age, inclusion) newest first and an ``unknown_tracking``
        flag; None when the scan is unavailable or no bookmark postdates the newest authored
        handoff.

    """
    scan = _scan_handoffs(repo_root)
    if scan is None:
        return None
    authored, bookmarks = scan
    newest_authored = max((ts for ts, _ in authored), default=None)

    unprocessed = [
        (ts, path) for ts, path in bookmarks if newest_authored is None or ts > newest_authored
    ]
    if not unprocessed:
        return None

    tracked = _tracked_handoff_paths(repo_root)
    entries: list[dict[str, str]] = []
    for ts, path in sorted(unprocessed, reverse=True):
        # Relative to the repo_root ARGUMENT, not the module-global REPO_ROOT:
        # `_tracked_handoff_paths` runs `git -C repo_root`, whose output is
        # relative to that same root. Using the global happens to agree in
        # production and silently disagrees anywhere else, which would report
        # every bookmark as untracked under any other root.
        try:
            rel = str(path.relative_to(repo_root)).replace(os.sep, "/")
        except ValueError:
            rel = str(path)
        entries.append(
            {
                "path": rel,
                "age": classify_freshness(now, ts),
                # `tracked is None` means the git query failed — reported as
                # unknown rather than assumed clean, because "assume tracked" is
                # the answer that makes a missing file look fine.
                "inclusion": "tracked"
                if tracked is None or rel in tracked
                else "UNTRACKED — needs inclusion",
            }
        )
    return {"entries": entries, "unknown_tracking": tracked is None}


def _tracked_handoff_paths(repo_root: Path) -> set[str] | None:
    """Repo-relative handoff paths git is tracking, or None when git cannot answer.

    None is distinct from empty and both callers must keep it that way: an empty
    set means "git answered, nothing is tracked", while None means "unknown".
    Collapsing them would let a failed query render every bookmark as needing
    inclusion, and a noisy false alarm every session is how a real one stops
    being read.

    Returns:
        The set of non-blank paths ``git ls-files .gzkit/handoffs`` prints, or None when the git
        query fails.

    """
    completed = _git_run(
        ["git", "-C", str(repo_root), "ls-files", ".gzkit/handoffs"],
        timeout=REMOTE_QUERY_TIMEOUT_SEC,
    )
    if completed is None or completed.returncode != 0:
        return None
    return {line.strip() for line in completed.stdout.splitlines() if line.strip()}


def _render_exit_bookmarks(lines: list[str], payload: object) -> None:
    """Render the bookmark sensemaking section, or nothing when there is none."""
    if not isinstance(payload, dict):
        return
    entries = payload.get("entries")
    if not isinstance(entries, list) or not entries:
        return
    lines.append("")
    lines.append("## Session-exit bookmarks awaiting sensemaking")
    lines.append(f"- {len(entries)} mechanical floor bookmark(s) since the last authored handoff:")
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        lines.append(
            f"  - `{entry.get('path', '?')}` ({entry.get('age', '?')}) — "
            f"{entry.get('inclusion', '?')}"
        )
    if payload.get("unknown_tracking"):
        lines.append(
            "- NOTE: git could not be queried, so inclusion status is unverified "
            "rather than clean. Check with `git status --short .gzkit/handoffs/`."
        )
    lines.append(
        "- OFFER THE OPERATOR SENSEMAKING first: fold what is live into a superseding "
        "authored handoff, committing an untracked one with it (GHI #759)."
    )


def _run_gh_json(args: list[str], timeout: int = 30) -> object | None:
    try:
        completed = subprocess.run(  # noqa: S603 — argv this script builds, list form
            args,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError, subprocess.SubprocessError:
        return None
    if completed.returncode != 0 or not completed.stdout.strip():
        return None
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError:
        return None


def collect_session_handoff_ghis() -> list[dict[str, Any]]:
    payload = _run_gh_json(
        [
            "gh",
            "issue",
            "list",
            "--state",
            "open",
            "--label",
            "session-handoff",
            "--limit",
            "20",
            "--json",
            "number,title",
        ]
    )
    if not isinstance(payload, list):
        return []
    return [item for item in payload if isinstance(item, dict)]


def collect_advisement(repo_root: Path, now: datetime, remote_state: object) -> object | None:
    """Build the handoff advisement this digest carries. Never raises.

    The advisement is the one renderer of a resumed handoff
    (``gzkit.session_start``); the orientation hosts it rather than a second hook
    delivering it (drydock RO-1 act a). The divergence measured by
    ``collect_remote_state`` is passed in so the caveat is not probed twice.

    Returns:
        The advisement ``build_advisement`` produced, or None when building it raised.

    """
    try:
        from gzkit.remote_divergence import RemoteDivergence
        from gzkit.session_start import build_advisement

        divergence = None
        if isinstance(remote_state, dict):
            divergence = RemoteDivergence(
                branch=str(remote_state.get("branch") or "?"),
                ahead=int(remote_state.get("ahead") or 0),
                behind=int(remote_state.get("behind") or 0),
            )
        stamp = now.replace(microsecond=0).isoformat().replace("+00:00", "Z")
        advisement = build_advisement(repo_root, now=stamp, divergence=divergence)
    except Exception:
        advisement = None
    return advisement


def _git_run(args: list[str], timeout: int) -> subprocess.CompletedProcess[str] | None:
    """Run a git subprocess; return None on any failure shape (missing git, timeout).

    ``errors="replace"`` is load-bearing, not decoration: a branch name or commit
    subject in cp1252/latin-1 would otherwise raise ``UnicodeDecodeError`` — a
    ``ValueError``, which the guard below does NOT catch — and kill session boot.
    Same class as the file-read side GHI #688 already patched in this module.

    Returns:
        The completed process (any exit code), or None when git is missing or the subprocess fails
        or times out.

    """
    try:
        return subprocess.run(  # noqa: S603 — argv this script builds, list form
            args,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError, subprocess.SubprocessError:
        return None


def collect_remote_state() -> dict[str, Any] | None:
    """Surface git-remote-divergence so SessionStart agents see stale clones.

    Reports `branch`, `ahead`, `behind`, and `is_behind`. The measurement itself
    belongs to `gzkit.remote_divergence`, shared with the SessionStart
    advisement: two probes over one question is the drift that let one renderer
    warn about a stale clone while the other did not (GHI #872). This function
    is the adapter from that model to the banner's dict shape, and nothing more.

    Returns None when git is unavailable, the repo has no `origin` remote, or
    any subprocess fails — orientation must never crash the session-boot hook
    (GHI #338). The `GZKIT_ORIENTATION_NO_FETCH=1` offline escape hatch is
    honoured by the shared probe.

    Returns:
        Dict of branch, ahead, behind and is_behind (zero divergence still returns a dict, with
        is_behind false); None when the probe import fails or the remote state cannot be known.

    """
    try:
        from gzkit.remote_divergence import probe_remote_divergence

        divergence = probe_remote_divergence(REPO_ROOT)
    except Exception:
        return None
    if divergence is None:
        return None
    return {
        "branch": divergence.branch,
        "ahead": divergence.ahead,
        "behind": divergence.behind,
        "is_behind": divergence.is_behind,
    }


def collect_obpi_locks(repo_root: Path) -> list[dict[str, Any]]:
    """Book past-TTL OBPI locks, warn on past-50%-TTL ones, return every held one.

    Mirrors ``gz obpi lock list`` (token-block-discipline.md § Sub-Invariant
    3/4). Expiry is booked and announced, never evicted (operator ruling
    2026-10-18): the canonical reaper books each expired work lock once as
    ``obpi_lock_lease_expired`` and leaves it held, and it is surfaced here with
    ``lease_expired: True``; only the orphan session lock is still reaped. A live
    lock past 50% of its TTL is flagged ``ttl_warning: True`` and logged to the
    ledger (GHI #603) — still surfaced, not touched.

    Guarded end-to-end: any failure (gzkit not importable, ledger I/O error)
    degrades to an empty list so the boot hook never crashes (module docstring
    contract). This is the same boundary-tolerance the MX banner import uses.

    Returns:
        One dict per held lock (obpi id, agent, ttl_warning, plus ``lease_expired`` for expired
        locks); empty when no lock is held or any step raises.

    """
    try:
        from gzkit.ledger import Ledger
        from gzkit.ledger_events import obpi_lock_ttl_warning_event
        from gzkit.lock_manager import list_locks, reap_expired_locks, resolve_agent

        ledger = Ledger(repo_root / ".gzkit" / "ledger.jsonl")
        reap_expired_locks(repo_root, ledger=ledger, reaper_agent=resolve_agent(None))
        held = list_locks(repo_root)
        result = []
        for lock in held:
            if lock.is_expired:
                result.append(
                    {
                        "obpi_id": lock.obpi_id,
                        "agent": lock.agent,
                        "ttl_warning": False,
                        "lease_expired": True,
                    }
                )
                continue
            ttl_warning = lock.elapsed_minutes >= lock.ttl_minutes * 0.5
            if ttl_warning:
                ledger.append(
                    obpi_lock_ttl_warning_event(
                        lock.obpi_id,
                        lock.agent,
                        lock.elapsed_minutes,
                        lock.ttl_minutes,
                    )
                )
            result.append(
                {"obpi_id": lock.obpi_id, "agent": lock.agent, "ttl_warning": ttl_warning}
            )
        return result
    except Exception:
        return []


def collect_adr_pipeline(repo_root: Path) -> list[dict[str, Any]]:
    """Return one entry per OBPI whose pipeline marker says a run is in flight (GHI #1168).

    Reads the active markers under the plans directory: every per-OBPI marker,
    then the legacy single marker, which duplicates the per-OBPI one for the
    same run and is reported once. Each entry carries the stage the run has
    reached and its position inside that stage, which the marker records at
    every boundary the run crosses (GHI #1172); the stage is not the one the
    launch named. What counts as a recorded position is decided by
    ``gzkit.pipeline_position.marker_position``: a kind and a label in text,
    and anything short of that is reported as ``None``. A marker is a Layer-3
    cache of what the ledger records (``docs/governance/state-doctrine.md``),
    so this reports a marker reading and decides nothing; ``gz obpi status``
    is the ledger reading.

    Guarded end-to-end: any failure (gzkit not importable, an unreadable or
    malformed marker) degrades to fewer entries or an empty list so the boot
    hook never crashes (module docstring contract).

    Returns:
        One dict per in-flight OBPI (obpi id, parent ADR, stage, position, resume command), first
        marker per OBPI winning; empty when none exist or any step raises.

    """
    try:
        from gzkit.pipeline_markers import (
            PIPELINE_LEGACY_MARKER,
            load_pipeline_json,
            pipeline_plans_dir,
            pipeline_resume_command,
        )
        from gzkit.pipeline_position import marker_position

        plans_dir = pipeline_plans_dir(repo_root)
        marker_paths = sorted(plans_dir.glob(".pipeline-active-*.json"))
        marker_paths.append(plans_dir / PIPELINE_LEGACY_MARKER)
        runs: dict[str, dict[str, Any]] = {}
        for marker_path in marker_paths:
            marker = load_pipeline_json(marker_path)
            if not isinstance(marker, dict):
                continue
            obpi_id = str(marker.get("obpi_id") or "").strip()
            if not obpi_id or obpi_id in runs:
                continue
            runs[obpi_id] = {
                "obpi_id": obpi_id,
                "parent_adr": str(marker.get("parent_adr") or "").strip(),
                "stage": str(marker.get("current_stage") or "").strip(),
                "position": marker_position(marker),
                "resume_command": pipeline_resume_command(marker),
            }
        return list(runs.values())
    except Exception:
        return []


def collect_chore_staleness() -> dict[str, Any] | None:
    """Read every chore's staleness band from the governed verb (GHI #936).

    A chore's currency gate was readable only by running the chore it gates, so
    no session was told a chore had gone overdue. The bands are resolved by
    ``gz chores status --json`` and never recomputed here: one authority, read
    out-of-process, degrading to silence when unavailable.

    Returns:
        The parsed ``gz chores status --json`` payload, or None when the command fails, exits
        non-zero, or its output is not a dict with ``chores`` list and ``counts`` dict.

    """
    try:
        proc = subprocess.run(
            ["uv", "run", "gz", "chores", "status", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=CHORE_STATUS_TIMEOUT_SEC,
            check=False,
        )
    except FileNotFoundError, subprocess.SubprocessError:
        return None
    if proc.returncode != 0:
        return None
    try:
        payload = json.loads(proc.stdout)
    except ValueError:
        return None
    if not isinstance(payload, dict):
        return None
    if not isinstance(payload.get("chores"), list) or not isinstance(payload.get("counts"), dict):
        return None
    return payload


def _render_chore_staleness(lines: list[str], payload: object) -> None:
    """Announce due and overdue chores; render nothing when none are."""
    if not isinstance(payload, dict):
        return
    counts = payload.get("counts") or {}
    chores = payload.get("chores") or []
    if not isinstance(counts, dict) or not isinstance(chores, list):
        return
    if not counts.get("overdue") and not counts.get("due"):
        return
    lines.append("## Chores due or overdue")
    lines.append(
        f"- {counts.get('overdue', 0)} overdue, {counts.get('due', 0)} due "
        f"({counts.get('unmeasured', 0)} unmeasured, {counts.get('paused', 0)} paused); "
        "announces, never gates. Board: `uv run gz chores status`."
    )
    for band in ("overdue", "due"):
        slugs = [
            str(chore.get("slug"))
            for chore in chores
            if isinstance(chore, dict) and chore.get("band") == band
        ]
        if not slugs:
            continue
        named = ", ".join(slugs[:CHORE_ANNOUNCE_LIMIT])
        overflow = len(slugs) - CHORE_ANNOUNCE_LIMIT
        suffix = f" (+{overflow} more)" if overflow > 0 else ""
        lines.append(f"- {band.capitalize()}: {named}{suffix}")
    lines.append("")


def collect_unreviewed_canaries(repo_root: Path) -> list[str] | None:
    """Return the claim ids whose guard canary has no recorded operator review (GHI #1154).

    Delegates to ``gzkit.guard_canary.unreviewed``, whose witness is a
    ``guard_canary_reviewed`` ledger event at the canary's current binding (GHI #1161).
    This reader once re-applied a ``reviewed_by`` predicate of its own; a second copy of a
    predicate is the drift GHI #1162 closed for OBPI ids, so there is now one.
    Guarded end-to-end: any failure (gzkit not importable, a missing or malformed
    registry) returns ``None`` so the boot hook never crashes. While the drydock holds the
    alarms off, canaries are off and their reviews with them (operator ruling 2026-12-17,
    "A"), so nothing is announced until the marker leaves the drydock level.

    Returns:
        The unreviewed canary claim ids, or None when the drydock holds the alarms off or
        gzkit's guard-canary lookup raises.

    """
    try:
        from gzkit.guard_canary import unreviewed
        from gzkit.mx.alarms import alarms_off  # noqa: PLC0415 - optional: gzkit may be absent

        if alarms_off(repo_root):
            return None
        return unreviewed(repo_root)
    except Exception:
        return None


def _render_unreviewed_canaries(lines: list[str], payload: object) -> None:
    """Announce canaries awaiting operator review; render nothing when none are."""
    if not isinstance(payload, list) or not payload:
        return
    lines.append("## Guard canaries awaiting operator review")
    named = ", ".join(str(claim) for claim in payload[:CANARY_ANNOUNCE_LIMIT])
    overflow = len(payload) - CANARY_ANNOUNCE_LIMIT
    suffix = f" (+{overflow} more)" if overflow > 0 else ""
    lines.append(
        f"- {len(payload)} canaries have no operator review recorded at their current binding. "
        "A canary is enforced either way; review records that a human accepted the mutant. "
        "Record one with `uv run gz canary review --claim <id> --attestor <id> "
        '--operator-text "<words>"`.'
    )
    lines.append(f"- Pending: {named}{suffix}")
    lines.append("")


def collect_position(repo_root: Path, now: datetime) -> list[dict[str, str]] | None:
    """Return the out-of-service position, each fact read from the record.

    The operator asked that every resume show the position (2026-11-28, verbatim:
    "build it now so every resume shows the position - this should cut down on vibe
    coding."). The facts are `gzkit.mx.position`'s, read rather than re-derived;
    `uv run gz handoff resume` prints each with its source. Guarded end-to-end: any
    failure returns ``None`` so the boot hook never crashes.

    Returns:
        One ``{label, value}`` per fact; None when gzkit cannot be imported or read.

    """
    try:
        from gzkit.mx.position import drydock_position  # noqa: PLC0415 -- optional dependency: the boot hook degrades without gzkit

        return [
            {"label": fact.label, "value": fact.value}
            for fact in drydock_position(repo_root, now=now)
        ]
    except Exception:
        return None


def _render_position(lines: list[str], payload: object) -> None:
    """Lead with the computed position; render nothing when it could not be read."""
    if not isinstance(payload, list) or not payload:
        return
    lines.append("## Position (computed from the record)")
    lines.extend(f"- {fact.get('label', '?')}: {fact.get('value', '')}" for fact in payload)
    source_note = (
        "- Each fact's source: `uv run gz handoff resume`, which leads with this position "
        "and the handoff's picture."
    )
    lines.extend((source_note, ""))


def collect_mx_hangar(repo_root: Path, now: datetime) -> dict[str, Any] | None:
    """Book any hangar lease that has expired, then return what the hardening guards found.

    The hangar's lease is the session lock's TTL. At expiry the operator ruled
    (2026-10-18): book a status and notify, never evict, so this books one
    ``mx_session_lease_expired`` per session and leaves the session where it is.
    The findings are `gz validate --mx-hardening`'s own rendering, read rather than
    re-derived (GHI #1257). Guarded end-to-end: any failure returns ``None`` so the
    boot hook never crashes.

    Returns:
        Dict of the ``booked`` lease expiries and the hardening ``findings`` (guard, level,
        message); None when any step raises.

    """
    try:
        from gzkit.governance.trust_audits.mx_hardening import mx_hardening_findings
        from gzkit.mx.lease import book_lease_expiries

        booked = book_lease_expiries(repo_root, now=now)
        findings = [
            {"guard": f.guard, "level": f.level, "message": f.message}
            for f in mx_hardening_findings(repo_root, now=now)
        ]
        return {"booked": booked, "findings": findings}
    except Exception:
        return None


def _render_mx_hangar(lines: list[str], payload: object) -> None:
    """Announce each hardening finding with its level; render nothing when none fired."""
    if not isinstance(payload, dict) or not payload.get("findings"):
        return
    lines.append("## MX hangar")
    for finding in payload["findings"]:
        lines.append(f"- {finding.get('level', '?')}: {finding.get('message', '')}")
    booked = payload.get("booked") or []
    if booked:
        lines.append(
            f"- Booked `mx_session_lease_expired` for {', '.join(booked)} at this session start."
        )
    lines.append("")


def collect_hook_delivery(repo_root: Path) -> list[str] | None:
    """Return the session green gate's findings for every declared hook not installed (GHI #1330).

    A clone with no hook files commits with no gate run and no commit-locus row,
    and nothing said so before the first push: `gz check`'s delivery step was
    demoted in safe mode and this digest did not ask. The findings are the gate's
    own rendering (``audit_session_green_gate`` with its delivery arm on), read
    rather than re-derived, including the advisories it emits for recording hooks.
    Guarded end-to-end: any failure returns ``None`` so the boot hook never crashes.

    Returns:
        One line per undelivered hook (gate findings first, then recording-hook
        advisories without their marker), empty when every declared hook is
        installed; None when the audit raises.

    """
    try:
        # Deferred: gzkit is optional in this boot hook and must degrade, not crash.
        from gzkit.advisory import ADVISORY_MARKER, advisory_lines  # noqa: PLC0415
        from gzkit.governance.trust_audits.session_green_gate import (  # noqa: PLC0415
            audit_session_green_gate,
        )

        captured = io.StringIO()
        with contextlib.redirect_stderr(captured):
            findings = audit_session_green_gate(repo_root, check_delivery=True)
    except Exception:
        return None
    advisories = [
        line.removeprefix(ADVISORY_MARKER).strip() for line in advisory_lines(captured.getvalue())
    ]
    return [finding.message for finding in findings] + advisories


def _render_hook_delivery(lines: list[str], payload: object) -> None:
    """Name each declared hook that is not installed; render nothing when all are."""
    if not isinstance(payload, list) or not payload:
        return
    lines.append("## Hooks not delivered")
    lines.extend(f"- {message}" for message in payload)
    lines.append(
        "- A commit made before these are installed runs no gate and books no "
        "commit-locus record; install them before the first commit (GHI #1330)."
    )
    lines.append("")


def _render_adr_pipeline(lines: list[str], payload: object) -> None:
    """Name each in-flight run, the stage it has reached, its position and its resume command.

    The stage is the one the run has reached, and the position is the last
    recorded boundary it crossed inside that stage (GHI #1172). A run with
    nothing recorded after its launch shows its stage and no position line.
    """
    runs = [run for run in payload if isinstance(run, dict)] if isinstance(payload, list) else []
    if not runs:
        lines.append("- (no active pipeline markers)")
        lines.append("")
        return
    for run in runs:
        obpi = run.get("obpi_id") or "?"
        parent = run.get("parent_adr")
        owner = f" ({parent})" if parent else ""
        lines.append(f"- {obpi}{owner} — stage: {run.get('stage') or '?'}")
        position = run.get("position")
        if isinstance(position, dict) and position.get("kind") and position.get("label"):
            marked_by = position.get("boundary")
            source = f", marked by `{marked_by}`" if marked_by else ""
            lines.append(
                f"  - Position inside the stage: {position['kind']} `{position['label']}`{source}"
            )
        resume = run.get("resume_command")
        if resume:
            lines.append(f"  - Resume command recorded by the marker: `{resume}`")
    lines.append(
        "- Read from the pipeline markers, a cache of the stage each run has reached and "
        "the last boundary it crossed; `uv run gz obpi status <OBPI-ID>` is the ledger "
        "reading. Only the operator initiates or resumes OBPI work through "
        "`gz-obpi-pipeline`."
    )
    lines.append("")


def collect_state(repo_root: Path, now: datetime) -> dict[str, Any]:
    """Aggregate authoritative state. Best-effort; never raises."""
    campaign = collect_campaign(repo_root)
    if isinstance(campaign, dict):
        # Resolved here, not in `collect_campaign`: this is the one place that
        # pays the subprocess cost, so it is the one place it can be bounded.
        campaign["live_adr_counts"] = collect_live_adr_counts(campaign.get("adr_refs") or [])
    remote_state = collect_remote_state()
    return {
        "campaign": campaign,
        "remote_state": remote_state,
        "handoff": collect_handoff(repo_root, now),
        "advisement": collect_advisement(repo_root, now, remote_state),
        "handoff_account": collect_handoff_account(repo_root, now),
        "exit_bookmarks": collect_exit_bookmarks(repo_root, now),
        "session_handoff_ghis": collect_session_handoff_ghis(),
        "obpi_locks": collect_obpi_locks(repo_root),
        "adr_pipeline": collect_adr_pipeline(repo_root),
        "chore_staleness": collect_chore_staleness(),
        "unreviewed_canaries": collect_unreviewed_canaries(repo_root),
        "drydock_page": (repo_root / DRYDOCK_PAGE).is_file(),
        "mx_hangar": collect_mx_hangar(repo_root, now),
        "hook_delivery": collect_hook_delivery(repo_root),
        "position": collect_position(repo_root, now),
    }


def _render_campaign(campaign: object) -> list[str]:
    """Render the campaign block: the plan, its topmost item, open checkboxes and fronts."""
    lines: list[str] = []
    if isinstance(campaign, dict):
        done = campaign.get("done", 0)
        total = campaign.get("total", 0)
        plan_path = campaign.get("path", "?")
        lines.append(f"- Plan: `{plan_path}` — {done}/{total} checklist items done")
        next_items = campaign.get("next_items") or []
        topmost = campaign.get("topmost")
        # Pointers, not prose (campaign § Amendments 2026-10-04 (2), item 4
        # "Load"; GHI #1242): the Topmost line, the checkboxes and the fronts
        # section are amendment history that grows with the plan, and the
        # block injected at every session start is bounded independent of it.
        if topmost:
            lines.append(
                f"- Topmost (sequenced): {_campaign_head(topmost)} (read § Topmost in the plan)"
            )
            live_counts = campaign.get("live_adr_counts") or []
            if live_counts:
                rendered = " · ".join(
                    f"{entry['adr']} {entry['completed']}/{entry['total']}"
                    + (f" ({entry['lifecycle']})" if entry.get("lifecycle") else "")
                    for entry in live_counts
                )
                lines.append(
                    "- Live OBPI counts (Layer-2 via `gz adr status`; AUTHORITATIVE over any "
                    f"count quoted in the line above, which is transcribed prose): {rendered}"
                )
            if next_items:
                heads = "; ".join(
                    _campaign_head(item, CAMPAIGN_CHECKBOX_HEAD_CHARS) for item in next_items
                )
                lines.append(
                    f"- {len(next_items)} open checkboxes (document order, NOT the pull "
                    f"order; read § 6 The Queue in the plan): {heads}"
                )
        else:
            for item in next_items:
                lines.append(
                    "- Next (document order; prose sequencing governs): "
                    f"{_campaign_head(item, CAMPAIGN_CHECKBOX_HEAD_CHARS)}"
                )
        lines.append(f"- {CAMPAIGN_AUTHORITY_NOTE}")
        fronts_body = campaign.get("workflow_fronts") or ""
        front_names = _campaign_front_names(fronts_body)
        fronts_label = f"- Workflow fronts (`{plan_path}#workflow-fronts`):"
        if front_names:
            lines.append(f"{fronts_label} " + ", ".join(front_names))
        elif fronts_body.strip():
            # A fronts section with no bold names still reaches the digest,
            # as a bounded head, so an edit to it is visible at boot.
            lines.append(f"{fronts_label} {_campaign_head(fronts_body)}")
        else:
            lines.append(f"{fronts_label} (unavailable in campaign)")
    else:
        lines.append(
            "- (no ACTIVE campaign found — flag this to the operator; "
            "the Magna Carta must always resolve)"
        )
    return lines


def render(state: dict[str, Any], now: datetime) -> str:
    lines: list[str] = [
        f"# gzkit session orientation — generated {now.isoformat(timespec='seconds')}",
        "",
    ]

    _render_position(lines, state.get("position"))

    lines.append("## Active campaign — Magna Carta")
    lines.extend(_render_campaign(state.get("campaign")))
    lines.append("")

    lines.append("## Git remote state")
    remote = state.get("remote_state")
    if isinstance(remote, dict):
        branch = remote.get("branch", "?")
        ahead = remote.get("ahead", 0)
        behind = remote.get("behind", 0)
        lines.append(f"- Branch: {branch}")
        lines.append(f"- Local: ahead={ahead} behind={behind}")
        if remote.get("is_behind"):
            lines.append(
                f"- WARNING: this clone is {behind} commits behind origin. "
                "Run `git pull --ff-only origin main` before editing "
                "canonical surfaces, or surface the divergence to the "
                "operator. (GHI #338)"
            )
    else:
        lines.append("- (no remote state available)")
    lines.append("")

    _render_hook_delivery(lines, state.get("hook_delivery"))

    lines.append("## Most-recent handoff")
    handoff = state.get("handoff")
    advisement = state.get("advisement")
    if getattr(advisement, "present", False):
        # The one session-start channel (drydock RO-1 act a, operator ruling
        # 2026-10-17): the advisement's body, which carries every advised step,
        # the lineage, the count warning, the behind-origin caveat and the
        # ruling verb, renders here under this section's heading instead of
        # arriving as a second hook's copy of the same handoff.
        body = str(getattr(advisement, "text", "")).splitlines()
        if body and body[0].startswith("## "):
            body = body[1:]
        while body and not body[0]:
            body = body[1:]
        lines.extend(body)
    elif isinstance(handoff, dict):
        lines.append(f"- Path: `{handoff.get('path', '?')}`")
        lines.append(f"- Freshness: {handoff.get('freshness', '?')}")
        if handoff.get("first_action"):
            lines.append(f"- Advised next step: {handoff['first_action']}")
        # `collect_remote_state` fetches, so `behind` is known here — but a fetch
        # updates refs, never the working tree, and this selection reads the tree.
        # Rendering it with the same confidence either way is what pinned a live
        # session to a handoff three generations stale while the section directly
        # above reported behind=20. The gate was right; its input was not.
        #
        # The text is IMPORTED, not spelled here: the SessionStart advisement
        # answers the same question over the same corpus and must carry the same
        # qualifier, and a second copy is how it came to carry none (GHI #872).
        if isinstance(remote, dict) and remote.get("is_behind"):
            from gzkit.remote_divergence import behind_origin_caveat

            lines.append(f"- {behind_origin_caveat(int(remote.get('behind') or 0))}")
        lines.append(
            "- A handoff ADVISES; it does not authorize. Present its advised steps and "
            "obtain explicit operator authorization before executing any of them "
            "(gz-session-handoff RESUME contract). You advise; the operator rules."
        )
    else:
        lines.append("- (no handoff documents found)")
    # Both outside the branch deliberately. Unprocessed bookmarks are worth
    # surfacing even when no handoff was selected at all, which is exactly the
    # corpus state where they are the only record of what happened; and the
    # account anchors on the newest AUTHORED handoff, which is not always the
    # document `collect_handoff` selected above.
    _render_handoff_account(lines, state.get("handoff_account"))
    _render_exit_bookmarks(lines, state.get("exit_bookmarks"))
    lines.append("")

    lines.append("## Open session-handoff GHIs")
    ghis = state.get("session_handoff_ghis") or []
    if isinstance(ghis, list) and ghis:
        for item in ghis:
            if isinstance(item, dict):
                num = item.get("number", "?")
                title = item.get("title", "")
                lines.append(f"- #{num} — {title}")
    else:
        lines.append("- (none open)")
    lines.append("")

    lines.append("## Active OBPI claims")
    locks = state.get("obpi_locks") or []
    if isinstance(locks, list) and locks:
        for lock in locks:
            if isinstance(lock, dict):
                obpi = lock.get("obpi_id", "?")
                agent = lock.get("agent", "?")
                lines.append(f"- {obpi} (claimed by {agent})")
                if lock.get("lease_expired"):
                    lines.append(
                        "  - WARNING: lease expired; booked, never evicted. Freed by its holder's "
                        "completion or an abandon release on the operator's word."
                    )
                elif lock.get("ttl_warning"):
                    lines.append(
                        "  - WARNING: past 50% TTL; complete the OBPI or "
                        "`gz obpi lock release <obpi> --abandon <category>:<reason>`."
                    )
    else:
        lines.append("- (no active locks)")
    lines.append("")

    lines.append("## Active ADR pipeline state")
    _render_adr_pipeline(lines, state.get("adr_pipeline"))

    _render_chore_staleness(lines, state.get("chore_staleness"))
    _render_mx_hangar(lines, state.get("mx_hangar"))
    _render_unreviewed_canaries(lines, state.get("unreviewed_canaries"))

    lines.append("## Skill-awareness re-injection")
    note = DRYDOCK_NOTE if state.get("drydock_page") else POST_COMPACTION_NOTE
    lines.append(f"- {note}")
    lines.append(f"- {SKILL_SELECTION_NOTE}")
    lines.append("")

    return "\n".join(lines)


def load_session_start_budget(repo_root: Path) -> int:
    """Return ``injected_hook_text.max_bytes`` from the budget file, or the fallback.

    Never raises: a missing or malformed file must not cost the session its boot.

    Returns:
        The configured ``injected_hook_text.max_bytes``, or ``SESSION_START_BUDGET_FALLBACK`` when
        the file is missing, unparseable or lacks the key.

    """
    try:
        config = json.loads((repo_root / BUDGET_FILE).read_text(encoding="utf-8"))
        return int(config["injected_hook_text"]["max_bytes"])
    except OSError, ValueError, KeyError, TypeError:
        return SESSION_START_BUDGET_FALLBACK


def check_session_start_budget(rendered: str, budget: int) -> str:
    """Append a warning line when *rendered* exceeds *budget* UTF-8 bytes."""
    size = len(rendered.encode("utf-8"))
    if size <= budget:
        return rendered
    return (
        f"{rendered}\n- WARNING: this orientation is {size} B, over its {budget}-B budget "
        f"(`{BUDGET_FILE.as_posix()}` § injected_hook_text)."
    )


def main(argv: list[str] | None = None) -> int:
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if callable(reconfigure):
        reconfigure(encoding="utf-8")

    # No MX banner here: the per-turn mx-awareness hook prints it on every
    # prompt, and a copy at session start was its second channel (RO-1 act a).
    now = datetime.now(UTC)
    state = collect_state(REPO_ROOT, now)
    budget = load_session_start_budget(REPO_ROOT)
    sys.stdout.write(check_session_start_budget(render(state, now), budget))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
