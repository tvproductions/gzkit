"""The identity seam's resolver: which artifact an id names, and its parent.

Drydock RO-2 tranche 1 (`docs/governance/harbor-ro2-identity-seam.md` § The seam,
items 2 and 3). The grammar bodies live beside this module in
:mod:`gzkit.core.models`; this module answers the two questions every reader used
to answer for itself from an id's spelling:

- :func:`resolve` names the canonical id, its kind, and whether it is active,
  parked or withdrawn. It follows the rename fold, expands a short id only across
  a ``-`` separator through :func:`gzkit.artifact_prefix.active_prefix_matches`,
  and fails closed with every candidate named when an id stays ambiguous. It never
  takes a first match, and no width enters the match, so ``OBPI-0.1.0-1`` never
  names ``OBPI-0.1.0-10-…``.
- :func:`parent_of` reads stored fields: an ADR's or OBPI's ``parent`` from the
  ledger graph, else an OBPI's brief frontmatter, and a REQ's owning brief.
  Deriving a parent from an id's spelling survives only in
  :func:`_parent_by_spelling`, the one marked fallback, and every link it makes
  says ``source="spelling"`` so it can be counted while RO-3's ``member_of`` lands.
- A catalog ``REQ-nnnn-<slug>`` (drydock RO-3 tranche 3; RP-0002) resolves only from the catalog,
  and its parent is the outcome its ``member_of`` names, or for a repair REQ the
  package it is held on (RP-12 ruling 45) (``source="catalog"``).
  Its owner is never read from a brief or from its spelling.

The resolver is pure over an :class:`IdentityContext`; :func:`load_identity_context`
takes the ledger and the project root as parameters and is the only reader of
either (`hexagonal-architecture.md` rule 4).
"""

import re
from collections.abc import Iterable, Mapping
from contextlib import suppress
from pathlib import Path
from typing import Any, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field

from gzkit.artifact_prefix import active_prefix_matches
from gzkit.core.domain.identifiers import AdrEdition, AdrRecordId
from gzkit.core.models import IdKind, id_kind, spelled_chain, spelled_parent
from gzkit.frontmatter import read_frontmatter
from gzkit.kernel import ValidationErrors
from gzkit.models.catalog import CATALOG_FILES, REQ_ID_PATTERN, load_catalog
from gzkit.obpi_lifecycle import fold_renames
from gzkit.registries import registry_path
from gzkit.triangle import extract_reqs_from_brief

__all__ = [
    "IdResolutionError",
    "IdentityContext",
    "LedgerReader",
    "ParentLink",
    "Resolution",
    "ancestor_id",
    "ancestor_of",
    "brief_files",
    "ledger_identity_context",
    "load_identity_context",
    "parent_of",
    "resolve",
    "resolve_full",
]

State = Literal["active", "parked", "withdrawn"]

_CATALOG_REQ = re.compile(REQ_ID_PATTERN)


class IdResolutionError(ValueError):
    """An id names no artifact, or more than one; ``candidates`` names them."""

    def __init__(self, identifier: str, message: str, candidates: Iterable[str] = ()) -> None:
        """Carry the id and the candidates it could name, sorted."""
        self.identifier = identifier
        self.candidates = tuple(sorted(candidates))
        super().__init__(message)


class Resolution(BaseModel):
    """The artifact an id names."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    identifier: str = Field(..., description="The id as the caller gave it")
    canonical_id: str = Field(..., description="The id the artifact is recorded under")
    kind: IdKind = Field(..., description="ADR, OBPI, REQ or TASK")
    state: State = Field(..., description="active, parked or withdrawn")


class ParentLink(BaseModel):
    """An artifact's parent and where the seam read it."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    parent_id: str = Field(..., description="The parent's id")
    source: Literal["ledger", "brief", "catalog", "spelling"] = Field(
        ..., description="A stored field (ledger, brief, catalog) or the marked spelling fallback"
    )


