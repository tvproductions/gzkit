"""Git-sync command implementation."""

import json
import os
import re
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any, cast

from rich.markup import escape

from gzkit.commands.common import (
    GzCliError,
    console,
    ensure_initialized,
    get_project_root,
)
from gzkit.commands.ledger import MERGE_DRIVER_NAME, ensure_jsonl_merge_driver
from gzkit.core.models import ADR_POOL_PREFIX_BODY, ADR_SHORT_ID_BODY, OBPI_SHORT_ID_BODY
from gzkit.git_sync import (
    _compute_git_sync_state,
    _git_status_lines,
    _head_is_merge_commit,
    _skip_disables_complexity,
    _skip_tokens,
)
from gzkit.governance.trust_audits.session_green_gate import audit_session_green_gate
from gzkit.ledger import Ledger
from gzkit.quality import run_lint, run_tests
from gzkit.utils import git_cmd

GIT_SYNC_SKILL_PATH = ".gzkit/skills/git-sync/SKILL.md"

# Cap on ledger entries embedded in a single auto-commit body. Twelve is
# enough to convey the shape of a ceremony batch without bloating the log
# beyond a comfortable terminal page; overflow is surfaced as a count line.
_MAX_LEDGER_EVENTS_IN_COMMIT = 12

# Anchor extraction patterns. The builder groups output by family
# (ADR semver, ADR pool, OBPI, GHI) in this order.
#
# Every pattern must match the IDENTIFIER SHAPE the validators enforce, because
# the commit body is a citation list and an entry a reader cannot look up is
# worse than no entry. Two shapes were looser than the artifacts they name:
#
# - The pool slug admitted ``.``, so a path ``.../ADR-pool.x.md`` yielded
#   ``ADR-pool.x.md`` alongside ``ADR-pool.x`` — one artifact listed twice,
#   neither entry saying which is the id. No pool slug carries an internal
#   dot, so dropping ``.`` from the trailing class stops at the extension.
# - The OBPI index admitted one-or-more digits, so an author's wildcard over
#   an id stem (``-0{1,2,3}``, ``-1[5-9]``) truncated to a shorter string and
#   was emitted as a touched artifact the ledger never recorded. The canonical
#   index is exactly two digits — ``handoff_validation._OBPI_ID_RE`` and
#   ``governance.brief_structure._OBPI_ID_RE`` both require ``\d{2}`` — so the
#   floor here makes a wildcard fail to match rather than match short.
#
# Matching short is the failure mode to avoid: a truncation is indistinguishable
# from a real citation downstream, whereas no match is visibly nothing.
_ANCHOR_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    # ADR-semver only: the trailing ``(?![\\w.-])`` refuses ANY continuation, so
    # the match is the whole identifier or nothing, and the slug class ends
    # alphanumeric so backtracking cannot leave a trailing hyphen. The pool and
    # OBPI patterns are deliberately UNCHANGED — a pool id is cited as a path
    # (``ADR-pool.obpi-state-machine.md``), where refusing a following ``.``
    # would drop a real citation, and neither family produced the measured
    # truncation. Without the ADR-semver guard
    # ``ADR-0.6.0-pool.gz-chores-system`` matched ``ADR-0.6.0-pool`` -- the
    # trailing class excludes ``.`` -- which then prefix-resolved to the
    # unrelated ``ADR-0.6.0-pool-promotion-protocol``. A truncation is
    # indistinguishable from a real citation downstream, whereas no match is
    # visibly nothing (``8968434ac``; GHI #1081).
    (
        "ADR-semver",
        re.compile(rf"\b{ADR_SHORT_ID_BODY}(?:-[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)?(?![\w.-])"),
    ),
    ("ADR-pool", re.compile(rf"\b{ADR_POOL_PREFIX_BODY}[a-z0-9][a-z0-9-]*\b")),
    ("OBPI", re.compile(rf"\b{OBPI_SHORT_ID_BODY}(?:-[a-z0-9][a-z0-9-]*)?\b")),
    ("GHI", re.compile(r"\bGHI #\d+\b")),
)


