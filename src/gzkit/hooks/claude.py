"""Claude Code hook generation and management.

Generates Claude hook settings for governance-safe pre/post edit automation.
"""

import json
import tempfile
from collections.abc import Callable
from contextlib import suppress
from pathlib import Path
from typing import Any

from gzkit.config import GzkitConfig
from gzkit.hooks.core import _ruff_format_dir
from gzkit.hooks.scripts.dispatch import dispatch_stamp_script
from gzkit.hooks.scripts.ghi import _ghi_triage_chat_silence_script
from gzkit.hooks.scripts.lsp import prefer_lsp_script
from gzkit.hooks.scripts.mx import _mx_awareness_script
from gzkit.hooks.scripts.pipeline import (
    _pipeline_completion_reminder_script,
    _plan_audit_gate_script,
    _session_staleness_check_script,
)
from gzkit.hooks.scripts.quality import (
    _post_edit_ruff_script,
    _stop_turn_feedback_script,
    _verifier_pipe_gate_script,
    destructive_command_gate_script,
    uv_python_gate_script,
)
from gzkit.hooks.scripts.routing import (
    _pipeline_gate_script,
    _pipeline_router_script,
)
from gzkit.hooks.scripts.session_exit import (
    _session_exit_bookmark_script,
    _session_start_advisement_script,
)
from gzkit.hooks.scripts.validation import (
    _ledger_writer_script,
    _obpi_completion_validator_script,
)
from gzkit.session_start import orientation_carries_advisement
from gzkit.surface_write import ensure_dir, write_if_changed, write_text_if_changed

# Top-level settings keys whose gzkit-declared entries merge into whatever the
# project already holds, instead of replacing the value outright. A project must
# be able to enable its own plugins without the sync silently reverting them
# (GHI #1070).
_PER_KEY_MERGED_SETTINGS = frozenset({"enabledPlugins"})


