"""Cross-validation tests: Pydantic models <-> JSON schemas never drift.

@covers ADR-0.15.0  OBPI-0.15.0-04 schema-generation-unification
@covers ADR-0.17.0  OBPI-0.17.0-04 json-schemas-and-validation
"""

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any, ClassVar, Literal, get_args, get_origin, override

from pydantic import BaseModel, ValidationError

from gzkit.events import (
    DISPATCH_ID_PATTERN,
    AcceptanceRecordedEvent,
    AdrAnnotatedEvent,
    AdrCreatedEvent,
    AdrEditionApprovedEvent,
    AdrEvalCompletedEvent,
    AdrEvaluationEvent,
    AdrRetiredEvent,
    AdversarialValidationEvent,
    AgentSyncCompletedEvent,
    AirlockInEvent,
    AirlockOutEvent,
    ArtifactEditedEvent,
    ArtifactRenamedEvent,
    AttestedEvent,
    AuditGeneratedEvent,
    AuditReceiptEmittedEvent,
    BlockedByEvent,
    BlocksEvent,
    BriefReconciledEvent,
    BriefReconcileDriftDetectedEvent,
    BriefReconcileDriftOverriddenEvent,
    CatalogEditedEvent,
    CatalogFileSavedEvent,
    CatalogFileSavingEvent,
    CatalogReqAdmittedEvent,
    CatalogWriteFinishedEvent,
    ChoreDecommissionProcessedEvent,
    CloseoutInitiatedEvent,
    CompositionCandidateEmittedEvent,
    CompositionDriftDetectedEvent,
    CompositionRenderedEvent,
    ConstitutionCreatedEvent,
    CorpusEntryAppendedEvent,
    CorpusEntryRetiredEvent,
    CorpusRetirementReconciledEvent,
    DiscoveredFromEvent,
    DiscrepancyClearedEvent,
    DiscrepancyRecordedEvent,
    DispatchClaimedEvent,
    DispatchEndedEvent,
    DispatchVoidedEvent,
    DistributionBaselineRegeneratedEvent,
    EnforcementClaimVerifiedEvent,
    EntryBookedEvent,
    FoundationGrandfatheredEvent,
    GateCheckedEvent,
    GuardCanaryReviewedEvent,
    HandoffResumeAuthorizedEvent,
    HandoffResumeBlockedEvent,
    HandoffResumeDecidedEvent,
    InsightRecordedEvent,
    IntrinsicComplexityAttestationEvent,
    LedgerEventCorrectedEvent,
    LegacyUnitWithdrawnEvent,
    LifecycleTransitionEvent,
    MxContractAmendedEvent,
    MxMarkerRepairedEvent,
    MxSessionBoundEvent,
    MxSessionClosedEvent,
    MxSessionLeaseExpiredEvent,
    MxSessionLeaseRenewedEvent,
    MxSessionOpenedEvent,
    ObpiBlockedOnOperatorEvent,
    ObpiCompletionRepudiatedEvent,
    ObpiCompletionUncoveredAcceptEvent,
    ObpiCreatedEvent,
    ObpiLockClaimedEvent,
    ObpiLockLeaseExpiredEvent,
    ObpiLockReleasedEvent,
    ObpiLockTtlWarningEvent,
    ObpiParkedEvent,
    ObpiReceiptEmittedEvent,
    ObpiSupersededEvent,
    ObpiUnblockedEvent,
    ObpiUnparkedEvent,
    ObpiWithdrawnEvent,
    OrderTransitionedEvent,
    OutcomeSpecificationApprovedEvent,
    OutcomeTransitionedEvent,
    PatchReleaseEvent,
    PipelineLaunchedEvent,
    PipelineMarkerPurgedEvent,
    PipelineStageTransitionEvent,
    PrdCreatedEvent,
    ProjectInitEvent,
    RedCommitReceiptEmittedEvent,
    RedReceiptEmittedEvent,
    RenditionAdvisorVerdictEvent,
    RenditionCommittedEvent,
    RenditionLandedEvent,
    RepairReqStartAcceptedEvent,
    RepairReqStartedEvent,
    ReportPublishedEvent,
    ReqProofRecordedEvent,
    SectionOwnershipGenesisEvent,
    SectionOwnershipReanchoredEvent,
    SectionOwnershipUnownedEvent,
    SecurityFloorOverriddenEvent,
    SessionExitBookmarkSkippedEvent,
    Stage2DispatchRecordedEvent,
    Stage2SingleDriverDeclaredEvent,
    SurfaceWeightRecalibratedEvent,
    TagClearanceAuthorizedEvent,
    TagClearedEvent,
    TagHungEvent,
    TagIssuedEvent,
    TaskBlockedEvent,
    TaskCompletedEvent,
    TaskEscalatedEvent,
    TaskStartedEvent,
    TypedLedgerEvent,
    UnownedRatchetUpdatedEvent,
    ValidatesEvent,
    WorkPackageBlockedEvent,
    WorkPackageChangedEvent,
    WorkPackageDispatchedEvent,
    WorkPackageIssueClosedEvent,
    WorkPackageTransitionedEvent,
    WorkPackageUnblockedEvent,
    parse_typed_event,
)
from gzkit.ledger import ledger_row, pipeline_stage_transition_event
from gzkit.models.frontmatter import (
    AdrFrontmatter,
    ObpiFrontmatter,
    PrdFrontmatter,
)
from gzkit.pipeline_stage_fence import CANONICAL_STAGES
from gzkit.schemas import get_schema_path, load_schema
from gzkit.traceability import covers
from gzkit.validate_pkg.ledger_check import validate_ledger

# ---------------------------------------------------------------------------
# Helper: extract Pydantic model's required field names (no defaults)
# ---------------------------------------------------------------------------


def _pydantic_required_fields(model: type[BaseModel]) -> set[str]:
    """Return field names that are required (no default) in a Pydantic model."""
    required = set()
    for name, field_info in model.model_fields.items():
        if field_info.is_required():
            required.add(name)
    return required


def _pydantic_field_pattern(model: type[BaseModel], field: str) -> str | None:
    """Return the regex pattern constraint on a Pydantic field, if any."""
    field_info = model.model_fields.get(field)
    if field_info is None:
        return None
    for meta in field_info.metadata:
        if hasattr(meta, "pattern"):
            return meta.pattern
    return None


def _pydantic_field_max_length(model: type[BaseModel], field: str) -> int | None:
    """Return the max_length constraint on a Pydantic field, if any."""
    field_info = model.model_fields.get(field)
    if field_info is None:
        return None
    for meta in field_info.metadata:
        if hasattr(meta, "max_length"):
            return meta.max_length
    return None


def _pydantic_literal_values(model: type[BaseModel], field: str) -> set[str] | None:
    """Return the set of Literal values for a field, or None if not Literal."""
    field_info = model.model_fields.get(field)
    if field_info is None:
        return None
    annotation = field_info.annotation
    if get_origin(annotation) is Literal:
        return set(get_args(annotation))
    return None


# ---------------------------------------------------------------------------
# Frontmatter model <-> schema cross-validation
# ---------------------------------------------------------------------------