def _plan_git_sync(
    project_root: Path,
    current_branch: str,
    target_branch: str,
    remote: str,
    apply: bool,
    *,
    auto_add: bool,
    allow_push: bool,
) -> dict[str, Any]:
    """Build sync plan and compute branch state/blockers."""
    actions: list[str] = []
    blockers: list[str] = []
    warnings: list[str] = []

    if current_branch != target_branch:
        blockers.append(f"Not on branch {target_branch} (current: {current_branch})")

    if _head_is_merge_commit(project_root):
        blockers.append("Merge commit at HEAD. Linearize history before git-sync.")

    status_lines, status_error = _git_status_lines(project_root)
    if status_error not in {None, ""}:
        blockers.append(status_error)
    dirty = bool(status_lines)

    if dirty and auto_add:
        actions.append("git add -A")

    actions.append(f"git fetch --prune {remote}")

    # Fetch unconditionally so ahead/behind reflects current remote state, not
    # stale local refs (GHI #343). In apply-mode a fetch failure is a blocker;
    # in dry-run it degrades to a warning so the planner still works offline
    # while making the staleness window visible to the operator.
    if not blockers:
        rc_fetch, _out_fetch, err_fetch = git_cmd(project_root, "fetch", "--prune", remote)
        if rc_fetch != 0:
            msg = err_fetch or f"Fetch failed for remote {remote}."
            if apply:
                blockers.append(msg)
            else:
                warnings.append(f"{msg} ahead/behind may be stale.")

    sync_state = _compute_git_sync_state(project_root, target_branch, remote)
    warnings.extend(sync_state["warnings"])
    ahead = sync_state["ahead"]
    behind = sync_state["behind"]
    diverged = sync_state["diverged"]

    # The ceremony's own auto-commit lands between this plan and the pull/push
    # steps, and both of those now read state AFTER it (GHI #720). Predict against
    # the post-commit shape, or the plan contradicts the execution it claims to
    # describe: a behind-N dirty clone would read "git pull --ff-only" here and
    # rebase in practice, and its push would be omitted from the plan entirely.
    # `projected_diverged` implies `projected_ahead > 0`, so the push predicate
    # needs only the latter.
    will_auto_commit = dirty and auto_add
    projected_ahead = ahead + 1 if will_auto_commit else ahead
    projected_diverged = projected_ahead > 0 and behind > 0

    if projected_diverged:
        actions.append(f"git pull --rebase {remote} {target_branch}")
    elif behind > 0:
        actions.append(f"git pull --ff-only {remote} {target_branch}")

    if allow_push and projected_ahead > 0:
        actions.append(f"git push {remote} {target_branch}")

    # --apply proceeds here and commits only what is staged, so the preview warns
    # rather than blocks (operator ruling 2026-11-26 on GHI #1390: "A").
    if dirty and not auto_add and _has_unstaged_changes(project_root):
        warnings.append(
            "--no-auto-add: only what is already staged is committed; "
            "unstaged and untracked changes stay uncommitted."
        )

    return {
        "dirty": dirty,
        "ahead": ahead,
        "behind": behind,
        "diverged": diverged,
        "actions": actions,
        "blockers": blockers,
        "warnings": warnings,
    }


def _has_unstaged_changes(project_root: Path) -> bool:
    """Return True when the worktree holds an unstaged or untracked change.

    Asks git directly rather than parsing `git status --porcelain`: `git_cmd`
    strips its output, which drops the first line's leading status column.

    Returns:
        True when either probe lists a path or fails; False when every change is staged.

    """
    for probe in (("diff", "--name-only"), ("ls-files", "--others", "--exclude-standard")):
        rc, out, _err = git_cmd(project_root, *probe)
        if rc != 0 or out:
            return True
    return False


def _enforce_git_sync_skip_policy() -> None:
    """Block git-sync when SKIP can bypass the complexity gates."""
    skip_raw = os.environ.get("SKIP", "")
    tokens = _skip_tokens(skip_raw)
    if not _skip_disables_complexity(tokens):
        return
    msg = "Refusing git-sync with SKIP that can bypass the complexity gates. Unset SKIP and rerun."
    raise GzCliError(msg)


def _run_sync_prechecks(
    project_root: Path,
    run_lint_gate: bool,
    run_test_gate: bool,
    blockers: list[str],
    executed: list[str],
) -> None:
    """Run lint/test guardrails before git mutation steps."""
    # The lint/test gates below are opt-in because this command defers to the
    # pre-commit/pre-push hooks. That deferral is only sound if those hooks are
    # actually installed — and a declared-but-undelivered gate enforces nothing
    # while every surface reports green. Verify delivery before relying on it.
    blockers.extend(
        err.message
        for err in audit_session_green_gate(project_root, check_delivery=True)
        if err.artifact != ".pre-commit-config.yaml"
    )

    if run_lint_gate and not blockers:
        lint_result = run_lint(project_root)
        if lint_result.success:
            executed.append("gz lint (pre-sync)")
        else:
            blockers.append("Lint failed before sync.")

    if run_test_gate and not blockers:
        test_result = run_tests(project_root)
        if test_result.success:
            executed.append("gz test (pre-sync)")
        else:
            blockers.append("Tests failed before sync.")
        # Behave no longer runs as a sync pre-gate: behave is Heavy-lane /
        # closeout-scope. The pre-commit hooks run lint and type checks; no hook
        # runs the full unit suite, which --test runs here and CI runs after push.
        # For explicit pre-sync BDD coverage, run `gz test --bdd` beforehand.