class IdentityContext(BaseModel):
    """Everything the resolver reads, gathered once by :func:`load_identity_context`."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    graph: dict[str, dict[str, Any]] = Field(..., description="Ledger artifact graph")
    renames: dict[str, str] = Field(default_factory=dict, description="Folded renames")
    brief_parents: dict[str, str] = Field(
        default_factory=dict, description="Brief frontmatter id -> its parent field"
    )
    req_owners: dict[str, tuple[str, ...]] = Field(
        default_factory=dict, description="REQ id -> frontmatter ids of the briefs listing it"
    )
    task_obpis: dict[str, str] = Field(
        default_factory=dict, description="Started TASK id -> its task_started obpi_id"
    )
    catalog_members: dict[str, str] = Field(
        default_factory=dict,
        description=(
            "Catalog REQ-nnnn-<slug> -> its outcome, or the repair package a repair REQ is held on"
        ),
    )
    decisions: dict[str, str] = Field(
        default_factory=dict,
        description="Classic ADR short form ADR-nnnn -> its decision id, ADR-nnnn-<slug>",
    )


class LedgerReader(Protocol):
    """The two ledger reads the loader needs."""

    def get_artifact_graph(self) -> Mapping[str, Mapping[str, Any]]:
        """Return the artifact graph keyed by id."""
        ...

    def read_all(self) -> list[Any]:
        """Return the corrected event stream."""
        ...


def _state(info: Mapping[str, Any]) -> State:
    if info.get("withdrawn"):
        return "withdrawn"
    if info.get("parked"):
        return "parked"
    return "active"


def _resolve_artifact(identifier: str, kind: IdKind, context: IdentityContext) -> Resolution:
    canonical = context.renames.get(identifier, identifier)
    graph_type = kind.value.lower()
    info = context.graph.get(canonical)
    if info is not None and info.get("type") == graph_type:
        return Resolution(
            identifier=identifier, canonical_id=canonical, kind=kind, state=_state(info)
        )
    hits = active_prefix_matches(context.graph, canonical, artifact_type=graph_type)
    if len(hits) == 1:
        return Resolution(
            identifier=identifier,
            canonical_id=hits[0],
            kind=kind,
            state=_state(context.graph[hits[0]]),
        )
    if hits:
        named = ", ".join(sorted(hits))
        msg = f"{identifier} is ambiguous: it names {len(hits)} {kind.value}s ({named})"
        raise IdResolutionError(identifier, msg, hits)
    msg = f"{identifier} names no {kind.value} in the ledger"
    raise IdResolutionError(identifier, msg)


def _req_owner(identifier: str, context: IdentityContext) -> tuple[Resolution, ParentLink]:
    """Return the OBPI that owns a REQ, and how the seam found it.

    The owner is the brief that lists the REQ. With no such brief, a parked or
    withdrawn OBPI the REQ's spelling names still owns it: pool demotion removes
    the brief and parks the OBPI, and the REQs it declared stay recorded as such.
    A REQ whose spelled OBPI is live but does not list it names nothing.

    Returns:
        ``(owner, link)``: the listing brief's OBPI with a ``brief`` link (the one active owner
        when several briefs list the REQ, else the only one), or a parked or
        withdrawn OBPI the REQ's spelling names with a ``spelling`` link.

    """
    owners: dict[str, Resolution] = {}
    for brief_id in context.req_owners.get(identifier, ()):
        try:
            owner = _resolve_artifact(brief_id, IdKind.OBPI, context)
        except IdResolutionError:
            continue
        owners[owner.canonical_id] = owner
    active = [key for key, owner in owners.items() if owner.state == "active"]
    chosen = active or list(owners)
    if len(chosen) == 1:
        owner = owners[chosen[0]]
        return owner, ParentLink(parent_id=owner.canonical_id, source="brief")
    if chosen:
        msg = f"{identifier} is listed by {len(chosen)} OBPI briefs ({', '.join(sorted(chosen))})"
        raise IdResolutionError(identifier, msg, chosen)
    spelled = _parent_by_spelling(identifier, IdKind.REQ)
    try:
        owner = _resolve_artifact(spelled.parent_id, IdKind.OBPI, context)
    except IdResolutionError:
        owner = None
    if owner is not None and owner.state != "active":
        return owner, ParentLink(parent_id=owner.canonical_id, source="spelling")
    msg = f"{identifier} is listed by no OBPI brief the ledger knows"
    raise IdResolutionError(identifier, msg)


def _catalog_outcome(identifier: str, context: IdentityContext) -> str:
    """Return a catalog REQ's outcome, or a repair REQ's package; the catalog is its store."""
    outcome = context.catalog_members.get(identifier)
    if outcome is None:
        msg = f"{identifier} names no REQ in data/catalog/reqs.json"
        raise IdResolutionError(identifier, msg)
    return outcome


def _resolve_req(identifier: str, context: IdentityContext) -> Resolution:
    if _CATALOG_REQ.match(identifier):
        _catalog_outcome(identifier, context)
        return Resolution(
            identifier=identifier, canonical_id=identifier, kind=IdKind.REQ, state="active"
        )
    owner, _ = _req_owner(identifier, context)
    return Resolution(
        identifier=identifier, canonical_id=identifier, kind=IdKind.REQ, state=owner.state
    )


def _resolve_decision(identifier: str, context: IdentityContext) -> Resolution | None:
    """Resolve a classic ADR, `ADR-nnnn-<slug>` or `ADR-nnnn`; None for any other id.

    A classic ADR is read from its editions' files under `docs/design/decisions/`, the
    decision's record (the classic ADR rulings of 2026-11-08, CO-2; operator, 2026-12-22).

    Returns:
        The decision, or None when *identifier* is not a classic ADR's form.

    Raises:
        IdResolutionError: The form is a classic ADR's, but no edition of it is on disk.

    """
    full = AdrRecordId.parse(identifier)
    if isinstance(full, AdrRecordId):
        short = full.short
    else:
        number = AdrRecordId.parse_short(identifier)
        if isinstance(number, ValidationErrors):
            return None
        short = AdrRecordId.short_of(number)
    held = context.decisions.get(short)
    if held is None or (isinstance(full, AdrRecordId) and held != identifier):
        msg = f"{identifier} names no ADR under docs/design/decisions/"
        raise IdResolutionError(identifier, msg)
    return Resolution(identifier=identifier, canonical_id=held, kind=IdKind.ADR, state="active")


def resolve(identifier: str, context: IdentityContext) -> Resolution:
    """Return the artifact *identifier* names, or raise :class:`IdResolutionError`."""
    decision = _resolve_decision(identifier, context)
    if decision is not None:
        return decision
    try:
        kind = id_kind(identifier)
    except ValueError as exc:
        raise IdResolutionError(identifier, str(exc)) from exc
    if kind is IdKind.REQ:
        return _resolve_req(identifier, context)
    if kind is IdKind.TASK:
        if identifier in context.task_obpis:
            return Resolution(
                identifier=identifier, canonical_id=identifier, kind=kind, state="active"
            )
        msg = f"{identifier} names no started TASK in the ledger"
        raise IdResolutionError(identifier, msg)
    return _resolve_artifact(identifier, kind, context)


def resolve_full(identifier: str, context: IdentityContext) -> Resolution:
    """Return :func:`resolve`'s artifact under the full slug the pipeline records.

    A short-form record can sit in the graph beside the slug-form record of the
    same OBPI, so :func:`resolve` stops at the short key. A producer that books
    events (``gz task start``, GHI #653) must write the slug, so when exactly one
    active key extends the resolved id across a ``-`` that key is the answer.

    Returns:
        The resolution re-keyed to the single active slug key that extends it; the plain resolution
        for other kinds or when there is no single such key.

    """
    resolution = resolve(identifier, context)
    if resolution.kind not in (IdKind.ADR, IdKind.OBPI):
        return resolution
    hits = active_prefix_matches(
        context.graph, resolution.canonical_id, artifact_type=resolution.kind.value.lower()
    )
    if len(hits) != 1:
        return resolution
    return Resolution(
        identifier=identifier,
        canonical_id=hits[0],
        kind=resolution.kind,
        state=_state(context.graph[hits[0]]),
    )


def _parent_by_spelling(identifier: str, kind: IdKind) -> ParentLink:
    """Derive a parent from an id's spelling: the seam's one marked fallback.

    Only reached for an artifact with no stored parent field, and only for an id
    the seam's grammar parses: ``OBPI-<semver>-…`` → ``ADR-<semver>``;
    ``REQ-<semver>-<NN>-<MM>`` → ``OBPI-<semver>-<NN>``;
    ``TASK-<semver>-<NN>-<MM>-<PP>`` → ``REQ-<semver>-<NN>-<MM>``.

    Returns:
        The parent the spelling names, with a ``spelling`` source.

    """
    parent = spelled_parent(identifier) if id_kind(identifier) is kind else None
    if parent is None:
        msg = f"{identifier} is not a well-formed {kind.value} id, so no parent can be read from it"
        raise IdResolutionError(identifier, msg)
    return ParentLink(parent_id=parent, source="spelling")


def parent_of(identifier: str, context: IdentityContext) -> ParentLink | None:
    """Return the parent of the artifact *identifier* names, from stored fields first.

    ``None`` means the artifact has no parent (an ADR the graph records none for).
    Raises :class:`IdResolutionError` when *identifier* names no single artifact.

    Returns:
        The parent link from the ledger, the brief, the catalog, the REQ's owning OBPI or the id's
        spelling, in that order; None for an ADR with no recorded parent.

    """
    resolution = resolve(identifier, context)
    canonical = resolution.canonical_id
    if resolution.kind in (IdKind.ADR, IdKind.OBPI):
        stored = context.graph.get(canonical, {}).get("parent")
        if isinstance(stored, str) and stored:
            return ParentLink(parent_id=stored, source="ledger")
        briefed = context.brief_parents.get(canonical)
        if briefed not in {None, ""}:
            return ParentLink(parent_id=briefed, source="brief")
        if resolution.kind is IdKind.ADR:
            return None
    if resolution.kind is IdKind.REQ and _CATALOG_REQ.match(canonical):
        return ParentLink(parent_id=_catalog_outcome(canonical, context), source="catalog")
    if resolution.kind is IdKind.REQ:
        return _req_owner(canonical, context)[1]
    return _parent_by_spelling(canonical, resolution.kind)


def _hop(canonical: str, kind: IdKind, context: IdentityContext) -> ParentLink | None:
    """Return the next link up from a resolved id, a task's stored OBPI before its spelling."""
    stored = context.task_obpis.get(canonical) if kind is IdKind.TASK else None
    if stored is not None and stored:
        return ParentLink(parent_id=stored, source="ledger")
    return parent_of(canonical, context)


def _id_kind_of(identifier: str) -> IdKind | None:
    try:
        return id_kind(identifier)
    except ValueError:
        return None


def ancestor_of(
    identifier: str, kind: IdKind, context: IdentityContext, *, canonical: bool = True
) -> ParentLink:
    """Return the OBPI or ADR an artifact belongs to, from stored fields first at each hop.

    A task's OBPI is its ``task_started`` ``obpi_id``; a REQ's is the brief listing it;
    an OBPI's ADR is its recorded parent. A hop with no stored field falls back to the
    id's spelling, the seam's one marked fallback, and the whole link then says
    ``spelling``; otherwise it names the source of its last hop (RP-0002 task 4).

    With ``canonical`` false the ancestor is returned as its link names it, the stored
    value as recorded or the spelled short form, for a reader that matches events by the
    very id they carry.

    Returns:
        The ancestor, under its canonical id when the ledger knows it and *canonical* holds.

    Raises:
        IdResolutionError: *identifier* is ambiguous, or its chain reaches no ancestor of
            *kind* (a catalog REQ belongs to an outcome, never an ADR).

    """
    try:
        resolution = resolve(identifier, context)
    except IdResolutionError as exc:
        if exc.candidates:
            return _shared_ancestor(exc, kind, context, canonical=canonical)
        return _spelled_ancestor(identifier, kind, context, canonical=canonical)
    if resolution.kind is kind:
        msg = f"{identifier} is a {kind.value} itself, not one's descendant"
        raise IdResolutionError(identifier, msg)
    return _climb(identifier, resolution, kind, context, canonical=canonical)


def _climb(
    identifier: str,
    resolution: Resolution,
    kind: IdKind,
    context: IdentityContext,
    *,
    canonical: bool,
) -> ParentLink:
    """Walk up from a resolved id, one stored-first hop at a time, to the ancestor of *kind*.

    A hop the chain passes through must name one artifact, or several sharing one
    ancestor, else the step that reads it refuses with ``IdResolutionError``; a hop the
    ledger never recorded climbs on by spelling; the ancestor itself is kept as its link
    names it when the ledger cannot name it once.

    Returns:
        The ancestor; ``spelling`` when any hop was read by spelling.

    """
    current, current_kind, spelled = resolution.canonical_id, resolution.kind, False
    while True:
        link, next_kind = _next_link(identifier, current, current_kind, kind, context)
        spelled = spelled or link.source == "spelling"
        if next_kind is kind:
            return _arrive(link, context, spelled=spelled, canonical=canonical)
        try:
            current = resolve(link.parent_id, context).canonical_id
        except IdResolutionError as exc:
            if exc.candidates:
                shared = _shared_ancestor(exc, kind, context, canonical=canonical)
                return _marked(shared, spelled=spelled)
            # A hop the ledger never recorded has no stored parent: it climbs on by spelling.
            return _spelled_ancestor(link.parent_id, kind, context, canonical=canonical)
        current_kind = next_kind


def _next_link(
    identifier: str, current: str, current_kind: IdKind, kind: IdKind, context: IdentityContext
) -> tuple[ParentLink, IdKind]:
    """Return the next link up from *current* and the kind it reaches.

    Returns:
        ``(link, next_kind)``.

    Raises:
        IdResolutionError: The chain ends at *current*, short of *kind*.

    """
    link = _hop(current, current_kind, context)
    next_kind = _id_kind_of(link.parent_id) if link is not None else None
    if link is None or next_kind is None:
        msg = f"{identifier} belongs to no {kind.value}: its chain ends at {current}"
        raise IdResolutionError(identifier, msg)
    return link, next_kind


def _arrive(
    link: ParentLink, context: IdentityContext, *, spelled: bool, canonical: bool
) -> ParentLink:
    """Return the ancestor a final link names, canonical when the ledger names it once."""
    parent = link.parent_id
    if canonical:
        with suppress(IdResolutionError):
            parent = resolve(parent, context).canonical_id
    return _marked(ParentLink(parent_id=parent, source=link.source), spelled=spelled)


def _marked(link: ParentLink, *, spelled: bool) -> ParentLink:
    """Return *link*, its source ``spelling`` when an earlier hop was read by spelling."""
    return link if not spelled else ParentLink(parent_id=link.parent_id, source="spelling")


def _shared_ancestor(
    ambiguity: IdResolutionError, kind: IdKind, context: IdentityContext, *, canonical: bool
) -> ParentLink:
    """Return the one ancestor every candidate of an ambiguous id shares.

    A short form two live briefs share (a reused numeric prefix) names no single
    artifact, but when every candidate records the same ancestor of *kind* that
    ancestor is not in doubt. When the candidates disagree, nothing is guessed.

    Returns:
        The shared ancestor; ``spelling`` when any candidate reached it by spelling.

    Raises:
        IdResolutionError: The candidates do not share one ancestor of *kind*.

    """
    # A candidate of the wanted kind is its own ancestor: a REQ two briefs list names
    # two owners, which disagree unless they are one OBPI.
    source = "brief" if _id_kind_of(ambiguity.identifier) is IdKind.REQ else "ledger"
    links = [
        ParentLink(parent_id=candidate, source=source)
        if _id_kind_of(candidate) is kind
        else ancestor_of(candidate, kind, context, canonical=canonical)
        for candidate in ambiguity.candidates
    ]
    if len({link.parent_id for link in links}) != 1:
        raise IdResolutionError(ambiguity.identifier, str(ambiguity), ambiguity.candidates)
    spelled = any(link.source == "spelling" for link in links)
    return ParentLink(
        parent_id=links[0].parent_id, source="spelling" if spelled else links[0].source
    )


def _spelled_ancestor(
    identifier: str, kind: IdKind, context: IdentityContext, *, canonical: bool = True
) -> ParentLink:
    """Return the ancestor an unrecorded id names by its spelling, marked as such.

    An id with no stored field at all reads its spelled chain (the seam's one marked
    fallback); the ancestor it names is read to its canonical id when the ledger knows it.

    Returns:
        The spelled ancestor, with a ``spelling`` source.

    Raises:
        IdResolutionError: The spelling names no ancestor of *kind*.

    """
    spelled = next((p for p in spelled_chain(identifier) if _id_kind_of(p) is kind), None)
    if spelled is None:
        msg = (
            f"{identifier} names no {kind.value}: the ledger never recorded it and its "
            "spelling names none"
        )
        raise IdResolutionError(identifier, msg)
    if canonical:
        with suppress(IdResolutionError):
            spelled = resolve(spelled, context).canonical_id
    return ParentLink(parent_id=spelled, source="spelling")


def ancestor_id(identifier: str, kind: IdKind, context: IdentityContext) -> str | None:
    """Return the canonical OBPI or ADR an id belongs to, or None when it names none.

    `ancestor_of` for a reader that records absence rather than failing: an id the
    ledger does not know, or whose chain reaches no ancestor of *kind*, names none.

    Returns:
        The ancestor's id, or None.

    """
    try:
        return ancestor_of(identifier, kind, context).parent_id
    except IdResolutionError:
        return None


def brief_files(project_root: Path, design_root: str) -> list[Path]:
    """Return every OBPI brief under the design root, sorted."""
    base = project_root / design_root / "adr"
    return sorted({*base.glob("**/obpis/*.md"), *base.glob("**/briefs/*.md")})


def ledger_identity_context(ledger: LedgerReader) -> IdentityContext:
    """Gather what the ledger alone gives: the graph, the renames and the started TASKs.

    The context for a reader that holds a ledger and no project root; it has no brief
    index and no catalog, so a REQ resolves only by its spelling's marked fallback.

    Returns:
        The context, its brief and catalog fields empty.

    """
    events = ledger.read_all()
    renames = fold_renames(
        (event.id, new_id)
        for event in events
        if event.event == "artifact_renamed"
        and isinstance(new_id := event.extra.get("new_id"), str)
    )
    task_obpis = {
        event.id: obpi
        for event in events
        if event.event == "task_started" and isinstance(obpi := event.extra.get("obpi_id"), str)
    }
    return IdentityContext(
        graph={key: dict(info) for key, info in ledger.get_artifact_graph().items()},
        renames=renames,
        task_obpis=task_obpis,
    )


def load_identity_context(
    ledger: LedgerReader, project_root: Path, design_root: str
) -> IdentityContext:
    """Gather the graph, renames, brief index, started TASKs and catalog REQs it reads."""
    brief_parents: dict[str, str] = {}
    req_owners: dict[str, list[str]] = {}
    for path in brief_files(project_root, design_root):
        content = path.read_text(encoding="utf-8")
        fields = read_frontmatter(content).fields
        brief_id = fields.get("id", "")
        if not brief_id.startswith("OBPI-"):
            continue
        if fields.get("parent") not in {None, ""}:
            brief_parents[brief_id] = fields["parent"]
        for req in extract_reqs_from_brief(content, brief_id):
            req_owners.setdefault(str(req.id), []).append(brief_id)
    return ledger_identity_context(ledger).model_copy(
        update={
            "brief_parents": brief_parents,
            "req_owners": {req: tuple(owners) for req, owners in req_owners.items()},
            "catalog_members": _catalog_members(project_root),
            "decisions": decision_index(project_root, design_root),
        }
    )


def decision_index(project_root: Path, design_root: str) -> dict[str, str]:
    """Index the classic ADRs by short form, from their editions' file names.

    Returns:
        ``ADR-nnnn`` -> ``ADR-nnnn-<slug>`` for each decision with an edition on disk.

    """
    folder = project_root / design_root / "decisions"
    if not folder.is_dir():
        return {}
    found: dict[str, str] = {}
    for path in sorted(folder.glob("ADR-*.md")):
        parsed = AdrEdition.parse_file_name(path.name)
        if isinstance(parsed, ValidationErrors):
            continue
        edition, slug = parsed
        found.setdefault(edition.decision_short, edition.decision_id(slug))
    return found


def _catalog_members(project_root: Path) -> dict[str, str]:
    """Index the catalog's REQs by id; a project that keeps no catalog has none."""
    if not registry_path(project_root, CATALOG_FILES["reqs"]).is_file():
        return {}
    catalog = load_catalog(project_root)
    members = {req.id: req.member_of for req in catalog.catalog_reqs()}
    return members | {req.id: req.held_on for req in catalog.repair_reqs()}
