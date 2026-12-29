"""Record acceptance proof against canonical obligations (GHI #985).

A BEHAVIOR proof records a test run the developer already made, from its ARB
receipt: which tests ran, that they passed and on which commit. Nothing here runs a
test or changes a file, and a proof ages only when its requirement does (operator
ruling 2026-12-29). Independent review still judges whether a test expresses the
requirement.
"""

import hashlib
import json
import os
import re
import uuid
from pathlib import Path
from typing import Any

import yaml

from gzkit.acceptance import Obligation, Proof
from gzkit.acceptance_package import PackageContract, binds_by_mutation
from gzkit.config import GzkitConfig
from gzkit.frontmatter import read_frontmatter
from gzkit.governance.req_coverage import discover_covers
from gzkit.req_kind_fence import resolve_fence_proof
from gzkit.req_kind_support import ScopeDispatcher, resolve_support_proof
from gzkit.triangle import extract_reqs_from_brief
from gzkit.unit_run_provenance import read_test_observations


class AcceptanceInputEscapeError(ValueError):
    """An acceptance input path resolves outside the project root."""

    def __init__(self, path: Path) -> None:
        """Build the refusal message from ``path``."""
        self.path = path
        super().__init__(f"Acceptance input escapes project: {path}")


class UnreadableBriefFrontmatterError(ValueError):
    """A brief's frontmatter cannot be read."""

    def __init__(self, brief: Path) -> None:
        """Build the refusal message from ``brief``."""
        self.brief = brief
        super().__init__(f"Brief frontmatter is not readable: {brief}")


class UnidentifiedBriefError(ValueError):
    """A brief's frontmatter names no ID or no parent ADR."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Acceptance requires an identified brief and parent ADR")


class NonUniqueRequirementsError(ValueError):
    """A brief parses to no requirements or to repeated requirement IDs."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Acceptance requires unique parsed requirements")


class RequirementRosterMismatchError(ValueError):
    """A brief's `reqs:` roster disagrees with its parsed acceptance criteria."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Brief requirement roster disagrees with parsed acceptance criteria")


class UndeclaredProofKindError(ValueError):
    """An acceptance obligation declares no proof kind."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Every acceptance obligation must declare its proof kind")


class ParentAdrResolutionError(ValueError):
    """A brief's parent ADR resolves to no file or to more than one."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Acceptance requires exactly one canonical parent ADR")


class TestReceiptRequiredError(ValueError):
    """A BEHAVIOR proof names no receipt of a test run."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__(
            "No proof: name the receipt of a run of this requirement's tests. Run them with "
            "`uv run gz arb step --name unittest --max-output-chars -1 -- uv run -m unittest "
            "<test ids> -v`, then pass the run ID it prints as --receipt"
        )


class NotATestReceiptError(ValueError):
    """The receipt a proof names records no unittest run that lists its tests."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__(
            "No proof: the receipt records no unittest run that names its tests. Run unittest "
            "with -v, under `gz arb step --max-output-chars -1`"
        )


class TestsNotPassedError(ValueError):
    """The recorded test run failed, or did not run a test the proof names."""

    def __init__(self, failed: list[str], missing: list[str]) -> None:
        """Build the refusal message from the tests that failed and those not run."""
        self.failed, self.missing = failed, missing
        parts = [f"these tests failed: {', '.join(failed)}"] if failed else []
        if missing:
            parts.append(f"these tests did not run: {', '.join(missing)}")
        super().__init__(f"No proof: {'; '.join(parts) or 'the test run did not succeed'}")


class UncoveringSelectorError(ValueError):
    """A test selector does not cover the nominated requirement."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Every full test selector must cover the nominated requirement")


class NonCanonicalObligationError(ValueError):
    """A proof is requested for a requirement that is not a canonical obligation."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Requirement is not a canonical acceptance obligation")


class ExecutionConditionKeyError(ValueError):
    """An execution condition key is empty or is not an environment variable name."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Execution condition keys must be nonempty environment names")