def _claude_hooks_readme() -> str:
    """Return the generated local README for the Claude hook surface."""
    return "\n".join(
        [
            "# gzkit Claude Hooks",
            "",
            "Current hook surface in gzkit:",
            "",
            "- `destructive-command-gate.py`",
            "  PreToolUse (`Bash`) hook that refuses a command destroying what",
            "  git cannot restore: a recursive `rm`, a deleting `find` or a forced",
            "  `git clean` outside a temp root, or a `git push` that rewrites or",
            "  deletes remote history. On at every safe-mode level (GHI #1423).",
            "- `verifier-pipe-gate.py`",
            "  PreToolUse (`Bash`) hook that refuses a command piping a verifier",
            "  (`unittest`, `behave`, `mkdocs --strict`, `gz check`, any",
            "  ARB-wrapped verifier) into another process — the shell would",
            "  report the last stage's exit, masking a failing run as green.",
            "  Mechanizes `.gzkit/rules/tests.md` § Verification exit-code",
            "  integrity; `pipefail` / `PIPESTATUS` opt out (GHI #589).",
            "- `dispatch-stamp.py`",
            "  PreToolUse (`Bash`) hook that stamps a subagent's `gz` command",
            "  with the root its dispatch intends, read from the subagent's own",
            "  transcript and the ledger, or the project's root when it has no",
            "  dispatch, so `gz` refuses it anywhere else; a subagent's",
            "  PowerShell `gz` call is denied (ruling 39), and on the Agent",
            "  tool's return it books the subagent's claim (ruling 40), and on",
            "  SubagentStop the end of its dispatch (ruling 115); no permission",
            "  decision, a no-root stamp when gzkit or the decision fails, on at",
            "  every mode level (RP-12 rulings 17, 34, 35, 38, 39, 40, 115).",
            "- `uv-python-gate.py`",
            "  PreToolUse (`Bash|PowerShell`) hook that refuses a command running",
            "  a Python interpreter outside uv (`python3`, `.venv/bin/python`,",
            "  `py`); on at every mode level (operator ruling 2026-12-12).",
            "- `prefer-lsp.py`",
            "  PreToolUse (`Grep|Bash|PowerShell`) hook that denies the first",
            "  text search for a Python symbol in a session and points at the",
            "  ty-backed LSP tool; repeating the search lets it through.",
            "- `session-staleness-check.py`",
            "  PreToolUse (`Write|Edit`) hook that detects stale pipeline",
            "  artifacts from previous sessions and emits warnings.",
            "- `obpi-completion-validator.py`",
            "  PreToolUse (`Write|Edit`) hook that gates OBPI brief completion",
            "  by checking ledger evidence before allowing status changes.",
            "- `plan-audit-gate.py`",
            "  PreToolUse (`ExitPlanMode`) hook that validates the latest",
            "  OBPI plan against `.claude/plans/.plan-audit-receipt.json`.",
            "- `pipeline-router.py`",
            "  PostToolUse (`ExitPlanMode`) hook that routes PASS receipts into",
            "  `uv run gz obpi pipeline`.",
            "- `pipeline-gate.py`",
            "  PreToolUse (`Write|Edit`) hook that blocks `src/` and `tests/`",
            "  writes until the runtime-owned active pipeline marker exists.",
            "- `pipeline-completion-reminder.py`",
            "  PreToolUse (`Bash`) hook that warns before `git commit` and",
            "  `git push` when an active OBPI runtime still appears incomplete.",
            "- `ghi-triage-chat-silence.py`",
            "  PreToolUse (`Bash`) hook that blocks `triage.py --format rank`",
            "  when the assistant's last turn already restated the ranked queue",
            "  as prose (GHI #424).",
            "- `post-edit-ruff.py`",
            "  PostToolUse (`Write|Edit`) hook that runs `gz lint` on",
            "  edited Python files and surfaces findings to stderr (GHI #239).",
            "- `ledger-writer.py`",
            "  PostToolUse (`Write|Edit`) hook that records governance",
            "  artifact edits via `gzkit.hooks.core.record_artifact_edit`.",
            "- `stop-turn-feedback.py`",
            "  Stop (`*`) hook that runs `gz lint` over git-dirty Python",
            "  files at turn end and blocks the stop with agent-actionable",
            "  prose; fail-open, one block per turn (ADR-0.0.70).",
            "- `mx-awareness.py`",
            "  UserPromptSubmit (`*`) hook that injects the MX banner into every",
            "  turn while the MX marker is present; a no-op otherwise, and",
            "  fail-open (ADR-0.0.74).",
            "- `session-start-advisement.py`",
            "  SessionStart (`*`) hook that surfaces the newest handoff and its",
            "  advised steps via `additionalContext`, its one channel. Not",
            "  registered where `scripts/session_orientation.py` exists: the",
            "  orientation carries the advisement. Binds by seeding, never by",
            "  refusing; it ADVISES, and",
            "  since 2026-08-15 that is the WHOLE mechanism — the PreToolUse",
            "  resume gate is retired (operator ruling: a handoff is an advisor,",
            "  not a gate-keeping nanny). `gz handoff decide` still books the",
            "  operator's verbatim ruling to Layer 2 (GHI #757); nothing gates",
            "  on the absence of one.",
            "- `session-exit-bookmark.py`",
            "  SessionEnd (`*`) hook that writes a CHECKPOINT handoff recording",
            "  where the session stopped — the trigger ADR-0.0.65 never",
            "  specified. Fires on `/exit` AND on `clear`. Books, never refuses;",
            "  the bookmark is CHECKPOINT mode so it can never discharge a token",
            "  surrender (GHI #756).",
            "",
            "## Notes",
            "",
            "- The operator-facing `gz-plan-audit` skill and receipt contract are",
            "  ported under `ADR-0.12.0-obpi-pipeline-enforcement-parity`.",
            "- `src/gzkit/pipeline_runtime.py` is the canonical shared runtime used",
            "  by the CLI and generated pipeline hooks.",
            "- The pipeline enforcement hooks are active in `.claude/settings.json`",
            "  with the generated runtime order described below.",
            "",
            "## Registration Order",
            "",
            "- `PreToolUse` `ExitPlanMode`: `plan-audit-gate.py`",
            "- `PostToolUse` `Agent`: `dispatch-stamp.py` (the claim, ruling 40)",
            "- `PostToolUse` `ExitPlanMode`: `pipeline-router.py`",
            "- `PreToolUse` `Write|Edit|NotebookEdit`: `session-staleness-check.py`,",
            "  then `pipeline-gate.py`, then `obpi-completion-validator.py`",
            "- `PreToolUse` `Bash`: `destructive-command-gate.py`,",
            "  then `verifier-pipe-gate.py`,",
            "  then `pipeline-completion-reminder.py`,",
            "  then `ghi-triage-chat-silence.py`, then `dispatch-stamp.py`",
            "- `PreToolUse` `PowerShell`: `dispatch-stamp.py`",
            "- `PreToolUse` `Bash|PowerShell`: `uv-python-gate.py`",
            "- `PreToolUse` `Grep|Bash|PowerShell`: `prefer-lsp.py`",
            "- `PostToolUse` `Edit|Write`: `post-edit-ruff.py`,",
            "  then `ledger-writer.py`",
            "- `Stop` `*`: `stop-turn-feedback.py`",
            "- `SubagentStop` `*`: `dispatch-stamp.py` (the end, ruling 115)",
            "- `UserPromptSubmit` `*`: `mx-awareness.py`",
            "- `SessionStart` `*`: `session-start-advisement.py` (only without",
            "  `scripts/session_orientation.py`)",
            "- `SessionEnd` `*`: `session-exit-bookmark.py`",
            "- Historical intake matrix:",
            "  `docs/design/adr/pre-release/ADR-0.9.0-airlineops-surface-breadth-parity/",
            "claude-hooks-intake-matrix.md`",
            "- Active successor contract:",
            "  `docs/design/adr/pre-release/ADR-0.12.0-obpi-pipeline-enforcement-parity/",
            "claude-pipeline-hooks-parity-matrix.md`",
            "",
        ]
    )