class TestFrontmatterSchemaAlignment(unittest.TestCase):
    """Verify Pydantic frontmatter models match their JSON schemas."""

    def _check_required_fields(
        self,
        model: type[BaseModel],
        schema_name: str,
    ) -> None:
        """Required fields in schema <= required fields in model."""
        schema = load_schema(schema_name)
        fm_schema = schema.get("properties", {}).get("frontmatter", {})
        schema_required = set(fm_schema.get("required", []))
        model_required = _pydantic_required_fields(model)
        # schema_ -> schema mapping: model uses 'schema_' for 'schema' key
        normalized_model = {f.rstrip("_") for f in model_required}
        missing = schema_required - normalized_model
        self.assertFalse(
            missing,
            f"{model.__name__} is missing schema-required fields: {missing}",
        )

    def _check_enum_fields(
        self,
        model: type[BaseModel],
        schema_name: str,
    ) -> None:
        """Enum constraints in schema match Literal values in model."""
        schema = load_schema(schema_name)
        fm_fields = schema.get("properties", {}).get("frontmatter", {}).get("properties", {})
        for field_name, field_schema in fm_fields.items():
            if "enum" not in field_schema:
                continue
            schema_enum = set(field_schema["enum"])
            model_literals = _pydantic_literal_values(model, field_name)
            if model_literals is None:
                continue  # Field may use str (e.g., 'parent') without enum
            self.assertEqual(
                schema_enum,
                model_literals,
                f"{model.__name__}.{field_name} Literal values diverge from schema enum",
            )

    def _check_pattern_fields(
        self,
        model: type[BaseModel],
        schema_name: str,
    ) -> None:
        """Pattern constraints in schema match pattern metadata in model."""
        schema = load_schema(schema_name)
        fm_fields = schema.get("properties", {}).get("frontmatter", {}).get("properties", {})
        for field_name, field_schema in fm_fields.items():
            if "pattern" not in field_schema:
                continue
            schema_pattern = field_schema["pattern"]
            model_pattern = _pydantic_field_pattern(model, field_name)
            if model_pattern is None:
                continue
            self.assertEqual(
                schema_pattern,
                model_pattern,
                f"{model.__name__}.{field_name} pattern diverges from schema",
            )

    # -- ADR --

    @covers("REQ-0.15.0-01-02")
    @covers("REQ-0.0.17-01-02")
    @covers("REQ-0.0.17-01-04")
    def test_adr_required_fields_match(self) -> None:
        self._check_required_fields(AdrFrontmatter, "adr")
        # REQ-0.0.17-01-02 / REQ-0.0.17-01-04: kind MUST be in the schema's
        # required set, and the helper above MUST have asserted on it.
        schema = load_schema("adr")
        schema_required = schema.get("properties", {}).get("frontmatter", {}).get("required", [])
        self.assertIn("kind", schema_required)

    @covers("REQ-0.0.17-01-01")
    @covers("REQ-0.0.17-01-04")
    def test_adr_enum_values_match(self) -> None:
        self._check_enum_fields(AdrFrontmatter, "adr")
        # REQ-0.0.17-01-01 / REQ-0.0.17-01-04: the kind enum MUST be present in
        # the schema and the helper above MUST have asserted its Literal match.
        schema = load_schema("adr")
        kind_schema = (
            schema.get("properties", {}).get("frontmatter", {}).get("properties", {}).get("kind")
        )
        self.assertIsNotNone(kind_schema, "schema is missing 'kind' property")
        assert kind_schema is not None
        self.assertEqual(set(kind_schema.get("enum", [])), {"foundation", "feature"})
        self.assertIn("description", kind_schema)
        self.assertTrue(kind_schema["description"].strip(), "kind description must be non-empty")

    def test_adr_pattern_constraints_match(self) -> None:
        self._check_pattern_fields(AdrFrontmatter, "adr")

    # -- OBPI --

    def test_obpi_required_fields_match(self) -> None:
        self._check_required_fields(ObpiFrontmatter, "obpi")

    def test_obpi_enum_values_match(self) -> None:
        self._check_enum_fields(ObpiFrontmatter, "obpi")

    def test_obpi_pattern_constraints_match(self) -> None:
        self._check_pattern_fields(ObpiFrontmatter, "obpi")

    # -- PRD --

    def test_prd_required_fields_match(self) -> None:
        self._check_required_fields(PrdFrontmatter, "prd")

    def test_prd_enum_values_match(self) -> None:
        self._check_enum_fields(PrdFrontmatter, "prd")

    def test_prd_pattern_constraints_match(self) -> None:
        self._check_pattern_fields(PrdFrontmatter, "prd")


# ---------------------------------------------------------------------------
# Ledger event model <-> ledger.json cross-validation
# ---------------------------------------------------------------------------

