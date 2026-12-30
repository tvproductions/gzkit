"""Session-green-gate declaration audit (ADR-0.0.68 / OBPI-0.0.68-02).

Fail-closed: absent or unparseable .pre-commit-config.yaml is treated as a
violation, never a pass.
"""

from pathlib import Path
from typing import Any

import yaml

from gzkit.advisory import emit_advisory
from gzkit.core.validation_rules import ValidationError
from gzkit.hooks.commit_ledger import (
    hooks_path_git_names,
    recorder_undelivered_reason,
    shared_hooks_dir,
)

_RECOVERY = (
    "Recovery: declare a 'pre-push' stage hook running 'gz check' in "
    ".pre-commit-config.yaml (see ADR-0.0.68 / OBPI-0.0.68-01)."
)


#: The gate's own hook. Required even when a config's type list omits it, because
#: the declaration arm below requires a pre-push `gz check` hook.
_GATE_HOOK_TYPE = "pre-push"

#: pre-commit's own default when a config declares no `default_install_hook_types`.
_PRE_COMMIT_DEFAULT_TYPES = ("pre-commit",)

#: Hook types that RECORD and gate nothing. A missing one is advisory; every
#: other declared type — including one added later that nobody has classified —
#: fails closed, because its absence may lose enforcement. Operator ruling
#: 2026-09-14 on GHI #851, verbatim: "By hook type (Recommended)".
_RECORDING_HOOK_TYPES = frozenset({"prepare-commit-msg", "post-commit"})


def install_command(hook_types: list[str]) -> str:
    """Return the `pre-commit install` invocation delivering every declared hook type.

    Explicit ``--hook-type`` flags rather than a bare install: without a
    ``default_install_hook_types`` list, pre-commit installs only ``pre-commit``,
    leaving the gate's own ``pre-push`` hook undelivered.

    Returns:
        ``uv run pre-commit install`` followed by one ``--hook-type`` flag per entry of
        *hook_types*.

    """
    return "uv run pre-commit install " + " ".join(f"--hook-type {t}" for t in hook_types)


def install_recovery(hook_types: list[str]) -> str:
    """Return the hook-install recovery, naming where pre-commit comes from first.

    Public because two surfaces print it: this module's delivery arm and ``gz init``'s
    activation step. ``install_command`` alone cannot run on a machine without
    pre-commit, which is how GHI #1330 surfaced: the recovery failed with
    "Failed to spawn: pre-commit". The project declares pre-commit as a dev
    dependency, so ``uv sync`` delivers it; an adopter project that does not declare
    it installs it as a uv tool.

    Returns:
        ``uv sync`` (or ``uv tool install pre-commit`` where the project does not
        declare it), then ``install_command(hook_types)``.

    """
    return (
        f"`uv sync`, then `{install_command(hook_types)}` (where the project does not "
        "declare pre-commit as a dependency, run `uv tool install pre-commit` first)"
    )


def _delivery_recovery(hook_types: list[str]) -> str:
    return (
        f"Recovery: {install_recovery(hook_types)}. If it refuses with 'Cowardly refusing to "
        "install hooks with `core.hooksPath` set', run `git config --local --unset-all "
        "core.hooksPath` first, then re-run the install."
    )


def declared_hook_types(project_root: Path) -> list[str]:
    """Return every hook type the project's config installs, plus the gate's own.

    Public because two surfaces must agree on the answer: ``gz init``, which
    installs the hooks, and this module's delivery arm, which verifies them. An
    installer holding its own list is the producer half of GHI #851 — it
    under-installs exactly what the witness would then under-check. An unreadable
    config reads as pre-commit's default; the declaration arm reports it.

    Returns:
        The hook types the config declares plus the gate's own, pre-commit's default when the config
        is unreadable.

    """
    return _declared_hook_types(_read_config(project_root))


def declared_hook_entries(project_root: Path) -> dict[str, str]:
    """Read how each declared hook is wired.

    Public so a reading of how a hook is wired walks the config the way this
    gate does. An unreadable config declares nothing, and the declaration arm
    reports it.

    Returns:
        Each hook's entry by hook id; a remote hook's entry is empty.

    """
    return {hook["id"]: hook.get("entry", "") for hook in _hooks(_read_config(project_root))}


def _read_config(project_root: Path) -> dict[str, object]:
    """Parse the project's pre-commit config.

    Returns:
        The parsed config, or an empty one when it cannot be read.

    """
    try:
        config = yaml.safe_load((project_root / ".pre-commit-config.yaml").read_text("utf-8"))
    except OSError, UnicodeDecodeError, yaml.YAMLError:
        config = None
    return config if isinstance(config, dict) else {}


