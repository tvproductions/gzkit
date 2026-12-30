"""``gz catalog capability``, the capability record's writer.

A capability is written on the operator's word, taking a name and a scope, so a mistyped
code at admission cannot create one (`docs/governance/RP-0011-intake.md`).
The verb takes the capability's family, its name and its scope; its code is the family's
code and the next number of that family (requirements model § 13.2), never typed, and a
retired capability keeps its code, so no number is reused (the record shape ruled on
2026-12-17, the contract's § Rulings of 2026-12-17). The record goes to
`data/catalog/capabilities.json` after the catalog's own checks read the store with it
added, and its save books its fingerprints before and after the write (REQ-0035).

A family the legend does not hold, or a store that is missing, exits 1; a record the
catalog's rules refuse, or a store that already breaks them, exits 3; each writes nothing.
"""

from functools import wraps
from typing import TYPE_CHECKING, NoReturn

from pydantic import ValidationError as PydanticValidationError

from gzkit.cli.formatters import OutputFormatter
from gzkit.commands.common import ensure_initialized, get_project_root
from gzkit.core.exceptions import PolicyBreachError, ResourceNotFoundError
from gzkit.governance.trust_audits.catalog import capability_breaches
from gzkit.models.catalog import CATALOG_FILES, Capability, Catalog, load_catalog
from gzkit.models.catalog_store import catalog_lock, save_store
from gzkit.registries import RegistryError, RegistryJsonError, registry_path

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

_RECOVER = (
    "Nothing was written; correct the call and re-run "
    '`uv run gz catalog capability --family <FAM> --name "<name>" --scope "<one sentence>"`.'
)
_FLAGS = {"family": "--family", "name": "--name", "scope": "--scope"}


def _refuse(failed: str, why: str) -> NoReturn:
    msg = f"{failed} {why} {_RECOVER}"
    raise PolicyBreachError(msg)


def read_catalog(project_root: Path) -> Catalog:
    """Read the catalog, refusing a store that already breaks its rules.

    Returns:
        The catalog.

    Raises:
        PolicyBreachError: A store is not JSON or breaks its model; nothing is written.
        ResourceNotFoundError: A store is missing or unreadable; nothing is written.

    """
    try:
        return load_catalog(project_root)
    except (PydanticValidationError, RegistryJsonError) as exc:
        detail = "; ".join(line.strip() for line in str(exc).splitlines()[:2])
        msg = (
            f"data/catalog/ already breaks the catalog's rules: a store cannot be read as its "
            f"records ({detail}). Repair the store, verify it with `uv run gz validate --catalog`, "
            "then re-run the call."
        )
        raise PolicyBreachError(msg) from exc
    except RegistryError as exc:
        raise ResourceNotFoundError(str(exc)) from exc


def holds_catalog[**P, R](command: Callable[P, R]) -> Callable[P, R]:
    """Run a command that reads the catalog and writes it back as the only one doing so."""

    @wraps(command)
    def held(*args: P.args, **kwargs: P.kwargs) -> R:
        ensure_initialized()
        with catalog_lock(get_project_root()):
            return command(*args, **kwargs)

    return held


def next_capability_code(catalog: Catalog, family: str) -> str:
    """Return the family's next capability code: its code and one past its highest number.

    Every capability of the family counts, a retired one included, so a code is never
    reused (the contract's § Rulings of 2026-12-17).

    Returns:
        The code, `SES1` for a family that holds none yet.

    """
    numbers = [
        int(held.code[len(family) :])
        for held in catalog.capabilities
        if held.family == family and held.code[len(family) :].isdigit()
    ]
    return f"{family}{max(numbers, default=0) + 1}"


def stage_capability(catalog: Catalog, capability: Capability) -> Catalog:
    """Return the catalog with the capability added, refusing a breach of the catalog's rules.

    Returns:
        The catalog as it would read once written.

    Raises:
        PolicyBreachError: The store already breaks its capability rules, or the
            edit would.

    """
    if existing := capability_breaches(catalog):
        msg = (
            f"data/{CATALOG_FILES['capabilities']} already breaks the catalog's rules: "
            f"{' '.join(existing)} Then re-run the call."
        )
        raise PolicyBreachError(msg)
    staged = catalog.model_copy(update={"capabilities": (*catalog.capabilities, capability)})
    if breaches := capability_breaches(staged):
        _refuse(" ".join(breaches), "The catalog's capability rules refuse the record.")
    return staged


def write_capabilities(project_root: Path, base: Catalog, staged: Catalog) -> Path:
    """Write what a command changed in the capabilities, from *base* as it read them.

    Returns:
        The path written.

    """
    save_store(project_root, "capabilities", base, staged)
    return registry_path(project_root, CATALOG_FILES["capabilities"])


@holds_catalog
def catalog_capability_cmd(*, family: str, name: str, scope: str, as_json: bool) -> None:
    """Write one capability with the family's next code.

    Run on the operator's word: a capability is created when its first real outcome needs it. A
    refusal exits 3 and writes nothing.

    Raises:
        ResourceNotFoundError: The family is not in the legend; nothing is written.

    """
    ensure_initialized()
    root = get_project_root()
    catalog = read_catalog(root)
    legend = sorted(held.code for held in catalog.families)
    if family not in legend:
        msg = (
            f"--family {family!r} is not a family data/{CATALOG_FILES['families']} holds "
            f"({', '.join(legend) or 'none'}). A capability names its family in a field, held "
            "to the legend. Re-run with one of the legend's codes."
        )
        raise ResourceNotFoundError(msg)
    try:
        capability = Capability.model_validate(
            {
                "code": next_capability_code(catalog, family),
                "family": family,
                # A blank value is an empty one: a capability is never edited once written,
                # so a whitespace-only name or scope would stand for good and burn its code.
                "name": name if name.strip() else "",
                "scope": scope if scope.strip() else "",
                "retired": False,
            }
        )
    except PydanticValidationError as exc:
        clauses = "; ".join(
            f"{_FLAGS.get(str(error['loc'][0]), str(error['loc'][0]))}: {error['msg']}"
            for error in exc.errors()
        )
        _refuse(
            f"{clauses}.",
            "The capability record is ruled in the contract's § Rulings of 2026-12-17.",
        )
    staged = stage_capability(catalog, capability)
    write_capabilities(root, catalog, staged)
    fmt = OutputFormatter(OutputFormatter.mode_from_flags(json_flag=as_json))
    fmt.emit(
        capability
        if as_json
        else f"Wrote capability {capability.code} ({capability.name}) in family {family}."
    )
