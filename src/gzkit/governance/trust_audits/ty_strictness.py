"""ty's strictness: every piece ty ships switched off is on, or tracked (GHI #1332).

The operator's ruling of 2026-11-19, verbatim: *"when ty introduces new rules and a
stricter posture, we go strict."* ty ships some rules off (``Default level: ignore`` in
``ty explain rule``) and some ``[tool.ty.analysis]`` options in their permissive state,
and its versioning policy lets a minor release add more. ``data/ty_strictness.json`` is
the inventory: each rule and strictness option this project has not adopted yet, against
the issue that tracks its repair, and every analysis option classified as strictness or
loosening (operator, 2026-12-02: *"A."*, *"maxx ty strictness (within reason)"*).

Read by ``gz validate --astral-discipline``, outside its shrink-only baseline, since the
inventory is the tracking. Refused:

- ``ty-rule-off-untracked``: a rule the installed ty ships at ``ignore`` that
  ``[tool.ty.rules]`` neither sets to ``warn`` or ``error`` nor the inventory tracks;
- ``ty-option-off-untracked``: a strictness option ``[tool.ty.analysis]`` does not set
  to its strict value, and that no issue tracks;
- ``ty-strictness-adopted-but-tracked``: a tracked rule or option already on, whose
  tracking goes;
- ``ty-strictness-unknown``: an inventory rule the installed ty does not ship, or an
  option set in ``[tool.ty.analysis]`` the inventory does not classify;
- ``ty-strictness-inventory``: gzkit's tree without the inventory, or an inventory
  that does not parse.

The rules are read offline from the locked ty (``python -m ty explain rule``). ty's binary
lists no options, so the dependency-currency chore compares ty's published schema with the
inventory daily (``check_currency.py --ty-options``). The rule binds in gzkit's own tree,
and in another project once it carries the inventory.
"""

import functools
import json
import re
import subprocess
import sys
import tomllib
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, ConfigDict, Field
from pydantic import ValidationError as PydanticValidationError

from gzkit.core.validation_rules import ValidationError
from gzkit.executables import resolve_argv
from gzkit.registries import RegistryJsonError, RegistryUnreadableError, load_registry
from gzkit.rules import is_framework_tree

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

INVENTORY_NAME = "ty_strictness.json"
INVENTORY_RELPATH = f"data/{INVENTORY_NAME}"
_TYPE = "astral_discipline"
_RECOVER = "uv run gz validate --astral-discipline"
_WHY = (
    'the operator ruled "when ty introduces new rules and a stricter posture, we go strict" '
    "(2026-11-19), and ty's switched-off strictness is on or tracked (GHI #1332)"
)
#: A rule heading in ``ty explain rule``, followed by its default level.
_RULE_RE = re.compile(r"^# (?P<name>[a-z0-9-]+)\n\nDefault level: (?P<level>[a-z]+)", re.MULTILINE)
_ON_LEVELS = frozenset({"warn", "error"})


class StrictOption(BaseModel):
    """A strictness option: its strict value, and the issue tracking it until it is set."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    strict: bool | str = Field(..., description="The value that turns the option strict")
    issue: int | None = Field(None, gt=0, description="The issue tracking it while it is off")


class Inventory(BaseModel):
    """``data/ty_strictness.json``."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    doc: str = Field(..., alias="_doc", description="What the inventory is")
    rules: dict[str, int] = Field(..., description="Each rule off, keyed to its tracking issue")
    options: dict[str, StrictOption] = Field(..., description="Each strictness option")
    loosening_options: dict[str, str] = Field(
        ..., description="Each option that only loosens checking, with the reason it is"
    )


class RunError(Exception):
    """ty could not list its rules."""