# One contiguous trailer block so git (and has_task_trailer) parse both lines
# as trailers. The Task: line is the named git-sync ceremony attribution — it
# satisfies `gz validate --commit-trailers` post-GHI-#552, which removed the
# `Ceremony:` substitution for src/tests scope. Reconciling this producer to
# that rule is what stops the OBPI pipeline's git-sync from emitting
# commit-trailer-failing commits (operator mandate "tighten the pipeline",
# 2026-06-01).
_SYNC_COMMIT_TRAILERS = "Task: TASK-gz-git-sync\nCeremony: gz-git-sync"


def _anchor_resolver(project_root: Path) -> Callable[[str], bool]:
    """Return a predicate answering whether an anchor names exactly one artifact.

    Resolution mirrors :meth:`Ledger.resolve_artifact_id`: rename-map collapse
    first, then exact graph membership, then a UNIQUE prefix. An AMBIGUOUS
    prefix is refused rather than arbitrated — GHI #826 forbids resolving an
    identifier to a nearest sibling, and an entry a reader cannot look up
    deterministically is the defect this gate exists to stop.

    Enrichment is best-effort (GHI #439), so an unreadable ledger yields a
    predicate that admits NOTHING. The degradation is to the pre-enrichment
    shape — no anchors — never to unverified ones: emitting a citation the
    scanner could not check is exactly what GHI #1081 found.

    Returns:
        A predicate returning True when an anchor resolves to exactly one graph artifact; one that
        always returns False when the ledger cannot be read.

    """
    try:
        ledger = Ledger(project_root / ".gzkit" / "ledger.jsonl")
        graph = ledger.get_artifact_graph()
    except OSError, ValueError, json.JSONDecodeError:
        return lambda _anchor: False

    def resolves(anchor: str) -> bool:
        canonical = ledger.canonicalize_id(anchor)
        if anchor in graph or canonical in graph:
            return True
        return len([k for k in graph if k.startswith(f"{canonical}-")]) == 1

    return resolves


def _extract_governance_anchors(diff_text: str, resolves: Callable[[str], bool]) -> list[str]:
    """Return sorted, deduped governance anchor IDs found in staged diff text.

    Surfaces OBPI / ADR (semver + pool) / GHI identifiers so the auto-commit
    body cites the artifacts the sync REFERENCES (GHI #439, relabelled by
    GHI #1084 — the diff text is the only evidence, so mention is all it can
    witness). Grouped by family
    in a stable order (ADR semver → ADR pool → OBPI → GHI); within a family
    the IDs are sorted alphabetically. Lexicographic ordering is acceptable
    here because the consumer is a human reading ``git log`` — not a
    semver-comparison surface.

    ``resolves`` is REQUIRED, not defaulted. Shape alone witnesses that a string
    LOOKS like an id, never that the artifact exists (``AGENTS.md`` § DO IT
    RIGHT #12), and a default would silently restore that gap for any later
    caller. Measured on ``feac93365`` before this gate: 27 artifact anchors, six
    naming nothing the graph holds even after rename-map collapse, one an
    ambiguous prefix, and one a truncation aliasing to an unrelated ADR
    (GHI #1081). GHI anchors bypass it — they are issues, not graph nodes, the
    taxonomy GHI #1079 established.

    Returns:
        Resolving anchor ids (GHI anchors unfiltered), grouped by family in a fixed order and sorted
        within each family.

    """
    grouped: dict[str, set[str]] = {family: set() for family, _ in _ANCHOR_PATTERNS}
    for family, pattern in _ANCHOR_PATTERNS:
        for match in pattern.finditer(diff_text):
            anchor = match.group(0)
            if family != "GHI" and not resolves(anchor):
                continue
            grouped[family].add(anchor)

    ordered: list[str] = []
    for family, _ in _ANCHOR_PATTERNS:
        ordered.extend(sorted(grouped[family]))
    return ordered


