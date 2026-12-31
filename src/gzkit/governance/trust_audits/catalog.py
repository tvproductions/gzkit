"""Requirements catalog scope, structure checks (RP-0003).

`docs/governance/RP-0003-requirements-store.md` § The witness names one scope,
`gz validate --catalog`. Tranche 1 lands its structure checks:

* each file against its committed schema, so a malformed entry fails;
* codes and ids unique within their file, a retired code included, since a
  retired code is kept precisely so it is never reused;
* each record's parent held by its field, never by its code's spelling: a
  capability's `family` in the legend and an outcome's `capability` in the
  capability store, each code opening with its parent's.

Once the structure holds, tranche 3's edge checks, coverage report and BDD alignment run
from `gzkit.governance.trust_audits.catalog_edges`, over the PRD, the manifest's gates,
the ledger, the features and the tests this module reads. Tranche 4's forward rule then
reads the delivery events since the cutover in `data/catalog/delivery_events.json` and
announces the ones naming no REQ or outcome
(`gzkit.governance.trust_audits.catalog_forward`). RP-0005 adds the work-package store's
checks and reads its two events against it. RP-0012 adds the order store's checks.
REQ-0024 adds the replay: every stored outcome and requirement is read against its last
booked form, so a hand edit fails. REQ-0025 adds the lock's: `gz catalog edit` refuses
an edit of a locked record, and every booked edit is judged here by the same lock, as it
stood when the edit was booked.
"""

import json
import os
import re
import subprocess
import sys
from collections import Counter
from collections.abc import Callable
from datetime import datetime
from itertools import batched
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, NamedTuple, override

from jsonschema import Draft202012Validator
from pydantic import ValidationError as PydanticValidationError

from gzkit.advisory import emit_advisory
from gzkit.catalog_ledger import (
    EDITABLE,
    AdmissionGap,
    BookedForm,
    FormGap,
    admission_gaps,
    booked_forms,
    catalog_forms,
    form_gaps,
    locked_edits,
    satisfied_reqs,
    stale_approvals,
    unapplied_approvals,
    unfinished_starts,
    verified_outcomes,
)
from gzkit.config import GzkitConfig
from gzkit.core.domain.identifiers import DRYDOCK_PACKAGE_NUMBERS, package_short, same_package
from gzkit.core.id_resolver import IdResolutionError, load_identity_context, resolve
from gzkit.core.models import IdKind
from gzkit.core.validation_rules import ValidationError
from gzkit.executables import resolve_argv
from gzkit.governance.brief_path_validity import has_glob_chars
from gzkit.governance.trust_audits.catalog_edges import (
    bdd_awaited,
    bdd_due,
    bdd_findings,
    coverage_gaps,
    decision_findings,
    edge_findings,
    prd_needs,
    undecided_asrs,
)
from gzkit.governance.trust_audits.catalog_forward import forward_rule_reading
from gzkit.governance.trust_audits.catalog_sources import outcome_record_breaches
from gzkit.hooks.commit_ledger import PLAIN_GIT
from gzkit.ledger import Ledger
from gzkit.models.catalog import (
    CATALOG_FILES,
    DELIVERY_EVENTS_FILE,
    GZ_WRITTEN_KINDS,
    ORDER_ID_KINDS,
    ORDER_ID_PATTERN,
    PACKAGE_ID_KINDS,
    REQ_ID_PATTERN,
    WORK_PACKAGE_ID_PATTERN,
    Catalog,
    ContractSpecification,
    Outcome,
    RepairReq,
    WorkPackage,
    load_catalog,
    load_delivery_events,
    refused_files,
)
from gzkit.models.catalog_store import (
    UNKNOWN,
    Entry,
    SavedFile,
    catalog_entries,
    catalog_path,
    field_digests,
    left_copies,
    project_ledger,
    record_name,
    records_in,
    saved_files,
    stored_entries,
)
from gzkit.order_ledger import booked_order_ids
from gzkit.registries import RegistryError, load_registry, registry_path
from gzkit.schemas import load_schema
from gzkit.traceability import scan_catalog_bindings
from gzkit.work_package_ledger import booked_work_package_ids

if TYPE_CHECKING:
    from collections.abc import Collection, Iterable, Iterator, Mapping

_TYPE = "catalog"
_RECOVER = (
    "The catalog's shape is ruled in docs/governance/RP-0003-requirements-store.md "
    "(The store), and its families in docs/governance/ieee/requirements-model.md "
    "(decision 8.3). Correct the file, then re-run `uv run gz validate --catalog`."
)


def _err(kind: str, message: str) -> ValidationError:
    return ValidationError(
        type=_TYPE,
        artifact=f"data/{CATALOG_FILES[kind]}",
        message=f"{message} {_RECOVER}",
        field=kind,
    )


def schema_findings(project_root: Path) -> list[ValidationError]:
    """Read each file through the seam and validate it against its committed schema.

    Returns:
        One finding per file that cannot be read or does not match.

    """
    errors: list[ValidationError] = []
    for kind, name in CATALOG_FILES.items():
        try:
            payload = load_registry(project_root, name)
        except RegistryError as exc:
            errors.append(_err(kind, str(exc)))
            continue
        validator = Draft202012Validator(load_schema(f"catalog_{kind}"))
        problems = sorted(
            f"{'/'.join(str(p) for p in problem.absolute_path) or '(root)'}: {problem.message}"
            for problem in validator.iter_errors(payload)
        )
        if problems:
            errors.append(
                _err(kind, f"data/{name} does not match its schema: {'; '.join(problems)}.")
            )
    return errors


def _duplicates(
    kind: str,
    label: str,
    values: list[str],
    rule: str = "A code is never reused, a retired one included.",
) -> list[ValidationError]:
    repeated = sorted(value for value, count in Counter(values).items() if count > 1)
    if not repeated:
        return []
    return [
        _err(
            kind,
            f"{label} {', '.join(repeated)} appear more than once in data/{CATALOG_FILES[kind]}. "
            f"{rule}",
        )
    ]


def _structure_findings(
    catalog: Catalog, issueless: frozenset[str] = frozenset()
) -> list[ValidationError]:
    errors = _duplicates("families", "Family codes", [f.code for f in catalog.families])
    errors += _duplicates(
        "capabilities", "Capability codes", [c.code for c in catalog.capabilities]
    )
    errors += _duplicates("outcomes", "Outcome codes", [o.code for o in catalog.outcomes])
    errors += _outcome_identity_findings(catalog)
    errors += _duplicates("reqs", "REQ ids", [r.id for r in catalog.reqs])
    errors += _parentage_findings(catalog)
    errors += [_err("reqs", f"{breach} {_REQ_RULINGS}") for breach in req_breaches(catalog)]
    return errors + work_package_findings(catalog, issueless) + order_findings(catalog)


_OUT_ID_RULE = (
    "An outcome's record id is `OUT-nnnn-<slug>` and its number keys it, so neither is reused, "
    "a retired outcome's included (requirements model § 13.6 correction 2)."
)
_FOOTPRINT_WHY = (
    "An outcome's modules are its footprint in a repair package's shape, each a literal path "
    "(the contract's § Rulings of 2026-12-18)."
)


def _outcome_identity_findings(catalog: Catalog) -> list[ValidationError]:
    """Hold each outcome's record id, its number and its modules (§ 13.6)."""
    ids = [outcome.id for outcome in catalog.outcomes]
    errors = _duplicates("outcomes", "Outcome ids", ids, _OUT_ID_RULE)
    numbers = [identifier[: identifier.index("-", 4)] for identifier in sorted(set(ids))]
    errors += _duplicates("outcomes", "Outcome id numbers", numbers, _OUT_ID_RULE)
    pathless = sorted(
        f"{outcome.code} ({module!r})"
        for outcome in catalog.outcomes
        for module in outcome.modules
        if _names_no_path(module)
    )
    if pathless:
        errors.append(
            _err(
                "outcomes",
                f"Outcomes {', '.join(pathless)} declare a module that names no literal path. "
                f"{_FOOTPRINT_WHY}",
            )
        )
    return errors


#: Why each parentage finding is refused, by what it found (the rulings in
#: docs/governance/RP-0011-intake.md; requirements model § 13.2).
_ORPHAN_WHY = "A capability names its family in its `family` field, held to a family record."
_MISFILED_WHY = (
    "A capability's code is its family code and a number, `SES1` (requirements model § 13.2), "
    "and its parent is its `family` field."
)
_HOMELESS_WHY = (
    "An outcome under a capability that has no record is refused; the capability is written "
    "first, on the operator's word (docs/governance/RP-0011-intake.md)."
)
_ASTRAY_WHY = (
    "An outcome's code is its capability's code and a dotted number, `SES1.4`, "
    "and its parent is its `capability` field."
)


