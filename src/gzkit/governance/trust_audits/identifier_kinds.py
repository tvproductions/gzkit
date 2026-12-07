"""Identifier kinds scope: the requirements model § 13.2's table matches the module's classes.

`docs/governance/ieee/requirements-model.md` § 13.2 lists every record kind with its forms and
minimum widths; `gzkit.core.domain.identifiers` holds one class per kind and derives the table of
kinds from them (W14, W34). This scope reads the model's table and compares it, row by row and in
order, with :func:`gzkit.core.domain.identifiers.kind_table`: the kinds, each form written in
backticks in the Form cell, and each number in the Minimum width cell (``none`` reads as no width).
A drift on either side fails, so neither the canon nor the code can move alone (RP-0002; operator,
2026-12-07, verbatim *"A"*: a ``gz validate`` scope, not a unit test).

Registered as ``gz validate --identifier-kinds``; runs in ``gz check`` as the "Identifier kinds"
step. Its mode contract: on at the operational condition, advisory while the vessel is out of
service, as every scope outside the floor.
"""

import re
from typing import TYPE_CHECKING

from gzkit.core.domain.identifiers import KindRow, kind_table
from gzkit.core.validation_rules import ValidationError

if TYPE_CHECKING:
    from pathlib import Path

__all__ = ["MODEL_RELPATH", "audit_identifier_kinds", "check_kind_rows", "read_model_kind_rows"]

MODEL_RELPATH = "docs/governance/ieee/requirements-model.md"
_SECTION = "#### 13.2 Identifiers"
_HEADER = re.compile(r"^\|\s*Kind\s*\|\s*Form\s*\|\s*Minimum width\s*\|")
_BACKTICKED = re.compile(r"`([^`]+)`")
_NUMBER = re.compile(r"\d+")
_SPEC = "RP-0002 (docs/governance/harbor-ro2-identity-seam.md § The identifier module's design)"


def _err(artifact: str, message: str) -> ValidationError:
    return ValidationError(type="identifier_kinds", artifact=artifact, message=message)


def read_model_kind_rows(text: str) -> list[tuple[str, tuple[str, ...], tuple[int, ...]]] | None:
    """Read § 13.2's table of kinds from the requirements model's text.

    Returns:
        ``(kind, forms, widths)`` per row in order, or None when the section or table is absent.

    """
    start = text.find(_SECTION)
    if start < 0:
        return None
    body = text[start + len(_SECTION) :]
    end = body.find("\n#### ")
    lines = (body if end < 0 else body[:end]).splitlines()
    header = next((i for i, line in enumerate(lines) if _HEADER.match(line)), None)
    if header is None:
        return None
    rows: list[tuple[str, tuple[str, ...], tuple[int, ...]]] = []
    for line in lines[header + 2 :]:
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        kind = cells[0].strip("`")
        forms = tuple(_BACKTICKED.findall(cells[1]))
        widths = tuple(int(n) for n in _NUMBER.findall(cells[2]))
        rows.append((kind, forms, widths))
    return rows


def check_kind_rows(
    model: list[tuple[str, tuple[str, ...], tuple[int, ...]]], derived: tuple[KindRow, ...]
) -> list[ValidationError]:
    """Compare the model's rows with the derived table, kind by kind and in order.

    Returns:
        One error per disagreement, each naming the side to correct.

    """
    recovery = (
        f"The requirements model § 13.2 and the identifier module are one rule in two places, "
        f"held equal ({_SPEC}). Correct whichever side is wrong, by ruling where the canon "
        "changes, then re-run `uv run gz validate --identifier-kinds`."
    )
    errors: list[ValidationError] = []
    model_kinds = [kind for kind, _forms, _widths in model]
    code_kinds = [str(row.kind) for row in derived]
    if model_kinds != code_kinds:
        errors.append(
            _err(
                MODEL_RELPATH,
                f"§ 13.2 lists the kinds {model_kinds} and the module's classes are "
                f"{code_kinds}. {recovery}",
            )
        )
        return errors
    for (kind, forms, widths), row in zip(model, derived, strict=True):
        if forms != row.forms:
            errors.append(
                _err(
                    f"{MODEL_RELPATH}::{kind}",
                    f"§ 13.2 writes {kind}'s forms as {list(forms)} and its class declares "
                    f"{list(row.forms)}. {recovery}",
                )
            )
        if widths != row.widths:
            errors.append(
                _err(
                    f"{MODEL_RELPATH}::{kind}",
                    f"§ 13.2 states {kind}'s minimum widths as {list(widths) or 'none'} and its "
                    f"class declares {list(row.widths) or 'none'}. {recovery}",
                )
            )
    return errors


def audit_identifier_kinds(root: Path) -> list[ValidationError]:
    """Hold the requirements model § 13.2's table of kinds to the identifier module's classes.

    Returns:
        Every disagreement, or an error naming a missing model, section or table.

    """
    path = root / MODEL_RELPATH
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return [
            _err(
                MODEL_RELPATH,
                f"{MODEL_RELPATH} cannot be read ({exc}), so § 13.2's table of kinds is held to "
                f"nothing ({_SPEC}). Restore it from git and re-run "
                "`uv run gz validate --identifier-kinds`.",
            )
        ]
    model = read_model_kind_rows(text)
    if model is None or len(model) == 0:
        return [
            _err(
                MODEL_RELPATH,
                f"{MODEL_RELPATH} has no § 13.2 table of kinds (a '{_SECTION}' section holding a "
                f"'| Kind | Form | Minimum width |' table), the identifier rule's one home "
                f"({_SPEC}). Restore the table from git and re-run "
                "`uv run gz validate --identifier-kinds`.",
            )
        ]
    return check_kind_rows(model, kind_table())