def _recent_unsynced_ledger_events(
    project_root: Path, since_iso: str | None
) -> list[dict[str, Any]]:
    """Return ledger entries with ``ts`` strictly greater than ``since_iso``.

    Reads ``.gzkit/ledger.jsonl`` and filters by ISO-8601 timestamp string
    comparison (the ledger writes a single canonical zoned format, so string
    comparison is monotonic). Malformed JSONL lines are skipped silently —
    the auto-commit message is best-effort enrichment, not a validator.
    When ``since_iso`` is ``None`` every event is returned (used for fresh
    branches with no prior commit on this ref).

    Returns:
        Ledger entry dicts newer than ``since_iso`` (all entries when it is None); empty when the
        ledger cannot be read.

    """
    ledger_path = project_root / ".gzkit" / "ledger.jsonl"
    try:
        raw = ledger_path.read_text(encoding="utf-8")
    except OSError, UnicodeDecodeError:
        return []

    events: list[dict[str, Any]] = []
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        try:
            entry = json.loads(stripped)
        except json.JSONDecodeError:
            continue
        if not isinstance(entry, dict):
            continue
        if since_iso is not None:
            ts = entry.get("ts")
            if not isinstance(ts, str) or ts <= since_iso:
                continue
        events.append(entry)
    return events


def _format_anchors_section(anchors: list[str]) -> str:
    """Render the anchor trailer under a label the evidence witnesses.

    The label is ``referenced``, not ``touched``. The scanner matches
    identifiers in the staged diff TEXT; a string in a diff witnesses that the
    change MENTIONS an artifact, never that it changed one (``AGENTS.md``
    § DO IT RIGHT #12). Measured on ``f58f27f5b``, which touched only
    ``src/`` and ``tests/``: six artifact anchors emitted, all six resolving,
    all six present solely because docstrings and fixtures discuss them
    (GHI #1084). Correlating anchors with the staged path list would narrow the
    subject to the label instead; that route was weighed and deferred, because
    what "touched" means is unsettled — a commit implementing an OBPI's REQ
    touches that OBPI's subject while touching none of its files.

    Returns:
        The ``Governance anchors referenced:`` heading followed by one bullet per anchor.

    """
    lines = ["Governance anchors referenced:"]
    lines.extend(f"- {anchor}" for anchor in anchors)
    return "\n".join(lines)


def _format_ledger_events_section(events: list[dict[str, Any]]) -> str:
    total = len(events)
    capped = events[:_MAX_LEDGER_EVENTS_IN_COMMIT]
    lines = ["Ledger events since last commit:"]
    for entry in capped:
        event = entry.get("event", "?")
        ts = entry.get("ts", "")
        ident = entry.get("id")
        if ident:
            lines.append(f"- {event} {ident} ({ts})")
        else:
            lines.append(f"- {event} ({ts})")
    if total > _MAX_LEDGER_EVENTS_IN_COMMIT:
        lines.append(f"... ({total} total since last commit)")
    return "\n".join(lines)


def _classify_staged_areas(staged_files: list[str]) -> str:
    areas: dict[str, list[str]] = {}
    for path in staged_files:
        parts = Path(path).parts
        if (len(parts) >= 2 and parts[0] == "src") or (len(parts) >= 2 and parts[0] == "docs"):
            area = "/".join(parts[:3])
        elif len(parts) >= 2 and parts[0] == "tests":
            area = "tests"
        elif len(parts) >= 2 and parts[0] == ".claude":
            area = ".claude"
        elif len(parts) >= 2 and parts[0] == ".gzkit":
            area = ".gzkit"
        elif len(parts) >= 2 and parts[0] == "config":
            area = "config"
        else:
            area = parts[0] if parts else "root"
        areas.setdefault(area, []).append(path)

    area_summaries = []
    for area in sorted(areas):
        count = len(areas[area])
        label = area.replace("src/gzkit/", "")
        if count == 1:
            area_summaries.append(label)
        else:
            area_summaries.append(f"{label} ({count} files)")

    summary = ", ".join(area_summaries[:4])
    if len(area_summaries) > 4:
        summary += f" +{len(area_summaries) - 4} more"
    return summary


