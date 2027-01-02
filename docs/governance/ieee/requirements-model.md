<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# The requirements model — families, outcomes, REQs, work and release

**2026-10-18. Status: decisions ruled, including the family legend (decision 8.3).** *Amended 2026-11-03* by § 12, construction and repair at four levels, from the R&D run [`repair-work-organization`](../../rnd/repair-work-organization.md), signed off and funded that day; the amended cells below say so where they stand. *Amended 2026-11-11* in § Family schemes: the families were drawn before any REQ and do not yet group any. *Amended 2026-12-07* by § 13, the one home of the work, repair and catalog taxonomy, from W35's contract amendment (operator: *"yes, ratified"*); the amended cells below say so where they stand. *Amended 2026-12-16* by § 13.6, the operator's five corrections to the taxonomy record (contract § Rulings of 2026-12-16, operator: *"approve"*, *"yes, proceed"*); the amended cells below say so where they stand. *Amended 2027-01-02* by § 13.7: what each record holds is now in [the specification](../specifications/README.md), which governs where an earlier statement here disagrees.
Operator: **g0**. This document replaces
[`design-candidates.md` § The joined requirements model](design-candidates.md#the-joined-requirements-model),
which recorded the model of 2026-10-17 for ratification with five open points
([`OPEN-QUESTIONS.md` Q-19](OPEN-QUESTIONS.md#q-19-what-joins-requirements-features-bdd-and-the-ladder)).
On 2026-10-18 the operator ruled the model one decision at a time; each ruling is booked verbatim as
an insight record (scope `harbor-pilotage-wp4`) in `.gzkit/insights/agent-insights.jsonl`. This is
civil-rule design input for the catalog's first voyage: it realigns structure on paper, populates
nothing, changes no identifier, parser, schema or proof binding, and authorizes no migration. The
id-resolution seam (harbor pilotage RO-2) and the empty catalog schema are the work that would
make it executable.

**Sources it composes.** The FDAU roadmap-and-backlog method (`tvproductions/xplane-fdau`, the
retrospective specification *backlog-governance-model*), Superpowers Backplane
(`docs/superpowers-backplane/governance.md` in that repository), and the operator's note *Bodies of
Knowledge for Agentic Software Work* (2026-10-16: SWEBOK, PMBOK, SEBoK, BABOK, the ASQ CQE body of
knowledge, and cybernetics as a lens). External content is grounding, never authority; the authority
is the operator's rulings below.

## The records

| Record | Layer | Identity | Holds | Answers |
|---|---|---|---|---|
| PRD | 1 | `PRD-…` | Functional (`FR-nnn`) and non-functional (§7) requirements: the parent obligation set | why the product exists |
| Family | 1 (catalog) | three-letter mnemonic, `SES` (ruled 2026-10-30) | One responsibility area, with a one-sentence scope in the legend | where an obligation belongs |
| Capability | 1 (catalog) | family + number, `SES1` | A named grouping of outcomes with a scope; never carries work (ruled 2026-10-29) | which outcomes belong together |
| Outcome | 1 (catalog) | capability + dotted number, `SES1.4` | One reviewable deliverable: statement, owner, `user_facing`, `governed_by`, `depends_on`, `modules` (the code paths it owns; ruled 2026-10-30). *Amended 2026-12-16* (§ 13.6): its record id is `OUT-nnnn-<slug>`, the code staying its catalog code; it carries a Markdown specification the operator approves, the approved commit and exact REQ set recorded in the ledger | what is delivered |
| REQ | 1 (catalog) | `REQ-nnnn-<slug>`, area-free | One atomic obligation: statement, kind (BEHAVIOR, SUPPORT, STRUCTURAL-FENCE), revision, `supersedes`; as a catalog REQ `member_of`, `derives_from`, `applies_to` for an NFR; as a repair REQ `held_on`, `problem_report`, `aligns_to` (§ 12). *Amended 2026-12-07* (§ 13.1): the counter is `edits`; the repair requirement is the FIX, and the repair fields above are the record of 2026-11-05. *Amended 2026-12-20* (§ 13.1): a catalog REQ also carries `significant` and `decided_by` | what must be true |
| FIX | 1 (catalog) | `FIX-nnnn-<slug>` | *Added 2026-12-07* (§ 13.1): the repair requirement, with the REQ's shape and proof path; it lives in one repair order for its whole life and answers one GHI, with `supersedes` and `repeats` | what must hold again |
| Feature file and steps | 1 | the outcome's code as a tag, `@SES1.4` | The executable behaviour of one user-facing outcome; each scenario tagged with the REQ it proves | proof of user-facing behaviour |
| ADR | 1 | `ADR-nnnn-<slug>` | One architecture decision: context, alternatives, consequences, decision status, supersession links. *Amended 2026-12-07*: `proposed`, `Current` or `Retired`, counted by edition | which choice was made |
| [Feature package](#132-identifiers) | 1 | `FP-nnnn-<slug>` | A list of outcomes already in the catalog, each in at most one feature package, plus the story of why they belong together and the value they bring together; no version, release or order; its value delivered attested by a human at the release or work package attestation (ruled 2026-10-30, [the four-records R&D](../../rnd/four-records.md)). *Amended 2026-11-03* (§ 12): the **epic**, succeeding no earlier record; it may be fulfilled by many combinations of work packages. *Amended 2026-12-07* (§ 13.1): the pool is draft-stage feature packages, each entry an `FP-` record in `draft`; it leaves draft when every listed outcome is admitted | why these outcomes belong together |
| [Return to service package](#132-identifiers) | 1, with its events in 2 | `RTS-nnnn-<slug>` | *Added 2026-12-07* (§ 13.1): one per opening of the out-of-service flag, naming its specification and the packages it carries; closed by the operator's return-to-service words | why the vessel is out of service, and whether it is seaworthy |
| [Work package](#132-identifiers) | 1, with its events in 2 | `WP-nnnn-<slug>` | *Amended 2026-11-03* (§ 12): the **story** and the mADR's successor, a cohesive grouping of work orders drawing REQs from any outcomes, bound to no feature package or release; it may ship part of its work, and its remainder is rebundled. Ruled 2026-10-30 as one dated attempt to deliver one outcome and the OBPI's successor. *Amended 2026-12-07* (§ 13.1): store kind `work`; it declares its `outcomes` at initiation; its REQ baseline is on its orders; it closes by the operator's separate act. *Amended 2026-12-16* (§ 13.6): it records its authorized outcomes, original scope and approved changes, and holds no REQ baseline of its own. *Amended 2027-01-02* (§ 13.7): it names no outcomes | how work is grouped for cohesion |
| [Repair package](#132-identifiers) | 1, with its events in 2 | `RP-nnnn-<slug>` | *Added 2026-12-07* (§ 13.1): the repair story, holding repair orders and the GHIs its FIXes answer | how repair is grouped |
| [Work order](#132-identifiers) | 1, with its events in 2 | `WO-nnnn-<slug>`; its record is `data/catalog/orders.json`, written by `gz wp order new`; ruled 2026-11-05 as `ORD-<NN>-<slug>` for both kinds ([RP-12 ruling 43](../RP-0012-contractor-kit.md#rulings)) | Which REQs marry which tasks, in what order; its own freeze, inspection and buy-back; Gate 5. The OBPI's successor (ruled 2026-11-03, § 12). *Amended 2026-12-07* (§ 13.1): its record lists the REQs it binds, reversing RP-12 ruling 46. *Amended 2027-01-02* (§ 13.7): its outcomes are worked out from them | how REQs are delivered |
| [Repair order](#132-identifiers) | 1, with its events in 2 | `RO-nnnn-<slug>` | *Added 2026-12-07* (§ 13.1): the work order's repair mirror, binding FIXes; a line repair order closes on the independent reviewer's confirmation. *Amended 2027-01-02* (§ 13.7): one at critical or catastrophic needs Gate 5 | how FIXes are delivered |
| [Task](#132-identifiers) | 1, with its events in 2 | `TASK-nnnnnn-<slug>` | One recorded action sized to an agent's context: one commit, one trailer, the REQ ids it drives, its measure and its (V) mark. Called *task card* until 2026-11-03. *Amended 2026-12-07* (§ 13.1): its parent is the one REQ or FIX it drives, its start event naming its order | the increment |
| Release Package | 1, with its events in 2 | `GZ-<maj>.<min>.<patch>-<slug>`, the version its key | Which outcomes a version is planned to carry; mutable while a target. *Amended 2026-12-16* (§ 13.6): open while its contents can change; closed at release attestation through `gz closeout`, which writes one `release_recorded` event | what is planned to ship |
| Ledger | 2 | event ids | Every status transition, proof result, freeze, attestation and release record | what happened |
| Backlog board | 3 | none | A view composed from the catalog and the ledger; never edited | where everything stands |

Architecture decisions are peers of the catalog, never its parents (decision 9). The PRD is the
parent of the families: every FR and every §7 attribute has a disposition (see § Family schemes).

## The store

*Collated 2026-11-22* on the operator's words: *"please tighten up that documentation, NOW. Where
is the canonical and collated location for the documentation for these things? I am increasingly
finding that they are strewn all about."* This section is the one place that describes the
catalog store. Each specification page that built a file stays its dated record.

**Three layers** (`docs/governance/state-doctrine.md`):

- **Layer 1, the records**, under `data/catalog/`, say *what is*.
- **Layer 2, the ledger**, `.gzkit/ledger.jsonl`, says *what happened*: every state move,
  freeze, proof, Gate 5 and release record.
- **Layer 3, the views**, such as the backlog board, `gz status` and `gz wp runs`, are composed
  from the first two and never edited.

**No record carries a lifecycle state, and no REQ carries its proof.** Both live only in the
ledger (decisions 3 and 4), and `extra="forbid"` on every model keeps them out.

**Layout:** one file per kind (RP-3 ruling 1, *"One file per kind (Rec.)"*, 2026-10-21).

- Each file is a list under a `_doc` header.
- Each has a JSON schema `src/gzkit/schemas/catalog_<kind>.json` and a frozen Pydantic model in
  `src/gzkit/models/catalog.py`.
- Each is declared in `data/config_registry.json`.
- A child names its parent in a field, never by the spelling of its code (W3 of `docs/governance/drydock-taxonomy.md`). *Amended 2027-01-01*: this holds for the catalog alone, family to requirement (operator: *"leave the catalog's links as they are"*). For work and releases, what sits above lists what sits below, and the thing below names nothing above it (operator: *"things up top list the things down below, and the atomic things can actually live independently if needed"*).
- `gz validate --catalog` checks every file.

**The files.** Counts were measured 2026-11-22.

- **`families.json`**: the family legend (decision 8.3).
  - Model `Family`; 11 held.
  - Writer: none. It was seeded by RP-3 ruling 2, and RP-11 tranche 1 re-codes it to the three
    letters ruled 2026-10-30.
- **`outcomes.json`**: the catalog's outcomes.
  - Model `Outcome`; 0 held.
  - Writer: `gz catalog admit`, RP-11 ruling 1, *landed 2026-12-20*: the intake booked
    on the ledger before the record is written, `--resume` finishing a failed store write.
  - *Amended 2026-12-16* (§ 13.6): each outcome's record id is `OUT-nnnn-<slug>`, its code beside it,
    with a Markdown specification the operator approves.
  - *Landed 2026-12-18* (the pilotage contract's § Rulings of 2026-12-17 and 2026-12-18): each
    outcome carries `id`, `source` (`{door, record}`, one of five doors, the record read where it
    lives), `modules` (at least one literal path) and `specification` (a Markdown file under
    `docs/design/outcomes/`, null until specified), each held by `gz validate --catalog`.
- **`reqs.json`**: the requirements.
  - Model `CatalogReq` or `RepairReq`, marked by `specialization`; 0 held.
  - Writer: `gz wp req new` for a repair requirement. A catalog REQ's writer is
    RP-11's intake, `gz catalog admit`, *landed 2026-12-20*, each REQ booked as
    `catalog_req_admitted` before it is written.
  - *Ruled 2026-11-22* (taxonomy W6): the repair requirement becomes the FIX, in its own file, and
    `REQ` names a catalog requirement only.
  - *Landed 2026-12-20* (§ 13.1): a catalog REQ carries `significant` and `decided_by`, both
    required, held by `gz validate --catalog`.
- **`fixes.json`**: ruled 2026-11-22 (taxonomy W6 to W9 and W13), not built.
  - One file of FIXes, each naming the repair `order` it lives in. That field never changes,
    because a FIX never moves.
  - The package is read through the order.
- **`work_packages.json`**: the work packages and repair packages.
  - Model `WorkPackage`; 1 held, `RP-0009-astral-toolchain`, re-identified from
    `WP-01-astral-toolchain` on 2026-12-09 (the minting's act 3).
  - Writers: `gz wp new`, `gz wp attach` and `gz wp evidence`. Their lifecycle moves are ledger
    events (`gz wp initiate`, `freeze`, `commence`, `accept`, `close`).
  - Ruled by RP-5, rulings 1 to 6 and the 2026-10-28 amendment.
  - *Amended 2026-12-07* (§ 13.2): it holds work packages `WP-` and repair packages `RP-`, kind
    `work` or `repair`; `WP-01-astral-toolchain` becomes `RP-0009-astral-toolchain`.
- **`orders.json`**: the work orders and repair orders.
  - Model `Order`; 0 held.
  - Writer: `gz wp order new`.
  - Ruled by RP-12 rulings 43 to 47.
  - *Amended 2026-12-07*: work orders `WO-` and repair orders `RO-`.
- **`externals.json`**: the external boundaries an outcome's `depends_on` may name as
  `external:<slug>`.
  - Model `External`; 0 held.
  - Writer: none.
  - Ruled by RP-3 ruling 8.
- **`delivery_events.json`**: a registry, not records. It lists the nine delivery event types and
  the cutover.
  - Writer: none.
  - Ruled by RP-3 rulings 10 and 12.

Not yet in the store, though ruled:

- the capability records, `capabilities.json`; *landed 2026-12-17*, written by
  `gz catalog capability` since 2026-12-20, its first record `SES1` since 2026-12-22;
- the feature package, *"to be named when its store lands"*; *amended 2026-12-07*, `FP-nnnn-<slug>`, in RP-4's store;
- the return to service package (#1303); *amended 2026-12-07*, `RTS-nnnn-<slug>`;
  *landed 2026-12-10*, `data/catalog/return_to_service.json` (contract § Rulings of
  2026-12-10).

## The decisions, as ruled

### 2. Identity

Families and outcomes take FDAU mnemonic codes with a recorded legend: `SES` is a family, `SES1` a
capability, `SES1.4` an outcome, exactly three catalog levels, and a work package always delivers an outcome
(operator ruling 2026-10-29, *"A"*, recorded in the drydock contract's § Rulings of 2026-10-29).
REQs keep sequential ids that do not depend on their area, and membership is a field
(`member_of`), so moving a REQ between outcomes keeps its id, its `@covers` tags and its proof
history (the 2026-10-17 ruling stands). Codes are never derived into parentage: the catalog holds
the relationships, and a code's spelling proves nothing (Backplane: "Do not derive live parentage
from the spelling of a code"). A retired code is never reused. Legacy `ADR-`, `OBPI-`, `REQ-<semver>-NN-MM`
and `TASK-` identifiers are frozen and resolve through the ledger's `artifact_renamed` alias layer,
which `gz migrate-semver` already writes; old attestation evidence is never rewritten.
*Amended 2026-12-07* (§ 13.2, § 13.3): every record id is `PREFIX-<n>-<slug>`, the REQ's
`REQ-nnnn-<slug>`, still area-free; the legacy forms resolve as § 13.3 sets out.
*Amended 2026-12-16* (§ 13.6): *a work package always delivers an outcome* is retired; a work
package records the outcomes authorized for it, and its orders deliver their REQs. An outcome's
record id is `OUT-nnnn-<slug>`, and its code stays its catalog code.

*Why positional codes stop at the outcome.* A WBS code such as `1.2.3` is safe on a baselined node.
REQs are added, removed and shifted before a freeze, so a code that spelled a REQ's position would
break on exactly the moves the catalog exists to allow.

### 3. Authority

Structure (families, outcomes, REQ membership, dependencies, gates) is Layer-1 canon under
`data/catalog/`, edited only through `gz` verbs that also book a ledger event, so every move has a
history. Delivery status and proof live only in the Layer-2 ledger. The backlog board is a Layer-3
view generated from both ([state doctrine](../state-doctrine.md)). FDAU's two authorities map onto
this split: its ROADMAP is the catalog, its BACKLOG is the ledger.

### 4. Lifecycle and proof

**The outcome carries the lifecycle** (FDAU's local child):

`queued → designing → specified → planned → in_progress → implemented → reviewed → verified → validated → released`,
with the side states `blocked` and `deferred`. Each transition needs a named ledger event as its
evidence. `verified` means every member REQ is SATISFIED at its current revision and review findings
are resolved. *Note 2026-12-28* ([RP-12 ruling 31](../RP-0012-contractor-kit.md#rulings); `REQ-0024-catalog-edit-on-record`): a REQ is
SATISFIED by its newest proof whatever its `revision`, which counts clarifications and resets no
proof. Only a Gate 5 human attestation on the outcome, made after reading the inspector's
report, moves `verified` to `validated`. It is one act, recorded at the close of the outcome's work
package, and that close moves the outcome (operator ruling 2026-10-29, *"A"*; the drydock
contract's § Rulings of 2026-10-29). *Amended 2026-11-03* (§ 12): Gate 5 sits at the work order,
and `validated` is derived, not attested: an outcome is `validated` once every member REQ is
SATISFIED and every work order that bound one has passed Gate 5, the last such Gate 5 event its
evidence. `released` comes from the ledger release record. *Amended
2026-10-31* (operator: *"A"*, RO-5's § Amended 2026-10-31): a reopening returns an outcome to
`designing`, and a withdrawal is the terminal state `withdrawn`, allowed only before `released`.
*Amended 2026-12-16* (§ 13.6): `planned`, `in_progress`, `implemented` and `reviewed` are removed,
construction progress being tracked on work packages and orders; `specified` follows the
operator's approval of the outcome's specification. `validated` is derived when every approved REQ
has a passing, current proof and every work order that delivered those REQs has a
recorded `proceed`; a replacement order's proof and decision count when it delivered the work. *Amended 2027-01-01*: the proof need not be at the commit under review; it is current until its requirement changes (operator: *"A"*).

**Each REQ carries proof only** (amended from "binary" after the operator's direction to learn from
Backplane): `SATISFIED`, `UNSATISFIED` or `UNKNOWN`. Missing evidence is `UNKNOWN`, never a pass and
never a fabricated failure. Evidence is bound to the REQ's revision and the commit it was taken at:
a behaviour-changing revision resets the affected claims to `UNKNOWN` until revalidated ("a prior
pass at commit B does not prove commit C"). *Amended 2026-11-03* (§ 12): a change to the obligation
is not a revision. A remodel revises forward into a new REQ that supersedes the prior, and the prior
REQ stays whole with its evidence. *Amended 2026-11-04* ([RP-12 ruling 31](../RP-0012-contractor-kit.md#rulings), operator: *"A"*): `revision` counts editorial amendments only, wording or criteria clarified with the obligation unchanged, each with its approver, and a revision never resets proof; a change a test asserting the prior statement would fail against is a new REQ carrying `supersedes`. The resetting rule above is retired. A deferral or exclusion is a scope disposition with an
approver and a revisit condition, never a satisfaction result. *Amended 2026-12-07*: the
editorial counter is `edits`; *revision* is the change ladder's rung. One proof path serves
REQ and FIX.

### 5. Dependencies

Explicit predecessor edges (`depends_on`) between outcomes, gates and external boundaries live in
the catalog, validated to exist and to be acyclic. Readiness derives only from those edges, never
from codes or list order. Pull order is a separate operator ruling recorded with the work or
Release Package. The standing ruling that feature ADRs are worked "in ascending semver order" stays
binding on legacy (m)ADR work until the operator retires it explicitly; nothing here retires it by
inference. *Retired explicitly 2026-10-29* (operator, verbatim: *"a"*; the drydock contract's
§ Rulings of 2026-10-29): the lowest-version open Release Package is worked first; within it a
member is ready only when its `depends_on` edges are met, and the order among ready members is the
operator's pull order recorded on the package; work outside a Release Package is pulled only on
the operator's word; the campaign names the package in flight.

### 6. Work package

*Amended 2026-11-03* (§ 12): this decision as ruled described one dated attempt per outcome. A
work package now groups work orders for cohesion and draws REQs from any outcomes; *one outcome* and
the 100% rule are amended, since a work package may ship part of its work and its remainder is
rebundled. The freeze and the 100% rule's *nothing landed that no REQ asked for* fall to the work
order. The decision as ruled follows. *Amended 2026-12-07* (§ 13.1): a work package declares the
outcomes it draws REQs from at initiation; its REQ baseline sits on its orders; it
closes by the operator's separate act, not Gate 5. *Amended 2026-12-16* (§ 13.6): the work
package records its authorized outcomes, original scope and approved changes; each work order
freezes its own REQs and records its own Gate 5; the operator closes the package separately, after
accounting for each order's result and any unfinished work. *Amended 2027-01-02* (§ 13.7): a work
package names no outcomes; they sit with its orders.

A work package delivers exactly one outcome. It freezes that outcome's REQ set as its baseline,
carries the task cards that execute it, and closes by the 100% rule: every REQ in the baseline
SATISFIED at its current revision or moved out by a recorded disposition, and nothing landed that no
REQ asked for. *Note 2026-12-28* ([RP-12 ruling 31](../RP-0012-contractor-kit.md#rulings); `REQ-0024-catalog-edit-on-record`): a REQ's
`revision` counts clarifications and resets no proof, so a REQ proven before a clarification is
still SATISFIED. The outcome outlives its work packages: a reopened outcome takes a new work package,
with a ledger record naming the REQs that changed and why, and the first package's record stays
intact. A small feature is itself the outcome; no redundant layer is created to hold it. This
replaces the general arrangement's "a work package selects the REQs sharing one contract": an
outcome's REQs are the REQs that share its contract. *The contract is the outcome* (operator
ruling 2026-10-30, *"A"*; the drydock contract's § Rulings of 2026-10-30): the outcome's `modules`
name the code paths it owns, and every rail that reads a contract reads the outcome code.
*Amended 2026-12-18* (§ 13.6; the contract's § Rulings of 2026-12-17, *how an outcome is named
elsewhere*): a rail names the outcome by its `OUT-` id, its code a label beside it.

### 7. Release

No version appears in any outcome, work package or REQ id. This re-rules the 2026-10-05 grammar
`WP-<semver>-<NN>-<slug>` to `WP-<NN>-<slug>`
([identifier migration program](../../rnd/renewing-vows/identifier-migration-program.md)). The
release target is Release Package membership, mutable through a `gz` verb that books a ledger event;
a slip changes membership and nothing else. `released_in` derives from the ledger release record and
never changes. FDAU's `candidate_release` is therefore not a field on the outcome; the Release
Package holds it once. The Release Package says which **outcomes** advance in a version, replacing
the earlier "which REQ states advance". Its members are those outcomes and the repair packages a version
carries; the ledger release record, the shipped claim, names the closed work packages and issues
that delivered them (operator ruling 2026-10-29, *"a"*; the drydock contract's § Rulings of
2026-10-29). *Amended 2026-11-03* (§ 12): a Release Package may carry completed work orders from a
work package that is not complete, and the release record names those work orders. *Amended
2026-12-07* (§ 13.2): the work package's id is `WP-nnnn-<slug>`; the Release
Package's id is `GZ-<maj>.<min>.<patch>-<slug>`, the version its key. *Amended 2026-12-16*
(§ 13.6): the Release Package stays open while its contents can change; at release attestation
through `gz closeout` it closes and writes one `release_recorded` event naming the version, the
shipped commit, the shipped outcomes and repairs, and links to the supporting evidence.

### 8. The Q-19 open points

1. **Cross-cutting NFRs.** An NFR belongs to one owning outcome in the quality-attribute family and
   carries `applies_to` (outcomes, commands or configurations). Proof is recorded per target, and the
   NFR is SATISFIED only when every target is; the owner accepts the combined result (Backplane's
   shared coverage with a named combined-result owner).
2. **Starting families.** Drawn from the behaviour gzkit actually has, not from the PRD's FR list;
   every PRD FR and §7 attribute receives a disposition (mapped, split, retired), the operator picks
   a scheme, and the PRD is then amended to match. The candidates are in § Family schemes; the
   selection is decision 8.3 below.
3. **Registry form.** Settled by decisions 2 and 3: the family legend and the catalog live under
   `data/catalog/`; mnemonic codes replace a slug grammar.
4. **How a feature file declares its area.** Settled by decisions 2 and 4: a feature file belongs to
   one outcome and carries the outcome's code as a tag; the catalog holds the mapping.
5. **Areas and bounded contexts.** Kept apart, as the 2026-09-25 design review ruled.

### 9. ADR links

An outcome links to zero or more governing ADRs (`governed_by`); not every outcome needs one
(operator, 2026-10-17: *"I don't think that every requirements or feature necessitates an
architectural design or decision record"*). An ADR carries only a decision status (proposed,
accepted, superseded, with supersedes links): no checklist, no work packages, no release. Either the
catalog or an ADR may originate a work package; an ADR does it through an outcome, entering the
catalog as a queued outcome whose source and `governed_by` are the ADR, which a work package then
delivers (operator ruling 2026-10-29, *"A"*; the drydock contract's § Rulings of 2026-10-29). Legacy ADR checklists and OBPIs stay as frozen
history behind the aliases. *Amended 2026-12-07* (§ 13.1): the classic ADR is `ADR-nnnn-<slug>`,
`proposed`, `Current` or `Retired`, counted by edition; the pool is draft-stage
feature packages, and a real decision in an entry also becomes a `proposed` ADR.

### 10. BDD on user-facing outcomes

This carries gzkit's standing rationale (BDD for user-facing surfaces and interfaces, the heavy-lane
test of `AGENTS.md` § Gate Covenant) onto the new records; only the anchor moves, from the ADR's lane
to the outcome. An outcome declares `user_facing` by that test: a CLI, API, schema or runtime contract
used by humans or external systems. Every BEHAVIOR REQ under a user-facing outcome needs a passing
scenario tagged with its REQ id in the outcome's feature file, in addition to its `@covers` unit test,
before it can be SATISFIED; SUPPORT and STRUCTURAL-FENCE REQs keep their declared proof channels. A
user-facing outcome is `verified` only with its feature file green under behave. The 415 existing
`@REQ-` tag occurrences (343 distinct REQs, across 79 feature files; measured 2026-10-18) keep
resolving through the aliases; regrouping the files by outcome is later drydock work.

**Two axes stay separate**, as before: a REQ's family type (functional or quality attribute) says
what kind of need it is; its kind (ADR-0.0.59) says which proof channel binds it.

### 8.3. The family legend — MIL-STD-881's compromise

*Amended 2026-10-30*: the letters below are recoded to a fixed three letters, in this order: X `AIR`,
H `SES`, C `CTL`, M `MNT`, P `PKG`, D `DEC`, R `RQW`, G `GAT`, A `ATT`, L `LED`, Q `QUA` (the drydock
contract's § Rulings of 2026-10-30). This decision and the worked examples keep the letters they
were ruled and run with.

Ruled 2026-10-18. Torn between Schemes A and B (operator, verbatim: *"torn here, there are reasons for
A and B"*, then *"so, perhaps MIL-STD-881 had the best compromise?"*), the operator selected one tree
on the model of MIL-STD-881F: a product-oriented hierarchy whose cross-cutting work sits in a fixed
set of **common elements** at the second level, siblings of the product, rather than in a second
hierarchy (Appendix K lists integration, assembly, test and checkout; systems engineering; program
management; system test and evaluation; data; and others). Scheme A's families are kept and banded:

| Band | Families | The 881 analogue |
|---|---|---|
| Product elements, the responsibilities gzkit delivers | X airlock and entry · H session continuity · C control surfaces and corpus · M maintenance · P packaging and release · D decision records | the prime mission product and its subsystems |
| Common elements, serving every product family | R requirements and work · G gates and verification · A attestation and closeout · L ledger and state · Q quality attributes | R ≈ systems engineering and program management · G ≈ system test and evaluation, and integration and test · L ≈ data · A ≈ acceptance within test and evaluation · Q has no direct analogue: it carries the cross-cutting NFRs (decision 8.1) |

**The placement rule for checks**, as 881 places test: a gate or validator that spans families
belongs to G; a unit's own `@covers` tests stay with its outcome. A product outcome that relies on a
common element says so with `depends_on` (the hangar's exit gate depends on G's guard re-run). No
`loop_stage` facet is kept: "every verification gzkit has" is the G family.

### 11. Grounding against the Bodies of Knowledge note

Ruled 2026-10-18, one decision at a time, after the operator asked that the whole note be reviewed
"so we can see how it can help gzkit while it is in drydock". Each selection is booked verbatim as an
insight record. Maxims and concepts are the note's numbering.

| Item | The note | Ruled |
|---|---|---|
| Rulings in the ledger | maxim 15 | Every `gz insights remember` also appends an `insight_recorded` ledger event: the insight's `ts`, a content hash, whose words they are (operator or agent), an optional `supersedes` reference. Insights stay the store (operator: *"what is the harm that the ledger notes that an insight was recorded and references it?"*) |
| The REQ as trace key | maxim 5 | Baseline and forward rule: RO-2 records the before-figures (361 of 736 test files carry `@covers`; 731 REQs have no test; 1,340 of 19,241 ledger events name a REQ); every new delivery event names its REQ or outcome; nothing legacy is backfilled |
| The safe-mode entry record | maxim 14 | The safe-mode entry event records the contract's content hash, its suspended list and its exit conditions; a contract edit while a session is open books a contract-amended event |
| Tampering | maxim 13 | RO-1 and RO-7 classify each cut candidate as common or special cause from its recorded provenance; special-cause clauses move to rationale records. A single failure is recorded as an insight and becomes a rule only on recurrence: a proposal cites at least the threshold of insight or GHI records of one class (3, in `data/recurrence_threshold.json`; operator: *"3 occurrences (Rec.)"*, *"Cited records (Rec.)"*), every pair at least one session lease apart by full timestamp (*"One lease apart (Rec.)"*), checked by `gz insights recurrence` |
| The operator's variety | maxim 17 | The operator initiates a work package, not each slice; Gate 5 sits per outcome, attested once at its work package's close; the passage log carries the baseline of human acts per delivered outcome. *Amended 2026-11-03* (§ 12): Gate 5 sits per work order, and an outcome's `validated` derives from its orders' |
| Acceptance criteria | maxim 8 | A REQ carries a statement (effect and rationale) and one or more pass/fail criteria (state or input → required outcome → evidence), on the `ghi-close` closure-contract precedent; proof binds to the criteria |
| Done drift | maxim 2 | Agents may draft REQs before freeze; after freeze the catalog verb refuses an edit to a baselined REQ except a reopening carrying the operator's words and attestor, which opens a new work package and resets that REQ's proof |
| REQ quality | protocol step 1 | Before freeze, the independent reviewer checks each baselined REQ against BABOK's nine criteria and returns failures by name, never rewriting; the validator checks only *testable* and *atomic*; *prioritized* is met at package level |
| Risk | maxim 12 | A short note at freeze (how the evidence could be green and still wrong) and the residual at validation, read at Gate 5; no scored register |
| Gate outcomes | protocol step 8 | *Amended 2026-11-03* (§ 12): Gate 5 now sits on the work order; how these four outcomes apply to an order is ruled at [RP-12 ruling 30](../RP-0012-contractor-kit.md#rulings) (2026-11-04, operator: *"A"*): each applies at the order, redirect as a superseding order in the same package and terminate returning the REQ to the package unbound. *Amended 2027-01-01* (operator: *"yes, approve group 2 with the drops and the risk change"*): a repair order that has become a new feature redirects to a work order, which is in another package or in none. As ruled on an outcome: Gate 5 on an outcome records one of proceed (→ `validated`), redirect (→ reopening, new work package), pause (→ `deferred` with a revisit condition) or terminate (→ withdrawal, never delivered); PRD FR-009's Completed, Partial and Dropped map to proceed, redirect and terminate |
| Derive | concept 3 | A REQ names the PRD FR or § 7 attributes it refines (`derives_from`); an FR with no deriving REQ is reported, and a PRD change lists the REQs it touches |
| Needs and requirements | concept 1 | The PRD FR or § 7 attribute is the stakeholder need, written by the operator; the catalog REQ is the system requirement derived from it, drafted by an agent and frozen by the operator. Solution wording in FRs is flagged for later rewording |

**The note's terms, mapped.** The note is grounding, not canon; where its glossary and this model
differ, this model governs and the mapping is:

| The note's term | The ruled records |
|---|---|
| work package, "a release-sequencing group of REQs, frozen for a release" | an outcome (the deliverable and its REQs), its work package (one dated, frozen attempt to deliver it) and its Release Package membership (the sequencing) |
| REQ, "an atomic statement of intent or needed effect" | intent is the PRD FR or § 7 attribute; the REQ is the system requirement derived from it, with pass/fail criteria |
| safe mode, "named governance rules are turned off" | every guard outside the `gate5_invariants` floor goes advisory; the contract names the suspensions, and the ledger pins the contract by hash at entry |

### 12. Construction and repair, four levels

Ruled 2026-11-03 in the R&D run [`repair-work-organization`](../../rnd/repair-work-organization.md),
signed off and funded that day (operator: *"yes, read in full - fund"*), and carried here on the
operator's go on its row 4 (*"row 4 is go"*). Each ruling is in that record with its question,
options and verbatim words; this section is its canon form. Where a decision above disagrees, this
section governs, and the decision carries an amended note.

**The level table is the canon form of the model** (operator: *"the table needs to kept and
associated as canon - it captures the design very well"*).

| Level | Construction | Repair | Succeeds | Decides | Who |
|---|---|---|---|---|---|
| Epic | Feature package | Return to service package | none (new) | why, and the measure of success: value delivered, or seaworthiness | Operator |
| Story | Work package | Repair package | the mADR | the cohesive grouping of orders; scope and footprint; initiation | Operator |
| Order | Work order | Repair order | the OBPI | the REQ-to-task binding and order; the freeze; inspection and buy-back; **Gate 5** | Coordinator, inspector, operator |
| Action | Task | Task | the TASK | one recorded action, its measure, its (V) mark | Craftsman |

- A feature package may be fulfilled by many combinations of work packages, and a work package
  draws REQs from any feature packages. Neither binds a release (operator: *"A wins because you
  elevate the feature pack to "epic" and keep the WP (mADR) as a story"*).
- A work package may ship part of its work; its remainder is rebundled.
- **Gate 5 sits at the order**, as on every OBPI (operator: *"answer was A"*). The package closes
  when its orders close and its why is answered; the epic carries the value or seaworthiness
  attestation. *Amended 2026-12-07*: a line repair order closes on the independent reviewer's
  confirmation, not Gate 5; a package closes by the operator's separate act. *Amended 2027-01-02* (§ 13.7): a
  line repair order at critical or catastrophic needs Gate 5.
- **An outcome's `validated` is derived, not attested**: it holds once every member REQ is
  SATISFIED and every work order that bound one has passed Gate 5, the last such Gate 5 event its
  evidence. Operator, 2026-11-03, verbatim: *"c - it is possible that a release package includes
  some completed work orders from a work package without completing the whole package, this is the
  decoupling we were working towards."* *Amended 2026-12-16* (§ 13.6): every approved REQ has
  a passing, current proof and every work order that delivered those REQs has a
  recorded `proceed`; a replacement order's proof and decision count when it delivered the work,
  and the original termination stays in the ledger. *Amended 2027-01-01*: the proof need not be at the commit under review; it is current until its requirement changes (operator: *"A"*).
- A Release Package may carry completed work orders from a work package that is not complete; the
  release record names them.
- A repair order freezes once its REQ is known, so a repair package stays open through exploration.
- Both top rows serve users: one delivers value, the other restores a seaworthy vessel. Return to
  service is the operator's act at the return to service package's close, apart from each order's
  Gate 5, and the MX flag closes on it (operator: *"Option A"*).

**One requirement, specialized** (operator: *"sounds an opportunity for classic inheritance - they
likely have some specialization"*). A base requirement carries statement, criteria, kind, revision
and proof. The **catalog requirement** keeps `member_of` an outcome, `derives_from` and `applies_to`.
The **repair requirement** is held on its repair package, names its problem report, and may name a
design REQ it aligns to. Proof runs one path. Which fields and how they are declared are RP-12's. *Declared 2026-11-05* ([RP-12 rulings 45 and 48](../RP-0012-contractor-kit.md#rulings)): both live in `data/catalog/reqs.json`, one `REQ-<n>` sequence, each marked `"specialization": "catalog"` or `"repair"`; the base carries `supersedes`; the repair requirement carries `held_on`, `problem_report` (the issue number) and `aligns_to`; `gz wp req new` writes it. *Amended 2026-12-07* (§ 13.1): the repair requirement is the FIX, `FIX-nnnn-<slug>` in `data/catalog/fixes.json`, living in one repair order and naming no package, reversing RP-12 ruling 45's shared `REQ-<n>` sequence; one proof path serves both. A repair order freezes once its FIXes are known.

**The input sets the REQ's relationship and the release.**

| Input | Relationship to a REQ | Release |
|---|---|---|
| New construction | states a new one | Release Package, minor |
| Repair (restore) | answers what must hold again | patch |
| Remodel | supersedes one: a new REQ transcends the prior, which stays whole with its evidence | Release Package, minor |
| Refactor | preserves them as invariants | patch |

A remodel revises forward: the new REQ carries a `supersedes` link and the prior is never edited
(operator: *"we don't change a req with a model as much as we supersede it"*; *"yes, A and it is
cleaner and addresses the discussion of revision - we revise forward into a new req."*). `revision`
counts editorial amendments only and never resets proof (RP-12 ruling 31, 2026-11-04). MX work advances
patches through the patch release skill, not one patch per item.

### 13. The taxonomy, the one home

Ruled 2026-11-22 to 2026-12-07 in the taxonomy walk, W1 to W86 of
[`drydock-taxonomy.md` § 9](../drydock-taxonomy.md#9-rulings), and adopted as canon by W35's
contract amendment of 2026-12-07 (operator: *"yes, ratified"*). This section is the one home of
the work, repair and catalog taxonomy (operator: *"A, the requirements model is the one
home"*). The taxonomy page is its dated record: each ruling there keeps its question, its options
and the operator's verbatim words, and each statement here cites the ruling it comes from. Where a
decision above disagrees, this section governs and the decision carries an amended note. A
units-of-work term or identifier grammar defined anywhere else is a defect; the witness that
refuses one is RP-2's, reading § 13.2's table against the identifier module.

#### 13.1 The levels and their records

§ 12's level table stands as the canon form of the model. Each of its cells is a record:

| Level | Construction | Repair | Closes by |
|---|---|---|---|
| Epic | Feature package, `FP-` | Return to service package, `RTS-` | the value attestation (feature package); the operator's return-to-service words (RTS package). Each is a named act, never Gate 5 |
| Story | Work package, `WP-` | Repair package, `RP-` | the operator's separate act, with no Gate 5 decision; a repair package on a read of its orders' final inspections and Gate 5s |
| Order | Work order, `WO-` | Repair order, `RO-` | Gate 5: the operator's attestation with proceed, redirect, pause or terminate; a line repair order on the independent reviewer's confirmation instead |
| Action | Task, `TASK-` | Task, `TASK-` | one commit with its `Task:` trailer; nothing sits below the task |

**What an order binds.** A work order binds catalog REQs (`REQ-`); a repair order binds FIXes
(`FIX-`), the repair requirement. Both share the base requirement's shape and one proof path.

- The work order's record lists the REQs it binds, editable while `opened` and fixed at its freeze;
  the `frozen` event books each at its `edits` count, and a catalog REQ is bound by at most one
  open order at a time.
- A FIX lives in one repair order, and so one package, for its whole life and is never reused. It names its order and no package. *Amended 2027-01-01*: its order lists it, it names neither, and its order may move to another package. On redirect, the superseding order writes new
  FIXes, each `supersedes` its counterpart, and the redirected order's FIXes close with it as
  superseded; on terminate the FIX is withdrawn with its order and the GHI stays open.
  A later repair of the same thing is a new FIX carrying `repeats`.
- A task's parent is the one REQ or FIX it drives; its start event records the order it ran
  under, and a validator holds the REQ or FIX to that order's list. Larger work splits into
  more tasks.

**A catalog REQ's architectural significance.** *Ruled 2026-12-20* (the pilotage contract's
§ Rulings of 2026-12-17 and 2026-12-20, operator *"A"*): an ADR records an architecture decision
and an architecturally significant requirement (ASR) is one significant enough to force one. A
catalog REQ carries two required fields: `significant`, a boolean, and `decided_by`, the ADR that
decides it or null (W3's parent-in-a-field). `decided_by` is named only on a significant REQ and
resolves through the identity seam as an outcome's `governed_by` does; a significant REQ whose
decision is not yet made names none and is listed as an advisory, never refused. `gz validate
--catalog` holds both rules.

**The packages.**

- **Return to service package.** One per opening of the out-of-service flag, naming its
  specification (the contract document for an incident, the check level for a scheduled check)
  and the repair and work packages it carries. `gz mx enter` requires it (#1303). It closes on the
  operator's return-to-service words, which ratify the handback, and the flag closes on it. This drydock is `RTS-0001-harbor-pilotage`, its contract the specification.
- **Feature package.** A list of outcomes and the story of why they belong together. The pool is
  draft-stage feature packages (operator, 2026-12-07: *"the pool is draft-stage FPs"*): each entry
  is an `FP-` record in `draft` status, its story listing outcomes not yet admitted; it leaves
  draft when every listed outcome is admitted, so a live feature package lists only catalog
  outcomes. An entry that records a real architecture decision also becomes a
  `proposed` ADR, each citing the other. The 221 entries convert after return to service
  under #1435.
- **Work package.** The construction story. It declares the `outcomes` it draws REQs from
  at initiation; an order binding a REQ outside them is refused, and widening them is a revision. Its charge is its tasking order, recorded as the operator's words on its
  `initiated` event. *Amended 2026-12-16* (§ 13.6): it records its authorized outcomes,
  original scope and approved changes, and holds no REQ baseline of its own; its orders freeze
  theirs, and the operator closes it after accounting for each order's result and any unfinished
  work. *Amended 2027-01-02* (§ 13.7): it declares no outcomes, and the refusal above goes with them.
- **Repair package.** The repair story. The GHIs it carries are its problem reports; one
  GHI yields many FIXes, each answering exactly one GHI, and a GHI closes when every FIX
  answering it holds, the close comment citing each FIX and how its order closed.
- **A package holding both kinds of work is split by what each part is**. Construction
  the drydock builds is carried in work packages of work orders binding catalog REQs admitted in
  the drydock; legacy construction moves from the OBPI to the work order under RP-14 (W23 as
  limited by W80).

**One repair discipline in every condition**. Drydock, safe mode and line GHI work all run
as repair package, repair order, FIX and task. What differs is the epic (a return to service
package only while the flag is open) and the close of a line repair order.

**Beside the levels.**

- **The catalog** says what must be true: PRD, then family, capability and outcome, exactly three
  catalog levels, then the REQ. Each record names its parent in a field, never by the
  spelling of its code. Outcomes are what is delivered and planned with; REQs are what must
  be true, what work orders bind and `@covers` proves; they meet at the derived `validated`.
- **The ADR** records one architecture decision, a peer of the catalog: `proposed`, `Current` or
  `Retired`, counted by edition, an identified edition being what approval makes Current.
- **The Release Package** is the cart for one release, carrying the version in its id;
  § 12's input table sets what rides a minor and what rides a patch. *Amended 2026-12-16*
  (§ 13.6): it stays open while its contents can change and closes at release attestation through
  `gz closeout`, writing one `release_recorded` event.
- **A squawk** is one reported discrepancy, the on-demand kind of maintenance against the scheduled
  checks; its write-up is the GHI, which carries the problem report, and the alarm test decides
  whether it is answered on the line or out of service.
- **Gate 5** is defined once, in the charter; the charter's text is RP-6's to correct.

#### 13.2 Identifiers

**One rule for every record id** (operator: *"yes, one rule for every record id"*):

- The form is `PREFIX-<n>-<slug>`. The number is the key; the slug is frozen at minting and starts
  with a letter.
- The short form `PREFIX-<n>` always resolves.
- The number is zero-padded to a minimum width, four digits and six for `TASK-`; it grows past the
  minimum, never wraps. Every sequence starts at `0001`, so a padded id never matches an old bare
  name such as `RO-5` or `WP-16`. *Amended 2026-12-09* (operator, verbatim *"A"*; the
  contract's § Rulings of 2026-12-09): a sequence mints from `0001`; a number § 13.3 holds keeps
  its value and is written only by re-identifying its record, never minted, and `RP-0000` is the
  one zero.
- Each kind has its own sequence. A number is never reused: it is minted from the store
  and the ledger together (#1351 is the defect where it is not).
- Ids order by number, never lexicographically.
- A commit names its task as `Task: TASK-<n>`.
- The grammar is a domain rule and lives in code: one domain module of identifier value objects,
  one class per kind, each holding its prefix, minimum width, slug rule, `create`, short-form
  resolution and numeric ordering. The table of kinds is derived from the classes, and no
  identifier grammar goes in configuration. The module is `RP-0002`'s to build.

**The kinds.** The witness reads this table against the module.

| Kind | Form | Minimum width | Record | Where it lives | Ruled by |
|---|---|---|---|---|---|
| `OUT` | `OUT-nnnn-<slug>` | 4 | outcome | `data/catalog/outcomes.json` | § 13.6 (2026-12-16) |
| `REQ` | `REQ-nnnn-<slug>` | 4 | catalog requirement | `data/catalog/reqs.json` | W6, W17, W30 |
| `FIX` | `FIX-nnnn-<slug>` | 4 | repair requirement | `data/catalog/fixes.json` | W6, W13, W16, W17 |
| `TASK` | `TASK-nnnnnn-<slug>` | 6 | task | the ledger | W22, W30 |
| `WP` | `WP-nnnn-<slug>` | 4 | work package | `data/catalog/work_packages.json`, kind `work` | W29, W30, W46 |
| `RP` | `RP-nnnn-<slug>` | 4 | repair package | `data/catalog/work_packages.json`, kind `repair` | W29, W30 |
| `WO` | `WO-nnnn-<slug>` | 4 | work order | `data/catalog/orders.json` | W30 |
| `RO` | `RO-nnnn-<slug>` | 4 | repair order | `data/catalog/orders.json` | W30 |
| `RTS` | `RTS-nnnn-<slug>` | 4 | return to service package | `data/catalog/return_to_service.json` | W32 |
| `FP` | `FP-nnnn-<slug>` | 4 | feature package | not yet named | W33, W73 |
| `GZ` | `GZ-<maj>.<min>.<patch>-<slug>`, the version its key; `GZ-<version>` resolves | none | Release Package | not yet named | W78 |
| `ADR` | `ADR-nnnn-<slug>`; an edition `ADR-nnnn-nnn`, its file `ADR-nnnn-nnn-<slug>.md` | 4; the edition 3 | ADR | not yet named | W71, W82; RP-6 H5 |
| `TAG` | `TAG-nnnn-<slug>` | 4 | tag-out line item | the ledger | RP-12 ruling 111; W30 |
| `ENT` | `ENT-nnnn-<slug>` | 4 | maintenance record entry, one per task | the ledger | RP-12 ruling 169; W30, W37, W50 |
| `DSC` | `DSC-nnnn-<slug>` | 4 | discrepancy. *Retired by ruling 2026-11-25* (operator: *"A: GHI is its record"*): a discrepancy is a GitHub issue. The code still writes this record until row 1(d) of the [conceptual model's](../../rnd/conceptual-model.md) disposition map is built | the ledger | RP-12 ruling 169; W30 |
| `D` | `D-<16 hex>`, a random nonce the runtime mints, never sequential | none | dispatch | the ledger | RP-12 ruling 1; the one named exception to W17 (2026-12-07) |

The `kind` field of a package agrees with its prefix. Git's `vX.Y.Z` tag stays the tooling
convention beside `GZ-`.

**Codes, not record ids.** The catalog's codes are governed by decision 2, not W17: a family is a
fixed three letters (`SES`), a capability its family and a number (`SES1`), an outcome its
capability and a dotted number (`SES1.4`), exactly three catalog levels.
Positional codes stop at the outcome, which is why the REQ's number is area-free. *Amended
2026-12-16* (§ 13.6): an outcome also carries the record id `OUT-nnnn-<slug>`; its code stays. Outside the
record-id rule too, and named by no ruling of the walk: the PRD's `FR-nnn`, the ledger's event id
`EV-…`, and the MX session's UUID.

**Today, against the rule** (read 2026-12-07 at `69cb72345`; each is `RP-0002`'s, under its
revision of 2026-12-07):

- The seam, `core/models.py`, knows four kinds, `ADR`, `OBPI`, `REQ` and `TASK` (`IdKind`), and
  holds the catalog REQ as `REQ-<n>`, with no padding and no slug (`CATALOG_REQ_ID_BODY`).
- `models/catalog.py` holds `WP-<NN>-<slug>` for both package kinds and `ORD-<NN>-<slug>` for
  both order kinds, each at a two-digit minimum.
- `events.py` holds `TAG-`, `ENT-` and `DSC-` at a two-digit minimum, the dispatch id, and a
  second copy of the `ORD-` grammar (`ORDER_ID_IN_ID_PATTERN`).
- Two slug grammars stand, the seam's `SLUG_BODY` (`[a-z0-9-]+`) and `events.py`'s
  `SLUG_PATTERN`, and neither requires the leading letter W17 rules; only the direct-fix
  `TASK-<slug>` form does.
- The grammars live in those three homes, against W34's one module.

#### 13.3 Aliases and legacy forms

**An id never changes.** An old name resolves to its record as an alias, and a retired number or
code is never reused (decision 2; W17; W30). The spent ledger is never rewritten: its rows are read
under the names and fields they were written with (W5, W19). Ids alias through the ledger's
`artifact_renamed` fold, which maps ids and never paths; a renamed page resolves through a
path-alias map under `data/` (W51). *Amended 2026-12-09* (operator, verbatim *"A"*; the
contract's § Rulings of 2026-12-09, the re-identified package's ledger): a package's old names
and held id alias by derivation instead, the identifier module keying each to its record's short
form, and the ledger's readers match a row's package by that key.

| Old name | What it becomes | Ruled by |
|---|---|---|
| `RP-n` and its older alias `RO-n`, for the drydock's packages | the record `RP-nnnn-<slug>`, keeping its number: `RP-0000` to `RP-0015` | W29, W30, W32 |
| `WP-01-astral-toolchain` | `RP-0009-astral-toolchain`, with `WP-01` and `WP-0001` its aliases, never reused; the first work package is `WP-0002` | W29, W30 |
| `ORD-<NN>-<slug>` | a `WO-` or `RO-` id, by its package's kind | W30 |
| legacy `ADR-x.y.z-<slug>`, `OBPI-x.y.z-NN-<slug>`, `REQ-<semver>-NN-NN`, `TASK-<semver>-NN-NN-NN` and `TASK-<slug>[-#<ghi>]` | frozen for past work, resolving through `artifact_renamed`; old attestation evidence is never rewritten; the legacy states map to their successors in RP-14's migration map | decision 2; W22, W77 |
| `ADR-pool.<slug>` | the alias of its draft feature package, `FP-nnnn-<slug>`; the entries convert under #1435 | W73, W76 |
| `harbor-roN-<slug>.md`, the package pages | `RP-nnnn-<slug>.md` (*harbor* allowed in the slug), behind the path-alias map, which a check holds to cover every renamed path; RP-0 gets its own page, `RP-0000-<slug>.md` | W51 |

**No sub-id remains** (operator, 2026-12-07, verbatim: *"A. i don't want sub ids because they are
ad hoc and vibed"*; W90). A number a page coined for a part of its own work, its findings, its
decisions or its questions is not an identifier and is not kept as one. This supersedes, for live
text, the conceptual-model decision *the sub-ids are settled*, which had kept them as dated
citations on their pages.

- **Live text and code carry none.** Every live citation, in the pages' live sections, code,
  docstrings, tests, skills and rules, is rewritten to the id of the record that replaces it, as
  the table below places each. `Order.aliases` and `ORDER_ALIAS_PATTERN` retire.
- **Dated records keep their words.** The spent ledger, the handoffs, `rulings.jsonl` and the
  pages' dated rulings are never rewritten (W5; W35 item 1). Each page that coined sub-ids carries
  a forward note mapping them to the records that replaced them, so a reader can follow one;
  nothing resolves them.
- **No new one is coined.** A witness refuses a sub-id coined in live text.
- **When.** The rewrite rides the minting of every unit (W31, W80), which mints the ids it needs.
  A decision's citation is rewritten to its typed decision event, so Movement D's work package
  comes into the drydock, `RTS-0001` carrying it, admitted and initiated by the operator under the
  conceptual model's commission (W91); no sub-id survives return to service.

| Sub-id | What it named | The record that replaces it |
|---|---|---|
| `O`*n*, tranche *n*, RP-13's `R`*n*, `F`*n* and `T0` | a slice of a package's work | a repair or work order, `RO-`/`WO-nnnn` (W30, W31, W37) |
| act *n*, step *n* | an action | a task, `TASK-nnnnnn`; *act* only as a named act of a position (W22, W37) |
| `CO-`*n*, change-order item *n* | a change to a package | a revision, a ledger event on the package (W27, W43) |
| RP-7's `F`*n*, hidden finding *n*, a list-of-discrepancies line, the taxonomy walk's correction `U`*n* | a finding | a GHI: one discrepancy, one failure mechanism |
| ruling *n*, held ruling `H`*n*, executive decision *n*, `Q`*n*, the taxonomy walk's ruling `W`*n* | a decision | a typed decision event on the ledger (Movement D) |
| refusal *n* | an obligation | a catalog REQ, or a FIX where built work fails one of record |
| open point *n*, open question *n*, the taxonomy walk's open point `T`*n* | a question not yet ruled | a question put at its owning order's opening, its answer a decision event (W84) |

*Amended 2026-12-07* (operator, verbatim: *"A (get rid of these ad hoc vibisms)"*; the contract's
§ Rulings of 2026-12-07, the walk's own numbers): the taxonomy walk's `W`*n*, `T`*n* and `U`*n* are
sub-ids like the rest. This section's own citations of them are live text and are rewritten with
the others; the taxonomy page, a dated record, keeps them.

**Retired, never minted or never reused.**

- Withdrawn before any was built: `REQ-C<n>` and the 2026-10-16 WP-4 shapes (W24); the engineering
  order `EO-` and the change proposal `ECP-` (W38); the amendment's `AMD-<semver>-NN`,
  `REQ-<semver>-ANN-NN` and `TASK-<semver>-ANN-…` (W42); the template's `RELEASE-{{version}}` (W78;
  RP-4 ruling 7).
- Retired, standing as dated names that no new id can match: the work packages `WO-1` to `WO-11`
  (retired 2026-10-16), the GHI-keyed `WP-1` to `WP-16` (2026-10-16) and the change orders `CO-1`
  to `CO-7` (W27, W30).

**Today** (read 2026-12-07): nothing resolves `RP-n` or `RO-n` (#1302, open); the free-text
`WorkPackage.aliases` holds one value, `RO-9`, and `Order.aliases` none, with no reader resolving
either; `artifact_renamed` holds 187 rows, all over ADR and OBPI ids; no path-alias map exists.
Each is `RP-0002`'s, and the path-alias map is RP-0's with the page renames (W51). The
sub-id rewrite and its witness are RP-0's, with the minting (W90). Measured for W51 on 2026-11-24:
*"ruling n"* 2,591 citations, 885 of them in `src/`; *"tranche n"* 537.

#### 13.4 Closed sets

A closed set changes only by a recorded ruling that names the change. Each set below is the
ruled one; where code holds another, the paragraph *Today* names it.

**States.**

- **Order**, work or repair: `opened → frozen → commenced → accepted → closed`. A repair
  order freezes once its FIXes are known, so a repair package stays open through exploration
  (§ 12). *Amended 2027-01-02* (§ 13.7): `ready` in place of `accepted`; `opened → closed` too, for a
  *terminate* or for work already landed.
- **Repair package**: `initiated → closed`. **Work package**: the five states
  RP-5 built, `initiated → frozen → commenced → accepted → closed`; whether a work package whose
  work sits on its orders keeps a freeze of its own is put at RP-5's order opening.
  *Amended 2026-12-16* (§ 13.6): a work package holds no REQ baseline of its own, its orders
  freezing theirs; which of RP-5's states it keeps is still RP-5's to rule.
  *Ruled 2026-12-22* (operator, verbatim: *"A. The work package has two states, `initiated`
  and `closed`. It stays `initiated` while its orders progress. Freeze and Gate 5 happen at
  the order. Package close is my separate act."*): `initiated → closed`. Built that day: a work
  order opens and freezes, and a package holding one refuses its own freeze. The five-state
  form still runs on a package holding no order until RP-5 removes it.
- **Return to service package**: open while the flag is open, closed by the operator's
  return-to-service words. **Feature package**: `draft` until every listed outcome is
  admitted, then out of draft, closed by its value attestation.
- **Outcome**: decision 4's lifecycle with `blocked`, `deferred` and the terminal `withdrawn`;
  `validated` is derived (§ 12). *Amended 2026-12-16* (§ 13.6): `queued → designing → specified →
  verified → validated → released`, with `blocked`, `deferred` and `withdrawn`; `planned`,
  `in_progress`, `implemented` and `reviewed` are removed.
- **REQ and FIX proof**: `SATISFIED`, `UNSATISFIED`, `UNKNOWN`, held only in the ledger. **Kind**, on every REQ and FIX: `BEHAVIOR`, `SUPPORT`, `STRUCTURAL-FENCE`, each with its
  proof channel (group 2, live).
- **ADR**: `proposed`, `Current`, `Retired`.
- **The GHI's problem report**: recorded, classified, resolved, closed. It closes when every
  FIX answering it holds.
- **Out of service**: one state, on or off (2026-11-02). Within it the **check level**, A to
  D, sets what comes down: A and B are line work, C and D take the vessel out of service, and the
  alarm test decides.

**Decisions and exits.**

- **Gate 5**: `proceed`, `redirect`, `pause`, `terminate`. *Amended 2027-01-02* (§ 13.7): and `continue`, which sends a
  `ready` order back to work under the same freeze.
- **The rework bound's exits**: `reopen`, `departure`, `hold`, `terminate`.
- **A handoff's resume ruling**: `proceed`, `pause`, `hold`, `revert`.

**The change ladder**. Four rungs: pen and ink, revision, attachment, supplement. A
supplement is a new package record naming the package it supplements; the opening package stays
whole with its frozen test and evidence. Alteration and departure from specification are not
rungs: they are two lists on the package, recorded on the same `work_package_changed` event.

**The drydock's records**.

- **Tag**: class `Danger` or `Caution`; position hung `off`, `advisory` or `recording`, and found
  any of those or `on`; source `order-work`, `standard-disconnect`, `mel-bypass` or
  `surveillant-stop`; surface kind `validator`, `check`, `hook` or `path`; check level `C` or `D`.
- **Discrepancy**: grade `blocks-return-to-service` or `due-by-event`; source `left-broken`,
  `inspector-rejection` or `found-in-work`.

**Control roles**. The MEL role field carries the census's set with its two colliding names
renamed: gate, safeguard, **interlock** (the census's tripwire), **annunciator** (the census's
alarm) and monitor. *Alarm* and *tripwire* keep RP-10's senses: an alarm stops the work; a
tripwire records and does not stop it.

**Positions and personas**.

- A **position** is an obligation, the authority to meet it and the responsibility for it; a
  **persona** is a disposition. A guard can refuse on a position, told by its dispatch record,
  and never on a persona.
- The positions: craftsman, with repair and restoration its sub-positions; reviewer, one position
  at the second-person tier with spec and quality its sub-roles; QAI (the inspector); coordinator;
  surveillant; operator; captain; crew; and the orchestrating session.
- The positions record, beside the project glossary, declares which personas may fill which
  positions; each dispatch record names both; `ROLE_PERSONA_MAP` reads the record; the persona
  files no longer call themselves roles.
- The runtime's dispatch roles: `Implementer` (the craftsman on a repair package), `SingleDriver`,
  `Repair`, `Restoration`, `SpecReviewer`, `QualityReviewer`.

**The floor and what never suspends**. The floor is `GATE5_INVARIANTS`, five guards pinned
by name: Gate 5 attestation, secrets, operator PII, the ledger through verbs, grader-gaming. What
safe mode never suspends is the floor, plus the PRIME DIRECTIVE, no control removed, and the checks
pinned by check level (lint and the fast static checks, the pytest ban, authorship). Entry, exit
and lease renewal happen only on the operator's word, the agent performing each through `gz-mx`.

**Today** (read 2026-12-07 at `69cb72345`):

- `WorkPackageRung` holds six values, `change_order`, `alteration` and `departure` among them
  (`events.py:1852`); RP-5's, a blocking line.
- The package `kind` is `delivery | repair` (`models/catalog.py:204`), not `work | repair`; RP-5's, a blocking
  line.
- The repair requirement is `RepairReq` with `specialization: "repair"` in `reqs.json`, not a FIX
  in `fixes.json`; RP-12's, a blocking line.
- `WorkPackageExit`'s docstring names *"the rework bound"* (`events.py:1857`); RP-14's, a blocking line.
- `pipeline_dispatch.py:31` keys a bare `"Reviewer"`; no positions record exists, and
  `ROLE_PERSONA_MAP` keys dispatch roles straight to persona files; RP-12's, a blocking line.
- The marker and `gz mx enter` keep two levels, `hangar | drydock`; RP-13's, a blocking line (#1304).
- No MEL record exists in `data/` or `src/gzkit`; its role field, with interlock and annunciator,
  is RP-13's to build.

#### 13.5 Terms of art

**How a word is settled**. Each overloaded word was ruled on its own. Where the senses
differ enough to mislead, no sense owns the bare word and each is written qualified; where they
share a reading, the word stands unchanged, with latitude for ordinary English. A term
canonical to Python is not renamed by gzkit. These rules bind a word used as a term of art,
not its ordinary English use.

| Word | As a term of art | Ruled by |
|---|---|---|
| *order* | Bare, the order work level: a work order or a repair order. *Standing order* and *tasking order* are written in full; the tasking order is a work package's charge. The unruled uses go: build orders, an "Order" column, the campaign order, the order of working | W26, W84 |
| *level* | Never bare: *work level* (epic, story, order, action), *check level* (A to D), *catalog level* (family, capability, outcome), *severity level*, the MEL's *setting*. The standby level is retired | W53, W83; T17, #1304 |
| *run*, the noun | Never bare: *R&D run*, *chore run*, *flight-test run*, the ARB receipt's `run_id`. The acceptance "run id" is the package or order id it holds | W54 |
| *block*, the noun | Never bare: *token block*, *rework block*. The release ladder's block is retired | W55, W81; W38 |
| *package* | Never bare: feature package, work package, repair package, return to service package, Release Package; and *Python package*, whose word stays. *Package map* is a compound term. *Delivery package* reads work package | W46, W56 |
| *repair* | One concept, the kind of work that restores declared intent, qualified by the thing repaired or the kind of repair action: *chore repair*, *line repair*, *drydock repair*. The repair requirement is the FIX. A chore is scheduled, repeating maintenance, its own kind beside drydock, safe mode and line GHI work; its repair rung writes under the chore's own records, outside W10's package, order, FIX and task discipline | W57 |
| *fix* | The FIX record, and the ordinary `fix(…):` commit type. *Rework* reads *rework*: the rework bound, the rework exit, the `reworks` field | W19, W81 |
| *freeze* | Always qualified, and lock-down only: *order freeze*, *package freeze*, *induction freeze*. The set-aside sense is written *kept as legacy*. Pydantic's `frozen=True` is untouched | W58 |
| *revision* | The change ladder's rung only. A REQ's or FIX's editorial counter is `edits`; an ADR is counted by edition | W27, W28, W82 |
| *amendment* | Not a record kind: a change to an obligation is a new REQ that `supersedes` the prior. The contract amendment and the handback amendment keep the word | W42, W43 |
| *work order* | The order level only, never a GHI. A GHI carries a problem report. *Amended 2027-01-01*: the record is called a *GitHub issue*, and there is no second document | W39 |
| *squawk* | One reported discrepancy, the on-demand kind of maintenance; the GHI is its write-up | W40 |
| *visit* | A packaged group of chores, a phase of a check at its check level, named by its subject. Letters A to D name check levels only | W41, W46 |
| *handback* | The transfer of custody at seaworthiness, the amendment the operator ratifies. A subagent's return is the *dispatch report* | W48 |
| *act* | Only a named act of a position: initiation, commencement, stop work, return to service. Nothing sits below the task | W37 |
| *proceed*, *pause*, *hold*, *departure*, *terminate*, *advisory*, *clearance*, *gate*, *sortie*, *checkpoint*, *dispatch* | Unchanged: in each, the senses share one reading. Gate 5 is W36's | W59 to W69 |
| *hangar*, *drydock* | Synonyms for the one out-of-service state | T17 |

**Retired terms.** Each is replaced as shown and is not used as a term of art in live text:

- *tranche* → repair or work order; *task card* → task;
- *engineering order*, *change proposal* → retired with the 2026-10-05 ladder;
- *change order* → revision;
- *punch list* → list of discrepancies; *register*, inside the hangar → the work package log;
  *repairer*, *restorer* and *restoration contractor* → the craftsman's repair or restoration
  position; *crosswalk* → the project glossary's drydock entries, or the positions record (the contractor-kit run's decisions, `docs/rnd/contractor-kit.md`);
- *the passage log* → a closed dated record since 2026-11-24, succeeded by the maintenance record.

#### 13.6 The corrections of 2026-12-16

The operator's five corrections to the taxonomy record of 2026-12-13
([`requirements-work-release-taxonomy-2026-12-13.md`](requirements-work-release-taxonomy-2026-12-13.md),
reviewed at `eb4d88746`), adopted 2026-12-16 as step 0 of the drydock's order of work (contract
§ Rulings of 2026-12-16; operator: *"approve"*, then *"yes, proceed"*). Where an earlier statement
in this model disagrees, this section governs, and the earlier statement carries an amended note.

1. **Work authorization and completion.** The work package records the authorized outcomes, its
   original scope and every approved change. Each work order freezes its own requirements and
   records its own Gate 5 decision. The operator closes the package by a separate act, after
   accounting for each order's result and any unfinished work. The work package holds no REQ
   baseline of its own.
2. **Outcome specification and validation.** Each outcome has a stable record id,
   `OUT-nnnn-<slug>`, and a Markdown specification; its catalog code (`SES1.4`, decision 2) stays
   its code. The operator approves the specification and confirms its REQs cover the deliverable;
   the ledger records the approved document's commit and the exact REQ set, and the approval is
   renewed when the promised result or the REQ set changes. `validated` is derived when every
   approved REQ has a passing, current proof and every work order that delivered
   those REQs has a recorded `proceed`. When a replacement order delivered the work, its proof and
   decision count, and the original termination stays in the ledger. *Amended 2027-01-01*: the proof need not be at the commit under review; it is current until its requirement changes (operator: *"A"*).
3. **Release closure.** A Release Package stays open while its contents can change. At release
   attestation through `gz closeout` it closes and writes one `release_recorded` event: the
   version, the shipped commit, the shipped outcomes and repairs, and links to supporting evidence.
4. **Outcome lifecycle.** `planned`, `in_progress`, `implemented` and `reviewed` are removed,
   leaving `queued → designing → specified → verified → validated → released`, with `blocked`,
   `deferred` and the terminal `withdrawn`. Construction progress is tracked on work packages and
   orders.
5. **Legacy self-close.** No legacy OBPI completion closes without a human Gate 5: the completion
   hook's self-close exception is removed. The line repair order's close on the independent
   reviewer's confirmation stays confined to the new repair workflow.

**Not yet built** (read 2026-12-16): no outcome record, `OUT-` kind, specification approval
event or `release_recorded` event exists; the completion hook (`.claude/hooks/obpi-completion-validator.py`,
`requires_human`) still lets exception mode self-close. Each is the owning package's work in the
contract's order of work: steps 1 and 5 for the outcome and the release, RP-14 for the hook.
*Landed 2026-12-18* (the contract's § Rulings of 2026-12-18): the outcome record's `OUT-` id,
`source`, `modules` and `specification` in `gzkit.models.catalog`, held by `gz validate --catalog`;
the specification approval event and the lifecycle of correction 4 are not yet built. *Landed
2026-12-18*, the same day: an outcome is named by its `OUT-` id wherever a record or event points
at one, a catalog REQ's `member_of`, a work package's `outcome`, an outcome's `depends_on` and
`outcome_transitioned`, its code a label; `gz wp new --outcome` takes the id or its short form,
`OUT-nnnn`, and refuses the code (operator, *"A"*). A feature file's tag keeps the code, a label.
*Landed 2026-12-20* (RP-11 Path 1, the operator's rulings of that day,
[`RP-0011-intake.md` § Path 1](../RP-0011-intake.md#path-1-2026-12-20)): the lifecycle
of correction 4, `withdrawn` its terminal state; the specification approval event,
`outcome_specification_approved`, booked with the move into `specified` that cites it; the
intake, null to `queued` on the first admission only, carrying the admitted record and REQ set;
and `catalog_req_admitted`, the event for adding a REQ. `validated` is derived and never booked.

#### 13.7 The changes of 2027-01-01 and 2027-01-02

The operator ruled the whole taxonomy again, record by record, and the result is
[the specification](../specifications/README.md). **It says what each record holds, its states and
who approves it.** This section stays the home of the names and the id forms. Where an earlier
statement in this model disagrees with the specification, the specification governs. The
differences that matter most:

1. **Outcomes sit with orders.** A work package only groups orders (operator, 2027-01-02: *"the
   outcomes sit with the orders and not the packages"*). This replaces the declared list of
   2026-11-22 and correction 1's authorized outcomes.
2. **Gate 5 has five decisions**, `continue` the fifth, and the five gates are five questions every
   order answers. [The charter](../GovZero/charter.md) holds their definitions.
3. **Serious repairs need Gate 5 in normal service**, at critical or catastrophic.
4. **An outcome may be withdrawn** once no open order is working on it, in place of waiting for its
   package to close.
5. **A changed promise ships in a minor release** at least.
6. **New kinds.** `TRL-nnnn-<slug>` for a trial, `RSK-nnnn-<slug>` for a risk and `RET-nnnn-<slug>`
   for a retirement. A campaign plan is known by the date of its edition. None is in § 13.2's table
   yet, because that table is read against the code, which does not have them.

## Family schemes — the candidates, as drafted for selection

Selected: Scheme A, banded as decision 8.3 records. Schemes B and C are kept as the alternatives
considered.

*Amended 2026-11-11*, from the R&D run [`hexagonal-specification`](../../rnd/hexagonal-specification.md) (decision
*two findings on the families*), on the operator's go (*"Yes, amend it"*): **the families were not derived from
REQs.** Every scheme below was drawn top-down from the `gz` verb surface and `src/gzkit` before any outcome or REQ
existed, and none has been filed under the legend since: `data/catalog/outcomes.json` and `data/catalog/reqs.json`
are empty. The legend is a frame for REQs to be filed under, not a grouping found in them. Whether its families
match the subdomains that the REQs, once admitted, would show is unchecked; that run holds the question.

FDAU's adoption checklist asks which labels "describe stable domain areas, and which currently
describe a release, team, or temporary campaign", and asks for each family's one-sentence scope.
Three schemes follow, drawn from the `gz` verb surface and `src/gzkit` as of 2026-10-18. The letters
are this project's legend, not FDAU's.

### Scheme A — product responsibility (selected, banded by decision 8.3)

| Letter | Family scope | Belongs | Does not belong |
|---|---|---|---|
| R | Requirements and work: intent, the catalog and the labor that delivers it | PRD, constitution, catalog, work packages, task cards, Release Packages; today's `prd`, `constitute`, `specify`, `plan`, `obpi`, `task` verbs | decision records |
| D | Decision records | ADR authoring, decision status, supersession, pool and promotion, evaluation | delivery state of any kind |
| L | Ledger and state | the append-only ledger and its schema, state and status views, frontmatter coherence, the alias layer, the backlog board, bulletins | the evidence producers themselves |
| G | Gates and verification | `check`, tests, smoke, behave, `covers`, drift, test shape, every validator that spans families (the corpus lineage and shape validators among them), ARB receipts, canaries | human attestation; a unit's own tests, which stay with its outcome |
| A | Attestation and closeout | Gate 5, attestation, closeout, audit, completion reversal | automated verification |
| X | Airlock and entry | the airlock, permitted entry, ontology imaging, the focused context loader | session memory |
| H | Session continuity | handoffs, the ruling store, session orientation, insights | ecosystem transit (X) |
| C | Control surfaces and corpus | AGENTS.md composition, the content corpus, vendor sync, skills, rules, personas, roles, readiness, the knowledge bundle | product verification |
| M | Maintenance | the MX hangar, safe mode, chores, tidy, preflight, GHI repair routing, cross-repo issue filing | feature or requirements work (GHIs carry repair only) |
| P | Packaging and release | init, upgrade, patch release, git-sync, parity, distribution, feature flags | release planning (R) |
| Q | Quality attributes | the PRD §7 attributes and every cross-cutting NFR (decision 8.1) | functional behaviour |

*Tradeoff.* Each family is a responsibility that stays put when the delivery method changes, which is
the property FDAU's slip test needs. The cost is eleven families, and R must hold both intent and
labor, so its families need care (R1 intent, R2 catalog, R3 work, R4 release planning, for example).

### Scheme B — governance loop stage

I intent (PRD, constitution, catalog, ADR) · L plan (work packages, Release Packages, task cards) ·
E execute (airlock, context, pipeline runtime, token blocks) · V verify (gates, tests, behave, ARB,
validators, canaries) · T attest (Gate 5, closeout, audit) · S ship (patch, git-sync, distribution,
init, upgrade) · K keep (ledger, state, handoffs, insights, corpus, control surfaces) · M maintain
(MX, chores, tidy, GHI) · Q quality attributes.

*Tradeoff.* It reads like the workflow, but the workflow is what this drydock is redesigning, so
outcomes would change family whenever the loop changes, which is FDAU's "temporary campaign" warning.
K becomes a grab-bag, and the ledger, used by every stage, has no natural home.

### Scheme C — audience

O operator surfaces (verbs humans run) · G agent surfaces (skills, rules, AGENTS.md, hooks, corpus,
airlock) · R the record (ledger, state, receipts, insights) · V the verification engine · A adopter
distribution · Q quality attributes.

*Tradeoff.* Six families, easy to hold in the head, but one feature splits across families
(`gz mx enter` is an operator surface while the MX checkpoint is an agent surface), and audience is
already carried by the `user_facing` flag (decision 10), so the family would repeat a field.

### PRD dispositions

Every PRD item receives one disposition. The PRD was amended to match on 2026-10-18
([PRD § 19](../../design/prd/PRD-GZKIT-1.0.0.md#19-amendments)).

| PRD item | A | B | C | Disposition |
|---|---|---|---|---|
| FR-001 Project Initialization | P | S | A | mapped; the wording names `docs/briefs/`, `docs/adr/` and `docs/audit/`, but `gz init` creates `design/adr/`, `design/constitutions/` and `design/prd/` (observed in a scratch repository 2026-10-18), so the FR is amended against the verb |
| FR-002 PRD Management | R | I | O | mapped |
| FR-003 Constitution Management | R | I | O | mapped |
| FR-004 Brief Creation | R | L | O | retired: `gz specify` now creates an OBPI and no standalone brief exists; its intent, a scoped statement before work, is absorbed by work package authoring |
| FR-005 ADR Creation | D, R | I, L | O | split: the decision record → D; the checklist, the `obpis/` directory and lane-from-interview retire (decisions 6, 9, 10) |
| FR-005a OBPI Brief Creation | R | L | O | split: work package authoring → R; the OBPI numbering is frozen behind aliases (decisions 2, 7) |
| FR-005b Closeout Ceremony | A | T | O | split: evidence presentation and attestation → A; "all OBPIs complete" becomes per-outcome validation (decision 4) |
| FR-006 Gate Verification | G | V | V | mapped; "(Heavy only)" becomes "for user-facing outcomes" (decision 10) |
| FR-007 State Management | L | K | R | mapped; the PRD → Brief → ADR graph becomes the catalog graph |
| FR-008 Status Display | L | K | O | mapped; "Display current lane" retires with the ADR lane |
| FR-009 Attestation Recording | A | T | O | mapped |
| FR-010 Audit Generation | A | T | R | mapped |
| FR-011 Ledger System | L | K | R | mapped |
| FR-012 Claude Hooks Integration | C | K | G | mapped; amended for the multi-vendor hook set |
| §7 Performance | Q | Q | Q | mapped; its budget moves to JSON (a value in Markdown is illustrative) and it takes `applies_to` |
| §7 Determinism | Q | Q | Q | mapped |
| §7 Explainability | Q | Q | Q | mapped |
| §7 Accessibility | Q | Q | Q | mapped |

**Behaviour the PRD does not name** received new FRs on 2026-10-18 (FR-013 to FR-031, with the
requirements catalog itself added as FR-015 and work package and outcome validation as FR-013 and
FR-014): the airlock (A: X),
handoffs and the ruling store (H), insights (H), the MX hangar and safe mode (M), chores (M),
cross-repo issue filing (M), the content corpus and AGENTS.md composition (C), skills and vendor sync
(C), ARB receipts and canaries (G), task cards and Release Packages (R), patch release, git-sync and
feature flags (P), and the operator bulletin (L, pooled).

## Paper migration test

FDAU's five-step test, run on paper on 2026-10-18 over the four kinds of item it names. Codes below
use Scheme A, which the operator then selected (decision 8.3); no catalog entry, alias or event was
written.

### Step 1 — freeze and alias

| Item | FDAU's kind | Legacy identity | Under the model |
|---|---|---|---|
| ADR-0.0.74 MX hangar | foundation-like ADR | 1 ADR, 20 OBPIs, 77 distinct REQs, 23 test files, 0 tagged scenarios | decision record `ADR-0.0.74` (accepted); family M1 "maintenance hangar" with one outcome per delivered mechanism (marker, checkpoint, floor, enter, exit, MX log, awareness hook, skill binding, lease); item 10 is a withdrawal record, not an outcome; 77 REQs keep their ids as aliases with `member_of` set |
| ADR-0.35.0 canon-entry corpus landing | feature ADR with a real decision | 1 ADR, 20 OBPIs (11 complete), 169 REQs, 17 feature files, 47 tagged REQs | decision record `ADR-0.35.0` holds the tombstone algebra; items 1–14 become outcomes in C, except the rendition-lineage validator (item 6) and the corpus shape witness (item 11), which go to G under decision 8.3; items 15–20 (pipeline run position, next command, served procedure, dispatch recording, lock continuity, skill cutover) become outcomes in R3, not governed by the tombstone decision |
| ADR-0.28.0 focused context loader | feature with no new architectural choice | 1 ADR, 2 OBPIs, 13 REQs, lite lane | one outcome in X with `governed_by: []`; its five numbered "decisions" (a verb, Markdown output, `@covers`-first discovery, two OBPIs, lite lane) are local design choices that belong in the outcome's design, not an ADR |
| ADR-pool.operator-bulletin | pooled idea | 1 pool file, no OBPIs | outcomes `queued` in L with `depends_on` the token-block and hangar occupancy outcomes; the pool file becomes a decision record with status `proposed` for its four selections |

### Step 2 — consumers of version-shaped ids

Measured 2026-10-18: 91 ADR packages and 221 pool entries; 1372 ledger rows carrying an `adr_id`;
371 Python files under `src/gzkit` naming `ADR-` or `OBPI-`; 358 test files carrying `@covers` REQ
bindings; 415 scenario REQ tags; the id grammar pinned by `src/gzkit/schemas/adr.json` and
`src/gzkit/schemas/obpi.json`. Commands, in order: `ls docs/design/adr/pre-release docs/design/adr/foundation | wc -l`,
`ls docs/design/adr/pool | wc -l`, `grep -c '"adr_id"' .gzkit/ledger.jsonl`,
`grep -rlE 'ADR-|OBPI-' src/gzkit --include='*.py' | wc -l`,
`grep -rlE '@covers\(.REQ-|covers\("REQ-' tests | wc -l`,
`grep -rhoE '@REQ-[0-9.]+-[0-9]+-[0-9]+' features | wc -l`. (The identifier program's 105 of
2026-10-10 used a narrower expression; the two figures are not comparable.) Every one of these reads
through the alias layer before any authoring rule changes: that is RO-2.

### Step 3 — separate views

| View | ADR-0.0.74 | ADR-0.35.0 | ADR-0.28.0 | operator-bulletin |
|---|---|---|---|---|
| Decision | accepted | accepted (tombstone algebra) | none | proposed |
| Outcome | M1.x validated (completed and attested) | C outcomes 1–14 mixed; R3 outcomes 15–20 queued or in progress | X outcome validated | L outcomes queued |
| Release | `released_in` from the ledger release records | C and R3 outcomes in separate Release Packages if they slip apart | `released_in` from the ledger | no Release Package |

### Step 4 — simulations

- **A slip.** The bulletin's outcomes move from a Release Package targeting 0.36 to one targeting
  0.37: only the membership changes; codes, dependencies and evidence are untouched. Today the same
  move for ADR-0.35.0 items 15–20 would leave them named `OBPI-0.35.0-15…20` in a release they no
  longer target, or force a re-cut.
- **One decision governing two features.** ADR-0.0.41 (token blocks) governs both the pipeline's lock
  continuity (ADR-0.35.0 item 19, in R3) and the MX hangar's lease, which reads the session lock's TTL
  (`src/gzkit/mx/hardening.py`, commit `d5fcd5c3f`). Both outcomes carry `governed_by: [ADR-0.0.41]`;
  neither belongs to the other's ADR.
- **Supersession.** The operator's 2026-10-18 ruling that expiry "is booked and announced, never
  evicted" supersedes TTL reaping for the hangar. Under the model a new decision record supersedes the
  reaping clause of ADR-0.0.41, the affected REQs take a new revision, and their proof resets to
  `UNKNOWN` until revalidated, while the shipped evidence stays attached to the earlier revision. The
  surface amendment of REQ-0.0.74-05-01 in `d5fcd5c3f` is that pattern, done by hand today. *A record
  of 2026-10-18; under § 12 (2026-11-03) the affected REQs are superseded by new REQs, the prior
  ones kept whole with their evidence.*

**Verdict on paper: pass.** Only membership changes on a slip, evidence stays linked through the
aliases, and supersession moves decision authority without erasing shipped history.

### What the test surfaced

1. **A reused version slot.** `ADR-0.28.0` first named *chores-system-maturity-absorption*
   (`adr_created` 2026-03-22), was demoted to the pool on 2026-05-23, and was reassigned to
   *focused-context-loader* the next day. `OBPI-0.28.0-01` names both `chores-cli` (parked 2026-07-22)
   and `context-core`, separated only by slug. A version-coded identity reused for an unrelated
   feature is the hazard FDAU's method exists to remove; under decision 2 a retired code is never
   reused.
2. **User-facing items with no scenarios.** ADR-0.0.74 adds `gz mx enter` and `gz mx exit` and
   ADR-0.28.0 adds `gz context`, yet no feature file carries their REQ tags. Under decision 10 their
   outcomes would report BDD gaps.
3. **A lane that disagrees with the heavy-lane test.** ADR-0.28.0 chose the lite lane because "the
   verb adds no schema, ledger event, or runtime contract", but `AGENTS.md` § Gate Covenant lists a
   CLI used by humans among the heavy-lane surfaces. Decision 10's `user_facing` test, applied to the
   outcome, removes the per-ADR judgment.

### Step 5 — approval

Half reached. The operator chose the family legend (decision 8.3). The compatibility path (RO-2's
resolver, RO-3's schema) still needs approval before any creation, audit, promotion or release
tooling changes. The
current gates stay in force until then.

## What adopting the model changes elsewhere

Nothing below is changed by this document; each is a coupled surface the adoption must amend.

- `AGENTS.md` § Gate Covenant: lane wording moves from the ADR to the outcome (decision 10).
- [The general arrangement](../harbor-pilotage-candidate-2026-10-15.md#the-general-arrangement): its
  work-package and Release Package cells (amended there 2026-10-18 by pointer to this document;
  rewritten there 2026-10-30 as one description with this model as its detail).
- The identifier migration program's work-package row (amended there 2026-10-18).
- `docs/governance/GovZero/adr-lifecycle.md`, its own identifier scheme (already flagged by the
  identifier program's phase 0).
- ~~The PRD~~ — amended 2026-10-18 (FR-004 retired, FR-005/005a/005b split, FR-013 to FR-031 added).
- The `gz-design`, `gz-obpi-pipeline` and `gz-adr-create` skills, which assume an ADR parents its
  work.
- Under § 12 (2026-11-03): ~~the `Req` model (`src/gzkit/models/catalog.py`), which has no
  `supersedes` link and no repair specialization~~ — amended 2026-11-05 (RP-12 O2 task 2: a base
  with catalog and repair specializations, the base carrying `supersedes`); the work-package store,
  whose record is still one outcome's (RP-12 lands the order record, `data/catalog/orders.json`,
  2026-11-05); the RP-5, RP-12, RP-13 and RP-14 specifications.
- Under § 13 (2026-12-07): the surfaces W35's revisions name, each owned by its package and
  tracked by its line on the contract's § List of discrepancies.