def _parentage_findings(catalog: Catalog) -> list[ValidationError]:
    """W3: each capability to its family and each outcome to its capability, by field."""
    legend = {family.code for family in catalog.families}
    held = {capability.code for capability in catalog.capabilities}
    orphans = sorted(c.code for c in catalog.capabilities if c.family not in legend)
    misfiled = sorted(
        c.code
        for c in catalog.capabilities
        if c.family in legend and not c.code.startswith(c.family)
    )
    homeless = sorted(
        f"{o.code} (capability {o.capability})"
        for o in catalog.outcomes
        if o.capability not in held
    )
    astray = sorted(
        o.code
        for o in catalog.outcomes
        if o.capability in held and not o.code.startswith(f"{o.capability}.")
    )
    findings = (
        (
            "capabilities",
            orphans,
            f"name a family the legend in data/{CATALOG_FILES['families']} does not hold",
            _ORPHAN_WHY,
        ),
        ("capabilities", misfiled, "do not open with their family's code", _MISFILED_WHY),
        (
            "outcomes",
            homeless,
            f"name a capability data/{CATALOG_FILES['capabilities']} does not hold",
            _HOMELESS_WHY,
        ),
        ("outcomes", astray, "do not open with their capability's code", _ASTRAY_WHY),
    )
    return [
        _err(kind, f"{kind.capitalize()} {', '.join(codes)} {what}. {why}")
        for kind, codes, what, why in findings
        if codes
    ]


def capability_breaches(catalog: Catalog) -> list[str]:
    """Read the capability records against the catalog's own rules, as `gz catalog capability` must.

    The checks `gz validate --catalog` runs on capabilities: a code is never reused, and each
    capability names a family the legend holds and opens with its code. The writer reads the store
    through these before and after the edit.

    Returns:
        Each breach's message, empty when the capabilities hold.

    """
    codes = [held.code for held in catalog.capabilities]
    found = _duplicates("capabilities", "Capability codes", codes) + _parentage_findings(catalog)
    capabilities = f"data/{CATALOG_FILES['capabilities']}"
    return [finding.message for finding in found if finding.artifact == capabilities]


_REQ_RULINGS = (
    "The rulings define the repair requirement and `supersedes` "
    "(docs/governance/RP-0012-contractor-kit.md)."
)


def _repair_req_breaches(req: RepairReq, catalog: Catalog) -> list[str]:
    """Held on a repair package, answering an issue it carries, aligned to design.

    Returns:
        Each breach as a sentence.

    """
    package = next((wp for wp in catalog.work_packages if wp.id == req.held_on), None)
    if package is None or package.kind != "repair":
        held = "is not in the catalog" if package is None else "is a work package"
        return [f"Repair REQ {req.id} is held on {req.held_on}, which {held}."]
    breaches = []
    if req.problem_report not in package.issues:
        breaches.append(
            f"Repair REQ {req.id} names problem report #{req.problem_report}, which "
            f"{package.id} does not carry."
        )
    designs = {held.id for held in catalog.catalog_reqs()}
    if req.aligns_to is not None and req.aligns_to not in designs:
        breaches.append(
            f"Repair REQ {req.id} aligns to {req.aligns_to}, which is no catalog REQ the "
            "store holds."
        )
    return breaches


def req_breaches(catalog: Catalog) -> list[str]:
    """Read the requirements against the rulings, beside the catalog's own checks.

    Returns:
        Each breach as a sentence, empty when the requirements hold.

    """
    ids = {req.id for req in catalog.reqs}
    breaches = [
        f"{req.id} supersedes {req.supersedes}, which is "
        f"{'itself' if req.supersedes == req.id else 'no REQ the store holds'}."
        for req in catalog.reqs
        if req.supersedes is not None and (req.supersedes == req.id or req.supersedes not in ids)
    ]
    breaches += _supersession_cycles(catalog)
    designs = {held.id for held in catalog.catalog_reqs()}
    breaches += [
        f"Repair REQ {req.id} supersedes catalog REQ {req.supersedes}; a remodel of a catalog "
        "REQ goes through the catalog's path, and a repair REQ supersedes only a repair REQ "
        "."
        for req in catalog.repair_reqs()
        if req.supersedes in designs
    ]
    for req in catalog.repair_reqs():
        breaches += _repair_req_breaches(req, catalog)
    return breaches


def _supersession_cycles(catalog: Catalog) -> list[str]:
    """Refuse a supersession chain that returns to a REQ on it.

    Each chain ends at a REQ nothing supersedes, which the freeze names as the REQ to
    freeze instead; a cycle has no such REQ. A REQ superseding itself is the one-REQ
    cycle ``req_breaches`` already names, so it is left to that sentence.

    Returns:
        One sentence per cycle, naming its REQs, empty when no chain cycles.

    """
    earlier = {req.id: req.supersedes for req in catalog.reqs if req.supersedes is not None}
    cycles: set[tuple[str, ...]] = set()
    for start in earlier:
        path: list[str] = []
        current: str | None = start
        while current is not None and current not in path:
            path.append(current)
            current = earlier.get(current)
        if current is not None and current != path[-1]:
            cycles.add(tuple(sorted(path[path.index(current) :])))
    return [
        f"{', '.join(cycle)} supersede one another in a cycle, so no chain ends at a REQ "
        "nothing supersedes. Correct one `supersedes` in "
        "data/catalog/reqs.json."
        for cycle in sorted(cycles)
    ]


#: The drydock's held packages that may stand with no issue until the minting's act 5 gives
#: each its problem reports (operator, 2026-12-09, "A"); a shrink-only baseline under `data/`.
HELD_ISSUELESS_NAME = "held_package_issue_baseline.json"


def is_held_package(package_id: str) -> bool:
    """Read whether an id is a repair package at a number § 13.3 holds, `RP-0000` to `RP-0015`.

    Returns:
        True for a held repair package's id.

    """
    kind = PACKAGE_ID_KINDS["repair"]
    held = kind.parse(package_id)
    return isinstance(held, kind) and held.number in DRYDOCK_PACKAGE_NUMBERS


def held_issueless(project_root: Path) -> frozenset[str]:
    """Read the held packages the baseline lets stand with no issue yet.

    Returns:
        The listed ids; none when the baseline is absent or unreadable, so the exception
        fails closed and `audit_catalog` names an unreadable baseline.

    """
    if not registry_path(project_root, HELD_ISSUELESS_NAME).is_file():
        return frozenset()
    try:
        return frozenset(
            str(entry) for entry in load_registry(project_root, HELD_ISSUELESS_NAME)["packages"]
        )
    except RegistryError, KeyError, TypeError:
        return frozenset()


def _issueless_findings(catalog: Catalog, issueless: frozenset[str]) -> list[ValidationError]:
    """Read the held-package exception's rules: held numbers only, and a row leaves once it holds.

    Returns:
        One finding per listed id at no held number and per listed package carrying an issue.

    """
    errors = [
        _err(
            "work_packages",
            f"data/{HELD_ISSUELESS_NAME} lists {listed}, which is not a held package: only "
            "RP-0000 to RP-0015, the numbers the requirements model § 13.3 holds, may stand "
            "with no issue until the minting gives each its problem reports. Remove the row.",
        )
        for listed in sorted(issueless)
        if not is_held_package(listed)
    ]
    errors += [
        _err(
            "work_packages",
            f"data/{HELD_ISSUELESS_NAME} lists {package.id}, which now carries issues "
            f"{', '.join(f'#{issue}' for issue in package.issues)}; the baseline only shrinks, "
            "so remove the row.",
        )
        for package in catalog.work_packages
        if package.id in issueless and package.issues
    ]
    return errors


def _unreadable_issueless(project_root: Path) -> list[ValidationError]:
    """Name a held-package baseline that cannot be read, so its fail-closed reading is visible.

    Returns:
        One finding when the file exists and its `packages` list cannot be read, else none.

    """
    try:
        entries = load_registry(project_root, HELD_ISSUELESS_NAME)["packages"]
    except (RegistryError, KeyError, TypeError) as exc:
        return [
            _err(
                "work_packages",
                f"data/{HELD_ISSUELESS_NAME} cannot be read ({exc}), so every held package is "
                "held to name an issue. Restore it from git and re-run "
                "`uv run gz validate --catalog`.",
            )
        ]
    return (
        []
        if isinstance(entries, list)
        else [_err("work_packages", f"data/{HELD_ISSUELESS_NAME}'s packages is not a list.")]
    )


def _kind_breaches(
    package: WorkPackage, outcomes: frozenset[str], issueless: frozenset[str] = frozenset()
) -> list[str]:
    """Hold a work package to its outcome, and a repair to its issues and lane.

    A held package the baseline lists may stand with no issue until the minting's act 5
    (operator, 2026-12-09, "A").

    Returns:
        Each breach, as a clause completing "Work package <id> ...".

    """
    if package.kind == "work":
        breaches = [] if package.outcome is not None else ["names no outcome"]
        if package.outcome is not None and package.outcome not in outcomes:
            breaches.append(f"names outcome {package.outcome}, which the catalog does not hold")
        if package.issues or package.lane:
            breaches.append("holds an issue or a lane, which a work package derives")
        return breaches
    excepted = package.id in issueless and is_held_package(package.id)
    breaches = [] if package.issues or excepted else ["names no issue"]
    if package.lane is None:
        breaches.append("stores no lane")
    if package.outcome is not None:
        breaches.append("names an outcome, which a repair package has in place of none")
    return breaches