@functools.cache
def shipped_off_rules() -> frozenset[str]:
    """Read the rules the installed ty ships at ``ignore``, from its own table.

    Returns:
        Each rule whose default level is ``ignore``.

    Raises:
        RunError: ty could not start, exited non-zero, or printed no rule table.

    """
    argv = [sys.executable, "-m", "ty", "explain", "rule"]
    try:
        result = subprocess.run(  # noqa: S603 — fixed argv, never a shell
            resolve_argv(argv),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as exc:
        msg = f"ty could not start ({exc}); install the dev group with `uv sync --locked`"
        raise RunError(msg) from exc
    if result.returncode != 0:
        msg = f"`ty explain rule` exited {result.returncode}: {result.stderr.strip()[:200]}"
        raise RunError(msg)
    levels = {m.group("name"): m.group("level") for m in _RULE_RE.finditer(result.stdout)}
    if not levels:
        msg = "`ty explain rule` printed no rule table"
        raise RunError(msg)
    return frozenset(name for name, level in levels.items() if level == "ignore")


def _error(artifact: str, detail: str, fix: str) -> ValidationError:
    return ValidationError(
        type=_TYPE,
        artifact=artifact,
        message=f"[ty-strictness] {detail}: {_WHY}. {fix}, then re-run `{_RECOVER}`.",
    )


def _ty_tables(root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    text = (root / "pyproject.toml").read_text(encoding="utf-8")
    ty = tomllib.loads(text).get("tool", {}).get("ty", {})
    return ty.get("rules", {}), ty.get("analysis", {})


def _rule_errors(inventory: Inventory, on: set[str], off: frozenset[str]) -> list[ValidationError]:
    errors = [
        _error(
            "pyproject.toml",
            f"ty-rule-off-untracked: ty ships `{name}` off and nothing tracks it",
            f'Set `{name} = "error"` under [tool.ty.rules] if the tree passes it, or add it '
            f"to {INVENTORY_RELPATH} rules with the issue tracking its repair",
        )
        for name in sorted(off - on - set(inventory.rules))
    ]
    for name in sorted(inventory.rules):
        if name in on:
            errors.append(
                _error(
                    INVENTORY_RELPATH,
                    f"ty-strictness-adopted-but-tracked: `{name}` is on, yet still tracked",
                    f"Remove `{name}` from {INVENTORY_RELPATH} rules",
                )
            )
        elif name not in off:
            errors.append(
                _error(
                    INVENTORY_RELPATH,
                    f"ty-strictness-unknown: the installed ty ships no rule `{name}` off",
                    f"Remove `{name}` from {INVENTORY_RELPATH} rules, or turn it on if ty "
                    "renamed it",
                )
            )
    return errors


def _option_errors(inventory: Inventory, analysis: dict[str, Any]) -> list[ValidationError]:
    errors: list[ValidationError] = []
    for name, option in sorted(inventory.options.items()):
        adopted = analysis.get(name) == option.strict
        if not adopted and option.issue is None:
            errors.append(
                _error(
                    "pyproject.toml",
                    f"ty-option-off-untracked: `{name}` is not {option.strict!r} and nothing "
                    "tracks it",
                    f"Set `{name} = {json.dumps(option.strict)}` under [tool.ty.analysis] if "
                    f"the tree passes it, or give it an issue in {INVENTORY_RELPATH}",
                )
            )
        elif adopted and option.issue is not None:
            errors.append(
                _error(
                    INVENTORY_RELPATH,
                    f"ty-strictness-adopted-but-tracked: `{name}` is on, yet still tracked",
                    f"Drop the issue from `{name}` in {INVENTORY_RELPATH}",
                )
            )
    known = set(inventory.options) | set(inventory.loosening_options)
    errors.extend(
        _error(
            INVENTORY_RELPATH,
            f"ty-strictness-unknown: [tool.ty.analysis] sets `{name}`, which the inventory "
            "does not classify",
            f"Classify `{name}` in {INVENTORY_RELPATH} as a strictness or a loosening option",
        )
        for name in sorted(set(analysis) - known)
    )
    return errors


def audit_ty_strictness(
    root: Path, off_rules: Callable[[], frozenset[str]] = shipped_off_rules
) -> list[ValidationError]:
    """Refuse ty strictness that is neither on nor tracked (GHI #1332).

    Returns:
        One finding per untracked, stale or unknown item; nothing for a project that is
        not gzkit and carries no inventory.

    """
    try:
        inventory = Inventory.model_validate(load_registry(root, INVENTORY_NAME))
    except RegistryUnreadableError:
        if not is_framework_tree(root):
            return []
        return [
            _error(
                INVENTORY_RELPATH,
                "ty-strictness-inventory: gzkit's tree carries no readable inventory",
                f"Restore {INVENTORY_RELPATH} from git",
            )
        ]
    except (RegistryJsonError, PydanticValidationError) as exc:
        return [
            _error(
                INVENTORY_RELPATH,
                f"ty-strictness-inventory: the inventory does not parse ({exc})",
                "Repair the file",
            )
        ]
    try:
        rules, analysis = _ty_tables(root)
        off = off_rules()
    except tomllib.TOMLDecodeError as exc:
        return [
            _error(
                "pyproject.toml",
                f"ty-strictness-inventory: pyproject.toml does not parse ({exc})",
                "Repair the file",
            )
        ]
    except RunError as exc:
        return [_error(INVENTORY_RELPATH, f"ty-strictness-inventory: {exc}", "Install ty")]
    on = {name for name, level in rules.items() if level in _ON_LEVELS}
    return [*_rule_errors(inventory, on, off), *_option_errors(inventory, analysis)]