def _write_hook_file(path: Path, content: str, executable: bool = False) -> None:
    """Write a generated Claude hook artifact when its bytes differ.

    Conditional so a caller that merely *inspects* the surface does not move
    all 17 hook files underneath itself (GHI #890); ``chmod`` still runs on
    every call because it moves ctime, never mtime.
    """
    write_text_if_changed(path, content, mode=0o755 if executable else None)


def _hook_command(hooks_dir: str, script: str) -> str:
    """Build a Claude hook command anchored to the project root.

    Claude Code exports ``CLAUDE_PROJECT_DIR`` (the absolute project root)
    into the hook execution environment. Anchoring each script path there
    keeps the hook resolvable even when the Bash tool's tracked cwd drifts
    out of the project root — a bare relative path makes the entire
    PreToolUse/PostToolUse surface fail on any cwd drift (GHI #509).

    Returns:
        A ``uv run python`` command naming the script under ``$CLAUDE_PROJECT_DIR``.

    """
    return f'uv run python "$CLAUDE_PROJECT_DIR/{hooks_dir}/{script}"'


def gzkit_owned_phases() -> tuple[str, ...]:
    """Return the hook phases gzkit owns when merging an adopter's settings.

    Ownership is what makes a hook SHIP. A phase absent from this tuple is
    never written into an adopter's `.claude/settings.json`, so a hook wired
    only in this repository's own settings file reaches nobody — the defect
    GHI #756 found on `SessionStart`, whose orientation scan had been
    hand-wired here since ADR-0.0.65 and delivered to no adopter.

    `SessionEnd` is owned so the exit-beat bookmark is a delivered surface
    rather than a local convenience (GHI #756); `SessionStart` is owned so the
    handoff advisement is (GHI #757); `SubagentStop` is owned so a dispatch's
    end is booked wherever the stamp hook ships (RP-12 ruling 115). Phases NOT
    listed (e.g. `PreCompact`) pass through untouched, which is how an
    adopter's own hooks survive a sync — ownership is deliberately narrow, not
    total. Within an owned phase,
    hooks that do not reference the gzkit hooks directory are preserved
    alongside gzkit's, so a project's own `SessionStart` orientation script
    keeps running.

    Returns:
        The owned phase names.

    """
    return (
        "PreToolUse",
        "PostToolUse",
        "Stop",
        "SubagentStop",
        "UserPromptSubmit",
        "SessionEnd",
        "SessionStart",
    )