def _names_no_path(module: str) -> bool:
    """Read whether a module lacks a literal root.

    Git prints no path starting `./`, `/` or `-`. A glob in the first segment is what
    lets a pattern reach across the tree: `fnmatch`'s `*` crosses `/`, so `*.*` and `s*`
    each cover nearly every file. Requiring a literal root, as a brief's paths have, is
    a rule about the module rather than a sample of what it matches, and any sample
    misses a pattern it does not happen to fit.

    Returns:
        True when the module names no literal path.

    """
    stripped = module.strip()
    if not stripped or stripped.startswith(("./", "/", "-")):
        return True
    return has_glob_chars(stripped.split("/", 1)[0])


def footprint_breaches(package: WorkPackage) -> list[str]:
    """Hold a repair package to its declared paths; a work package reads its outcome's.

    A module that names no path would declare nothing while the refusal at acceptance
    read it as declared.

    Returns:
        Each breach, as a clause completing "Work package <id> ...".

    """
    if package.kind == "work":
        return ["holds modules, which a work package reads from its outcome"] * bool(
            package.modules
        )
    return [
        f"declares module {module!r}, which names no literal path"
        for module in package.modules
        if _names_no_path(module)
    ]


def _record_breaches(package: WorkPackage, reqs: frozenset[str]) -> list[str]:
    """Amendment 4: alteration and departure ids unique, and each departure well formed.

    Returns:
        Each breach, as a clause completing "Work package <id> ...".

    """
    breaches = [
        f"repeats {label} id {value}"
        for label, ids in (
            ("alteration", [a.id for a in package.alterations]),
            ("departure", [d.id for d in package.departures]),
        )
        for value, count in Counter(ids).items()
        if count > 1
    ]
    for departure in package.departures:
        if (departure.duration == "temporary") != (departure.clear_by is not None):
            breaches.append(
                f"departure {departure.id} is {departure.duration} and "
                f"{'lacks' if departure.clear_by is None else 'carries'} a clear-by condition"
            )
        if departure.req is not None and departure.req not in reqs:
            breaches.append(
                f"departure {departure.id} names {departure.req}, absent from the catalog"
            )
    return breaches


def _series_key(identifier: str) -> str:
    """Return an id's sequence and number, `RP-16`, compared by number within its prefix."""
    prefix, number = identifier.split("-")[:2]
    return f"{prefix}-{int(number)}"


def _series_findings(packages: tuple[WorkPackage, ...]) -> list[ValidationError]:
    """Each kind's own id sequence, and each issue in one package only.

    A number is its kind's key, so two packages of a kind sharing one share an id or reuse it
    (requirements model § 13.2, superseding the ruling's one series). The key is the
    identifier module's, so a held legacy id keys the number it becomes: the old names it
    derives from that number resolve to one package (§ 13.3; GHI #1302).

    Returns:
        One finding per repeated number or issue.

    """
    numbers = [package_short(package.id) or package.id for package in packages]
    issues = [f"#{issue}" for package in packages for issue in package.issues]
    errors = _duplicates(
        "work_packages",
        "Work package numbers",
        numbers,
        "Each kind is its own id sequence: a number names one package of its kind, never "
        "reused (requirements model § 13.2).",
    )
    return errors + _duplicates(
        "work_packages",
        "Issues",
        issues,
        "Each issue belongs to exactly one repair package.",
    )


def work_package_findings(
    catalog: Catalog, issueless: frozenset[str] = frozenset()
) -> list[ValidationError]:
    """Read the work-package store against RP-0005's rulings.

    The rulings are `docs/governance/RP-0005-work-packages.md`'s; ``issueless`` is the
    held packages `held_issueless` reads.

    Returns:
        The store's findings, empty when it holds.

    """
    outcomes = frozenset(outcome.id for outcome in catalog.outcomes)
    reqs = frozenset(req.id for req in catalog.reqs)
    errors = _series_findings(catalog.work_packages) + _issueless_findings(catalog, issueless)
    for package in catalog.work_packages:
        breaches = (
            _kind_breaches(package, outcomes, issueless)
            + footprint_breaches(package)
            + _record_breaches(package, reqs)
        )
        if breaches:
            errors.append(
                _err(
                    "work_packages",
                    f"Work package {package.id} ({package.kind}) {'; '.join(breaches)}. "
                    "The operator's rulings set its shape "
                    "(docs/governance/RP-0005-work-packages.md).",
                )
            )
    return errors


def _repeated(values: list[str]) -> list[str]:
    return sorted(value for value, count in Counter(values).items() if count > 1)


def _alias_breaches(catalog: Catalog) -> list[str]:
    """Hold an alias unique within its package, and never an order's or package's id.

    Returns:
        Each breach as a sentence naming its ruling.

    """
    breaches: list[str] = []
    packages = sorted({order.work_package for order in catalog.orders})
    for package in packages:
        aliases = [a for o in catalog.orders if o.work_package == package for a in o.aliases]
        if repeated := _repeated(aliases):
            breaches.append(
                f"Aliases {', '.join(repeated)} name more than one order in {package}; an "
                "alias is unique within its package."
            )
    shaped = [
        alias
        for order in catalog.orders
        for alias in order.aliases
        if re.match(ORDER_ID_PATTERN, alias) or re.match(WORK_PACKAGE_ID_PATTERN, alias)
    ]
    if shaped:
        breaches.append(
            f"Aliases {', '.join(sorted(set(shaped)))} are shaped as an order's or a package's "
            "id; an alias is a specification's short name such as O2."
        )
    return breaches


def order_breaches(catalog: Catalog) -> list[str]:
    """Read the order store against the rulings.

    One id series, compared by number; each alias unique within its package; and each
    order sitting in a package the catalog holds, `WO-` in a work package and `RO-` in a
    repair package (requirements model § 13.2; the RP-0005 ruling of 2026-12-22).

    Returns:
        Each breach as a sentence naming its ruling, empty when the store holds.

    """
    numbers = [_series_key(order.id) for order in catalog.orders]
    breaches = [
        f"Order number {number} names more than one order; each kind is its own id sequence, "
        "a number never reused (requirements model § 13.2)."
        for number in _repeated(numbers)
    ]
    breaches += _alias_breaches(catalog)
    kinds = {package.id: package.kind for package in catalog.work_packages}
    for order in catalog.orders:
        kind = kinds.get(order.work_package)
        if kind is not None and isinstance(
            ORDER_ID_KINDS[kind].parse(order.id), ORDER_ID_KINDS[kind]
        ):
            continue
        breaches.append(
            f"Order {order.id} names {order.work_package}, which "
            f"data/{CATALOG_FILES['work_packages']} does not hold; an order sits in a package "
            "the catalog holds."
            if kind is None
            else f"Order {order.id} sits in {kind} package {order.work_package}; a {kind} "
            f"package's order is {ORDER_ID_KINDS[kind].forms()[0]} (requirements model § 13.2)."
        )
    return breaches


def order_findings(catalog: Catalog) -> list[ValidationError]:
    """Report the order store's breaches as findings of `gz validate --catalog`.

    Returns:
        One finding per breach, empty when the store holds.

    """
    return [
        _err("orders", f"{breach} (docs/governance/RP-0012-contractor-kit.md).")
        for breach in order_breaches(catalog)
    ]


def contract_breach(project_root: Path, contract: str) -> str | None:
    """Say why a contract path is not a readable file inside the project, or None.

    Returns:
        The reason, as a clause completing "the contract ...", or None when it is one.

    """
    relative = Path(contract)
    target = (relative if relative.is_absolute() else project_root / relative).resolve()
    if not target.is_relative_to(project_root.resolve()):
        return f"{contract} lies outside the project"
    if not target.is_file():
        return f"{contract} is not a readable file"
    return None


_RTS_RULINGS = (
    "(contract § Rulings of 2026-12-10, act 4 decision 2, "
    "docs/governance/harbor-pilotage-candidate-2026-10-15.md)"
)


def return_to_service_breaches(catalog: Catalog, project_root: Path) -> list[str]:
    """Read the return to service store against W32 and act 4's decision 2.

    One id sequence, compared by number; each carried package held in the package store,
    and carried once; and a contract specification naming a readable file in the project.

    Returns:
        Each breach as a sentence naming its ruling, empty when the store holds.

    """
    packages = catalog.return_to_service
    breaches = [
        f"Return to service package number {number} names more than one package; each kind "
        f"is its own id sequence, a number never reused (requirements model § 13.2)."
        for number in _repeated([_series_key(rts.id) for rts in packages])
    ]
    held = {package.id for package in catalog.work_packages}
    for rts in packages:
        if repeated := _repeated(list(rts.packages)):
            breaches.append(
                f"{rts.id} carries {', '.join(repeated)} more than once; a package is carried "
                f"once {_RTS_RULINGS}."
            )
        if missing := sorted(set(rts.packages) - held):
            breaches.append(
                f"{rts.id} carries {', '.join(missing)}, which data/"
                f"{CATALOG_FILES['work_packages']} does not hold; a carried package is a "
                f"package the store holds {_RTS_RULINGS}."
            )
        if isinstance(rts.specification, ContractSpecification) and (
            (reason := contract_breach(project_root, rts.specification.contract)) is not None
        ):
            breaches.append(
                f"{rts.id}'s contract {reason}; an incident's specification is its contract "
                f"document {_RTS_RULINGS}."
            )
    return breaches