# Maps ledger.json event names -> typed event model classes
_EVENT_MODELS: dict[str, type[BaseModel]] = {
    "acceptance_recorded": AcceptanceRecordedEvent,
    "project_init": ProjectInitEvent,
    "prd_created": PrdCreatedEvent,
    "constitution_created": ConstitutionCreatedEvent,
    "obpi_created": ObpiCreatedEvent,
    "adr_created": AdrCreatedEvent,
    "artifact_edited": ArtifactEditedEvent,
    "attested": AttestedEvent,
    "gate_checked": GateCheckedEvent,
    "closeout_initiated": CloseoutInitiatedEvent,
    "audit_receipt_emitted": AuditReceiptEmittedEvent,
    "obpi_receipt_emitted": ObpiReceiptEmittedEvent,
    "artifact_renamed": ArtifactRenamedEvent,
    "adr_annotated": AdrAnnotatedEvent,
    "lifecycle_transition": LifecycleTransitionEvent,
    "agent_sync_completed": AgentSyncCompletedEvent,
    "distribution_baseline_regenerated": DistributionBaselineRegeneratedEvent,
    "adr_eval_completed": AdrEvalCompletedEvent,
    "adr-evaluation": AdrEvaluationEvent,
    "audit_generated": AuditGeneratedEvent,
    "obpi_lock_claimed": ObpiLockClaimedEvent,
    "obpi_lock_released": ObpiLockReleasedEvent,
    "obpi_lock_lease_expired": ObpiLockLeaseExpiredEvent,
    "obpi_lock_ttl_warning": ObpiLockTtlWarningEvent,
    "obpi_withdrawn": ObpiWithdrawnEvent,
    "legacy_unit_withdrawn": LegacyUnitWithdrawnEvent,
    "obpi_superseded": ObpiSupersededEvent,
    "obpi_completion_repudiated": ObpiCompletionRepudiatedEvent,
    "ledger_event_corrected": LedgerEventCorrectedEvent,
    "security_floor_overridden": SecurityFloorOverriddenEvent,
    "obpi_completion_uncovered_accept": ObpiCompletionUncoveredAcceptEvent,
    "patch-release": PatchReleaseEvent,
    "pipeline_marker_purged": PipelineMarkerPurgedEvent,
    "pipeline_launched": PipelineLaunchedEvent,
    # One recorded boundary of a pipeline run: the Layer-2 source a deleted
    # marker is rebuilt from (OBPI-0.35.0-15 Requirement 18, GHI #1172)
    "pipeline_stage_transition": PipelineStageTransitionEvent,
    "intrinsic-complexity-attestation": IntrinsicComplexityAttestationEvent,
    "task_started": TaskStartedEvent,
    "task_completed": TaskCompletedEvent,
    "task_blocked": TaskBlockedEvent,
    "task_escalated": TaskEscalatedEvent,
    "composition_rendered": CompositionRenderedEvent,
    "composition_drift_detected": CompositionDriftDetectedEvent,
    "chore_decommission_processed": ChoreDecommissionProcessedEvent,
    "corpus_entry_appended": CorpusEntryAppendedEvent,
    "corpus_entry_retired": CorpusEntryRetiredEvent,
    # After-the-fact witness for a tombstone that bypassed `gz content retire`
    # (GHI #885) or survived a partial write (GHI #878)
    "corpus_retirement_reconciled": CorpusRetirementReconciledEvent,
    "composition_candidate_emitted": CompositionCandidateEmittedEvent,
    "rendition_committed": RenditionCommittedEvent,
    # One corpus attestation over N consumers, with the full target/hash
    # manifest (OBPI-0.35.0-07, ADR-0.35.0 Decision 6)
    "rendition_landed": RenditionLandedEvent,
    "rendition_advisor_verdict": RenditionAdvisorVerdictEvent,
    "brief_reconciled": BriefReconciledEvent,
    "brief_reconcile_drift_detected": BriefReconcileDriftDetectedEvent,
    "brief_reconcile_drift_overridden": BriefReconcileDriftOverriddenEvent,
    "enforcement_claim_verified": EnforcementClaimVerifiedEvent,
    "mx_session_opened": MxSessionOpenedEvent,
    "mx_session_closed": MxSessionClosedEvent,
    "mx_session_bound": MxSessionBoundEvent,
    "mx_session_lease_expired": MxSessionLeaseExpiredEvent,
    "mx_session_lease_renewed": MxSessionLeaseRenewedEvent,
    "mx_marker_repaired": MxMarkerRepairedEvent,
    "insight_recorded": InsightRecordedEvent,
    "mx_contract_amended": MxContractAmendedEvent,
    # Work-domain L2 edge events (ADR-0.32.0, OBPI-06)
    "blocks": BlocksEvent,
    "blocked_by": BlockedByEvent,
    "discovered_from": DiscoveredFromEvent,
    "validates": ValidatesEvent,
    # Airlock L2 edge events (ADR-0.33.0, OBPI-01)
    "adversarial_validation": AdversarialValidationEvent,
    "airlock_in": AirlockInEvent,
    "airlock_out": AirlockOutEvent,
    # Base-tree RED falsifiability witness (GHI #642)
    "red_receipt_emitted": RedReceiptEmittedEvent,
    "red_commit_receipt_emitted": RedCommitReceiptEmittedEvent,
    # Operator ruling lifting the handoff resume gate (GHI #574)
    "handoff_resume_authorized": HandoffResumeAuthorizedEvent,
    # Successor carrying a transit decision rather than a consent boolean (GHI #757)
    "handoff_resume_decided": HandoffResumeDecidedEvent,
    "handoff_resume_blocked": HandoffResumeBlockedEvent,
    # The operator's review of one guard canary (GHI #1161)
    "guard_canary_reviewed": GuardCanaryReviewedEvent,
    "session_exit_bookmark_skipped": SessionExitBookmarkSkippedEvent,
    # Surface-weight band/floor recalibration witness (ADR-0.0.33 AP#3, GHI #791)
    "surface_weight_recalibrated": SurfaceWeightRecalibratedEvent,
    "report_published": ReportPublishedEvent,
    # The requirements catalog's Layer-2 records (RP-0003)
    "outcome_transitioned": OutcomeTransitionedEvent,
    "catalog_req_admitted": CatalogReqAdmittedEvent,
    "catalog_edited": CatalogEditedEvent,
    "catalog_write_finished": CatalogWriteFinishedEvent,
    "catalog_file_saving": CatalogFileSavingEvent,
    "catalog_file_saved": CatalogFileSavedEvent,
    "repair_req_started": RepairReqStartedEvent,
    "repair_req_start_accepted": RepairReqStartAcceptedEvent,
    "outcome_specification_approved": OutcomeSpecificationApprovedEvent,
    "adr_edition_approved": AdrEditionApprovedEvent,
    "adr_retired": AdrRetiredEvent,
    "req_proof_recorded": ReqProofRecordedEvent,
    # The work-package lifecycle and change ladder (RP-0005)
    "work_package_transitioned": WorkPackageTransitionedEvent,
    "work_package_changed": WorkPackageChangedEvent,
    # An issue closed against its repair package (RP-0005)
    "work_package_issue_closed": WorkPackageIssueClosedEvent,
    "work_package_dispatched": WorkPackageDispatchedEvent,
    "dispatch_claimed": DispatchClaimedEvent,
    "dispatch_ended": DispatchEndedEvent,
    "dispatch_voided": DispatchVoidedEvent,
    "work_package_blocked": WorkPackageBlockedEvent,
    "work_package_unblocked": WorkPackageUnblockedEvent,
    # An order's lifecycle
    "order_transitioned": OrderTransitionedEvent,
    # The tag-out log's issue
    "tag_issued": TagIssuedEvent,
    # The tag-out log's hang
    "tag_hung": TagHungEvent,
    # The tag-out log's clearance authorized
    "tag_clearance_authorized": TagClearanceAuthorizedEvent,
    # The tag-out log's clear
    "tag_cleared": TagClearedEvent,
    # The maintenance record's entry
    "entry_booked": EntryBookedEvent,
    # The list of discrepancies' line and its clear
    "discrepancy_recorded": DiscrepancyRecordedEvent,
    "discrepancy_cleared": DiscrepancyClearedEvent,
    # Reversible retirement of OBPIs whose parent ADR demoted to pool (GHI #584)
    "obpi_parked": ObpiParkedEvent,
    "obpi_blocked_on_operator": ObpiBlockedOnOperatorEvent,
    "obpi_unblocked": ObpiUnblockedEvent,
    "stage2_dispatch_recorded": Stage2DispatchRecordedEvent,
    "stage2_single_driver_declared": Stage2SingleDriverDeclaredEvent,
    # Section-ownership declaration and the decrease-only unowned-byte
    # ratchet (OBPI-0.35.0-04). Genesis is a witnessed ledger STATE, never
    # a self-coherent declaration shape an attacker can recompute.
    "section_ownership_genesis": SectionOwnershipGenesisEvent,
    "unowned_ratchet_updated": UnownedRatchetUpdatedEvent,
    "section_ownership_unowned": SectionOwnershipUnownedEvent,
    # The CHAINED successor to genesis: genesis is a surface's FIRST ownership
    # event only, so a legitimate floor migration lands here instead of minting
    # a second day-one (Step-4b round-4 CRITICAL finding).
    "section_ownership_reanchored": SectionOwnershipReanchoredEvent,
    "obpi_unparked": ObpiUnparkedEvent,
    # Foundation Sunset terminality witness (ADR-0.34.0, OBPI-04)
    "foundation_grandfathered": FoundationGrandfatheredEvent,
}

# Base fields present on _EventBase -- not event-specific
_BASE_FIELDS = {"schema_", "event", "id", "ts", "parent"}


def _union_members() -> tuple[type[BaseModel], ...]:
    """Return the concrete model classes inside the `TypedLedgerEvent` union."""
    import typing

    from gzkit.events import TypedLedgerEvent

    args = typing.get_args(TypedLedgerEvent)
    # Annotated[A | B | ..., Field(discriminator=...)] -> unwrap the Annotated payload
    if args and typing.get_args(args[0]):
        args = typing.get_args(args[0])
    return tuple(a for a in args if isinstance(a, type))


def _union_model_names() -> set[str]:
    return {cls.__name__ for cls in _union_members()}


def _union_event_tags() -> set[str]:
    """Return the `event` discriminator literal each union member is tagged with."""
    import typing

    tags: set[str] = set()
    for cls in _union_members():
        field = cls.model_fields.get("event")
        if field is None:
            continue
        # The discriminator is carried as `Literal["name"]`, not as a default.
        tags.update(a for a in typing.get_args(field.annotation) if isinstance(a, str))
        if isinstance(field.default, str):
            tags.add(field.default)
    return tags