def _hooks(config: dict[str, Any]) -> list[dict[str, Any]]:
    """Flatten the config's hooks.

    Returns:
        Every hook the config declares, across its repos.

    """
    return [hook for repo in config.get("repos", []) for hook in repo.get("hooks", [])]


def _declared_hook_types(config: dict[str, object]) -> list[str]:
    """Return every hook type this config installs, plus the gate's own."""
    raw = config.get("default_install_hook_types")
    declared = (
        [t for t in raw if isinstance(t, str)]
        if isinstance(raw, list)
        else list(_PRE_COMMIT_DEFAULT_TYPES)
    )
    return declared if _GATE_HOOK_TYPE in declared else [*declared, _GATE_HOOK_TYPE]


def configured_hooks_path(project_root: Path) -> Path | None:
    """Return the worktree's ``core.hooksPath`` override, or None when unset.

    Public because two surfaces must agree on the answer: this module's delivery
    arm (which reads hooks from wherever git actually reads them) and
    ``gz init``'s activation step (which must not spend a subprocess on a
    ``pre-commit install`` that git's own refusal will reject). Where the
    repository's own config names none, Git is asked, for one may come from a file it
    includes or from the user's.

    Returns:
        The ``core.hooksPath`` value, resolved against *project_root* when relative; None when
        neither Git nor a readable ``.git/config`` names one.

    """
    config_path = project_root / ".git" / "config"
    try:
        lines = config_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        lines = []
    for raw in lines:
        key, sep, value = raw.partition("=")
        if sep and key.strip().lower() == "hookspath":
            candidate = Path(value.strip())
            return candidate if candidate.is_absolute() else project_root / candidate
    return hooks_path_git_names(project_root)


#: Installs the hooks that record commits, which `pre-commit install` does not.
_INSTALL_RECORDER = "`uv run -m gzkit.hooks.commit_ledger --install`"


def _effective_hooks_dir(project_root: Path) -> Path | None:
    """Resolve the directory git actually reads hooks from, or None outside a worktree.

    Honors ``core.hooksPath`` rather than assuming ``.git/hooks``: a redirect is
    one of the ways the gate goes undelivered, so assuming the default location
    would blind the check to the exact failure it exists to catch.

    Returns:
        The configured hooks path or ``.git/hooks``, and for a linked worktree, whose ``.git`` is a
        file, what Git answers; None where there is no ``.git``.

    """
    git_dir = project_root / ".git"
    if git_dir.is_file():
        return shared_hooks_dir(project_root)
    if not git_dir.is_dir():
        return None
    # Git's answer first: a later file may override the path the repository's own config names.
    named = hooks_path_git_names(project_root) or configured_hooks_path(project_root)
    return named or git_dir / "hooks"


def _undelivered_reason(hook: Path) -> str | None:
    """Return why *hook* does not deliver pre-commit, or None when it does."""
    if not hook.is_file():
        return "no hook file is installed"
    try:
        body = hook.read_text(encoding="utf-8", errors="replace")
    except OSError:
        body = ""
    return None if "pre-commit" in body else "the hook file is not the pre-commit shim"


