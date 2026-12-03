"""@enforces decorator, EnforcementClaimRecord, and import-time registry.

Provides the ``@enforces(claim, fixture, entrypoint)`` decorator (OBPI-0.0.74-15)
and the claim-type-agnostic registry the runner (OBPI-16) discovers.

Mirrors the ``@covers`` / ``@advances`` decoration-time fail-close precedent:
a malformed or unknown claim id raises ``ValueError`` at import — typos cannot
ship to runtime.

The ``entrypoint`` MUST be a direct, resolvable reference to a production
callable — never a ``functools.partial`` or ``lambda`` pre-binding a forcing
kwarg (§ Boundary Invariants #7; the runner in OBPI-16 invokes it).
"""

import dis
import re
import tempfile
import types
from collections.abc import Callable, Sequence
from contextvars import ContextVar
from functools import partial
from pathlib import Path
from typing import Any, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, Field

_EF = TypeVar("_EF")

# Claim id must be a lowercase slug: starts with a letter, contains only
# lowercase letters, digits, and hyphens.
_CLAIM_ID_RE = re.compile(r"^[a-z][a-z0-9-]*$")

#: The declared-no-exemption token. Deliberately a real value rather than the
#: absence of one: "this gate has no exemption surface" and "nobody has looked"
#: are different facts, and collapsing them into ``None`` is what made the
#: exemption half of every claim invisible (GHI #797). GHI #728 settled the same
#: point for chores — the property must be DECLARED, not inferred, because
#: inference reads a state some other surface is free to overwrite.
EXEMPTS_NONE = "none"

#: The declared-not-set-shaped token (GHI #1007). A claim's control plants ONE
#: violation, authored at the same narrowness as the witness it proves, so a
#: witness scanning a literal subset of a set declared elsewhere passes its own
#: control. "This claim ranges over no declared set" and "nobody has looked" are
#: different facts, for the reason ``EXEMPTS_NONE`` is a real value.
POPULATION_NONE = "none"

#: Package prefix identifying an import as a gzkit gate rather than a stdlib
#: helper. A subprocess-backed entrypoint imports ``sys``/``pathlib`` to build its
#: argv, and naming those as gates would be worse than naming nothing.
_GATE_PACKAGE_PREFIX = "gzkit."

_ENFORCEMENT_REGISTRY: list[EnforcementClaimRecord] = []
_KNOWN_CLAIMS: frozenset[str] | None = None
_FIXTURE_PARENT: ContextVar[Path | None] = ContextVar("gzkit_fixture_parent", default=None)


