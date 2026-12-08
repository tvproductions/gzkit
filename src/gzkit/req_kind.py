"""REQ scope discipline taxonomy models (ADR-0.0.59 Decision items 2 and 3).

Defines the three-kind taxonomy (BEHAVIOR / SUPPORT / STRUCTURAL_FENCE), the
proof-channel mapping used by gz validate --req-kind-discipline (Decision item 2),
and the three-channel coverage enrichment logic (Decision item 3).

Separate from triangle.py's ReqTestability(CODE, DOC), which owns the pre-ADR-0.0.59
binary testable/doc classification used by the traceability layer. That enum was
itself named ``ReqKind`` until GHI #615 renamed it: two same-named enums with
incompatible members forced ``ReqEntity.taxonomy_kind`` to be typed ``str``,
bypassing this schema.
"""

import enum
from itertools import starmap
from pathlib import Path
from typing import TYPE_CHECKING, Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, RootModel, TypeAdapter

from gzkit.req_kind_fence import resolve_fence_proof
from gzkit.req_kind_support import resolve_support_proof

if TYPE_CHECKING:
    from collections.abc import Mapping

    from gzkit.core.id_resolver import IdentityContext
    from gzkit.req_kind_support import ScopeDispatcher
    from gzkit.traceability import CoverageReport
    from gzkit.triangle import DiscoveredReq


class ReqKind(enum.StrEnum):
    """Three-kind taxonomy for OBPI brief acceptance-criteria REQs."""

    BEHAVIOR = "BEHAVIOR"
    SUPPORT = "SUPPORT"
    STRUCTURAL_FENCE = "STRUCTURAL-FENCE"


class ProofChannel(enum.StrEnum):
    """Proof channel paired 1:1 with each ReqKind."""

    TEST_COVERS = "TEST_COVERS"
    LEDGER_PLUS_VALIDATOR = "LEDGER_PLUS_VALIDATOR"
    PARENT_ADR_INVARIANT = "PARENT_ADR_INVARIANT"


_KIND_TO_CHANNEL: dict[ReqKind, ProofChannel] = {
    ReqKind.BEHAVIOR: ProofChannel.TEST_COVERS,
    ReqKind.SUPPORT: ProofChannel.LEDGER_PLUS_VALIDATOR,
    ReqKind.STRUCTURAL_FENCE: ProofChannel.PARENT_ADR_INVARIANT,
}

NON_COVERS_KINDS: frozenset[ReqKind] = frozenset(
    kind for kind, channel in _KIND_TO_CHANNEL.items() if channel is not ProofChannel.TEST_COVERS
)
"""Kinds a `@covers` test does not prove -- derived, so a new kind cannot omit itself."""

# High-specificity triggers for STRUCTURAL-FENCE inference.
_STRUCTURAL_FENCE_TRIGGERS: tuple[str, ...] = (
    "denied paths",
    "denied path",
    "allowed paths",
    "remains inside scope",
    "boundary invariants",
    "outside scope",
)

# Triggers for SUPPORT inference (weaker than STRUCTURAL_FENCE).
_SUPPORT_TRIGGERS: tuple[str, ...] = (
    "artifact_edited",
    "ledger event",
    "gz validate --",
)