class TestLedgerSchemaAlignment(unittest.TestCase):
    """Verify typed event models match ledger.json event definitions."""

    @override
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.schema = load_schema("ledger")
        cls.event_rules = cls.schema.get("events", {})

    @covers("REQ-0.15.0-01-04")
    def test_all_schema_events_have_models(self) -> None:
        """Every event type in ledger.json has a corresponding Pydantic model."""
        schema_events = set(self.event_rules.keys())
        model_events = set(_EVENT_MODELS.keys())
        missing = schema_events - model_events
        self.assertFalse(
            missing,
            f"ledger.json events without Pydantic models: {missing}",
        )

    def test_all_models_have_schema_events(self) -> None:
        """Every event model maps to an event type in ledger.json."""
        schema_events = set(self.event_rules.keys())
        model_events = set(_EVENT_MODELS.keys())
        extra = model_events - schema_events
        self.assertFalse(
            extra,
            f"Pydantic event models without ledger.json entries: {extra}",
        )

    def test_required_fields_per_event(self) -> None:
        """Schema-required fields for each event <= model fields (required or base)."""
        for event_name, rules in self.event_rules.items():
            model_cls = _EVENT_MODELS.get(event_name)
            if model_cls is None:
                continue
            schema_required = set(rules.get("required", []))
            # All model fields (including base) -- normalize schema_ -> schema
            all_fields = {f.rstrip("_") for f in model_cls.model_fields}
            missing = schema_required - all_fields
            with self.subTest(event=event_name):
                self.assertFalse(
                    missing,
                    f"{model_cls.__name__} missing required fields: {missing}",
                )

    def test_schema_event_properties_present_on_model(self) -> None:
        """All properties declared in ledger.json exist as model fields."""
        for event_name, rules in self.event_rules.items():
            model_cls = _EVENT_MODELS.get(event_name)
            if model_cls is None:
                continue
            schema_props = set(rules.get("properties", {}).keys())
            # Include base fields -- some events reuse 'parent' as event-specific
            all_model_fields = {f.rstrip("_") for f in model_cls.model_fields}
            missing = schema_props - all_model_fields
            with self.subTest(event=event_name):
                self.assertFalse(
                    missing,
                    f"{model_cls.__name__} missing schema properties: {missing}",
                )

    def test_every_schema_event_is_a_member_of_the_typed_union(self) -> None:
        """The PRODUCTION union — not the hand-maintained map above — must cover the schema.

        `_EVENT_MODELS` is authored by hand in this test module, so
        `test_all_schema_events_have_models` witnesses the map rather than the read
        path. Measured under GHI #877: the map carried all 74 schema events and passed,
        while `TypedLedgerEvent` carried 72. `SessionExitBookmarkSkippedEvent` and
        `SurfaceWeightRecalibratedEvent` were authored, exported and registered in the
        map, and simply never added to the union — so 99 committed rows had no typed
        reader while every alignment test stayed green.

        This asserts against `typing.get_args(TypedLedgerEvent)` so a model can never
        again be authored-but-unwired.
        """
        self.assertEqual(
            set(self.event_rules) - _union_event_tags(),
            set(),
            "ledger.json declares events the TypedLedgerEvent union cannot discriminate",
        )

    def test_the_hand_maintained_map_agrees_with_the_typed_union(self) -> None:
        """The map and the union must name the same models, in both directions.

        Either direction of drift is a defect: a model in the map but not the union is
        the #877 shape (alignment tests pass, the read path is blind); a model in the
        union but not the map means the alignment assertions above silently skip it.
        """
        map_models = {cls.__name__ for cls in _EVENT_MODELS.values()}
        union_models = _union_model_names()
        self.assertEqual(
            (map_models - union_models, union_models - map_models),
            (set(), set()),
            "_EVENT_MODELS and TypedLedgerEvent disagree about which models exist",
        )

    @covers("REQ-0.15.0-01-01")
    def test_base_required_fields(self) -> None:
        """Top-level required fields (schema, event, id, ts) present on all models."""
        base_required = set(self.schema.get("required", []))
        for event_name, model_cls in _EVENT_MODELS.items():
            all_fields = set(model_cls.model_fields.keys())
            # Normalize schema_ -> schema
            normalized = {f.rstrip("_") for f in all_fields}
            missing = base_required - normalized
            with self.subTest(event=event_name):
                self.assertFalse(
                    missing,
                    f"{model_cls.__name__} missing base required fields: {missing}",
                )


def _live_event_discriminators() -> set[str]:
    """Introspect the LIVE ``TypedLedgerEvent`` discriminator registry.

    Read off the discriminated union itself rather than a hand-kept list, so a
    type that is declared everywhere EXCEPT the union cannot read as registered.

    Returns:
        The set of event names the live ``TypedLedgerEvent`` union discriminates.

    """
    union, _field = get_args(TypedLedgerEvent)
    return {get_args(member.model_fields["event"].annotation)[0] for member in get_args(union)}


def _live_union_member(tag: str) -> type[BaseModel] | None:
    """Return the ``TypedLedgerEvent`` member discriminated by ``tag``, if any.

    Read off the live union for the reason `_live_event_discriminators` gives: a
    model that is authored and exported but never wired into the union has no
    typed reader, so it is the union's member that the contract is asserted on.

    Returns:
        The union member whose ``event`` literal includes *tag*, or None when no member does.

    """
    union, _field = get_args(TypedLedgerEvent)
    for member in get_args(union):
        if tag in get_args(member.model_fields["event"].annotation):
            return member
    return None


class TestSectionOwnershipReanchoredRegistration(unittest.TestCase):
    """``section_ownership_reanchored`` -- the CHAINED re-anchor (OBPI-0.35.0-04).

    A re-anchor carries a legitimate migration of a surface's ratchet floor
    without minting a second ``section_ownership_genesis``. Genesis is a
    surface's FIRST ownership event and nothing else, because a LATE genesis row
    is a fresh "day one" that resets the floor -- the Step-4b round-4 finding.
    The re-anchor must therefore be distinguishable from genesis by SHAPE, not
    by convention: it states what it re-anchors FROM, WHICH event it re-anchors,
    and WHY.
    """

    _GENESIS_SHAPED_PAYLOAD = {
        "schema": "gzkit.ledger.v1",
        "event": "section_ownership_reanchored",
        "id": "section-ownership-reanchored-agents-md",
        "ts": "2026-09-03T00:00:00+00:00",
        "surface": "AGENTS.md",
        "new_unowned_byte_floor": 10182,
    }

    _CHAINED_PAYLOAD = {
        "schema": "gzkit.ledger.v1",
        "event": "section_ownership_reanchored",
        "id": "section-ownership-reanchored-agents-md",
        "ts": "2026-09-03T00:00:00+00:00",
        "surface": "AGENTS.md",
        "prior_unowned_byte_floor": 8637,
        "new_unowned_byte_floor": 8637,
        "predecessor_event_id": "section-ownership-genesis-agents-md",
        "reason": "sections_digest field added mid-flight",
    }

    def test_sections_digest_is_carried_but_never_required(self) -> None:
        """The ledger is append-only, so the digest is nullable on both surfaces.

        Genesis got exactly this treatment: rows minted before the field
        existed must still parse, and the loader — not the schema — is where a
        witness lacking a digest is refused. The re-anchor inherits that split
        rather than inventing a stricter on-disk contract the loader would then
        have to soften.
        """
        rules = load_schema("ledger")["events"]["section_ownership_reanchored"]
        self.assertEqual(
            rules.get("properties", {}).get("sections_digest", {}).get("type"),
            ["string", "null"],
            "a re-anchor witnesses a section map, so it must be able to carry that map's digest",
        )
        self.assertNotIn(
            "sections_digest",
            rules.get("required", ()),
            "requiring the digest on disk would refuse append-only rows minted "
            "before the field existed — the enforcement point is the loader",
        )
        parsed = parse_typed_event(dict(self._CHAINED_PAYLOAD) | {"sections_digest": "abc123"})
        self.assertIsInstance(parsed, SectionOwnershipReanchoredEvent)
        assert isinstance(parsed, SectionOwnershipReanchoredEvent)
        self.assertEqual(
            parsed.sections_digest,
            "abc123",
            "the digest must round-trip through the typed model, not merely be "
            "tolerated by the schema",
        )

    def test_ledger_schema_declares_the_same_chain_the_model_requires(self) -> None:
        """`gz validate --ledger` reads the JSON schema, never the model.

        A chain the model enforces and the schema does not is a chain an
        on-disk row can omit while the ledger validator still reads green.
        """
        rules = load_schema("ledger").get("events", {}).get("section_ownership_reanchored", {})
        self.assertEqual(
            set(rules.get("required", ())),
            {
                "surface",
                "prior_unowned_byte_floor",
                "new_unowned_byte_floor",
                "predecessor_event_id",
                "reason",
            },
            "the on-disk contract must demand the same three chain fields as "
            "the model, or a genesis-shaped re-anchor row validates on the "
            "ledger path",
        )

    def test_model_refuses_a_genesis_shaped_payload(self) -> None:
        """A re-anchor stating no chain IS a second day-one, so it is refused."""
        with self.assertRaises(ValidationError) as caught:
            parse_typed_event(dict(self._GENESIS_SHAPED_PAYLOAD))
        missing = {
            error["loc"][-1] for error in caught.exception.errors() if error["type"] == "missing"
        }
        self.assertEqual(
            missing,
            {"prior_unowned_byte_floor", "predecessor_event_id", "reason"},
            "the chain is what separates a re-anchor from a fresh genesis: it "
            "must state the floor it moves FROM, the ownership event it "
            "re-anchors, and the reason the migration was legitimate",
        )

    def test_discriminator_is_registered_in_the_live_typed_union(self) -> None:
        self.assertIn(
            "section_ownership_reanchored",
            _live_event_discriminators(),
            "a re-anchor must be its OWN ledger event type -- reusing "
            "section_ownership_genesis to carry a migration is exactly the "
            "late-genesis floor reset this type exists to make unnecessary",
        )


