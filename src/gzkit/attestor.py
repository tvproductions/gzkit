"""The project's configured attestor handle (GHI #1036), and the operator's mark on an act.

`.gzkit.json` § `authorship.attestor_handle` is the single source for the value
an omitted `--attestor` records and for what a remedy prints. It is read per
project, so gzkit's own handle and an adopter's never mix: each repository's
`.gzkit.json` carries its own, and `gz init` scaffolds none.

An operator's act, a rung of the change ladder, an answer or a lift of a stop, a repair
package's close or return to service, carries the attestor and the operator's words
verbatim and is refused on a subagent's stamped call (RP-12 rulings 32 and 221 to 225).
`operator_mark` is the one check every such act reads, so the refusals' wording and the
stripping of the words agree.
"""

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from gzkit.config import GzkitConfig

ATTESTOR_TOKEN = "<attestor-handle>"


def configured_attestor_handle(project_root: Path | None = None) -> str | None:
    """Return the configured handle, or None when unset, uninitialized or unreadable.

    An unreadable `.gzkit.json` yields None rather than an error: the verb that
    needs the config reports that failure itself, on its own terms.

    Returns:
        The configured attestor handle; None when `.gzkit.json` is absent or unreadable, or sets no
        handle.

    """
    path = (project_root or Path.cwd()) / ".gzkit.json"
    if not path.is_file():
        return None
    try:
        return GzkitConfig.load(path).authorship.attestor_handle
    except OSError, ValueError:
        return None


def attestor_hint(project_root: Path | None = None) -> str:
    """Return the value a remedy prints for `--attestor`: the handle, else the token."""
    return configured_attestor_handle(project_root) or ATTESTOR_TOKEN


class OperatorMark(BaseModel):
    """The operator's mark on their act, each part stripped and non-blank (RP-12 ruling 225)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    attestor: str = Field(..., min_length=1, description="The operator, `--attestor`")
    operator_text: str = Field(..., min_length=1, description="Their words, `--operator-text`")


class OperatorActRefusal(BaseModel):
    """Why an operator's act is refused: a subagent's stamped call, or a mark left blank."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    message: str = Field(..., description="The refusal, what failed, why, and the next step")
    stamped: bool = Field(..., description="True when the call is stamped as a subagent's")


def stamped_act_refusal(act: str) -> str:
    """Say that an operator's act is refused on a subagent's stamped call (rulings 17, 32).

    Returns:
        The refusal, its subject ``act``.

    """
    return (
        f"{act} is the operator's act, and this call is stamped as a subagent's (RP-12 "
        "rulings 17 and 32): no dispatched agent records it. Report it in the handback; the "
        "main session records it on the operator's words."
    )


def operator_mark(
    act: str,
    attestor: str | None,
    operator_text: str | None,
    *,
    stamped: bool,
    recovery: str,
) -> OperatorMark | OperatorActRefusal:
    """Read the operator's mark on an act, the stamped call refused first (RP-12 225).

    ``act`` names the act as the refusal's subject ("A departure change"); ``recovery``
    is the step that records it again with both marks.

    Returns:
        The stripped mark, or the refusal: a call stamped as a subagent's (rulings 17 and
        32), else an attestor or words blank (rulings 32 and 225).

    """
    if stamped:
        return OperatorActRefusal(message=stamped_act_refusal(act), stamped=True)
    who, words = (attestor or "").strip(), (operator_text or "").strip()
    if not (who and words):
        return OperatorActRefusal(
            message=(
                f"{act} is the operator's act: it carries --attestor and the operator's words "
                "verbatim in --operator-text, both non-blank (RP-12 rulings 32 and 225). "
                f"{recovery}"
            ),
            stamped=False,
        )
    return OperatorMark(attestor=who, operator_text=words)