def return_to_service_findings(catalog: Catalog, project_root: Path) -> list[ValidationError]:
    """Report the return to service store's breaches as findings of `gz validate --catalog`.

    Returns:
        One finding per breach, empty when the store holds.

    """
    return [
        _err("return_to_service", breach)
        for breach in return_to_service_breaches(catalog, project_root)
    ]


def _needs(project_root: Path, config: GzkitConfig) -> tuple[str, ...]:
    """Read the live needs from every PRD under the configured PRD directory."""
    prd_dir = project_root / config.paths.prd
    paths = sorted(prd_dir.glob("PRD-*.md")) if prd_dir.is_dir() else []
    return tuple(need for path in paths for need in prd_needs(path.read_text(encoding="utf-8")))


def _gates(project_root: Path, config: GzkitConfig) -> frozenset[int]:
    """Read the gates the manifest declares across its lanes."""
    manifest = project_root / config.paths.manifest
    if not manifest.is_file():
        return frozenset()
    lanes = json.loads(manifest.read_text(encoding="utf-8")).get("gates", {})
    return frozenset(gate for gates in lanes.values() for gate in gates)


def _governs(project_root: Path, config: GzkitConfig) -> Callable[[str], bool]:
    """Return a check that an id resolves to an ADR through the RP-0002 seam, read once."""
    context = None

    def governs(identifier: str) -> bool:
        nonlocal context
        if context is None:
            ledger = Ledger(project_root / config.paths.ledger)
            context = load_identity_context(ledger, project_root, config.paths.design_root)
        try:
            return resolve(identifier, context).kind is IdKind.ADR
        except IdResolutionError:
            return False

    return governs


def _booked_findings(ledger: Ledger, catalog: Catalog) -> list[ValidationError]:
    """Read the work-package events against the store: a booked package is never dropped.

    An id the ledger names is never reused, so the store keeps its record.

    Returns:
        One finding naming every booked package the store no longer holds.

    """
    held = {package.id for package in catalog.work_packages}
    booked = booked_work_package_ids(ledger)
    if missing := sorted(b for b in booked if not any(same_package(b, h) for h in held)):
        return [
            _err(
                "work_packages",
                f"Work packages {', '.join(missing)} have ledger events but no record in "
                f"data/{CATALOG_FILES['work_packages']}. An id is never reused, "
                "so restore the record.",
            )
        ]
    return []


def booked_req_ids(ledger: Ledger, *, stream: Literal["live", "history"] = "live") -> set[str]:
    """Read every catalog-grammar REQ id the ledger names, so none is ever minted again.

    The minter reads ``history``, a voided row included, so a number never returns
    (GHI #1351).

    A REQ is named by its admission (`catalog_req_admitted`, and its outcome's intake) or, a
    repair REQ, its start (`repair_req_started`), by
    its proof (`req_proof_recorded`), by a package's or an order's freeze baseline, by a
    dispatch's subject (`REQ-nnnn-<slug>@<revision>`) and by an unblock's exit (requirements
    model § 2: an id is never reused).

    Returns:
        The ids, legacy grammars excluded.

    """
    named: set[str] = set()
    for row in ledger.query(stream=stream):
        held = row.extra
        if row.event == "req_proof_recorded":
            named.add(str(held.get("req")))
        elif row.event in {"work_package_transitioned", "order_transitioned"}:
            named |= {str(entry.get("req")) for entry in held.get("baseline") or ()}
        elif row.event == "work_package_dispatched":
            named.add(str(held.get("subject", "")).partition("@")[0])
        elif row.event == "work_package_unblocked" and held.get("req"):
            named.add(str(held["req"]))
        elif row.event in {"catalog_req_admitted", "repair_req_started"}:
            named.add(str(held.get("req")))
        elif row.event == "outcome_transitioned":
            named |= {str(req) for req in held.get("reqs") or ()}
    return {req for req in named if re.match(REQ_ID_PATTERN, req)}


def _booked_order_findings(ledger: Ledger, catalog: Catalog) -> list[ValidationError]:
    """Refuse a store missing an order the ledger names.

    An order is born on the ledger at `opened`, and an id is never reused, so the
    store keeps the record of every order the ledger has booked.

    Returns:
        One finding naming every booked order the store no longer holds.

    """
    if missing := sorted(booked_order_ids(ledger) - {order.id for order in catalog.orders}):
        return [
            _err(
                "orders",
                f"Orders {', '.join(missing)} have ledger events but no record in "
                f"data/{CATALOG_FILES['orders']}. An order is born on the ledger and its id is "
                "never reused, so restore the record.",
            )
        ]
    return []


def _booked_req_findings(ledger: Ledger, catalog: Catalog) -> list[ValidationError]:
    """Refuse a store missing a REQ the ledger names, since an id is never reused (§ 2).

    Returns:
        One finding naming every booked REQ the store no longer holds.

    """
    if missing := sorted(booked_req_ids(ledger) - {req.id for req in catalog.reqs}):
        return [
            _err(
                "reqs",
                f"REQs {', '.join(missing)} are named by ledger events but have no record in "
                f"data/{CATALOG_FILES['reqs']}. An id is never reused (requirements model § 2), "
                "so restore the record.",
            )
        ]
    return []


def audit_catalog(project_root: Path) -> list[ValidationError]:
    """Run the catalog checks; any finding makes the caller exit 3.

    The coverage report is advisory: it is announced and never a finding. The
    forward rule is a finding since RP-0005.

    Returns:
        The schema findings and, beside them, each entry in another form than its last booked
        one; else what `catalog_findings` finds; empty when the catalog is clean.

    """
    _advise_unverified(project_root)
    errors = schema_findings(project_root)
    refused = refused_files(project_root, broken={str(finding.field) for finding in errors})
    if errors or refused:
        named = [
            f for kind, exc in refused.items() for f in _refused_values(project_root, kind, exc)
        ]
        return errors + named + _entry_findings(project_root)
    return catalog_findings(project_root, load_catalog(project_root), advise=True)


def _refused_values(
    project_root: Path, kind: str, refused: PydanticValidationError
) -> list[ValidationError]:
    """Name each value a file's schema passes and its record model refuses (REQ-0031)."""
    held = load_registry(project_root, CATALOG_FILES[kind]).get(kind, [])
    findings = []
    for error in refused.errors():
        where = [str(part) for part in error["loc"]]
        at = next((int(part) for part in error["loc"] if isinstance(part, int)), None)
        entry = held[at] if at is not None and at < len(held) else {}
        name = entry.get("id") or entry.get("code") or "the file"
        findings.append(
            _err(
                kind,
                f"data/{CATALOG_FILES[kind]} holds a value its record refuses, in {name} "
                f"({'.'.join(where)}): {error['msg']}. The file's schema passes it, and nothing "
                "reads the catalog until it is corrected. Bring the field to the content last "
                "booked, or to one it takes.",
            )
        )
    return findings


def _entry_findings(project_root: Path) -> list[ValidationError]:
    """Name each entry of a booked record in another form, though no model reads it (REQ-0023)."""
    config = GzkitConfig.load(project_root / ".gzkit.json")
    ledger = Ledger(project_root / config.paths.ledger)
    booked = booked_forms(ledger)
    entries = [entry for entry in stored_entries(project_root) if entry["id"] in booked]
    return booked_form_findings(entries, ledger)


def _advise_unverified(project_root: Path) -> None:
    """Name every repair REQ whose start is marked unverified, on every run (REQ-0024)."""
    config = GzkitConfig.load(project_root / ".gzkit.json")
    forms = booked_forms(Ledger(project_root / config.paths.ledger))
    if marked := sorted(name for name, form in forms.items() if form.unverified):
        emit_advisory(
            f"catalog-start: {len(marked)} repair REQ(s) hold a start marked unverified: "
            f"{', '.join(marked)}. None is edited until the operator accepts its start with "
            "`uv run gz wp req accept-start <REQ-id> --attestor <human> --operator-text "
            '"<words>"` (REQ-0024).'
        )


def _bdd_findings(
    project_root: Path, catalog: Catalog, ledger: Ledger, *, advise: bool
) -> list[ValidationError]:
    """Refuse the BDD proof that is owed and list the rest (requirements model decision 10)."""
    bindings = scan_catalog_bindings(project_root)
    due = bdd_due(
        catalog,
        satisfied=satisfied_reqs(catalog, ledger),
        verified=verified_outcomes(catalog, ledger),
    )
    if advise and (awaited := bdd_awaited(catalog, due, bindings)):
        emit_advisory(
            f"catalog-bdd: {len(awaited)} record(s) of user-facing outcomes await their feature "
            f"file, tagged scenario or @covers test: {', '.join(awaited)}. Each is refused once "
            "its REQ is SATISFIED or its outcome `verified` (requirements model decision 10)."
        )
    return bdd_findings(due, bindings)