class TestUnownedRatchetUpdatedOwningArm(unittest.TestCase):
    """``unowned_ratchet_updated`` carries the owning transition's evidence (GHI #974).

    The owning move -- a section becoming ``corpus-owned`` -- is the
    decrease-or-equal move this type already witnesses, so it is recorded under
    it rather than under a new type the real ledger has never fired. What
    separates an owning row from `record_unowned_total`'s map-invariant row is
    the section, the predecessor link, the attestation and the coverage
    evidence, all additive and all optional on the model: a row minted before
    they existed still parses, and the loader -- never the schema -- is what
    holds a map-changing row to its attestation.
    """

    _OWNING_PAYLOAD = {
        "schema": "gzkit.ledger.v1",
        "event": "unowned_ratchet_updated",
        "id": "unowned-ratchet-updated-Doc.md-owned-alpha-section-abcd",
        "ts": "2026-09-07T00:00:00+00:00",
        "surface": "Doc.md",
        "section": "alpha-section",
        "sections_digest": "0123456789abcdef0123456789abcdef",
        "prior_unowned_byte_floor": 83,
        "new_unowned_byte_floor": 26,
        "predecessor_event_id": "section-ownership-genesis-Doc.md-own",
        "attestor": "g0",
        "reason": "corpus carries every line",
        "covering_entry_ids": ["corpus-alpha-section-00", "corpus-alpha-section-01"],
        "covered_lines": 2,
        "body_lines": 2,
    }

    def test_the_model_accepts_an_owning_row_and_exposes_its_evidence(self) -> None:
        event = parse_typed_event(dict(self._OWNING_PAYLOAD))
        self.assertEqual(event.extra["section"], "alpha-section")
        self.assertEqual(
            event.extra["covering_entry_ids"],
            ["corpus-alpha-section-00", "corpus-alpha-section-01"],
        )
        self.assertEqual(
            event.extra["predecessor_event_id"], "section-ownership-genesis-Doc.md-own"
        )

    def test_the_model_still_accepts_a_map_invariant_row(self) -> None:
        payload = {
            k: v
            for k, v in self._OWNING_PAYLOAD.items()
            if k
            not in {
                "section",
                "predecessor_event_id",
                "attestor",
                "reason",
                "covering_entry_ids",
                "covered_lines",
                "body_lines",
            }
        }
        event = parse_typed_event(payload)
        self.assertNotIn("section", event.extra)

    def test_the_schema_types_the_dispatch_record_fields(self) -> None:
        """The dispatch id and intended root are typed on disk,
        nullable and not required, since rows booked before the ruling lack them."""
        entry = load_schema("ledger")["events"]["work_package_dispatched"]
        for field in ("dispatch_id", "intended_root"):
            with self.subTest(field=field):
                self.assertEqual(entry["properties"][field]["type"], ["string", "null"])
                self.assertNotIn(field, entry["required"])
        self.assertEqual(entry["properties"]["dispatch_id"]["pattern"], f"^{DISPATCH_ID_PATTERN}$")

    def test_the_schema_declares_every_owning_field_the_model_carries(self) -> None:
        """A field the model carries and the schema does not is a field the
        ledger validator never types -- the on-disk contract must name them."""
        rules = load_schema("ledger")["events"]["unowned_ratchet_updated"]["properties"]
        for field in (
            "section",
            "predecessor_event_id",
            "attestor",
            "reason",
            "covering_entry_ids",
            "covered_lines",
            "body_lines",
        ):
            with self.subTest(field=field):
                self.assertIn(field, rules)
        # Nullable on the schema exactly as on the model: absent on a map-invariant
        # row, so the reader-parity fence reads both sides the same way.
        self.assertEqual(rules["covering_entry_ids"]["type"], ["array", "null"])
        self.assertEqual(rules["section"]["type"], ["string", "null"])
        self.assertEqual(
            set(load_schema("ledger")["events"]["unowned_ratchet_updated"]["required"]),
            {"surface", "prior_unowned_byte_floor", "new_unowned_byte_floor"},
            "the owning fields are ADDITIVE; the map-invariant producer owes none of them",
        )