def generate_claude_settings(
    config: GzkitConfig, project_root: Path | None = None
) -> dict[str, Any]:
    """Generate .claude/settings.json content.

    Args:
        config: Project configuration.
        project_root: Project root. Where it carries the orientation script, the
            orientation hosts the handoff advisement and no SessionStart hook is
            generated for it (drydock RO-1 act a: one session-start channel).

    Returns:
        Settings dictionary for Claude Code.

    """
    hooks_dir = config.paths.claude_hooks
    settings: dict[str, Any] = {
        "enabledPlugins": {"superpowers@claude-plugins-official": False},
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "ExitPlanMode",
                    "hooks": [
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "plan-audit-gate.py"),
                        }
                    ],
                },
                {
                    # NotebookEdit entered this matcher for the resume gate, which
                    # is RETIRED (operator ruling 2026-08-15). The matcher string is
                    # kept verbatim: the remaining hooks are path-scoped to
                    # src/tests and no-op on a notebook edit, so narrowing it would
                    # be a behaviour-neutral churn that invalidates every pinned
                    # settings assertion for no gain.
                    "matcher": "Write|Edit|NotebookEdit",
                    "hooks": [
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "session-staleness-check.py"),
                        },
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "pipeline-gate.py"),
                        },
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "obpi-completion-validator.py"),
                        },
                    ],
                },
                {
                    "matcher": "Bash",
                    "hooks": [
                        # `handoff-resume-gate.py` was FIRST in this chain and is
                        # gone from the whole surface: off Bash 2026-08-14, off
                        # Write|Edit|NotebookEdit 2026-08-15, when the hook itself
                        # was retired (operator ruling: a handoff is an advisor, not
                        # a gate-keeping nanny). Nothing registers it anywhere now.
                        # The destructive-command gate is first: it refuses before any
                        # other hook acts on a command it would not let run (GHI #1423).
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "destructive-command-gate.py"),
                        },
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "verifier-pipe-gate.py"),
                        },
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "pipeline-completion-reminder.py"),
                        },
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "ghi-triage-chat-silence.py"),
                        },
                        # No other Bash hook rewrites the command, so its place
                        # in this chain carries no meaning.
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "dispatch-stamp.py"),
                        },
                    ],
                },
                {
                    # A subagent's PowerShell gz call is denied, not stamped: the
                    # stamp is measured on Bash only (RP-12 ruling 39).
                    "matcher": "PowerShell",
                    "hooks": [
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "dispatch-stamp.py"),
                        }
                    ],
                },
                {
                    # Refuses a Python interpreter run outside uv, on both shells
                    # (operator ruling 2026-12-12, "RUN ALL PYTHON VIA UV").
                    "matcher": "Bash|PowerShell",
                    "hooks": [
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "uv-python-gate.py"),
                        }
                    ],
                },
                {
                    # Routes Python symbol lookups to the ty-backed LSP tool, the
                    # rule the generated CLAUDE.md states (GHI #1278).
                    "matcher": "Grep|Bash|PowerShell",
                    "hooks": [
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "prefer-lsp.py"),
                        }
                    ],
                },
            ],
            "PostToolUse": [
                {
                    # Books a returned subagent's claim of its dispatch (RP-12
                    # ruling 40); decides nothing.
                    "matcher": "Agent",
                    "hooks": [
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "dispatch-stamp.py"),
                        }
                    ],
                },
                {
                    "matcher": "ExitPlanMode",
                    "hooks": [
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "pipeline-router.py"),
                        }
                    ],
                },
                {
                    "matcher": "Edit|Write",
                    "hooks": [
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "post-edit-ruff.py"),
                        },
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "ledger-writer.py"),
                        },
                    ],
                },
            ],
            "Stop": [
                {
                    "matcher": "*",
                    "hooks": [
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "stop-turn-feedback.py"),
                        }
                    ],
                },
            ],
            "SubagentStop": [
                {
                    # Books the end of the stopping subagent's dispatch (RP-12
                    # ruling 115); decides nothing.
                    "matcher": "*",
                    "hooks": [
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "dispatch-stamp.py"),
                        }
                    ],
                },
            ],
            "UserPromptSubmit": [
                {
                    "matcher": "*",
                    "hooks": [
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "mx-awareness.py"),
                        }
                    ],
                },
            ],
            "SessionStart": [
                {
                    # The entry beat (GHI #757). Surfaces the newest handoff and
                    # its advised steps through additionalContext, its one
                    # channel. Binds by seeding, never by refusing — and since
                    # the PreToolUse resume gate was retired (2026-08-15) that is
                    # the whole mechanism. `gz handoff decide` still books the
                    # operator's ruling; no hook gates on the absence of one.
                    "matcher": "*",
                    "hooks": [
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "session-start-advisement.py"),
                        }
                    ],
                },
            ],
            "SessionEnd": [
                {
                    # The exit beat (GHI #756). Fires on `/exit` AND on `clear`,
                    # which is how the operator moves between tasks inside one
                    # working session and therefore the boundary that loses the
                    # most context. Cannot block by platform contract, which is
                    # the point: it books and leaves.
                    "matcher": "*",
                    "hooks": [
                        {
                            "type": "command",
                            "command": _hook_command(hooks_dir, "session-exit-bookmark.py"),
                        }
                    ],
                },
            ],
        },
    }
    if project_root is not None and orientation_carries_advisement(project_root):
        del settings["hooks"]["SessionStart"]
    return settings


