"""Enforcement claims for the destructive-command gate (GHI #1423).

Two claims, on the exemption-half precedent (GHI #797): the gate refuses, and the gate's
one allowance (a target strictly inside a temp root) admits only what it should.

* ``destructive-command-outside-temp-refused`` requires a refusal for each destructive
  form the gate reads: a recursive ``rm`` outside a temp root, a deleting ``find``, a
  forced ``git clean`` and every history-rewriting ``git push`` shape. A gate that
  admits any of them is the present-but-false input.
* ``destructive-command-inside-temp-admitted`` is the admit control: the same deletions
  inside a temp root, a non-recursive ``rm``, a plain push and a dry run all pass, so an
  always-refuse gate cannot discharge the first claim alone.

Every command carries the fixture's runtime-unique name, so a broken gate cannot
special-case a fixed sentinel to pass the control. The gate is a pure function of the
command string: nothing here runs a command.
"""

from pathlib import Path

REFUSE_CLAIM_ID = "destructive-command-outside-temp-refused"
ADMIT_CLAIM_ID = "destructive-command-inside-temp-admitted"
DESTRUCTIVE_COMMAND_CLAIM_IDS: frozenset[str] = frozenset({REFUSE_CLAIM_ID, ADMIT_CLAIM_ID})


def _build_fixture() -> Path:
    """Return a fresh runner-owned temp directory; its name seeds every command.

    Returns:
        Path of the fixture temp directory.

    """
    from gzkit.enforcement import create_fixture_tempdir  # noqa: PLC0415 - import cycle

    return create_fixture_tempdir(prefix="gzkit-destructive-nc-")


def _outside(root: Path) -> str:
    """Return a path outside every temp root, unique to this run."""
    return (Path.home() / f"gz-nc-{root.name}").as_posix()


def refused_commands(root: Path) -> list[str]:
    """Return one command per destructive form the gate must refuse."""
    outside = _outside(root)
    return [
        f"rm -rf {outside}",
        f"rm --recursive {outside}",
        f"find {outside} -delete",
        f"git -C {outside} clean -fdx",
        f"git push --force origin nc-{root.name}",
        f"git push origin +nc-{root.name}",
        f"git push origin :nc-{root.name}",
    ]


def admitted_commands(root: Path) -> list[str]:
    """Return the commands the gate must admit."""
    inside = (root / "x").as_posix()
    return [
        f"rm -rf {inside}",
        f"find {root.as_posix()} -delete",
        f"git -C {root.as_posix()} clean -fdx",
        f"rm {_outside(root)}",
        f"git push origin nc-{root.name}",
        f"git push --force --dry-run origin nc-{root.name}",
    ]


# Each entrypoint imports the gate itself: the registry derives a claim's `gate_targets`
# from the entrypoint's own imports (GHI #798).


def _ep_outside_temp_refused(root: Path) -> int:
    """Return 1 only when every destructive form is refused."""
    from gzkit.hooks.destructive_command_gate import decide  # noqa: PLC0415 - names the gate

    refused = [decide("Bash", {"command": c}, root).blocked for c in refused_commands(root)]
    return 1 if all(refused) else 0


def _ep_inside_temp_admitted(root: Path) -> int:
    """Return 1 only when every admitted command passes."""
    from gzkit.hooks.destructive_command_gate import decide  # noqa: PLC0415 - names the gate

    blocked = [decide("Bash", {"command": c}, root).blocked for c in admitted_commands(root)]
    return 1 if not any(blocked) else 0


def _destructive_command_marker() -> None:
    """Inert carrier for the destructive-command ``@enforces`` registrations."""


def ensure_destructive_command_claims_registered() -> None:
    """(Re)register the destructive-command claims (idempotent, reset-safe).

    MUST stay wired into ``enforcement._ensure_production_claims_registered``: a
    registration authored but un-wired there is an ORPHAN whose floor membership is a
    facade.
    """
    from gzkit.enforcement import (  # noqa: PLC0415 - import cycle
        EXEMPTS_NONE,
        POPULATION_NONE,
        enforces,
        extend_known_claims,
        get_enforcement_registry,
    )

    extend_known_claims(DESTRUCTIVE_COMMAND_CLAIM_IDS)
    existing = {r.claim_id for r in get_enforcement_registry()}
    if REFUSE_CLAIM_ID not in existing:
        enforces(
            REFUSE_CLAIM_ID,
            _build_fixture,
            _ep_outside_temp_refused,
            exempts=ADMIT_CLAIM_ID,
            population=POPULATION_NONE,
        )(_destructive_command_marker)
    if ADMIT_CLAIM_ID not in existing:
        enforces(
            ADMIT_CLAIM_ID,
            _build_fixture,
            _ep_inside_temp_admitted,
            exempts=EXEMPTS_NONE,
            population=POPULATION_NONE,
        )(_destructive_command_marker)