def structure_findings(project_root: Path, catalog: Catalog) -> list[ValidationError]:
    """Run the checks that stand first: while one finds anything, no edge or later check runs.

    Returns:
        The catalog's structure findings; empty when it holds.

    """
    errors = (
        _unreadable_issueless(project_root)
        if registry_path(project_root, HELD_ISSUELESS_NAME).is_file()
        else []
    )
    errors += _structure_findings(catalog, held_issueless(project_root))
    return errors + return_to_service_findings(catalog, project_root)


def reference_findings(project_root: Path, catalog: Catalog) -> list[ValidationError]:
    """Check that every edge and deciding ADR resolves; one finding may name several records.

    Returns:
        The findings of `edge_findings` and `decision_findings`.

    """
    config = GzkitConfig.load(project_root / ".gzkit.json")
    needs, gates = frozenset(_needs(project_root, config)), _gates(project_root, config)
    governs = _governs(project_root, config)
    errors = edge_findings(catalog, needs=needs, gates=gates, governs=governs)
    # A significant REQ's deciding ADR (contract § Rulings of 2026-12-20, operator "A").
    return errors + decision_findings(catalog, governs=governs)


def ledger_findings(
    catalog: Catalog, ledger: Ledger, *, staged: bool = False
) -> list[ValidationError]:
    """Read where the store and the ledger disagree.

    A ``staged`` catalog is not read against the last booked forms, as `catalog_findings` says.

    Returns:
        Every booked record the store lacks, unfinished write, edit booked around the lock and
        record in another form than its last booked one.

    """
    errors = _booked_findings(ledger, catalog) + _booked_req_findings(ledger, catalog)
    errors += _booked_order_findings(ledger, catalog)
    errors += unfinished_write_findings(catalog, ledger)
    errors += locked_edit_findings(catalog, ledger)
    return errors if staged else errors + booked_form_findings(catalog_forms(catalog), ledger)


def catalog_findings(
    project_root: Path,
    catalog: Catalog,
    *,
    advise: bool = False,
    staged: bool = False,
    past_structure: bool = False,
) -> list[ValidationError]:
    """Run every check after the schemas on a catalog already read, held or staged.

    `gz validate --catalog` reads the store through it; a catalog writer reads the catalog as
    it would stand once written, so it refuses what the check would. A
    ``staged`` catalog holds a change the ledger does not hold yet, so it alone is not read
    against the last booked forms. ``past_structure`` reads the remaining checks though a
    structure finding stands, for a resume to judge the records it restores on all of them.

    Returns:
        The structure findings and, beside them, where the store and the ledger differ
        (REQ-0023), the edge, BDD and forward checks waiting on the structure; every finding
        when there are none or when ``past_structure``; empty when clean.

    """
    config = GzkitConfig.load(project_root / ".gzkit.json")
    ledger = Ledger(project_root / config.paths.ledger)
    structure = structure_findings(project_root, catalog)
    if structure and not past_structure:
        return structure + ledger_findings(catalog, ledger, staged=staged)
    needs = _needs(project_root, config)
    errors = structure + reference_findings(project_root, catalog)
    if advise and (undecided := undecided_asrs(catalog)):
        emit_advisory(
            f"catalog-asr: {len(undecided)} architecturally significant REQ(s) name no deciding "
            f"ADR yet: {', '.join(undecided)}. Name the ADR in decided_by once the decision is "
            "made (contract § Rulings of 2026-12-20)."
        )
    errors += ledger_findings(catalog, ledger, staged=staged)
    if advise and (stale := stale_approvals(catalog, ledger)):
        emit_advisory(
            f"catalog-approval: {len(stale)} outcome(s) changed their statement or REQ set "
            f"since their specification was approved: {', '.join(stale)}. Renew each with "
            "`uv run gz catalog approve <OUT-id> --specification <path> --attestor <you> "
            '--operator-text "<words>"` (requirements model § 13.6 correction 2).'
        )
    errors += [
        _err("outcomes", breach)
        for breach in outcome_record_breaches(catalog, project_root, ledger)
    ]
    if any(outcome.user_facing for outcome in catalog.outcomes):
        errors += _bdd_findings(project_root, catalog, ledger, advise=advise)
    if advise and (gaps := coverage_gaps(catalog, needs)):
        emit_advisory(
            f"catalog-coverage: {len(gaps)} of {len(needs)} PRD needs have no deriving "
            f"REQ: {', '.join(gaps)}"
        )
    errors += _forward_rule_findings(project_root, config, catalog)
    return errors


_RESUME_WHY = (
    "The ledger is written first and the store from it, so a failed store write leaves the "
    "authorized change on the ledger (operator 2026-12-20)."
)


def _gap_message(gap: AdmissionGap) -> str:
    if gap.unestablished or gap.divergent:
        parts = []
        if gap.unestablished:
            parts.append(f"no admitted record of {', '.join(gap.unestablished)}")
        if gap.divergent:
            parts.append(f"{', '.join(gap.divergent)} not in its last booked form")
        return (
            f"Outcome {gap.outcome}'s admission is unfinished and cannot be restored as "
            f"authorized: {'; '.join(parts)}. {_RESUME_WHY} A recovery never finalizes it "
            "otherwise (operator, 2026-12-20): bring each record the store holds to its last "
            "booked form, or put the incomplete admission to the operator."
        )
    return (
        f"Outcome {gap.outcome}'s admission is unfinished: the store lacks "
        f"{', '.join(gap.missing)}. {_RESUME_WHY} Finish it with `uv run gz catalog admit "
        f"--resume {gap.outcome}`."
    )


def _approval_writes(gap: FormGap, booked: BookedForm) -> bool:
    """Read whether `gz catalog approve --resume` writes the specification that differs.

    It reads the store first, so a stored value the model refuses is restored by hand.

    Returns:
        True when the ledger holds a specification and the stored one is another path or none.

    """
    if "specification" not in gap.fields or booked.record.get("specification") is None:
        return False
    held = {f: gap.stored[f] for f in ("specification",) if f in gap.stored}
    others = {f: value for f, value in booked.record.items() if f != "specification"}
    try:
        Outcome.model_validate(others | held)
    except PydanticValidationError:
        return False
    return True


def _form_recovery(gap: FormGap, booked: BookedForm) -> str:
    """Name the step that brings each differing field back, and the edit only where one may."""
    if gap.edit_unwritten:
        return f"finish the edit with `uv run gz catalog edit {gap.name} --resume`"
    if gap.withdrawal_unwritten:
        return f"finish the withdrawal with `uv run gz catalog withdraw {gap.name} --resume`"
    approved = _approval_writes(gap, booked)
    unbooked = [field for field in gap.fields if field not in booked.record]
    written = {*unbooked, *(("specification",) if approved else ())}
    rest = [field for field in gap.fields if field not in written]
    steps = [f"restore {', '.join(rest) if written else 'it'}"] if rest else []
    if unbooked:
        steps.append(f"take out {', '.join(unbooked)}")
    if approved:
        steps.append(f"write specification with `uv run gz catalog approve {gap.name} --resume`")
    if any(field in EDITABLE[gap.model] for field in rest):
        steps.append(f"make a change with `uv run gz catalog edit {gap.name}`")
    return ", and ".join(steps)


def _form_message(gap: FormGap) -> str:
    name = gap.name
    if gap.booked is not None:
        record = gap.booked.record
        held = {field: record[field] for field in gap.fields if field in record}
        holds = [json.dumps(held, ensure_ascii=False)] if held else []
        holds += [f"no {field}" for field in gap.fields if field not in record]
        return (
            f"{name} differs from its last booked form in {', '.join(gap.fields)}. A record "
            "changes only through a verb that books the change first (REQ-0024), so this is a "
            "hand edit, or a booked change whose store write failed. The ledger holds "
            f"{' and '.join(holds)}: {_form_recovery(gap, gap.booked)}."
        )
    if gap.model is RepairReq:
        return (
            f"{name} has no start on the ledger. Every record is read against the form it "
            "started in (REQ-0024). Book the start from the commit that first held it: `uv run "
            f"gz wp req record-start {name} --commit <sha>`."
        )
    verb = "admit" if gap.model is Outcome else "req"
    return (
        f"{name} has no start on the ledger: it was never admitted. Every record is read against "
        "the form it was admitted in (REQ-0024). Take it out of the store and admit it with "
        f"`uv run gz catalog {verb}`."
    )


def booked_form_findings(
    stored: Iterable[Mapping[str, Any]], ledger: Ledger
) -> list[ValidationError]:
    """Refuse a stored outcome or REQ that is not its last booked form (REQ-0024).

    ``stored`` is each record's form, as `form_gaps` reads it.

    Returns:
        One finding per record, naming it and each field that differs.

    """
    return [
        _err("outcomes" if gap.model is Outcome else "reqs", _form_message(gap))
        for gap in form_gaps(stored, ledger)
    ]


