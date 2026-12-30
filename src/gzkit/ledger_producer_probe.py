"""Observe registered ledger producers in fresh disposable projects (GHI #985).

These executions demonstrate wiring, never live project activity or acceptance.
No report is loaded as evidence, and the caller's project is never a write target.
"""

import hashlib
import json
import tempfile
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from pydantic import BaseModel, ConfigDict, Field

from gzkit import acceptance_store, reports
from gzkit.config import GzkitConfig, PathConfig
from gzkit.events import (
    AcceptanceRecordedEvent,
    AdrEditionApprovedEvent,
    AdrRetiredEvent,
    BaselinedReq,
    CatalogEditedEvent,
    CatalogFileSavedEvent,
    CatalogFileSavingEvent,
    CatalogReqAdmittedEvent,
    CatalogWriteFinishedEvent,
    DiscrepancyClearedEvent,
    DiscrepancyRecordedEvent,
    EntryBookedEvent,
    LegacyUnitWithdrawnEvent,
    MxMarkerRepairedEvent,
    MxSessionBoundEvent,
    MxSessionLeaseRenewedEvent,
    ObpiLockLeaseExpiredEvent,
    OrderTransitionedEvent,
    OutcomeSpecificationApprovedEvent,
    OutcomeTransitionedEvent,
    RepairReqStartAcceptedEvent,
    RepairReqStartedEvent,
    ReportPublishedEvent,
    ReqProofRecordedEvent,
    TagClearanceAuthorizedEvent,
    TagClearedEvent,
    TagHungEvent,
    TagIssuedEvent,
    WorkPackageBlockedEvent,
    WorkPackageChangedEvent,
    WorkPackageIssueClosedEvent,
    WorkPackageTransitionedEvent,
    parse_typed_event,
)
from gzkit.ledger_producer_probe_errors import (
    AcceptanceEventTypeError,
    AcceptanceObligationMismatchError,
    AcceptancePopulationError,
    AcceptanceRecordCountError,
    AcceptanceSubjectError,
    AdmissionMismatchError,
    ArchiveIndexLinkError,
    DecisionMismatchError,
    ExpiredLockEvictedError,
    LeaseExpiryEventTypeError,
    LeaseExpiryMismatchError,
    LeaseExpiryRecordCountError,
    ProofMismatchError,
    PublicationMismatchError,
    PublishedBytesError,
    RenewalEndedSessionError,
    RenewalEventTypeError,
    RenewalRecordCountError,
    RenewalRefusedError,
    RenewedLeaseMissingError,
    ReportEventTypeError,
    ReportRecordCountError,
    TransitionMismatchError,
    WriterAcceptedRefusalError,
    WriterEventTypeError,
    WriterRecordCountError,
)
from gzkit.models.catalog import CATALOG_FILES, Catalog, load_catalog
from gzkit.pipeline_dispatch import MAX_REVIEW_REWORKS
from gzkit.registries import registry_path

if TYPE_CHECKING:
    from gzkit.ledger import Ledger

_OBPI = "OBPI-0.1.0-01-producer-probe"
_AUTHOR = "isolated-producer-probe"
_REQ = "REQ-0.1.0-01-01"
_OUTCOME = "SES1.1"
#: The probe outcome's record id, beside its code (requirements model § 13.6).
_OUTCOME_ID = "OUT-0011-ses1-1"
_CATALOG_REQ = "REQ-0001-producer-probe"
_WORK_PACKAGE = "WP-0002-producer-probe"
_REPAIR_PACKAGE = "RP-0016-producer-probe"
_ISSUE = 1
_ORDER = "RO-0001-producer-probe"
_TAG_SURFACE_PATH = "src/producer_probe.py"
_REPAIR_REQ = "REQ-0002-producer-repair"
_BRIEF_PATH = f"design/adr/obpis/{_OBPI}.md"
_STATEMENT = "Retain the canonical acceptance obligation."


class ProducerObservation(BaseModel):
    """Result of this invocation, separated from live ledger statistics."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    event_type: str = Field(description="Declared event type being probed")
    producer: str = Field(default="", description="Real producer invoked in isolation")
    status: Literal["verified", "failed", "unsupported"] = Field(
        description="Whether this fresh producer execution met its contract"
    )
    ledger_sha256: str = Field(default="", description="Digest of observed disposable ledger bytes")
    record_count: int = Field(default=0, ge=0, description="Verified persisted record count")
    subject: str = Field(default="", description="Verified isolated record subject")
    author_id: str = Field(default="", description="Verified contract author")
    obligation_ids: tuple[str, ...] = Field(
        default=(), description="Verified canonical obligations"
    )
    error: str = Field(default="", description="Observed failure, without granting producer credit")


def _prepare_acceptance_project(root: Path) -> None:
    """Seat a minimal canonical fixture; no ledger rows are fabricated."""
    brief = root / _BRIEF_PATH
    brief.parent.mkdir(parents=True)
    (root / ".gzkit.json").write_text(
        json.dumps({"paths": {"design_root": "design"}}), encoding="utf-8"
    )
    brief.write_text(
        f"---\nid: {_OBPI}\nparent: ADR-0.1.0-producer-probe\nreqs:\n- {_REQ}\n---\n"
        "# Producer probe\n## Objective\nCapture an acceptance contract.\n"
        f"## Acceptance Criteria\n- [ ] {_REQ} [BEHAVIOR]: {_STATEMENT}\n",
        encoding="utf-8",
    )
    (root / "design/adr/ADR-0.1.0-producer-probe.md").write_text(
        "# Producer probe\n## Decision\nPreserve canonical acceptance obligations.\n",
        encoding="utf-8",
    )


def _observe_acceptance_contract(root: Path) -> ProducerObservation:
    """Validate actual bytes independently of the initializer's return value."""
    persisted = (root / ".gzkit/ledger.jsonl").read_bytes()
    rows = [json.loads(line) for line in persisted.decode("utf-8").splitlines() if line.strip()]
    if len(rows) != 1:
        raise AcceptanceRecordCountError
    event = parse_typed_event(rows[0])
    if not isinstance(event, AcceptanceRecordedEvent):
        raise AcceptanceEventTypeError
    if event.id != _OBPI or event.record_type != "contract":
        raise AcceptanceSubjectError
    contract = acceptance_store.Contract.model_validate(event.payload)
    if contract.author_id != _AUTHOR or len(contract.obligations) != 1:
        raise AcceptancePopulationError
    obligation = contract.obligations[0]
    observed = (obligation.id, obligation.kind, obligation.statement, obligation.authority)
    expected = (_REQ, "BEHAVIOR", _STATEMENT, f"{_BRIEF_PATH}#acceptance-criteria")
    if observed != expected:
        raise AcceptanceObligationMismatchError
    return ProducerObservation(
        event_type="acceptance_recorded",
        producer="gzkit.acceptance_store.initialize",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
        author_id=contract.author_id,
        obligation_ids=(obligation.id,),
    )