class TestPipelineStageTransitionRegistration(unittest.TestCase):
    """``pipeline_stage_transition`` -- one recorded boundary of a run (OBPI-0.35.0-15).

    Requirement 18 makes each boundary a pipeline run crosses a ledger event, so
    a deleted marker can be rebuilt from Layer 2. The event is that Layer-2
    source, and it is only as good as its vocabulary: a stage the fence does not
    know, written to the ledger, is a stage ``gz state --repair`` would then
    write back into a marker.
    """

    _TAG = "pipeline_stage_transition"

    #: The four positions GHI #1172 puts in scope (OBPI-0.35.0-15 Requirement 2):
    #: the Stage 2 task, the Stage 3 phase, the Stage 4 round, the Stage 5 step.
    _POSITION_KINDS = ("task", "phase", "round", "step")

    _BOUNDARY_PAYLOAD = {
        "schema": "gzkit.ledger.v1",
        "event": "pipeline_stage_transition",
        "id": "OBPI-0.35.0-15-pipeline-run-position",
        "ts": "2026-10-11T00:00:00+00:00",
        "parent": "ADR-0.35.0-canon-entry-corpus-landing",
        "stage": "verify",
        "position_kind": "phase",
        "position_label": "verification-failed",
        "boundary": "gz obpi pipeline",
    }

    def _model(self) -> type[BaseModel]:
        model = _live_union_member(self._TAG)
        self.assertIsNotNone(
            model,
            f"{self._TAG} has no member in the live TypedLedgerEvent union, so a "
            "recorded boundary would have no typed reader",
        )
        assert model is not None
        return model

    def test_stage_literal_is_the_fence_canonical_stage_tuple(self) -> None:
        """The stages an event may carry are the fence's, in the fence's order.

        Requirement 2 names ``pipeline_stage_fence.CANONICAL_STAGES`` as the
        authority and Requirement 3 forbids a position inside a stage from
        becoming a stage value. A ``Literal`` cannot import a tuple, so the two
        are held together here: adding a stage to one and not the other fails.
        """
        stage = self._model().model_fields.get("stage")
        self.assertIsNotNone(stage, "a transition that names no stage records no boundary")
        assert stage is not None
        self.assertIs(get_origin(stage.annotation), Literal)
        self.assertEqual(get_args(stage.annotation), CANONICAL_STAGES)

    def test_a_transition_owes_a_complete_position(self) -> None:
        """A row names its stage, the position inside it and the command that marked it.

        ``gz state --repair`` writes back exactly what the row holds, and
        Requirement 4 forbids recording a position with no Layer-2 source. A row
        free to omit its position would rebuild a marker that says less than the
        one that was deleted.
        """
        self.assertEqual(
            _pydantic_required_fields(self._model()) - _BASE_FIELDS,
            {"stage", "position_kind", "position_label", "boundary"},
        )

    def test_position_kind_is_closed_over_the_four_in_scope_positions(self) -> None:
        """Requirement 2 puts exactly four positions in scope; the row admits no fifth."""
        kind = self._model().model_fields.get("position_kind")
        self.assertIsNotNone(kind, "a transition must say which kind of position it records")
        assert kind is not None
        self.assertIs(get_origin(kind.annotation), Literal)
        self.assertEqual(get_args(kind.annotation), self._POSITION_KINDS)

    def test_blockers_ride_the_row_only_when_the_boundary_has_them(self) -> None:
        """A failed verification records its blockers; a clean crossing records none.

        The marker's ``blockers`` must be rebuildable too (Requirement 9: the
        stage-output fields never contradict the recorded stage), so they are
        carried on the row -- optionally, because most boundaries have none.
        """
        blockers = self._model().model_fields.get("blockers")
        self.assertIsNotNone(blockers, "a failed verification's blockers need a Layer-2 source")
        assert blockers is not None
        self.assertFalse(blockers.is_required())

        blocked = parse_typed_event(
            dict(self._BOUNDARY_PAYLOAD) | {"blockers": ["uv run gz test: exit 1"]}
        )
        self.assertEqual(blocked.extra["blockers"], ["uv run gz test: exit 1"])
        clean = parse_typed_event(dict(self._BOUNDARY_PAYLOAD))
        self.assertNotIn("blockers", clean.extra)
        self.assertEqual(
            clean.extra,
            {
                "stage": "verify",
                "position_kind": "phase",
                "position_label": "verification-failed",
                "boundary": "gz obpi pipeline",
            },
        )

    def test_ledger_schema_declares_the_contract_the_model_requires(self) -> None:
        """`gz validate --ledger` reads the JSON schema, never the model.

        A stage or position kind the model refuses and the schema admits is one
        an on-disk row can carry while the ledger validator still reads green.
        """
        rules = load_schema("ledger").get("events", {}).get(self._TAG, {})
        properties = rules.get("properties", {})
        self.assertEqual(
            set(rules.get("required", ())),
            _pydantic_required_fields(self._model()) - _BASE_FIELDS,
            "the on-disk contract must demand the position the model demands",
        )
        self.assertEqual(
            tuple(properties.get("stage", {}).get("enum", ())),
            CANONICAL_STAGES,
            "the schema's stages are the fence's, as the model's are",
        )
        self.assertEqual(
            tuple(properties.get("position_kind", {}).get("enum", ())),
            self._POSITION_KINDS,
        )
        for field in ("position_label", "boundary"):
            with self.subTest(field=field):
                self.assertEqual(properties.get(field), {"type": "string", "min_length": 1})
        self.assertEqual(
            properties.get("blockers"),
            {"type": ["array", "null"], "items": {"type": "string"}},
            "nullable on the schema exactly as on the model: most boundaries have none",
        )

    def test_constructor_row_is_one_the_typed_reader_accepts(self) -> None:
        """What a producer appends is what the replay reads back, field for field.

        The constructor writes the row and the typed union reads it; a field
        named differently on the two sides is a boundary the ledger holds and a
        rebuild cannot see.
        """
        row = pipeline_stage_transition_event(
            obpi_id="OBPI-0.35.0-15-pipeline-run-position",
            parent_adr="ADR-0.35.0-canon-entry-corpus-landing",
            stage="verify",
            position_kind="phase",
            position_label="verification-failed",
            boundary="gz obpi pipeline",
            blockers=["uv run gz test: exit 1"],
        )
        self.assertEqual(row.event, self._TAG)
        self.assertEqual(row.id, "OBPI-0.35.0-15-pipeline-run-position")
        self.assertEqual(row.parent, "ADR-0.35.0-canon-entry-corpus-landing")
        self.assertEqual(
            row.extra,
            {
                "stage": "verify",
                "position_kind": "phase",
                "position_label": "verification-failed",
                "boundary": "gz obpi pipeline",
                "blockers": ["uv run gz test: exit 1"],
            },
        )
        typed = parse_typed_event(row.model_dump())
        self.assertIsInstance(typed, PipelineStageTransitionEvent)
        self.assertEqual(typed.extra, row.extra)
        self.assertEqual((typed.id, typed.parent), (row.id, row.parent))

    def test_constructor_writes_no_blockers_key_for_a_clean_crossing(self) -> None:
        """A boundary with no blockers says nothing about blockers, on disk as in the model."""
        row = pipeline_stage_transition_event(
            obpi_id="OBPI-0.35.0-15-pipeline-run-position",
            parent_adr="ADR-0.35.0-canon-entry-corpus-landing",
            stage="implement",
            position_kind="task",
            position_label="task 1",
            boundary="gz obpi dispatch",
        )
        self.assertEqual(
            row.extra,
            {
                "stage": "implement",
                "position_kind": "task",
                "position_label": "task 1",
                "boundary": "gz obpi dispatch",
            },
        )
        self.assertNotIn("blockers", parse_typed_event(row.model_dump()).extra)


# ---------------------------------------------------------------------------
# Schema loading regression tests
# ---------------------------------------------------------------------------

_ALL_SCHEMAS = ["manifest", "adr", "obpi", "prd", "ledger", "agents"]


class TestSchemaLoading(unittest.TestCase):
    """Verify load_schema() and get_schema_path() work for all schemas."""

    @covers("REQ-0.15.0-01-03")
    def test_load_schema_all(self) -> None:
        """load_schema() returns a dict for every registered schema."""
        for name in _ALL_SCHEMAS:
            with self.subTest(schema=name):
                schema = load_schema(name)
                self.assertIsInstance(schema, dict)

    def test_get_schema_path_all(self) -> None:
        """get_schema_path() returns a path that exists for every schema."""
        for name in _ALL_SCHEMAS:
            with self.subTest(schema=name):
                path = get_schema_path(name)
                self.assertTrue(path.exists(), f"{path} does not exist")

    def test_load_schema_not_found(self) -> None:
        """load_schema() raises FileNotFoundError for unknown schemas."""
        with self.assertRaises(FileNotFoundError):
            load_schema("nonexistent_schema_xyz")


# ---------------------------------------------------------------------------
# Control-surface model <-> .gzkit/schemas/ cross-validation
# ---------------------------------------------------------------------------


def _load_gzkit_schema(name: str) -> dict[str, Any]:
    """Load a JSON schema from .gzkit/schemas/ (Layer 1 canonical schemas)."""
    import json
    from pathlib import Path

    schema_path = Path(".gzkit") / "schemas" / f"{name}.schema.json"
    return json.loads(schema_path.read_text(encoding="utf-8"))


def _model_alias_map(model: type[BaseModel]) -> dict[str, str]:
    """Build schema-field-name -> model-field-name map from aliases.

    For fields without aliases, the mapping is identity.

    Returns:
        Mapping of each field's alias (or its name when it has none) to the model field name.

    """
    mapping: dict[str, str] = {}
    for field_name, field_info in model.model_fields.items():
        alias = field_info.alias
        if alias is not None:
            mapping[alias] = field_name
        else:
            mapping[field_name] = field_name
    return mapping


def _resolve_field(model: type[BaseModel], schema_field: str) -> str | None:
    """Resolve a schema field name to the Pydantic model field name."""
    alias_map = _model_alias_map(model)
    return alias_map.get(schema_field)