class EnforcementClaimRecord(BaseModel):
    """A registered ``@enforces`` decoration linking a claim to its NC and entrypoint.

    Captured at decoration time. The runner (OBPI-16) discovers every record in
    ``_ENFORCEMENT_REGISTRY`` and invokes ``entrypoint(fixture())`` to verify the
    claim is genuinely enforced.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", arbitrary_types_allowed=True)

    claim_id: str = Field(..., description="Enforcement claim identifier slug")
    fixture: Callable[..., Any] = Field(
        ...,
        description=(
            "Violation-builder callable; runner calls fixture(), or fixture(member) "
            "once per member when `population` is declared"
        ),
    )
    entrypoint: Callable[..., Any] = Field(
        ..., description="Production callable; runner calls entrypoint(fixture())"
    )
    source_fn: str = Field(
        ..., description="Qualified name of the entrypoint for discovery/logging"
    )
    source_file: str | None = Field(None, description="Source file path of the entrypoint")
    source_line: int | None = Field(
        None, description="First source line of the entrypoint (1-indexed)"
    )
    expect: str | None = Field(
        None,
        description=(
            "Substring the caught finding MUST contain. When set, the runner requires "
            "the entrypoint to fail for THIS reason, not merely to fail (GHI #699)."
        ),
    )
    exempts: str | None = Field(
        None,
        description=(
            "Three-state exemption declaration (GHI #797). None = UNDECLARED, and the "
            "claim is disclosed by `gz validate --exemption-controls`. "
            f"{EXEMPTS_NONE!r} = this gate has no exemption surface, nothing is owed. "
            "Any other value = a claim id whose control exercises this gate's "
            "exemption, and it must be registered."
        ),
    )
    gate_targets: tuple[str, ...] = Field(
        default=(),
        description=(
            "The claim's SUBJECT: gzkit callables the entrypoint delegates to, as "
            "'module:name', derived from its own imports at decoration time (GHI #798). "
            "Empty when the entrypoint IS the gate (read `source_fn`) or when "
            "`delegates_to` declares a subprocess. Producer-stamped because the delegation "
            "is a runtime fact, unlike `exempts`, which is an authoring judgment."
        ),
    )
    delegates_to: str | None = Field(
        None,
        description=(
            "The external command or script the control drives, when the verdict is "
            "decided out of process (GHI #1155 (d)). Declared, because an import a shim "
            "makes to locate or launch that command is plumbing, not the gate, and the "
            "derivation cannot tell the two apart. When set, `gate_targets` is empty."
        ),
    )
    population: Callable[[], Sequence[str]] | str | None = Field(
        None,
        description=(
            "Three-state population declaration (GHI #1007). None = UNDECLARED, and the "
            "claim is disclosed by `gz validate --population-controls`. "
            f"{POPULATION_NONE!r} = the claim ranges over no set declared elsewhere. "
            "A callable = reads the members from the surface that DECLARES the set; the "
            "runner plants the violation at every member and requires each finding to "
            "name its member."
        ),
    )


def _qualified_fn_name(fn: object) -> str:
    """Return the fully qualified name of a callable."""
    module = getattr(fn, "__module__", None) or "<unknown>"
    qualname = getattr(fn, "__qualname__", None) or getattr(fn, "__name__", "<unknown>")
    return f"{module}.{qualname}"


def _derive_gate_targets(entrypoint: object) -> tuple[str, ...]:
    """Return the gzkit callables ``entrypoint`` delegates to, as ``module:name``.

    **Reads the delegation; does not infer it (GHI #798).** The registry recorded a
    claim's WITNESS -- ``source_file`` points at the negative-control shim -- but
    never its SUBJECT, so every consumer asking "what does this claim gate?" walked
    the chain by hand. Two heuristics failed at that: a naming-convention scan over
    ``source_file`` matched 0 of 70, and correlating claim ids against module stems
    matched 7 of 71, missing known-true pairs because claim ids are not derived from
    gate module names.

    Both asked the registry what it had STORED. This asks the callable the registry
    HOLDS: the shim's own ``from gzkit.… import …`` statements ARE the delegation, so
    reading its bytecode reports a fact rather than a convention about one. That is
    the same producer-vs-judgment split ``.claude/rules/task-discovery.md`` draws --
    ``exempts`` stays DECLARED because no runtime can decide whether a gate has an
    exemption surface, while the delegated gate is runtime-known and is stamped.

    An empty result is honest silence, never a failure: an entrypoint co-located with
    its gate is already named by ``source_fn``, and a subprocess-backed one delegates
    to a command (``uv run ruff format --check .``) with no gzkit callable to name.

    Returns:
        The `module:name` pairs imported by the entrypoint's code that fall under the gate package
        prefix; empty when it has no code object or imports none.

    """
    code = getattr(entrypoint, "__code__", None)
    if not isinstance(code, types.CodeType):
        return ()

    targets: list[str] = []
    module: str | None = None
    for instruction in dis.get_instructions(code):
        if instruction.opname == "IMPORT_NAME":
            module = str(instruction.argval)
        elif instruction.opname == "IMPORT_FROM" and module is not None:
            targets.append(f"{module}:{instruction.argval}")
    return tuple(t for t in targets if t.startswith(_GATE_PACKAGE_PREFIX))


def _load_known_claims() -> frozenset[str]:
    """Load and cache the set of known enforcement claim ids.

    Production source: ``_KNOWN_QC_CLAIM_IDS`` from the qc_binding negative-control
    module (every qc NC + ``qc-binding``). Tests inject via ``set_known_claims()``.
    Mirrors the lazy-load pattern of ``_load_known_reqs()`` in traceability and
    ``_load_known_task_reqs()`` in tasks. The lazy import tolerates the re-entrant
    case where ``_qc_negative_controls`` is mid-import and calling ``enforces`` in its
    own registration loop — ``_KNOWN_QC_CLAIM_IDS`` is defined before that loop runs.

    Returns:
        The cached set of known claim ids, loaded from the qc negative-control module on first call.

    """
    global _KNOWN_CLAIMS
    if _KNOWN_CLAIMS is not None:
        return _KNOWN_CLAIMS

    from gzkit.governance.trust_audits._qc_negative_controls import (  # noqa: PLC0415
        _KNOWN_QC_CLAIM_IDS,
    )

    _KNOWN_CLAIMS = _KNOWN_QC_CLAIM_IDS
    return _KNOWN_CLAIMS


def set_known_claims(claims: frozenset[str]) -> None:
    """Inject known claim identifiers for testing."""
    global _KNOWN_CLAIMS
    _KNOWN_CLAIMS = claims


def extend_known_claims(claims: frozenset[str]) -> None:
    """Add claim identifiers to the known set without discarding what is already known.

    The public way for a claim source to declare its ids. ``set_known_claims``
    REPLACES the set, so a source using it must import every other source's ids
    to avoid un-knowing them — which is how private cross-package imports of
    ``_KNOWN_QC_CLAIM_IDS`` spread.
    """
    global _KNOWN_CLAIMS
    _KNOWN_CLAIMS = _load_known_claims() | claims


def enforces(
    claim: str,
    fixture: Callable[..., Any],
    entrypoint: Callable[..., Any],
    expect: str | None = None,
    exempts: str | None = None,
    *,
    population: Callable[[], Sequence[str]] | str | None = None,
    delegates_to: str | None = None,
) -> Callable[[_EF], _EF]:
    """Declare that a production callable enforces an enforcement claim.

    Validates the claim identifier format and known-claims membership at
    decoration time, then registers an :class:`EnforcementClaimRecord` into
    the module-level registry. Returns the decorated callable unchanged —
    registration is metadata-only.

    ``exempts`` declares the gate's OTHER half (GHI #797). A gate with an
    exemption makes two claims — *this is refused* and *this is admitted* — and
    the enforcement floor only ever proved the first. Four gates failed on the
    second half in a single session, two of them while their controls were
    registered, enrolled, and passing.

    The declaration is a claim id rather than a description, so it is checkable
    without grading prose: a gate with an exemption registers TWO claims, and
    the rule claim names the control that exercises its exemption. The floor
    already fail-closes on an enrolled claim with no control, so the exemption
    control gets its own negative control by construction. Membership of the
    named id is validated at AUDIT time, not here — the exemption claim may
    register after the rule claim, and ordering is not a property worth
    constraining.

    ``population`` declares the set a claim ranges over (GHI #1007): ``None`` is
    undeclared, :data:`POPULATION_NONE` states there is no such set, and a
    callable returns the members from the surface that declares them. It must not
    reuse the witness's own reader — a population derived from the code under
    test narrows whenever the witness does, and proves nothing.

    ``delegates_to`` names the command or script the control drives when the
    verdict is decided out of process (GHI #1155 (d)); ``gate_targets`` is then
    empty, because what such a shim imports locates or launches the command.

    Returns:
        A decorator that registers the claim record and returns the decorated callable unchanged.

    Raises:
        ValueError: If ``claim`` has an invalid format or is not in the
            registered known-claims set, ``population`` is neither ``None``,
            :data:`POPULATION_NONE`, nor a callable, or ``delegates_to`` is blank.

    """
    if not _CLAIM_ID_RE.match(claim):
        msg = (
            f"Malformed enforcement claim id: {claim!r} — "
            f"must match {_CLAIM_ID_RE.pattern!r} (lowercase slug)"
        )
        raise ValueError(msg)

    known = _load_known_claims()
    if claim not in known:
        msg = f"Unknown enforcement claim id: {claim!r} — not in the registered known-claims set"
        raise ValueError(msg)

    if not (population is None or population == POPULATION_NONE or callable(population)):
        msg = (
            f"Enforcement claim {claim!r} declares population={population!r} — must be None "
            f"(undeclared), {POPULATION_NONE!r} (ranges over no declared set), or a callable "
            "returning the members from the surface that declares them (GHI #1007)"
        )
        raise ValueError(msg)

    source_file: str | None = None
    source_line: int | None = None
    code = getattr(entrypoint, "__code__", None)
    if isinstance(code, types.CodeType):
        source_file = code.co_filename
        source_line = code.co_firstlineno

    if delegates_to is not None and not delegates_to.strip():
        msg = (
            f"Enforcement claim {claim!r} declares a blank delegates_to — name the command "
            "or script its control drives, or omit it (GHI #1155)"
        )
        raise ValueError(msg)

    source_fn = _qualified_fn_name(entrypoint)
    gate_targets = () if delegates_to not in {None, ""} else _derive_gate_targets(entrypoint)

    def decorator(fn: _EF) -> _EF:
        record = EnforcementClaimRecord(
            claim_id=claim,
            fixture=fixture,
            entrypoint=entrypoint,
            source_fn=source_fn,
            source_file=source_file,
            source_line=source_line,
            expect=expect,
            exempts=exempts,
            gate_targets=gate_targets,
            population=population,
            delegates_to=delegates_to,
        )
        _ENFORCEMENT_REGISTRY.append(record)
        return fn

    return decorator


def registered_claims() -> list[str]:
    """Return the list of registered enforcement claim ids."""
    return [r.claim_id for r in _ENFORCEMENT_REGISTRY]


def get_enforcement_registry() -> list[EnforcementClaimRecord]:
    """Return a copy of the global enforcement registry."""
    return list(_ENFORCEMENT_REGISTRY)


def reset_enforcement_registry() -> None:
    """Clear the global enforcement registry and known-claims cache. For testing only.

    Resets ``_KNOWN_CLAIMS`` to None so the next ``_load_known_claims()`` reloads the
    production set — a test that injected ``set_known_claims`` does not leak into later
    tests, and ``_ensure_production_claims_registered`` can re-register cleanly.
    """
    global _KNOWN_CLAIMS
    _ENFORCEMENT_REGISTRY.clear()
    _KNOWN_CLAIMS = None


# ---------------------------------------------------------------------------
# Meta-validator runner (OBPI-0.0.74-16)
# ---------------------------------------------------------------------------


class ClaimRunResult(BaseModel):
    """Result of running a single enforcement claim's NC fixture + entrypoint."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    claim_id: str = Field(..., description="Enforcement claim identifier slug")
    outcome: Literal["PASS", "FACADE", "TEST_BUG"] = Field(
        ...,
        description="PASS = caught; FACADE = did not catch; TEST_BUG = exception",
    )
    message: str = Field(..., description="Human-readable outcome description with repro guidance")
    source_fn: str = Field(default="", description="Qualified name of the production entrypoint")


class RunnerResult(BaseModel):
    """Aggregate result from run_meta_validator()."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    verified_count: int = Field(
        ..., description="Number of claims that PASSED (entrypoint caught violation)"
    )
    facade_count: int = Field(
        ..., description="Number of FACADE outcomes (entrypoint did not catch)"
    )
    test_bug_count: int = Field(
        ..., description="Number of TEST_BUG outcomes (exception during run)"
    )
    claim_results: list[ClaimRunResult] = Field(
        ..., description="Per-claim results in discovery order"
    )


def _render_findings(result: Any) -> str:
    """Flatten an entrypoint result to searchable text for ``expect`` matching.

    Entrypoints return either a ``list[ValidationError]`` or an exit-style ``int``.
    Only the list form carries a reason, so an ``int``-returning entrypoint cannot
    satisfy an ``expect`` — which is deliberate: a bare exit code is exactly the
    signal that cannot distinguish catching the violation from crashing.

    Returns:
        `type:message` for each item joined by " | " when the result is a list; an empty string for
        any other result.

    """
    if isinstance(result, list):
        return " | ".join(
            f"{getattr(item, 'type', '')}:{getattr(item, 'message', item)}" for item in result
        )
    return ""


def create_fixture_tempdir(prefix: str) -> Path:
    """Create a fixture directory inside the current runner-owned workspace.

    The runner, not fixture code, owns the workspace lifecycle. Calling this
    helper outside ``_run_single_claim`` is a fixture-authoring error: without an
    active runner there is no cleanup authority to grant.

    Returns:
        Path of a new temporary directory created under the active runner's workspace.

    """
    parent = _FIXTURE_PARENT.get()
    if parent is None:
        msg = "create_fixture_tempdir() requires an active _run_single_claim runner"
        raise RuntimeError(msg)
    return Path(tempfile.mkdtemp(prefix=prefix, dir=parent))


def _is_runner_owned_fixture(path: Path, parent: Path) -> bool:
    """Report whether ``path`` lies inside this claim run's private workspace."""
    try:
        return path.resolve().is_relative_to(parent.resolve())
    except OSError:
        return False


def _run_single_claim(record: EnforcementClaimRecord) -> ClaimRunResult:
    """Run one enforcement claim's NC: fixture() → path, entrypoint(path) → result.

    Uniform signal: ``bool(result)`` — truthy = entrypoint caught the violation (PASS);
    falsy = entrypoint did not catch (FACADE). Either side raising = TEST_BUG.
    The runner creates and cleans one private workspace; a fixture-returned path
    is data passed to the entrypoint, never authority to choose the cleanup target.

    A claim declaring a callable ``population`` is proven at every member instead
    (GHI #1007) — see :func:`_run_population_claim`.

    Returns:
        The claim's run result, from the per-member run when it declares a callable population,
        otherwise from a single run.

    """
    population = record.population
    if population is not None and not isinstance(population, str):
        return _run_population_claim(record, population)
    return _run_claim_once(record)


def _test_bug(record: EnforcementClaimRecord, message: str) -> ClaimRunResult:
    return ClaimRunResult(
        claim_id=record.claim_id, outcome="TEST_BUG", source_fn=record.source_fn, message=message
    )


def _run_population_claim(
    record: EnforcementClaimRecord, population: Callable[[], Sequence[str]]
) -> ClaimRunResult:
    """Plant the violation at every declared member; each finding must name its member.

    One control planted at one member proves only that member, which is how a
    witness pinned to a literal subset of a growing set passed its own control
    (GHI #851: one hook type of four). Requiring the member's name in the finding
    closes the loud version of the same facade — a witness that fails for any
    input would otherwise pass every member without ever reading one.

    Returns:
        A TEST_BUG result when the population cannot be read or is empty, the first non-PASS member
        result (prefixed with the member's position), or a PASS naming every member.

    """
    try:
        members = list(population())
    # `population` is an arbitrary registered callable reading another surface;
    # its raisable set is open, and an unreadable declaration is a broken control.
    except Exception as exc:  # noqa: BLE001
        return _test_bug(
            record,
            f"TEST_BUG: population() raised for claim {record.claim_id!r}: {exc!r}. The "
            "declared set could not be read, so no member was proven. Repair the "
            "declaring surface or the population reader (GHI #1007).",
        )
    if not members:
        return _test_bug(
            record,
            f"TEST_BUG: claim {record.claim_id!r} declares a population that is empty, so no "
            "member was proven and a PASS would assert something never measured. Repair "
            "the declaring surface, or declare population='none' if the claim ranges over "
            "no set (GHI #1007).",
        )
    for member in members:
        single = record.model_copy(
            update={"fixture": partial(record.fixture, member), "population": POPULATION_NONE}
        )
        result = _run_claim_once(single, member=member)
        if result.outcome != "PASS":
            return result.model_copy(
                update={
                    "message": (
                        f"At declared member {member!r} ({members.index(member) + 1} of "
                        f"{len(members)}): {result.message}"
                    )
                }
            )
    return ClaimRunResult(
        claim_id=record.claim_id,
        outcome="PASS",
        source_fn=record.source_fn,
        message=(
            f"PASS: claim {record.claim_id!r} entrypoint caught the violation at every "
            f"declared member ({len(members)}): {', '.join(members)}."
        ),
    )


def _run_claim_once(record: EnforcementClaimRecord, *, member: str | None = None) -> ClaimRunResult:
    """Run one control in its own runner-owned workspace."""
    try:
        with tempfile.TemporaryDirectory(prefix=f"gzkit-nc-{record.claim_id}-") as tmp:
            return _run_claim_in_workspace(record, Path(tmp), member=member)
    except OSError as exc:
        return ClaimRunResult(
            claim_id=record.claim_id,
            outcome="TEST_BUG",
            source_fn=record.source_fn,
            message=(
                f"TEST_BUG: runner workspace failed for claim {record.claim_id!r}: {exc!r}. "
                "The runner could not create or clean its private fixture workspace."
            ),
        )


def _run_claim_in_workspace(
    record: EnforcementClaimRecord, fixture_parent: Path, *, member: str | None = None
) -> ClaimRunResult:
    """Build and execute one claim inside ``fixture_parent``, which the runner owns.

    ``member`` is set when this run proves one member of a declared population;
    the caught finding must then name it (GHI #1007).

    Returns:
        TEST_BUG when the fixture raises or returns a path outside the workspace, or the entrypoint
        raises; FACADE when the entrypoint returns falsy or its findings miss the expected text or
        member; otherwise PASS.

    """
    try:
        token = _FIXTURE_PARENT.set(fixture_parent)
        try:
            fixture_result = record.fixture()
        finally:
            _FIXTURE_PARENT.reset(token)
        if isinstance(fixture_result, Path) and not _is_runner_owned_fixture(
            fixture_result, fixture_parent
        ):
            return ClaimRunResult(
                claim_id=record.claim_id,
                outcome="TEST_BUG",
                source_fn=record.source_fn,
                message=(
                    f"TEST_BUG: fixture() for claim {record.claim_id!r} returned a path "
                    f"outside this runner-owned workspace and the runner REFUSED to run "
                    f"it: {fixture_result}. Temp-root containment is not ownership; a "
                    "fixture must build its tree with create_fixture_tempdir() during "
                    "this claim run. The returned path was not used as a cleanup target, "
                    "and nothing outside the private workspace was deleted."
                ),
            )
    # `record.fixture` is an arbitrary registered callable, so its raisable set
    # is open by construction. Catching broadly is what turns a broken fixture
    # into a reported TEST_BUG instead of an aborted enforcement-floor run —
    # distinguishing "the control is broken" from "the control caught nothing"
    # is this function's entire job.
    except Exception as exc:  # noqa: BLE001
        return ClaimRunResult(
            claim_id=record.claim_id,
            outcome="TEST_BUG",
            source_fn=record.source_fn,
            message=(
                f"TEST_BUG: fixture() raised for claim {record.claim_id!r}: {exc!r}. "
                f"The fixture must build the violation without error. "
                f"Repro: call {record.source_fn!r}() directly and observe the exception."
            ),
        )

    try:
        ep_result = record.entrypoint(fixture_result)
        caught = bool(ep_result)
    # Same open raisable set as the fixture above: `record.entrypoint` is a
    # registered audit callable, and an entrypoint that raises is a TEST_BUG to
    # report, never an exception to propagate out of the floor run.
    except Exception as exc:  # noqa: BLE001
        return ClaimRunResult(
            claim_id=record.claim_id,
            outcome="TEST_BUG",
            source_fn=record.source_fn,
            message=(
                f"TEST_BUG: entrypoint() raised for claim {record.claim_id!r}: {exc!r}. "
                f"The entrypoint must run without exception on the fixture. "
                f"Repro: call {record.source_fn!r}(fixture()) directly and observe the exception."
            ),
        )
    if caught and record.expect is not None:
        rendered = _render_findings(ep_result)
        if record.expect not in rendered:
            return ClaimRunResult(
                claim_id=record.claim_id,
                outcome="FACADE",
                source_fn=record.source_fn,
                message=(
                    f"FACADE: claim {record.claim_id!r} entrypoint failed, but NOT for the "
                    f"reason the claim names. Expected a finding containing "
                    f"{record.expect!r}; got: {rendered[:400]!r}. "
                    f"A control that accepts any failure cannot tell 'caught the violation' "
                    f"from 'bailed on configuration' or 'crashed' — the §5 clause (c) defect "
                    f"(GHI #699). Either the fixture stopped planting the violation, or the "
                    f"enforcement now fails earlier for an unrelated reason. "
                    f"Repro: call {record.source_fn!r}(fixture()) and read the finding."
                ),
            )

    if caught and member is not None and member not in _render_findings(ep_result):
        return ClaimRunResult(
            claim_id=record.claim_id,
            outcome="FACADE",
            source_fn=record.source_fn,
            message=(
                f"FACADE: claim {record.claim_id!r} entrypoint failed, but no finding names "
                f"the member {member!r} the violation was planted at; got: "
                f"{_render_findings(ep_result)[:400]!r}. A witness that fails for any input "
                "passes every member without reading one (GHI #1007). Name the member in "
                f"the finding. Repro: call {record.source_fn!r}(fixture({member!r}))."
            ),
        )

    if caught:
        return ClaimRunResult(
            claim_id=record.claim_id,
            outcome="PASS",
            source_fn=record.source_fn,
            message=f"PASS: claim {record.claim_id!r} entrypoint caught the violation.",
        )
    return ClaimRunResult(
        claim_id=record.claim_id,
        outcome="FACADE",
        source_fn=record.source_fn,
        message=(
            f"FACADE: claim {record.claim_id!r} entrypoint did NOT catch the violation "
            f"(returned falsy on a violation fixture). "
            f"The enforcement claim adopted by nothing — the check is theater. "
            f"Repro: call {record.source_fn!r}(fixture()) and observe that it returns falsy."
        ),
    )


def _emit_verified_receipts(results: list[ClaimRunResult], root: Path | None) -> None:
    """Emit one enforcement_claim_verified ledger receipt per PASS result.

    READ-ONLY on a clean run contract: only emits when ``root`` is provided
    and results contain PASS outcomes. No ledger mutation on failures or when
    ``root`` is None (test-isolation path).
    """
    if root is None:
        return
    passing = [r for r in results if r.outcome == "PASS"]
    if not passing:
        return

    from gzkit.ledger import Ledger, LedgerEvent  # noqa: PLC0415

    ledger = Ledger(root / ".gzkit" / "ledger.jsonl")
    for r in passing:
        ledger.append(
            LedgerEvent(
                event="enforcement_claim_verified",
                id=r.claim_id,
                extra={
                    "claim_id": r.claim_id,
                    "outcome": r.outcome,
                    "source_fn": r.source_fn,
                },
            )
        )


def _ensure_production_claims_registered() -> None:
    """(Re)register the production enforcement claims, robust against registry resets.

    ``@enforces`` registers at import time, but ``reset_enforcement_registry()`` (a test
    helper) wipes the global registry permanently — re-importing a cached module does not
    re-run its module-level registration. So this calls the claim sources' idempotent
    re-registration entrypoint rather than relying on import side effects alone.

    This is the SINGLE production-discovery seam: every claim source that must be live in
    ``gz check``'s enforcement-floor audit (``run_enforcement_floor_audit`` ->
    ``run_meta_validator(root=None)``) is registered here. A source that authors an
    ``@enforces`` registration but is not reachable from this function is an ORPHAN — its
    claim is never discovered and its floor membership is a facade (the §5 failure class).

    Claim sources wired here:
      * ``qc_binding`` — every qc NC + ``qc-binding`` (OBPI-0.0.74-16).
      * ``mx.invariants`` — the bound ``gate5_invariants`` floor members ``gate5-ledger`` and
        ``gate5-attestation-absence`` (OBPI-0.0.74-17). ``secrets`` / ``operator-pii`` are the
        honest-negative named-not-enforced members and are deliberately NOT registered.
      * ``mx.proxy_reality`` — ``grader-gaming``, the floor member's live proxy-reality NC
        (OBPI-0.0.74-13).
      * ``handoff_resume_gate`` — ``handoff-resume-booking-coupling`` ONLY. The two
        enforcement claims that lived here (``-bash``, retired 2026-08-14;
        ``-write``, retired 2026-08-15) went with the PreToolUse arms they
        witnessed, when the resume gate was retired entirely (operator ruling: a
        handoff is an advisor, not a gate-keeping nanny). What remains witnesses
        ``gz handoff decide`` — that a ruling is booked against the document the
        operator actually read (GHI #795/#797) — a property of the ADVISORY half
        that never depended on the gate.
      * ``verifier_pipe_gate`` — ``verifier-exit-status-masked``, the mechanical
        form of `.gzkit/rules/tests.md` § Verification exit-code integrity. ONE
        claim because the clause declares one rule; its NC asserts the
        differential (refuse piped, permit redirected) so an always-block
        implementation cannot discharge it (GHI #589).
      * ``destructive_command_claims`` — ``destructive-command-outside-temp-refused`` and its
        admit control, the witnesses for the PreToolUse refusal of a shell command that
        destroys what git cannot restore outside a temp root (GHI #1423).
      * ``cli.helpers.exit_code_claims`` — ``cli-usage-error-exit-two``, the witness
        for `.gzkit/rules/cli.md` § Exit Codes code 2: a parse error exits 2 and the
        help epilog labels 2 Usage or System/IO (GHI #1001).
      * ``acceptance_claims`` — ``adversarial-refutation-loops`` and its admit control, the
        witnesses for the Step-4b acceptance gate refusing a refutation that no independent
        closure repaired (GHI #959, #960, enrolled under GHI #1155).
      * ``commands.obpi_precomplete_receipt_claims`` — ``arb-receipt-red-run-refused`` and
        its admit control, the witnesses for the precomplete refusal of a failed ARB run
        recorded in a receipt (GHI #889, enrolled under GHI #1155).
      * ``commands.obpi_scope_gate_claims`` — ``completion-scope-outside-allowed-paths`` and
        its admit control, the witnesses for completion refusing a changed file outside the
        brief's Allowed Paths while gzkit's own records never count (GHI #1181).
      * ``commands.validate_json_exit_claims`` — ``validate-json-exit-classified`` and its
        admit control, the witnesses for ``gz validate --json`` exiting non-zero on a
        failing tree, in step with plain mode (GHI #995, enrolled under GHI #1155).
      * ``req_kind_support_claims`` — ``support-citation-declared-only`` and its admit
        control, the witnesses for a SUPPORT REQ declaring its proof channel in a witness
        clause, never inferring it from prose (GHI #888, enrolled under GHI #1155).
      * ``governance.trust_audits.pointer_integrity_claims`` — ``pointer-back-pointer-matched``
        and its admit control, the witnesses for a lift pointer's back-pointer naming that
        pointer's source and anchor (GHI #932), and ``pointer-reverse-arm-orphan-refused`` with
        its admit control, the witnesses for a ``lifted-from`` declaration needing a live lift
        (GHI #933); both enrolled under GHI #1155.
      * ``commands.tidy_claims`` — ``tidy-breach-exits-three`` and its admit control, the
        witnesses for ``gz tidy`` exiting 3 on a breach and 0 on a clean or informational
        tree (GHI #1124, enrolled under GHI #1155).
      * ``governance.trust_audits.waiver_identity_claims`` — ``waiver-identity-new-entry-refused``
        and its admit control, the witnesses for a shrink-ratchet surface carrying only
        identities its baseline accepted or a reviewed record names (GHI #1154 item 4).
      * ``governance.trust_audits.gate_population_claims`` — ``gate-population-enrollment``
        and its admit control, the witnesses for the inventory of the precomplete, complete,
        closeout and check-step gate populations (GHI #1155 acceptance (a)).
      * ``cli.helpers.log_level_claims`` — ``cli-log-levels-follow-spec``, the witness
        for `.gzkit/rules/cli.md` § Flag Conventions verbosity rows: the entrypoint
        logs at cli-standards-v3.md § Verbosity Levels, and only to stderr.

    The gate5 + grader-gaming sources were authored Completed but left un-wired here (the
    docstring formerly named them "future work" that never landed); GHI tracks the
    OBPI-17/19 incomplete-implementation miss. Lazy imports avoid an import cycle with the
    ``mx`` package, which imports this module.
    """
    from gzkit.acceptance_claims import ensure_acceptance_gate_claims_registered  # noqa: PLC0415
    from gzkit.airlock.enter import _ensure_airlock_claims_registered  # noqa: PLC0415
    from gzkit.cli.helpers.exit_code_claims import (  # noqa: PLC0415
        ensure_cli_exit_code_claims_registered,
    )
    from gzkit.cli.helpers.log_level_claims import (  # noqa: PLC0415
        ensure_cli_log_level_claims_registered,
    )
    from gzkit.commands.obpi_precomplete_receipt_claims import (  # noqa: PLC0415
        ensure_receipt_gate_claims_registered,
    )
    from gzkit.commands.obpi_scope_gate_claims import (  # noqa: PLC0415
        ensure_scope_gate_claims_registered,
    )
    from gzkit.commands.tidy_claims import ensure_tidy_verdict_claims_registered  # noqa: PLC0415
    from gzkit.commands.validate_json_exit_claims import (  # noqa: PLC0415
        ensure_json_exit_claims_registered,
    )
    from gzkit.governance.trust_audits import qc_binding  # noqa: PLC0415
    from gzkit.governance.trust_audits.gate_population_claims import (  # noqa: PLC0415
        ensure_gate_population_claims_registered,
    )
    from gzkit.governance.trust_audits.pointer_integrity_claims import (  # noqa: PLC0415
        ensure_back_pointer_claims_registered,
    )
    from gzkit.governance.trust_audits.waiver_identity_claims import (  # noqa: PLC0415
        ensure_waiver_identity_claims_registered,
    )
    from gzkit.handoff_resume_gate import _ensure_resume_gate_claims_registered  # noqa: PLC0415
    from gzkit.hooks.destructive_command_claims import (  # noqa: PLC0415
        ensure_destructive_command_claims_registered,
    )
    from gzkit.mx.invariants import _ensure_gate5_claims_registered  # noqa: PLC0415
    from gzkit.mx.proxy_reality import _ensure_grader_gaming_registered  # noqa: PLC0415
    from gzkit.req_kind_support_claims import (  # noqa: PLC0415
        ensure_support_citation_claims_registered,
    )
    from gzkit.verifier_pipe_gate import (  # noqa: PLC0415
        _ensure_verifier_pipe_claims_registered,
    )

    qc_binding._ensure_qc_claims_registered()
    _ensure_gate5_claims_registered()
    _ensure_grader_gaming_registered()
    _ensure_airlock_claims_registered()
    _ensure_resume_gate_claims_registered()
    _ensure_verifier_pipe_claims_registered()
    ensure_destructive_command_claims_registered()
    ensure_cli_exit_code_claims_registered()
    ensure_cli_log_level_claims_registered()
    ensure_acceptance_gate_claims_registered()
    ensure_receipt_gate_claims_registered()
    ensure_scope_gate_claims_registered()
    ensure_json_exit_claims_registered()
    ensure_support_citation_claims_registered()
    ensure_back_pointer_claims_registered()
    ensure_tidy_verdict_claims_registered()
    ensure_waiver_identity_claims_registered()
    ensure_gate_population_claims_registered()


def production_enforcement_registry() -> list[EnforcementClaimRecord]:
    """Return every production enforcement claim, registering the sources first.

    The public route for an inventory reading the registry from another package,
    so it neither reaches the private registration seam nor reads a registry a
    test reset left empty.

    Returns:
        The full enforcement registry after every production claim source is registered.

    """
    _ensure_production_claims_registered()
    return get_enforcement_registry()


def _gate5_enrollment_results(records: list[EnforcementClaimRecord]) -> list[ClaimRunResult]:
    """Enumerate gate5 floor enrollment completeness (ADR-0.0.74 § Boundary Invariants #9).

    Running the discovered records can only ever verify what is PRESENT; it cannot
    notice a floor member whose claim source was never wired into
    ``_ensure_production_claims_registered`` — the orphan class GHI #648 named,
    which shipped three floor members as facades. This enumerates
    ``GATE5_INVARIANTS`` membership instead and yields one FACADE result per
    member whose enforcement is not live, so the floor audit fails closed rather
    than passing with the member silently absent.

    Runs only on the production-discovery path (``registry is None``): a caller
    passing an explicit registry is exercising a subset, not auditing the floor.

    Returns:
        One FACADE result per GATE5_INVARIANTS member with no live enforcement; empty when every
        member is enrolled.

    """
    from gzkit.mx.invariants import unenrolled_gate5_members  # noqa: PLC0415

    registered = {r.claim_id for r in records}
    return [
        ClaimRunResult(
            claim_id=f"gate5-enrollment:{member}",
            outcome="FACADE",
            message=(
                f"gate5 floor member {member!r} is named in GATE5_INVARIANTS but its "
                f"enforcement is not live: {reason}. ADR-0.0.74 § Boundary Invariants #9 "
                f"requires every member to carry an @enforces entry with a passing "
                f"un-forced NC. Fix: wire its claim source into "
                f"_ensure_production_claims_registered() (src/gzkit/enforcement.py) and "
                f"map the member in _GATE5_MEMBER_CLAIMS (src/gzkit/mx/invariants.py). If "
                f"no genuine production entrypoint exists, surface it via "
                f"_GATE5_NAMED_NOT_ENFORCED — binding a narrower proxy to fake coverage "
                f"is forbidden (§ Consequences/Negative #7)."
            ),
            source_fn="gzkit.mx.invariants.unenrolled_gate5_members",
        )
        for member, reason in unenrolled_gate5_members(registered)
    ]


def run_meta_validator(
    registry: list[EnforcementClaimRecord] | None = None,
    root: Path | None = None,
) -> RunnerResult:
    """Discover every @enforces claim, run entrypoint(fixture()), and report results.

    On a clean (all-PASS) run: READ-ONLY when ``root`` is None; emits one
    ``enforcement_claim_verified`` receipt per claim when ``root`` is provided.

    On failure: per-claim guardrail-feedback prose distinguishes FACADE (entrypoint
    did not catch the violation) from TEST_BUG (fixture or entrypoint raised), and
    names the single-NC repro command. Never a bare failing count.

    ``registry`` defaults to the full discovered ``get_enforcement_registry()`` when
    None — production claim sources are imported first so discovery is complete.

    Returns:
        Counts of PASS, FACADE and TEST_BUG outcomes together with every per-claim result, including
        the gate5 enrollment results on the production-discovery path.

    """
    if registry is None:
        _ensure_production_claims_registered()
    records = registry if registry is not None else get_enforcement_registry()
    claim_results: list[ClaimRunResult] = [_run_single_claim(r) for r in records]
    if registry is None:
        claim_results.extend(_gate5_enrollment_results(records))

    verified = sum(1 for r in claim_results if r.outcome == "PASS")
    facades = sum(1 for r in claim_results if r.outcome == "FACADE")
    bugs = sum(1 for r in claim_results if r.outcome == "TEST_BUG")

    _emit_verified_receipts(claim_results, root)

    return RunnerResult(
        verified_count=verified,
        facade_count=facades,
        test_bug_count=bugs,
        claim_results=claim_results,
    )