class NonBehaviorControlError(ValueError):
    """A non-BEHAVIOR obligation is given a test receipt or test selectors."""

    def __init__(self) -> None:
        """Build the fixed refusal message."""
        super().__init__("Non-BEHAVIOR obligations use their canonical proof resolver")


#: What acceptance reads a contract from: a brief, or a work package (RO-14 act 5).
AcceptanceSource = Path | PackageContract

# These sections carry workflow history, not the contract being accepted. All
# other sections are conservatively included, including unknown new headings.
_NARRATIVE = (
    "evidence",
    "human attestation",
    "attestation block",
    "completion checklist",
    "tracked defects",
    "review history",
    "historical",
    "step 4",
    "stage 4",
)


def _json(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def proof_claim_digest(root: Path, payload: dict[str, Any]) -> str:
    """Fingerprint specification and results, excluding only occurrence noise.

    Keep control outcomes, actual assertion output, selectors and invocation.
    Unittest elapsed time and isolated cache paths do not change the claim.
    Versioned fingerprints are produced afresh, never inferred for legacy rows.

    Returns:
        "v1:" followed by the SHA-256 of the canonical JSON of the payload with elapsed times, the
        project path and `pycache_prefix` keys normalised away.

    """

    def stable(value: object) -> object:
        if isinstance(value, dict):
            return {key: stable(item) for key, item in value.items() if key != "pycache_prefix"}
        if isinstance(value, list):
            return [stable(item) for item in value]
        if isinstance(value, str):
            return re.sub(r"(Ran \d+ tests? in )\d+(?:\.\d+)?s", r"\1<elapsed>s", value).replace(
                str(root.resolve()), "<project>"
            )
        return value

    return "v1:" + _sha(_json(stable(payload)).encode())


def execution_conditions_digest(keys: tuple[str, ...]) -> str:
    """Hash only explicitly declared environment dependencies, without exposing values."""
    return _sha(_json({key: os.environ.get(key) for key in keys}).encode())


def _inside(root: Path, path: Path) -> Path:
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise AcceptanceInputEscapeError(path)
    return resolved


def _normative_body(content: str) -> str:
    """Retain normative sections while excluding explicit evidence/history sections."""
    lines: list[str] = []
    excluded = False
    fence: str | None = None
    for line in content.splitlines():
        stripped = line.strip()
        marker = re.match(r"^(`{3,}|~{3,})(.*)$", stripped)
        if marker:
            delimiter, suffix = marker.groups()
            if fence is None:
                fence = delimiter
            elif delimiter[0] == fence[0] and len(delimiter) >= len(fence) and not suffix.strip():
                fence = None
        if fence is None and line.startswith("## "):
            title = line[3:].strip().casefold()
            excluded = title in _NARRATIVE
        if not excluded:
            # Completion checkbox state is accounting, not changed intent.
            lines.append(re.sub(r"^(-\s+)\[[xX ]\]", r"\1[ ]", line))
    return "\n".join(lines).strip()


def _frontmatter_parts(content: str) -> tuple[str, str]:
    lines = content.replace("\ufeff", "").splitlines()
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    return "\n".join(lines[1:end]), "\n".join(lines[end + 1 :])


def _brief_contract(root: Path, brief_path: AcceptanceSource) -> dict[str, Any]:
    if isinstance(brief_path, PackageContract):
        return brief_path.contract
    brief = _inside(root, brief_path)
    content = brief.read_text(encoding="utf-8")
    frontmatter = read_frontmatter(content)
    if not frontmatter.is_readable:
        raise UnreadableBriefFrontmatterError(brief)
    raw, body = _frontmatter_parts(content)
    metadata = yaml.safe_load(raw)
    if not isinstance(metadata, dict) or not metadata.get("id") or not metadata.get("parent"):
        raise UnidentifiedBriefError
    reqs = extract_reqs_from_brief(content, parent_obpi=metadata["id"])
    ids = [str(req.id) for req in reqs]
    roster = metadata.get("reqs")
    if not reqs or len(ids) != len(set(ids)):
        raise NonUniqueRequirementsError
    if not isinstance(roster, list) or len(roster) != len(ids) or set(roster) != set(ids):
        raise RequirementRosterMismatchError
    if any(req.taxonomy_kind is None for req in reqs):
        raise UndeclaredProofKindError
    config = GzkitConfig.load(root / ".gzkit.json")
    adr_root = _inside(root, Path(config.paths.adrs))
    candidates = list(adr_root.rglob(f"{metadata['parent']}.md"))
    if len(candidates) != 1:
        raise ParentAdrResolutionError
    parent = _inside(root, candidates[0])
    parent_content = parent.read_text(encoding="utf-8")
    if read_frontmatter(parent_content).is_readable:
        parent_content = _frontmatter_parts(parent_content)[1]
    return {
        "brief": brief.relative_to(root.resolve()).as_posix(),
        "id": metadata["id"],
        "parent": metadata["parent"],
        "brief_contract": _normative_body(body),
        "metadata": {
            key: metadata[key]
            for key in (
                "lane",
                "kind",
                "sensitivity",
                "allowed_paths",
                "denied_paths",
                "verification",
            )
            if key in metadata
        },
        "parent_path": parent.relative_to(root.resolve()).as_posix(),
        "parent_contract": _normative_body(parent_content),
        "requirements": [
            {"id": str(r.id), "kind": r.taxonomy_kind, "statement": r.description} for r in reqs
        ],
    }


def canonical_obligations(root: Path, brief_path: AcceptanceSource) -> list[Obligation]:
    """Read obligations through the existing REQ parser and validate its complete roster."""
    root = root.resolve()
    contract = _brief_contract(root, brief_path)
    digest = _sha(_json(contract).encode())
    authority = contract.get("authority", f"{contract['brief']}#acceptance-criteria")
    return [
        Obligation.model_validate(
            {
                "id": req["id"],
                "kind": req["kind"],
                "statement": req["statement"],
                "authority": authority,
                "contract_digest": digest,
            }
        )
        for req in contract["requirements"]
    ]


def digest_components(root: Path, brief_path: AcceptanceSource) -> dict[str, str]:
    """Return the term :func:`input_digest` composes: the requirement's contract.

    Returns:
        Mapping with a "contract" digest of the approved contract.

    """
    contract = _brief_contract(root.resolve(), brief_path)
    return {"contract": _sha(_json(contract).encode())}


def input_digest(root: Path, brief_path: AcceptanceSource) -> str:
    """Hash what a proof and a review are of: the approved contract, and nothing else.

    A change to code or tests ages no proof (operator ruling 2026-12-29): the proof says
    which commit its tests passed on, and the scheduled full suite catches what breaks
    later. The process's environment is not hashed either (GHI #989).

    Returns:
        SHA-256 hex digest of the canonical JSON of the digest components.

    """
    return _sha(_json(digest_components(root, brief_path)).encode())


def _covering_selectors(root: Path, req_id: str) -> set[str]:
    config = GzkitConfig.load(root / ".gzkit.json")
    result: set[str] = set()
    for ref in discover_covers(req_id, _inside(root, Path(config.paths.tests_root))):
        path = _inside(root, Path(ref.file_path))
        module = ".".join(path.relative_to(root).with_suffix("").parts)
        result.add(f"{module}.{ref.qualified_name}")
    return result


def _behavior_evidence(
    root: Path, req_id: str, receipt: dict[str, Any] | None, selectors: list[str]
) -> tuple[dict[str, Any], list[str]]:
    """Read a passing test run from its receipt; nothing is run here.

    Returns:
        The evidence payload (command, receipt, commit, tests) and the tests the proof
        names: those given, or every test the run executed.

    Raises:
        TestReceiptRequiredError: No receipt was given.
        NotATestReceiptError: The receipt is not of a unittest run that names its tests.
        TestsNotPassedError: The run failed, or a named test did not run.
        UncoveringSelectorError: A brief's requirement names a test that does not cover it.

    """
    if receipt is None:
        raise TestReceiptRequiredError
    step = receipt.get("step")
    command = step.get("command") if isinstance(step, dict) else None
    if not isinstance(command, list) or not any("unittest" in str(part) for part in command):
        raise NotATestReceiptError
    output = f"{receipt.get('stdout_tail', '')}\n{receipt.get('stderr_tail', '')}"
    executed, failures, count = read_test_observations(output)
    missing = sorted(set(selectors) - executed)
    if receipt.get("exit_status") != 0 or failures or (executed and missing):
        raise TestsNotPassedError(failures, missing)
    if not executed or not count:
        raise NotATestReceiptError
    named = sorted(set(selectors)) or sorted(executed)
    # A catalog REQ has no `@covers` scan; the reviewer judges that its tests express it.
    if not binds_by_mutation(req_id) and not set(named).issubset(_covering_selectors(root, req_id)):
        raise UncoveringSelectorError
    return {
        "command": command,
        "receipt": receipt.get("run_id"),
        "git": receipt.get("git"),
        "tests": named,
        "tests_run": count,
    }, named


def prove(
    root: Path,
    brief_path: AcceptanceSource,
    req_id: str,
    *,
    receipt: dict[str, Any] | None = None,
    selectors: list[str] | None = None,
    environment_keys: tuple[str, ...] = (),
    dispatch_scope: ScopeDispatcher,
) -> Proof:
    """Record a requirement's proof from its channel, running no test.

    A BEHAVIOR obligation's *receipt* is the captured run of its tests. A SUPPORT obligation's
    cited validator scope runs through *dispatch_scope*, which the command layer supplies
    (GHI #1267, item (c)).

    Returns:
        The proof record: valid only when the channel passed.

    Raises:
        NonCanonicalObligationError: *req_id* is not one of the brief's obligations.
        ExecutionConditionKeyError: an environment key is empty or holds ``=``.
        NonBehaviorControlError: a test receipt was given for a non-BEHAVIOR obligation.

    """
    root = root.resolve()
    obligations = {item.id: item for item in canonical_obligations(root, brief_path)}
    if req_id not in obligations:
        raise NonCanonicalObligationError
    obligation = obligations[req_id]
    if any(not key.strip() or "=" in key for key in environment_keys):
        raise ExecutionConditionKeyError
    environment_keys = tuple(sorted(set(environment_keys)))
    conditions = execution_conditions_digest(environment_keys)
    selectors = selectors or []
    payload: dict[str, object]
    if obligation.kind == "BEHAVIOR":
        payload, selectors = _behavior_evidence(root, req_id, receipt, selectors)
        valid = True
    else:
        if receipt is not None or selectors:
            raise NonBehaviorControlError
        if obligation.kind == "SUPPORT":
            result = resolve_support_proof(
                obligation.statement, root, dispatch_scope=dispatch_scope, req_id=req_id
            )
            resolver = "gzkit.req_kind_support.resolve_support_proof"
        else:
            result = resolve_fence_proof(req_id, root, obligation.statement)
            resolver = "gzkit.req_kind_fence.resolve_fence_proof"
        payload = {"resolver": resolver, "result": result}
        valid = result == "pass"
    payload.update({"environment_keys": environment_keys, "conditions_digest": conditions})
    return Proof(
        id=f"proof-{uuid.uuid4().hex}",
        obligation_id=req_id,
        contract_digest=obligation.contract_digest,
        input_digest=input_digest(root, brief_path),
        selectors=tuple(selectors),
        evidence=_json(payload),
        valid=valid,
        claim_digest=proof_claim_digest(root, payload) if valid else None,
        environment_keys=environment_keys,
        conditions_digest=conditions,
    )