class TestSkillSchemaAlignment(unittest.TestCase):
    """Verify SkillFrontmatter model matches .gzkit/schemas/skill.schema.json.

    @covers REQ-0.17.0-04-01
    @covers REQ-0.17.0-04-05
    """

    @override
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        from gzkit.models.frontmatter import SkillFrontmatter

        cls.model = SkillFrontmatter
        cls.schema = _load_gzkit_schema("skill")

    @covers("REQ-0.17.0-04-03")
    @covers("REQ-0.17.0-04-05")
    def test_required_fields_match(self) -> None:
        """Schema-required fields are required in the Pydantic model."""
        schema_required = set(self.schema.get("required", []))
        model_required = _pydantic_required_fields(self.model)
        # Map schema field names to model field names via aliases
        resolved = set()
        for f in schema_required:
            model_field = _resolve_field(self.model, f)
            self.assertIsNotNone(
                model_field,
                f"Schema required field '{f}' has no corresponding model field",
            )
            resolved.add(model_field)
        missing = resolved - model_required
        self.assertFalse(
            missing,
            f"SkillFrontmatter missing required fields: {missing}",
        )

    @covers("REQ-0.17.0-04-05")
    def test_enum_values_match(self) -> None:
        """Enum constraints in schema match Literal values in model."""
        schema_props = self.schema.get("properties", {})
        for schema_field, field_schema in schema_props.items():
            if "enum" not in field_schema:
                continue
            schema_enum = set(field_schema["enum"])
            model_field = _resolve_field(self.model, schema_field)
            if model_field is None:
                continue
            model_literals = _pydantic_literal_values(self.model, model_field)
            if model_literals is None:
                continue
            with self.subTest(field=schema_field):
                self.assertEqual(
                    schema_enum,
                    model_literals,
                    f"SkillFrontmatter.{model_field} Literal values diverge "
                    f"from skill.schema.json '{schema_field}' enum",
                )

    @covers("REQ-0.17.0-04-05")
    def test_pattern_constraints_match(self) -> None:
        """Pattern constraints in schema match pattern metadata in model."""
        schema_props = self.schema.get("properties", {})
        for schema_field, field_schema in schema_props.items():
            if "pattern" not in field_schema:
                continue
            model_field = _resolve_field(self.model, schema_field)
            if model_field is None:
                continue
            model_pattern = _pydantic_field_pattern(self.model, model_field)
            if model_pattern is None:
                continue
            with self.subTest(field=schema_field):
                self.assertEqual(
                    field_schema["pattern"],
                    model_pattern,
                    f"SkillFrontmatter.{model_field} pattern diverges "
                    f"from skill.schema.json '{schema_field}'",
                )

    @covers("REQ-0.17.0-04-05")
    def test_max_length_constraints_match(self) -> None:
        """maxLength constraints in schema match Pydantic field limits."""
        schema_props = self.schema.get("properties", {})
        for schema_field, field_schema in schema_props.items():
            if "maxLength" not in field_schema:
                continue
            model_field = _resolve_field(self.model, schema_field)
            self.assertIsNotNone(model_field)
            assert model_field is not None
            model_max_length = _pydantic_field_max_length(self.model, model_field)
            with self.subTest(field=schema_field):
                self.assertEqual(
                    field_schema["maxLength"],
                    model_max_length,
                    f"SkillFrontmatter.{model_field} max_length diverges "
                    f"from skill.schema.json '{schema_field}'",
                )

    @covers("REQ-0.17.0-04-01")
    def test_all_schema_properties_have_model_fields(self) -> None:
        """Every property in skill.schema.json has a corresponding model field."""
        schema_props = set(self.schema.get("properties", {}).keys())
        alias_map = _model_alias_map(self.model)
        missing = schema_props - set(alias_map.keys())
        self.assertFalse(
            missing,
            f"skill.schema.json properties without model fields: {missing}",
        )


class TestInstructionSchemaAlignment(unittest.TestCase):
    """Verify InstructionFrontmatter model matches .gzkit/schemas/rule.schema.json.

    @covers REQ-0.17.0-04-02
    @covers REQ-0.17.0-04-06
    """

    @override
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        from gzkit.models.frontmatter import InstructionFrontmatter

        cls.model = InstructionFrontmatter
        cls.schema = _load_gzkit_schema("rule")

    @covers("REQ-0.17.0-04-04")
    @covers("REQ-0.17.0-04-06")
    def test_required_fields_match(self) -> None:
        """Schema-required fields are required in the Pydantic model."""
        schema_required = set(self.schema.get("required", []))
        model_required = _pydantic_required_fields(self.model)
        resolved = set()
        for f in schema_required:
            model_field = _resolve_field(self.model, f)
            self.assertIsNotNone(
                model_field,
                f"Schema required field '{f}' has no corresponding model field",
            )
            resolved.add(model_field)
        missing = resolved - model_required
        self.assertFalse(
            missing,
            f"InstructionFrontmatter missing required fields: {missing}",
        )

    @covers("REQ-0.17.0-04-06")
    def test_enum_values_match(self) -> None:
        """Enum constraints in schema match Literal values in model."""
        schema_props = self.schema.get("properties", {})
        for schema_field, field_schema in schema_props.items():
            if "enum" not in field_schema:
                continue
            schema_enum = set(field_schema["enum"])
            model_field = _resolve_field(self.model, schema_field)
            if model_field is None:
                continue
            model_literals = _pydantic_literal_values(self.model, model_field)
            if model_literals is None:
                continue
            with self.subTest(field=schema_field):
                self.assertEqual(
                    schema_enum,
                    model_literals,
                    f"InstructionFrontmatter.{model_field} Literal values diverge "
                    f"from rule.schema.json '{schema_field}' enum",
                )

    @covers("REQ-0.17.0-04-02")
    def test_all_schema_properties_have_model_fields(self) -> None:
        """Every property in rule.schema.json has a corresponding model field."""
        schema_props = set(self.schema.get("properties", {}).keys())
        alias_map = _model_alias_map(self.model)
        missing = schema_props - set(alias_map.keys())
        self.assertFalse(
            missing,
            f"rule.schema.json properties without model fields: {missing}",
        )


class TestCommittedLedgerValidatesAgainstSchema(unittest.TestCase):
    """The repo's OWN ledger must satisfy the schema shipped alongside it.

    Tightening a ledger event's schema is not a local edit: the ledger is
    APPEND-ONLY, so every row already committed must keep validating, and a
    historical row cannot be repaired to satisfy a new rule.

    Measured 2026-08-25 (OBPI-0.35.0-02): adding `tier` to
    `corpus_entry_retired`'s `required` list broke FIVE historical rows written
    before the field existed -- while `uv run -m unittest -q` stayed green at
    8822 tests, because every other ledger test builds its own fixture ledger in
    a temp dir and none reads the committed one. The whole suite passing is
    therefore not evidence that the shipped ledger still validates; this test is.

    The precedent it enforces: an additive field on an existing event type is
    DECLARED but not REQUIRED (27 of 65 event types already carry
    declared-but-optional properties), matching how `task_id` was added additively
    to the worklog event types. Declare the property so a present value is
    type-checked; leave it out of `required` so history keeps validating.
    """

    def test_committed_ledger_has_no_schema_violations(self) -> None:
        from gzkit.validate_pkg.ledger_check import validate_ledger

        ledger = Path(__file__).resolve().parents[1] / ".gzkit" / "ledger.jsonl"
        if not ledger.exists():  # pragma: no cover - only in a stripped checkout
            self.skipTest("no committed ledger in this checkout")
        errors = validate_ledger(ledger)
        self.assertEqual(
            [f"{e.artifact}: {e.message}" for e in errors],
            [],
            "The committed ledger no longer satisfies src/gzkit/schemas/ledger.json. "
            "The ledger is append-only -- do NOT edit historical rows. Relax the "
            "schema instead: declare a new field as a property, not in `required`.",
        )