def _probe_report(root: Path) -> ProducerObservation:
    """Publish fixture bytes and independently inspect durable source, event and views."""
    content = b"# Isolated producer probe\r\n\r\nNot a live project assessment.\r\n"
    report_id = "isolated-report-probe"
    path = f"manual/reports/big-picture/{report_id}.md"
    source = root / "draft.md"
    source.write_bytes(content)
    config = GzkitConfig(paths=PathConfig(docs_root="manual", ledger="state/events.jsonl"))
    reports.publish_report(
        root, config, source, report_id, period="isolated fixture", evidence_cutoff="fixture"
    )
    persisted = (root / "state/events.jsonl").read_bytes()
    rows = [json.loads(line) for line in persisted.decode("utf-8").splitlines() if line.strip()]
    if len(rows) != 1:
        raise ReportRecordCountError
    event = parse_typed_event(rows[0])
    if not isinstance(event, ReportPublishedEvent):
        raise ReportEventTypeError
    observed = (
        event.id,
        event.path,
        event.sha256,
        event.period,
        event.evidence_cutoff,
        event.predecessor,
    )
    expected = (
        report_id,
        path,
        hashlib.sha256(content).hexdigest(),
        "isolated fixture",
        "fixture",
        None,
    )
    if observed != expected:
        raise PublicationMismatchError
    directory = (root / path).parent
    if (root / path).read_bytes() != content or (directory / "current.md").read_bytes() != content:
        raise PublishedBytesError
    index = (directory / "index.md").read_text(encoding="utf-8")
    if f"[{report_id}]({report_id}.md)" not in index:
        raise ArchiveIndexLinkError
    return ProducerObservation(
        event_type="report_published",
        producer="gzkit.reports.publish_report",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _probe_lock_lease_expiry(root: Path) -> ProducerObservation:
    """Seat one expired work lock and reap; the expiry must be booked and the lock kept.

    Operator ruling 2026-10-18: an expired work lock is booked, never evicted. A reaper
    that books nothing, or books and evicts, has not met that contract.

    Returns:
        A ``verified`` observation of ``obpi_lock_lease_expired`` from the reaper, with the ledger's
        SHA-256, one record, and the OBPI as subject.

    Raises:
        ExpiredLockEvictedError: the reaper evicted the expired lock.
        LeaseExpiryRecordCountError: the reaper booked other than one record.
        LeaseExpiryEventTypeError: the booked record has the wrong event type.
        LeaseExpiryMismatchError: the booked record disagrees with the expired lock.

    """
    from gzkit import lock_manager  # noqa: PLC0415 - the data layer; import only when probed
    from gzkit.ledger import Ledger  # noqa: PLC0415

    claimed_at = (datetime.now(UTC) - timedelta(minutes=10)).isoformat()
    lock_manager.write_lock(
        root,
        lock_manager.LockData(
            obpi_id=_OBPI,
            agent=_AUTHOR,
            pid=0,
            session_id=_AUTHOR,
            claimed_at=claimed_at,
            branch="main",
            ttl_minutes=1,
        ),
    )
    ledger_path = root / ".gzkit/ledger.jsonl"
    lock_manager.reap_expired_locks(root, ledger=Ledger(ledger_path), reaper_agent=_AUTHOR)
    if lock_manager.read_lock(root, _OBPI) is None:
        raise ExpiredLockEvictedError
    persisted = ledger_path.read_bytes() if ledger_path.is_file() else b""
    rows = [json.loads(line) for line in persisted.decode("utf-8").splitlines() if line.strip()]
    if len(rows) != 1:
        raise LeaseExpiryRecordCountError
    event = parse_typed_event(rows[0])
    if not isinstance(event, ObpiLockLeaseExpiredEvent):
        raise LeaseExpiryEventTypeError
    if (event.id, event.claimed_at, event.ttl_minutes) != (_OBPI, claimed_at, 1):
        raise LeaseExpiryMismatchError
    return ProducerObservation(
        event_type="obpi_lock_lease_expired",
        producer="gzkit.lock_manager.reap_expired_locks",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


_PROBE_RTS = "RTS-0001-producer-probe"


def _seat_rts(root: Path) -> str:
    """Seat the catalog with one scheduled D check's return to service package.

    `gz mx enter` opens the hangar only under a package the store holds.

    Returns:
        The package's id.

    """
    record = {
        "id": _PROBE_RTS,
        "why": "isolated probe",
        "specification": {"check": "D"},
        "packages": [],
    }
    for kind, name in CATALOG_FILES.items():
        path = registry_path(root, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        entries = [record] if kind == "return_to_service" else []
        path.write_text(json.dumps({"_doc": "isolated probe", kind: entries}), encoding="utf-8")
    return _PROBE_RTS


def _probe_mx_lease_renewal(root: Path) -> ProducerObservation:
    """Open a disposable hangar and renew it; one renewal booked, the session kept open.

    Operator ruling 2026-10-20: renewal is lease-only. A renewal that books nothing, or
    that ends the session or drops the marker, has not met that contract (GHI #1261).

    Returns:
        A ``verified`` observation of ``mx_session_lease_renewed`` from ``mx_renew_cmd``, with the
        ledger's SHA-256, one record, and the session id as subject.

    Raises:
        RenewalRefusedError: the renewal exited.
        RenewalEndedSessionError: the renewal ended the session or dropped its marker.
        RenewalRecordCountError: other than one renewal was booked, or a close was.
        RenewalEventTypeError: the booked record has the wrong event type.
        RenewedLeaseMissingError: the session lock does not carry the renewed lease.

    """
    from gzkit import lock_manager  # noqa: PLC0415 - the data layer; import only when probed
    from gzkit.commands import mx_cmd  # noqa: PLC0415 - a command handler; import only when probed
    from gzkit.mx import marker  # noqa: PLC0415

    (root / ".gzkit").mkdir()
    try:
        with mx_cmd.console.capture():
            mx_cmd.mx_enter_cmd(
                reason="probe",
                attestor=_AUTHOR,
                inspection_scope=[],
                project_root=root,
                rts=_seat_rts(root),
            )
            mx_cmd.mx_renew_cmd(_AUTHOR, project_root=root)
    except SystemExit as exc:
        raise RenewalRefusedError(exc.code) from exc
    if not marker.is_valid(root):
        raise RenewalEndedSessionError
    ledger_path = root / ".gzkit/ledger.jsonl"
    persisted = ledger_path.read_bytes() if ledger_path.is_file() else b""
    rows = [json.loads(line) for line in persisted.decode("utf-8").splitlines() if line.strip()]
    renewals = [row for row in rows if row.get("event") == "mx_session_lease_renewed"]
    if len(renewals) != 1 or any(row.get("event") == "mx_session_closed" for row in rows):
        raise RenewalRecordCountError
    event = parse_typed_event(renewals[0])
    if not isinstance(event, MxSessionLeaseRenewedEvent):
        raise RenewalEventTypeError
    lock = lock_manager.read_lock(root, marker.SESSION_LOCK_KEY)
    if lock is None or lock.claimed_at != event.renewed_at or lock.session_id != event.session_id:
        raise RenewedLeaseMissingError
    return ProducerObservation(
        event_type="mx_session_lease_renewed",
        producer="gzkit.commands.mx_cmd.mx_renew_cmd",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.session_id,
    )


def _probe_mx_marker_repair(root: Path) -> ProducerObservation:
    """Corrupt a live marker, repair it, and read back the one record the repair books.

    Returns:
        The verified observation of the repair's record.

    Raises:
        ValueError: When the repair refuses, leaves the condition off or books no record.
        TypeError: When the record is not an ``mx_marker_repaired`` event.

    """
    from gzkit.commands import mx_cmd  # noqa: PLC0415 - a command handler; import only when probed
    from gzkit.mx import marker  # noqa: PLC0415

    (root / ".gzkit").mkdir()
    try:
        with mx_cmd.console.capture():
            mx_cmd.mx_enter_cmd(
                reason="probe",
                attestor=_AUTHOR,
                inspection_scope=[],
                project_root=root,
                rts=_seat_rts(root),
            )
            marker.marker_path(root).write_text("{not json", encoding="utf-8")
            mx_cmd.mx_repair_cmd(_AUTHOR, project_root=root)
    except SystemExit as exc:
        message = f"Repair refused with exit {exc.code}"
        raise ValueError(message) from exc
    if not marker.condition(root).on:
        message = "Repair left the condition off"
        raise ValueError(message)
    persisted = (root / ".gzkit/ledger.jsonl").read_bytes()
    rows = [json.loads(line) for line in persisted.decode("utf-8").splitlines() if line.strip()]
    repairs = [row for row in rows if row.get("event") == "mx_marker_repaired"]
    if len(repairs) != 1:
        message = "Repair must persist exactly one record"
        raise ValueError(message)
    event = parse_typed_event(repairs[0])
    if not isinstance(event, MxMarkerRepairedEvent):
        message = "Repair persisted the wrong event type"
        raise TypeError(message)
    return ProducerObservation(
        event_type="mx_marker_repaired",
        producer="gzkit.commands.mx_cmd.mx_repair_cmd",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.session_id,
    )


def _probe_mx_session_binding(root: Path) -> ProducerObservation:
    """Seat a session opened before act 4, bind it, and read back the one binding booked.

    Act 4 decision 4 (contract § Rulings of 2026-12-10): a session whose opening cites no
    return to service package is bound once, by the operator's act.

    Returns:
        The verified observation of the binding's record.

    Raises:
        ValueError: When the binding books other than one record, or names another RTS.
        TypeError: When the record is not an ``mx_session_bound`` event.

    """
    from gzkit.ledger import Ledger, LedgerEvent  # noqa: PLC0415 - the data layer
    from gzkit.mx import marker  # noqa: PLC0415
    from gzkit.mx.rts import record_binding, session_rts  # noqa: PLC0415

    rts, session_id = _PROBE_RTS, "producer-probe-session"
    ledger = Ledger(root / ".gzkit/ledger.jsonl")
    opened = ledger.append(
        LedgerEvent(
            event="mx_session_opened",
            id=session_id,
            extra={"session_id": session_id, "reason": "probe", "attestor": _AUTHOR},
        )
    )
    marker.write(marker.Marker(session_id=session_id, opened_at=opened.ts, reason="probe"), root)
    record_binding(root, ledger, rts, _AUTHOR, "bind it")
    persisted = ledger.path.read_bytes()
    rows = [json.loads(line) for line in persisted.decode("utf-8").splitlines() if line.strip()]
    bindings = [row for row in rows if row.get("event") == "mx_session_bound"]
    if len(bindings) != 1 or session_rts(ledger, session_id) != rts:
        message = "The binding must persist exactly one record naming its RTS"
        raise ValueError(message)
    event = parse_typed_event(bindings[0])
    if not isinstance(event, MxSessionBoundEvent):
        message = "The binding persisted the wrong event type"
        raise TypeError(message)
    return ProducerObservation(
        event_type="mx_session_bound",
        producer="gzkit.mx.rts.record_binding",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.session_id,
    )


def _seat_catalog(root: Path) -> Catalog:
    """Seat a one-outcome, one-REQ catalog and read it through the real seam."""
    files = {
        "families": [{"code": "SES", "band": "product", "name": "probe", "scope": "Probe."}],
        "capabilities": [
            {
                "code": _OUTCOME.partition(".")[0],
                "family": "SES",
                "name": "probe",
                "scope": "Probe.",
                "retired": False,
            }
        ],
        "outcomes": [
            {
                "id": _OUTCOME_ID,
                "code": _OUTCOME,
                "capability": _OUTCOME.partition(".")[0],
                "source": {"door": "operator", "record": "2026-12-18T09:00:00.000000+00:00"},
                "modules": ["src/"],
                "specification": None,
                "statement": _STATEMENT,
                "owner": _AUTHOR,
                "user_facing": False,
                "governed_by": [],
                "depends_on": [],
                "feature": None,
                "retired": False,
            }
        ],
        "reqs": [
            {
                "id": _CATALOG_REQ,
                "specialization": "catalog",
                "member_of": _OUTCOME_ID,
                "statement": _STATEMENT,
                "criteria": [
                    {"state_or_input": "probe", "required_outcome": "probe", "evidence": "probe"}
                ],
                "kind": "BEHAVIOR",
                "revision": 1,
                "derives_from": [],
                "applies_to": [],
                "significant": False,
                "decided_by": None,
            }
        ],
        "externals": [],
        "work_packages": [
            {
                "id": _WORK_PACKAGE,
                "kind": "work",
                "outcome": _OUTCOME_ID,
                "issues": [],
                "lane": None,
                "initial_conditions": "NA",
                "procedure": _STATEMENT,
                "test_and_inspection": "NA",
                "system_restoration": "NA",
                "oqe": [],
                "alterations": [],
                "departures": [],
            },
            {
                "id": _REPAIR_PACKAGE,
                "kind": "repair",
                "outcome": None,
                "issues": [_ISSUE],
                "lane": "lite",
                "initial_conditions": "NA",
                "procedure": _STATEMENT,
                "test_and_inspection": "NA",
                "system_restoration": "NA",
                "oqe": [],
                "alterations": [],
                "departures": [],
            },
        ],
        "orders": [],
        "return_to_service": [],
    }
    for kind, entries in files.items():
        path = registry_path(root, CATALOG_FILES[kind])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"_doc": "isolated probe", kind: entries}), encoding="utf-8")
    (root / ".gzkit").mkdir()
    return load_catalog(root)


def _expect_refusal(
    write: Callable[[], object],
    case: str,
    refusal: type[Exception] | None = None,
    reason: str = "",
) -> None:
    """Require a refusal, for ``reason`` when one is named.

    A writer that books what the grammar refuses fails its contract, and so does a
    refusal for another reason, which proves nothing about the case probed.

    Raises:
        WriterAcceptedRefusalError: The writer booked the case, or refused it for
            another reason.

    """
    from gzkit.catalog_ledger import CatalogLedgerError  # noqa: PLC0415 - import only when probed

    expected = refusal or CatalogLedgerError
    try:
        write()
    except expected as exc:
        if reason in str(exc):
            return
    raise WriterAcceptedRefusalError(case)


def _single_row(ledger_path: Path) -> tuple[bytes, dict[str, object]]:
    persisted = ledger_path.read_bytes() if ledger_path.is_file() else b""
    rows = [json.loads(line) for line in persisted.decode("utf-8").splitlines() if line.strip()]
    if len(rows) != 1:
        raise WriterRecordCountError
    return persisted, rows[0]