def locked_edit_findings(catalog: Catalog, ledger: Ledger) -> list[ValidationError]:
    """Refuse a booked edit of a record that was locked when it was booked (REQ-0025).

    Returns:
        One finding per edit, naming it and what locked the record.

    """
    return [
        _err(
            "reqs" if catalog.outcome_named(row.id) is None else "outcomes",
            f"The edit of {row.id}'s {row.extra['field']} booked at {row.ts} changed a locked "
            f"record: {lock.why} (REQ-0025). `gz catalog edit` refuses it, so the row was booked "
            "around the verb. Void it with `uv run gz ledger correct --subject-event "
            f"catalog_edited --subject-id {row.id} --subject-ts {row.ts} --disposition void "
            "--cause agent-error --reason <text> --attestor <human>`, then restore the store to "
            f"the content `uv run gz validate --catalog` names. {lock.way}",
        )
        for row, lock in locked_edits(catalog, ledger)
    ]


def unfinished_write_findings(catalog: Catalog, ledger: Ledger) -> list[ValidationError]:
    """Name every admission, start and approval the ledger booked and the store lacks.

    Returns:
        One finding per unfinished admission, per unwritten repair REQ and per unapplied
        approval.

    """
    errors = [_err("outcomes", _gap_message(gap)) for gap in admission_gaps(catalog, ledger)]
    errors += [
        _err(
            "reqs",
            f"Repair REQ {req} is booked and the store lacks it. {_RESUME_WHY} Finish it with "
            f"`uv run gz wp req new {package} --resume {req}`.",
        )
        for req, package in unfinished_starts(catalog, ledger).items()
    ]
    errors += [
        _err(
            "outcomes",
            f"Outcome {outcome}'s specification field is not its newest approval's path. "
            f"{_RESUME_WHY} Write it with `uv run gz catalog approve {outcome} --resume`.",
        )
        for outcome in unapplied_approvals(catalog, ledger)
    ]
    return errors


def _forward_rule_findings(
    project_root: Path, config: GzkitConfig, catalog: Catalog
) -> list[ValidationError]:
    """Refuse post-cutover delivery events naming no REQ, outcome or work package.

    Fail-closed since RP-0005 (operator, 2026-10-28: "Fail-closed, legacy
    exempt (Recommended)"): an event naming an OBPI or ADR id is frozen legacy.

    Returns:
        One finding counting the unnamed events by type, or none.

    """
    if not registry_path(project_root, DELIVERY_EVENTS_FILE).is_file():
        return []
    registry = load_delivery_events(project_root)
    rows = [event.model_dump() for event in Ledger(project_root / config.paths.ledger).read_all()]
    outcomes = frozenset(outcome.id for outcome in catalog.outcomes)
    packages = frozenset(package.id for package in catalog.work_packages)
    orders = {order.id: order.work_package for order in catalog.orders}
    reading = forward_rule_reading(rows, registry, outcomes, packages, orders)
    if not reading.unnamed:
        return []
    counts = ", ".join(f"{kind} {count}" for kind, count in reading.unnamed.items())
    return [
        ValidationError(
            type=_TYPE,
            artifact=f"data/{DELIVERY_EVENTS_FILE}",
            message=(
                f"{sum(reading.unnamed.values())} of {reading.read} delivery events since "
                f"{registry.cutover.isoformat()} name no REQ, outcome or work package and no "
                f"OBPI or ADR ({counts}). A delivery event names its REQ, its outcome or its "
                "work package (fail-closed since RP-0005; "
                "docs/governance/RP-0005-work-packages.md). Book the work under a work "
                "package or a REQ, then re-run `uv run gz validate --catalog`."
            ),
            field="delivery_events",
        )
    ]


class OutsideChange(NamedTuple):
    """A record that does not read as gz last left it.

    ``how`` is `changed`, `added` or `removed`; ``fields`` are the fields that differ, empty
    for a whole record.
    """

    path: str
    record: str
    how: str
    fields: tuple[str, ...] = ()

    @property
    def message(self) -> str:
        """Say what was changed, and to restore it."""
        # A name that is no plain word is shown as the file writes it, an empty one included.
        named = (f if f.isidentifier() else json.dumps(f, ensure_ascii=False) for f in self.fields)
        fields = f" ({', '.join(named)})" if self.fields else ""
        said = f"{self.path}: {self.record}{fields} was {self.how} outside gz; restore it."
        # A name may hold half a character, which no stream writes.
        return said.encode("utf-8", "backslashreplace").decode("utf-8")


class UnfinishedSave(NamedTuple):
    """A save that announced itself and never said it ended."""

    path: str
    records: tuple[str, ...]

    @property
    def message(self) -> str:
        """Say what settles it."""
        return (
            f"{self.path}: gz's last save, of {', '.join(self.records)}, did not finish or is "
            "still running. Where its command has a --resume, run that. Where it has none, look "
            "at the file: if the change is not there, run the command again; if it is, the next "
            "gz save of the file settles it."
        )


class KeptCopy(NamedTuple):
    """A copy a save left beside a catalog file, for it may hold an edit no other file has."""

    path: str

    @property
    def message(self) -> str:
        """Say what to do with it."""
        return (
            f"{self.path}: a gz save left this copy, which may hold an edit made while it ran. "
            "Compare it with the catalog file beside it, make any edit it holds again with its gz "
            "command, then delete the copy."
        )


class UnreadFile(NamedTuple):
    """A catalog file that could not be read, so nothing is said of its records."""

    path: str
    cause: str

    @property
    def message(self) -> str:
        """Say that the check did not run for it, and why."""
        said = "The check for catalog changes made outside gz did not run for"
        return f"{said} {self.path}: {self.cause}"


class Reading(NamedTuple):
    """The outside changes, the saves unfinished, and the files with no fingerprint yet.

    ``saved``, ``entries`` and ``head`` are the saves, the records and the commit they were read
    at, one state of all three, which the trace reads too. ``head`` is empty
    before a repository's first commit, and None where Git could not be read.
    """

    changes: tuple[OutsideChange, ...]
    unfinished: tuple[UnfinishedSave, ...]
    unmarked: tuple[str, ...]
    saved: Mapping[str, SavedFile]
    entries: Mapping[str, list[Entry]]
    head: str | None
    kept: tuple[KeptCopy, ...] = ()
    unread: tuple[UnreadFile, ...] = ()


def _record_change(
    path: str, name: str, entry: Entry | None, saved: SavedFile
) -> OutsideChange | None:
    """Compare one record with its fingerprints."""
    marks = saved.records.get(name, {})
    if entry is None:
        gone = any(None not in mark.values for mark in marks.values())
        return OutsideChange(path, name, "removed") if gone else None
    if not saved.knows(name):
        return OutsideChange(path, name, "added")
    now = field_digests(entry)
    fields = tuple(
        field
        for field in sorted({*now, *marks})
        if now.get(field) not in (marks[field].values if field in marks else UNKNOWN)
    )
    return OutsideChange(path, name, "changed", fields) if fields else None


def _file_changes(path: str, entries: list[Entry], saved: SavedFile) -> list[OutsideChange]:
    """Compare one file with its fingerprints; a record held twice is one added."""
    names = [record_name(entry) for entry in entries]
    held = dict(zip(names, entries, strict=True))
    twice = [
        OutsideChange(path, name, "added")
        for name in sorted(held)
        if names.count(name) > 1 and saved.knows(name)
    ]
    found = [
        _record_change(path, name, held.get(name), saved)
        for name in dict.fromkeys([*names, *saved.records])
    ]
    return [*twice, *(change for change in found if change is not None)]


class MovingCatalogError(RuntimeError):
    """The catalog, its ledger or its history changed at every reading of them."""


#: How often the check reads again when something moved while it read.
_READINGS = 20

type _State = tuple[
    str | None, dict[str, SavedFile], dict[str, list[Entry]], list[str], list[UnreadFile]
]


def _one_state(root: Path) -> _State:
    """Read Git's head, the saves and the files as they stood at one moment.

    It takes no lock, which would leave a file behind and hold up a save. Every save books a row
    before it writes a file, so where the head, the saves and the files read the same before and
    after, nothing landed between them.

    Returns:
        The head, the saves, the files' records, the copies left beside them, and the files that
        could not be read.

    Raises:
        MovingCatalogError: Something moved at every reading.

    """

    def read() -> _State:
        head = _head(root)
        saved = saved_files(project_ledger(root))
        entries: dict[str, list[Entry]] = {}
        unread = []
        for kind in GZ_WRITTEN_KINDS:
            try:
                entries[catalog_path(kind)] = catalog_entries(root, kind)
            except (RegistryError, OSError, ValueError, TypeError) as exc:
                unread.append(UnreadFile(catalog_path(kind), " ".join(str(exc).split())))
        return head, saved, entries, left_copies(root), unread

    state = read()
    for _ in range(_READINGS):
        again = read()
        if again == state:
            return state
        state = again
    msg = "the catalog changed each time it was read; run the check again"
    raise MovingCatalogError(msg)


def read_outside_changes(root: Path) -> Reading:
    """Compare the six files with what gz's saves left; reads alone, writes nothing (REQ-0037).

    Returns:
        The outside changes, the saves unfinished, and the files no save has fingerprinted.

    """
    head, saved, entries, copies, unread = _one_state(root)
    paths = map(catalog_path, GZ_WRITTEN_KINDS)
    return Reading(
        tuple(
            change
            for path, held in entries.items()
            if path in saved
            for change in _file_changes(path, held, saved[path])
        ),
        tuple(
            UnfinishedSave(path, tuple(row.extra["records"]))
            for path in paths
            if path in saved and (row := saved[path].unfinished) is not None
        ),
        tuple(path for path in entries if path not in saved),
        saved,
        entries,
        head,
        tuple(map(KeptCopy, copies)),
        tuple(unread),
    )