def _is_gzkit_owned_hook(hook_entry: dict[str, Any], hooks_dir: str) -> bool:
    """Return True if a hook entry's command or args reference the gzkit hooks directory.

    An exec-form entry names the interpreter in ``command`` and the script in
    ``args``, so reading ``command`` alone took a gzkit hook for user content
    (GHI #1285).

    Returns:
        True when the entry's ``command`` or any of its ``args`` contains ``hooks_dir``; False
        otherwise.

    """
    parts = [hook_entry.get("command", ""), *hook_entry.get("args", [])]
    return any(hooks_dir in str(part) for part in parts)


def _is_gzkit_owned_group(group: dict[str, Any], hooks_dir: str) -> bool:
    """Return True if all hooks in a matcher group are gzkit-owned."""
    hooks = group.get("hooks", [])
    return bool(hooks) and all(_is_gzkit_owned_hook(h, hooks_dir) for h in hooks)


def _merge_hook_phase(
    existing_groups: list[dict[str, Any]],
    gzkit_groups: list[dict[str, Any]],
    hooks_dir: str,
) -> list[dict[str, Any]]:
    """Merge a single hook phase (PreToolUse or PostToolUse).

    For each matcher that gzkit defines, the gzkit hooks replace all existing
    hooks for that matcher.  User-added hooks within that same matcher group
    are preserved alongside the fresh gzkit hooks.  Matcher groups that gzkit
    does not define keep their USER hooks; any gzkit-owned hook found under
    such a matcher is dropped, and a group left empty disappears.

    That last clause closes the matcher-RENAME orphan.  "Not a matcher gzkit
    defines" was read as "a group the user authored", which is false the moment
    gzkit changes a matcher string: the old group is not user content, it is
    gzkit's own previous output, and preserving it wholesale pins the retired
    matcher forever.  Observed 2026-08-15 — `Write|Edit` survived the rename to
    `Write|Edit|NotebookEdit` carrying four gzkit hooks, so every Write/Edit ran
    `session-staleness-check`, `pipeline-gate`, `obpi-completion-validator` and
    `instruction-router` TWICE, paying four extra `uv run python` interpreter
    starts per edit.  Ownership is decided per HOOK (`_is_gzkit_owned_hook`),
    which is the question that has an answer; matcher identity is not.

    Returns:
        The merged matcher groups for the phase.

    """
    gzkit_by_matcher = {g["matcher"]: g for g in gzkit_groups}
    seen_matchers: set[str] = set()
    merged: list[dict[str, Any]] = []

    for existing_group in existing_groups:
        matcher = existing_group.get("matcher", "")

        if matcher in gzkit_by_matcher:
            if matcher not in seen_matchers:
                # First time seeing this matcher — emit fresh gzkit hooks
                # plus any user-owned hooks from the existing group
                fresh = gzkit_by_matcher[matcher]
                user_hooks = [
                    h
                    for h in existing_group.get("hooks", [])
                    if not _is_gzkit_owned_hook(h, hooks_dir)
                ]
                hooks = list(fresh.get("hooks", [])) + user_hooks
                merged.append({"matcher": matcher, "hooks": hooks})
                seen_matchers.add(matcher)
            # else: duplicate matcher in existing — skip (gzkit version already emitted)
        else:
            # Matcher not gzkit-owned — keep the USER hooks only. A gzkit hook
            # sitting here is orphaned output from a matcher gzkit has since
            # renamed, never user content; carrying it forward duplicates every
            # hook the current matcher already runs.
            user_hooks = [
                h for h in existing_group.get("hooks", []) if not _is_gzkit_owned_hook(h, hooks_dir)
            ]
            if user_hooks:
                merged.append({**existing_group, "hooks": user_hooks})

    # Add any gzkit matchers not present in existing
    for matcher, group in gzkit_by_matcher.items():
        if matcher not in seen_matchers:
            merged.append(group)

    return merged