def _build_sync_commit_message(
    staged_files: list[str],
    *,
    anchors: list[str] | None = None,
    ledger_events: list[dict[str, Any]] | None = None,
) -> str:
    """Build a descriptive commit message from staged files + governance context.

    Every sync commit carries a ``Task: TASK-gz-git-sync`` trailer plus
    ``Ceremony: gz-git-sync`` so ``gz validate --commit-trailers`` accepts the
    commit (GHI #201, GHI #552). The ``Task:`` line is mandatory post-GHI-#552,
    which removed the ``Ceremony:`` substitution for src/tests scope: a sync
    commit that touches ``src/`` or ``tests/`` (e.g. the wheel-shipping
    ``src/gzkit/<surface>/`` mirrors) would otherwise fail the validator. The
    named git-sync ceremony slug attributes the commit to the sync ceremony
    rather than forcing a synthetic per-REQ Task id.

    When ``anchors`` or ``ledger_events`` are supplied (GHI #439), the body
    additionally surfaces the OBPI/ADR/GHI IDs touched in the staged diff
    and the ledger events accumulated since the last commit on this branch.
    Both sections are omitted when empty so genuinely path-shape-only syncs
    retain their compact pre-enrichment shape.

    Returns:
        The commit message: subject, optional anchors and ledger-events sections, and the sync
        trailers.

    """
    subject = (
        "chore: sync staged changes (gz git-sync)"
        if not staged_files
        else f"chore: update {_classify_staged_areas(staged_files)} (gz git-sync)"
    )

    sections: list[str] = [subject]
    if anchors is not None and len(anchors) > 0:
        sections.append(_format_anchors_section(anchors))
    if ledger_events is not None and len(ledger_events) > 0:
        sections.append(_format_ledger_events_section(ledger_events))
    sections.append(_SYNC_COMMIT_TRAILERS)
    return "\n\n".join(sections)


_CONVENTIONAL_COMMIT_RE = re.compile(
    r"^(fix|feat|refactor|test|docs|chore|perf|style|ci|build|revert)(\([^)]+\))?!?:\s"
)


def _detect_stranded_commit_message(project_root: Path) -> str | None:
    """Return the subject of a stranded prior commit attempt, or None.

    A "stranded" message is a conventional-commit-shaped subject sitting in
    ``.git/COMMIT_EDITMSG`` (preserved by git after a failed commit attempt)
    whose subject does not match HEAD's subject — meaning the prior
    ``git commit -m "..."`` invocation never landed (pre-commit hooks rejected
    it, the operator aborted, etc.). If such a message exists, the sync
    auto-commit path MUST refuse to silently rewrite the operator's intent;
    see GHI #437 for the failure case (``Closes #434`` trailer + ARB receipt
    IDs erased by the template ``chore: update`` rewrite).

    Returns:
        The stranded commit subject, or None when there is no readable message, it is not
        conventional-commit shaped, or it matches HEAD.

    """
    editmsg_path = project_root / ".git" / "COMMIT_EDITMSG"
    try:
        raw = editmsg_path.read_text(encoding="utf-8")
    except OSError, UnicodeDecodeError:
        return None

    subject: str | None = None
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        subject = stripped
        break
    if subject is None or not _CONVENTIONAL_COMMIT_RE.match(subject):
        return None

    rc_head, head_subject, _err = git_cmd(project_root, "log", "-1", "--format=%s")
    if rc_head == 0 and head_subject.strip() == subject:
        return None
    return subject


def _hook_failure_detail(stdout: str, stderr: str, fallback: str) -> str:
    """Combine a refusing hook's report with git's summary (GHI #816).

    Hook frameworks write their check report -- the failing check, its location,
    and its recovery prose -- to **stdout**, while git writes only a terminal
    one-liner to **stderr**. Reporting stderr alone reduced a fully-diagnosed
    refusal to `error: failed to push some refs`, which names no gate and, being
    git's non-fast-forward phrasing, points the reader at the wrong remedy.

    stdout leads because it carries the diagnosis; stderr follows as the summary,
    matching the order a direct `git commit`/`git push` prints them.

    Returns:
        The non-empty stripped stdout and stderr joined by a newline, or ``fallback`` when both are
        empty.

    """
    parts = [part.strip() for part in (stdout, stderr) if part.strip()]
    return "\n".join(parts) or fallback