class GitUnreadableError(RuntimeError):
    """Git could not be read, so no change may be called uncommitted."""


class Maker(NamedTuple):
    """The commit an outside change arrived in, with its Task trailer, package and session.

    ``first_held`` is a shallow clone's oldest commit: it holds all that came before it, so it
    does not show that the change was made there.
    """

    commit: str
    task: str | None
    package: str | None
    session: str | None
    first_held: bool = False

    @override
    def __str__(self) -> str:
        """Say who made it, each part unknown where no record holds it."""
        if self.first_held:
            return (
                f"commit {self.commit[:12]} or one before it, which this shallow clone does not "
                "hold (run `git fetch --unshallow`, then the check again)"
            )
        package = self.package or (f"unknown ({self.task})" if self.task is not None else "unknown")
        return f"commit {self.commit[:12]}, package {package}, session {self.session or 'unknown'}"


class Traced(NamedTuple):
    """An outside change and the commit it arrived in; none where no commit shows it.

    With ``in_doubt``, ``makers`` are the commits that may be the one, and ``uncommitted`` says
    that the change may also not be committed.
    """

    change: OutsideChange
    makers: tuple[Maker, ...] = ()
    in_doubt: bool = False
    uncommitted: bool = False

    @property
    def message(self) -> str:
        """Say what was changed, by whom, and to restore it."""
        named = "; ".join(str(maker) for maker in self.makers)
        if self.in_doubt:
            also = " It may also not be committed." if self.uncommitted else ""
            made = f"One of these made it, their order against gz's last save unknown: {named}."
            return f"{self.change.message} {made}{also}"
        if len(self.makers) > 1:
            return f"{self.change.message} Made in each of these, on lines merged since: {named}."
        made = f"Made in {named}." if named else "No commit shows it."
        return f"{self.change.message} {made}"


class _Step(NamedTuple):
    """One commit to a catalog file, and the records it held."""

    commit: str
    authored: datetime
    committed: datetime
    task: str | None
    entries: list[Entry]
    parents: tuple[int, ...]


class _Placed(NamedTuple):
    """The commits that came after a save, and those that may have, by their place in a history."""

    after: frozenset[int]
    doubtful: frozenset[int]


class _Question(NamedTuple):
    """What a change asks of each commit.

    ``read`` gives the commit's value, ``values`` those that read as fingerprinted, ``clean``
    the ``ts`` of the last clean save, None where no save fingerprinted it, and ``seen`` the
    values the saves up to that one found or left.
    """

    read: Callable[[list[Entry]], object]
    values: Collection[object]
    clean: str | None
    seen: Collection[object]


