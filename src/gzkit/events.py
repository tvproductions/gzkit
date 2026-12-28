"""Typed ledger event models with Pydantic discriminated unions.

Typed event models provide discriminated-union parsing for ledger entries.
The nested evidence models referenced by these events (``EventAnchor`` and
the OBPI-receipt evidence payloads) live in :mod:`gzkit.event_evidence`.
"""

import re
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Annotated, Any, ClassVar, Literal, Self, cast, override

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    TypeAdapter,
    ValidationInfo,
    field_validator,
    model_serializer,
    model_validator,
)

from gzkit.core.domain.identifiers import (
    SLUG_BODY,
    AdrEdition,
    AdrRecordId,
    DispatchId,
    DscRecordId,
    EntRecordId,
    OutRecordId,
    ReqRecordId,
    RoRecordId,
    TagRecordId,
    WoRecordId,
)
from gzkit.event_evidence import EventAnchor
from gzkit.ledger import LEDGER_SCHEMA

if TYPE_CHECKING:
    from collections.abc import Mapping

# ---------------------------------------------------------------------------
# Typed event models (discriminated union over event type)
# ---------------------------------------------------------------------------


class _EventBase(BaseModel):
    """Common fields shared by all ledger event types."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    ts: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())
    schema_: str = Field(default=LEDGER_SCHEMA)
    parent: str | None = None

    _BASE_FIELDS: ClassVar[frozenset[str]] = frozenset(
        {"schema_", "event", "id", "ts", "parent"},
    )

    @model_validator(mode="before")
    @classmethod
    def _map_schema_key(cls, data: Any) -> Any:
        """Map 'schema' → 'schema_' for Pydantic field name."""
        if isinstance(data, dict) and "schema" in data and "schema_" not in data:
            data = dict(data)
            data["schema_"] = data.pop("schema")
        return data

    @model_serializer
    def _serialize(self) -> dict[str, Any]:
        """Serialize with schema_→schema mapping and typed fields flattened."""
        result: dict[str, Any] = {
            "schema": self.schema_,
            "event": self.event,  # ty: ignore[missing-attribute]
            "id": self.id,
            "ts": self.ts,
        }
        if self.parent not in {None, ""}:
            result["parent"] = self.parent
        # Flatten event-specific fields
        for name in type(self).model_fields:
            if name not in self._BASE_FIELDS:
                value = getattr(self, name)
                if value is not None:
                    result[name] = value
        return result

    @property
    def extra(self) -> dict[str, Any]:
        """Backward-compatible extra dict for code that accesses event.extra."""
        result: dict[str, Any] = {}
        for name in type(self).model_fields:
            if name not in self._BASE_FIELDS:
                value = getattr(self, name)
                if value is not None:
                    result[name] = value
        return result


class ProjectInitEvent(_EventBase):
    """project_init event."""

    event: Literal["project_init"]
    mode: str


class PrdCreatedEvent(_EventBase):
    """prd_created event."""

    event: Literal["prd_created"]


class ConstitutionCreatedEvent(_EventBase):
    """constitution_created event."""

    event: Literal["constitution_created"]


class ObpiCreatedEvent(_EventBase):
    """obpi_created event."""

    event: Literal["obpi_created"]
    source: str | None = None


class AdrCreatedEvent(_EventBase):
    """adr_created event."""

    event: Literal["adr_created"]
    lane: str
    source: str | None = None


class ArtifactEditedEvent(_EventBase):
    """artifact_edited event."""

    event: Literal["artifact_edited"]
    path: str
    session: str | None = None
    commit: str | None = Field(
        default=None, description="Commit SHA the backstop recorder observed (GHI #847)"
    )
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")
    reason: str | None = None


class AttestedEvent(_EventBase):
    """attested event."""

    event: Literal["attested"]
    status: str
    by: str
    reason: str | None = None
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")


class GateCheckedEvent(_EventBase):
    """gate_checked event."""

    event: Literal["gate_checked"]
    gate: int
    status: str
    command: str
    returncode: int
    evidence: str | None = None
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")


class CloseoutInitiatedEvent(_EventBase):
    """closeout_initiated event."""

    event: Literal["closeout_initiated"]
    by: str
    mode: str
    evidence: dict[str, Any] | None = None


class AuditReceiptEmittedEvent(_EventBase):
    """audit_receipt_emitted event."""

    event: Literal["audit_receipt_emitted"]
    receipt_event: str
    attestor: str
    evidence: dict[str, Any] | None = None
    anchor: EventAnchor | None = None
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")


class ObpiReceiptEmittedEvent(_EventBase):
    """obpi_receipt_emitted event."""

    event: Literal["obpi_receipt_emitted"]
    receipt_event: str
    attestor: str
    evidence: dict[str, Any] | None = None
    obpi_completion: str | None = None
    anchor: EventAnchor | None = None


class ArtifactRenamedEvent(_EventBase):
    """artifact_renamed event."""

    event: Literal["artifact_renamed"]
    new_id: str
    reason: str | None = None
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")
    kind: str | None = None
    semver: str | None = None
    prior_kind: str | None = None
    prior_semver: str | None = None
    demoted_at: str | None = None
    collision_resolution: str | None = None
    operator: str | None = None
    note: str | None = None
    ghi: int | None = None


class FoundationGrandfatheredEvent(_EventBase):
    """foundation_grandfathered event.

    Terminality witness for one closed-manifest `kind: foundation` entry
    (ADR-0.34.0 Foundation Sunset, OBPI-04). Emitted once per
    ``data/foundation_grandfather.json`` entry at populate time
    (backfill-at-populate); ``id`` MUST carry the full slugged ADR id (e.g.
    ``ADR-0.0.9-state-doctrine-source-of-truth``), never a bare semver — the
    reader (``gzkit.governance.trust_audits.taxonomy._grandfathered_event_ids``)
    does exact string set-difference against on-disk frontmatter ids. This
    event is Gate-5-witnessed: for pre-ledger foundations, the human
    attestation of the migration IS the terminality witness, so ``attestor``
    is carried for the audit trail even though the reader itself ignores it.
    """

    event: Literal["foundation_grandfathered"]
    title: str
    semver: str
    frozen_at: str
    # REQUIRED and non-blank. This event IS the Gate-5 terminality witness, and
    # the taxonomy reader admits any event of this type carrying a non-empty id
    # WITHOUT inspecting the witness — so if the model tolerated a missing or
    # empty attestor, a hand-constructed event would satisfy REQ-02's structural
    # proof with no Gate-5 authority behind it. Enforcing it here means such an
    # event fails `gz validate --ledger` (a bound `gz check` step) even though the
    # reader itself is indifferent.
    attestor: str = Field(..., min_length=1, description="Gate-5 human witness")
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")

    @field_validator("attestor")
    @classmethod
    def _attestor_is_not_blank(cls, value: str) -> str:
        """Reject a whitespace-only attestor.

        ``min_length=1`` counts CHARACTERS, so ``"   "`` satisfies it while naming
        no witness at all — a measured bypass of the very guard this field exists
        to be. Stripped-nonempty is the actual invariant.

        Returns:
            The attestor unchanged.

        """
        if not value.strip():
            msg = "attestor must name a witness — whitespace is not an attestation"
            raise ValueError(msg)
        return value


class AdrAnnotatedEvent(_EventBase):
    """adr_annotated event."""

    event: Literal["adr_annotated"]
    annotation: str
    source_framework: str | None = None
    rationale: str | None = None


class LifecycleTransitionEvent(_EventBase):
    """lifecycle_transition event."""

    event: Literal["lifecycle_transition"]
    content_type: str
    from_state: str
    to_state: str


class AgentSyncCompletedEvent(_EventBase):
    """agent_sync_completed event — mechanical witness for control-surface sync (GHI #369)."""

    event: Literal["agent_sync_completed"]
    updated_paths: list[str]
    canonical_rule_count: int


class AdrEvalCompletedEvent(_EventBase):
    """adr_eval_completed event — ADR evaluation scorecard summary."""

    event: Literal["adr_eval_completed"]
    verdict: str
    adr_weighted_total: float
    obpi_count: int
    action_item_count: int


class AdrEvaluationEvent(_EventBase):
    """adr-evaluation event — full per-dimension scores (ADR-0.0.26-01)."""

    event: Literal["adr-evaluation"]
    artifact_id: str
    artifact_type: str
    dimensions: dict[str, float]
    scores: dict[str, float]
    weighted_total: float
    red_team_challenges_fired: list[str]
    evaluator_persona: str
    timestamp: str


class AuditGeneratedEvent(_EventBase):
    """audit_generated event — heavy-lane ADR audit artifact creation."""

    event: Literal["audit_generated"]
    audit_file: str
    audit_plan_file: str
    passed: StrictBool


class ObpiLockClaimedEvent(_EventBase):
    """obpi_lock_claimed event — multi-agent OBPI claim record."""

    event: Literal["obpi_lock_claimed"]
    agent: str
    ttl_minutes: int
    branch: str
    session_id: str


class ObpiLockReleasedEvent(_EventBase):
    """obpi_lock_released event — OBPI lock release record."""

    event: Literal["obpi_lock_released"]
    agent: str
    force: StrictBool = False
    handoff_path: str | None = None


class ObpiLockTtlWarningEvent(_EventBase):
    """obpi_lock_ttl_warning event — held lock past 50% TTL, not yet expired."""

    event: Literal["obpi_lock_ttl_warning"]
    agent: str
    elapsed_minutes: float
    ttl_minutes: int


class ObpiLockLeaseExpiredEvent(_EventBase):
    """obpi_lock_lease_expired event — a work lock outlived its TTL and stays held.

    A booked status, never an eviction (operator ruling 2026-10-18, applied to the
    token block as to the hangar). Booked once per claim by the lock reaper.
    """

    event: Literal["obpi_lock_lease_expired"]
    agent: str
    claimed_at: str
    ttl_minutes: int
    elapsed_minutes: float


class ObpiWithdrawnEvent(_EventBase):
    """obpi_withdrawn event — withdrawal record for a non-completing OBPI brief."""

    event: Literal["obpi_withdrawn"]
    reason: str
    attestor: str = ""


class LegacyUnitWithdrawnEvent(_EventBase):
    """legacy_unit_withdrawn event — `gz obpi withdraw`'s successor (RO-14 ruling 13).

    Written only by ``gz wp withdraw-legacy``. ``id`` is the legacy unit's id, and the
    attestor is the human who witnessed the withdrawal, never defaulted.
    """

    event: Literal["legacy_unit_withdrawn"]
    reason: str = Field(..., min_length=1, description="Why, and where its REQs went")
    attestor: str = Field(..., min_length=1, description="The human witness")


class ObpiParkedEvent(_EventBase):
    """obpi_parked event — reversible retirement of an OBPI whose parent left active status.

    Distinct from ``obpi_withdrawn`` (permanent, one-way, not re-completable) and
    from ``obpi_completion_repudiated`` (reverses a Gate-5). A parked OBPI is its
    parent's decomposition, still valid at authoring time, held against a parent
    that moved to pool — it becomes live again when the parent is re-promoted.

    Authored under GHI #584: the GHI #520 Day-0 demotion renamed 28 ADRs without
    transacting over their children, stranding 237 ``obpi_created`` records with
    no terminal event and no resolvable parent.
    """

    event: Literal["obpi_parked"]
    parked_to: str = Field(..., min_length=1, description="Pool id the parent ADR became")
    reason: str = Field(..., min_length=1, description="Transition that caused the park")
    backfill: str | None = Field(default=None, description="GHI tag when parked retroactively")
    attestor: str | None = Field(default=None, description="Human witness for a bulk backfill")


class ObpiUnparkedEvent(_EventBase):
    """obpi_unparked event — a parked OBPI released when its parent is re-promoted (GHI #584)."""

    event: Literal["obpi_unparked"]
    unparked_from: str = Field(..., min_length=1, description="Pool id the parent promoted from")
    reason: str = Field(..., min_length=1, description="Transition that released the park")
    attestor: str | None = None
    ghi: str | None = None


class ObpiBlockedOnOperatorEvent(_EventBase):
    """obpi_blocked_on_operator event — the OBPI's next legitimate action is a human's.

    Authored under GHI #887. Measured on ``OBPI-0.35.0-02`` over 2026-08-25/26:
    the brief became structurally uncompletable — every remaining finding needed
    an operator decision, not an implementation — and the pipeline kept launching
    against it. 21 ``red_receipt_emitted``, 10 ``task_started``, ZERO
    ``task_completed``, 4 ``pipeline_launched``, 4 agents, three adversary rounds
    run after the claim could no longer be accepted regardless of their verdict.

    Distinct from ``obpi_parked``, whose required ``parked_to`` names the pool id
    the parent ADR became: here the parent is live and the brief is fine. Distinct
    from ``task_blocked``, which is one TASK inside the brief, not the brief.

    ``next_operator_action`` is required alongside ``reason`` and carries the
    concrete decision awaited. A reason alone records a complaint; naming the
    action is what makes the block dischargeable by someone other than its author.
    """

    event: Literal["obpi_blocked_on_operator"]
    reason: str = Field(..., min_length=1, description="Why the OBPI cannot proceed")
    next_operator_action: str = Field(
        ..., min_length=1, description="The concrete decision the operator owes"
    )


class ObpiUnblockedEvent(_EventBase):
    """obpi_unblocked event — the operator ruled and the OBPI may proceed (GHI #887).

    Composes with ``obpi_blocked_on_operator`` as a forward corrective pair over
    the append-only ledger; ``gzkit.obpi_lifecycle.operator_block_state`` nets the
    sequence. ``ruling`` carries the operator's decision so the block's discharge
    is readable from Layer 2 rather than only from the session that produced it —
    the same durability argument GHI #676 made for the Step-4b verdict.
    """

    event: Literal["obpi_unblocked"]
    ruling: str = Field(..., min_length=1, description="The operator's decision, verbatim")
    operator: str = Field(..., min_length=1, description="Who ruled")


#: A dispatch id as the runtime mints it (RP-12 ruling 1): ``D-`` and 16 hex digits, the
#: identifier module's one named exception to W17.
DISPATCH_ID_PATTERN = DispatchId.body()
#: A slug, the last part of a record id: lowercase words joined by hyphens, opening with a
#: letter (W17), the identifier module's.
SLUG_PATTERN = SLUG_BODY
#: An outcome's record id, ``OUT-nnnn-<slug>``, by which an event names it, never its code
#: (requirements model § 13.6; contract § Rulings of 2026-12-17).
OUTCOME_RECORD_ID_PATTERN = OutRecordId.body()
#: A catalog REQ's id, ``REQ-nnnn-<slug>``, the identifier module's form (§ 13.2).
REQ_RECORD_ID_PATTERN = ReqRecordId.body()
#: A classic ADR's decision id, ``ADR-nnnn-<slug>`` (W71), and one edition of it,
#: ``ADR-nnnn-nnn`` (W82), in the identifier module's forms.
ADR_DECISION_ID_PATTERN = AdrRecordId.body()
ADR_EDITION_PATTERN = AdrEdition.body()
#: Where a classic ADR's editions live (operator, 2026-12-22): one file per edition.
ADR_EDITION_PATH_PATTERN = rf"^docs/design/decisions/{ADR_EDITION_PATTERN}-{SLUG_BODY}\.md$"
#: A tag's id (RP-12 ruling 111), in the identifier module's form: ``TAG-nnnn-<slug>``.
TAG_ID_PATTERN = TagRecordId.body()
#: An order's id inside another id, in the identifier module's forms: ``WO-`` or ``RO-nnnn-<slug>``.
ORDER_ID_IN_ID_PATTERN = f"(?:{WoRecordId.body()}|{RoRecordId.body()})"
#: The kinds of (I) point a repair order carries (RP-12 rulings 14 and 242), a closed set:
#: a tag's hanging and its clearing, owed from the tag-out log; a restored control's red
#: witness (rulings 266 and 268) and the order's final inspection (ruling 271).
InspectionPointKind = Literal["hang", "clear", "red", "final"]
#: The kinds of control an order's freeze may declare, a closed set (RP-12 ruling 269):
#: the three tag kinds that owe a red witness (ruling 266) and the two model-oriented kinds
#: ruling 267 accepts on a declared self-test.
DeclaredControlKind = Literal["validator", "check", "hook", "skill", "rule"]
#: A declared control as its freeze and its point write it (RP-12 ruling 268):
#: ``<kind>:<name>``, the name in its registry's written form, `check:module-size`.
DECLARED_CONTROL_PATTERN = "(validator|check|hook|skill|rule):[A-Za-z0-9][A-Za-z0-9._:-]*"
#: An (I) point's id as `gz wp inspect --point` takes it (rulings 245, 268 and 271): a
#: tag's point, ``<TAG-id>/hang``, ``<TAG-id>/clear`` or ``<TAG-id>/red``; a declared
#: control's red witness, ``<order-id>/red/<kind>:<name>``; the order's ``<order-id>/final``.
INSPECTION_POINT_PATTERN = (
    f"(?:{TAG_ID_PATTERN}/(?:hang|clear|red)"
    f"|{ORDER_ID_IN_ID_PATTERN}/(?:final|red/{DECLARED_CONTROL_PATTERN}))"
)

#: A review's check tier (RP-12 ruling 15): second person, or inspection, signed by a QAI
#: dispatch alone. The closed set rulings 15 and 236 admit; the transport `tier` on a review
#: is another field, cross-vendor or not (ruling 238).
CheckTier = Literal["second-person", "inspection"]


class AcceptanceRecordedEvent(_EventBase):
    """Immutable acceptance contract, executed proof, or receipted review (GHI #985).

    A review row booked from RP-12 ruling 240 on carries the check tier its import bound,
    and the reviewer's dispatch where the import read one (a repair package's order,
    ruling 238); replay reads both back and re-reads no dispatch. A row carrying neither,
    booked before, replays as second person (ruling 239). An inspection's row also carries
    the point it signs, read from its QAI dispatch's subject (rulings 244 and 247).
    """

    event: Literal["acceptance_recorded"]
    record_type: Literal["contract", "proof", "review", "human-review"]
    payload: dict[str, Any] = Field(..., description="Captured canonical or executed record")
    check_tier: CheckTier | None = Field(
        None, description="The review's check tier its import bound (RP-12 ruling 240)"
    )
    dispatch_id: str | None = Field(
        None,
        pattern=f"^{DISPATCH_ID_PATTERN}$",
        description="The reviewer's dispatch the import bound (ruling 240)",
    )
    point: str | None = Field(
        None,
        pattern=f"^{INSPECTION_POINT_PATTERN}$",
        description="The (I) point an inspection signs, its QAI dispatch's subject (ruling 244)",
    )


class Stage2DispatchRecordedEvent(_EventBase):
    """stage2_dispatch_recorded event — one mandated Stage-2 role produced input.

    Authored under GHI #886. Dispatch credit previously lived ONLY in the
    pipeline marker under ``.claude/plans/``, which ``ADR-0.0.9``'s own table
    names Layer 3. Rule 5 of that ADR forecloses reading it for a verdict:
    *"Layer 3 artifacts cannot block gates. Only L1 (canon) and L2 (events) can
    be gate evidence."*

    Measured on ``OBPI-0.35.0-02``, 2026-08-26: implementer + spec-reviewer +
    quality-reviewer were dispatched and recorded 3/3 across two tasks, their
    findings drove two fix cycles, and the records were destroyed by
    ``gz obpi pipeline --clear-stale`` — the SANCTIONED recovery path. The gate
    then reported 0 of 3 against a run that had complied, and the loss was
    indistinguishable from the dispatch never having happened.

    The sibling that got this right is ``adversarial_validation``, whose own
    docstring states the principle this event was missing: without a ledger row
    the verdict lives only in an agent transcript or a vendor cache, so a run
    that skipped the gate and one that passed it leave identical records.
    """

    event: Literal["stage2_dispatch_recorded"]
    role: str = Field(..., min_length=1, description="Mandated Stage-2 role dispatched")
    model: str = Field(..., min_length=1, description="Model tier the role was dispatched at")
    task_id: int = Field(..., description="TASK the dispatch was made against")


class Stage2SingleDriverDeclaredEvent(_EventBase):
    """stage2_single_driver_declared event — a knowingly undispatched Stage 2 (GHI #886).

    The declaration is the COMPLIANT path for a session that genuinely cannot
    dispatch, and it is what converts the Stage-5 gate from BLOCK to PASS. It
    therefore has exactly the durability requirement its sibling has: a
    declaration destroyed by ``--clear-stale`` silently returns a declared run to
    the silent single-driver state the gate exists to refuse.

    Fixing only ``stage2_dispatch_recorded`` would have left the gate
    half-durable — the same defect surviving on the other half of the same
    verdict, which is the instance-not-class shape ``AGENTS.md`` § DO IT RIGHT #1
    forbids.
    """

    event: Literal["stage2_single_driver_declared"]
    reason: str = Field(..., min_length=1, description="Why this run could not dispatch")


class ObpiSupersededEvent(_EventBase):
    """obpi_superseded event — one OBPI superseded by another (OBPI-0.31.0-02).

    The ``withdrawn``/``superseded`` transitions in OBPI-01's
    ``CANONICAL_TRANSITIONS`` declare a ``human_attested`` witness; the
    witnessing attestor is carried on the emitted event (enforced non-empty at
    the CLI boundary in ``obpi_supersede_cmd``).
    """

    event: Literal["obpi_superseded"]
    superseded_by: str = Field(..., min_length=1)
    rationale: str = Field(..., min_length=1)
    attestor: str = Field(..., min_length=1)


class ObpiCompletionRepudiatedEvent(_EventBase):
    """obpi_completion_repudiated event — governed reversal of fabricated Gate-5 (ADR-0.0.71)."""

    event: Literal["obpi_completion_repudiated"]
    repudiated_receipt: str
    cause: Literal["model-induced-fabrication", "operator-error", "verification-invalid"]
    attestor: str = Field(..., min_length=1)
    reason: str = Field(..., min_length=1)


class LedgerEventCorrectedEvent(_EventBase):
    """ledger_event_corrected — append-only corrective action over any event (GHI #611).

    Operator intent, verbatim: *"we need the power to UNDO agent (or human)
    error"*, *"not to erase the ledger, but to provide subsequent corrective
    actions."* Corrective work under ADR-0.0.71, whose § Intent named
    repudiation a **port** with ``obpi_completion_repudiated`` as its *first
    adapter*; this is that port, generalized past OBPI Gate-5 to every event
    type.

    The subject is named by the ``(event, id, ts)`` triple rather than by a row
    id, because the ledger has none: ``id`` carries the *artifact*, so an
    artifact's tenth event and its first share it. See
    :mod:`gzkit.ledger_corrections` for the netting rule and for why ``void``
    and ``discharged`` are two dispositions rather than one.

    This event's own ``id`` is the SUBJECT's id, so a correction sits on the
    artifact it corrects and a lineage query finds it without a join.
    """

    event: Literal["ledger_event_corrected"]
    subject_event: str = Field(..., min_length=1, description="Corrected row's event type")
    subject_id: str = Field(..., min_length=1, description="Corrected row's id field")
    subject_ts: str = Field(..., min_length=1, description="Corrected row's timestamp")
    disposition: Literal["void", "discharged", "reinstated"]
    cause: Literal["agent-error", "operator-error", "runtime-error", "condition-resolved"]
    attestor: str = Field(..., min_length=1, description="Human recording the correction")
    reason: str = Field(..., min_length=1, description="Why the correction is warranted")

    @field_validator("subject_event", "subject_id", "subject_ts", "attestor", "reason")
    @classmethod
    def _is_not_blank(cls, value: str, info: ValidationInfo) -> str:
        """Reject a whitespace-only value on every field that must carry content.

        ``min_length=1`` counts CHARACTERS, so ``"   "`` satisfied it. The other
        two surfaces that read these fields already measure the STRIPPED length —
        ``gz ledger correct`` strips before its guard, and the ledger validator
        was taught to strip under GHI #882 — which left this model, the one
        constructor callers actually reach, as the single surface that would mint
        a whitespace-attributed correction. Same invariant as
        ``FoundationGrandfatheredEvent._attestor_is_not_blank`` above, applied to
        the whole set of fields whose emptiness would make the row meaningless.

        Returns:
            The value unchanged.

        """
        if not value.strip():
            msg = (
                f"{info.field_name} must carry content — whitespace names no "
                "subject, no witness and no reason"
            )
            raise ValueError(msg)
        return value


class SecurityFloorOverriddenEvent(_EventBase):
    """security_floor_overridden — witnessed --accept-security-floor override (ADR-0.0.72-04)."""

    event: Literal["security_floor_overridden"]
    obpi_id: str = Field(..., min_length=1)
    surfaces: str = Field(..., min_length=1)
    reason: str = Field(..., min_length=1)
    attestor: str = Field(..., min_length=1)


class ObpiCompletionUncoveredAcceptEvent(_EventBase):
    """obpi_completion_uncovered_accept event — records one REQ-coverage waiver (ADR-0.0.25-02)."""

    event: Literal["obpi_completion_uncovered_accept"]
    obpi_id: str
    req_id: str
    operator: str
    rationale: str
    acceptance_type: str
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")


class PatchReleaseEvent(_EventBase):
    """patch-release event — GHI-driven patch release ceremony record."""

    event: Literal["patch-release"]
    version: str
    previous_version: str
    tag: str | None = None
    ghi_summary: list[dict[str, Any]]
    manifest_path: str
    foundation_summary: list[dict[str, Any]] | None = None


class PipelineMarkerPurgedEvent(_EventBase):
    """pipeline_marker_purged event — auto-purge of orphaned pipeline-active marker (GHI #399)."""

    event: Literal["pipeline_marker_purged"]
    reason: str
    marker_path: str


class PipelineLaunchedEvent(_EventBase):
    """pipeline_launched event — emitted at Stage 1 when the active marker is written (GHI #412).

    Carries the nonce embedded in the marker payload so the agent-relayed
    attestation gate can cross-check that the marker was produced by an
    operator-initiated pipeline launch (rather than a forged file).
    """

    event: Literal["pipeline_launched"]
    nonce: str = Field(..., pattern=r"^[a-f0-9]{32}$", description="The marker's 32-hex nonce")
    marker_path: str
    lane: str
    entry: str | None = None


class PipelineStageTransitionEvent(_EventBase):
    """pipeline_stage_transition event — one boundary a pipeline run crossed (GHI #1172).

    The Layer-2 source for a run's position (OBPI-0.35.0-15 Requirement 18). A
    pipeline marker under ``.claude/plans/`` is Layer 3 and is deleted by the
    sanctioned recovery paths, so a position recorded only there is lost with
    it. Each recorded boundary appends one of these BEFORE the marker is
    written, and ``gz state --repair`` rebuilds a missing marker by replaying
    them after the run's ``pipeline_launched`` event.

    ``stage`` is closed over the four canonical stages named by
    ``pipeline_stage_fence.CANONICAL_STAGES``. A position inside a stage is
    carried by the ``position_*`` fields and never as a stage value: the
    post-Stage-2 fence and the marker authenticity check both refuse a stage
    outside the canonical set, and this row is what a rebuild writes back.
    """

    event: Literal["pipeline_stage_transition"]
    stage: Literal["implement", "verify", "ceremony", "sync"] = Field(
        ..., description="Canonical stage the run has reached"
    )
    position_kind: Literal["task", "phase", "round", "step"] = Field(
        ...,
        description="Position inside the stage: Stage 2 task, 3 phase, 4 round or 5 step",
    )
    position_label: str = Field(
        ..., min_length=1, description="Which task, phase, round or step was reached"
    )
    boundary: str = Field(..., min_length=1, description="Command that marked the crossing")
    blockers: list[str] | None = Field(
        default=None, description="Blockers the boundary recorded, when it recorded any"
    )


# ---------------------------------------------------------------------------
# TASK ledger events (ADR-0.22.0 / OBPI-0.22.0-02)
# ---------------------------------------------------------------------------


class _TaskEventBase(_EventBase):
    """Common fields shared by all TASK-level ledger events."""

    task_id: str = Field(..., description="TASK identifier (e.g. TASK-0.22.0-01-01-01)")
    obpi_id: str = Field(..., description="Parent OBPI identifier")
    adr_id: str = Field(..., description="Parent ADR identifier")
    agent: str = Field(..., description="Agent that emitted the event")


class TaskStartedEvent(_TaskEventBase):
    """task_started event — emitted for both initial start and resume from blocked."""

    event: Literal["task_started"]


class TaskCompletedEvent(_TaskEventBase):
    """task_completed event."""

    event: Literal["task_completed"]


class TaskBlockedEvent(_TaskEventBase):
    """task_blocked event — includes a reason for the block."""

    event: Literal["task_blocked"]
    reason: str = Field(..., description="Reason the task is blocked")


class TaskEscalatedEvent(_TaskEventBase):
    """task_escalated event — includes reason and optional escalation target."""

    event: Literal["task_escalated"]
    reason: str = Field(..., description="Reason the task is escalated")
    escalated_to: str | None = Field(None, description="Escalation target (person/team)")


# ---------------------------------------------------------------------------
# Intrinsic complexity attestation (OBPI-0.0.29-07)
# ---------------------------------------------------------------------------


class IntrinsicComplexityAttestationEvent(_EventBase):
    """intrinsic-complexity-attestation event (OBPI-0.0.29-07).

    Records a human-attested declaration that a named function's cyclomatic
    complexity is irreducibly intrinsic. Emitted by ``gz complexity advise
    --attest-intrinsic``.
    """

    event: Literal["intrinsic-complexity-attestation"]
    file_path: str = Field(..., description="Source file containing the function")
    qualname: str = Field(..., description="Qualified name of the function")
    reason: str = Field(..., description="Human-readable rationale for attestation")
    attestor: str = Field(..., description="Full name of the attesting human")
    attestation_date: str = Field(..., description="ISO 8601 date of attestation")
    metric: str = Field(..., description="Complexity metric key (e.g. radon_cc)")
    crossing_band: Literal["block", "warn", "advise"] = Field(
        ..., description="Threshold band crossed at attestation time"
    )
    crossing_value: float = Field(..., description="Observed metric value at attestation time")
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")


class DistributionBaselineRegeneratedEvent(_EventBase):
    """distribution_baseline_regenerated event — baseline manifest rewrite (OBPI-0.0.32-15).

    Emitted when ``gz validate --distribution --regenerate`` rewrites
    ``data/distribution_baseline_manifest.json`` from on-disk canonical surface
    truth. Layer-2 witness symmetric to ``agent_sync_completed``.
    """

    event: Literal["distribution_baseline_regenerated"]
    surfaces_walked: list[str]
    file_count: int
    manifest_hash_before: str
    manifest_hash_after: str


class CompositionRenderedEvent(_EventBase):
    """composition_rendered event — constitutional invariant composition render (ADR-0.0.37)."""

    event: Literal["composition_rendered"]
    invariant_count: int
    target: str
    byte_count: int
    render_ts: str
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")


class CompositionDriftDetectedEvent(_EventBase):
    """composition_drift_detected event — registry vs. committed target drift (ADR-0.0.37)."""

    event: Literal["composition_drift_detected"]
    target: str
    diff_first_50_lines: str
    render_ts: str


class ChoreDecommissionProcessedEvent(_EventBase):
    """chore_decommission_processed event — file processed by the tautological-tests chore."""

    event: Literal["chore_decommission_processed"]
    file_path: str
    disposition: str
    obpi_id: str | None = None
    task_id: str | None = None


class CorpusEntryAppendedEvent(_EventBase):
    """corpus_entry_appended event — append-only corpus capture (ADR-0.0.37, OBPI-19).

    Layer-2 witness that a ``CorpusEntry`` was appended to the per-surface corpus
    store by ``gz content remember``. Carries the addressing tuple needed for
    bidirectional audit; never written for a rendered-surface edit.
    """

    event: Literal["corpus_entry_appended"]
    surface: str
    section: str
    entry_id: str
    tier: str


class CorpusEntryRetiredEvent(_EventBase):
    """corpus_entry_retired event — append-only corpus retirement (GHI #635).

    Layer-2 witness that ``gz content retire`` appended a retraction row superseding
    an earlier entry. Distinct from ``corpus_entry_appended`` because it changes what
    canon *currently* requires — the surface's invariant floor shrinks — which is the
    fact an auditor looks for, not merely that a row was added. Nothing is deleted;
    the retired entry keeps its provenance on disk.

    ``floor_direction`` and ``floor_moved_ids`` are what an auditor asking "was a
    0-Kelvin-floor entry un-bound or revived, and by whom?" actually needs -- ``tier``
    is only a PROXY for that question and cannot answer it, because a ``compressible``
    tombstone over an invariant target moves the floor. ``tier`` and ``attestor``
    (OBPI-0.35.0-02) remain recorded: ``tier`` is the RETIRED entry's own tier and is always
    known. ``attestor`` is legitimately empty on a routine compressible-tier
    retirement — the corpus-attestation gate guards only the invariant floor
    (`retire.py`), so this field is never required non-empty here.
    """

    event: Literal["corpus_entry_retired"]
    surface: str
    retired_entry_id: str
    retraction_entry_id: str
    reason: str
    # Both tombstone fields carry a default because this model must parse HISTORY, not
    # only rows this release writes. `tier` was added by OBPI-0.35.0-02; five committed
    # rows predate it (.gzkit/ledger.jsonl:13992,15045,15047,15075,15117) and the ledger
    # is append-only, so they can never grow the key. `schemas/ledger.json` leaves `tier`
    # out of `required` for exactly that reason -- a required field here would make the
    # two readers disagree about the same row: `gz validate --ledger` accepts it while
    # `parse_typed_event` raises. Held by TestTypedModelParsesEveryCommittedLedgerRow.
    tier: str = ""
    attestor: str = ""
    # `floor_direction` / `floor_moved_ids` (round-6 adversary, 2026-08-25): the
    # attestor gate authorizes on the invariant-liveness DELTA (`floor_added |
    # floor_removed`), but this event recorded only the RETIRED ROW'S TIER -- a proxy,
    # not the state. Measured: retiring a compressible tombstone over an invariant
    # entry printed "The invariant floor GREW" while the event carried
    # `tier='compressible'`, and that event with `attestor=''` passed `validate_ledger`
    # with zero errors. Layer 2 therefore could not tell an unaudited floor revival
    # from a routine compressible retirement, so a regression in the tombstone gate
    # would have stayed ledger-valid. Optional with defaults for the same reason `tier`
    # is: the ledger is append-only and committed rows can never grow the keys.
    floor_direction: Literal["unchanged", "shrank", "grew", "changed"] | None = None
    floor_moved_ids: list[str] = Field(default_factory=list)


class CorpusRetirementReconciledEvent(_EventBase):
    """corpus_retirement_reconciled event — after-the-fact tombstone accounting (GHI #885).

    A retraction row reached the corpus without the governed ``gz content retire``
    path: hand-appended (#885's bypass) or orphaned by a crash between the corpus
    write and the ledger appends (#878's partial-write window). This event records
    that a tombstone was FOUND unwitnessed and accounted for — never that the
    governed retirement ran.

    Kept DISTINCT from ``CorpusEntryRetiredEvent`` on purpose. Backfilling that
    type would retroactively witness a procedure nobody performed, which
    ``AGENTS.md`` § Attestation calls a fabricated receipt. Because the types are
    separate, an auditor reading Layer 2 can still tell a governed retirement from
    a reconciled one — collapsing them would destroy exactly the distinction
    ``--corpus-retirement-witness`` was built to preserve.

    No ``attestor`` and no floor delta: the reconciler observed neither. The
    retirement happened at an unknown earlier time under unknown authority, and
    inventing either field would be the same fabrication in a smaller costume.
    ``origin`` carries whatever forensic trace the corpus row itself holds.
    """

    event: Literal["corpus_retirement_reconciled"]
    surface: str
    retired_entry_id: str
    retraction_entry_id: str
    reason: str
    origin: str = ""


class CompositionCandidateEmittedEvent(_EventBase):
    """composition_candidate_emitted event — authoring-time candidate (OBPI-0.0.37-21).

    Layer-2 witness that ``gz content compose`` validated and staged a candidate
    rendition artifact. Carries per-tier byte evidence for the compose audit trail.
    """

    event: Literal["composition_candidate_emitted"]
    surface: str
    consumer: str
    setpoint: str
    invariant_bytes: int
    compressible_bytes_before: int
    compressible_bytes_after: int
    total_bytes: int
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")


class RenditionCommittedEvent(_EventBase):
    """rendition_committed event — operator-attested candidate→committed promotion (OBPI-0.0.37-22).

    Layer-2 witness that ``gz content commit`` promoted a staged candidate to the
    durable committed rendition under the corpus attestation, freezing the corpus
    content-fingerprint the rendition was attested against.
    """

    event: Literal["rendition_committed"]
    surface: str
    consumer: str
    corpus_fingerprint: str
    attestor: str
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")


class LandedArtifact(BaseModel):
    """One target of a landing's manifest: path, kind and old/new SHA-256 (OBPI-0.35.0-07)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    kind: Literal["rendition", "provenance", "lineage", "retention"]
    path: str = Field(..., min_length=1, description="Project-relative POSIX path")
    old_sha256: str | None = Field(..., description="Committed bytes before; None when absent")
    new_sha256: str | None = Field(..., description="Published bytes; None means removed")


class LandedConsumer(BaseModel):
    """One consumer of a landing: its prior corpus fingerprint and artifact manifest."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    consumer: str = Field(..., min_length=1)
    old_corpus_fingerprint: str | None = Field(
        ..., description="Corpus fingerprint of the replaced sidecar; None when absent"
    )
    artifacts: list[LandedArtifact] = Field(..., min_length=1)


class RenditionLandedEvent(_EventBase):
    """rendition_landed event -- one landing's completion record (ADR-0.35.0 Decision 6).

    Layer-2 witness that ``gz content land`` published and verified every routed
    consumer of a surface under ONE corpus attestation. The ``consumers`` manifest
    carries every target's old/new SHA-256 so status can classify each consumer
    after the landing journal is cleared. ``id`` is ``rendition-landed-<landing_id>``,
    which makes completion idempotent by exact-id lookup.
    """

    event: Literal["rendition_landed"]
    surface: str = Field(..., min_length=1)
    landing_id: str = Field(..., min_length=1)
    corpus_fingerprint: str = Field(..., min_length=1)
    corpus_entry_count: int = Field(..., ge=0)
    attestor: str = Field(..., min_length=1)
    attestation_text: str = Field(..., min_length=1)
    attestation_reused: bool
    consumers: list[LandedConsumer] = Field(..., min_length=1)
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")

    @override
    @model_serializer
    def _serialize(self) -> dict[str, Any]:
        """Flatten like every event, dumping the nested manifest to plain JSON values."""
        result: dict[str, Any] = {
            "schema": self.schema_,
            "event": self.event,
            "id": self.id,
            "ts": self.ts,
        }
        if self.parent not in {None, ""}:
            result["parent"] = self.parent
        for name in type(self).model_fields:
            if name in self._BASE_FIELDS:
                continue
            value = getattr(self, name)
            if name == "consumers":
                value = [consumer.model_dump() for consumer in value]
            if value is not None:
                result[name] = value
        return result


class RenditionAdvisorVerdictEvent(_EventBase):
    """rendition_advisor_verdict event — advisor-QC verdict record (ADR-0.0.37, OBPI-24).

    Layer-2 witness that ``gz content advise-rendition`` recorded an
    information-retained-per-byte verdict as an ARB receipt. Advisory, never
    gating: emitted on every successful record regardless of the score value.
    """

    event: Literal["rendition_advisor_verdict"]
    surface: str
    receipt_id: str
    score: float
    consumer: str | None = None
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")


class BriefReconciledEvent(_EventBase):
    """brief_reconciled event — OBPI brief reconciliation run (ADR-0.0.37, OBPI-06).

    Summary record emitted on every ``gz obpi brief-drift`` run. ``applied`` and
    ``attestor`` are populated only when ``--apply --attestor`` wrote amendments.
    """

    event: Literal["brief_reconciled"]
    brief_id: str
    has_drift: StrictBool
    allowlist_delta_count: int
    discovery_delta_count: int
    verification_delta_count: int
    req_count_delta: int
    citation_delta_count: int
    applied: StrictBool = False
    attestor: str | None = None
    task_id: str | None = Field(default=None, description="TASK attribution (ADR-0.0.64-01)")


class BriefReconcileDriftDetectedEvent(_EventBase):
    """brief_reconcile_drift_detected event — full per-dimension drift payload (OBPI-06)."""

    event: Literal["brief_reconcile_drift_detected"]
    brief_id: str
    allowlist_missing_in_brief: list[str]
    allowlist_missing_on_disk: list[str]
    discovery_unresolved_paths: list[str]
    verification_unresolved_verbs: list[str]
    declared_reqs: int
    acceptance_criteria_count: int
    req_count_delta: int
    citation_stale: list[str]


class BriefReconcileDriftOverriddenEvent(_EventBase):
    """brief_reconcile_drift_overridden event — escape-hatch override receipt (OBPI-0.0.37-08)."""

    event: Literal["brief_reconcile_drift_overridden"]
    brief_id: str
    override_ts: str
    attestor: str
    reason: str
    original_receipt_id: str | None = None
    original_drift_dimensions: list[str] = Field(default_factory=list)


class EnforcementClaimVerifiedEvent(_EventBase):
    """enforcement_claim_verified event — per-claim NC run receipt (OBPI-0.0.74-16).

    Emitted once per verified claim by ``run_meta_validator()`` on a clean run.
    READ-ONLY on a clean run — no ledger mutation on failures.
    """

    event: Literal["enforcement_claim_verified"]
    claim_id: str = Field(..., description="Enforcement claim identifier slug")
    outcome: Literal["PASS", "FACADE", "TEST_BUG"] = Field(
        ...,
        description="Runner outcome: PASS = caught; FACADE = not caught; TEST_BUG = exception",
    )
    source_fn: str = Field(..., description="Qualified name of the entrypoint")


class MxSessionOpenedEvent(_EventBase):
    """mx_session_opened event — opens the MX maintenance hangar window (ADR-0.0.74, OBPI-06).

    The event ``ts`` is the *enter* anchor that bounds log assembly; ``session_id``
    binds this open to its matching ``mx_session_closed`` and to the marker.
    """

    event: Literal["mx_session_opened"]
    session_id: str = Field(..., description="Binding key to the marker and the close event")
    reason: str = Field(..., description="Operator reason for entering MX mode")
    attestor: str = Field(..., description="Operator who opened the hangar")
    inspection_scope: list[str] = Field(
        default_factory=list, description="ADRs/OBPIs under inspection (the enter-time scope)"
    )
    mode: Literal["mx", "safe"] = Field(
        "mx", description="mx: the hangar; safe: safe mode (GHI #1244)"
    )
    contract: str = Field("", description="Safe-mode contract path; empty under mx")
    contract_sha256: str = Field("", description="SHA-256 of the contract at entry; safe mode")
    contract_suspended: str = Field(
        "", description="The contract's § What is suspended body at entry; safe mode"
    )
    contract_exit: str = Field("", description="The contract's § Exit body at entry; safe mode")
    rts: str = Field(
        "",
        description="The return to service package the opening serves (W32); empty on an "
        "opening booked before act 4, which `mx_session_bound` may bind once",
    )


class MxSessionClosedEvent(_EventBase):
    """mx_session_closed event — closes the MX hangar window (ADR-0.0.74, OBPI-06).

    The event ``ts`` is the *exit* anchor; together with the matching
    ``mx_session_opened`` ``ts`` it bounds the enter→exit window the MX log
    is assembled from.

    The close is return to service, the operator's act, so it carries their words
    verbatim (RP-12 rulings 32, 224 and 225); a close booked before RP-12 O5 task 4
    carries the attestor alone and still parses.
    """

    event: Literal["mx_session_closed"]
    session_id: str = Field(..., description="Binding key to the matching open event")
    attestor: str = Field(..., description="Operator who closed the hangar")
    operator_text: str | None = Field(
        None, min_length=1, description="The operator's words returning to service (ruling 224)"
    )
    rts: str = Field(
        "",
        description="The return to service package this close closes, its closing event "
        "(act 4 decision 5); empty on a close booked before act 4",
    )


class MxSessionBoundEvent(_EventBase):
    """mx_session_bound event — an open session bound to its return to service package.

    A session opened before `gz mx enter` required an RTS cites none; the operator binds
    it once (contract § Rulings of 2026-12-10, act 4 decision 4). Booked by
    `gz mx rts bind`, for an open session whose opening cites no RTS, never twice. The
    binding is the operator's act, so it carries their words (RP-12 rulings 32 and 225).
    """

    event: Literal["mx_session_bound"]
    session_id: str = Field(..., min_length=1, description="The open session bound")
    rts: str = Field(..., min_length=1, description="The return to service package it serves")
    attestor: str = Field(..., min_length=1, description="The operator whose word bound it")
    operator_text: str = Field(..., min_length=1, description="The operator's words, verbatim")


class MxSessionLeaseExpiredEvent(_EventBase):
    """mx_session_lease_expired event — an open hangar session outlived its lease (GHI #1257).

    A booked status, never an eviction: the session, its marker and its lock stay
    where they are (operator ruling 2026-10-18, "at worst, we book a status at
    least expiry and notify"). Booked once per session by the session orientation.
    """

    event: Literal["mx_session_lease_expired"]
    session_id: str = Field(..., description="The open session past its lease")
    opened_at: str = Field(..., description="ISO-8601 ts of the matching mx_session_opened")
    lease_minutes: int = Field(..., description="The lease the session outlived")
    age_minutes: float = Field(..., description="Session age when the expiry was booked")
    lease_started_at: str | None = Field(
        None,
        description="ISO-8601 start of the lease that ran out: the open or the last renewal "
        "(GHI #1261); absent on expiries booked before renewals existed",
    )


class MxSessionLeaseRenewedEvent(_EventBase):
    """mx_session_lease_renewed event — the operator renewed an open session's lease (GHI #1261).

    Lease-only (operator ruling 2026-10-20, "Make renewal lease-only, as the 10-18
    ruling already implies."): no guard runs, the marker stays, and advisory debt
    keeps aging from the contract's first open. ``renewed_at`` starts the new lease.
    """

    event: Literal["mx_session_lease_renewed"]
    session_id: str = Field(..., description="The open session whose lease was renewed")
    attestor: str = Field(..., description="Operator who renewed the lease")
    renewed_at: str = Field(..., description="ISO-8601 start of the renewed lease")
    lease_minutes: int = Field(..., description="Length of the renewed lease")


class MxMarkerRepairedEvent(_EventBase):
    """mx_marker_repaired event — the operator repaired the marker (GHI #1273).

    Operator ruling 2026-10-31, "b": the condition's announcement names one verb.
    ``rewritten`` restores the marker from its open session, which lowers protection
    again; ``removed`` clears a marker no session backs.
    """

    event: Literal["mx_marker_repaired"]
    session_id: str = Field(..., description="The open session rewritten; empty when removed")
    attestor: str = Field(..., description="Operator who repaired the marker")
    cause: str = Field(..., description="Why the condition read off: the marker cause repaired")
    action: Literal["rewritten", "removed"] = Field(..., description="What the repair did")


class MxContractAmendedEvent(_EventBase):
    """mx_contract_amended event — the open safe-mode session's contract changed.

    Operator ruling 2026-10-18, "Hash at entry + amend event": the contract may be
    edited while safe mode is open, and each committed edit is booked with its new
    hash, so the ledger says which suspensions and exit conditions were in force.
    """

    event: Literal["mx_contract_amended"]
    session_id: str = Field(..., description="The open safe-mode session")
    contract: str = Field(..., description="The contract path the session was entered under")
    contract_sha256: str = Field(..., description="SHA-256 of the contract as amended")
    previous_sha256: str = Field(..., description="The hash this amendment replaces")
    contract_suspended: str = Field(..., description="§ What is suspended body as amended")
    contract_exit: str = Field(..., description="§ Exit body as amended")
    commit: str | None = Field(None, description="The commit that carried the amendment")


class InsightRecordedEvent(_EventBase):
    """insight_recorded event — the ledger's pointer to one insights-store record.

    Operator ruling 2026-10-18 ("Pointer + 3 fields"): the insight stays in
    ``.gzkit/insights/agent-insights.jsonl``; the ledger, the system of record, notes
    that it was recorded and names it, so a ruling recorded as an insight has
    happened in the ledger (requirements model § 11, maxim 15).
    """

    event: Literal["insight_recorded"]
    insight_ts: str = Field(..., description="ts of the insights-store record this names")
    insight_sha256: str = Field(..., description="SHA-256 of the record's serialized line")
    source: Literal["operator", "agent"] = Field(..., description="Whose words the record carries")
    supersedes: str | None = Field(None, description="ts of an earlier record this supersedes")


# ---------------------------------------------------------------------------
# Work-domain L2 edge events (ADR-0.32.0, OBPI-06). The four net-new,
# append-only edge event types expressing work coupling: precedence
# (blocks / its inverse blocked_by), provenance (discovered_from), and
# verification (validates). Permanent once emitted — the ADR's one true
# one-way door (§ Consequences Negative #4). Emission is code-gated on a
# recorded WWHTBT edge-vocabulary attestation (gzkit.ontology.work, REQ-07).
# ---------------------------------------------------------------------------


class BlocksEvent(_EventBase):
    """blocks event — ``blocker`` blocks ``blocked`` (precedence edge)."""

    event: Literal["blocks"]
    blocker: str = Field(..., description="The id that must resolve first")
    blocked: str = Field(..., description="The id that cannot proceed until the blocker resolves")


class BlockedByEvent(_EventBase):
    """blocked_by event — ``blocked`` is blocked_by ``blocker`` (inverse precedence edge)."""

    event: Literal["blocked_by"]
    blocked: str = Field(..., description="The id that cannot proceed until the blocker resolves")
    blocker: str = Field(..., description="The id that must resolve first")


class DiscoveredFromEvent(_EventBase):
    """discovered_from event — ``discovered`` was discovered_from ``origin`` (provenance edge)."""

    event: Literal["discovered_from"]
    discovered: str = Field(..., description="The id that was surfaced")
    origin: str = Field(..., description="The id the discovery originated from")


class ValidatesEvent(_EventBase):
    """validates event — ``validator`` validates ``validated`` (verification edge)."""

    event: Literal["validates"]
    validator: str = Field(..., description="The id that provides the validation")
    validated: str = Field(..., description="The id that is validated")


class AdversarialValidationEvent(_EventBase):
    """adversarial_validation event — an adversary's verdict on an OBPI completion claim.

    Recorded before Gate 5 (GHI #676, upstream GHI #643).

    Step 4b of the OBPI pipeline is fail-closed: no OBPI reaches attestation without
    an independent adversary, prompted to REFUTE, re-deriving the completion claim.
    This event is that verdict's durable home. Without it the verdict lives only in an
    agent transcript or a vendor cache — outside the repo, the ledger, and the brief —
    so an agent that skipped 4b and one that was refuted and attested anyway leave
    indistinguishable records.

    ``degraded-human-only`` is the explicit, attested floor when neither a
    different-vendor adversary nor an independent subagent could run. Silence is never
    a substitute for it.
    """

    event: Literal["adversarial_validation"]
    obpi_id: str = Field(..., description="OBPI whose completion claim was attacked")
    verdict: Literal[
        "refuted",
        "not-refuted",
        "refuted-with-caveats",
        "degraded-human-only",
    ] = Field(..., description="The adversary's finding; a closed vocabulary")
    adversary: str = Field(
        ...,
        description="Independent adversary identity — vendor/model, or 'human' in degraded mode",
    )
    job_id: str | None = Field(
        default=None, description="Adversary run id, when the runtime supplies one"
    )
    refuted_claim: str | None = Field(
        default=None, description="The specific claim the adversary broke, verbatim"
    )
    resolution: str | None = Field(
        default=None, description="How a refutation was closed, and how that was re-verified"
    )
    adversary_tier: int | None = Field(
        default=None,
        description="Declared Step-4b tier: 1 cross-vendor, 2 independent same-vendor, 3 degraded",
    )
    adversary_receipt: str | None = Field(
        default=None,
        description=(
            "ARB step receipt run_id proving the tier from the argv that ran (GHI #765). "
            "Unlike job_id, the gate resolves this before admitting the completion"
        ),
    )
    acceptance_review_ids: list[str] | None = Field(
        default=None,
        description="Required review IDs resolving receipt/tier provenance in acceptance history",
    )


class RedReceiptEmittedEvent(_EventBase):
    """red_receipt_emitted event — a BEHAVIOR test observed failing against the base tree.

    The pipeline instructs Red-Green-Refactor but shipped no mechanical witness that a
    BEHAVIOR test ever failed before its implementation existed (GHI #642). A test
    authored after the production code, passing on its first run, was
    byte-indistinguishable from a genuine RED-first test: ``@covers`` parity proves
    coverage, never falsifiability.

    ``failure_class`` is the verdict, not decoration:

    * ``assertion`` — strong RED; the test failed on an assertion.
    * ``error``     — weak RED; it failed for the wrong reason (typically an
      ImportError on a not-yet-existing symbol). Never silently equated with
      ``assertion``.
    * ``none``      — the test PASSED with the production hunks withheld. It cannot
      fail, which is the ``AGENTS.md`` Rule-6 defect, and the gate rejects it.
    * ``not-applicable`` — nothing was withheld, so the experiment never ran. Not a
      verdict on the test; recorded so a void run is distinguishable from a hollow
      one rather than sharing ``none``'s name (GHI #839).

    ``base_provenance`` says WHICH tree produced the class, and it changes what
    ``error`` means (GHI #849). On ``working-tree`` the withheld hunk is the only
    difference, so an import failure can only be the missing implementation — a weak
    RED. On ``reconstructed`` (the parent of the commit that introduced the covering
    test) the tree can be months older than the test, so the same class is as likely
    to be unrelated drift and witnesses nothing. Defaults to ``working-tree`` so the
    events predating the field still satisfy a REQ; reading the absence as unknown
    would retroactively void the whole prior corpus. The default is a compatibility
    reading, not evidence of a HEAD run: `gz arb red` accepted an explicit ``--base``
    before GHI #849, so a defaulted ``error`` cannot displace a ``none`` (GHI #1159).
    """

    event: Literal["red_receipt_emitted"]
    req_id: str = Field(..., min_length=1, description="BEHAVIOR REQ under witness")
    receipt_id: str = Field(..., min_length=1, description="ARB red receipt run_id")
    failure_class: Literal["assertion", "error", "none", "not-applicable"] = Field(
        ..., description="How the test failed against the base tree; a closed vocabulary"
    )
    base_commit: str = Field(..., min_length=7, description="Commit the test ran against")
    base_provenance: Literal["working-tree", "reconstructed"] = Field(
        default="working-tree", description="Which tree the base commit is; a closed vocabulary"
    )
    obpi_id: str | None = Field(default=None, description="Owning OBPI, when run in a pipeline")
    test_names: list[str] = Field(
        default_factory=list, description="unittest-addressable names executed"
    )


class RedCommitReceiptEmittedEvent(_EventBase):
    """red_commit_receipt_emitted event — a commit-mode falsifiability run (GHI #1152).

    ``gz arb red --commit`` reverts each production hunk a commit added and sweeps it
    against the commit's own tests (GHI #927). ``ghi-close`` cites that verdict when
    it closes a direct fix, so the run is booked here with the receipt that holds its
    per-hunk outcomes. Kept apart from ``red_receipt_emitted``, which is keyed on a
    BEHAVIOR REQ and read by ``gz validate --red-parity``; a commit has no REQ.
    """

    event: Literal["red_commit_receipt_emitted"]
    commit: str = Field(..., min_length=7, description="The witnessed commit")
    receipt_id: str = Field(..., min_length=1, description="ARB red commit receipt run_id")
    verdict: Literal["driven", "undriven", "no-tests", "no-production-hunks", "inconclusive"] = (
        Field(..., description="Aggregate verdict; a closed vocabulary")
    )
    exit_status: int = Field(..., description="Exit status the command returned")


class AirlockInEvent(_EventBase):
    """airlock_in event — a transit entered the airlock (declare -> ping -> reconcile -> gate).

    The three ``override_*`` fields are written ONLY when a logged captain
    override crosses a NO-GO: ``_override_extra`` (``gzkit.airlock.enter``)
    returns them and ``_book_transit`` merges them into the payload. They were
    undeclared on both contracts until GHI #877's second pass, and the static
    producer audit could not see them — the payload is built in a HELPER and
    merged with ``payload.update(extra)``, so no literal key appears at the
    ``LedgerEvent(...)`` call site the scan reads. Zero findings over a shape the
    scanner cannot reach is not evidence of absence, which is why the audit now
    follows helper returns and why this class is proven by running the real
    override path rather than by a hand-written row.
    """

    event: Literal["airlock_in"]
    decision: str | None = None
    unaccounted: list[str] | None = None
    override_seam: str | None = None
    override_attestor: str | None = None
    override_revoked: StrictBool | None = None


class AirlockOutEvent(_EventBase):
    """airlock_out event — a transit exited the airlock (drift-diff -> decision -> L2).

    ``aborted`` and ``error`` are written ONLY by ``_book_aborted_exit``
    (``gzkit.airlock.exit``), the failure-atomic path that books a terminal
    ``airlock_out`` when the exit's fallible work raised before the drift-diff
    could run (GHI #679). They were undeclared here and in ``ledger.json`` until
    GHI #877 was reopened: that path has never fired in this repository, so zero
    such rows are committed and a fence reading committed history could not see
    them. Declared on both contracts rather than tolerated, because the typed
    union is ``extra="forbid"`` — the first real aborted exit would have written
    a row that replay then refused to parse.
    """

    event: Literal["airlock_out"]
    verdict: str | None = None
    drift: list[str] | None = None
    routing: list[str] | None = None
    bodies: int | None = None
    observed_files: int | None = None
    observed_commits: int | None = None
    changed_files: list[str] | None = None
    aborted: StrictBool | None = None
    error: str | None = None


class SurfaceWeightRecalibratedEvent(_EventBase):
    """surface_weight_recalibrated event — the per-turn surface bands and/or floor moved.

    ADR-0.0.33 § Anti-Patterns item 3 makes this event mandatory: *"Adjusting the
    surface-weight green/yellow/red thresholds without an attested recalibration
    event reproduces the doctrine-drift failure the ADR exists to prevent. Band
    changes are ledger events, not config tweaks."*

    It had no producer for the project's entire life (GHI #791).
    ``OBPI-0.0.33-02`` REQ 4 named ``gz adr emit-receipt`` as the emitter, whose
    ``--event`` is a closed enum of ``{completed, validated, closed}``; no other
    verb could emit it and hand-writing the ledger is forbidden. The ledger
    therefore carried zero of these while the bands moved once anyway, as exactly
    the config tweak the anti-pattern names. ``gz validate --surface-weight
    --recalibrate`` is now the producer.

    The band ceilings ride on the event rather than being left implicit in the
    source constants, so "which thresholds were in force at time T" is answerable
    from Layer 2 instead of from a commit diff — the doctrine being witnessed is
    about the thresholds themselves. ``previous_floor_lines`` keeps the superseded
    floor legible after ``surface_weight_floor.json`` overwrites it, which is the
    only durable record of how much the corpus accreted between calibrations.
    """

    event: Literal["surface_weight_recalibrated"]
    attestor: str = Field(..., min_length=1, description="Who attests the recalibration")
    reason: str = Field(..., min_length=1, description="Operational evidence for the change")
    floor_lines: int = Field(..., description="Newly snapshotted corpus line count")
    previous_floor_lines: int = Field(..., description="The floor this recalibration superseded")
    green_ceiling: int = Field(..., description="Green band ceiling in force at recalibration")
    yellow_ceiling: int = Field(..., description="Yellow band ceiling in force at recalibration")


class SessionExitBookmarkSkippedEvent(_EventBase):
    """session_exit_bookmark_skipped event — the exit beat chose not to book.

    Operator ruling 2026-08-05: the floor bookmark is a safety valve, so when an
    authored handoff already covers the session and provably nothing has happened
    since, there is nothing to relieve — *"if we have a proper fresh handoff and a
    clean tree, skip the bookmark."* Emitting one at every exit is what made the
    artifact carry no information; a bookmark's PRESENCE should mean something was
    unfinished.

    Recorded rather than silent on purpose. GHI #756's whole class was *"a
    governed verb whose trigger was never specified — the surface passes every
    test that asks 'does it work?' and fails the only question that matters,
    'does it fire?'"*. A skip that leaves no trace is indistinguishable from a
    crashed hook, which would reintroduce that ambiguity one layer down. This
    event is the difference between "chose not to" and "could not".

    ``handoff_path`` names the authored handoff the beat deferred to, so the skip
    can be audited against the document that justified it.
    """

    event: Literal["session_exit_bookmark_skipped"]
    session_id: str = Field(..., min_length=1, description="Harness session that exited")
    exit_reason: str = Field(..., min_length=1, description="Harness-reported exit reason")
    handoff_path: str = Field(
        ..., min_length=1, description="Authored handoff that made the bookmark redundant"
    )


class HandoffResumeAuthorizedEvent(_EventBase):
    """handoff_resume_authorized event — the operator ruled on a resumed handoff.

    HISTORICAL — superseded by :class:`HandoffResumeDecidedEvent` (GHI #757); it
    stays parseable because the ledger is append-only. It was the Layer-2 record
    that discharged the Operator Authorization Gate (`gz-session-handoff`
    SKILL.md § RESUME), retired 2026-08-15: a resuming agent presented the
    handoff's advised steps and could not mutate anything until the operator
    ruled and that ruling was booked here (GHI #574).

    ``operator_text`` is the operator's VERBATIM words, passed through unchanged
    per AGENTS.md § Attestation. Session-scoped: authorization was per
    ``session_id``, so it could not leak across sessions and a mechanically
    written completion exchange record (GHI #619) could not re-arm the gate mid-session.
    """

    event: Literal["handoff_resume_authorized"]
    session_id: str = Field(..., min_length=1, description="Harness session the ruling binds to")
    handoff_path: str = Field(..., min_length=1, description="Resumed handoff the ruling covers")
    operator_text: str = Field(
        ..., min_length=1, description="Operator's verbatim authorization words"
    )


class HandoffResumeDecidedEvent(_EventBase):
    """handoff_resume_decided event — the operator's transit decision on a resumed handoff.

    Successor to :class:`HandoffResumeAuthorizedEvent` (GHI #757). That event was
    a consent BOOLEAN — booking it *was* authorization — so an operator who
    reviewed a handoff and ruled *not yet* left no record at all; the register
    could only ever say yes.

    This is an **acknowledge-and-decide transit, not an attestation**. ADR-0.0.33
    § Alternatives rejects the conflation by name: completion-attestation is
    reserved for claims about completed planned work, and spending that register
    on an every-transit gate cheapens it. The predecessor's docstring claimed
    "the same relay model as Gate 5" — that conflation, written down.

    ``decision`` borrows the airlock's ``Decision`` grammar while the records
    stay the handoff layer's own; no decision gates anything. ``set_aside``
    names advised steps the ruling declines — the clearance-amendment record.
    ``operator_text`` remains VERBATIM by operator ruling (2026-08-05): the word
    is still recorded, only the drawer it is filed in changed.
    """

    event: Literal["handoff_resume_decided"]
    session_id: str = Field(..., min_length=1, description="Harness session the ruling binds to")
    handoff_path: str = Field(..., min_length=1, description="Resumed handoff the ruling covers")
    operator_text: str = Field(..., min_length=1, description="Operator's verbatim ruling words")
    decision: Literal["proceed", "pause", "hold", "revert"] = Field(
        ..., description="Transit decision recorded for the resumed handoff"
    )
    set_aside: list[str] = Field(
        default_factory=list, description="Advised steps this ruling declines"
    )


class HandoffResumeBlockedEvent(_EventBase):
    """handoff_resume_blocked event — the retired gate refused a tool call.

    **HISTORICAL. Nothing emits this event any more** — the resume gate's last
    enforcement arm was retired 2026-08-15 (operator ruling: a handoff is an
    advisor, not a gate-keeping nanny) and its writer went with it. The model is
    RETAINED because the ledger is append-only and carries one such record
    (2026-08-15T00:08, a `Write`); a reader that could not parse it would fail
    validation on committed history.

    That single record is the whole measured lifetime of the arm. Refusal
    recording landed 2026-08-14 to make the false-refusal rate measurable, after
    the gate had accumulated thirteen admission-breadth corrections in
    twenty-nine days — each discovered by an operator hitting it rather than by
    anyone counting. The measurement it enabled ran for one day and read
    9 lifts to 1 block, which is the evidence the retirement rests on. The event
    outlived the mechanism it was built to measure, and answered the question it
    was built to answer.

    ``tool_name`` is the whole payload beyond identity. The event briefly carried
    command-shape fields for the Bash arm; that arm was removed 2026-08-14 and the
    fields went with it rather than remaining as columns that could only ever be
    empty. No on-disk event ever carried them.
    """

    event: Literal["handoff_resume_blocked"]
    session_id: str = Field(..., min_length=1, description="Harness session that was refused")
    handoff_path: str = Field(..., min_length=1, description="Armed handoff the gate cited")
    tool_name: str = Field(..., min_length=1, description="Tool whose call was refused")


class GuardCanaryReviewedEvent(_EventBase):
    """guard_canary_reviewed event — the operator accepted one canary's mutant (GHI #1161).

    ``id`` is the claim the canary is bound to. ``binding_sha256`` is the binding the
    operator reviewed, so a rebind (guard, claim or designated test changed) leaves the
    canary unreviewed until it is reviewed again. ``operator_text`` is verbatim.
    ``ruling_source`` names where the words were first recorded when the event is booked
    after the fact. Before this event the review was a ``reviewed_by`` field any writer
    could set, which could not tell an operator's review from an agent's.
    """

    event: Literal["guard_canary_reviewed"]
    binding_sha256: str = Field(
        ..., min_length=64, max_length=64, description="Canary binding the operator reviewed"
    )
    attestor: str = Field(..., min_length=1, description="Operator identity that reviewed")
    operator_text: str = Field(..., min_length=1, description="Operator's verbatim review words")
    ruling_source: str | None = Field(
        default=None, description="Where the words were first recorded, when booked later"
    )


class SectionOwnershipGenesisEvent(_EventBase):
    """section_ownership_genesis event — the day-one unowned-byte ratchet floor.

    Layer-2 witness for a surface's FIRST declared floor (OBPI-0.35.0-04). It
    exists because a genesis declaration used to be witnessed only by
    self-coherence — its stored floor merely agreeing with the summed span of
    its own `unowned` sections — and that is precisely what an attacker
    recomputes after hand-editing the declaration. A Step-4b adversary raised a
    floor 8637 -> 10182 with no ledger file in existence and the loader accepted
    it. `load_declaration` now refuses a null `floor_event_id` outright, so
    genesis is a witnessed STATE rather than a coherent SHAPE, which is what
    AGENTS.md demands of any gate ("name the STATE it must observe").
    """

    event: Literal["section_ownership_genesis"]
    surface: str
    sections_digest: str | None = Field(
        default=None,
        description=(
            "Fingerprint of the section-ownership map this event witnesses. Optional on "
            "the MODEL because the ledger is append-only and carries rows minted before "
            "the field existed; `load_declaration` refuses to trust a witness lacking it, "
            "so the enforcement point is the loader, never the schema (GHI: Step-4b "
            "round-3 finding 2)."
        ),
    )
    new_unowned_byte_floor: int


class UnownedRatchetUpdatedEvent(_EventBase):
    """unowned_ratchet_updated event — the ordinary, decrease-only floor move.

    Emitted when a recorded total is less than or equal to the stored floor
    (REQ-0.35.0-04-03). An increase is unreachable here by construction; raising
    the floor is the attested `gz content unown` path alone, which emits
    `section_ownership_unowned` instead.

    Two producers, one direction (GHI #974). `record_unowned_total` records a
    map-INVARIANT lowering and carries only the floor pair and the map digest.
    `gz content own` records a map-CHANGING lowering -- one section becoming
    `corpus-owned` -- and additionally carries the section, the predecessor
    link, the attestor, the reason and the coverage evidence the owning rested
    on. The loader distinguishes the two by the map digest against the
    predecessor's and holds a map-changing row to its attestation
    (`ownership._refuse_unattested_map_change`); the presence of `section` is
    the row's own statement of which kind it is.
    """

    event: Literal["unowned_ratchet_updated"]
    surface: str
    sections_digest: str | None = Field(
        default=None,
        description=(
            "Fingerprint of the section-ownership map this event witnesses. Optional on "
            "the MODEL because the ledger is append-only and carries rows minted before "
            "the field existed; `load_declaration` refuses to trust a witness lacking it, "
            "so the enforcement point is the loader, never the schema (GHI: Step-4b "
            "round-3 finding 2)."
        ),
    )
    prior_unowned_byte_floor: int
    new_unowned_byte_floor: int
    section: str | None = Field(
        default=None,
        description="The section that became corpus-owned; absent on a map-invariant move.",
    )
    predecessor_event_id: str | None = Field(
        default=None,
        description=(
            "The ownership event this owning chains from -- the declaration's prior floor_event_id."
        ),
    )
    attestor: str | None = Field(
        default=None,
        description="Who attested the ownership change; absent on a map-invariant move.",
    )
    reason: str | None = Field(
        default=None,
        description="Why the corpus now owns the section; absent on a map-invariant move.",
    )
    covering_entry_ids: list[str] | None = Field(
        default=None,
        description="Live corpus entries that carried at least one content line of the section.",
    )
    covered_lines: int | None = Field(
        default=None, description="Content lines of the section carried by the corpus."
    )
    body_lines: int | None = Field(
        default=None, description="Content lines of the section (blank and H3+ lines excluded)."
    )


class SectionOwnershipUnownedEvent(_EventBase):
    """section_ownership_unowned event — the ATTESTED raise-path.

    The only path by which the ratchet floor may rise (REQ-0.35.0-04-05). It
    carries `attestor` and `reason` because un-owning a section is a change to
    canon and takes the same ceremony as any other, and because those two fields
    are what a later reader has to reconstruct why coverage shrank.
    """

    event: Literal["section_ownership_unowned"]
    surface: str
    sections_digest: str | None = Field(
        default=None,
        description=(
            "Fingerprint of the section-ownership map this event witnesses. Optional on "
            "the MODEL because the ledger is append-only and carries rows minted before "
            "the field existed; `load_declaration` refuses to trust a witness lacking it, "
            "so the enforcement point is the loader, never the schema (GHI: Step-4b "
            "round-3 finding 2)."
        ),
    )
    section: str
    prior_unowned_byte_floor: int
    new_unowned_byte_floor: int
    attestor: str
    reason: str


class SectionOwnershipReanchoredEvent(_EventBase):
    """section_ownership_reanchored event — the CHAINED re-anchor of a floor.

    Exists because `section_ownership_genesis` is restricted to a surface's
    FIRST ownership event (Step-4b round-4 CRITICAL finding: the loader accepted
    a LATE genesis row as a fresh baseline, so minting one reset the ratchet
    floor to whatever the attacker chose). Once genesis is first-only, a
    LEGITIMATE floor migration — the `sections_digest` field arriving mid-flight
    is the motivating case — has nowhere to land. This type is that landing
    place, and it is deliberately not a second day-one.

    The three fields genesis does NOT carry are the whole point.
    ``prior_unowned_byte_floor`` states what the re-anchor moves FROM,
    ``predecessor_event_id`` names the ownership event it re-anchors, and
    ``reason`` records why the migration was legitimate. Together they make the
    event a LINK in the chain a reader can walk back to the one true genesis,
    rather than a new root that severs it.
    """

    event: Literal["section_ownership_reanchored"]
    surface: str
    sections_digest: str | None = Field(
        default=None,
        description=(
            "Fingerprint of the section-ownership map this event witnesses. Optional on "
            "the MODEL because the ledger is append-only and carries rows minted before "
            "the field existed; `load_declaration` refuses to trust a witness lacking it, "
            "so the enforcement point is the loader, never the schema (GHI: Step-4b "
            "round-3 finding 2)."
        ),
    )
    prior_unowned_byte_floor: int
    new_unowned_byte_floor: int
    predecessor_event_id: str
    reason: str


class ReportPublishedEvent(_EventBase):
    """An immutable assessment was saved; its interpretation is not attested."""

    event: Literal["report_published"]
    series: Literal["big-picture"]
    path: str = Field(min_length=1)
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    period: str
    evidence_cutoff: str
    predecessor: str | None


#: The outcome lifecycle, in order: requirements model § 13.6 correction 4, which removed
#: `planned`, `in_progress`, `implemented` and `reviewed` (operator, 2026-12-16: "approve").
LifecycleState = Literal["queued", "designing", "specified", "verified", "validated", "released"]
#: Decision 4's side states.
SideState = Literal["blocked", "deferred"]
#: The terminal state a withdrawal reaches, allowed only before `released` (§ 13.6 correction 4).
TerminalState = Literal["withdrawn"]
OutcomeState = Literal[LifecycleState, SideState, TerminalState]
#: Decision 4's three proof verdicts; missing evidence is UNKNOWN, never a pass.
ReqVerdict = Literal["SATISFIED", "UNSATISFIED", "UNKNOWN"]


class OutcomeTransitionedEvent(_EventBase):
    """outcome_transitioned event — a catalog outcome moved in its lifecycle (drydock RO-3).

    Written only by ``gzkit.catalog_ledger``, whose writers derive ``from_state`` from the
    ledger and refuse a move the ruled grammar does not allow. A reopening is a move into
    `designing` that names in ``reopened`` the requirements it unlocks (REQ-0026); a
    withdrawal is the move into `withdrawn` (REQ-0027).
    ``id`` is the outcome's `OUT-` id, never its code (contract § Rulings of 2026-12-17).
    """

    event: Literal["outcome_transitioned"]
    outcome: str = Field(
        ...,
        pattern=rf"^{OUTCOME_RECORD_ID_PATTERN}$",
        description="The catalog outcome's `OUT-` id",
    )
    from_state: OutcomeState | None = Field(
        None, description="The state the ledger held before the move; absent on the intake only"
    )
    to_state: OutcomeState = Field(..., description="The state the outcome moved to")
    evidence: str = Field(..., min_length=1, description="The ledger event that justifies the move")
    attestor: str | None = Field(None, description="The human whose act it is")
    reopened: tuple[str, ...] | None = Field(
        None, description="A reopening only: the ids of the requirements it unlocks"
    )
    reason: str | None = Field(None, description="Why a reopening's requirements change")
    operator_text: str | None = Field(None, description="The operator's words, verbatim")
    record: dict[str, Any] | None = Field(
        None, description="The intake only: the outcome record as admitted"
    )
    reqs: tuple[str, ...] | None = Field(
        None, description="The intake only: the REQ ids admitted with it, the authorized set"
    )

    @model_validator(mode="after")
    def _intake_carries_what_was_admitted(self) -> Self:
        """Hold the admitted record and REQ set to the intake, and only to it.

        Null to `queued` on the first admission only (operator, 2026-12-20). The record and the
        REQ set are booked before either store is written, so a recovery restores exactly the
        authorized admission or stops (operator, 2026-12-20).

        Returns:
            The event, unchanged.

        Raises:
            ValueError: An intake without them, or another move with them.

        """
        intake = self.from_state is None
        carried = self.record is not None and self.reqs is not None
        if intake and (self.to_state != "queued" or not carried):
            msg = "An intake moves null to queued and carries the admitted record and REQ set."
            raise ValueError(msg)
        if not intake and (self.record is not None or self.reqs is not None):
            msg = "Only the intake carries an admitted record or REQ set."
            raise ValueError(msg)
        if intake and self.record is not None and self.record.get("id") != self.outcome:
            msg = "The intake's record is the outcome it names."
            raise ValueError(msg)
        if self.reqs is not None and not all(
            re.fullmatch(REQ_RECORD_ID_PATTERN, r) for r in self.reqs
        ):
            msg = "The intake's REQ set names each REQ by its `REQ-nnnn-<slug>` id."
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _reopening_says_what_why_and_by_whom(self) -> Self:
        """Hold a reopening to all four of its facts (REQ-0026).

        Returns:
            The event, unchanged.

        Raises:
            ValueError: A reopening that moves elsewhere than `designing`, names no requirement
                by its id, or lacks why, the operator's words or the attestor.

        """
        if self.reopened is None:
            return self
        if self.to_state != "designing" or self.from_state in {None, "withdrawn"}:
            msg = "A reopening moves an admitted outcome, never a withdrawn one, into designing."
            raise ValueError(msg)
        if not self.reopened or not all(
            re.fullmatch(REQ_RECORD_ID_PATTERN, r) for r in self.reopened
        ):
            msg = "A reopening names each requirement it unlocks by its `REQ-nnnn-<slug>` id."
            raise ValueError(msg)
        if not all((v or "").strip() for v in (self.reason, self.operator_text, self.attestor)):
            msg = "A reopening records why, the operator's words and who attests them."
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _withdrawal_holds_the_words_and_the_attestor(self) -> Self:
        """Hold a withdrawal to the operator's words and attestor, never after a release (REQ-0027).

        Returns:
            The event, unchanged.

        Raises:
            ValueError: A withdrawal that lacks either, or of a released or withdrawn outcome.

        """
        if self.to_state != "withdrawn":
            return self
        if self.from_state in {"released", "withdrawn"}:
            msg = "A withdrawal moves an outcome never released and not yet withdrawn."
            raise ValueError(msg)
        if not all((v or "").strip() for v in (self.operator_text, self.attestor)):
            msg = "A withdrawal records the operator's words and who attests them."
            raise ValueError(msg)
        return self


class CatalogReqAdmittedEvent(_EventBase):
    """catalog_req_admitted event — a catalog REQ entered the catalog (RP-11, Path 1).

    The event for adding a REQ (operator, 2026-12-20: "I approve catalog_req_admitted as the
    event for adding a REQ"), booked with its outcome's intake or by itself, before the store
    is written. It carries the REQ as admitted, so a recovery writes exactly that record.
    ``id`` is the REQ's id.
    """

    event: Literal["catalog_req_admitted"]
    req: str = Field(..., pattern=rf"^{REQ_RECORD_ID_PATTERN}$", description="The REQ's id")
    outcome: str = Field(
        ..., pattern=rf"^{OUTCOME_RECORD_ID_PATTERN}$", description="Its outcome's `OUT-` id"
    )
    record: dict[str, Any] = Field(..., description="The catalog REQ record as admitted")

    @model_validator(mode="after")
    def _record_is_the_req_admitted(self) -> Self:
        """Hold the record to the REQ the event names, a member of the outcome it names.

        Returns:
            The event, unchanged.

        Raises:
            ValueError: The record is another REQ, or a member of another outcome.

        """
        if self.record.get("id") != self.req or self.record.get("member_of") != self.outcome:
            msg = "The admitted record is the REQ the event names, a member of its outcome."
            raise ValueError(msg)
        return self


class CatalogEditedEvent(_EventBase):
    """catalog_edited event — one field of an admitted record changed (REQ-0024).

    The one event for every catalog edit (RP-5 ruling 3 of 2026-10-31): the record, the
    field, the content before and after, who made the edit and who approved it, booked before
    the store changes. A requirement's counter rises by one with an edit to its statement or
    criteria, read from the field, never carried. ``id`` is the record's id.
    """

    event: Literal["catalog_edited"]
    subject: str = Field(
        ...,
        pattern=rf"^(?:{OUTCOME_RECORD_ID_PATTERN}|{REQ_RECORD_ID_PATTERN})$",
        description="The outcome or requirement edited",
    )
    field: str = Field(..., min_length=1, description="The field edited")
    before: Any = Field(None, description="The content before; null when it held none")
    after: Any = Field(None, description="The content after; null when it was cleared")
    editor: str = Field(..., min_length=1, description="Who made the edit")
    approver: str = Field(..., min_length=1, description="Who approved it")


class RepairReqStartedEvent(_EventBase):
    """repair_req_started event — a repair requirement's first form is on record (REQ-0024).

    Booked by `gz wp req new` before the store is written, or by `gz wp req record-start`
    for a requirement written before starts were booked, which names the commit it was read
    from. ``unverified`` marks one whose start the history cannot substantiate. ``id`` is the
    REQ's id.
    """

    event: Literal["repair_req_started"]
    req: str = Field(..., pattern=rf"^{REQ_RECORD_ID_PATTERN}$", description="The REQ's id")
    record: dict[str, Any] = Field(..., description="The repair REQ record as it started")
    commit: str | None = Field(
        None,
        pattern=r"^[0-9a-f]{40,64}$",
        description="The commit the start was read from; absent when written with the REQ",
    )
    unverified: bool = Field(
        default=False, description="True until the operator accepts a start nothing proves"
    )

    @model_validator(mode="after")
    def _record_is_the_req_started(self) -> Self:
        """Hold the record to the REQ named, and the mark to a start read from a commit.

        Returns:
            The event, unchanged.

        Raises:
            ValueError: The record is another REQ, or a mark names no commit.

        """
        if self.record.get("id") != self.req or self.record.get("specialization") != "repair":
            msg = "The record started is the repair REQ the event names."
            raise ValueError(msg)
        if self.unverified and self.commit is None:
            msg = "An unverified start names the commit it was read from."
            raise ValueError(msg)
        return self


class RepairReqStartAcceptedEvent(_EventBase):
    """repair_req_start_accepted event — the operator accepted an unverified start (REQ-0024).

    It clears the mark and changes no content. ``id`` is the REQ's id.
    """

    event: Literal["repair_req_start_accepted"]
    req: str = Field(..., pattern=rf"^{REQ_RECORD_ID_PATTERN}$", description="The REQ's id")
    attestor: str = Field(..., min_length=1, description="The human who accepted it")
    operator_text: str = Field(..., min_length=1, description="The operator's words, verbatim")


class OutcomeSpecificationApprovedEvent(_EventBase):
    """outcome_specification_approved event — the operator approved an outcome's specification.

    Requirements model § 13.6 correction 2; the shape ruled in the contract's § Rulings of
    2026-12-17 (operator: "A"): the specification's path, the approved document's commit, the
    exact REQ set as `REQ-id@revision`, the attestor and the operator's words. A renewal is
    another such event, the newest in force; the move into `specified` is an
    `outcome_transitioned` citing it. ``id`` is the outcome's `OUT-` id.
    """

    event: Literal["outcome_specification_approved"]
    outcome: str = Field(
        ..., pattern=rf"^{OUTCOME_RECORD_ID_PATTERN}$", description="The outcome's `OUT-` id"
    )
    specification: str = Field(
        ...,
        pattern=r"^docs/design/outcomes/[A-Za-z0-9][A-Za-z0-9_-]*\.md$",
        description="The approved specification's path",
    )
    commit: str = Field(
        ..., pattern=r"^[0-9a-f]{7,64}$", description="The commit the approved document is at"
    )
    reqs: tuple[str, ...] = Field(
        ...,
        min_length=1,
        description="The approved REQ set, each `REQ-id@revision`; at least one (2026-12-20)",
    )
    attestor: str = Field(..., min_length=1, description="The human who approved it")
    operator_text: str = Field(..., min_length=1, description="The operator's words, verbatim")

    @model_validator(mode="after")
    def _reqs_name_their_revision(self) -> Self:
        """Hold each approved REQ to its `REQ-id@revision` form.

        Returns:
            The event, unchanged.

        Raises:
            ValueError: A REQ named without its revision.

        """
        if not all(re.fullmatch(rf"{REQ_RECORD_ID_PATTERN}@[1-9][0-9]*", r) for r in self.reqs):
            msg = "Each approved REQ is named as `REQ-nnnn-<slug>@<revision>`."
            raise ValueError(msg)
        return self


class AdrEditionApprovedEvent(_EventBase):
    """adr_edition_approved event — the operator made one edition of a classic ADR Current.

    The classic ADR rulings of 2026-11-08 (CO-6; the settled design, *Approval*): separate,
    explicit human approval of an identified edition, never approval of work, a completion or
    a release. The edition's path, the commit it stands at and the SHA-256 of its body (the
    text after its frontmatter) identify what was approved, so a later change to the decision
    shows; the verb writes the edition's approval fields only after this event is booked
    (operator, 2026-12-22). ``id`` is the decision's ``ADR-nnnn-<slug>``.
    """

    event: Literal["adr_edition_approved"]
    edition: str = Field(
        ..., pattern=rf"^{ADR_EDITION_PATTERN}$", description="The approved edition, ADR-nnnn-nnn"
    )
    path: str = Field(
        ..., pattern=ADR_EDITION_PATH_PATTERN, description="The approved edition's file"
    )
    commit: str = Field(
        ..., pattern=r"^[0-9a-f]{7,64}$", description="The commit the edition's file is at"
    )
    body_sha256: str = Field(
        ..., pattern=r"^[0-9a-f]{64}$", description="SHA-256 of the edition's body as approved"
    )
    attestor: str = Field(..., min_length=1, description="The human who approved it")
    operator_text: str = Field(..., min_length=1, description="The operator's words, verbatim")

    @model_validator(mode="after")
    def _edition_of_the_decision(self) -> Self:
        """Hold the edition to the decision the event names.

        Returns:
            The event, unchanged.

        Raises:
            ValueError: The id is no decision id, or the edition belongs to another decision.

        """
        if not re.fullmatch(ADR_DECISION_ID_PATTERN, self.id):
            msg = "An approval names its decision by its ADR-nnnn-<slug> id."
            raise ValueError(msg)
        if not self.id.startswith(f"{self.edition.rsplit('-', 1)[0]}-"):
            msg = "The approved edition is an edition of the decision the event names."
            raise ValueError(msg)
        return self


class AdrRetiredEvent(_EventBase):
    """adr_retired event — the operator retired a classic ADR (the settled design, *State*).

    Retirement records its date (the event's ``ts``), its reason and its replacement, if any.
    ``id`` is the decision's ``ADR-nnnn-<slug>``.
    """

    event: Literal["adr_retired"]
    reason: str = Field(..., min_length=1, description="Why the decision no longer applies")
    replaced_by: str | None = Field(
        None,
        pattern=rf"^{ADR_DECISION_ID_PATTERN}$",
        description="The decision that replaces it, if any",
    )
    attestor: str = Field(..., min_length=1, description="The human who retired it")
    operator_text: str = Field(..., min_length=1, description="The operator's words, verbatim")

    @model_validator(mode="after")
    def _names_a_decision(self) -> Self:
        """Hold the retired id to a decision id, never its own replacement.

        Returns:
            The event, unchanged.

        Raises:
            ValueError: The id is no decision id, or names itself as its replacement.

        """
        if not re.fullmatch(ADR_DECISION_ID_PATTERN, self.id):
            msg = "A retirement names its decision by its ADR-nnnn-<slug> id."
            raise ValueError(msg)
        if self.replaced_by == self.id:
            msg = "A decision is never its own replacement."
            raise ValueError(msg)
        return self


class ReqProofRecordedEvent(_EventBase):
    """req_proof_recorded event — proof for one REQ at one revision (drydock RO-3).

    Either specialization, catalog or repair: proof runs one path (RP-12 ruling 45).

    Written only by ``gzkit.catalog_ledger.record_req_proof``, which refuses a verdict
    outside the three and a revision the catalog does not hold. ``id`` is the REQ id.
    """

    event: Literal["req_proof_recorded"]
    req: str = Field(..., min_length=1, description="The REQ's id, catalog or repair")
    revision: int = Field(..., ge=1, description="The REQ revision the proof is bound to")
    commit: str = Field(..., min_length=1, description="The commit the proof was taken at")
    verdict: ReqVerdict = Field(..., description="SATISFIED, UNSATISFIED or UNKNOWN")
    evidence: str = Field(..., min_length=1, description="The receipt or test id")
    target: str | None = Field(None, description="The applies_to member, for an NFR")


#: RO-5's work-package lifecycle, in order (ruling 5 as amended 2026-10-28).
WorkPackageState = Literal["initiated", "frozen", "commenced", "accepted", "closed"]
#: The change ladder's rungs, with alteration and departure from specification (amendments 3, 4).
WorkPackageRung = Literal[
    "pen_and_ink", "change_order", "attachment", "supplement", "alteration", "departure"
]
#: The Gate 5 decisions a close records (requirements model § 11).
WorkPackageDecision = Literal["proceed", "redirect", "pause", "terminate"]
#: The exits from the fix-cycle bound (RO-14 ruling 12).
WorkPackageExit = Literal["reopen", "departure", "hold", "terminate"]


class BaselinedReq(BaseModel):
    """One REQ frozen into a work package's baseline, at the revision the catalog held."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    req: str = Field(..., min_length=1, description="The REQ's id, catalog or repair")
    revision: int = Field(..., ge=1, description="The revision frozen")


class WorkPackageTransitionedEvent(_EventBase):
    """work_package_transitioned event — a work package moved in its lifecycle (drydock RO-5).

    Written only by ``gzkit.work_package_ledger.record_work_package_transition``, which
    derives ``from_state`` from the ledger, moves one step at a time, and refuses a
    payload field the target state does not carry. ``id`` is the work package id.
    """

    event: Literal["work_package_transitioned"]
    work_package: str = Field(..., min_length=1, description="The work package's id")
    from_state: WorkPackageState | None = Field(None, description="None before initiation")
    to_state: WorkPackageState = Field(..., description="The state the package moved to")
    evidence: str = Field(..., min_length=1, description="What justifies the move")
    attestor: str | None = Field(None, description="The Gate 5 attestor; required into closed")
    operator_text: str | None = Field(
        None,
        min_length=1,
        description="The operator's words, at initiated and a repair close (RP-12 225)",
    )
    baseline: tuple[BaselinedReq, ...] = Field((), description="The frozen REQ baseline")
    risk_note: str | None = Field(None, description="The short risk note, at frozen")
    review_receipt: str | None = Field(None, description="The nine-criteria review receipt")
    approved_alterations: tuple[str, ...] = Field((), description="Alterations approved at freeze")
    modules: tuple[str, ...] = Field((), description="The footprint frozen, at frozen")
    decision: WorkPackageDecision | None = Field(None, description="The Gate 5 decision, at closed")
    residual_risk: str | None = Field(None, description="The residual risk, at closed")
    configuration_changes: tuple[str, ...] = Field(
        (), description="Each alteration accounted as its configuration change, at closed"
    )
    open_departures: tuple[str, ...] = Field((), description="Departures still open at closed")
    lane: Literal["lite", "heavy"] | None = Field(
        None, description="The package's lane, derived by the writer at closed (RO-5 tranche 4)"
    )
    order_decisions: dict[str, WorkPackageDecision] = Field(
        default_factory=dict,
        description="Each order's Gate 5 decision, read by the writer at a repair close (RP-12 76)",
    )
    held_reqs: tuple[str, ...] = Field(
        (), description="Each REQ@revision a proceed holds, read at a repair close (RP-12 78)"
    )


class WorkPackageChangedEvent(_EventBase):
    """work_package_changed event — one rung of the change ladder on a package (drydock RO-5).

    Written only by ``gzkit.work_package_ledger.record_work_package_change``. A
    departure's form, duration and clear-by condition are copied from the store,
    never taken from the caller. ``id`` is the work package id.

    The approver is read from the rung, never typed (RP-12 rulings 221 and 226): the
    operator's five rungs carry the attestor and the operator's words verbatim, pen and
    ink the coordinator's mark, the open MX session's id. A row booked before RP-12 O5
    task 4 carries the approver alone and still parses.

    A change order or a departure names the stop it answers by its booking, ``stop``, and
    answers that stop alone; a row booked before ruling 232 names none and answers none.
    """

    event: Literal["work_package_changed"]
    work_package: str = Field(..., min_length=1, description="The work package's id")
    rung: WorkPackageRung = Field(..., description="The ladder rung the change takes")
    approver: Literal["operator", "coordinator"] = Field(
        ..., description="Who approved it, read from the rung (RP-12 ruling 221)"
    )
    attestor: str | None = Field(
        None, min_length=1, description="The operator, on the operator's rungs (ruling 221)"
    )
    operator_text: str | None = Field(
        None, min_length=1, description="The operator's words, verbatim (rulings 221 and 225)"
    )
    mx_session_id: str | None = Field(
        None, min_length=1, description="Pen and ink's mark, the open MX session (ruling 226)"
    )
    change: str = Field(..., min_length=1, description="The change made")
    superseded: str | None = Field(None, description="The superseded content, kept")
    work_stopped: bool = Field(default=False, description="True on a change order: work stopped")
    supplement: str | None = Field(None, description="The supplement's work package id")
    item: str | None = Field(None, description="The alteration or departure id it records")
    modules: tuple[str, ...] = Field((), description="Paths a change order adds to the footprint")
    form: Literal["deviation", "waiver"] | None = Field(None, description="A departure's form")
    duration: Literal["temporary", "permanent"] | None = Field(
        None, description="A departure's duration"
    )
    clear_by: str | None = Field(None, description="A temporary departure's clear-by condition")
    stop: str | None = Field(
        None,
        min_length=1,
        description="The booking of the stop a change order or departure answers (RP-12 232)",
    )

    @model_validator(mode="after")
    def _the_approvers_mark(self) -> Self:
        """Refuse a mark its approver does not carry (RP-12 rulings 221 and 226).

        Returns:
            The event, unchanged.

        Raises:
            ValueError: The operator's words half given or on the coordinator's change,
                or the MX session's id on the operator's.

        """
        words = (self.attestor, self.operator_text)
        if (words[0] is None) != (words[1] is None):
            msg = "The operator's mark is the attestor and their words, both (RP-12 ruling 221)."
            raise ValueError(msg)
        if self.approver == "coordinator" and words[0] is not None:
            msg = "Pen and ink is the coordinator's, marked by the MX session (RP-12 ruling 226)."
            raise ValueError(msg)
        if self.approver == "operator" and self.mx_session_id is not None:
            msg = "The operator's change carries their words, not an MX session (ruling 221)."
            raise ValueError(msg)
        return self


class WorkPackageIssueClosedEvent(_EventBase):
    """work_package_issue_closed event — an issue closed against its repair package (RO-5).

    Written only by ``gzkit.work_package_ledger.record_work_package_issue_closed``
    (ruling 10): the close of a package's last issue never closes the package,
    which closes only through Gate 5. ``id`` is the work package id.
    """

    event: Literal["work_package_issue_closed"]
    work_package: str = Field(..., min_length=1, description="The repair package's id")
    issue: int = Field(..., ge=1, description="The GitHub issue closed")
    commit: str = Field(..., min_length=1, description="The fix's commit SHA")
    reviewer: str = Field(..., min_length=1, description="The reviewer who confirmed the fix")


#: A maintenance-record entry's id (RP-12 ruling 169), in the identifier module's form:
#: ``ENT-nnnn-<slug>``.
ENTRY_ID_PATTERN = EntRecordId.body()
#: A discrepancy's id (RP-12 ruling 169), in the identifier module's form: ``DSC-nnnn-<slug>``.
DISCREPANCY_ID_PATTERN = DscRecordId.body()


class WorkPackageDispatchedEvent(_EventBase):
    """work_package_dispatched event — one role dispatched on a package's or order's run.

    Written only by ``gzkit.work_package_run.record_work_package_dispatch``, which
    counts fix cycles from these rows and refuses the cycle past the bound
    (GHI #1200). ``id`` is the work package id. Since RP-12 ruling 1 every new
    row carries the minted ``dispatch_id`` and the ``intended_root``; rows booked
    before it carry neither, so both are optional on replay. A dispatch on an
    order names it in ``order`` (RP-12 ruling 57); a ``Repair`` or ``Restoration``
    dispatch, the craftsman's (ruling 109), is subject to its order itself (ruling
    130). RO-14 landed the event.
    """

    event: Literal["work_package_dispatched"]
    work_package: str = Field(..., min_length=1, description="The work package's id")
    role: str = Field(..., min_length=1, description="The role dispatched, one of ROLES")
    model: str = Field(..., min_length=1, description="The model tier")
    subject: str = Field(
        ..., min_length=1, description="REQ-nnnn-<slug>@<rev>, #<issue> or the order"
    )
    reason: str | None = Field(None, description="Why the run is single-driver")
    dispatch_id: str | None = Field(
        None, pattern=f"^{DISPATCH_ID_PATTERN}$", description="The id the runtime minted"
    )
    intended_root: str | None = Field(
        None, min_length=1, description="The absolute project root the dispatch is for"
    )
    order: str | None = Field(
        None, min_length=1, description="The order dispatched on (RP-12 ruling 57), or None"
    )
    landed_commits: tuple[str, ...] = Field(
        (), description="A landed final point's commits, its QAI dispatch's reading (REQ-0010)"
    )
    landed_reqs: tuple[BaselinedReq, ...] = Field(
        (), description="A landed final point's repair REQs at their revisions (REQ-0010)"
    )


class DispatchClaimedEvent(_EventBase):
    """dispatch_claimed event — a subagent bound to the dispatch it carries (RP-12 ruling 40).

    Ruling 1's "hooks record ``agent_id`` beside it". Written only by
    ``gzkit.work_package_run.record_dispatch_claim``, from the stamp hook at the
    subagent's first ``gz`` call and from the hook on the Agent tool's return.
    ``id`` is the dispatch id. Readers take the claims as a set: hooks racing on
    one pair may book it twice. A dispatch no claim
    names, booked for another root on a run in flight, is open: while one is, an
    undispatched subagent is stamped no root (ruling 40).
    """

    event: Literal["dispatch_claimed"]
    dispatch_id: str = Field(
        ..., pattern=f"^{DISPATCH_ID_PATTERN}$", description="The dispatch claimed"
    )
    agent_id: str = Field(..., min_length=1, description="The harness's id of the subagent")
    source: Literal["stamp", "agent_returned"] = Field(
        ..., description="Which hook booked it: the stamp, or the Agent tool's return"
    )


class DispatchEndedEvent(_EventBase):
    """dispatch_ended event — a dispatched subagent ended on its own (RP-12 ruling 115).

    Written only by ``gzkit.work_package_run.record_dispatch_end``, from the
    stamp hook on ``SubagentStop``, which reads the dispatch line from the
    subagent's own transcript (§ The ``SubagentStop`` probe). A subagent killed by
    ``TaskStop`` fires no ``SubagentStop``; its dispatch ends by its void (ruling
    118). Readers take the ends as a set: hooks racing on one pair may book it
    twice. A dispatch with neither an end nor a void reads live, so a clearance is
    refused on it (ruling 138). ``id`` is the dispatch id.
    """

    event: Literal["dispatch_ended"]
    dispatch_id: str = Field(
        ..., pattern=f"^{DISPATCH_ID_PATTERN}$", description="The dispatch whose subagent ended"
    )
    agent_id: str = Field(..., min_length=1, description="The harness's id of the subagent")


class DispatchVoidedEvent(_EventBase):
    """dispatch_voided event — a dispatch the coordinator abandoned (RP-12 ruling 42).

    Written only by ``gzkit.work_package_run.record_dispatch_void`` through
    ``gz wp dispatch --void``, refused on a call stamped as a subagent's. A
    voided dispatch is no dispatch: it is never open, and a subagent carrying its
    line is stamped no root. ``id`` is the dispatch id.
    """

    event: Literal["dispatch_voided"]
    dispatch_id: str = Field(
        ..., pattern=f"^{DISPATCH_ID_PATTERN}$", description="The dispatch voided"
    )
    work_package: str = Field(..., min_length=1, description="The package it was booked on")
    reason: str = Field(..., min_length=1, description="Why it was abandoned")


#: A stop's trigger, a closed set of nine (RP-12 ruling 206): ruling 11's eight and the
#: operator's decision owed, which is the fix-cycle bound escalated, today's block.
StopTrigger = Literal[
    "unclear-procedure",
    "rework",
    "tag-discrepancy",
    "surveillance-hold",
    "out-of-specification",
    "destructive",
    "scope-change",
    "inspector-deficiency",
    "operator-decision",
]
#: What a stop holds (RP-12 ruling 11): its order, its surface across orders, or its package.
StopReach = Literal["order", "surface", "package"]
#: Who resolves a stop, read from its trigger (RP-12 rulings 12 and 207; the record's C4).
StopResolver = Literal["coordinator", "operator", "inspector"]
#: Each trigger's reach and resolver (RP-12 rulings 11, 12 and 207; the record's C4), the
#: one table the writer and the event read. The operator's decision owed holds what
#: today's block holds: its order, or with none its package (`stop_route`).
STOP_ROUTES: dict[StopTrigger, tuple[StopReach, StopResolver]] = {
    "unclear-procedure": ("order", "coordinator"),
    "rework": ("order", "coordinator"),
    "tag-discrepancy": ("surface", "coordinator"),
    "surveillance-hold": ("surface", "coordinator"),
    "out-of-specification": ("order", "operator"),
    "destructive": ("order", "operator"),
    "scope-change": ("package", "operator"),
    "inspector-deficiency": ("order", "inspector"),
    "operator-decision": ("order", "operator"),
}


def stop_route(trigger: StopTrigger, order: str | None) -> tuple[StopReach, StopResolver]:
    """Read a stop's reach and resolver from its trigger (RP-12 rulings 11, 207 and 209).

    Returns:
        The trigger's route; the operator's decision owed on no order holds the package.

    """
    reach, resolver = STOP_ROUTES[trigger]
    if trigger == "operator-decision" and order is None:
        return "package", resolver
    return reach, resolver


class WorkPackageBlockedEvent(_EventBase):
    """work_package_blocked event — the package's next act is the operator's (RO-14).

    Every count and list here is written from the ledger, never taken from the
    caller, so an escalation's facts are not the agent's framing.
    ``id`` is the work package id, or the order's when ``order`` names one: such a
    block holds that order alone (RP-12 ruling 59).

    A stop is this event extended (RP-12 ruling 12): its trigger, reach and resolver,
    the last two read from the trigger (ruling 207). A block booked before ruling 206
    carries none of them and reads as the operator's decision owed (`stop_trigger`).
    """

    event: Literal["work_package_blocked"]
    work_package: str = Field(..., min_length=1, description="The work package's id")
    reason: str = Field(..., min_length=1, description="Why the package cannot proceed")
    next_operator_action: str = Field(
        ..., min_length=1, description="The concrete decision the stop's resolver owes"
    )
    fix_cycles: dict[str, int] = Field(..., description="Fix cycles used, per subject")
    refutations: dict[str, int] = Field(
        ..., description="Reviews with a mapped finding on the subject, per subject"
    )
    bound: int = Field(..., ge=0, description="The fix cycles a subject may use")
    at_bound: tuple[str, ...] = Field(..., description="Subjects at the bound with no exit yet")
    held: tuple[str, ...] = Field(..., description="Subjects a hold left open to a later exit")
    exits_used: tuple[str, ...] = Field(..., description="The package's exits taken so far")
    reopened: tuple[str, ...] = Field(..., description="Baseline REQs reopened in any package")
    order: str | None = Field(
        None, min_length=1, description="The order held alone, RP-12 ruling 59; None on a package"
    )
    trigger: StopTrigger | None = Field(
        None, description="The stop's trigger (ruling 206); None on a block before it"
    )
    reach: StopReach | None = Field(
        None, description="What the stop holds, read from its trigger (rulings 11, 207)"
    )
    resolver: StopResolver | None = Field(
        None, description="Who resolves the stop, read from its trigger (rulings 12, 207)"
    )
    surface: str | None = Field(
        None, min_length=1, description="The surface a surface-reach stop holds (ruling 11)"
    )
    dispatch_id: str | None = Field(
        None,
        pattern=f"^{DISPATCH_ID_PATTERN}$",
        description="The performer whose stamped call booked the stop (ruling 207)",
    )
    unwritten: tuple[str, ...] = Field(
        (),
        description=(
            "On an operator's decision owed, the repair REQs superseding a baseline REQ that "
            "were started and not in the store at the stop (REQ-0026); empty on a block before it"
        ),
    )

    @model_validator(mode="after")
    def _stop_fits_its_trigger(self) -> Self:
        """Refuse a stop whose reach, resolver or surface contradicts its trigger.

        A block with no trigger predates ruling 206 and carries none of the stop's
        fields; a stop carries the route its trigger reads (rulings 207 and 209).

        Returns:
            The event, unchanged.

        Raises:
            ValueError: A stop field on a block with no trigger, a reach or resolver
                other than the trigger's route, or a surface off a surface stop.

        """
        stop_fields = (self.reach, self.resolver, self.surface, self.dispatch_id)
        if self.trigger is None:
            if any(value is not None for value in stop_fields):
                msg = "A block with no trigger predates RP-12 ruling 206 and carries no stop field."
                raise ValueError(msg)
            return self
        route = stop_route(self.trigger, self.order)
        if (self.reach, self.resolver) != route:
            msg = (
                f"The {self.trigger} stop holds the {route[0]} and is resolved by the {route[1]}, "
                f"not {self.reach} and {self.resolver} (RP-12 rulings 11 and 207)."
            )
            raise ValueError(msg)
        if (self.surface is not None) != (route[0] == "surface"):
            msg = "A surface stop names its surface, and only a surface stop does (ruling 11)."
            raise ValueError(msg)
        return self


def stop_trigger(event: Mapping[str, object]) -> StopTrigger:
    """Read a block's trigger, a block booked before ruling 206 as the operator's decision.

    Returns:
        The trigger the row carries, or ``operator-decision`` when it carries none.

    """
    trigger = event.get("trigger")
    return cast("StopTrigger", trigger) if trigger is not None else "operator-decision"


#: A resolution's answer, a closed set of ten (RP-12 rulings 13 and 213 to 217): ruling
#: 13's answers, ``remedy-authorized`` beside rework done and tag corrected (ruling 215),
#: the operator's ruling on the operator's decision owed and on a deletion,
#: history-rewrite or force-push, the surveillance hold's and the inspector's deficiency's
#: answers seated and refused until O8 and O6 (ruling 213).
StopAnswer = Literal[
    "pen-and-ink",
    "escalate",
    "remedy-authorized",
    "rework-done",
    "tag-corrected",
    "change-order",
    "accepted-departure",
    "operator-ruling",
    "surveillance-resolved",
    "buy-back",
]
#: The answers each trigger takes (RP-12 rulings 13, 213, 215 and 216), the one table the
#: writer, the holding read and the event read. An escalated unclear procedure takes
#: `ESCALATED_ANSWERS` from the operator in place of its own (ruling 216).
STOP_ANSWERS: dict[StopTrigger, tuple[StopAnswer, ...]] = {
    "unclear-procedure": ("pen-and-ink", "escalate"),
    "rework": ("remedy-authorized", "rework-done"),
    "tag-discrepancy": ("remedy-authorized", "tag-corrected"),
    "surveillance-hold": ("surveillance-resolved",),
    "out-of-specification": ("change-order", "accepted-departure"),
    "destructive": ("operator-ruling",),
    "scope-change": ("change-order",),
    "inspector-deficiency": ("buy-back",),
    "operator-decision": ("operator-ruling",),
}
#: The answers an escalated stop takes, each on the operator's words (RP-12 ruling 216).
ESCALATED_ANSWERS: tuple[StopAnswer, ...] = ("pen-and-ink", "change-order")
#: The triggers an inspector's stop on rework past its finding takes (RP-12 rulings 16 and
#: 257): the record's C4 list's unclear procedure and change of scope, a closed set.
InspectorStopTrigger = Literal["unclear-procedure", "scope-change"]
#: The one answer an escalated inspector's deficiency takes, on the operator's words, read
#: from the trigger its escalation carries (RP-12 ruling 258).
INSPECTOR_ESCALATION_ANSWERS: dict[InspectorStopTrigger, StopAnswer] = {
    "unclear-procedure": "pen-and-ink",
    "scope-change": "change-order",
}


class InspectorStop(BaseModel):
    """The stop a refuted re-inspection carries on rework past its finding (ruling 257).

    Its import escalates the order's standing deficiency to the operator, carrying this
    trigger and reason on the escalation (RP-12 ruling 258).
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    trigger: InspectorStopTrigger = Field(description="Unclear procedure or change of scope")
    reason: str = Field(min_length=1, description="Why the rework passed its finding")


#: The answers that clear nothing (rulings 13, 215 and 216): escalate hands the stop to the
#: operator, and a remedy authorized admits that remedy's acts alone.
NON_CLEARING_ANSWERS: frozenset[StopAnswer] = frozenset({"escalate", "remedy-authorized"})


class EvidenceField(BaseModel):
    """How one evidence field of a resolution is typed: its flag and its placeholder (13)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    flag: str | None = Field(
        None, description="The `gz wp unblock` flag that types it; None when read, never typed"
    )
    placeholder: str | None = Field(
        None, description="The value the flag takes, as refusals name it"
    )

    @model_validator(mode="after")
    def _a_flag_names_its_placeholder(self) -> Self:
        if (self.flag is None) != (self.placeholder is None):
            msg = "A typed evidence field names its flag and its placeholder, both."
            raise ValueError(msg)
        return self

    def typed(self) -> str:
        """Compose the flag as a refusal's unblock names it.

        Returns:
            `` --flag <placeholder>``, or empty for a field read from the ledger.

        """
        return "" if self.flag is None else f" {self.flag} {self.placeholder}"


#: The one table of a resolution's evidence fields (rulings 13, 215 and 217): the event's
#: field, the flag `gz wp unblock` types it with and its placeholder. A change order's ts is
#: read from the ledger, never typed. The writer, the holding read's unblock and the event's
#: validator read it, and `tests/test_stop_resolution.py` holds the verb's flags to it.
EVIDENCE: dict[str, EvidenceField] = {
    "commit": EvidenceField(flag="--commit", placeholder="<sha>"),
    "entries": EvidenceField(flag="--entry", placeholder="<ENT-id>"),
    "tags": EvidenceField(flag="--tag", placeholder="<TAG-id>"),
    "change_booked_at": EvidenceField(),
    "departure": EvidenceField(flag="--departure", placeholder="<id>"),
    # RP-12 ruling 253: the buy-back cites the accepted (I) review that buys back.
    "review": EvidenceField(flag="--review", placeholder="<review-id>"),
}
#: The evidence field each answer cites (rulings 13, 215 and 217), a key of `EVIDENCE`; None
#: cites none. The surveillance resolution, refused until O8, carries none until that order
#: builds its evidence (ruling 213); the buy-back cites its review (ruling 253).
ANSWER_EVIDENCE: dict[StopAnswer, str | None] = {
    "pen-and-ink": "commit",
    "escalate": None,
    "remedy-authorized": None,
    "rework-done": "entries",
    "tag-corrected": "tags",
    "change-order": "change_booked_at",
    "accepted-departure": "departure",
    "operator-ruling": None,
    "surveillance-resolved": None,
    "buy-back": "review",
}


def unblock_clears(event: Mapping[str, object]) -> bool:
    """Read whether an unblock row clears its stop: every answer but the two that clear nothing.

    A row booked before RP-12 O5 task 3 carries no answer and reads as the operator's
    ruling, which clears (rulings 13 and 215); the operator's lift carries no answer and
    ends the stop it stands on whatever its trigger (rulings 222 and 223). The operator's
    answer to an escalated inspector's deficiency hands the stop back, clearing nothing
    (ruling 258). A buy-back leaving another point's lines open clears its own, leaving the
    stop standing (ruling 260).

    Returns:
        True when the row lifts the stop standing on its run.

    """
    if event.get("handed_back") or event.get("stop_stands"):
        return False
    return event.get("answer") not in NON_CLEARING_ANSWERS


class WorkPackageUnblockedEvent(_EventBase):
    """work_package_unblocked event — a stop's resolver answered it (RO-14; RP-12 ruling 13).

    At the bound the operator's ruling names one exit, and ``reopen`` and ``departure``
    name their requirement. ``id`` is the work package id, or the order's when ``order``
    names one (RP-12 ruling 59).

    A resolution carries one answer from the closed list fitted to its trigger, the
    resolver's mark, the operator's words verbatim or the open MX session's id for the
    coordinator (rulings 13 and 214), and the evidence its answer cites. A row booked
    before RP-12 O5 task 3 carries no answer and reads as the operator's ruling.

    The operator's lift ends a stop without a resolution (rulings 222 and 223): it carries
    the lift mark in place of an answer, the operator's words and who ruled, and no
    evidence, exit or MX session, so a reader tells a stop lifted from one resolved. The
    words keep the stored names ``ruling`` and ``operator`` that rows before task 4
    carry, though the verb's flags are ``--operator-text`` and ``--attestor`` (ruling 225).
    """

    event: Literal["work_package_unblocked"]
    work_package: str = Field(..., min_length=1, description="The work package's id")
    ruling: str | None = Field(
        None, min_length=1, description="The operator's words, verbatim; None on the coordinator's"
    )
    operator: str | None = Field(None, min_length=1, description="Who ruled, the operator's mark")
    exit_taken: WorkPackageExit | None = Field(None, description="The exit named at the bound")
    req: str | None = Field(None, description="The requirement a reopen or departure names")
    covered: tuple[str, ...] = Field(..., description="The at-bound subjects this exit settled")
    order: str | None = Field(
        None, min_length=1, description="The order unblocked, RP-12 ruling 59; None on a package"
    )
    answer: StopAnswer | None = Field(
        None, description="The answer from the closed list (ruling 13); None on a row before it"
    )
    mx_session_id: str | None = Field(
        None, min_length=1, description="The coordinator's mark, the open MX session (ruling 214)"
    )
    commit: str | None = Field(
        None,
        pattern="^[0-9a-f]{40}([0-9a-f]{24})?$",
        description="The pen-and-ink change's commit, its full id (ruling 217)",
    )
    entries: tuple[Annotated[str, Field(pattern=f"^{ENTRY_ID_PATTERN}$")], ...] = Field(
        (), description="The rework's maintenance-record entries (rulings 13 and 215)"
    )
    tags: tuple[Annotated[str, Field(pattern=f"^{TAG_ID_PATTERN}$")], ...] = Field(
        (), description="The tags whose tag-out events correct the discrepancy (ruling 215)"
    )
    departure: str | None = Field(
        None, min_length=1, description="The accepted departure from specification's id (13)"
    )
    change_booked_at: str | None = Field(
        None, min_length=1, description="The ts of the change order it cites, read (ruling 13)"
    )
    lift: bool = Field(
        default=False, description="The operator's lift, no resolution (rulings 222 and 223)"
    )
    review: str | None = Field(
        None,
        pattern="^[0-9a-f]{64}$",
        description="The buy-back's accepted (I) review, its id (RP-12 rulings 253 and 254)",
    )
    dispatch_id: str | None = Field(
        None,
        pattern=f"^{DISPATCH_ID_PATTERN}$",
        description=(
            "The inspector's mark: the buy-back's or the escalating review's bound QAI "
            "dispatch (rulings 253 and 258)"
        ),
    )
    inspector_stop: InspectorStop | None = Field(
        None,
        description="The inspector's typed stop an import's escalation carries (ruling 258)",
    )
    handed_back: bool = Field(
        default=False,
        description=(
            "The operator's answer hands the stop back as the inspector's deficiency (258)"
        ),
    )
    stop_stands: bool = Field(
        default=False,
        description=(
            "The buy-back clears its point's lines, other points' left open, the stop standing "
            "(ruling 260)"
        ),
    )

    @model_validator(mode="after")
    def _one_mark_and_its_evidence(self) -> Self:
        """Refuse a resolution with no mark or two, or evidence its answer does not cite.

        Returns:
            The event, unchanged.

        Raises:
            ValueError: Neither or both marks, the operator's words half given, or an
                evidence field other than the answer's.

        """
        words = (self.ruling, self.operator)
        if (words[0] is None) != (words[1] is None):
            msg = "The operator's mark is the ruling and who ruled, both (RP-12 ruling 13)."
            raise ValueError(msg)
        marks = (words[0], self.mx_session_id, self.dispatch_id)
        if sum(mark is not None for mark in marks) != 1:
            msg = (
                "A resolution carries one mark, the operator's words, the coordinator's MX "
                "session or the inspector's QAI dispatch, never two and never none (RP-12 "
                "rulings 13, 214 and 253)."
            )
            raise ValueError(msg)
        self._the_inspectors_mark_alone()
        if self.answer is None and words[0] is None:
            msg = "A row with no answer predates RP-12 O5 task 3 and carries the operator's words."
            raise ValueError(msg)
        if self.lift:
            self._a_lift_carries_the_words_alone()
        exits = self.exit_taken is not None or self.req is not None or self.covered
        if exits and self.answer not in {None, "operator-ruling"}:
            msg = "An exit is the operator's ruling at the fix-cycle bound (RO-14 ruling 12)."
            raise ValueError(msg)
        self._the_answers_evidence_alone()
        return self

    def _the_inspectors_mark_alone(self) -> None:
        """Refuse the inspector's mark, typed stop or hand-back off their own rows (253, 258).

        The QAI dispatch marks the buy-back, and the escalation an import books on the
        standing deficiency, which alone carries the inspector's typed stop; the hand-back
        rides the operator's answer to that escalation.

        Raises:
            ValueError: The mark on another answer, the typed stop off that escalation, or
                the hand-back off the operator's answer to it.

        """
        escalation = self.answer == "escalate" and self.inspector_stop is not None
        if (self.dispatch_id is not None) != (self.answer == "buy-back" or escalation):
            msg = (
                "The inspector's mark is the buy-back's and the escalation's of its typed stop, "
                "and only theirs (RP-12 rulings 253 and 258)."
            )
            raise ValueError(msg)
        if self.inspector_stop is not None and not escalation:
            msg = (
                "The inspector's typed stop rides the escalation of the standing deficiency "
                "alone (RP-12 ruling 258)."
            )
            raise ValueError(msg)
        self._the_inspectors_riders_alone()

    def _the_inspectors_riders_alone(self) -> None:
        """Refuse the hand-back off the operator's escalated answer, `stop_stands` off a buy-back.

        Raises:
            ValueError: The hand-back off the operator's answer to an escalation, or
                `stop_stands` on any answer but the buy-back (rulings 258 and 260).

        """
        operators = self.ruling is not None and self.answer in INSPECTOR_ESCALATION_ANSWERS.values()
        if self.handed_back and not operators:
            msg = (
                "The hand-back rides the operator's pen-and-ink change or change order on an "
                "escalated inspector's deficiency alone, on their words (RP-12 ruling 258)."
            )
            raise ValueError(msg)
        if self.stop_stands and self.answer != "buy-back":
            msg = (
                "The stop stands after a buy-back alone, one leaving another point's lines "
                "open (RP-12 ruling 260)."
            )
            raise ValueError(msg)

    def _the_answers_evidence_alone(self) -> None:
        """Refuse evidence the answer does not cite, or an answer missing its own (ruling 13).

        Raises:
            ValueError: An evidence field other than the answer's, or the answer's absent.

        """
        cited = None if self.answer is None else ANSWER_EVIDENCE[self.answer]
        for name in EVIDENCE:
            if name != cited and getattr(self, name) not in {None, ()}:
                msg = f"The {self.answer or 'pre-task-3'} resolution cites no {name} (ruling 13)."
                raise ValueError(msg)
        if cited is not None and getattr(self, cited) in {None, ()}:
            msg = f"The {self.answer} resolution cites its {cited} (RP-12 ruling 13)."
            raise ValueError(msg)

    def _a_lift_carries_the_words_alone(self) -> None:
        """Refuse a lift with an answer, an exit or evidence (rulings 222 and 223).

        A lift with no words is refused before this, as every row with no answer is.

        Raises:
            ValueError: The lift carries anything but the operator's words.

        """
        exits = self.exit_taken is not None or self.req is not None or self.covered
        cites = any(getattr(self, name) not in {None, ()} for name in EVIDENCE)
        if self.answer is not None or exits or cites:
            msg = (
                "The operator's lift carries their words alone: no answer, exit or evidence "
                "(RP-12 rulings 222 and 223)."
            )
            raise ValueError(msg)


#: An order's lifecycle (RP-12 rulings 44 and 52): `opened` at `gz wp order new`,
#: `closed` only through Gate 5 at the order, `gz wp order close` (rulings 73, 74).
OrderState = Literal["opened", "frozen", "commenced", "accepted", "closed"]


class CarriedTag(BaseModel):
    """One hung tag an order's acceptance carries, and the line that carries it (ruling 184)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    tag_id: str = Field(..., pattern=f"^{TAG_ID_PATTERN}$", description="The hung tag carried")
    discrepancy_id: str = Field(
        ...,
        pattern=f"^{DISCREPANCY_ID_PATTERN}$",
        description="The open due-by line that carries it (ruling 171)",
    )


class DeclaredControl(BaseModel):
    """One control an order's freeze declares it restores untagged (RP-12 rulings 266, 268).

    ``control`` is the written form its red-witness point is named by,
    ``<order-id>/red/<control>``; ``surface_name`` is its registry's own name, as a tag's.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    control: str = Field(
        ...,
        pattern=f"^{DECLARED_CONTROL_PATTERN}$",
        description="The control as written, <kind>:<name> (ruling 268)",
    )
    kind: DeclaredControlKind = Field(..., description="The control's kind (ruling 269)")
    surface_name: str = Field(
        ..., min_length=1, description="The registry's own name for it, as a tag's (ruling 123)"
    )


class OrderTransitionedEvent(_EventBase):
    """order_transitioned event — an order moved in its lifecycle (RP-12 O2 task 3).

    Written only by ``gzkit.order_ledger.record_order_transition``, which derives
    ``from_state`` and ``work_package`` from the ledger and the store, and refuses a
    payload field the target state does not carry. ``id`` is the order id.
    """

    event: Literal["order_transitioned"]
    order: str = Field(..., min_length=1, description="The order's id, RO-/WO-nnnn-<slug>")
    work_package: str = Field(..., min_length=1, description="The package the order sits in")
    from_state: OrderState | None = Field(None, description="None before it is opened")
    to_state: OrderState = Field(..., description="The state the order moved to")
    evidence: str = Field(..., min_length=1, description="What justifies the move")
    operator_text: str | None = Field(None, description="The operator's words, at opened")
    baseline: tuple[BaselinedReq, ...] = Field((), description="The frozen REQ baseline")
    risk_note: str | None = Field(None, description="The short risk note, at frozen")
    review_receipt: str | None = Field(None, description="The nine-criteria review receipt")
    approved_alterations: tuple[str, ...] = Field(
        (), description="The package's alterations this freeze approves (ruling 63)"
    )
    modules: tuple[str, ...] = Field(
        (), description="The package's footprint the freeze seals, at frozen (ruling 56)"
    )
    declared_controls: tuple[DeclaredControl, ...] = Field(
        (), description="The controls restored untagged, at frozen (rulings 266 and 268)"
    )
    decision: WorkPackageDecision | None = Field(
        None, description="The Gate 5 decision, at closed (rulings 30 and 73)"
    )
    attestor: str | None = Field(None, description="The Gate 5 attestor, at closed")
    attestation_text: str | None = Field(
        None, description="The operator's verbatim Gate 5 words, at closed"
    )
    residual_risk: str | None = Field(None, description="The residual risk, at a proceed")
    superseded_by: str | None = Field(
        None, description="The opened order a redirect names, at a redirect (ruling 75)"
    )
    revisit_condition: str | None = Field(None, description="When a pause is revisited")
    acceptance_ready: bool | None = Field(
        None, description="Whether acceptance read ready, at accepted (ruling 84)"
    )
    no_isolation: str | None = Field(
        None, description="Why an order with no tag isolates nothing, at commenced (ruling 117)"
    )
    carried: tuple[CarriedTag, ...] = Field(
        (), description="Each hung tag acceptance carries and its line, at accepted (ruling 184)"
    )
    landed_commits: tuple[str, ...] = Field(
        (), description="The landed commits a proceed from opened closes on (REQ-0010)"
    )
    landed_reqs: tuple[BaselinedReq, ...] = Field(
        (), description="The repair REQs a landed close names, at their revisions (REQ-0010)"
    )


#: A tag's class (RP-12 ruling 5): Danger forbids operating the surface, Caution limits it.
TagClass = Literal["Danger", "Caution"]
#: The position a surface is to be hung in (RP-12 ruling 5).
TagPosition = Literal["off", "advisory", "recording"]
#: What a tag is hung for, ruling 5's four sources, a closed set with no record behind
#: it yet (RP-12 ruling 124): the order's own work, a standard disconnect list entry,
#: an MEL (M) bypass, a surveillant's stop.
TagSource = Literal["order-work", "standard-disconnect", "mel-bypass", "surveillant-stop"]
#: A surface's kind, resolved against the registry that holds it today (RP-12 ruling 112).
TagSurfaceKind = Literal["validator", "check", "hook", "path"]
#: The check levels that disconnect, the only ones a tag is issued under (RP-12 ruling 113).
TagCheckLevel = Literal["C", "D"]
#: How a clearance found the hanging dispatch over: ended on its own (ruling 115) or
#: voided (ruling 118); a live one is refused (ruling 138).
DispatchOver = Literal["ended", "voided"]
#: The position a clear finds its surface in: one a tag is hung in, or back `on`, a
#: closed set admitted by RP-12 ruling 140; any but the hung one is out of position.
TagPositionFound = Literal["off", "advisory", "recording", "on"]
#: A discrepancy's grade, ruling 9's two, a closed set: it holds return to service, or
#: it is due by an event its line names in text (RP-12 ruling 179).
DiscrepancyGrade = Literal["blocks-return-to-service", "due-by-event"]
#: Where a discrepancy comes from, ruling 9's three, a closed set: left broken, an
#: inspector's rejection (refused by the writer until O6's QAI dispatch, ruling 172),
#: or found in the work.
DiscrepancySource = Literal["left-broken", "inspector-rejection", "found-in-work"]


class TagIssuedEvent(_EventBase):
    """tag_issued event — the coordinator issued a tag on an order (RP-12 O3 task 2).

    Ruling 6's first act, issue, by the coordinator as Authorizing Officer. It
    carries the whole line item (ruling 120), so the hang copies it from here and
    types nothing. Written only by ``gzkit.mx.tag_out.record_tag_issue``, which
    reads the order's package from the store, takes the registry's own name for the
    surface (rulings 112 and 123) and records the open MX session as the tag's
    holder and the coordinator's mark (rulings 3, 113 and 114). ``id`` is the tag id.
    """

    event: Literal["tag_issued"]
    tag_id: str = Field(..., pattern=f"^{TAG_ID_PATTERN}$", description="TAG-nnnn-<slug>")
    order: str = Field(..., min_length=1, description="The order the tag is issued on")
    work_package: str = Field(..., min_length=1, description="The repair package of the order")
    tag_class: TagClass = Field(..., description="Danger or Caution (ruling 5)")
    surface: str = Field(..., min_length=1, description="The surface as written, <kind>:<name>")
    surface_kind: TagSurfaceKind = Field(..., description="The surface's kind (ruling 112)")
    surface_name: str = Field(
        ..., min_length=1, description="The registry's own name for it (rulings 112 and 123)"
    )
    position: TagPosition = Field(..., description="The position it is to be hung in")
    hazard: str = Field(..., min_length=1, description="The hazard the tag guards against")
    removal_procedure: str = Field(
        ..., min_length=1, description="How the tag is removed, legible to a worker not involved"
    )
    source: TagSource = Field(..., description="What the tag is hung for (ruling 124)")
    check_level: TagCheckLevel = Field(..., description="The check level it is issued under")
    mx_session_id: str = Field(
        ..., min_length=1, description="The holder and the coordinator's mark (rulings 3, 114)"
    )


class TagHungEvent(_EventBase):
    """tag_hung event — the Repair dispatch hung an issued tag (RP-12 O3 task 3).

    Ruling 6's second act, hang, by the repair dispatch citing the issue. It adds
    its dispatch id and copies the issue's line item from the ledger (ruling 120),
    so it alone carries ruling 5's set: the issue's mark as ``issued_by_session``
    and the MX session open at the hang, the tag's holder, as ``mx_session_id``
    (rulings 3 and 133). Written only by ``gzkit.mx.tag_out.record_tag_hang``, on
    the stamped call of a live ``Repair`` dispatch on the tag's frozen, unblocked
    order (rulings 109, 130, 131 and 133). ``id`` is the tag id.
    """

    event: Literal["tag_hung"]
    tag_id: str = Field(..., pattern=f"^{TAG_ID_PATTERN}$", description="TAG-nnnn-<slug>")
    dispatch_id: str = Field(
        ..., pattern=f"^{DISPATCH_ID_PATTERN}$", description="The Repair dispatch that hung it"
    )
    order: str = Field(..., min_length=1, description="The order the tag is issued on")
    work_package: str = Field(..., min_length=1, description="The repair package of the order")
    tag_class: TagClass = Field(..., description="Danger or Caution (ruling 5)")
    surface: str = Field(..., min_length=1, description="The surface as written, <kind>:<name>")
    surface_kind: TagSurfaceKind = Field(..., description="The surface's kind (ruling 112)")
    surface_name: str = Field(
        ..., min_length=1, description="The registry's own name for it (rulings 112 and 123)"
    )
    position: TagPosition = Field(..., description="The position it is hung in")
    hazard: str = Field(..., min_length=1, description="The hazard the tag guards against")
    removal_procedure: str = Field(
        ..., min_length=1, description="How the tag is removed, legible to a worker not involved"
    )
    source: TagSource = Field(..., description="What the tag is hung for (ruling 124)")
    check_level: TagCheckLevel = Field(..., description="The check level it is hung under")
    issued_by_session: str = Field(
        ..., min_length=1, description="The issue's mark, the coordinator's session (ruling 120)"
    )
    mx_session_id: str = Field(
        ..., min_length=1, description="The holder, the MX session open at the hang (ruling 133)"
    )


class TagClearanceAuthorizedEvent(_EventBase):
    """tag_clearance_authorized event — the coordinator authorized a hung tag's clear (RP-12 O3).

    Ruling 6's third act, clearance authorized, by the coordinator as Authorizing
    Officer, an unstamped call recorded with the open MX session as its mark (ruling
    114). The verb reads the hanging dispatch's state from the ledger (ruling 7): a
    live one is refused (ruling 138), so the repair activity is always recorded *not
    available*, beside the hanging dispatch whose concurrence was absent and how it
    was read over, ended (ruling 115) or voided (ruling 118). Written only by
    ``gzkit.mx.tag_out.record_tag_clearance`` on a hung tag of a commenced, unblocked
    order (rulings 59, 132 and 135). ``id`` is the tag id.
    """

    event: Literal["tag_clearance_authorized"]
    tag_id: str = Field(..., pattern=f"^{TAG_ID_PATTERN}$", description="TAG-nnnn-<slug>")
    order: str = Field(..., min_length=1, description="The order the tag is issued on")
    work_package: str = Field(..., min_length=1, description="The repair package of the order")
    hanging_dispatch_id: str = Field(
        ...,
        pattern=f"^{DISPATCH_ID_PATTERN}$",
        description="The Repair dispatch that hung it, whose concurrence was absent (ruling 7)",
    )
    repair_activity: Literal["not-available"] = Field(
        ..., description="The repair activity's mark, derived and stamped (rulings 7, 138)"
    )
    hanging_dispatch_over: DispatchOver = Field(
        ..., description="How the hanging dispatch was read over: ended or voided"
    )
    mx_session_id: str = Field(
        ..., min_length=1, description="The coordinator's mark, the open MX session (ruling 114)"
    )


class TagClearedEvent(_EventBase):
    """tag_cleared event — the Restoration dispatch cleared a hung tag (RP-12 O3 task 4).

    Ruling 6's fourth act, clear, by the restoration dispatch on the coordinator's
    clearance, recording the position found (ruling 5, TUM 1.8.5.b). Booked only in
    position: a position found other than the hung one books an order block instead
    and leaves the tag hung (ruling 137), so ``position_found`` is always the hung
    position. It carries the clearing dispatch and the hanging one, so refusal 1 reads
    from the record (rulings 6, 139); the clearance's mark as ``authorized_by_session``;
    and the MX session open at the clear as ``mx_session_id``. A cleared tag reads
    closed (ruling 129). Written only by ``gzkit.mx.tag_out.record_tag_clear``, on the
    stamped call of a live ``Restoration`` dispatch on the tag's commenced, unblocked
    order (rulings 59, 132, 135). ``id`` is the tag id.
    """

    event: Literal["tag_cleared"]
    tag_id: str = Field(..., pattern=f"^{TAG_ID_PATTERN}$", description="TAG-nnnn-<slug>")
    order: str = Field(..., min_length=1, description="The order the tag is issued on")
    work_package: str = Field(..., min_length=1, description="The repair package of the order")
    dispatch_id: str = Field(
        ..., pattern=f"^{DISPATCH_ID_PATTERN}$", description="The Restoration dispatch clearing it"
    )
    hanging_dispatch_id: str = Field(
        ..., pattern=f"^{DISPATCH_ID_PATTERN}$", description="The Repair dispatch that hung it"
    )
    position_found: TagPositionFound = Field(
        ..., description="The position the surface was found in, the hung one (ruling 140)"
    )
    authorized_by_session: str = Field(
        ..., min_length=1, description="The clearance's mark, the coordinator's session"
    )
    mx_session_id: str = Field(
        ..., min_length=1, description="The MX session open at the clear, the tag's holder"
    )


class EntryBookedEvent(_EventBase):
    """entry_booked event — a performer's maintenance-record entry (RP-12 O4 task 1).

    The maintenance record is ledger events, rendered as a view (ruling 8), each
    element of 14 CFR § 43.9(a) a field: what was done (``description``), the
    completion date (the event's ``ts``), the performer (``dispatch_id``); the
    approver signs at the order's Gate 5. The performer books it (ruling 167): the
    stamped call of a live ``Implementer``, ``SingleDriver`` or ``Restoration``
    dispatch on its commenced, unblocked order (rulings 160 and 175), the order and
    package read from the dispatch record (rulings 1 and 130). The measurement is
    text before and after, with the witness that measured it (ruling 173). The commit
    that lands the work names the entry in its subject (ruling 170), so the event
    cites no commit. Written only by ``gzkit.mx.entries.record_entry_book``. ``id``
    is the entry id.
    """

    event: Literal["entry_booked"]
    entry_id: str = Field(..., pattern=f"^{ENTRY_ID_PATTERN}$", description="ENT-nnnn-<slug>")
    order: str = Field(..., min_length=1, description="The order worked, read from the dispatch")
    work_package: str = Field(..., min_length=1, description="The repair package of the order")
    dispatch_id: str = Field(
        ..., pattern=f"^{DISPATCH_ID_PATTERN}$", description="The performer, its dispatch"
    )
    description: str = Field(..., min_length=1, description="What was done (14 CFR 43.9(a)(1))")
    before: str = Field(..., min_length=1, description="The measurement before (ruling 173)")
    after: str = Field(..., min_length=1, description="The measurement after (ruling 173)")
    witness: str = Field(
        ..., min_length=1, description="The command or receipt that measured them (ruling 173)"
    )
    mx_session_id: str = Field(..., min_length=1, description="The MX session open at the entry")
    discrepancies: tuple[Annotated[str, Field(pattern=f"^{DISCREPANCY_ID_PATTERN}$")], ...] = Field(
        (),
        description="The open lines of its order the entry's rework cites (RP-12 rulings 16, 255)",
    )


class DiscrepancyRecordedEvent(_EventBase):
    """discrepancy_recorded event — one line of the list of discrepancies (RP-12 O4 task 2).

    The list is ledger events, rendered as a view (ruling 9). A line carries its grade,
    the event it is due by in text on a *due by* line (ruling 179), its source, what is
    wrong, its order and package (ruling 178) and the open MX session. The coordinator's
    unstamped call records any source but an inspector's rejection, and may cite a tag
    issued on the order (rulings 114, 171 and 172); a performer's stamped call records
    a find in the work, its order read from its dispatch (rulings 172 and 175), and
    carries the dispatch. Written only by ``gzkit.mx.discrepancies.record_discrepancy``.
    ``id`` is the discrepancy id.
    """

    event: Literal["discrepancy_recorded"]
    discrepancy_id: str = Field(
        ..., pattern=f"^{DISCREPANCY_ID_PATTERN}$", description="DSC-nnnn-<slug>"
    )
    order: str = Field(..., min_length=1, description="The order the line is on (ruling 178)")
    work_package: str = Field(..., min_length=1, description="The repair package of the order")
    grade: DiscrepancyGrade = Field(..., description="Blocks return to service, or due by")
    due_by: str | None = Field(
        None, min_length=1, description="The event a due-by line is due by, in text (ruling 179)"
    )
    source: DiscrepancySource = Field(..., description="Where the line comes from (ruling 9)")
    description: str = Field(..., min_length=1, description="What is wrong")
    tag_id: str | None = Field(
        None, pattern=f"^{TAG_ID_PATTERN}$", description="A tag on the order it cites (ruling 171)"
    )
    dispatch_id: str | None = Field(
        None,
        pattern=f"^{DISPATCH_ID_PATTERN}$",
        description=(
            "The performer that found it, or the inspector's QAI dispatch; None for the "
            "coordinator's call (rulings 172 and 251)"
        ),
    )
    mx_session_id: str = Field(..., min_length=1, description="The MX session open at the record")
    point: str | None = Field(
        None,
        pattern=f"^{INSPECTION_POINT_PATTERN}$",
        description="The (I) point an inspector's rejection was found at (ruling 251)",
    )
    review_id: str | None = Field(
        None,
        pattern="^[0-9a-f]{64}$",
        description="The refuted inspection review the line is booked from (ruling 251)",
    )
    finding_id: str | None = Field(
        None, min_length=1, description="The review's finding the line books (ruling 251)"
    )

    @model_validator(mode="after")
    def _an_inspectors_line_carries_its_provenance(self) -> Self:
        """Refuse an inspector's line without its provenance, or provenance on another line.

        Ruling 251 books each finding of a refuted inspection as a line, its point, review,
        finding and QAI dispatch carried; ruling 256 grades it blocking return to service.

        Returns:
            The event, unchanged.

        Raises:
            ValueError: An inspector's line missing a provenance field or not blocking, or
                a provenance field on a line of another source.

        """
        provenance = (self.point, self.review_id, self.finding_id)
        if self.source != "inspector-rejection":
            if any(value is not None for value in provenance):
                msg = "Only an inspector's rejection carries a point, review and finding (251)."
                raise ValueError(msg)
            return self
        if any(value is None for value in (*provenance, self.dispatch_id)):
            msg = (
                "An inspector's rejection carries its point, review, finding and QAI dispatch "
                "(RP-12 ruling 251)."
            )
            raise ValueError(msg)
        if self.grade != "blocks-return-to-service":
            msg = "An inspector's rejection blocks return to service (RP-12 ruling 256)."
            raise ValueError(msg)
        return self


class DiscrepancyClearedEvent(_EventBase):
    """discrepancy_cleared event — a line cleared on its evidence (RP-12 O4 task 2).

    The coordinator's unstamped call alone clears a line, citing evidence the ledger
    resolves: an ``ENT`` entry, a cleared tag, or a GitHub issue the line was filed as,
    confirmed open through ``gh`` at the clear (rulings 172 and 180). Root cause and
    corrective action are carried on a line that blocks return to service, or one whose
    ``recurs`` citations meet the recurrence threshold (rulings 9 and 181). Written only
    by ``gzkit.mx.discrepancies.record_discrepancy_clear``. ``id`` is the discrepancy id.
    """

    event: Literal["discrepancy_cleared"]
    discrepancy_id: str = Field(
        ..., pattern=f"^{DISCREPANCY_ID_PATTERN}$", description="DSC-nnnn-<slug>"
    )
    order: str = Field(..., min_length=1, description="The line's order")
    work_package: str = Field(..., min_length=1, description="The repair package of the order")
    entry_id: str | None = Field(
        None, pattern=f"^{ENTRY_ID_PATTERN}$", description="An entry it cites (ruling 172)"
    )
    tag_id: str | None = Field(
        None, pattern=f"^{TAG_ID_PATTERN}$", description="A cleared tag it cites (ruling 172)"
    )
    ghi: int | None = Field(
        None, ge=1, description="The open issue the line was filed as (ruling 180)"
    )
    root_cause: str | None = Field(None, min_length=1, description="Its root cause (ruling 181)")
    corrective_action: str | None = Field(
        None, min_length=1, description="Its corrective action (ruling 181)"
    )
    recurs: list[Annotated[str, Field(min_length=1)]] = Field(
        default_factory=list,
        description="Insight timestamps or GHIs the recurrence check read (ruling 181)",
    )
    mx_session_id: str = Field(..., min_length=1, description="The MX session open at the clear")
    review_id: str | None = Field(
        None,
        pattern="^[0-9a-f]{64}$",
        description="The buy-back review that clears an inspector's line (RP-12 ruling 251)",
    )
    attestor: str | None = Field(
        None, min_length=1, description="The operator clearing an inspector's line (ruling 261)"
    )
    operator_text: str | None = Field(
        None, min_length=1, description="The operator's verbatim words at that clear (261)"
    )


TypedLedgerEvent = Annotated[
    ProjectInitEvent
    | PrdCreatedEvent
    | ConstitutionCreatedEvent
    | ObpiCreatedEvent
    | AdrCreatedEvent
    | ArtifactEditedEvent
    | AttestedEvent
    | GateCheckedEvent
    | CloseoutInitiatedEvent
    | AuditReceiptEmittedEvent
    | ObpiReceiptEmittedEvent
    | ArtifactRenamedEvent
    | AdrAnnotatedEvent
    | LifecycleTransitionEvent
    | AgentSyncCompletedEvent
    | AdrEvalCompletedEvent
    | AdrEvaluationEvent
    | AuditGeneratedEvent
    | ObpiLockClaimedEvent
    | ObpiLockReleasedEvent
    | ObpiLockTtlWarningEvent
    | ObpiLockLeaseExpiredEvent
    | ObpiWithdrawnEvent
    | LegacyUnitWithdrawnEvent
    | ObpiParkedEvent
    | ObpiUnparkedEvent
    | ObpiBlockedOnOperatorEvent
    | ObpiUnblockedEvent
    | Stage2DispatchRecordedEvent
    | AcceptanceRecordedEvent
    | Stage2SingleDriverDeclaredEvent
    | ObpiSupersededEvent
    | ObpiCompletionRepudiatedEvent
    | LedgerEventCorrectedEvent
    | SecurityFloorOverriddenEvent
    | ObpiCompletionUncoveredAcceptEvent
    | PatchReleaseEvent
    | PipelineMarkerPurgedEvent
    | PipelineLaunchedEvent
    | PipelineStageTransitionEvent
    | TaskStartedEvent
    | TaskCompletedEvent
    | TaskBlockedEvent
    | TaskEscalatedEvent
    | IntrinsicComplexityAttestationEvent
    | DistributionBaselineRegeneratedEvent
    | CompositionRenderedEvent
    | CompositionDriftDetectedEvent
    | ChoreDecommissionProcessedEvent
    | CorpusEntryAppendedEvent
    | CorpusEntryRetiredEvent
    | CorpusRetirementReconciledEvent
    | CompositionCandidateEmittedEvent
    | RenditionCommittedEvent
    | RenditionLandedEvent
    | RenditionAdvisorVerdictEvent
    | BriefReconciledEvent
    | BriefReconcileDriftDetectedEvent
    | BriefReconcileDriftOverriddenEvent
    | EnforcementClaimVerifiedEvent
    | MxSessionOpenedEvent
    | MxSessionClosedEvent
    | MxSessionBoundEvent
    | MxSessionLeaseExpiredEvent
    | MxSessionLeaseRenewedEvent
    | MxMarkerRepairedEvent
    | InsightRecordedEvent
    | MxContractAmendedEvent
    | BlocksEvent
    | BlockedByEvent
    | DiscoveredFromEvent
    | ValidatesEvent
    | AirlockInEvent
    | AirlockOutEvent
    | HandoffResumeAuthorizedEvent
    | HandoffResumeDecidedEvent
    | HandoffResumeBlockedEvent
    | GuardCanaryReviewedEvent
    | AdversarialValidationEvent
    | RedReceiptEmittedEvent
    | RedCommitReceiptEmittedEvent
    | FoundationGrandfatheredEvent
    | SectionOwnershipGenesisEvent
    | UnownedRatchetUpdatedEvent
    | SectionOwnershipUnownedEvent
    | SectionOwnershipReanchoredEvent
    | SessionExitBookmarkSkippedEvent
    | SurfaceWeightRecalibratedEvent
    | ReportPublishedEvent
    | OutcomeTransitionedEvent
    | CatalogReqAdmittedEvent
    | CatalogEditedEvent
    | RepairReqStartedEvent
    | RepairReqStartAcceptedEvent
    | OutcomeSpecificationApprovedEvent
    | AdrEditionApprovedEvent
    | AdrRetiredEvent
    | ReqProofRecordedEvent
    | WorkPackageTransitionedEvent
    | WorkPackageChangedEvent
    | WorkPackageIssueClosedEvent
    | WorkPackageDispatchedEvent
    | DispatchClaimedEvent
    | DispatchEndedEvent
    | DispatchVoidedEvent
    | WorkPackageBlockedEvent
    | WorkPackageUnblockedEvent
    | OrderTransitionedEvent
    | TagIssuedEvent
    | TagHungEvent
    | TagClearanceAuthorizedEvent
    | TagClearedEvent
    | EntryBookedEvent
    | DiscrepancyRecordedEvent
    | DiscrepancyClearedEvent,
    Field(discriminator="event"),
]

_typed_event_adapter: TypeAdapter[TypedLedgerEvent] = TypeAdapter(TypedLedgerEvent)


def parse_typed_event(data: dict[str, Any]) -> TypedLedgerEvent:
    """Parse a raw dict into a typed event model via discriminated union."""
    return _typed_event_adapter.validate_python(data)