def _commit_staged_changes(project_root: Path, blockers: list[str], executed: list[str]) -> None:
    """Create sync auto-commit when staged changes are present."""
    if blockers:
        return

    rc_staged, staged_out, _err_staged = git_cmd(project_root, "diff", "--cached", "--name-only")
    if rc_staged != 0 or not staged_out.strip():
        return

    stranded = _detect_stranded_commit_message(project_root)
    if stranded is not None:
        blockers.append(
            "Refusing to auto-commit: .git/COMMIT_EDITMSG holds a stranded prior "
            f"commit attempt with subject {stranded!r} that has not landed. Re-run "
            "the original `git commit` to land the authored message (or clear "
            ".git/COMMIT_EDITMSG to release the guard), then re-run gz git-sync."
        )
        return

    staged_files = [f for f in staged_out.strip().splitlines() if f.strip()]

    # GHI #439: enrich the commit body with governance anchors from the staged
    # diff and ledger events accumulated since HEAD. Both are best-effort —
    # failures degrade silently to the pre-enrichment shape so commit-authoring
    # never blocks on enrichment IO.
    rc_diff, diff_text, _err_diff = git_cmd(project_root, "diff", "--cached")
    anchors = (
        _extract_governance_anchors(diff_text, _anchor_resolver(project_root))
        if rc_diff == 0
        else []
    )

    rc_head_ts, head_iso, _err_head_ts = git_cmd(project_root, "log", "-1", "--format=%cI")
    since_iso = head_iso.strip() if rc_head_ts == 0 and head_iso.strip() else None
    ledger_events = _recent_unsynced_ledger_events(project_root, since_iso)

    message = _build_sync_commit_message(staged_files, anchors=anchors, ledger_events=ledger_events)

    rc_commit, out_commit, err_commit = git_cmd(
        project_root,
        "commit",
        "-m",
        message,
    )
    if rc_commit == 0:
        executed.append("git commit")
    else:
        blockers.append(_hook_failure_detail(out_commit, err_commit, "Auto-commit failed."))


def _pull_if_needed(
    project_root: Path,
    remote: str,
    target_branch: str,
    blockers: list[str],
    executed: list[str],
) -> None:
    """Pull branch updates if local branch is behind/diverged after sync actions.

    State is read here rather than threaded in from ``_plan_git_sync`` because the
    ceremony's own auto-commit mutates it. A clean behind-N clone becomes genuinely
    diverged the moment ``_commit_staged_changes`` lands (``ahead`` 0 -> 1), so the
    pre-commit plan's ``--ff-only`` aborts with ``fatal: Not possible to
    fast-forward`` — the commit stays, the pull never runs, and the ceremony
    refuses to resolve the divergence it just created (GHI #720).

    The sibling ``_push_if_ahead`` has always recomputed for exactly this reason
    ("Push only when branch is ahead after sync actions"); this applies the same
    rule one step earlier, where the mutation actually happens.
    """
    if blockers:
        return

    state = _compute_git_sync_state(project_root, target_branch, remote)
    diverged = bool(state["diverged"])
    behind = int(state["behind"])
    if not (diverged or behind > 0):
        return

    if diverged:
        rc_pull, _out_pull, err_pull = git_cmd(
            project_root, "pull", "--rebase", remote, target_branch
        )
        pull_cmd = f"git pull --rebase {remote} {target_branch}"
    else:
        rc_pull, _out_pull, err_pull = git_cmd(
            project_root, "pull", "--ff-only", remote, target_branch
        )
        pull_cmd = f"git pull --ff-only {remote} {target_branch}"

    if rc_pull == 0:
        executed.append(pull_cmd)
    else:
        blockers.append(err_pull or "Pull failed.")


def _push_if_ahead(
    project_root: Path,
    remote: str,
    target_branch: str,
    allow_push: bool,
    blockers: list[str],
    *,
    executed: list[str],
) -> None:
    """Push only when branch is ahead after sync actions."""
    if blockers or not allow_push:
        return

    post_state = _compute_git_sync_state(project_root, target_branch, remote)
    if post_state["ahead"] <= 0:
        return

    rc_push, out_push, err_push = git_cmd(project_root, "push", remote, target_branch)
    if rc_push == 0:
        executed.append(f"git push {remote} {target_branch}")
    else:
        blockers.append(_hook_failure_detail(out_push, err_push, "Push failed."))


def _run_post_sync_lint(
    project_root: Path,
    run_lint_gate: bool,
    blockers: list[str],
    executed: list[str],
    warnings: list[str],
) -> None:
    """Run lint once more to confirm repository is clean after sync."""
    if blockers or not run_lint_gate:
        return

    lint_post = run_lint(project_root)
    if lint_post.success:
        executed.append("gz lint (post-sync)")
    else:
        warnings.append("Post-sync lint failed.")


# Scope the sweep guard to exactly the paths `.gzkit/rules/tests.md`
# § TASK-Driven Workflow requires a real `Task:` trailer on. Generated mirrors,
# `.gzkit/` state, docs and config are what the ceremony exists to sweep, so
# guarding those would disarm the verb rather than defend it (GHI #708).
_SWEEP_GUARDED_PREFIXES = ("src/", "tests/")