class TestTypedModelParsesEveryCommittedLedgerRow(unittest.TestCase):
    """The typed models must parse the ledger the JSON schema accepts.

    A ledger row has TWO readers: `validate_ledger` (JSON-schema, `ledger_check.py`)
    and `parse_typed_event` (the Pydantic discriminated union). They can disagree
    about the same row, and the JSON-schema side is the lenient one -- so a suite
    that only exercises `validate_ledger` proves nothing about the typed path.

    Measured 2026-08-25 (OBPI-0.35.0-02): `tier` was correctly removed from
    `corpus_entry_retired`'s `required` list so five pre-existing rows kept
    validating, but the matching default was NOT added to
    `CorpusEntryRetiredEvent.tier`. `gz validate --ledger` returned 0 while
    `parse_typed_event` raised `tier: Field required` on
    `corpus-entry-retired-2026-07-22T10:31:32.832846+00:00` -- the exact rows the
    schema relaxation existed to rescue. Both independent reviewers flagged it and
    no test could have.

    The general rule this pins: when an event type gains a field, the schema and the
    typed model must relax TOGETHER, because the ledger is append-only and history
    can never grow the key.
    """

    def test_every_committed_row_parses_through_the_typed_union(self) -> None:
        import json

        from gzkit.events import parse_typed_event

        ledger = Path(__file__).resolve().parents[1] / ".gzkit" / "ledger.jsonl"
        if not ledger.exists():  # pragma: no cover - only in a stripped checkout
            self.skipTest("no committed ledger in this checkout")

        # REPO-WIDE since GHI #877. This was scoped to the two corpus events while
        # 373 rows across 14 event-type/field combinations still failed the union;
        # that gap is closed, so the fence now covers the ledger the project ships.
        # There is deliberately no allowlist: an allowlist here would grow quietly
        # until the fence asserted nothing, which is the failure the scoping comment
        # it replaced was guarding against.

        failures: list[str] = []
        for lineno, line in enumerate(ledger.read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            row = json.loads(line)
            try:
                parse_typed_event(row)
            except ValueError as exc:
                # No "unknown event" escape any more: an event the schema declares
                # but the union omits is exactly the defect #877 found (two models
                # existed and were simply never wired in), so swallowing it here
                # would hide the class this fence exists to catch.
                failures.append(f"{ledger.name}:{lineno} {row.get('event')}: {exc}")

        self.assertEqual(
            failures[:5],
            [],
            "Typed models reject committed ledger rows that the JSON schema accepts. "
            "The ledger is append-only -- history cannot gain a key. Give the new "
            "field a default on the model, matching its absence from `required`.",
        )


if __name__ == "__main__":
    unittest.main()


class TestRenditionLandedRegistration(unittest.TestCase):
    """``rendition_landed`` -- the one completion event of a landing (OBPI-0.35.0-07).

    Status classifies consumers after the journal is cleared from this event
    alone, so the manifest (every target path with its old/new SHA-256) must
    survive the schema and the typed reader intact.
    """

    _PAYLOAD = {
        "schema": "gzkit.ledger.v1",
        "event": "rendition_landed",
        "id": "rendition-landed-landing-20260927T120000Z-0123abcd",
        "ts": "2026-09-27T12:00:00+00:00",
        "surface": "AGENTS.md",
        "landing_id": "landing-20260927T120000Z-0123abcd",
        "corpus_fingerprint": "a" * 64,
        "corpus_entry_count": 2,
        "attestor": "g0",
        "attestation_text": "corpus delta attested",
        "attestation_reused": False,
        "consumers": [
            {
                "consumer": "claude",
                "old_corpus_fingerprint": None,
                "artifacts": [
                    {
                        "kind": "rendition",
                        "path": ".gzkit/renditions/AGENTS.md/claude.md",
                        "old_sha256": "b" * 64,
                        "new_sha256": "c" * 64,
                    },
                    {
                        "kind": "retention",
                        "path": ".gzkit/renditions/AGENTS.md/claude.retention.json",
                        "old_sha256": "d" * 64,
                        "new_sha256": None,
                    },
                ],
            }
        ],
    }

    def test_manifest_round_trips_through_the_typed_reader_and_ledger_row(self) -> None:
        parsed = parse_typed_event(dict(self._PAYLOAD))
        self.assertIsInstance(parsed, RenditionLandedEvent)
        self.assertEqual(ledger_row(parsed).model_dump(), self._PAYLOAD)

    def test_schema_requires_the_manifest_the_model_requires(self) -> None:
        rules = load_schema("ledger")["events"]["rendition_landed"]
        self.assertEqual(
            set(rules["required"]),
            {
                "surface",
                "landing_id",
                "corpus_fingerprint",
                "corpus_entry_count",
                "attestor",
                "attestation_text",
                "attestation_reused",
                "consumers",
            },
        )
        with self.assertRaises(ValidationError):
            parse_typed_event({k: v for k, v in self._PAYLOAD.items() if k != "consumers"})

    def test_discriminator_is_registered_in_the_live_typed_union(self) -> None:
        self.assertIn("rendition_landed", _live_event_discriminators())


class TestMxSessionOpenedCarriesItsMode(unittest.TestCase):
    """GHI #1244: the enter event records the mode and the contract; an unknown mode is refused."""

    def test_safe_mode_round_trips_and_the_default_is_the_hangar(self) -> None:
        opened = MxSessionOpenedEvent(
            event="mx_session_opened",
            id="s-1",
            session_id="s-1",
            reason="harbor pilotage",
            attestor="g0",
            mode="safe",
            contract="docs/governance/pilotage.md",
        )
        self.assertEqual((opened.mode, opened.contract), ("safe", "docs/governance/pilotage.md"))
        hangar = MxSessionOpenedEvent(
            event="mx_session_opened", id="s-2", session_id="s-2", reason="repair", attestor="g0"
        )
        self.assertEqual((hangar.mode, hangar.contract), ("mx", ""))
        with self.assertRaises(ValidationError):
            MxSessionOpenedEvent.model_validate(
                {
                    "event": "mx_session_opened",
                    "id": "s-3",
                    "session_id": "s-3",
                    "reason": "x",
                    "attestor": "g0",
                    "mode": "lenient",
                }
            )


class TestDiscrepancySchemaHoldsTheModelsBounds(unittest.TestCase):
    """A discrepancy row the typed models refuse fails `gz validate --ledger` too.

    RP-0012's review: `DiscrepancyRecordedEvent.due_by`, and
    `DiscrepancyClearedEvent.root_cause` and `corrective_action`, carry `min_length=1`,
    and `ghi` carries `ge=1`, while the schema declared only the type, so such a row
    validated and then broke `gz wp discrepancy show`. Its re-review: the id fields'
    `pattern` was declared and read by nothing, so a malformed id validated the same way
    (operator, 2026-11-20: "fix pattern now").
    """

    _RECORDED: ClassVar[dict[str, object]] = {
        "schema": "gzkit.ledger.v1",
        "event": "discrepancy_recorded",
        "id": "DSC-0001-hook",
        "ts": "2026-11-20T00:00:00+00:00",
        "discrepancy_id": "DSC-0001-hook",
        "order": "RO-0001-import",
        "work_package": "RP-0001-stamp",
        "grade": "due-by-event",
        "due_by": "the fix",
        "source": "left-broken",
        "description": "The hook is left off.",
        "tag_id": None,
        "dispatch_id": None,
        "mx_session_id": "mx-1",
    }
    _CLEARED: ClassVar[dict[str, object]] = {
        "schema": "gzkit.ledger.v1",
        "event": "discrepancy_cleared",
        "id": "DSC-0001-hook",
        "ts": "2026-11-20T01:00:00+00:00",
        "discrepancy_id": "DSC-0001-hook",
        "order": "RO-0001-import",
        "work_package": "RP-0001-stamp",
        "entry_id": None,
        "tag_id": None,
        "ghi": 1412,
        "root_cause": "a typo",
        "corrective_action": "a test",
        "recurs": [],
        "mx_session_id": "mx-1",
    }

    def _errors(self, *rows: dict[str, object]) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "ledger.jsonl"
            ledger.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
            return [e.message for e in validate_ledger(ledger)]

    def test_a_row_each_model_accepts_validates(self) -> None:
        # given one row of each event the typed models accept
        # when the ledger validator reads them
        # then neither is refused (the control)
        self.assertEqual(self._errors(self._RECORDED, self._CLEARED), [])

    def test_the_bounds_the_models_enforce_fail_validation(self) -> None:
        # given rows each breaking one bound a model enforces
        table = [
            ("due_by", self._RECORDED | {"due_by": " "}),
            ("ghi", self._CLEARED | {"ghi": 0}),
            ("root_cause", self._CLEARED | {"root_cause": ""}),
            ("corrective_action", self._CLEARED | {"corrective_action": " "}),
            ("discrepancy_id", self._RECORDED | {"discrepancy_id": "DSC-1-hook"}),
            ("tag_id", self._RECORDED | {"tag_id": "TAG-01-Hook"}),
            ("dispatch_id", self._RECORDED | {"dispatch_id": "D-xyz"}),
            ("entry_id", self._CLEARED | {"entry_id": "bogus"}),
            ("tag_id", self._CLEARED | {"tag_id": "TAG-0001-hook\n"}),
        ]
        for field, row in table:
            with self.subTest(field=field):
                # when the ledger validator reads it
                errors = self._errors(row)
                # then it is refused, naming the field
                self.assertTrue(any(f"'{field}'" in e for e in errors), errors)