def merge_settings(
    settings_path: Path,
    gzkit_settings: dict[str, Any],
    hooks_dir: str,
) -> dict[str, Any]:
    """Merge gzkit-generated settings into existing settings.json.

    Preserves user-added hooks and top-level keys. Replaces gzkit-owned
    hook groups with fresh versions.

    Returns:
        The merged settings; ``gzkit_settings`` itself when no existing settings could be read.

    """
    existing: dict[str, Any] = {}
    if settings_path.is_file():
        with suppress(json.JSONDecodeError):
            existing = json.loads(settings_path.read_text(encoding="utf-8"))

    if not existing:
        return gzkit_settings

    # Start with existing settings to preserve user keys
    merged = dict(existing)

    # Merge top-level gzkit keys. gzkit wins on every entry it declares, but
    # keys in _PER_KEY_MERGED_SETTINGS merge entry by entry so a project's own
    # additions survive the sync instead of vanishing from it (GHI #1070).
    for key, value in gzkit_settings.items():
        if key == "hooks":
            continue
        current = merged.get(key)
        mergeable = key in _PER_KEY_MERGED_SETTINGS
        if mergeable and isinstance(value, dict) and isinstance(current, dict):
            merged[key] = {**current, **value}
        else:
            merged[key] = value

    # Merge hooks phase by phase, preserving the existing file's phase
    # order so a sync round-trip on an untouched file is byte-stable.
    existing_hooks = existing.get("hooks", {})
    gzkit_hooks = gzkit_settings.get("hooks", {})
    owned = gzkit_owned_phases()
    merged_hooks: dict[str, list[dict[str, Any]]] = {}

    # Walk existing phases first to lock their order; gzkit-owned phases
    # get the merged content, user-only phases pass through unchanged.
    for phase, groups in existing_hooks.items():
        if phase in owned:
            merged_hooks[phase] = _merge_hook_phase(groups, gzkit_hooks.get(phase, []), hooks_dir)
        else:
            merged_hooks[phase] = groups

    # Append any gzkit-owned phases the existing file did not declare.
    for phase in owned:
        if phase not in merged_hooks:
            merged_hooks[phase] = gzkit_hooks.get(phase, [])

    merged["hooks"] = merged_hooks
    return merged


def _write_hook_dir(
    project_root: Path,
    hooks_path: Path,
    scripts: tuple[tuple[str, Callable[[], str], bool], ...],
) -> list[str]:
    """Render hooks, normalize them with ruff, then write only what changed.

    ``ruff format`` runs on a STAGING copy rather than on ``hooks_path``. Four
    of the generated templates are not ruff-clean, so writing them straight to
    disk and formatting afterwards rewrote each of those files twice per sync:
    once as the raw template, once normalized back to the bytes already there.
    The round trip leaves no trace in ``git status`` or in a bytes comparison,
    and it is what made a read-only ``gz validate --surfaces`` move the hook
    surface underneath its caller (GHI #890). Staging puts the comparison
    after normalization, where it can match.

    Returns:
        The project-relative POSIX path of every hook script, written or already current.

    """
    ensure_dir(hooks_path)
    written: list[str] = []
    with tempfile.TemporaryDirectory(prefix="gzkit-hooks-") as staging_name:
        staging = Path(staging_name)
        for filename, render, _ in scripts:
            (staging / filename).write_bytes(render().encode("utf-8"))
        _ruff_format_dir(staging, project_root)
        for filename, _, executable in scripts:
            target = hooks_path / filename
            write_if_changed(
                target,
                (staging / filename).read_bytes(),
                mode=0o755 if executable else None,
            )
            written.append(target.relative_to(project_root).as_posix())
    return written


