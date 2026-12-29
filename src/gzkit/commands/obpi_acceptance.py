"""Execute and record requirement proof and independent acceptance reviews."""

import json
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from gzkit.acceptance_context import build_review_context
from gzkit.acceptance_execution import prove
from gzkit.acceptance_package import is_work_id
from gzkit.acceptance_store import (
    acceptance_ledger,
    acceptance_verb,
    initialize,
    inspector_stop_booking,
    load_history,
    record_human_review,
    record_proof,
    record_review,
    resolve_brief,
)
from gzkit.arb.paths import receipts_root
from gzkit.cli.helpers.exit_codes import EXIT_USER_ERROR
from gzkit.commands.common import get_project_root
from gzkit.commands.obpi_precomplete import ObpiEntryError, resolve_obpi_at_entry
from gzkit.commands.open_session import open_session_id
from gzkit.commands.validate_cmd import dispatch_validator_scope
from gzkit.config import GzkitConfig
from gzkit.core.domain.identifiers import (
    RoRecordId,
    WoRecordId,
    legacy_order_key,
    package_short,
)
from gzkit.models.catalog import load_catalog
from gzkit.pipeline_runtime import RunCrossing, record_run_position
from gzkit.registries import RegistryError


class InitRequiresAuthorError(ValueError):
    """``acceptance init`` was run without ``--author``."""

    def __init__(self) -> None:
        """Build the fixed message."""
        super().__init__("init requires --author naming the implementing session")


class UnknownAcceptanceActionError(ValueError):
    """An acceptance action or status stage outside the supported set was requested."""

    def __init__(self) -> None:
        """Build the fixed message."""
        super().__init__("Use init, prove, review or status with stage2/stage4")


class ProveRequiresSpecError(ValueError):
    """``acceptance prove`` was run with neither one ``--req`` nor a ``--spec``."""

    def __init__(self) -> None:
        """Build the fixed message."""
        super().__init__("prove requires --req naming one requirement, with --receipt, or a --spec")


class AcceptanceNotInitializedError(ValueError):
    """A proof was recorded before ``acceptance init`` recorded a contract."""

    def __init__(self) -> None:
        """Build the fixed message."""
        super().__init__("Run acceptance init before recording a proof")


class ReviewRequiresReceiptError(ValueError):
    """``acceptance review`` was run without a bare ARB run ID as ``--receipt``."""

    def __init__(self) -> None:
        """Build the fixed message."""
        super().__init__("review requires --receipt with an ARB run ID")


class ReceiptIdentityMismatchError(ValueError):
    """A receipt file's recorded run ID disagrees with its filename."""

    def __init__(self) -> None:
        """Build the fixed message."""
        super().__init__("Receipt filename and execution identity disagree")


class HumanReviewRequiresRulingError(ValueError):
    """``acceptance human-review`` was run without ``--attestor`` and ``--ruling``."""

    def __init__(self) -> None:
        """Build the fixed message."""
        super().__init__("human-review requires --attestor and the operator's verbatim --ruling")