def _delivery_errors(project_root: Path, hook_types: list[str]) -> list[ValidationError]:
    """Return errors for every declared hook type not installed on disk.

    A declared hook that was never delivered enforces nothing. This repo ran in
    exactly that state: ``.pre-commit-config.yaml`` declared ``gz-check-pre-push``
    while ``.git/hooks/`` held only stock samples, because a local
    ``core.hooksPath`` made ``pre-commit install`` refuse. The declaration arm
    stayed green the whole time.

    Every type in ``default_install_hook_types`` is checked, never one literal
    (GHI #851): the witness read ``pre-push`` alone while four types were
    declared, so a clone with no ``pre-commit`` hook reported green. A missing
    recording hook is emitted as an advisory rather than returned.

    Returns:
        One finding per declared non-recording hook type that is not delivered (no hook file, or a
        file that is not the pre-commit shim); empty outside a git worktree. An undelivered
        recording hook (``prepare-commit-msg``, ``post-commit``) is emitted as an advisory and never
        returned.

    """
    hooks_dir = _effective_hooks_dir(project_root)
    if hooks_dir is None:
        # Not a git worktree (fixture tree, sdist export) — delivery is not
        # assertable here, and the declaration arm still applies.
        return []
    errors: list[ValidationError] = []
    for hook_type in hook_types:
        reason = _undelivered_reason(hooks_dir / hook_type)
        recovery = _delivery_recovery(hook_types)
        if reason is None and hook_type == "post-commit":
            # The shim alone records nothing: the recorder runs as its legacy
            # hook, outside pre-commit's stash (GHI #1092).
            reason = recorder_undelivered_reason(hooks_dir)
            recovery = f"Recovery: {_INSTALL_RECORDER}."
        elif hook_type in _RECORDING_HOOK_TYPES:
            # pre-commit's own install makes its shim, and none of the hooks gzkit adds to it.
            recovery = f"{recovery} Then run {_INSTALL_RECORDER}."
        if reason is None:
            continue
        artifact = f"{hooks_dir.as_posix()}/{hook_type}"
        if hook_type in _RECORDING_HOOK_TYPES:
            emit_advisory(
                f"session-green-gate: declared '{hook_type}' hook is not delivered — "
                f"{reason} at {artifact}. It records and gates nothing, so this does not "
                f"block; its record is lost until it is installed. {recovery}"
            )
            continue
        errors.append(
            ValidationError(
                type="session_green_gate",
                artifact=artifact,
                message=(
                    f"Declared '{hook_type}' hook is not delivered — {reason} at {artifact}, "
                    f"so the checks it runs are unenforced. {_delivery_recovery(hook_types)}"
                ),
            )
        )
    return errors


def _runs_gz_check(entry: str) -> bool:
    """Return True when *entry* invokes ``gz check`` as a command, not a prefix.

    Token-adjacency match: ``gz`` immediately followed by the bare ``check``
    token. Rejects check-prefixed sibling verbs (e.g. ``gz check-config-paths``)
    that an unbounded substring match would false-pass (#600).

    Returns:
        True when some ``gz`` token is immediately followed by a bare ``check`` token; False
        otherwise.

    """
    tokens = entry.split()
    return any(tokens[i] == "gz" and tokens[i + 1] == "check" for i in range(len(tokens) - 1))


def audit_session_green_gate(
    project_root: Path, *, check_delivery: bool = False
) -> list[ValidationError]:
    """Return errors if the pre-push gz check gate is not declared (and optionally delivered).

    Fails closed when .pre-commit-config.yaml is missing, unparseable, or
    contains no hook with stages: [pre-push] and entry containing 'gz check'.

    When *check_delivery* is set, additionally asserts the declared hook is
    actually installed in the worktree's effective hooks directory. That arm is
    opt-in because a fresh CI checkout legitimately has no hooks installed — CI
    *is* the gate there, it does not push — so making it unconditional would
    fail every CI run. It is enabled on the surfaces that precede a push.

    Returns:
        A single finding when the config is missing, unreadable, malformed or declares no pre-push
        ``gz check`` hook; otherwise the delivery findings when *check_delivery* is set, else an
        empty list.

    """
    config_path = project_root / ".pre-commit-config.yaml"
    if not config_path.exists():
        return [
            ValidationError(
                type="session_green_gate",
                artifact=".pre-commit-config.yaml",
                message=(
                    "Missing .pre-commit-config.yaml — no pre-push gz check hook"
                    f" declared. {_RECOVERY}"
                ),
            )
        ]
    try:
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except OSError, UnicodeDecodeError, yaml.YAMLError:
        return [
            ValidationError(
                type="session_green_gate",
                artifact=".pre-commit-config.yaml",
                message=(
                    "Unparseable .pre-commit-config.yaml — treated as violation"
                    f" (fail-closed). {_RECOVERY}"
                ),
            )
        ]
    if not isinstance(config, dict):
        return [
            ValidationError(
                type="session_green_gate",
                artifact=".pre-commit-config.yaml",
                message=f"Invalid .pre-commit-config.yaml structure. {_RECOVERY}",
            )
        ]
    pre_push_gz_hooks = [
        h
        for h in _hooks(config)
        if "pre-push" in (h.get("stages") or []) and _runs_gz_check(h.get("entry", ""))
    ]
    if not pre_push_gz_hooks:
        return [
            ValidationError(
                type="session_green_gate",
                artifact=".pre-commit-config.yaml",
                message=f"No stages: [pre-push] hook running 'gz check' declared. {_RECOVERY}",
            )
        ]
    return _delivery_errors(project_root, _declared_hook_types(config)) if check_delivery else []