def _filter_governed_paths(names: Iterable[str]) -> list[str]:
    """Return the names that sit in trailer-governed scope, deduplicated.

    Set semantics, not list: the probes overlap by design — a file both staged
    and further modified is reported by two of them — and the guard's subject is
    *which* paths are governed, never how many reads mentioned each one.

    Returns:
        Sorted, de-duplicated stripped names that start with a governed prefix.

    """
    return sorted(
        {
            stripped
            for name in names
            if (stripped := name.strip()) and stripped.startswith(_SWEEP_GUARDED_PREFIXES)
        }
    )


# The three reads whose union is exactly what `git add -A` would stage: the
# index, the tracked-but-unstaged worktree, and untracked files. Each emits a
# bare path per line, so `_filter_governed_paths` consumes all three with one
# scope test — `git status --porcelain` would pack a status prefix, ` -> ` rename
# arrows, and `core.quotePath` escaping into one stream and buy three parsing
# hazards for a single call saved.
_SWEEP_SCOPE_PROBES: tuple[tuple[str, ...], ...] = (
    ("diff", "--cached", "--name-only"),
    ("diff", "--name-only"),
    ("ls-files", "--others", "--exclude-standard"),
)


def _sweep_governed_paths(project_root: Path) -> list[str]:
    """Return the `src/`/`tests/` paths `git add -A` would stage.

    Reads what is *about to be* staged, not what is already staged. The
    narrower index-only predicate shipped under GHI #708 and defended only the
    aborted-commit cause; an ordinary dirty worktree — the premise of the
    `--auto-add` flag this guard sits inside — walked past it, and `57bd15f91`
    swept six governed files eighteen days later.

    Fails **open** on a git error from any probe, preserving GHI #708's ratified
    tradeoff: failing closed on an unreadable worktree would strand every sync
    in a repo the guard cannot inspect.

    Returns:
        The governed paths ``git add -A`` would stage; empty when none or when any probe fails.

    """
    names: list[str] = []
    for probe in _SWEEP_SCOPE_PROBES:
        rc, out, _err = git_cmd(project_root, *probe)
        if rc != 0:
            return []
        names.extend(out.splitlines())
    return _filter_governed_paths(names)


def _sweep_guard_message(governed: list[str]) -> str:
    """Three-part recovery prose per `.gzkit/rules/guardrail-feedback-prose.md`."""
    listed = "\n".join(f"    {path}" for path in governed)
    return (
        "Refusing `git add -A`: the sweep would stage changes in "
        f"trailer-governed scope:\n{listed}\n"
        "`gz git-sync` commits under `chore: … (gz git-sync)` with "
        "`Task: TASK-gz-git-sync`, but `.gzkit/rules/tests.md` § TASK-Driven "
        "Workflow scopes the mandatory `Task:` trailer to exactly `src/**` and "
        "`tests/**`: 'Ceremony: and Eval-feedback-source: no longer substitute "
        "for Task: on src/tests scope'. `gz validate --commit-trailers` would "
        "still exit 0, so the mis-attribution is invisible to enforcement — and "
        "`git log --grep='^fix('`, the query that finds direct fixes, cannot see "
        "the result "
        "(GHI #708).\n"
        "Next step: commit the governed work under its own message — "
        "`git commit -m 'fix(<scope>): <summary> (GHI #N)'` with a `Task:` trailer, "
        "confirming it succeeded — then re-run `gz git-sync --apply`."
    )


def _execute_git_sync(
    project_root: Path,
    dirty: bool,
    auto_add: bool,
    run_lint_gate: bool,
    run_test_gate: bool,
    *,
    allow_push: bool,
    remote: str,
    target_branch: str,
    blockers: list[str],
    warnings: list[str],
) -> list[str]:
    """Execute apply-mode sync steps and return executed command list.

    Takes no ahead/behind/diverged parameters: the pull and push steps each read
    that state themselves, because the auto-commit between them changes it
    (GHI #720).

    Returns:
        The git commands executed, in order; empty when blockers were already present or the sweep
        guard refused.

    """
    executed: list[str] = []
    if blockers:
        return executed

    if dirty and auto_add:
        governed = _sweep_governed_paths(project_root)
        if governed:
            blockers.append(_sweep_guard_message(governed))
            return executed
        rc_add, _out_add, err_add = git_cmd(project_root, "add", "-A")
        if rc_add == 0:
            executed.append("git add -A")
        else:
            blockers.append(err_add or "git add -A failed.")

    _run_sync_prechecks(project_root, run_lint_gate, run_test_gate, blockers, executed)
    _commit_staged_changes(project_root, blockers, executed)
    _pull_if_needed(project_root, remote, target_branch, blockers, executed)
    _push_if_ahead(project_root, remote, target_branch, allow_push, blockers, executed=executed)
    _run_post_sync_lint(project_root, run_lint_gate, blockers, executed, warnings)

    return executed