class ReqClassification(BaseModel):
    """Classification record for a single REQ within an OBPI brief."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    req_id: str = Field(..., description="REQ identifier (e.g. REQ-0.0.59-02-01)")
    kind: ReqKind = Field(..., description="One of BEHAVIOR / SUPPORT / STRUCTURAL-FENCE")
    proof_channel: ProofChannel = Field(..., description="Proof channel paired with kind")
    proof_status: str = Field(..., description="pass / fail / missing-citation")

    @classmethod
    def kind_to_channel(cls, kind: ReqKind) -> ProofChannel:
        """Return the canonical proof channel for a given REQ kind."""
        return _KIND_TO_CHANNEL[kind]


# ---------------------------------------------------------------------------
# Inference heuristic (ADR-0.0.59 Decision item 3)
# ---------------------------------------------------------------------------


def infer_req_kind(text: str) -> tuple[ReqKind, str]:
    """Classify a legacy untagged REQ via one-shot heuristic.

    Returns ``(kind, proof_status_label)`` where ``proof_status_label`` is one of
    ``"inferred-structural-fence"``, ``"inferred-support"``, or
    ``"inferred-behavior"``.

    STRUCTURAL-FENCE triggers are high-specificity (deny-path / scope-boundary
    vocabulary) so behavior REQs that mention "scope" in passing are not pulled
    into the silent-advisory bucket.  SUPPORT triggers fire on ledger/validator
    vocabulary.  Everything else defaults to BEHAVIOR.

    Returns:
        `(kind, proof_status_label)`: STRUCTURAL_FENCE with "inferred-structural-fence", SUPPORT
        with "inferred-support", or BEHAVIOR with "inferred-behavior" when no trigger matches.

    """
    lower = text.lower()
    if any(trigger in lower for trigger in _STRUCTURAL_FENCE_TRIGGERS):
        return ReqKind.STRUCTURAL_FENCE, "inferred-structural-fence"
    if any(trigger in lower for trigger in _SUPPORT_TRIGGERS):
        return ReqKind.SUPPORT, "inferred-support"
    return ReqKind.BEHAVIOR, "inferred-behavior"


# ---------------------------------------------------------------------------
# Three-channel coverage enrichment (ADR-0.0.59 Decision item 3)
# ---------------------------------------------------------------------------


def _normalise_kind_spelling(value: object) -> object:
    """Uppercase a kind spelling so ``support`` and ``SUPPORT`` name one kind.

    Non-strings pass through untouched so ``ReqKind`` itself rejects them.

    Returns:
        The string uppercased, or any non-string value unchanged.

    """
    return value.upper() if isinstance(value, str) else value


ReqKindValue = Annotated[ReqKind, BeforeValidator(_normalise_kind_spelling)]
"""A kind spelling validated against the taxonomy, case-insensitively."""

_GRANDFATHERING_CACHE_ADAPTER: TypeAdapter[dict[str, ReqKind]] = TypeAdapter(
    dict[str, ReqKindValue]
)
"""One parse path for the override cache, shared by the file loader and direct callers."""


class ReqKindGrandfatheringCache(RootModel[dict[str, ReqKindValue]]):
    """Operator-authored REQ-ID -> taxonomy-kind override cache.

    Schema for ``data/req_kind_grandfathering.json``. Loading is fail-closed
    (GHI #544): malformed JSON, or a value naming no real kind, raises
    ``pydantic.ValidationError`` instead of silently degrading, which would
    silently broaden BEHAVIOR proof-channel enforcement.

    The value domain is ``ReqKind`` itself, not ``str`` (GHI #615). Typing it
    as ``str`` admitted any spelling and left the resolver to coerce unknowns
    to ``BEHAVIOR`` -- so ``STRUCTURAL_FENCE`` (the Python member name, and the
    natural typo) silently discarded the operator's exemption and re-imposed
    the very proof channel they had waived, with no diagnostic. Spelling
    tolerance belongs in the validator; membership is not negotiable.
    """

    model_config = ConfigDict(frozen=True)


def load_req_kind_grandfathering_cache(project_root: Path) -> dict[str, ReqKind]:
    """Load and validate ``data/req_kind_grandfathering.json``.

    Returns an empty cache when the file is absent (no override configured).
    Raises ``pydantic.ValidationError`` when the file exists but is malformed
    or names a kind outside the taxonomy; callers must not suppress it.

    Returns:
        Mapping of REQ id to its overriding ReqKind; empty when the file is absent.

    """
    cache_path = project_root / "data" / "req_kind_grandfathering.json"
    if not cache_path.exists():
        return {}
    raw = cache_path.read_text(encoding="utf-8")
    return dict(ReqKindGrandfatheringCache.model_validate_json(raw).root)


def _support_status(
    req_text: str,
    req_id: str,
    project_root: Path | None,
    dispatch_scope: ScopeDispatcher | None,
) -> str:
    """Resolve one SUPPORT REQ, or ``"advisory-support"`` when no project root is given.

    Returns:
        The resolver's verdict, or ``"advisory-support"`` for a legacy call with no project root.

    Raises:
        ValueError: a project root is given without the dispatcher its validator arm needs.

    """
    if project_root is None:
        return "advisory-support"
    if dispatch_scope is None:
        msg = "a SUPPORT REQ resolved against a project root needs a dispatch_scope"
        raise ValueError(msg)
    return resolve_support_proof(
        req_text, project_root, dispatch_scope=dispatch_scope, req_id=req_id
    )


def compute_three_channel_coverage(
    report: CoverageReport,
    known_reqs: list[DiscoveredReq],
    grandfathering_cache: Mapping[str, ReqKind | str] | None = None,
    project_root: Path | None = None,
    *,
    dispatch_scope: ScopeDispatcher | None = None,
    context: IdentityContext | None = None,
) -> CoverageReport:
    """Enrich a CoverageReport with per-REQ taxonomy kind and proof-channel status.

    The rollups are recomputed with each REQ under its stored owner, read from
    *context* through the identity seam (RP-0002 task 4); with no context the seam
    reads the REQ's spelling, marked as the fallback it is.

    A SUPPORT REQ resolved against *project_root* runs its cited validator scope
    through *dispatch_scope*, which the command layer supplies; resolving one with a
    project root and no dispatcher raises ``ValueError`` rather than guessing a verdict.

    Additive: existing ``compute_coverage`` result passes through unchanged
    except that each ``CoverageEntry`` receives populated ``taxonomy_kind``,
    ``proof_channel``, and ``proof_status`` fields.  ``CoverageRollup`` objects
    gain ``behavior_uncovered_reqs`` and ``grandfathered_reqs`` counts.

    Resolution order for taxonomy kind:
    1. Operator override in ``grandfathering_cache`` (highest priority)
    2. Declared ``[kind]`` tag on the REQ line (``entity.taxonomy_kind``)
    3. One-shot inference heuristic (``infer_req_kind``)

    Proof-status semantics:
    - BEHAVIOR + covered  → ``"pass"``
    - BEHAVIOR + uncovered → ``"fail"`` (fail-closed; counted in ``behavior_uncovered_reqs``)
    - SUPPORT + ``project_root`` → real ``proof_status`` via ``resolve_support_proof``
      (``"pass"`` / ``"unproven-support"`` / ``"unproven-recursion-fence"``)
    - SUPPORT + no ``project_root`` → ``"advisory-support"`` (legacy callers; unchanged)
    - STRUCTURAL-FENCE + ``project_root`` → real anchor check via ``resolve_fence_proof``
      (``"pass"`` / ``"unproven-fence"``)
    - STRUCTURAL-FENCE + no ``project_root`` → ``"unproven-fence"`` (fail-close; never advisory)
    - Untagged + inferred → ``"inferred-<kind>"`` (advisory; counted in ``grandfathered_reqs``)

    Returns:
        A new CoverageReport whose entries carry `taxonomy_kind`, `proof_channel` and
        `proof_status`, with the per-OBPI, per-ADR and summary rollups recomputed from them; entries
        whose REQ id does not parse are left out of the OBPI and ADR rollups.

    """
    from gzkit.traceability import CoverageEntry, CoverageRollup
    from gzkit.traceability import CoverageReport as _CoverageReport

    # Validated here, not only in the file loader: an in-process caller passing a
    # dict directly is an entry point too, and a schema that holds on one path
    # while another accepts anything is the bypass GHI #615 names.
    cache = _GRANDFATHERING_CACHE_ADAPTER.validate_python(grandfathering_cache or {})
    req_index: dict[str, DiscoveredReq] = {str(d.entity.id): d for d in known_reqs}

    def _enrich(entry: CoverageEntry) -> CoverageEntry:
        dreq = req_index.get(entry.req_id)

        # Resolve taxonomy kind
        if entry.req_id in cache:
            # Validated at load; an unknown spelling never reaches here (GHI #615).
            resolved_kind = cache[entry.req_id]
            inferred = False
            status_suffix = resolved_kind.value.lower().replace("_", "-")
        elif dreq is not None and dreq.entity.taxonomy_kind is not None:
            # Validated by `ReqEntity`; no coercing lookup needed (GHI #615).
            resolved_kind = dreq.entity.taxonomy_kind
            inferred = False
            status_suffix = None
        else:
            description = dreq.entity.description if dreq else entry.req_id
            resolved_kind, status_suffix = infer_req_kind(description)
            inferred = True

        channel = _KIND_TO_CHANNEL[resolved_kind]

        # Compute proof_status
        if inferred:
            proof_status = status_suffix  # "inferred-behavior" / "inferred-support" / …
        elif resolved_kind == ReqKind.BEHAVIOR:
            proof_status = "pass" if entry.covered else "fail"
        elif resolved_kind == ReqKind.SUPPORT:
            req_text = dreq.entity.description if dreq else ""
            proof_status = _support_status(req_text, entry.req_id, project_root, dispatch_scope)
        elif project_root is not None:
            req_text = dreq.entity.description if dreq else ""
            proof_status = resolve_fence_proof(entry.req_id, project_root, req_text)
        else:
            proof_status = "unproven-fence"

        return entry.model_copy(
            update={
                "taxonomy_kind": resolved_kind.value,
                "proof_channel": channel.value,
                "proof_status": proof_status,
            }
        )

    enriched_entries = [_enrich(e) for e in report.entries]

    def _recompute_rollup(identifier: str, entries: list[CoverageEntry]) -> CoverageRollup:
        total = len(entries)
        covered = sum(1 for e in entries if e.covered)
        behavior_uncovered = sum(
            1
            for e in entries
            if e.taxonomy_kind == ReqKind.BEHAVIOR.value and e.proof_status == "fail"
        )
        grandfathered = sum(
            1
            for e in entries
            if e.proof_status
            in {
                "advisory-support",
                "grandfathered-support",
                "inferred-support",
                "inferred-structural-fence",
                "inferred-behavior",
            }
        )
        return CoverageRollup(
            identifier=identifier,
            total_reqs=total,
            covered_reqs=covered,
            uncovered_reqs=total - covered,
            coverage_percent=round(covered / total * 100, 1) if total > 0 else 0.0,
            behavior_uncovered_reqs=behavior_uncovered,
            grandfathered_reqs=grandfathered,
        )

    # Recompute rollups from enriched entries
    from gzkit.traceability import _obpi_sort_key, adr_sort_key, req_rollup_keys
    from gzkit.triangle import ReqId as _ReqId

    obpi_groups: dict[str, list[CoverageEntry]] = {}
    adr_groups: dict[str, list[CoverageEntry]] = {}
    for entry in enriched_entries:
        try:
            _ReqId.parse(entry.req_id)
        except ValueError:
            continue
        obpi_key, adr_key = req_rollup_keys(entry.req_id, context)
        obpi_groups.setdefault(obpi_key, []).append(entry)
        adr_groups.setdefault(adr_key, []).append(entry)

    obpi_items = sorted(obpi_groups.items(), key=lambda kv: _obpi_sort_key(kv[0]))
    adr_items = sorted(adr_groups.items(), key=lambda kv: adr_sort_key(kv[0]))
    by_obpi = list(starmap(_recompute_rollup, obpi_items))
    by_adr = list(starmap(_recompute_rollup, adr_items))
    summary = _recompute_rollup(report.summary.identifier, enriched_entries)

    return _CoverageReport(
        by_adr=by_adr,
        by_obpi=by_obpi,
        entries=enriched_entries,
        summary=summary,
    )