#: How long one reading of history may take before the check gives it up.
_GIT_SECONDS = 60


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run one read-only git command, its output decoded as git writes it.

    Returns:
        The completed process; the caller reads its exit code.

    Raises:
        GitUnreadableError: Git could not run.

    """
    try:
        return subprocess.run(  # noqa: S603 — the read-only git argv this module builds
            resolve_argv(["git", *PLAIN_GIT, *args]),
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
            timeout=_GIT_SECONDS,
            # A partial clone would fetch what it lacks, which writes, and may wait on a network.
            env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0"},
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        msg = f"git could not run ({exc})"
        raise GitUnreadableError(msg) from exc


def _head(root: Path) -> str | None:
    """Read the commit the project stands at.

    Returns:
        Its id, empty where the branch has no commit yet, and None where Git could not say.

    """
    try:
        named = _git(root, "rev-parse", "--verify", "--quiet", "HEAD")
        if named.returncode == 0:
            return named.stdout.strip()
        # Git exits 1 and says nothing both where the branch has no commit yet and where its
        # record is damaged; only in the first does it still name the branch.
        unborn = named.returncode == 1 and (
            _git(root, "symbolic-ref", "--quiet", "HEAD").returncode == 0
        )
    except GitUnreadableError:
        return None
    return "" if unborn else None


def _text_at(root: Path, commit: str, path: str) -> str | None:
    """Read a file as a commit holds it.

    Returns:
        Its text; None where the commit holds no such file.

    Raises:
        GitUnreadableError: The commit holds the file and Git could not read it.

    """
    # `./` reads from the project, which may sit below its repository's root.
    shown = _git(root, "show", "--no-textconv", f"{commit}:./{path}")
    if shown.returncode == 0:
        return shown.stdout
    listed = _git(root, "ls-tree", "--name-only", commit, "--", f"./{path}")
    if listed.returncode != 0 or listed.stdout.strip():
        msg = f"`git show` exited {shown.returncode}: {shown.stderr.strip()}"
        raise GitUnreadableError(msg)
    return None


def _entries_at(root: Path, commit: str, path: str) -> list[Entry]:
    """Read a catalog file's records as a commit holds them; none where it holds no such file.

    Returns:
        The records.

    Raises:
        GitUnreadableError: The commit holds the file and Git could not read it.

    """
    text = _text_at(root, commit, path)
    if text is None:
        return []
    try:
        held = records_in(text, _kind(path))
    except json.JSONDecodeError:
        return []
    except ValueError as exc:
        msg = f"{path} at {commit[:12]}: {exc}"
        raise GitUnreadableError(msg) from exc
    return [e for e in held if isinstance(e, dict)] if isinstance(held, list) else []


def _kind(path: str) -> str:
    return path.rsplit("/", 1)[-1].removesuffix(".json")


class _Standing(NamedTuple):
    """A change still standing, against a file's history: where each commit falls, what it holds.

    ``away`` are the commits that do not read as fingerprinted.
    """

    steps: list[_Step]
    placed: _Placed
    reads: list[object]
    away: frozenset[int]

    def sources(self, index: int) -> tuple[set[int], bool]:
        """Find the parents a commit may have the change from, and whether it may be its own.

        A parent after the save that holds the change brought it, one with the same value first,
        and a parent in doubt with the same value may have brought it too.
        Beside a parent after the save that reads as fingerprinted, a parent in doubt brought it
        only where it holds the same value.

        Returns:
            The parents to follow, and True where none after the save brought it.

        """
        parents = set(self.steps[index].parents)
        held = parents & self.away
        same = {parent for parent in held if self.reads[parent] == self.reads[index]}
        if index in self.placed.doubtful:
            return held, True
        carried = (same & self.placed.after) or (held & self.placed.after)
        if carried:
            return carried | (same & self.placed.doubtful), False
        return (same if parents & self.placed.after else held) & self.placed.doubtful, True

    def arrivals(self) -> tuple[set[int], set[int]]:
        """Follow the change back to where it arrived, along the parents that hold it.

        Returns:
            The oldest commit after the save it arrived in, one for each line of a merge that
            brought it, and the commits in doubt that may have.

        """
        found: set[int] = set()
        seen: set[int] = set()
        may_hold = self.placed.after | self.placed.doubtful
        waiting = {0} & self.away & may_hold
        while waiting:
            index = waiting.pop()
            seen.add(index)
            parents, own = self.sources(index)
            if own:
                found.add(index)
            waiting |= (parents & may_hold) - seen
        return found & self.placed.after, found & self.placed.doubtful


#: How many commits one `git grep` is asked, so its command line stays short.
_COMMITS_ASKED = 200


class _Tracer:
    """Finds the commit each change arrived in, by what each commit holds (REQ-0038).

    A change still standing came after its field's last clean save, so commits are first placed
    against that save. The save's own ledger row in a commit proves the commit later; dates are
    read only where no row does, and what they cannot settle stays in doubt.
    """

    def __init__(self, root: Path, reading: Reading) -> None:
        """Take the check's own reading, and the sessions of commits from the ledger."""
        ledger = project_ledger(root)
        self._root = root
        self._ledger = ledger.path.relative_to(root).as_posix()
        self._files = reading.saved
        self._head = reading.head
        self._sessions = {
            (row.extra["path"], row.extra["commit"]): row.extra.get("session")
            for row in ledger.query(event_type="artifact_edited")
            if row.extra.get("commit") is not None
        }
        # A package taken out of the store by hand is still named, by the ledger.
        self._packages = {
            *map(record_name, reading.entries.get(catalog_path("work_packages"), [])),
            *getattr(self._files.get(catalog_path("work_packages")), "records", {}),
            *booked_work_package_ids(ledger, stream="history"),
        }
        self._history: dict[str, list[_Step]] = {}
        self._shallow: frozenset[str] | None = None
        self._later: dict[tuple[str, str], frozenset[int]] = {}

    def _package(self, task: str | None) -> str | None:
        """Name the package a Task trailer names, its id whole or before a suffix."""
        named = [
            package
            for package in self._packages
            for part in (task or "").split(",")
            if f"{part.strip()}-".lower().startswith(f"task-{package}-".lower())
        ]
        return max(named, key=len, default=None)

    def _maker(self, path: str, step: _Step) -> Maker:
        session = self._sessions.get((path, step.commit))
        first = step.commit in self._first_held()
        return Maker(step.commit, step.task, self._package(step.task), session, first)

    def _first_held(self) -> frozenset[str]:
        """Read the commits whose parents a shallow clone lacks; none in a whole one.

        Returns:
            Their ids.

        Raises:
            GitUnreadableError: Git did not say where it lists them.

        """
        if self._shallow is None:
            named = _git(self._root, "rev-parse", "--git-path", "shallow")
            if named.returncode != 0:
                msg = f"`git rev-parse` exited {named.returncode}: {named.stderr.strip()}"
                raise GitUnreadableError(msg)
            listed = self._root / named.stdout.strip()
            held = listed.read_text(encoding="utf-8").split() if listed.exists() else []
            self._shallow = frozenset(held)
        return self._shallow

    def _steps(self, path: str) -> list[_Step]:
        """Read the commits that touched a file, each before its parents, a merge with them all.

        Returns:
            The commits.

        Raises:
            GitUnreadableError: Git could not read the history.

        """
        if self._head in {None, ""}:
            return []
        if path not in self._history:
            # The trailer is free text, so it comes last, and a NUL, which it cannot hold, ends it.
            trailer = "%(trailers:key=Task,valueonly,unfold,separator=%x2C)"
            fields = ("%H", "%P", "%aI", "%cI", trailer)
            shape = ("--full-history", "--simplify-merges", "--parents", "--date-order")
            form = f"--format={'%x1f'.join(fields)}"
            log = _git(self._root, "log", "-z", *shape, form, self._head, "--", path)
            if log.returncode != 0:
                msg = f"`git log` exited {log.returncode}: {log.stderr.strip()}"
                raise GitUnreadableError(msg)
            rows = [row.split("\x1f", 4) for row in log.stdout.split("\0") if row]
            place = {row[0]: index for index, row in enumerate(rows)}
            self._history[path] = [
                _Step(
                    commit,
                    datetime.fromisoformat(authored),
                    datetime.fromisoformat(committed),
                    task.strip() or None,
                    _entries_at(self._root, commit, path),
                    tuple(place[parent] for parent in parents.split() if parent in place),
                )
                for commit, parents, authored, committed, task in rows
            ]
        return self._history[path]

    def _with_row(self, path: str, clean: str) -> frozenset[int]:
        """Find the commits whose ledger holds the save's row, asking each by itself.

        A commit may leave out rows its parent held, so none is judged by its neighbors. Git
        answers alike for a ledger without the row and for one it could not read, so a ledger
        without it is shown to be readable first, and one that is not raises.

        Returns:
            Their places in the file's history.

        """
        if (path, clean) not in self._later:
            place = {step.commit: index for index, step in enumerate(self._steps(path))}
            found: set[str] = set()
            for commits in batched(place, _COMMITS_ASKED, strict=False):
                having = self._ledgers_holding(f'"ts":"{clean}"', commits)
                without = set(commits) - having
                for commit in without - self._ledgers_holding("", without):
                    _text_at(self._root, commit, self._ledger)  # empty, absent, or it raises
                found |= having
            self._later[path, clean] = frozenset(place[commit] for commit in found)
        return self._later[path, clean]

    def _ledgers_holding(self, text: str, commits: Collection[str]) -> set[str]:
        """Find which commits' ledgers have a line with a text in it; empty is in every line.

        Returns:
            The commits; one left out may also have a ledger Git could not read.

        Raises:
            GitUnreadableError: Git could not search them.

        """
        if not commits:
            return set()
        ask = ("grep", "-l", "-F", "-e", text)
        read = _git(self._root, *ask, *sorted(commits), "--", self._ledger)
        if read.returncode not in {0, 1}:
            msg = f"`git grep` exited {read.returncode}: {read.stderr.strip()}"
            raise GitUnreadableError(msg)
        return {line.split(":", 1)[0] for line in read.stdout.splitlines()}

    def _placed(self, path: str, asked: _Question) -> _Placed:
        """Place a file's commits against the last clean save, each side of a merge by itself.

        What descends from a commit after the save is after it, and what one before it descends
        from is before it.

        Returns:
            The commits after it, and those neither shown after it nor before it.

        """
        steps = self._steps(path)
        every = range(len(steps))
        if asked.clean is None:
            return _Placed(frozenset(every), frozenset())
        second = datetime.fromisoformat(asked.clean).replace(microsecond=0)
        after = set(self._with_row(path, asked.clean))
        for index in reversed(every):
            step = steps[index]
            unknown = step.authored > second and asked.read(step.entries) not in asked.seen
            if unknown or not after.isdisjoint(step.parents):
                after.add(index)
        before: set[int] = set()
        for index in every:
            if index not in after and (index in before or steps[index].committed < second):
                before.update((index, *steps[index].parents))
        before -= after
        return _Placed(frozenset(after), frozenset({*every} - after - before))

    def _question(self, change: OutsideChange, field: str | None) -> _Question:
        """Ask for one field, or for how often the record is held."""
        saved = self._files[change.path]
        marks = saved.records.get(change.record, {})

        def held(entries: list[Entry]) -> list[Entry]:
            return [entry for entry in entries if record_name(entry) == change.record]

        if field is not None:

            def digest(entries: list[Entry]) -> object:
                named = held(entries)
                return field_digests(named[-1] if len(named) > 0 else None).get(field)

            mark = marks.get(field)
            if mark is None or mark.values == UNKNOWN:
                return _Question(digest, UNKNOWN, None, ())
            return _Question(digest, mark.values, mark.clean, mark.seen)

        def count(entries: list[Entry]) -> object:
            return len(held(entries))

        if not saved.knows(change.record):
            return _Question(count, (0,), None, ())
        known = [mark for mark in marks.values() if mark.values != UNKNOWN]
        absent = any(None in mark.seen for mark in known)
        return _Question(
            count,
            (0, 1) if all(None in mark.values for mark in known) else (1,),
            max(mark.clean for mark in known),
            (0, 1) if absent else (1,),
        )

    def _found(self, change: OutsideChange, field: str | None) -> Traced:
        """Find the commit one field, or the whole record, changed in."""
        asked, steps = self._question(change, field), self._steps(change.path)
        placed = self._placed(change.path, asked)
        reads = [asked.read(step.entries) for step in steps]
        away = frozenset(i for i, value in enumerate(reads) if value not in asked.values)
        makers, doubtful = _Standing(steps, placed, reads, away).arrivals()
        named = sorted({*makers, *doubtful})
        in_doubt = len(doubtful) > 0
        return Traced(
            change,
            tuple(self._maker(change.path, steps[index]) for index in named),
            in_doubt,
            in_doubt and not makers,
        )

    def trace(self, change: OutsideChange) -> list[Traced]:
        """Trace a change, its fields apart where they arrived in different commits.

        Returns:
            One for each commit, or set of commits, a part of the change is traced to.

        """
        parts: dict[Traced, list[str | None]] = {}
        for field in change.fields or (None,):
            parts.setdefault(self._found(change, field), []).append(field)
        return [
            part._replace(change=change._replace(fields=tuple(f for f in fields if f is not None)))
            for part, fields in parts.items()
        ]


def trace(root: Path, reading: Reading) -> list[Traced]:
    """Trace each change of a reading to the commit it arrived in (REQ-0038).

    Returns:
        The traced changes, in the order read.

    Raises:
        GitUnreadableError: Git could not be read, which is never read as an uncommitted change
            and, with no change found, never as a check that ran.

    """
    if reading.head is None:
        # A head read now may be later than the reading, so it is asked only for the cause.
        cause = _git(root, "rev-parse", "HEAD").stderr.strip() or "run the check again"
        msg = f"Git named no commit when the catalog was read: {cause}"
        raise GitUnreadableError(msg)
    if not reading.changes:
        return []
    tracer = _Tracer(root, reading)
    return [traced for change in reading.changes for traced in tracer.trace(change)]


def traced_or_named(root: Path, reading: Reading) -> Iterator[Traced | OutsideChange]:
    """Trace each change of a reading; where history cannot be read, name each and then say so.

    Yields:
        The traced changes, or the changes alone.

    Raises:
        GitUnreadableError: History could not be read; the changes were named first.

    """
    try:
        found = trace(root, reading)
    except GitUnreadableError:
        yield from reading.changes
        raise
    yield from found


def report_outside_changes(root: Path) -> None:
    """Print each outside change on stderr before an order or a release goes on (REQ-0034).

    It reports and never blocks, so a check that fails says so in one line and stops nothing
    (operator, 2026-12-29: "we let you play the song, then we correct the shit later on").
    """
    lines: list[str] = []
    try:
        reading = read_outside_changes(root)
        lines += [found.message for found in (*reading.unread, *reading.unfinished, *reading.kept)]
        for found in traced_or_named(root, reading):
            lines.append(found.message)  # each at once, for the next may raise
    except Exception as exc:  # noqa: BLE001 - a report never stops the command it precedes
        cause = " ".join(str(exc).split())
        lines.append(f"The check for catalog changes made outside gz did not run: {cause}")
    for line in lines:
        sys.stderr.write(f"{line}\n")