def _register_jsonl_merge_driver(project_root: Path, warnings: list[str]) -> None:
    """Seed the append-only JSONL merge driver before any rebase runs.

    Called before the rebase, not after: this ceremony is what trips the ledger
    conflict, so it is also the one place guaranteed to run in every clone that
    can hit it — including clones that predate the driver, which `gz init` can
    no longer reach (GHI #811).
    """
    if ensure_jsonl_merge_driver(project_root):
        warnings.append(f"Registered git merge driver '{MERGE_DRIVER_NAME}' for append-only JSONL.")


def git_sync(
    branch: str | None,
    remote: str,
    apply: bool,
    run_lint_gate: bool,
    run_test_gate: bool,
    *,
    auto_add: bool,
    allow_push: bool,
    as_json: bool,
    show_skill: bool = False,
) -> None:
    """Sync local branch with remote using a guarded git ritual."""
    if show_skill:
        print(GIT_SYNC_SKILL_PATH)  # noqa: T201
        return

    _enforce_git_sync_skip_policy()
    _config = ensure_initialized()
    project_root = get_project_root()

    rc_repo, inside, err_repo = git_cmd(project_root, "rev-parse", "--is-inside-work-tree")
    if rc_repo != 0 or inside != "true":
        raise GzCliError(err_repo or "Not a git repository.")

    rc_branch, current_branch, err_branch = git_cmd(
        project_root, "rev-parse", "--abbrev-ref", "HEAD"
    )
    if rc_branch != 0:
        raise GzCliError(err_branch or "Could not determine current branch.")

    target_branch = branch or current_branch
    plan = _plan_git_sync(
        project_root=project_root,
        current_branch=current_branch,
        target_branch=target_branch,
        remote=remote,
        apply=apply,
        auto_add=auto_add,
        allow_push=allow_push,
    )
    dirty = cast("bool", plan["dirty"])
    ahead = cast("int", plan["ahead"])
    behind = cast("int", plan["behind"])
    diverged = cast("bool", plan["diverged"])
    actions = cast("list[str]", plan["actions"])
    blockers = cast("list[str]", plan["blockers"])
    warnings = cast("list[str]", plan["warnings"])

    executed: list[str] = []
    if apply:
        _register_jsonl_merge_driver(project_root, warnings)
        executed = _execute_git_sync(
            project_root=project_root,
            dirty=dirty,
            auto_add=auto_add,
            run_lint_gate=run_lint_gate,
            run_test_gate=run_test_gate,
            allow_push=allow_push,
            remote=remote,
            target_branch=target_branch,
            blockers=blockers,
            warnings=warnings,
        )

    result: dict[str, Any] = {
        "branch": target_branch,
        "remote": remote,
        "apply": apply,
        "dirty": dirty,
        "ahead": ahead,
        "behind": behind,
        "diverged": diverged,
        "actions": actions,
        "executed": executed,
        "blockers": blockers,
        "warnings": warnings,
    }

    if as_json:
        print(json.dumps(result, indent=2))  # noqa: T201
        if blockers:
            raise SystemExit(1)
        return

    if not apply:
        console.print("[bold]Git sync plan (dry-run)[/bold]")
    else:
        console.print("[bold]Git sync execution[/bold]")
    console.print(f"  Branch: {target_branch}")
    console.print(f"  Remote: {remote}")
    console.print(f"  ahead={ahead} behind={behind} diverged={diverged} dirty={dirty}")

    console.print("  Actions:")
    for action in actions:
        console.print(f"    - {action}")

    if executed:
        console.print("  Executed:")
        for item in executed:
            console.print(f"    - {item}")

    if warnings:
        console.print("  Warnings:")
        for warning in warnings:
            console.print(f"    - {escape(warning)}")

    if blockers:
        console.print("  Blockers:")
        for blocker in blockers:
            console.print(f"    - {escape(blocker)}")
        raise SystemExit(1)

    if apply:
        console.print("[green]Git sync completed.[/green]")
    else:
        console.print("  Use --apply to execute.")