#: Hooks gzkit once generated and has retired. A sync deletes them, because the
#: settings merge already drops their registration and a file left behind is a
#: dead hook on disk. Only names gzkit itself wrote belong here.
_RETIRED_HOOKS: tuple[str, ...] = (
    # Read `.github/instructions/`, which nothing renders since GHI #924; Claude
    # loads the same rules natively from `.claude/rules/` (drydock RO-1 act b).
    "instruction-router.py",
    # Hand-wired under this name before the generator delivered it as
    # `prefer-lsp.py` (GHI #1278).
    "prefer_lsp.py",
    # Hand-wired closeout step gate, unregistered 2026-03-30 when the CLI took
    # over step ordering (f999941b9) and left on disk (GHI #1278).
    "ceremony-step-gate.py",
    # Unregistered 2026-05-31 (792bba4ed), yet still rendered by every sync
    # until GHI #1278 retired its template.
    "control-surface-sync.py",
)


def _remove_retired_hooks(hooks_path: Path) -> None:
    """Delete the retired gzkit hooks a previous sync wrote."""
    for name in _RETIRED_HOOKS:
        (hooks_path / name).unlink(missing_ok=True)


def setup_claude_hooks(project_root: Path, config: GzkitConfig | None = None) -> list[str]:
    """Set up Claude Code hooks for the project.

    Args:
        project_root: Project root directory.
        config: Optional configuration. Loaded if not provided.

    Returns:
        List of files created/updated.

    """
    if config is None:
        config = GzkitConfig.load(project_root / ".gzkit.json")

    hooks_path = project_root / config.paths.claude_hooks

    # (filename, renderer, executable). A table rather than repeated
    # write blocks, so the staging pass in ``_write_hook_dir`` can treat every
    # generated hook uniformly.
    scripts: tuple[tuple[str, Callable[[], str], bool], ...] = (
        ("post-edit-ruff.py", _post_edit_ruff_script, True),
        ("plan-audit-gate.py", _plan_audit_gate_script, True),
        ("pipeline-router.py", _pipeline_router_script, True),
        ("pipeline-gate.py", _pipeline_gate_script, True),
        ("pipeline-completion-reminder.py", _pipeline_completion_reminder_script, True),
        ("ghi-triage-chat-silence.py", _ghi_triage_chat_silence_script, True),
        ("prefer-lsp.py", prefer_lsp_script, True),
        ("session-start-advisement.py", _session_start_advisement_script, True),
        ("session-exit-bookmark.py", _session_exit_bookmark_script, True),
        ("destructive-command-gate.py", destructive_command_gate_script, True),
        ("uv-python-gate.py", uv_python_gate_script, True),
        ("verifier-pipe-gate.py", _verifier_pipe_gate_script, True),
        ("dispatch-stamp.py", dispatch_stamp_script, True),
        ("session-staleness-check.py", _session_staleness_check_script, True),
        ("obpi-completion-validator.py", _obpi_completion_validator_script, True),
        ("ledger-writer.py", _ledger_writer_script, True),
        ("stop-turn-feedback.py", _stop_turn_feedback_script, True),
        ("mx-awareness.py", _mx_awareness_script, True),
        ("README.md", _claude_hooks_readme, False),
    )

    if orientation_carries_advisement(project_root):
        scripts = tuple(entry for entry in scripts if entry[0] != "session-start-advisement.py")

    created = _write_hook_dir(project_root, hooks_path, scripts)
    _remove_retired_hooks(hooks_path)

    # Write settings.json — merge to preserve user-added hooks
    gzkit_settings = generate_claude_settings(config, project_root)
    settings_path = project_root / config.paths.claude_settings
    ensure_dir(settings_path.parent)

    merged = merge_settings(settings_path, gzkit_settings, config.paths.claude_hooks)

    write_text_if_changed(settings_path, json.dumps(merged, indent=2) + "\n")

    created.append(settings_path.relative_to(project_root).as_posix())

    return created