class ProofRequest(BaseModel):
    """What a proof records; contains no caller-supplied results."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    req_id: str = Field(..., min_length=1, description="Canonical acceptance requirement")
    receipt: str | None = Field(None, description="ARB run ID of the requirement's test run")
    selectors: list[str] = Field(default_factory=list, description="Its tests; default all run")
    environment_keys: list[str] = Field(
        default_factory=list, description="Environment dependencies necessary to this proof claim"
    )


def obpi_acceptance_cmd(
    *,
    obpi_id: str,
    action: str,
    author: str | None = None,
    specification: str | None = None,
    receipt: str | None = None,
    stage: str = "stage4",
    as_json: bool = False,
    req_ids: list[str] | None = None,
    attestor: str | None = None,
    ruling: str | None = None,
) -> int:
    """Use the same durable records for Stage 2, 4a, 4b and completion.

    Exit codes: ``0`` when the action succeeded, ``3`` when acceptance is
    blocked, and ``1`` when ``review`` or ``human-review`` is given an id the
    launcher's resolver cannot give to exactly one OBPI with a brief on disk
    (OBPI-0.35.0-15, operator ruling 2026-10-12 on Open Design Question 20).
    That refusal is a user error and prints the resolver's own message:
    nothing is read, imported or recorded.

    Returns:
        Exit code: 0 on success, 3 when acceptance is blocked, ``EXIT_USER_ERROR`` (1) when the OBPI
        id cannot be resolved.

    """
    root = get_project_root()
    try:
        result, successful = _execute(
            root,
            _stored_run_id(root, obpi_id),
            action,
            author=author,
            specification=specification,
            receipt=receipt,
            stage=stage,
            req_ids=req_ids,
            attestor=attestor,
            ruling=ruling,
        )
    except ObpiEntryError as exc:
        print(json.dumps({"error": str(exc)}) if as_json else str(exc))  # noqa: T201
        return EXIT_USER_ERROR
    except (ValueError, OSError, KeyError) as exc:
        message = (
            f"Acceptance blocked: {str(exc).rstrip('.')}. GHI #985 and T1/T2/T3 require current, "
            "executed proof and receipt-bound independent closure. Use "
            f"`{acceptance_verb(obpi_id)} {obpi_id} status` to inspect the retained obligations; "
            "repair or record the named evidence through the existing pipeline."
        )
        print(json.dumps({"error": message}) if as_json else message)  # noqa: T201
        return 3
    print(json.dumps(result, indent=2))  # noqa: T201 — JSON is the handoff contract
    return 0 if successful else 3


def _names_a_run(name: str) -> bool:
    """Say whether the identifier module reads a name as a package's or an order's.

    Returns:
        True for a package's or order's id or short form, an old drydock name or an `ORD-`
        id; False for an OBPI id and anything else.

    """
    if package_short(name) is not None or legacy_order_key(name) is not None:
        return True
    return any(
        isinstance(kind.parse(name), kind) or isinstance(kind.parse_short(name), int)
        for kind in (WoRecordId, RoRecordId)
    )


def _stored_run_id(root: Path, name: str) -> str:
    """Read a package's or order's name to the id the store holds it under (GHI #1302).

    An old name or short form reaches its record, so the acceptance rows are kept under
    the stored id (requirements model § 13.3). An OBPI id never reaches the catalog: it
    stays keyed as typed (OBPI-0.35.0-15), and so does a name no record answers.

    Returns:
        The stored id, or the name as typed.

    Raises:
        ValueError: The catalog is unreadable; acceptance is blocked on the store, as
            :func:`resolve_brief` refuses it.

    """
    if not _names_a_run(name):
        return name
    try:
        catalog = load_catalog(root)
    except RegistryError as exc:
        raise ValueError(str(exc)) from exc
    resolved = catalog.stored_ids({"work_package": name, "order": name})
    package, order = resolved["work_package"], resolved["order"]
    return package if package != name else order


def _execute(
    root: Path,
    obpi_id: str,
    action: str,
    *,
    author: str | None,
    specification: str | None,
    receipt: str | None,
    stage: str,
    req_ids: list[str] | None = None,
    attestor: str | None = None,
    ruling: str | None = None,
) -> tuple[dict[str, Any], bool]:
    """Keep executable producers separate from status presentation.

    A review import marks a boundary of the run, so ``review`` and
    ``human-review`` name the OBPI once, here, by the launcher's resolver
    before anything is read or imported (:func:`resolve_obpi_at_entry`). The
    boundary is recorded under the id it returns. The acceptance records stay
    keyed by an OBPI's ``obpi_id`` as typed, and ``init``, ``prove`` and
    ``status`` resolve nothing; a package's or order's name was already read to
    its stored id at the verb's entry (:func:`_stored_run_id`). A work package has
    no launch, so it marks no boundary: its position is replayed from its own rows
    (ruling 18).

    Returns:
        Tuple of (result payload dict, whether the action succeeded).

    Raises:
        ObpiEntryError: when ``review`` or ``human-review`` is given an id that
            names no single OBPI with a brief on disk.
        InitRequiresAuthorError: when ``init`` is given no ``author``.
        UnknownAcceptanceActionError: when the action or status stage is unsupported.

    """
    if action in ("review", "human-review"):
        launch_id = None if is_work_id(obpi_id) else resolve_obpi_at_entry(root, obpi_id)[0]
        if action == "review":
            return _execute_review(root, obpi_id, receipt, launch_id)
        return _execute_human_review(root, obpi_id, attestor, ruling, launch_id)
    if action == "init":
        if author in {None, ""}:
            raise InitRequiresAuthorError
        contract = initialize(root, obpi_id, author)
        return contract.model_dump(mode="json"), True
    if action == "prove":
        return _execute_proof(root, obpi_id, _proof_request(specification, receipt, req_ids))
    if action != "status" or stage not in ("stage2", "stage4"):
        raise UnknownAcceptanceActionError
    return _status_report(root, obpi_id, stage, req_ids)


def _captured_receipt(root: Path, receipt: str) -> dict[str, Any]:
    """Read one ARB receipt by its bare run ID.

    Returns:
        The captured receipt.

    Raises:
        ReceiptIdentityMismatchError: The receipt's run ID disagrees with its filename.

    """
    config = GzkitConfig.load(root / ".gzkit.json")
    path = receipts_root(config=config, project_root=root) / f"{receipt}.json"
    captured = json.loads(path.read_text(encoding="utf-8"))
    if captured.get("run_id") != receipt:
        raise ReceiptIdentityMismatchError
    return captured


def _proof_request(
    specification: str | None, receipt: str | None, req_ids: list[str] | None
) -> ProofRequest:
    """Read a proof request from `--req` and `--receipt`, or from a `--spec` file."""
    if specification not in {None, ""}:
        return ProofRequest.model_validate_json(Path(specification).read_text(encoding="utf-8"))
    if req_ids is None or len(req_ids) != 1:
        raise ProveRequiresSpecError
    return ProofRequest(req_id=req_ids[0], receipt=receipt)


def _execute_proof(root: Path, obpi_id: str, request: ProofRequest) -> tuple[dict[str, Any], bool]:
    """Record a requirement's proof from its test receipt; a failed run records nothing."""
    if request.receipt is not None and Path(request.receipt).name != request.receipt:
        raise ReviewRequiresReceiptError
    if load_history(root, obpi_id).contract is None:
        raise AcceptanceNotInitializedError
    proof = prove(
        root,
        resolve_brief(root, obpi_id),
        request.req_id,
        receipt=None if request.receipt is None else _captured_receipt(root, request.receipt),
        selectors=request.selectors,
        environment_keys=tuple(request.environment_keys),
        dispatch_scope=dispatch_validator_scope,
    )
    record_proof(root, obpi_id, proof)
    return proof.model_dump(mode="json"), proof.valid


def _record_review_round(root: Path, launch_id: str | None) -> None:
    """Record the boundary a successful review import marks (OBPI-0.35.0-15).

    Called for an adversarial review and for a human review only (operator
    ruling 2026-10-11, Open Design Question 7): a spec or quality review is
    imported during Stage 2 and marks no boundary. An import is a check, so it
    is recorded inside the stage the run has reached and never moves it
    (Question 9). Nothing is recorded unless a pipeline run is in flight for
    ``launch_id``, and a refused import never reaches this call.

    ``launch_id`` is the id the launcher's resolver gave the id as typed, at
    the command's entry (operator rulings 2026-10-12, Open Design Questions 19
    and 20), so a review imported under any spelling the launcher accepts
    lands on the launch's id. There is no fallback to the id as typed: an id
    the resolver cannot name is refused before the import. A work package
    passes None and records nothing.
    """
    if launch_id is None:
        return
    record_run_position(root, launch_id, RunCrossing(boundary="acceptance-review"))


def _execute_review(
    root: Path, obpi_id: str, receipt: str | None, launch_id: str | None
) -> tuple[dict[str, Any], bool]:
    """Resolve the named transport receipt and retain its independent judgment.

    The review is stored under ``obpi_id`` as typed; an adversarial review's
    boundary is recorded under ``launch_id``, the resolver's id for it.

    Returns:
        Tuple of (recorded review as a JSON-ready dict, True).

    Raises:
        ReviewRequiresReceiptError: When ``receipt`` is not a bare ARB run ID.

    """
    if receipt in {None, ""} or Path(receipt).name != receipt:
        raise ReviewRequiresReceiptError
    review = record_review(
        root,
        obpi_id,
        _captured_receipt(root, receipt),
        read_session=lambda: open_session_id(
            root,
            acceptance_ledger(root).path,
            why=(
                "to book the inspector's lines under. Each line records the MX session open "
                "at it (RP-12 rulings 9 and 251)"
            ),
            again="import the review",
        ),
    )
    if review.stage == "adversarial":
        _record_review_round(root, launch_id)
    payload = review.model_dump(mode="json")
    # Ruling 235: the deficiency stop a refuted inspection leaves standing prints its booking.
    booked = inspector_stop_booking(root, obpi_id) if review.stage == "inspection" else None
    if booked is not None:
        payload["stop_booked_at"] = booked
    return payload, True


def _execute_human_review(
    root: Path, obpi_id: str, attestor: str | None, ruling: str | None, launch_id: str | None
) -> tuple[dict[str, Any], bool]:
    """Record an explicitly supplied operator ruling against current proof.

    The ruling is stored under ``obpi_id`` as typed; its boundary is recorded
    under ``launch_id``, the resolver's id for it.

    Returns:
        Tuple of (recorded human review as a JSON-ready dict, True).

    Raises:
        HumanReviewRequiresRulingError: When ``attestor`` or ``ruling`` is missing.

    """
    if attestor in {None, ""} or ruling in {None, ""}:
        raise HumanReviewRequiresRulingError
    review = record_human_review(
        root, obpi_id, attestor=attestor, ruling=ruling, dispatch_scope=dispatch_validator_scope
    )
    _record_review_round(root, launch_id)
    return review.model_dump(mode="json"), True


def _status_report(
    root: Path, obpi_id: str, stage: Literal["stage2", "stage4"], req_ids: list[str] | None
) -> tuple[dict[str, Any], bool]:
    """Assemble the current contract and retained evidence alongside readiness."""
    context = build_review_context(
        root,
        obpi_id,
        stage=stage,
        obligation_ids=tuple(req_ids) if req_ids not in (None, []) else None,
        dispatch_scope=dispatch_validator_scope,
    )
    return context.model_dump(mode="json"), context.ready