def _probe_outcome_transition(root: Path) -> ProducerObservation:
    """Move a seated outcome one step, then try a standstill; one move booked, it refused."""
    from gzkit import catalog_ledger  # noqa: PLC0415 - the writer; import only when probed
    from gzkit.ledger import Ledger  # noqa: PLC0415

    catalog = _seat_catalog(root)
    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)
    catalog_ledger.record_outcome_transition(
        catalog, ledger, _OUTCOME_ID, "designing", evidence=_AUTHOR
    )
    _expect_refusal(
        lambda: catalog_ledger.record_outcome_transition(
            catalog, ledger, _OUTCOME_ID, "designing", evidence=_AUTHOR
        ),
        "a standstill the grammar refuses",
    )
    persisted, row = _single_row(ledger_path)
    event = parse_typed_event(row)
    if not isinstance(event, OutcomeTransitionedEvent):
        raise WriterEventTypeError
    if (event.id, event.from_state, event.to_state) != (_OUTCOME_ID, "queued", "designing"):
        raise TransitionMismatchError
    return ProducerObservation(
        event_type="outcome_transitioned",
        producer="gzkit.catalog_ledger.record_outcome_transition",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _seat_admission(root: Path, *, with_req: bool) -> tuple[Catalog, Path]:
    """Seat the catalog and book its outcome's intake, with or without its REQ."""
    from gzkit import catalog_ledger  # noqa: PLC0415 - the writer; import only when probed
    from gzkit.ledger import Ledger  # noqa: PLC0415

    catalog = _seat_catalog(root)
    ledger_path = root / ".gzkit/ledger.jsonl"
    outcome = catalog.outcomes[0]
    reqs = catalog.catalog_reqs() if with_req else ()
    catalog_ledger.book_admission(
        Ledger(ledger_path),
        lambda _reading: catalog_ledger.Admission(outcome, tuple(reqs), _AUTHOR),
        then=lambda _admission: None,
    )
    return catalog, ledger_path


def _rows_of(ledger_path: Path, event_type: str) -> tuple[bytes, list[dict[str, object]]]:
    persisted = ledger_path.read_bytes()
    rows = [json.loads(line) for line in persisted.decode("utf-8").splitlines() if line.strip()]
    return persisted, [row for row in rows if row.get("event") == event_type]


def _probe_req_admission(root: Path) -> ProducerObservation:
    """Admit a REQ into an admitted outcome, then admit it again; one booked, the repeat refused."""
    from gzkit import catalog_ledger  # noqa: PLC0415 - the writer; import only when probed
    from gzkit.ledger import Ledger  # noqa: PLC0415

    catalog, ledger_path = _seat_admission(root, with_req=False)
    (req,) = catalog.catalog_reqs()
    ledger = Ledger(ledger_path)

    def admit() -> object:
        return catalog_ledger.book_req_admission(
            ledger, lambda _reading: req, then=lambda _req: None
        )

    admit()
    _expect_refusal(admit, "a REQ admitted twice", reason="admitted already")
    persisted, rows = _rows_of(ledger_path, "catalog_req_admitted")
    if len(rows) != 1:
        raise WriterRecordCountError
    event = parse_typed_event(rows[0])
    if not isinstance(event, CatalogReqAdmittedEvent):
        raise WriterEventTypeError
    if (event.req, event.outcome, event.record) != (
        req.id,
        req.member_of,
        req.model_dump(mode="json"),
    ):
        raise AdmissionMismatchError
    return ProducerObservation(
        event_type="catalog_req_admitted",
        producer="gzkit.catalog_ledger.book_req_admission",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _probe_catalog_edit(root: Path) -> ProducerObservation:
    """Edit an admitted REQ, then repeat the edit; one booked, the unchanged content refused."""
    from gzkit import catalog_ledger  # noqa: PLC0415 - the writer; import only when probed
    from gzkit.ledger import Ledger  # noqa: PLC0415

    catalog, ledger_path = _seat_admission(root, with_req=True)
    ledger = Ledger(ledger_path)

    def edit(before: str) -> object:
        asked = catalog_ledger.CatalogEdit(
            catalog, _CATALOG_REQ, "statement", before, "Clearer.", _AUTHOR, _AUTHOR
        )
        return catalog_ledger.book_edit(ledger, lambda _reading: asked, then=lambda _edit: None)

    edit(_STATEMENT)
    _expect_refusal(lambda: edit("Clearer."), "unchanged content", reason="already")
    persisted, rows = _rows_of(ledger_path, "catalog_edited")
    if len(rows) != 1:
        raise WriterRecordCountError
    event = parse_typed_event(rows[0])
    if not isinstance(event, CatalogEditedEvent):
        raise WriterEventTypeError
    form = catalog_ledger.booked_forms(ledger)[_CATALOG_REQ].record
    if (event.before, event.after, form["statement"], form["revision"]) != (
        _STATEMENT,
        "Clearer.",
        "Clearer.",
        2,
    ):
        raise AdmissionMismatchError
    return ProducerObservation(
        event_type="catalog_edited",
        producer="gzkit.catalog_ledger.book_edit",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _probe_write_finish(root: Path) -> ProducerObservation:
    """Admit an outcome and its REQ into empty stores; the finish follows the files (REQ-0028)."""
    from gzkit import catalog_ledger  # noqa: PLC0415 - the writer; import only when probed
    from gzkit.ledger import Ledger  # noqa: PLC0415
    from gzkit.models.catalog_store import stored_entries, write_records  # noqa: PLC0415

    catalog = _seat_catalog(root)
    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)
    for kind in ("outcomes", "reqs"):
        empty = json.dumps({"_doc": "Probe.", kind: []})
        (root / f"data/catalog/{kind}.json").write_text(empty, encoding="utf-8")

    def write(admission: catalog_ledger.Admission) -> None:
        write_records(root, "outcomes", [admission.outcome.model_dump(mode="json")], ledger)
        write_records(root, "reqs", [r.model_dump(mode="json") for r in admission.reqs], ledger)

    admitted = catalog_ledger.Admission(catalog.outcomes[0], catalog.catalog_reqs(), _AUTHOR)
    catalog_ledger.book_admission(ledger, lambda _reading: admitted, then=write)
    persisted, rows = _rows_of(ledger_path, "catalog_write_finished")
    if len(rows) != 1:
        raise WriterRecordCountError
    event = parse_typed_event(rows[0])
    if not isinstance(event, CatalogWriteFinishedEvent):
        raise WriterEventTypeError
    if list(event.records) != [entry["id"] for entry in stored_entries(root)]:
        raise AdmissionMismatchError
    return ProducerObservation(
        event_type="catalog_write_finished",
        producer="gzkit.catalog_ledger.write_finish",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _probe_file_save(root: Path, event_type: str) -> ProducerObservation:
    """Save the seated work packages; one row before the write and one after it (REQ-0035)."""
    from gzkit.work_package_store import write  # noqa: PLC0415 - the writer; import only when probed

    catalog = _seat_catalog(root)
    write(root, catalog, catalog)
    ledger_path = root / ".gzkit/ledger.jsonl"
    persisted, (announced,) = _rows_of(ledger_path, "catalog_file_saving")
    _, (ended,) = _rows_of(ledger_path, "catalog_file_saved")
    saving, saved = parse_typed_event(announced), parse_typed_event(ended)
    if not isinstance(saving, CatalogFileSavingEvent) or not isinstance(
        saved, CatalogFileSavedEvent
    ):
        raise WriterEventTypeError
    if set(saving.records) != {package.id for package in catalog.work_packages}:
        raise WriterRecordCountError
    if saved.saving != saving.ts:
        raise WriterRecordCountError
    return ProducerObservation(
        event_type=event_type,
        producer="gzkit.models.catalog_store.save_file",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=saving.id,
    )


def _probe_req_start(root: Path, event_type: str = "repair_req_started") -> ProducerObservation:
    """Start a repair REQ unverified and accept it, each twice; one of each, the repeats refused."""
    from gzkit import catalog_ledger  # noqa: PLC0415 - the writer; import only when probed
    from gzkit.ledger import Ledger  # noqa: PLC0415
    from gzkit.models.catalog import Criterion, RepairReq  # noqa: PLC0415

    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)
    req = RepairReq(
        id="REQ-0002-producer-probe",
        specialization="repair",
        held_on=_REPAIR_PACKAGE,
        problem_report=_ISSUE,
        statement=_STATEMENT,
        criteria=(Criterion(state_or_input="s", required_outcome="o", evidence="e"),),
        kind="SUPPORT",
        revision=1,
    )

    def start() -> object:
        asked = catalog_ledger.ReqStart(req, "0" * 40, unverified=True)
        return catalog_ledger.book_req_start(
            ledger, lambda _reading: asked, then=lambda _start: None
        )

    def accept() -> object:
        return catalog_ledger.book_start_acceptance(
            ledger, req.id, attestor=_AUTHOR, operator_text=_STATEMENT
        )

    start()
    _expect_refusal(start, "a REQ started twice", reason="starts once")
    if not catalog_ledger.booked_forms(ledger)[req.id].unverified:
        raise AdmissionMismatchError
    accept()
    _expect_refusal(accept, "a start with no mark to clear", reason="none is accepted")
    form = catalog_ledger.booked_forms(ledger)[req.id]
    if form.unverified or form.record != req.model_dump(mode="json"):
        raise AdmissionMismatchError
    persisted, rows = _rows_of(ledger_path, event_type)
    if len(rows) != 1:
        raise WriterRecordCountError
    event = parse_typed_event(rows[0])
    if not isinstance(event, RepairReqStartedEvent | RepairReqStartAcceptedEvent):
        raise WriterEventTypeError
    return ProducerObservation(
        event_type=event_type,
        producer=_PRODUCERS[event_type],
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _probe_specification_approval(root: Path) -> ProducerObservation:
    """Approve a designing outcome's specification, then approve with no words; one booked."""
    from gzkit import catalog_ledger  # noqa: PLC0415 - the writer; import only when probed
    from gzkit.ledger import Ledger  # noqa: PLC0415

    catalog, ledger_path = _seat_admission(root, with_req=True)
    ledger = Ledger(ledger_path)
    catalog_ledger.record_outcome_transition(
        catalog, ledger, _OUTCOME_ID, "designing", evidence=_AUTHOR
    )

    def approve(words: str) -> object:
        asked = catalog_ledger.Approval(
            catalog, _OUTCOME_ID, "docs/design/outcomes/probe.md", "0" * 7, _AUTHOR, words
        )
        return catalog_ledger.book_approval(
            ledger, lambda _reading: asked, then=lambda _asked: None
        )

    approve(_STATEMENT)
    _expect_refusal(lambda: approve(" "), "an approval with no words", reason="one is empty")
    persisted, rows = _rows_of(ledger_path, "outcome_specification_approved")
    if len(rows) != 1:
        raise WriterRecordCountError
    event = parse_typed_event(rows[0])
    if not isinstance(event, OutcomeSpecificationApprovedEvent):
        raise WriterEventTypeError
    if (event.outcome, event.reqs, event.attestor) != (
        _OUTCOME_ID,
        (f"{_CATALOG_REQ}@1",),
        _AUTHOR,
    ):
        raise AdmissionMismatchError
    if catalog_ledger.outcome_state(ledger, _OUTCOME_ID) != ("specified", None):
        raise TransitionMismatchError
    return ProducerObservation(
        event_type="outcome_specification_approved",
        producer="gzkit.catalog_ledger.book_approval",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


_DECISION_ID = "ADR-0001-probe-decision"
_DECISION_PATH = "docs/design/decisions/ADR-0001-001-probe-decision.md"


def _probe_adr_edition_approval(root: Path) -> ProducerObservation:
    """Approve one edition, then approve with no words; one booked, the second refused."""
    from gzkit.ledger import Ledger  # noqa: PLC0415
    from gzkit.models import decision_ledger  # noqa: PLC0415 - the writer; import only when probed

    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)

    def approve(words: str) -> object:
        asked = decision_ledger.EditionApproval(
            _DECISION_ID, "ADR-0001-001", _DECISION_PATH, "0" * 7, "0" * 64, _AUTHOR, words
        )
        return decision_ledger.book_edition_approval(
            ledger, lambda _reading: asked, then=lambda _event: None
        )

    approve(_STATEMENT)
    _expect_refusal(
        lambda: approve(" "),
        "an approval with no words",
        refusal=decision_ledger.DecisionLedgerError,
        reason="the operator's words",
    )
    persisted, rows = _rows_of(ledger_path, "adr_edition_approved")
    if len(rows) != 1:
        raise WriterRecordCountError
    event = parse_typed_event(rows[0])
    if not isinstance(event, AdrEditionApprovedEvent):
        raise WriterEventTypeError
    if (event.id, event.edition, event.attestor) != (_DECISION_ID, "ADR-0001-001", _AUTHOR):
        raise DecisionMismatchError
    if decision_ledger.decision_state(ledger, _DECISION_ID).state != "Current":
        raise DecisionMismatchError
    return ProducerObservation(
        event_type="adr_edition_approved",
        producer="gzkit.models.decision_ledger.book_edition_approval",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _probe_adr_retirement(root: Path) -> ProducerObservation:
    """Retire a decision, then retire it again; one booked, the second refused."""
    from gzkit.ledger import Ledger  # noqa: PLC0415
    from gzkit.models import decision_ledger  # noqa: PLC0415 - the writer; import only when probed

    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)

    def retire() -> object:
        asked = decision_ledger.Retirement(
            _DECISION_ID, "No longer applies.", None, _AUTHOR, _STATEMENT
        )
        return decision_ledger.book_retirement(ledger, lambda _reading: asked, then=lambda _e: None)

    retire()
    _expect_refusal(
        retire,
        "a second retirement",
        refusal=decision_ledger.DecisionLedgerError,
        reason="already Retired",
    )
    persisted, rows = _rows_of(ledger_path, "adr_retired")
    if len(rows) != 1:
        raise WriterRecordCountError
    event = parse_typed_event(rows[0])
    if not isinstance(event, AdrRetiredEvent):
        raise WriterEventTypeError
    if (event.id, event.replaced_by, event.attestor) != (_DECISION_ID, None, _AUTHOR):
        raise DecisionMismatchError
    if decision_ledger.decision_state(ledger, _DECISION_ID).state != "Retired":
        raise DecisionMismatchError
    return ProducerObservation(
        event_type="adr_retired",
        producer="gzkit.models.decision_ledger.book_retirement",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _probe_req_proof(root: Path) -> ProducerObservation:
    """Prove a seated REQ, then try a fourth verdict; one proof booked, the verdict refused."""
    from gzkit import catalog_ledger  # noqa: PLC0415 - the writer; import only when probed
    from gzkit.ledger import Ledger  # noqa: PLC0415

    catalog = _seat_catalog(root)
    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)
    catalog_ledger.record_req_proof(
        catalog, ledger, _CATALOG_REQ, 1, commit="0" * 7, verdict="SATISFIED", evidence=_AUTHOR
    )
    _expect_refusal(
        lambda: catalog_ledger.record_req_proof(
            catalog, ledger, _CATALOG_REQ, 1, commit="0" * 7, verdict="PASS", evidence=_AUTHOR
        ),
        "a fourth verdict",
    )
    persisted, row = _single_row(ledger_path)
    event = parse_typed_event(row)
    if not isinstance(event, ReqProofRecordedEvent):
        raise WriterEventTypeError
    if (event.id, event.revision, event.verdict) != (_CATALOG_REQ, 1, "SATISFIED"):
        raise ProofMismatchError
    return ProducerObservation(
        event_type="req_proof_recorded",
        producer="gzkit.catalog_ledger.record_req_proof",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _probe_work_package_transition(root: Path) -> ProducerObservation:
    """Initiate a seated package, then try a skip; one move booked, the skip refused.

    Returns:
        The verified observation.

    Raises:
        TypeError: The writer persisted another event type.
        ValueError: The writer booked the wrong record or accepted the skip.

    """
    from gzkit import work_package_ledger as wpl  # noqa: PLC0415 - the writer; import only when probed
    from gzkit.ledger import Ledger  # noqa: PLC0415

    catalog = _seat_catalog(root)
    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)
    wpl.record_work_package_transition(
        catalog,
        ledger,
        wpl.TransitionRequest(
            work_package=_WORK_PACKAGE,
            to_state="initiated",
            evidence=_AUTHOR,
            operator_text=_STATEMENT,
        ),
    )
    skip = wpl.TransitionRequest(work_package=_WORK_PACKAGE, to_state="commenced", evidence=_AUTHOR)
    _expect_refusal(
        lambda: wpl.record_work_package_transition(catalog, ledger, skip),
        "a transition that skips the lifecycle",
        wpl.WorkPackageLedgerError,
    )
    persisted, row = _single_row(ledger_path)
    event = parse_typed_event(row)
    if not isinstance(event, WorkPackageTransitionedEvent):
        msg = "Writer persisted the wrong event type"
        raise TypeError(msg)
    if (event.id, event.from_state, event.to_state) != (_WORK_PACKAGE, None, "initiated"):
        msg = "Transition record disagrees with the initiation"
        raise ValueError(msg)
    return ProducerObservation(
        event_type="work_package_transitioned",
        producer="gzkit.work_package_ledger.record_work_package_transition",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _probe_work_package_change(root: Path) -> ProducerObservation:
    """Change an initiated package, then try a coordinator's change order; the second refused.

    Returns:
        The verified observation.

    Raises:
        TypeError: The writer persisted another event type.
        ValueError: The writer booked the wrong record or accepted the change order.

    """
    from gzkit import work_package_ledger as wpl  # noqa: PLC0415 - the writer; import only when probed
    from gzkit.ledger import Ledger  # noqa: PLC0415

    catalog = _seat_catalog(root)
    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)
    wpl.record_work_package_transition(
        catalog,
        ledger,
        wpl.TransitionRequest(
            work_package=_WORK_PACKAGE,
            to_state="initiated",
            evidence=_AUTHOR,
            operator_text=_STATEMENT,
        ),
    )
    seated = ledger_path.read_bytes()
    wpl.record_work_package_change(
        catalog,
        ledger,
        wpl.ChangeRequest(
            work_package=_WORK_PACKAGE,
            rung="attachment",
            attestor=_AUTHOR,
            operator_text=_STATEMENT,
            change=_STATEMENT,
        ),
    )
    order = wpl.ChangeRequest(
        work_package=_WORK_PACKAGE,
        rung="change_order",
        change=_STATEMENT,
        superseded=_STATEMENT,
        work_stopped=True,
    )
    _expect_refusal(
        lambda: wpl.record_work_package_change(catalog, ledger, order),
        "a change order without the operator's words",
        wpl.WorkPackageLedgerError,
    )
    persisted = ledger_path.read_bytes()
    added = persisted[len(seated) :].decode("utf-8").splitlines()
    if not persisted.startswith(seated) or len(added) != 1:
        msg = "Writer must persist exactly one change and nothing for a refusal"
        raise ValueError(msg)
    event = parse_typed_event(json.loads(added[0]))
    if not isinstance(event, WorkPackageChangedEvent):
        msg = "Writer persisted the wrong event type"
        raise TypeError(msg)
    if (event.id, event.rung, event.approver) != (_WORK_PACKAGE, "attachment", "operator"):
        msg = "Change record disagrees with the attachment"
        raise ValueError(msg)
    return ProducerObservation(
        event_type="work_package_changed",
        producer="gzkit.work_package_ledger.record_work_package_change",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _probe_work_package_issue_closed(root: Path) -> ProducerObservation:
    """Close an initiated repair package's issue, then try it again; the second refused.

    Returns:
        The verified observation.

    Raises:
        TypeError: The writer persisted another event type.
        ValueError: The writer booked the wrong record or accepted the second close.

    """
    from gzkit import work_package_ledger as wpl  # noqa: PLC0415 - the writer; import only when probed
    from gzkit.ledger import Ledger  # noqa: PLC0415

    catalog = _seat_catalog(root)
    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)
    wpl.record_work_package_transition(
        catalog,
        ledger,
        wpl.TransitionRequest(
            work_package=_REPAIR_PACKAGE,
            to_state="initiated",
            evidence=_AUTHOR,
            operator_text=_STATEMENT,
        ),
    )
    seated = ledger_path.read_bytes()
    closure = wpl.IssueClosure(
        work_package=_REPAIR_PACKAGE, issue=_ISSUE, commit=_AUTHOR, reviewer=_AUTHOR
    )
    wpl.record_work_package_issue_closed(catalog, ledger, closure)
    _expect_refusal(
        lambda: wpl.record_work_package_issue_closed(catalog, ledger, closure),
        "an issue closed twice against its package",
        wpl.WorkPackageLedgerError,
    )
    persisted = ledger_path.read_bytes()
    added = persisted[len(seated) :].decode("utf-8").splitlines()
    if not persisted.startswith(seated) or len(added) != 1:
        msg = "Writer must persist exactly one issue close and nothing for a refusal"
        raise ValueError(msg)
    event = parse_typed_event(json.loads(added[0]))
    if not isinstance(event, WorkPackageIssueClosedEvent):
        msg = "Writer persisted the wrong event type"
        raise TypeError(msg)
    if (event.id, event.issue) != (_REPAIR_PACKAGE, _ISSUE):
        msg = "Issue-close record disagrees with the close"
        raise ValueError(msg)
    return ProducerObservation(
        event_type="work_package_issue_closed",
        producer="gzkit.work_package_ledger.record_work_package_issue_closed",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _probe_order_transition(root: Path) -> ProducerObservation:
    """Open an order in an initiated repair package, then try it again; the second refused.

    Returns:
        The verified observation.

    Raises:
        TypeError: The writer persisted another event type.
        ValueError: The writer booked the wrong record or accepted the second opening.

    """
    from gzkit import order_ledger  # noqa: PLC0415 - the writer; import only when probed
    from gzkit import work_package_ledger as wpl  # noqa: PLC0415
    from gzkit.ledger import Ledger  # noqa: PLC0415
    from gzkit.models.catalog import Order  # noqa: PLC0415

    order = Order(
        id=_ORDER, work_package=_REPAIR_PACKAGE, aliases=(), purpose=_STATEMENT, procedure="NA"
    )
    catalog = _seat_catalog(root).model_copy(update={"orders": (order,)})
    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)
    wpl.record_work_package_transition(
        catalog,
        ledger,
        wpl.TransitionRequest(
            work_package=_REPAIR_PACKAGE,
            to_state="initiated",
            evidence=_AUTHOR,
            operator_text=_STATEMENT,
        ),
    )
    seated = ledger_path.read_bytes()
    opening = order_ledger.OrderMove(
        order=_ORDER, to_state="opened", evidence=_AUTHOR, operator_text=_STATEMENT
    )
    order_ledger.record_order_transition(catalog, ledger, opening)
    _expect_refusal(
        lambda: order_ledger.record_order_transition(catalog, ledger, opening),
        "an order opened twice",
        order_ledger.OrderLedgerError,
    )
    persisted = ledger_path.read_bytes()
    added = persisted[len(seated) :].decode("utf-8").splitlines()
    if not persisted.startswith(seated) or len(added) != 1:
        msg = "Writer must persist exactly one opening and nothing for a refusal"
        raise ValueError(msg)
    event = parse_typed_event(json.loads(added[0]))
    if not isinstance(event, OrderTransitionedEvent):
        msg = "Writer persisted the wrong event type"
        raise TypeError(msg)
    observed = (event.id, event.work_package, event.from_state, event.to_state)
    if observed != (_ORDER, _REPAIR_PACKAGE, None, "opened"):
        msg = "Order record disagrees with the opening"
        raise ValueError(msg)
    return ProducerObservation(
        event_type="order_transitioned",
        producer="gzkit.order_ledger.record_order_transition",
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


class _ProbeRegistry:
    """Resolve one surface, the probe's path, as a registry of today would hold it."""

    def __init__(self, kind: str, name: str) -> None:
        self.held = (kind, name)

    def resolve(self, kind: str, name: str) -> str | None:
        return name if (kind, name) == self.held else None


def _probe_tag_issue(root: Path) -> ProducerObservation:
    """Issue a tag on an opened repair order, then the same surface again; the second refused.

    Returns:
        The verified observation.

    Raises:
        TypeError: The writer persisted another event type.
        ValueError: The writer booked the wrong record or a second tag on the surface.

    """
    from gzkit import order_ledger  # noqa: PLC0415 - the writer; import only when probed
    from gzkit import work_package_ledger as wpl  # noqa: PLC0415
    from gzkit.ledger import Ledger  # noqa: PLC0415
    from gzkit.models.catalog import Order  # noqa: PLC0415
    from gzkit.mx import tag_out  # noqa: PLC0415

    order = Order(
        id=_ORDER, work_package=_REPAIR_PACKAGE, aliases=(), purpose=_STATEMENT, procedure="NA"
    )
    catalog = _seat_catalog(root).model_copy(update={"orders": (order,)})
    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)
    wpl.record_work_package_transition(
        catalog,
        ledger,
        wpl.TransitionRequest(
            work_package=_REPAIR_PACKAGE,
            to_state="initiated",
            evidence=_AUTHOR,
            operator_text=_STATEMENT,
        ),
    )
    order_ledger.record_order_transition(
        catalog,
        ledger,
        order_ledger.OrderMove(
            order=_ORDER, to_state="opened", evidence=_AUTHOR, operator_text=_STATEMENT
        ),
    )
    seated = ledger_path.read_bytes()
    issue = tag_out.TagIssue(
        slug="producer-probe",
        order=_ORDER,
        tag_class="Danger",
        surface=f"path:{_TAG_SURFACE_PATH}",
        position="off",
        hazard=_STATEMENT,
        removal_procedure=_STATEMENT,
        source="order-work",
        check_level="C",
    )

    def write() -> object:
        return tag_out.record_tag_issue(
            catalog,
            ledger,
            issue,
            mx_session_id=_AUTHOR,
            registry=_ProbeRegistry("path", _TAG_SURFACE_PATH),
        )

    write()
    _expect_refusal(write, "a second tag on one surface", tag_out.TagOutError, "open tag")
    persisted = ledger_path.read_bytes()
    added = persisted[len(seated) :].decode("utf-8").splitlines()
    if not persisted.startswith(seated) or len(added) != 1:
        msg = "Writer must persist exactly one issue and nothing for a refusal"
        raise ValueError(msg)
    event = parse_typed_event(json.loads(added[0]))
    if not isinstance(event, TagIssuedEvent):
        msg = "Writer persisted the wrong event type"
        raise TypeError(msg)
    observed = (event.id, event.order, event.work_package, event.surface_name)
    if observed != ("TAG-0001-producer-probe", _ORDER, _REPAIR_PACKAGE, _TAG_SURFACE_PATH):
        msg = "Tag record disagrees with the issue"
        raise ValueError(msg)
    return ProducerObservation(
        event_type="tag_issued",
        producer=_PRODUCERS["tag_issued"],
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _probe_tag_hang(root: Path, event_type: str = "tag_hung") -> ProducerObservation:
    """Hang an issued tag from its frozen order's Repair dispatch, then again; the second refused.

    For ``tag_clearance_authorized`` the hung tag's clearance is observed instead, and
    for ``tag_cleared`` its clear.

    Returns:
        The verified observation.

    Raises:
        TypeError: The writer persisted another event type.
        ValueError: The writer booked the wrong record or a second hang of the tag.

    """
    from gzkit import order_ledger  # noqa: PLC0415 - the writer; import only when probed
    from gzkit import work_package_ledger as wpl  # noqa: PLC0415
    from gzkit import work_package_run as run  # noqa: PLC0415
    from gzkit.ledger import Ledger  # noqa: PLC0415
    from gzkit.models.catalog import Criterion, Order, RepairReq  # noqa: PLC0415
    from gzkit.mx import tag_out  # noqa: PLC0415

    order = Order(
        id=_ORDER, work_package=_REPAIR_PACKAGE, aliases=(), purpose=_STATEMENT, procedure="NA"
    )
    req = RepairReq(
        id=_REPAIR_REQ,
        specialization="repair",
        held_on=_REPAIR_PACKAGE,
        problem_report=_ISSUE,
        statement=_STATEMENT,
        criteria=(Criterion(state_or_input="probe", required_outcome="probe", evidence="probe"),),
        kind="BEHAVIOR",
        revision=1,
    )
    seat = _seat_catalog(root)
    catalog = seat.model_copy(update={"orders": (order,), "reqs": (*seat.reqs, req)})
    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)
    wpl.record_work_package_transition(
        catalog,
        ledger,
        wpl.TransitionRequest(
            work_package=_REPAIR_PACKAGE,
            to_state="initiated",
            evidence=_AUTHOR,
            operator_text=_STATEMENT,
        ),
    )
    order_ledger.record_order_transition(
        catalog,
        ledger,
        order_ledger.OrderMove(
            order=_ORDER, to_state="opened", evidence=_AUTHOR, operator_text=_STATEMENT
        ),
    )
    issue = tag_out.record_tag_issue(
        catalog,
        ledger,
        tag_out.TagIssue(
            slug="producer-probe",
            order=_ORDER,
            tag_class="Danger",
            surface=f"path:{_TAG_SURFACE_PATH}",
            position="off",
            hazard=_STATEMENT,
            removal_procedure=_STATEMENT,
            source="order-work",
            check_level="C",
        ),
        mx_session_id=_AUTHOR,
        registry=_ProbeRegistry("path", _TAG_SURFACE_PATH),
    )
    order_ledger.record_order_transition(
        catalog,
        ledger,
        order_ledger.OrderMove(
            order=_ORDER,
            to_state="frozen",
            evidence=_AUTHOR,
            risk_note=_AUTHOR,
            review_receipt=_AUTHOR,
            baseline=(BaselinedReq(req=_REPAIR_REQ, revision=1),),
        ),
    )
    dispatched = run.record_work_package_dispatch(
        catalog,
        ledger,
        run.DispatchRequest(
            work_package=_REPAIR_PACKAGE,
            role=run.REPAIR,
            model=_AUTHOR,
            root=root.resolve().as_posix(),
            order=_ORDER,
        ),
    )
    dispatch_id = str(dispatched.dispatch_id)
    if event_type == "tag_clearance_authorized":
        return _observe_tag_clearance(catalog, ledger, ledger_path, issue.tag_id, dispatch_id)
    if event_type == "tag_cleared":
        return _observe_tag_clear(catalog, ledger, ledger_path, issue.tag_id, dispatch_id)
    seated = ledger_path.read_bytes()

    def write() -> object:
        return tag_out.record_tag_hang(
            ledger,
            issue.tag_id,
            dispatch_id,
            stamped_id=dispatch_id,
            mx_session_id=_AUTHOR,
        )

    write()
    _expect_refusal(write, "a tag hung twice", tag_out.TagOutError, "already hung")
    persisted = ledger_path.read_bytes()
    added = persisted[len(seated) :].decode("utf-8").splitlines()
    if not persisted.startswith(seated) or len(added) != 1:
        msg = "Writer must persist exactly one hang and nothing for a refusal"
        raise ValueError(msg)
    event = parse_typed_event(json.loads(added[0]))
    if not isinstance(event, TagHungEvent):
        msg = "Writer persisted the wrong event type"
        raise TypeError(msg)
    observed = (event.id, event.order, event.surface_name, event.issued_by_session)
    if observed != (issue.tag_id, _ORDER, _TAG_SURFACE_PATH, _AUTHOR):
        msg = "Tag record disagrees with the hang"
        raise ValueError(msg)
    return ProducerObservation(
        event_type="tag_hung",
        producer=_PRODUCERS["tag_hung"],
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _seat_inspected(catalog: Catalog, ledger: Ledger, tag_id: str) -> None:
    """Sign the tag's hanging point, as a QAI's imported inspection signs it.

    The QAI dispatch is minted by its own writer; the import's row is seated through the
    typed builder, since the probe's catalog lives in memory and the import reads it from
    disk. The row carries what the import books: the tier, the dispatch and the point.
    """
    from gzkit.ledger_events import acceptance_recorded_event  # noqa: PLC0415 - when probed
    from gzkit.mx import inspection  # noqa: PLC0415

    point = f"{tag_id}/hang"
    minted = inspection.record_inspection_dispatch(
        catalog,
        ledger,
        inspection.InspectRequest(
            work_package=_REPAIR_PACKAGE,
            order=_ORDER,
            point=point,
            model=_AUTHOR,
            root=ledger.path.resolve().parents[1].as_posix(),
        ),
        input_digest=lambda: _AUTHOR,
    )
    review = {
        "schema": "gzkit.acceptance.review.v1",
        "stage": "inspection",
        "input_digest": _AUTHOR,
        "obligation_ids": [],
        "proof_ids": [],
        "reviewer_id": _AUTHOR,
        "verdict": "accepted",
        "findings": [],
    }
    receipt = {
        "schema": "gzkit.arb.step_receipt.v1",
        "exit_status": 0,
        "run_id": "arb-step-producer-probe-inspection",
        "step": {"command": ["claude", "-p", minted.brief]},
        "stdout_tail": json.dumps(review),
        "stderr_tail": "",
    }
    ledger.append(
        acceptance_recorded_event(
            _ORDER,
            "review",
            receipt,
            check_tier="inspection",
            dispatch_id=minted.event.dispatch_id,
            point=point,
        )
    )


def _seat_hung_and_ended(catalog: Catalog, ledger: Ledger, tag_id: str, dispatch_id: str) -> None:
    """Hang the tag, inspect its hanging, commence its order and end the hanging dispatch."""
    from gzkit import order_ledger  # noqa: PLC0415 - the writers; import only when probed
    from gzkit import work_package_run as run  # noqa: PLC0415
    from gzkit.mx import tag_out  # noqa: PLC0415

    tag_out.record_tag_hang(
        ledger, tag_id, dispatch_id, stamped_id=dispatch_id, mx_session_id=_AUTHOR
    )
    _seat_inspected(catalog, ledger, tag_id)
    order_ledger.record_order_transition(
        catalog,
        ledger,
        order_ledger.OrderMove(order=_ORDER, to_state="commenced", evidence=_AUTHOR),
    )
    run.record_dispatch_end(ledger, dispatch_id, "a-probe")


def _observe_tag_clear(
    catalog: Catalog, ledger: Ledger, ledger_path: Path, tag_id: str, hanging: str
) -> ProducerObservation:
    """Authorize the clearance, book a Restoration dispatch, then clear twice.

    Returns:
        The verified observation.

    Raises:
        TypeError: The writer persisted another event type.
        ValueError: The writer booked a second clear, or a record other than the tag's.

    """
    from gzkit import work_package_run as run  # noqa: PLC0415 - the writers; import when probed
    from gzkit.mx import tag_out  # noqa: PLC0415

    _seat_hung_and_ended(catalog, ledger, tag_id, hanging)
    tag_out.record_tag_clearance(ledger, tag_id, mx_session_id=_AUTHOR)
    restoration = str(
        run.record_work_package_dispatch(
            catalog,
            ledger,
            run.DispatchRequest(
                work_package=_REPAIR_PACKAGE,
                role=run.RESTORATION,
                model=_AUTHOR,
                root=ledger_path.parents[1].resolve().as_posix(),  # the probe root
                order=_ORDER,
            ),
        ).dispatch_id
    )
    seated = ledger_path.read_bytes()

    def write() -> object:
        return tag_out.record_tag_clear(
            catalog,
            ledger,
            tag_id,
            restoration,
            "off",
            stamped_id=restoration,
            mx_session_id=_AUTHOR,
            read_refutations=lambda _order: {},
        )

    write()
    _expect_refusal(write, "a tag cleared twice", tag_out.TagOutError, "already cleared")
    persisted = ledger_path.read_bytes()
    added = persisted[len(seated) :].decode("utf-8").splitlines()
    if not persisted.startswith(seated) or len(added) != 1:
        msg = "Writer must persist exactly one clear and nothing for a refusal"
        raise ValueError(msg)
    event = parse_typed_event(json.loads(added[0]))
    if not isinstance(event, TagClearedEvent):
        msg = "Writer persisted the wrong event type"
        raise TypeError(msg)
    if (event.id, event.dispatch_id, event.hanging_dispatch_id) != (tag_id, restoration, hanging):
        msg = "Clear record disagrees with the tag and its two dispatches"
        raise ValueError(msg)
    return ProducerObservation(
        event_type="tag_cleared",
        producer=_PRODUCERS["tag_cleared"],
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _observe_tag_clearance(
    catalog: Catalog, ledger: Ledger, ledger_path: Path, tag_id: str, dispatch_id: str
) -> ProducerObservation:
    """Hang the tag, commence, end the hanging dispatch, then authorize twice.

    Returns:
        The verified observation.

    Raises:
        TypeError: The writer persisted another event type.
        ValueError: The writer booked a second clearance, or a mark other than not available.

    """
    from gzkit.mx import tag_out  # noqa: PLC0415 - the writer; import only when probed

    _seat_hung_and_ended(catalog, ledger, tag_id, dispatch_id)
    seated = ledger_path.read_bytes()

    def write() -> object:
        return tag_out.record_tag_clearance(ledger, tag_id, mx_session_id=_AUTHOR)

    write()
    _expect_refusal(write, "a clearance authorized twice", tag_out.TagOutError, "already")
    persisted = ledger_path.read_bytes()
    added = persisted[len(seated) :].decode("utf-8").splitlines()
    if not persisted.startswith(seated) or len(added) != 1:
        msg = "Writer must persist exactly one clearance and nothing for a refusal"
        raise ValueError(msg)
    event = parse_typed_event(json.loads(added[0]))
    if not isinstance(event, TagClearanceAuthorizedEvent):
        msg = "Writer persisted the wrong event type"
        raise TypeError(msg)
    observed = (event.id, event.hanging_dispatch_id, event.repair_activity)
    if observed != (tag_id, dispatch_id, "not-available") or event.hanging_dispatch_over != "ended":
        msg = "Clearance record disagrees with the hang and the dispatch's end"
        raise ValueError(msg)
    return ProducerObservation(
        event_type="tag_clearance_authorized",
        producer=_PRODUCERS["tag_clearance_authorized"],
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _commence_delivery(catalog: Catalog, ledger: Ledger) -> None:
    """Move the probe's work package to commenced on its one catalog REQ."""
    from gzkit import work_package_ledger as wpl  # noqa: PLC0415 - the writer; import only when probed

    for move in (
        wpl.TransitionRequest(
            work_package=_WORK_PACKAGE,
            to_state="initiated",
            evidence=_AUTHOR,
            operator_text=_STATEMENT,
        ),
        wpl.TransitionRequest(
            work_package=_WORK_PACKAGE,
            to_state="frozen",
            evidence=_AUTHOR,
            risk_note=_AUTHOR,
            review_receipt=_AUTHOR,
            baseline=(BaselinedReq(req=_CATALOG_REQ, revision=1),),
        ),
        wpl.TransitionRequest(work_package=_WORK_PACKAGE, to_state="commenced", evidence=_AUTHOR),
    ):
        wpl.record_work_package_transition(catalog, ledger, move)


_RUN_EVENTS = frozenset(
    {"work_package_dispatched", "work_package_blocked", "work_package_unblocked"}
)


def _probe_work_package_run(root: Path, event_type: str) -> ProducerObservation:
    """Commence a work package, then dispatch, block and unblock; each refusal is proven.

    A repair package's run is its orders', so the package-level run
    verbs are probed on the work package.

    Returns:
        The verified observation of the named event.

    Raises:
        TypeError: The writer persisted another event type.
        ValueError: The writer booked for a refusal or lost a row.

    """
    from gzkit import work_package_ledger as wpl  # noqa: PLC0415 - the writer; import only when probed
    from gzkit import work_package_run as run  # noqa: PLC0415
    from gzkit.ledger import Ledger  # noqa: PLC0415

    catalog = _seat_catalog(root)
    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)
    _commence_delivery(catalog, ledger)
    seated = ledger_path.read_bytes()
    roles = (run.IMPLEMENTER, "SpecReviewer") * (MAX_REVIEW_REWORKS + 1)
    for role in roles:
        run.record_work_package_dispatch(
            catalog,
            ledger,
            run.DispatchRequest(
                work_package=_WORK_PACKAGE,
                role=role,
                model=_AUTHOR,
                req=_CATALOG_REQ,
                root=root.resolve().as_posix(),
            ),
        )
    past_the_bound = run.DispatchRequest(
        work_package=_WORK_PACKAGE,
        role=run.IMPLEMENTER,
        model=_AUTHOR,
        req=_CATALOG_REQ,
        root=root.resolve().as_posix(),
    )
    _expect_refusal(
        lambda: run.record_work_package_dispatch(catalog, ledger, past_the_bound),
        "the rework past the bound",
        wpl.WorkPackageLedgerError,
        reason="reworks",
    )
    block = run.BlockRequest(
        trigger="operator-decision", work_package=_WORK_PACKAGE, reason=_AUTHOR, next_action=_AUTHOR
    )
    run.record_work_package_block(catalog, ledger, block, refutations={})
    no_exit = run.UnblockRequest(
        work_package=_WORK_PACKAGE, operator_text=_AUTHOR, attestor=_AUTHOR
    )
    _expect_refusal(
        lambda: run.record_work_package_unblock(catalog, ledger, no_exit),
        "an unblock at the bound naming no exit",
        wpl.WorkPackageLedgerError,
    )
    hold = no_exit.model_copy(update={"exit_taken": "hold"})
    run.record_work_package_unblock(catalog, ledger, hold)
    persisted = ledger_path.read_bytes()
    added = [
        parse_typed_event(json.loads(line))
        for line in persisted[len(seated) :].decode("utf-8").splitlines()
    ]
    if not persisted.startswith(seated) or len(added) != len(roles) + 2:
        msg = "Writers must persist one row per act and nothing for a refusal"
        raise ValueError(msg)
    event = next((row for row in added if row.event == event_type), None)
    if event is None:
        msg = "Writer persisted the wrong event type"
        raise TypeError(msg)
    blocked = next(row for row in added if isinstance(row, WorkPackageBlockedEvent))
    if blocked.at_bound != (f"{_CATALOG_REQ}@1",):
        msg = "The block must name the subject at the bound"
        raise ValueError(msg)
    return ProducerObservation(
        event_type=event_type,
        producer=_PRODUCERS[event_type],
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _observe_dispatch_end(
    ledger: Ledger, ledger_path: Path, dispatch_id: str
) -> ProducerObservation:
    """End a booked dispatch twice, end an unknown id, then a voided one.

    Returns:
        The verified observation.

    Raises:
        ValueError: The writer booked a second end of one pair, or an end of no
            live dispatch.

    """
    from gzkit import work_package_run as run  # noqa: PLC0415 - the writer; import only when probed

    seated = ledger_path.read_bytes()
    ended = run.record_dispatch_end(ledger, dispatch_id, "a-probe")
    again = run.record_dispatch_end(ledger, dispatch_id, "a-probe")
    unknown = run.record_dispatch_end(ledger, "D-0000000000000000", "a-probe")
    run.record_dispatch_void(ledger, _WORK_PACKAGE, dispatch_id, _AUTHOR)
    voided = run.record_dispatch_end(ledger, dispatch_id, "a-later")
    persisted = ledger_path.read_bytes()
    added = [
        parse_typed_event(json.loads(line))
        for line in persisted[len(seated) :].decode("utf-8").splitlines()
    ]
    if ended is None or (again, unknown, voided) != (None, None, None):
        msg = "The end writer must book one row per live dispatch and agent, none for no dispatch"
        raise ValueError(msg)
    if [row.event for row in added] != ["dispatch_ended", "dispatch_voided"]:
        msg = "The end writer must book one dispatch_ended row and nothing for a refusal"
        raise ValueError(msg)
    return ProducerObservation(
        event_type="dispatch_ended",
        producer=_PRODUCERS["dispatch_ended"],
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=ended.id,
    )


def _observe_dispatch_void(
    ledger: Ledger, ledger_path: Path, dispatch_id: str
) -> ProducerObservation:
    """Void a booked dispatch, then try it again and an unknown id.

    Returns:
        The verified observation.

    Raises:
        ValueError: A refusal booked a row, or the void left the dispatch live.

    """
    from gzkit import work_package_ledger as wpl  # noqa: PLC0415 - the writer; import only when probed
    from gzkit import work_package_run as run  # noqa: PLC0415

    seated = ledger_path.read_bytes()
    event = run.record_dispatch_void(ledger, _WORK_PACKAGE, dispatch_id, _AUTHOR)
    for target in (dispatch_id, "D-0000000000000000"):
        _expect_refusal(
            lambda target=target: run.record_dispatch_void(ledger, _WORK_PACKAGE, target, _AUTHOR),
            "a void of no live dispatch",
            wpl.WorkPackageLedgerError,
        )
    persisted = ledger_path.read_bytes()
    added = persisted[len(seated) :].decode("utf-8").splitlines()
    if len(added) != 1 or run.find_dispatch(ledger, dispatch_id) is not None:
        msg = "A void must book one row, none for a refusal, and leave no live dispatch"
        raise ValueError(msg)
    return ProducerObservation(
        event_type="dispatch_voided",
        producer=_PRODUCERS["dispatch_voided"],
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _probe_dispatch_claim(root: Path, event_type: str = "dispatch_claimed") -> ProducerObservation:
    """Commence and dispatch, then claim it twice and claim an unknown id.

    Returns:
        The verified observation.

    Raises:
        TypeError: The writer persisted another event type.
        ValueError: The writer booked a second claim of one pair, or a claim of
            no dispatch.

    """
    from gzkit import work_package_run as run  # noqa: PLC0415 - the writer; import only when probed
    from gzkit.ledger import Ledger  # noqa: PLC0415

    catalog = _seat_catalog(root)
    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)
    _commence_delivery(catalog, ledger)
    dispatched = run.record_work_package_dispatch(
        catalog,
        ledger,
        run.DispatchRequest(
            work_package=_WORK_PACKAGE,
            role=run.IMPLEMENTER,
            model=_AUTHOR,
            req=_CATALOG_REQ,
            root=root.resolve().as_posix(),
        ),
    )
    dispatch_id = str(dispatched.dispatch_id)
    if event_type == "dispatch_voided":
        return _observe_dispatch_void(ledger, ledger_path, dispatch_id)
    if event_type == "dispatch_ended":
        return _observe_dispatch_end(ledger, ledger_path, dispatch_id)
    seated = ledger_path.read_bytes()
    claimed = run.record_dispatch_claim(ledger, dispatch_id, "a-probe", "stamp")
    again = run.record_dispatch_claim(ledger, dispatch_id, "a-probe", "agent_returned")
    unknown = run.record_dispatch_claim(ledger, "D-0000000000000000", "a-probe", "stamp")
    persisted = ledger_path.read_bytes()
    added = [
        parse_typed_event(json.loads(line))
        for line in persisted[len(seated) :].decode("utf-8").splitlines()
    ]
    if again is not None or unknown is not None or len(added) != 1:
        msg = "The claim writer must book one row per dispatch and agent, and none for no dispatch"
        raise ValueError(msg)
    if claimed is None or added[0].event != "dispatch_claimed":
        msg = "Writer persisted the wrong event type"
        raise TypeError(msg)
    return ProducerObservation(
        event_type="dispatch_claimed",
        producer=_PRODUCERS["dispatch_claimed"],
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=added[0].id,
    )


def _probe_legacy_withdrawal(root: Path) -> ProducerObservation:
    """Withdraw a seated legacy unit, then try it again; the second is refused.

    Returns:
        The verified observation.

    Raises:
        TypeError: The writer persisted another event type.
        ValueError: The writer booked the wrong record or accepted the second withdrawal.

    """
    from gzkit import legacy_units  # noqa: PLC0415 - the writer; import only when probing
    from gzkit.ledger import Ledger, obpi_created_event  # noqa: PLC0415

    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    ledger = Ledger(ledger_path)
    ledger.append(obpi_created_event(_OBPI, "ADR-0.0.1"))
    seated = ledger_path.read_bytes()
    legacy_units.withdraw_legacy_unit(ledger, _OBPI, _STATEMENT, _AUTHOR)
    _expect_refusal(
        lambda: legacy_units.withdraw_legacy_unit(ledger, _OBPI, _STATEMENT, _AUTHOR),
        "a unit withdrawn twice",
        legacy_units.LegacyUnitRetiredError,
    )
    persisted = ledger_path.read_bytes()
    added = persisted[len(seated) :].decode("utf-8").splitlines()
    if not persisted.startswith(seated) or len(added) != 1:
        msg = "Writer must persist exactly one withdrawal and nothing for a refusal"
        raise ValueError(msg)
    event = parse_typed_event(json.loads(added[0]))
    if not isinstance(event, LegacyUnitWithdrawnEvent):
        msg = "Writer persisted the wrong event type"
        raise TypeError(msg)
    if (event.id, event.attestor) != (_OBPI, _AUTHOR):
        msg = "Withdrawal record disagrees with the request"
        raise ValueError(msg)
    return ProducerObservation(
        event_type="legacy_unit_withdrawn",
        producer=_PRODUCERS["legacy_unit_withdrawn"],
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


def _seat_performer(root: Path) -> tuple[Path, Ledger, Catalog, str]:
    """Seat a repair package initiated, its order commenced and an Implementer on it.

    Returns:
        The ledger's path, the ledger, the catalog and the dispatch's id.

    """
    from gzkit import order_ledger  # noqa: PLC0415 - the writers; import only when probed
    from gzkit import work_package_ledger as wpl  # noqa: PLC0415
    from gzkit import work_package_run as run  # noqa: PLC0415
    from gzkit.ledger import Ledger  # noqa: PLC0415
    from gzkit.models.catalog import Criterion, Order, RepairReq  # noqa: PLC0415

    order = Order(
        id=_ORDER, work_package=_REPAIR_PACKAGE, aliases=(), purpose=_STATEMENT, procedure="NA"
    )
    req = RepairReq(
        id=_REPAIR_REQ,
        specialization="repair",
        held_on=_REPAIR_PACKAGE,
        problem_report=_ISSUE,
        statement=_STATEMENT,
        criteria=(Criterion(state_or_input="probe", required_outcome="probe", evidence="probe"),),
        kind="BEHAVIOR",
        revision=1,
    )
    seat = _seat_catalog(root)
    catalog = seat.model_copy(update={"orders": (order,), "reqs": (*seat.reqs, req)})
    ledger_path = root / ".gzkit/ledger.jsonl"
    ledger = Ledger(ledger_path)
    wpl.record_work_package_transition(
        catalog,
        ledger,
        wpl.TransitionRequest(
            work_package=_REPAIR_PACKAGE,
            to_state="initiated",
            evidence=_AUTHOR,
            operator_text=_STATEMENT,
        ),
    )
    for move in (
        order_ledger.OrderMove(
            order=_ORDER, to_state="opened", evidence=_AUTHOR, operator_text=_STATEMENT
        ),
        order_ledger.OrderMove(
            order=_ORDER,
            to_state="frozen",
            evidence=_AUTHOR,
            risk_note=_AUTHOR,
            review_receipt=_AUTHOR,
            baseline=(BaselinedReq(req=_REPAIR_REQ, revision=1),),
        ),
        order_ledger.OrderMove(
            order=_ORDER, to_state="commenced", evidence=_AUTHOR, no_isolation=_STATEMENT
        ),
    ):
        order_ledger.record_order_transition(catalog, ledger, move)
    dispatched = run.record_work_package_dispatch(
        catalog,
        ledger,
        run.DispatchRequest(
            work_package=_REPAIR_PACKAGE,
            role=run.IMPLEMENTER,
            model=_AUTHOR,
            req=_REPAIR_REQ,
            root=root.resolve().as_posix(),
            order=_ORDER,
        ),
    )
    dispatch_id = str(dispatched.dispatch_id)
    return ledger_path, ledger, catalog, dispatch_id


def _probe_entry_book(root: Path) -> ProducerObservation:
    """Book a performer's entry on a commenced order, then again unstamped; refused.

    Returns:
        The verified observation.

    Raises:
        TypeError: The writer persisted another event type.
        ValueError: The writer booked the wrong record or the unstamped entry.

    """
    from gzkit.mx import entries  # noqa: PLC0415 - the writer; import only when probed

    ledger_path, ledger, _, dispatch_id = _seat_performer(root)
    request = entries.EntryBook(
        slug="producer-probe",
        dispatch=dispatch_id,
        description=_STATEMENT,
        before=_AUTHOR,
        after=_AUTHOR,
        witness=_AUTHOR,
    )
    seated = ledger_path.read_bytes()
    entries.record_entry_book(ledger, request, stamped_id=dispatch_id, mx_session_id=_AUTHOR)
    _expect_refusal(
        lambda: entries.record_entry_book(ledger, request, stamped_id=None, mx_session_id=_AUTHOR),
        "an entry not stamped as its performer",
        entries.EntryError,
        "not stamped",
    )
    persisted = ledger_path.read_bytes()
    added = persisted[len(seated) :].decode("utf-8").splitlines()
    if not persisted.startswith(seated) or len(added) != 1:
        msg = "Writer must persist exactly one entry and nothing for a refusal"
        raise ValueError(msg)
    event = parse_typed_event(json.loads(added[0]))
    if not isinstance(event, EntryBookedEvent):
        msg = "Writer persisted the wrong event type"
        raise TypeError(msg)
    observed = (event.id, event.order, event.work_package, event.dispatch_id)
    if observed != ("ENT-0001-producer-probe", _ORDER, _REPAIR_PACKAGE, dispatch_id):
        msg = "Entry record disagrees with the dispatch it names"
        raise ValueError(msg)
    return ProducerObservation(
        event_type="entry_booked",
        producer=_PRODUCERS["entry_booked"],
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


class _OfflineWitnesses:
    """The clear's witnesses with no network: no issue reads and no citation resolves."""

    min_occurrences = 3
    separation_hours = 24.0

    @staticmethod
    def issue_state(number: int) -> str | None:
        """Read no issue: the probe's clear cites an entry, never an issue."""

    @staticmethod
    def resolve_cite(cite: str) -> tuple[str, datetime] | None:
        """Resolve no citation: the probe's clear cites no recurrence."""


def _check_discrepancy_identity(
    event: DiscrepancyRecordedEvent | DiscrepancyClearedEvent, line: object
) -> None:
    """Refuse a booked line that is not the act probed, its own fields included.

    A record of another source or description, or a clear citing another entry,
    names the right line and order but is not the act probed (task 2's review).

    Raises:
        ValueError: The booked event disagrees with the line or order probed.

    """
    if isinstance(event, DiscrepancyClearedEvent):
        detail: object = event.entry_id
        expected: object = "ENT-0001-producer-probe"
    else:
        detail = (event.source, event.description)
        expected = (getattr(line, "source", None), getattr(line, "description", None))
    if (event.id, event.order, event.work_package, detail) != (
        "DSC-0001-producer-probe",
        _ORDER,
        _REPAIR_PACKAGE,
        expected,
    ):
        msg = "Discrepancy record disagrees with the order it names"
        raise ValueError(msg)


def _probe_discrepancy(root: Path, event_type: str = "discrepancy_recorded") -> ProducerObservation:
    """Record a line on a commenced order and clear it on an entry, each refused once.

    The record probe refuses a performer's stamped call recording what it did not find
    in the work; the clear probe refuses a stamped clear.

    Returns:
        The verified observation.

    Raises:
        TypeError: The writer persisted another event type.
        ValueError: The writer booked the wrong record or the refused act.

    """
    from gzkit.mx import discrepancies, entries  # noqa: PLC0415 - the writers; only when probed

    ledger_path, ledger, catalog, dispatch_id = _seat_performer(root)
    clearing = event_type == "discrepancy_cleared"
    if clearing:
        entries.record_entry_book(
            ledger,
            entries.EntryBook(
                slug="producer-probe",
                dispatch=dispatch_id,
                description=_STATEMENT,
                before=_AUTHOR,
                after=_AUTHOR,
                witness=_AUTHOR,
            ),
            stamped_id=dispatch_id,
            mx_session_id=_AUTHOR,
        )
    line = discrepancies.DiscrepancyRecord(
        slug="producer-probe",
        grade="due-by-event",
        due_by=_STATEMENT,
        source="left-broken",
        description=_STATEMENT,
        order=_ORDER,
    )

    def record(stamped: str | None) -> object:
        request = (
            line
            if stamped is None
            else line.model_copy(update={"order": None, "dispatch": stamped})
        )
        return discrepancies.record_discrepancy(
            catalog, ledger, request, stamped_id=stamped, mx_session_id=_AUTHOR
        )

    def clear(stamped: str | None) -> object:
        return discrepancies.record_discrepancy_clear(
            ledger,
            discrepancies.DiscrepancyClear(
                discrepancy="DSC-0001-producer-probe", entry="ENT-0001-producer-probe"
            ),
            stamped_id=stamped,
            mx_session_id=_AUTHOR,
            witnesses=_OfflineWitnesses(),
        )

    if clearing:
        record(None)
    act, case, reason = (
        (clear, "a stamped clear", "coordinator's unstamped call alone")
        if clearing
        else (record, "a performer recording what it did not find", "a find in the work alone")
    )
    seated = ledger_path.read_bytes()
    act(None)
    _expect_refusal(lambda: act(dispatch_id), case, discrepancies.DiscrepancyError, reason)
    persisted = ledger_path.read_bytes()
    added = persisted[len(seated) :].decode("utf-8").splitlines()
    if not persisted.startswith(seated) or len(added) != 1:
        msg = "Writer must persist exactly one event and nothing for a refusal"
        raise ValueError(msg)
    event = parse_typed_event(json.loads(added[0]))
    expected = DiscrepancyClearedEvent if clearing else DiscrepancyRecordedEvent
    if not isinstance(event, expected):
        msg = "Writer persisted the wrong event type"
        raise TypeError(msg)
    _check_discrepancy_identity(event, line)
    return ProducerObservation(
        event_type=event_type,
        producer=_PRODUCERS[event_type],
        status="verified",
        ledger_sha256=hashlib.sha256(persisted).hexdigest(),
        record_count=1,
        subject=event.id,
    )


_PRODUCERS = {
    "acceptance_recorded": "gzkit.acceptance_store.initialize",
    "report_published": "gzkit.reports.publish_report",
    "obpi_lock_lease_expired": "gzkit.lock_manager.reap_expired_locks",
    "mx_session_lease_renewed": "gzkit.commands.mx_cmd.mx_renew_cmd",
    "mx_marker_repaired": "gzkit.commands.mx_cmd.mx_repair_cmd",
    "mx_session_bound": "gzkit.mx.rts.record_binding",
    "outcome_transitioned": "gzkit.catalog_ledger.record_outcome_transition",
    "catalog_req_admitted": "gzkit.catalog_ledger.book_req_admission",
    "catalog_edited": "gzkit.catalog_ledger.book_edit",
    "catalog_write_finished": "gzkit.catalog_ledger.write_finish",
    "catalog_file_saving": "gzkit.models.catalog_store.save_file",
    "catalog_file_saved": "gzkit.models.catalog_store.save_file",
    "repair_req_started": "gzkit.catalog_ledger.book_req_start",
    "repair_req_start_accepted": "gzkit.catalog_ledger.book_start_acceptance",
    "outcome_specification_approved": "gzkit.catalog_ledger.book_approval",
    "adr_edition_approved": "gzkit.models.decision_ledger.book_edition_approval",
    "adr_retired": "gzkit.models.decision_ledger.book_retirement",
    "req_proof_recorded": "gzkit.catalog_ledger.record_req_proof",
    "work_package_transitioned": "gzkit.work_package_ledger.record_work_package_transition",
    "work_package_changed": "gzkit.work_package_ledger.record_work_package_change",
    "work_package_issue_closed": "gzkit.work_package_ledger.record_work_package_issue_closed",
    "work_package_dispatched": "gzkit.work_package_run.record_work_package_dispatch",
    "work_package_blocked": "gzkit.work_package_run.record_work_package_block",
    "work_package_unblocked": "gzkit.work_package_run.record_work_package_unblock",
    "dispatch_claimed": "gzkit.work_package_run.record_dispatch_claim",
    "dispatch_voided": "gzkit.work_package_run.record_dispatch_void",
    "dispatch_ended": "gzkit.work_package_run.record_dispatch_end",
    "legacy_unit_withdrawn": "gzkit.legacy_units.withdraw_legacy_unit",
    "order_transitioned": "gzkit.order_ledger.record_order_transition",
    "tag_issued": "gzkit.mx.tag_out.record_tag_issue",
    "tag_hung": "gzkit.mx.tag_out.record_tag_hang",
    "tag_clearance_authorized": "gzkit.mx.tag_out.record_tag_clearance",
    "tag_cleared": "gzkit.mx.tag_out.record_tag_clear",
    "entry_booked": "gzkit.mx.entries.record_entry_book",
    "discrepancy_recorded": "gzkit.mx.discrepancies.record_discrepancy",
    "discrepancy_cleared": "gzkit.mx.discrepancies.record_discrepancy_clear",
}


_ROOT_PROBES = {
    "report_published": _probe_report,
    "obpi_lock_lease_expired": _probe_lock_lease_expiry,
    "mx_session_lease_renewed": _probe_mx_lease_renewal,
    "mx_marker_repaired": _probe_mx_marker_repair,
    "mx_session_bound": _probe_mx_session_binding,
    "outcome_transitioned": _probe_outcome_transition,
    "catalog_req_admitted": _probe_req_admission,
    "catalog_edited": _probe_catalog_edit,
    "catalog_write_finished": _probe_write_finish,
    "catalog_file_saving": lambda root: _probe_file_save(root, "catalog_file_saving"),
    "catalog_file_saved": lambda root: _probe_file_save(root, "catalog_file_saved"),
    "repair_req_started": _probe_req_start,
    "repair_req_start_accepted": lambda root: _probe_req_start(root, "repair_req_start_accepted"),
    "outcome_specification_approved": _probe_specification_approval,
    "adr_edition_approved": _probe_adr_edition_approval,
    "adr_retired": _probe_adr_retirement,
    "req_proof_recorded": _probe_req_proof,
    "work_package_transitioned": _probe_work_package_transition,
    "work_package_changed": _probe_work_package_change,
    "work_package_issue_closed": _probe_work_package_issue_closed,
    "order_transitioned": _probe_order_transition,
    "tag_issued": _probe_tag_issue,
    "tag_hung": _probe_tag_hang,
    "tag_clearance_authorized": lambda root: _probe_tag_hang(root, "tag_clearance_authorized"),
    "tag_cleared": lambda root: _probe_tag_hang(root, "tag_cleared"),
    "entry_booked": _probe_entry_book,
    "discrepancy_recorded": _probe_discrepancy,
    "discrepancy_cleared": lambda root: _probe_discrepancy(root, "discrepancy_cleared"),
    "legacy_unit_withdrawn": _probe_legacy_withdrawal,
    "dispatch_claimed": _probe_dispatch_claim,
    "dispatch_voided": lambda root: _probe_dispatch_claim(root, "dispatch_voided"),
    "dispatch_ended": lambda root: _probe_dispatch_claim(root, "dispatch_ended"),
}


def probe_producer(event_type: str) -> ProducerObservation:
    """Run the registered producer now; unsupported and failed probes grant no credit."""
    if event_type not in _PRODUCERS:
        return ProducerObservation(event_type=event_type, status="unsupported")
    try:
        with tempfile.TemporaryDirectory(prefix="gzkit-ledger-producer-") as directory:
            root = Path(directory)
            if event_type in _ROOT_PROBES:
                return _ROOT_PROBES[event_type](root)
            if event_type in _RUN_EVENTS:
                return _probe_work_package_run(root, event_type)
            _prepare_acceptance_project(root)
            acceptance_store.initialize(root, _OBPI, _AUTHOR)
            return _observe_acceptance_contract(root)
    except Exception as exc:  # noqa: BLE001 - a broken producer must fail this observation closed
        return ProducerObservation(
            event_type=event_type,
            producer=_PRODUCERS[event_type],
            status="failed",
            error=f"{type(exc).__name__}: {exc}",
        )
