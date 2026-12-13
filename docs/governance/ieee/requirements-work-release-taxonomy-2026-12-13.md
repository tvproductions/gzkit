<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# The requirements, work and release taxonomy, as it stands

**A dated review record, 2026-12-13. Not canon.** Canon for everything below is the requirements model, [`requirements-model.md`](requirements-model.md), above all [§ 12](requirements-model.md#12-construction-and-repair-four-levels) and [§ 13](requirements-model.md#13-the-taxonomy-the-one-home-w14). Under W14 (*"A, the requirements model is the one home"*), § 13 is the one home of these terms. This record restates them in plain words for review and changes none of them. Where this record and canon differ, canon governs, and the difference is a defect in this record.

**Why it exists.** The operator is putting the whole structure up for finalization. This record states, in one place:
- each record of the requirements, work and release structure;
- the prior structure it replaces;
- where canon is unclear or conflicts.

Every statement cites the canon line it rests on. Appendix A lists the whole corpus behind it, so a reader can go to any source whole.

**How it was made.** Twelve readers each read one part of the corpus in full, at commit `f37043917`, and wrote a manifest of what each file holds. A closure check over those manifests listed every file they cited but had not read. Four more readers then read those files. This record was written from canon by the session that ran that work. A reader's summary is never quoted here as evidence.

**Short names for the sources cited most often:**

| Short name | File |
|---|---|
| RM | `docs/governance/ieee/requirements-model.md` |
| C | `docs/governance/harbor-pilotage-candidate-2026-10-15.md`, the drydock contract |
| SMD | `docs/governance/safe-mode-doctrine.md` |
| TX | `docs/governance/drydock-taxonomy.md`, the taxonomy walk, W1 to W95, a dated record |
| FR | `docs/rnd/four-records.md` |
| RWO | `docs/rnd/repair-work-organization.md` |
| KIT | `docs/governance/harbor-ro12-contractor-kit.md`, RP-12's rulings |
| CH | `docs/governance/GovZero/charter.md` |
| LIFE | `docs/governance/GovZero/adr-lifecycle.md` |

Section signs (§) name sections of the file. Where a line range is given, it is at `f37043917`.

---

## 1. The frame

### 1.1 Four kinds of thing

What gzkit records about its own work falls into four kinds. They are separate on purpose, and the separation is the design.

| Kind | The question it answers | Its records |
|---|---|---|
| **Requirements** | What must be true? | the PRD, then the catalog: family → capability → outcome → REQ; and the FIX, the repair requirement |
| **Decisions** | Which choice was made, and why? | the ADR, one architecture decision |
| **Work** | What work is done, grouped how, under whose authority? | four work levels on two sides: the epic, story, order and action levels, for construction and for repair |
| **Release** | What ships, in which version? | the Release Package, and the ledger's release record |

Sources: RM § The records, the table and the paragraph below it. Architecture decisions are *"peers of the catalog, never its parents"*; the PRD is *"the parent of the families"*.

### 1.2 Three layers

- **Layer 1, the records**, say *what is*. They live under `data/catalog/` and in the ADR and PRD documents.
- **Layer 2, the ledger**, `.gzkit/ledger.jsonl`, says *what happened*: every state move, freeze, proof result, Gate 5 decision and release.
- **Layer 3, the views**, such as the backlog board, `gz status` and `gz wp runs`. They are composed from the first two and never edited.

Source: RM § The store, *Three layers*; `docs/governance/state-doctrine.md`.

### 1.3 Two rules that hold across every record

1. *"No record carries a lifecycle state, and no REQ carries its proof."* Both live only in the ledger (RM § The store; decisions 3 and 4).
2. A child names its parent in a field, never by the spelling of its code (RM § The store; TX W3).

### 1.4 What sets a requirement's relationship, and the release it rides

Work comes in four kinds of input. They differ in how they relate to a REQ, and in the release that carries them (RM § 12, the input table):

| Input | Relationship to a REQ | Release |
|---|---|---|
| New construction | states a new one | Release Package, minor |
| Repair (restore) | answers what must hold again | patch |
| Remodel | supersedes one: a new REQ transcends the prior, which stays whole with its evidence | Release Package, minor |
| Refactor | preserves them as invariants | patch |

A remodel revises forward. Operator: *"we don't change a req with a model as much as we supersede it"* (RM § 12).

### 1.5 Out of service and the line

- **Out of service** is one state, on or off: the MX marker is open. *Hangar* and *drydock* are synonyms for it (RM § 13.4, *Out of service*; § 13.5).
- **The check level**, A to D, sets what comes down. A and B are line work. C and D take the vessel out of service, and the alarm test decides (RM § 13.4).
- **One repair discipline in every condition** (RM § 13.1; W10). Drydock, safe mode and line GHI work all run as repair package, repair order, FIX and task. What differs between them is the epic, a return to service package only while the flag is open, and how a line repair order closes.

---

## 2. The records

Each card gives the record's definition, its purpose and its relationships, in plain words, then its identity and how it moves or closes. *Built today* says what the code holds at `f37043917`, with the file that shows it. A card states canon as it stands. Where canon is unclear or conflicts, the card points to § 6.

### 2.1 The requirements side: what must be true

#### PRD

- **Definition.** The product requirements document: its functional requirements (`FR-nnn`) and its non-functional quality attributes (§ 7) (RM § The records).
- **Purpose.** It says why the product exists: the stakeholder need, written by the operator (RM decision 11, *Needs and requirements*).
- **Relationships.**
  - It is the parent of the families. Every FR and every § 7 attribute has a disposition: mapped, split or retired (RM § The records; § PRD dispositions).
  - A catalog REQ names the FR or attribute it refines in `derives_from`. An FR with no deriving REQ is reported (RM decision 11, *Derive*).
- **Identity.** `PRD-…`; the live one is `docs/design/prd/PRD-GZKIT-1.0.0.md`. Its `FR-nnn` numbers sit outside the record-id rule (RM § 13.2, *Codes, not record ids*).

#### Family

- **Definition.** One responsibility area of the product, with a one-sentence scope in the family legend (RM § The records).
- **Purpose.** It says where an obligation belongs. Families are banded on the model of MIL-STD-881F:
  - **product elements**, the responsibilities gzkit delivers;
  - **common elements**, which serve every product family: requirements and work, gates and verification, attestation and closeout, ledger and state, quality attributes (RM decision 8.3).
- **Relationships.** Its parent is the PRD. Its children are capabilities.
- **Identity.** A fixed three letters, such as `SES` (RM § The records; decision 8.3, *amended 2026-10-30*, which maps the eleven letters to `AIR SES CTL MNT PKG DEC RQW GAT ATT LED QUA`).
- **A caution canon itself records.** *"The families were not derived from REQs"*: they were drawn top-down before any outcome or REQ existed, and *"the legend is a frame for REQs to be filed under, not a grouping found in them"* (RM § Family schemes, *amended 2026-11-11*).
- **Built today.** The model holds families as a one-letter code, `^[A-Z]$` (`src/gzkit/models/catalog.py`, `Family`). `data/catalog/families.json` holds the eleven old letters, seeded by `gz init`, with no verb to write them. See § 6.

#### Capability

- **Definition.** *"A named grouping of outcomes with a scope; never carries work"* (RM § The records, ruled 2026-10-29).
- **Purpose.** It says which outcomes belong together inside a family.
- **Relationships.** Its parent is a family; its children are outcomes. It is one of *"exactly three catalog levels"*: family, capability, outcome (RM § 13.1, *Beside the levels*; W83).
- **Identity.** Family plus a number, `SES1` (RM § 13.2, *Codes, not record ids*).
- **Built today.** Not modelled. `capabilities.json` is ruled but *"not yet in the store"* (RM § The store).

#### Outcome

- **Definition.** *"One reviewable deliverable"*. It holds a statement, an owner, `user_facing`, `governed_by`, `depends_on`, and `modules`, the code paths it owns (RM § The records).
- **Purpose.** It says what is delivered. Outcomes are *"what is delivered and planned with"*; REQs are what must be true (RM § 13.1, *Beside the levels*).
- **Relationships.**
  - Its parent is a capability. Its children are the REQs that are `member_of` it.
  - It may name governing ADRs (`governed_by`); not every outcome needs one (RM decision 9).
  - It depends on other outcomes, gates or external boundaries through `depends_on`. Readiness derives only from those edges (RM decision 5).
  - It may be listed in at most one feature package (RM § The records, *Feature package*).
  - A Release Package plans in outcomes (RM decision 7).
  - *"The contract is the outcome"*: every rail that reads a contract reads the outcome's `modules` (RM decision 6).
- **Identity.** Capability plus a dotted number, `SES1.4`. Positional codes stop at the outcome (RM decision 2, *Why positional codes stop at the outcome*).
- **States.** `queued → designing → specified → planned → in_progress → implemented → reviewed → verified → validated → released`, with the side states `blocked` and `deferred`, and the terminal `withdrawn` before `released` (RM decision 4).
  - `validated` is derived, not attested. It holds once every member REQ is SATISFIED and every work order that bound one has passed Gate 5 (RM § 12).
  - A user-facing outcome is `verified` only with its feature file green under behave (RM decision 10).
- **Built today.** The model and its validator exist (`src/gzkit/models/catalog.py`, `Outcome`). `data/catalog/outcomes.json` holds no outcomes, and no verb writes one: the `catalog admit` verb is *"ruled under RP-11 ruling 1 and not built"* (RM § The store).

#### REQ (the catalog requirement)

- **Definition.** *"One atomic obligation"*. It holds a statement, a kind (`BEHAVIOR`, `SUPPORT` or `STRUCTURAL-FENCE`), an `edits` counter and `supersedes`. As a catalog REQ it also holds `member_of`, `derives_from`, and `applies_to` for a cross-cutting requirement (RM § The records; decision 8.1).
- **Purpose.** It says what must be true. It is what a work order binds and what `@covers` proves (RM § 13.1, *Beside the levels*).
- **Relationships.**
  - It is `member_of` one outcome. Membership is a field, so moving a REQ keeps its id, its tags and its proof history (RM decision 2).
  - It `derives_from` a PRD FR or § 7 attribute (decision 11).
  - It is bound by at most one open work order at a time (RM § 13.1; W21, W28).
  - It is driven by tasks.
  - A remodel writes a new REQ that `supersedes` it. The prior REQ stays whole with its evidence (RM § 12).
- **Proof.** `SATISFIED`, `UNSATISFIED` or `UNKNOWN`, held only in the ledger. *"Missing evidence is `UNKNOWN`, never a pass"* (RM decision 4; § 13.4).
  - The editorial counter is `edits`. An edit never resets proof. A change that a test of the prior statement would fail against is a new REQ (RM decision 4, *amended 2026-11-04* and *2026-12-07*).
  - Each REQ carries a statement and one or more pass/fail criteria (RM decision 11, *Acceptance criteria*).
  - Before freeze, an independent reviewer checks it against BABOK's nine criteria (decision 11, *REQ quality*).
- **Identity.** `REQ-nnnn-<slug>`, area-free (RM § 13.2).
- **Built today.** The catalog specialization is modelled and validated, with no records and no writer. The ten records in `data/catalog/reqs.json` are all the repair specialization, all on `RP-0012` (`src/gzkit/models/catalog.py`, `CatalogReq` and `RepairReq`). No `req_proof_recorded` event has ever been written. See § 6.

#### FIX (the repair requirement)

- **Definition.** *"The repair requirement, with the REQ's shape and proof path"* (RM § The records, *added 2026-12-07*).
- **Purpose.** It says what must hold again after a failure (RM § The records, *Answers*).
- **Relationships.**
  - It answers exactly one GHI; one GHI may yield many FIXes (RM § 13.1; W9).
  - It lives in one repair order, and so one package, for its whole life. It is never reused, and it names its order and no package (W8, W13).
  - On redirect, the superseding order writes new FIXes that each `supersede` their counterpart. On terminate, the FIX is withdrawn with its order and the GHI stays open (W7, W8).
  - A later repair of the same thing is a new FIX carrying `repeats` (W8).
  - It may name a design REQ it aligns to (RM § 12).
- **Identity.** `FIX-nnnn-<slug>`, stored in `data/catalog/fixes.json` (RM § 13.2).
- **Built today.** Not built. The identifier class exists (`src/gzkit/core/domain/identifiers.py`, `FixRecordId`). `data/catalog/fixes.json` does not exist, and repair requirements are still written as `REQ-nnnn` with `specialization: "repair"`, which RM § 13.4 *Today* names as a blocking line.

#### Feature file and steps

- **Definition.** *"The executable behaviour of one user-facing outcome; each scenario tagged with the REQ it proves"*. It carries the outcome's code as a tag, `@SES1.4` (RM § The records; decision 10).
- **Purpose.** Proof of user-facing behaviour. Every BEHAVIOR REQ under a user-facing outcome needs a passing tagged scenario as well as its `@covers` unit test (RM decision 10).

### 2.2 The decision record

#### ADR (architecture decision record)

- **Definition.** *"One architecture decision: context, alternatives, consequences, decision status, supersession links"* (RM § The records).
- **Purpose.** It says which choice was made, and why.
- **Relationships.**
  - It is a peer of the catalog, never its parent (RM § The records; decision 9).
  - An outcome may name it in `governed_by`.
  - An ADR leads to work only through an outcome: the outcome enters the catalog with the ADR as its source and `governed_by`, and a work package then delivers it (RM decision 9).
  - An ADR carries no checklist, no work packages and no release (RM decision 9).
- **Identity.** `ADR-nnnn-<slug>`. An edition is `ADR-nnnn-nnn`, and approval makes an identified edition Current (RM § 13.2; W71, W82).
- **States.** `proposed`, `Current`, `Retired`, counted by edition (RM § 13.4; W75, W82).
- **Built today.** The prior ADR is fully built (§ 4). The new form exists only as identifier classes used by tests (`src/gzkit/core/domain/identifiers.py`, `AdrRecordId`, `AdrEdition`).

### 2.3 The work side: four levels on two sides

The canon form of the model is § 12's level table. Operator: *"the table needs to kept and associated as canon - it captures the design very well"* (RM § 12).

| Work level | Construction | Repair | Succeeds | Decides | Who | Closes by |
|---|---|---|---|---|---|---|
| Epic | Feature package `FP-` | Return to service package `RTS-` | nothing (new) | why, and the measure of success: value delivered, or seaworthiness | Operator | a named act, never Gate 5: the value attestation, or the operator's return-to-service words |
| Story | Work package `WP-` | Repair package `RP-` | the mADR | the cohesive grouping of orders; scope and footprint; initiation | Operator | the operator's separate act, with no Gate 5 decision |
| Order | Work order `WO-` | Repair order `RO-` | the OBPI | the REQ-to-task binding and order; the freeze; inspection and buy-back; Gate 5 | Coordinator, inspector, operator | Gate 5. A line repair order closes on the independent reviewer's confirmation instead |
| Action | Task `TASK-` | Task `TASK-` | the TASK | one recorded action, its measure, its (V) mark | Craftsman | one commit with its `Task:` trailer; nothing sits below the task |

Sources: RM § 12, the level table; § 13.1, the levels and their records (W32, W36, W37, W79, W85).

Three rules from § 12:
- A feature package may be fulfilled by many combinations of work packages, and a work package draws REQs from any feature packages. *"Neither binds a release"*.
- A work package may ship part of its work; its remainder is rebundled.
- *"Gate 5 sits at the order"*. Operator: *"answer was A"*.

#### Feature package (the construction epic)

- **Definition.** *"A list of outcomes and the story of why they belong together"* (RM § 13.1, *The packages*), and the value they bring together (RM § The records).
- **Purpose.** It holds the why and the measure of value for a set of outcomes. It tells *"why a set of outcomes belongs together, as an mADR did"* (C § How work moves).
- **Relationships.**
  - Each outcome sits in at most one feature package, for now (RM § The records). Operator: *"yes, at most one for now"*.
  - It has no version, release or order (RM § The records).
  - An emergent prerequisite is admitted as its own outcome, usually in no feature package, and joined by a `depends_on` edge, *"so the feature package's story and list stay as written"* (C § How work moves).
  - The pool is draft-stage feature packages. Operator: *"the pool is draft-stage FPs"*. Each pool entry is an `FP-` record in `draft`, and it leaves draft when every listed outcome is admitted. An entry that records a real architecture decision also becomes a `proposed` ADR, each citing the other (RM § 13.1; W71, W73, W74, W75).
- **Identity.** `FP-nnnn-<slug>`, its store *"not yet named (RP-4)"* (RM § 13.2).
- **Closes by.** The value attestation, *"its own named act"*, never Gate 5 (RM § 13.1; C § How work moves; W36). See § 6 on the earlier ruling that put this attestation inside the release or work package attestation.
- **Built today.** Not built: an identifier class only (`FpRecordId`). The 221 pool entries convert after return to service under #1435 (RM § 13.1; W76).

#### Return to service package (the repair epic)

- **Definition.** *"One per opening of the out-of-service flag, naming its specification … and the repair and work packages it carries"*. The specification is the contract document for an incident, or the check level for a scheduled check (RM § 13.1, *The packages*).
- **Purpose.** It says why the vessel is out of service, and whether it is seaworthy (RM § The records).
- **Relationships.**
  - `gz mx enter` requires it (#1303).
  - It carries repair packages, and work packages too (RM § 13.1; TX: *"the return to service package carries both kinds"*).
  - This drydock is `RTS-0001-harbor-pilotage`, its contract the specification.
- **Identity.** `RTS-nnnn-<slug>`, in `data/catalog/return_to_service.json` (RM § 13.2).
- **Closes by.** The operator's return-to-service words, which ratify the handback; the flag closes on it (W32, W48).
- **Built today.** Built, except its close. One record, carrying sixteen repair packages. Its close is still the session's close: `src/gzkit/mx/rts.py` says *"until W48's ratification event takes that role"*.

#### Work package (the construction story)

- **Definition.** *"The construction story"* (RM § 13.1; W46): a cohesive grouping of work orders that draws REQs from any outcomes and is bound to no feature package or release (RM § The records).
- **Purpose.** *"How work is grouped for cohesion"* (RM § The records). It is the mADR's successor.
- **Relationships.**
  - It declares the `outcomes` it draws REQs from at initiation. An order binding a REQ outside them is refused, and widening them is a revision (RM § 13.1; W20, W27).
  - Its REQ baseline sits on its orders (RM decision 6, *amended 2026-12-07*; W21).
  - Its charge is its tasking order, recorded as the operator's words on its `initiated` event (W26).
  - It may ship part of its work, and its remainder is rebundled (RM § 12).
  - It holds the work orders of the construction side, as a repair package holds repair orders (RM § 12, the level table). The code does not yet allow it; see § 6.
- **Identity.** `WP-nnnn-<slug>`, in `data/catalog/work_packages.json` as kind `work` (RM § 13.2).
- **States.** `initiated → frozen → commenced → accepted → closed`, the five RP-5 built. *"Whether a work package whose work sits on its orders keeps a freeze of its own is put at RP-5's order opening"* (RM § 13.4; W80, W84).
- **Closes by.** The operator's separate act, with no Gate 5 decision (W36, W85).
- **Built today.** Partly built. The lifecycle verbs exist (`gz wp new`, `initiate`, `freeze`, `commence`, `accept`, `close`). It has no footprint, and it can hold no orders: `src/gzkit/governance/trust_audits/catalog.py`, `order_breaches`, refuses any order that sits in a work package *"until RP-14"*. The store holds no work packages, and the package kind is still `delivery | repair` in code (RM § 13.4 *Today*).

#### Repair package (the repair story)

- **Definition.** *"The repair story"*. The GHIs it carries are its problem reports (RM § 13.1; W39).
- **Purpose.** *"How repair is grouped"* (RM § The records).
- **Relationships.**
  - It holds repair orders, and through them the FIXes that answer its GHIs.
  - A GHI closes when every FIX answering it holds. The close comment cites each FIX and how its order closed (W11).
- **Identity.** `RP-nnnn-<slug>`, kind `repair`. The drydock's packages keep their numbers, `RP-0000` to `RP-0015` (RM § 13.2, § 13.3).
- **States.** `initiated → closed` (RM § 13.4; RP-12 ruling 44).
- **Closes by.** The operator's separate act, on a read of its orders' final inspections and Gate 5s (W36, W85).
- **Built today.** Built: sixteen records. On the ledger, only `RP-0012` is initiated, and `RP-0009` closed under its old id.

#### Work order (the construction order)

- **Definition.** *"Which REQs marry which tasks, in what order; its own freeze, inspection and buy-back; Gate 5"* (RM § The records).
- **Purpose.** It delivers REQs. It is the OBPI's successor. Operator: *"I'm saying that the WO IS the OBPI, which is a correction"* (rulings store; RWO).
- **Relationships.**
  - It binds catalog REQs. Its record lists the REQs it binds, editable while `opened` and fixed at its freeze; the `frozen` event books each at its `edits` count (RM § 13.1; W21, W28).
  - It sits in a work package (RM § 13.1, *Order* row) and checks the state of its Release Package (rulings store, RP-4 spec).
  - Its tasks each drive one of its REQs (W22).
- **Identity.** `WO-nnnn-<slug>`, in `data/catalog/orders.json` (RM § 13.2).
- **States.** `opened → frozen → commenced → accepted → closed` (RM § 13.4).
- **Closes by.** Gate 5: the operator's attestation, with `proceed`, `redirect`, `pause` or `terminate` (RM § 13.1, § 13.4; W36). Each outcome applies at the order: redirect makes a superseding order in the same package, and terminate returns the REQ to the package unbound (RM decision 11, *Gate outcomes*; KIT ruling 30).
- **Built today.** Not built. The id is minted, but the store refuses the record (`order_breaches`, above). No work order has existed.

#### Repair order (the repair order)

- **Definition.** *"The work order's repair mirror, binding FIXes"* (RM § The records).
- **Purpose.** It delivers FIXes.
- **Relationships.**
  - It binds FIXes, and it freezes once its FIXes are known, *"so a repair package stays open through exploration"* (RM § 12, § 13.4).
  - It sits in a repair package.
- **Identity.** `RO-nnnn-<slug>` (RM § 13.2).
- **States.** As the work order.
- **Closes by.** Gate 5 out of service. On the line, the independent reviewer's confirmation (W79).
- **Built today.** Built. Two records: `RO-0001`, closed as terminate, and `RO-0002`, commenced.

#### Task

- **Definition.** *"One recorded action sized to an agent's context: one commit, one trailer, the REQ ids it drives, its measure and its (V) mark"* (RM § The records).
- **Purpose.** The increment.
- **Relationships.**
  - Its parent is the one REQ or FIX it drives. Its start event records the order it ran under, and a validator holds the REQ or FIX to that order's list (RM § 13.1; W22).
  - Larger work splits into more tasks. *"Nothing sits below the task"* (W37).
  - A commit names it as `Task: TASK-<n>` (RM § 13.2).
- **Identity.** `TASK-nnnnnn-<slug>`, six digits, held in the ledger (RM § 13.2).
- **Built today.** The prior semver TASK is built and used. The new task exists as an identifier class only. An order's unit of work today is a dispatch, `D-<16 hex>`, whose subject is `REQ@revision` (`src/gzkit/mx/work_package_run.py`).

### 2.4 The release side: what ships

#### Release Package

- **Definition.** *"The cart for one release, carrying the version in its id"* (RM § 13.1; W78): which outcomes a version is planned to carry, mutable while a target (RM § The records).
- **Purpose.** It says what is planned to ship. The four-records ruling: *"the release package is the shoppomg cart, the requirements catalog is the items and sone items come in packs/kits of the feature bundle items"* (C § Rulings of 2026-10-30, the operator's words as written).
- **Relationships.**
  - Its members are outcomes and the repair packages a version carries. It plans in outcomes and ships in packages (RM decision 7).
  - It may carry completed work orders from a work package that is not complete, and the release record names them (RM § 12; decision 7).
  - The lowest-version open Release Package is worked first. Within it, a member is ready only when its `depends_on` edges are met, and the order among ready members is the operator's pull order recorded on the package (RM decision 5).
  - No version appears in any outcome, work package or REQ id. A slip changes membership and nothing else (RM decision 7).
  - § 12's input table sets what rides a minor and what rides a patch (§ 1.4 above).
- **Identity.** `GZ-<maj>.<min>.<patch>-<slug>`, the version its key; `GZ-<version>` resolves. Git's `vX.Y.Z` tag stays the tooling convention beside it (RM § 13.2).
- **The shipped claim.** The ledger's release record names the closed work packages and issues that delivered the outcomes; `released_in` derives from it and never changes (RM decision 7).
- **Built today.** Not built: an identifier class, and a template whose id is still `RELEASE-{{version}}` (`src/gzkit/templates/release_package.md`). The prior patch and minor ladder is built and in use.

### 2.5 Beside the levels

- **GitHub issue (GHI) and squawk.** A squawk is *"one reported discrepancy, the on-demand kind of maintenance against the scheduled checks; its write-up is the GHI, which carries the problem report"*. The alarm test decides whether it is answered on the line or out of service (RM § 13.1; W39, W40). A GHI is never a work order (RM § 13.5, *work order*). Its problem report moves *recorded, classified, resolved, closed* (RM § 13.4).
- **Chore.** *"Scheduled, repeating maintenance, its own kind beside drydock, safe mode and line GHI work"*. Its repair rung writes under the chore's own records, outside the package, order, FIX and task discipline (RM § 13.5, *repair*).
- **Ledger.** Every status transition, proof result, freeze, attestation and release record (RM § The records).
- **Backlog board.** A view composed from the catalog and the ledger, never edited (RM § The records).
- **The drydock's records.** These are the tag-out line item (`TAG-`), the maintenance record entry, one per task (`ENT-`), the discrepancy (`DSC-`) and the dispatch (`D-`). Their closed sets are in RM § 13.4; their identifiers are in § 13.2. None has a ledger row yet except the dispatch. See § 6 on `DSC-`.
- **Gate 5.** It is defined once, in the charter (RM § 13.1; W36). Its decisions are `proceed`, `redirect`, `pause` and `terminate` (RM § 13.4).

---

## 3. How the records relate

### 3.1 The relationships, one line each

| From | Relation | To | Source |
|---|---|---|---|
| Family | is the child of | PRD | RM § The records, the paragraph below the table |
| Capability | is the child of | family | RM § 13.1, *Beside the levels*; W83 |
| Outcome | is the child of | capability | same |
| REQ | is `member_of` | one outcome | RM decision 2 |
| REQ | `derives_from` | a PRD FR or § 7 attribute | RM decision 11 |
| REQ, FIX | `supersedes` | a prior REQ or FIX, which stays whole | RM § 12; W8 |
| FIX | answers | exactly one GHI | RM § 13.1; W9 |
| FIX | `repeats` | an earlier FIX of the same thing | W8 |
| Outcome | `depends_on` | outcomes, gates, external boundaries | RM decision 5 |
| Outcome | `governed_by` | zero or more ADRs | RM decision 9 |
| ADR | originates work only through | an outcome | RM decision 9 |
| Feature package | lists | catalog outcomes, each in at most one feature package | RM § The records |
| Return to service package | carries | the repair and work packages of one opening of the flag | RM § 13.1 |
| Work package | declares | the outcomes it draws REQs from | RM § 13.1; W20 |
| Work package | holds | work orders | RM § 12 |
| Repair package | holds | repair orders, and carries the GHIs its FIXes answer | RM § 13.1; W39 |
| Work order | binds | catalog REQs, listed on its record and fixed at its freeze | RM § 13.1; W21 |
| Repair order | binds | FIXes, which live in it | RM § 13.1; W8, W13 |
| Task | drives | one REQ or FIX, under the order its start event names | RM § 13.1; W22 |
| Release Package | plans | outcomes, and carries repair packages and completed work orders | RM decision 7; § 12 |
| Ledger release record | names | the closed work packages, orders and issues that delivered | RM decision 7; § 12 |

### 3.2 What the structure deliberately does not join

- **No version in any id** except the Release Package's. A slip changes membership and nothing else (RM decision 7).
- **No feature package binds a release**, and no work package binds a feature package (RM § 12).
- **No ADR parents work.** It is a peer of the catalog (RM decision 9).
- **No positional code below the outcome**, because REQs move before a freeze (RM decision 2).
- **No sub-ids.** A number a page coins for part of its own work is not an identifier (RM § 13.3; W90). Operator: *"i don't want sub ids because they are ad hoc and vibed"*.

### 3.3 Where state and proof live

| Fact | Where it lives | Source |
|---|---|---|
| A record's structure (parent, members, declared outcomes, bound REQs) | Layer 1, the record, edited only through `gz` verbs that book a ledger event | RM decision 3 |
| A record's lifecycle state | Layer 2, the ledger | RM § The store |
| A REQ's or FIX's proof | Layer 2, the ledger, bound to its `edits` count and commit | RM decision 4 |
| An outcome's `validated` | derived from its REQs' proof and their orders' Gate 5 | RM § 12 |
| `released_in` | derived from the ledger release record | RM decision 7 |
| The board, status, run position | Layer 3, composed, never edited | RM § The store |

---

## 4. The prior structure, and what replaced it

### 4.1 How the prior structure worked

Before the drydock (the contract is dated 2026-10-15), work ran under ADRs, OBPIs, REQs and TASKs.

- **The ADR** carried a whole feature. Its lifecycle was `Pool → Draft → Proposed → Accepted → Completed → Validated`, with `Superseded` and `Abandoned` (LIFE § ADR Lifecycle States).
  - It came in two kinds. **Foundation** ADRs, `0.0.x`, were infrastructure and governance, and created no release tag. **Feature** ADRs, `0.y.z`, were user-facing, and *"the release tag SHALL be the highest validated non-foundation ADR"* (LIFE § ADR Series and Release Tagging).
  - Foundation is now closed to new authoring in every project (`AGENTS.md` § Gate Covenant; `data/foundation_grandfather.json`).
- **The pool ADR**, `ADR-pool.<slug>`, was *"a backlog of planned work, not active governance artifacts"*. A pool entry carried intent only and no OBPI briefs, and was promoted into a numbered ADR by `gz adr promote` (LIFE § Pool Artifacts).
- **The Feature Checklist and the OBPI.** Each ADR's Feature Checklist matched its OBPI briefs one to one: *"NO DRIFT PERMITTED"* (LIFE § OBPI Completeness Requirement).
  - The OBPI, one brief per checklist item, was *"the operational unit of completion"* (`docs/design/adr/meta/README.md` § Rules Locked by Restructure).
  - Checklists were sized by the Rule of Three and the Matrix of Four (`docs/governance/GovZero/obpi-decomposition-matrix.md`, rekeyed 2026-10-28 to size outcomes and tasks).
- **The REQ** was read from an OBPI brief's acceptance criteria as `REQ-<semver>-NN-MM`, carrying one of three kinds with one proof channel each (ADR-0.0.59). An OBPI could not complete with an uncovered BEHAVIOR REQ (ADR-0.0.25).
- **The TASK**, `TASK-<semver>-NN-NN-NN` or `TASK-<slug>`, was the action under an OBPI, on the ADR → OBPI → REQ → TASK spine (ADR-0.0.64).
- **The five gates** (CH § Gate Definitions):
  - Gate 1, the ADR (intent);
  - Gate 2, tests;
  - Gate 3, docs;
  - Gate 4, BDD;
  - Gate 5, human attestation.
- **The two lanes** (CH § Lane Doctrine). **Lite** ran Gates 1, 2 and 5. **Heavy** ran all five, for changes to a command, API, schema or runtime contract. Gate 5 has been universal since ADR-0.0.36: every OBPI completion in every lane.
- **The pipeline.** One OBPI ran through five stages (`.gzkit/skills/gz-obpi-pipeline/SKILL.md` § Pipeline Stages):
  1. load context, with the lock claimed;
  2. implement, with an implementer, a spec reviewer and a quality reviewer;
  3. verify;
  4. present evidence and wait for the human attestation, the human gate in every lane;
  5. sync and account, with the lock surrendered.

  Its design notes credit *"sequencing and governance memory"*, and say *"Hooks do the hard enforcement"* (`.gzkit/skills/gz-obpi-pipeline/references/design-notes.md`).
- **Closeout and release.**
  - An ADR closed through a closeout ceremony, attested *Completed*, *Completed — Partial* or *Dropped* (CH § Closeout Attestation Terms).
  - Patch releases were driven by GHIs (ADR-0.0.15).
- **How work was queued.** Feature ADRs were worked in ascending semver order. *"A feature ADR's number is its identity, its release version and its queue position, so new urgent work always lands last"* (`docs/rnd/design-amendment.md`, § Sequencing, ruled after sign-off). Ascending order was retired explicitly on 2026-10-29 (RM decision 5).

**The size of it, at `f37043917`:**
- `docs/design/adr/foundation/` holds 51 ADR packages and 315 OBPI briefs.
- `docs/design/adr/pre-release/` holds 37 ADR packages and 244 OBPI briefs.
- `docs/design/adr/pool/` holds 213 pool entries. Canon counts 221, a figure that includes the pool folder's other files.
- The ledger holds 306 `adr_created`, 969 `obpi_created`, 685 `task_started` and 103 `attested` events (counted over the committed ledger).

### 4.2 What worked, and what broke, in the operator's words

From the four-records R&D, read 2026-10-30 (FR § source · why the mADRs were valuable, and how they broke):

- What worked: *"the strength of my old misused adrs is that they bounded the intentions and expected value of grouped/packaged requirements. by sitting together, the misused adrs would tell the story of why these features, together, advanced gzit (or an adopter's features) in a meaningful way."*
- What broke: *"I was pre-registering releases in ADRs because I was naive about how linear I imagined the work would be. However, emergence and surprise taught me that I'd suddenly need other things (ADR bundles) to be in place PRIOR (as prerequisites) an ability to achieve that value."*
- And: *"the ADR + OBPI system was failing. The OBPI, was NOT failing, at all actually, but placing them in ADRS, and pegging a release to that ADR was."*

**What the apparatus around it measured.** In early October 2026, three dated records measured the prior structure's controls.
- **The gate-by-gate value read.** Three things had a recorded history of catching defects behind green tests: the plain checks, the cross-vendor adversary and the operator's directed audits. The rest *"either never returns a non-pass, returns one only about its own paperwork, or keeps no record of what it caught"*. The operator, asking for the read: *"it is abysmal. direly so."* (`docs/governance/gate-value-read-2026-10-03-evidence/README.md`).
- **The single-session trial on OBPI-0.35.0-10.** It used 82.4% fewer calls than a pipeline run. It passed every listed check, yet failed independent review on five of its ten REQs (`docs/governance/obpi-run-cost-2026-10-03-evidence/trial-evaluation.md`).
- **The switch-off.** Every control without a recorded catch was switched off on 2026-10-04 and turned back on in full the same day (`docs/governance/control-switchboard-2026-10-04.md`).

Those records came eleven days before the drydock contract.

### 4.3 The ADR's five jobs, and where each went

The contract's ruling *The four mapped to what gzkit had* (C § Rulings of 2026-10-30; operator: *"yes"*): *"The ADR did five jobs, and only the decision stays with it"*.

| The ADR's job | Where it goes now |
|---|---|
| the decision | the ADR, now one decision only |
| its intent and consequences read as a whole, and the pool ADR | the feature package |
| each Feature Checklist item, and its briefs' `REQ-<semver>-NN-MM` | a catalog outcome and its REQs |
| its semver | the Release Package's version |
| its closeout | the Release Package's close |

The same ruling: *"The OBPI did one job, which survives intact as the work package"*, and *"a GHI with a patch release is a repair work package in a cart"*. On 2026-11-03 the four levels re-placed this. The OBPI's successor is the **work order**, the mADR's is the **work package**, and the feature package became the **epic** (RM § 12; C § Rulings of 2026-11-03). See § 6 on records that still carry the 2026-10-30 mapping.

### 4.4 Succession table

| Prior | Successor | Source |
|---|---|---|
| feature ADR's decision | ADR, `ADR-nnnn-<slug>`, one decision, by edition | RM decision 9; § 13.2 |
| mADR (the misused ADR as a bundle of intent) | work package as the story; feature package as the epic | RM § 12 |
| pool ADR, `ADR-pool.<slug>` | draft feature package `FP-nnnn-<slug>`, with the pool id as its alias; a real decision in it also becomes a `proposed` ADR | RM § 13.1, § 13.3; W71, W73, W75 |
| Feature Checklist item | catalog outcome | C § Rulings of 2026-10-30 |
| OBPI | work order | RM § 12 |
| `REQ-<semver>-NN-MM` | catalog REQ `REQ-nnnn-<slug>`; the legacy id frozen and aliased | RM § 13.3 |
| `TASK-<semver>-…`, `TASK-<slug>` | task `TASK-nnnnnn-<slug>`; the legacy id frozen | RM § 13.3 |
| ADR semver and closeout | Release Package, `GZ-<version>-<slug>`, and its release record | RM decision 7; W78 |
| GHI with a patch | repair package, repair order, FIX and task | RM § 13.1; W10 |
| lane on the ADR | lane on the outcome, by `user_facing` | RM decision 10 |
| ascending ADR order | the lowest open Release Package, then `depends_on` readiness, then the operator's pull order | RM decision 5 |
| ADR closeout attestation | Gate 5 at each order; the package closed by the operator's act; the feature package's value attestation | RM § 12, § 13.1 |

**What happens to the old records.** Legacy ADR, OBPI, REQ and TASK ids are *"frozen for past work, resolving through `artifact_renamed`; old attestation evidence is never rewritten"* (RM § 13.3). Completed legacy ADRs stand as legacy evidence, with no closeout. Unstarted feature ADRs stay decision records (C § Rulings of 2026-10-29). The forward migration from OBPI to work order is RP-14's (C § Repair packages, RP-14's row).

*"The whole is a loosening and renaming of the ADR/OBPI system, not a greenfield"* (C § How work moves).

---

## 5. Words

### 5.1 How a word is settled

- Each overloaded word was ruled on its own. Where its senses differ enough to mislead, no sense owns the bare word, and each is written qualified. Where the senses share a reading, the word stands unchanged (RM § 13.5; W52).
- A term canonical to Python is not renamed by gzkit (W56).
- These rules bind a word used as a term of art, not its ordinary English use.

### 5.2 The words that carry the structure

| Word | As a term of art | Source |
|---|---|---|
| *work level* | epic, story, order, action. *Level* is never bare: there are also the *check level* (A to D) and the *catalog level* (family, capability, outcome) | RM § 13.5; W53, W83 |
| *side* | construction or repair, the two columns of the level table | RM § 12 |
| *package* | never bare: feature package, work package, repair package, return to service package, Release Package; and *Python package* | RM § 13.5; W46, W56 |
| *order* | bare, the order level: a work order or a repair order. *Standing order* and *tasking order* are written in full; the tasking order is a work package's charge | RM § 13.5; W26, W84 |
| *work order* | the order level only, never a GHI | RM § 13.5; W39 |
| *repair* | the kind of work that restores declared intent, qualified by what is repaired: *chore repair*, *line repair*, *drydock repair*. The repair requirement is the FIX | RM § 13.5; W57 |
| *fix* | the FIX record, and the ordinary `fix(…):` commit type. *Fix cycle* reads *rework* | RM § 13.5; W19, W81 |
| *revision* | the change ladder's rung only. A REQ's or FIX's editorial counter is `edits`; an ADR is counted by edition | RM § 13.5; W27, W28, W82 |
| *amendment* | not a record kind: a change to an obligation is a new REQ that `supersedes` the prior | RM § 13.5; W42 |
| *freeze* | always qualified, and lock-down only: *order freeze*, *package freeze*, *induction freeze* | RM § 13.5; W58 |
| *squawk* | one reported discrepancy; the GHI is its write-up | RM § 13.5; W40 |
| *act* | only a named act of a position: initiation, commencement, stop work, return to service. Nothing sits below the task | RM § 13.5; W37 |

The change ladder has four rungs: pen and ink, revision, attachment, supplement (RM § 13.4; W27, W43).

### 5.3 Retired words

Each of these is replaced as shown and is not used as a term of art in live text (RM § 13.5, *Retired terms*):

- *tranche* → repair or work order;
- *task card* → task;
- *engineering order* and *change proposal* → retired with the 2026-10-05 ladder;
- *change order* → revision;
- *punch list* → list of discrepancies;
- *the passage log* → a closed dated record, succeeded by the maintenance record.

### 5.4 A word whose meaning moved: *work order*

Older records use *work order* in senses canon no longer holds. A reader meeting it in a dated record should read it by date:

| Period | What *work order* named | Source |
|---|---|---|
| from at least 2026-09-06, until W39 retired it | a GitHub issue: *"a GHI is its own work order and receipt"* | rulings store, 2026-09-06; `docs/rnd/design-amendment.md` Q7 (2026-09-27) |
| to 2026-10-16 | the drydock's early units, `WO-1` to `WO-11` | RM § 13.3, *Retired* |
| 2026-10-16 | retired. Operator: *"retire it, work package everywhere"* | rulings store; `docs/rnd/renewing-vows/doctrine-merge.md` |
| from 2026-11-03 | the order level of construction, the OBPI's successor. Operator: *"I'm saying that the WO IS the OBPI, which is a correction"* | RM § 12; RWO |
| from 2026-11-22 (W39) | the GHI sense formally retired: a GHI carries a problem report | RM § 13.5 |

The contractor-kit record and the doctrine merge were written between 2026-10-16 and 2026-11-03, so they still say the term is retired. That is their date speaking, not a conflict in canon.

---

## 6. Where canon is unclear or conflicts

This section is the one the operator asked for: where the structure is unclear, where two canon texts disagree, and where the code holds something other than canon. Each item names both sides with their sources. None is resolved here.

### 6.1 Questions of design that canon leaves open or splits on

1. **What the five gates mean now.** The charter defines five gates around an ADR's closeout. Gate 1 is *"ADR (Intent)"* and *"Applies to: All work"*; Gate 5 is attestation *"to ADR completion"* (CH § Gate Definitions).
   - The new structure does not require an ADR for all work: *"not every outcome needs one"* (RM decision 9).
   - It moves Gate 5 to the order, closes every package with no Gate 5, and closes a line repair order without it (RM § 13.1; W36, W79).
   - It moves the heavy lane's BDD gate from the ADR to the outcome (RM decision 10).
   - Canon says Gate 5 *"is defined once, in the charter … the charter's text is RP-6's to correct"* (RM § 13.1). It does not say what Gates 1 to 4 become.
   - The operator's standing constraint of 2026-09-22 still stands: *"do not abandon the five gates without a discussion with me"* (`docs/governance/ieee/FINDINGS.md`, F-019; `docs/governance/ieee/README.md`).
   - `AGENTS.md` § Gate Covenant still states the gates and lanes per ADR and OBPI.
2. **Whether a work order must open inside a work package.**
   - The level table puts the work order under the work package, as the repair order sits under the repair package (RM § 12).
   - RP-12 ruling 44 and the code refuse any order that sits in a work package *"until RP-14"* (`src/gzkit/governance/trust_audits/catalog.py`, `order_breaches`). So no construction order can exist today.
   - Canon names RP-14 as the forward migration but does not state whether every work order opens inside an initiated work package with declared outcomes, or whether a work package only groups orders after the fact.
3. **Whether a work package keeps a freeze of its own.** The question is left to RP-5's order opening (RM § 13.4, *States*; W80, W84). Meanwhile the code gives a work package five states and a Gate 5 close (`src/gzkit/mx/work_package_ledger.py`), and § 13.1 closes it by the operator's act, with no Gate 5.
4. **How the feature package's value is attested.**
   - The records table keeps the 2026-10-30 ruling: *"its value delivered attested by a human at the release or work package attestation"* (RM § The records).
   - § 13.1 and the contract make it *"its own named act"*, never Gate 5 (W36; C § How work moves).
   - The records-table cell carries no amendment note for the change. § 13 governs, but the cell still reads as live.
5. **The discrepancy record (`DSC-`).**
   - The conceptual-model R&D ruled one discrepancy as one GHI. Operator: *"A: GHI is its record"*. Its disposition row 1(d) retires the `DSC-` record and makes the list of discrepancies a view over GHIs, *"proposed, not initiated"* (`docs/rnd/conceptual-model.md`, § decision · the GHI is the discrepancy's record; § Disposition map).
   - RM § 13.2 still lists `DSC-` as a kind, and § 13.4 keeps its closed sets. RM § 13.3, however, maps a list-of-discrepancies line to a GHI.
6. **What *return to service* names.** The contractor-kit page reads it three ways (KIT rulings 2, 224 and W85):
   - the close of a repair package;
   - `gz mx exit`;
   - the close of the return to service package.

   RM § 13.1 settles it as the operator's words at the return to service package's close, but the kit's live Mode Contract rows keep the older wording.
7. **The families' grounding.** Canon itself records that the families were drawn top-down before any REQ existed, and that whether they match the subdomains the REQs would show *"is unchecked"* (RM § Family schemes, *amended 2026-11-11*).
8. **Whether a REQ may sit in two feature packages.** Canon says *"at most one, for now"* (RM § The records). The *for now* leaves the rule provisional.

### 6.2 Places where canon contradicts itself, or a live text lags a later ruling

9. **RM decision 2** still says *"a work package always delivers an outcome"* (ruled 2026-10-29). Decision 6 as amended says a work package draws REQs from any outcomes. Decision 2's clause carries no amendment note.
10. **RM § 11, the *Done drift* row**, says a reopening *"opens a new work package and resets that REQ's proof"*. Decision 4 as amended says an edit never resets proof and a changed obligation is a new REQ that supersedes. The row carries no amendment note.
11. **RM § 11, *The operator's variety* row**, says *"the passage log carries the baseline"*. § 13.5 retires the passage log.
12. **RM § The store** gives counts *"measured 2026-11-22"*: reqs 0, work packages 1, orders 0. At `f37043917` the store holds 10 REQs, 16 packages, 2 orders and 1 return to service package. The § 13.2 and § 13.4 *Today* lists, read 2026-12-07, predate the re-identification of 2026-12-09 and the RTS store of 2026-12-10.
13. **RM § 13's header** cites the walk as W1 to W86. The walk ran to W95, and its banner says all of W1 to W95 are canon in § 13 (TX, the banner). W88's dispatch exception is in § 13.2 without its number.
14. **RM decision 9 and the paper migration test.** Decision 9 is amended to `proposed`, `Current`, `Retired`. The paper test still shows ADRs as *accepted* (a dated record of 2026-10-18).
15. **The contract's § How work moves and its RP-5 row** keep the 2026-10-18 form, one work package per outcome closed by Gate 5, in live text beside their amendments (C § How work moves; § Repair packages).
16. **The safe-mode doctrine's § The Release Package** defines a Markdown document per version under `docs/design/releases/`, carrying REQ states and a lane (SMD § The Release Package). This contradicts RM decision 7 and § 13.1, where the REQ carries proof, not state, and the Release Package plans outcomes. That folder does not exist.
17. **`AGENTS.md`**, the live agent contract, still says:
    - *"New ADRs are `feature` … or `pool` (`ADR-pool.<slug>`)"*;
    - *"ADR Feature Checklist items and OBPI briefs correspond 1:1"*;
    - *"Two verbs undo a completion"*.

    Canon makes the pool draft feature packages (W71) and retires the checklist's role. The code has five undo verbs (W95, owned by RP-14).
18. **Records that keep the 2026-10-30 mapping**, the OBPI as the work package, after 2026-11-03 moved the OBPI's successor to the work order:
    - the four-records review and Close (FR);
    - the hexagonal specification's domain-language ruling, its lines 906 to 914, repeated as ruled in its review (`docs/rnd/hexagonal-specification.md`).

    These are dated records, but the hexagonal one is cited as the domain language.
19. **The ADR's states across pages.** The classic-ADR change order says *"Current or Retired, with no lasting Proposed or Rejected state"* (`docs/governance/harbor-classic-adr-change-order.md`). W82 widened this to `proposed`, `Current`, `Retired`, and the change-order page carries no forward note.
20. **The prior doctrine disagrees with itself.**
    - GovZero's release documents reuse *lane* for patch, minor and major, and redefine the gates (`docs/governance/GovZero/releases/`).
    - Its validation-receipt and handoff documents cite ADR numbers in the senses an earlier project gave them (`docs/governance/GovZero/`).
    - `docs/examples/glossary.md` still says Gate 5 is heavy-lane only.

    RP-6 owns the retirement of contradicted canon (C § Repair packages, RP-6's row).

21. **The ADR's status vocabulary.** Live documents use at least four:
    - `Pool → Draft → Proposed → Accepted → Completed → Validated`, with `Superseded` and `Abandoned` (LIFE);
    - `Draft → Proposed → Accepted → Completed` (`docs/examples/guide-adr.md`);
    - `Pool → Draft → Active → Attested → Closed` (`docs/design/lodestar/architectural-identity.md`);
    - canon's `proposed`, `Current`, `Retired` (RM § 13.4).
22. **Where the REQ sits.** `docs/design/lodestar/architectural-identity.md` still puts the REQ beneath the OBPI, an ordering the live campaign's amendment of 2026-09-25 superseded (`docs/governance/build-to-1.0-campaign-2026-09-20.md`).
23. **When a GHI's problem report closes.** RM § 13.4 says it *"closes when every FIX answering it holds (W11)"*. The `ghi-close` skill's problem-report states say *"Only a review closes"*: a review on record confirms the resolution (`.gzkit/skills/ghi-close/references/problem-report-states.md`). The two may be meant together, but neither says so.

24. **The retired GHI sense of *work order* is still live text** in four governance pages: `docs/governance/defect-fix-routing.md` (*"requires an independent work order or disposition"*), `acceptance-obligations.md`, `chore-class-system.md` and `mpas-appropriation-analysis.md`. W39 retired that sense (RM § 13.5, *work order*).
25. **The general arrangement drawing of 2026-10-17** (`docs/governance/general-arrangement-2026-10-17.svg`) still shows task cards and a Release Package that advances REQ states, has no feature package and no order level, and carries no superseded mark. It is embedded in the contract's superseded section; the live drawing is the contract's Mermaid chart (C § The general arrangement).

26. **The user documentation teaches the prior structure as current.** Fifteen user-facing pages present ADR, OBPI, lanes, gates and closeout as live practice, with no word of the catalog or the work levels. Among them:
    - `docs/user/concepts/lifecycle.md`: *"Operational delivery still happens at OBPI scope"*;
    - `docs/user/concepts/obpis.md`: *"OBPI is the operational unit of completion"*;
    - `docs/user/concepts/closeout.md`, `gates.md`, `lanes.md`, `test-traceability.md` and `subagent-pipeline.md`;
    - `docs/user/quickstart.md` and `docs/user/why.md`;
    - `docs/user/skills/index.md` and `gz-obpi-pipeline.md`;
    - the storybook `docs/user/storybook/from-init-to-first-attested-release.md`;
    - the lodestar pages `docs/design/lodestar/foundational-adr-pattern.md` and `project-structure.md`.

  Only `docs/user/concepts/task-overview.md` carries a caveat. A newcomer reading the user guide learns the structure this record says is being replaced.

### 6.3 Places where the code holds something other than canon

Canon names most of these itself as blocking lines (RM § 13.2 and § 13.4, *Today*). They are listed so the council sees the distance between design and build.

27. **Families** are one letter in code, `^[A-Z]$`. Canon has three letters (`src/gzkit/models/catalog.py`, `Family`; RM decision 8.3).
28. **The repair requirement** is written as `REQ-nnnn` with `specialization: "repair"`, not as a FIX in `fixes.json` (RM § 13.4 *Today*).
29. **The package kind** is `delivery | repair`, not `work | repair` (RM § 13.4 *Today*).
30. **Two id-kind enums.** `IdKind` knows four kinds; `IdentifierKind` knows fifteen and no OBPI (RM § 13.2 *Today*; `src/gzkit/core/models.py`; `src/gzkit/core/domain/identifiers.py`).
31. **The Release Package template's id** is still `RELEASE-{{version}}`, which § 13.3 lists as retired (W78; `src/gzkit/templates/release_package.md`).
32. **The lite lane's gates in `.gzkit/manifest.json`** are `[1, 2]`, which leaves out Gate 5. `AGENTS.md` and the charter call Gate 5 universal.
33. **The kit's Mode Contract grammar** still spells `ORD-`, which a CRITICAL `gz check` step validates. W30 replaced `ORD-` with `WO-` and `RO-` (KIT ruling 275).
34. **No capability, FP, work order, new task, new ADR or Release Package record exists**, and no outcome or catalog REQ has been admitted (§ 7).

35. **The OBPI completion hook** requires human attestation only when the parent ADR is foundation or heavy-lane, and lets *exception* mode self-close (`.claude/hooks/obpi-completion-validator.py`, `requires_human`). Gate 5 has been universal since ADR-0.0.36. This is prior-era machinery, still live.

### 6.4 What a reader of the corpus cannot see

36. **The standards themselves.** The 24 ISO/IEC/IEEE standards behind the IEEE-area analysis are licensed copies held outside the repository. The documents cite clauses by number and paraphrase them (`docs/governance/ieee/references/README.md`; `docs/governance/ieee/README.md`).
37. **The model's grounding.** The requirements model cites no IEEE clause directly. It grounds itself in FDAU, Superpowers Backplane, the Bodies of Knowledge note and MIL-STD-881F, and says *"External content is grounding, never authority"* (RM, the opening).
38. **The FAA handbook** `docs/governance/ieee/references/FAA-AR-08-32.pdf`, the *Requirements Engineering Management Handbook*, was vendored on 2026-09-29. Only the two READMEs mention it; no finding or ruling rests on it.
39. **Gitignored sources.** Two groups of sources exist only on the operator's machine:
    - the FAA order PDFs and data files behind the repair-work-organization run (`docs/rnd/repair-work-organization/sources/`);
    - the two Navy PDFs behind most of the contractor-kit run's Navy citations, `TUM_REV_8_28Oct20.pdf` and `Volume_V_D5.pdf` (`docs/rnd/contractor-kit/sources/`).

    The committed extracts carry the passages the records cite.
40. **Files that canon cites and that do not exist**, among them:
    - the project glossary (`GLOSSARY.md`, `data/glossary.json`);
    - the positions record (`data/positions.json`);
    - `data/maintenance_crosswalk.json`;
    - `data/catalog/capabilities.json` and `data/catalog/fixes.json`;
    - `docs/design/releases/`.

    Appendix B lists every cited path that is absent at `f37043917`.

---

## 7. What is built today

Measured at `f37043917`. The verbs are as each manpage under `docs/user/manpages/` states them. The counts are of the committed stores and ledger.

| Record | Built | Verbs that create, move and close it | Records held |
|---|---|---|---|
| Family | as a one-letter legend | none; seeded by `gz init` | 11 |
| Capability | no | none | — |
| Outcome | model and validator only | none; *"that coupling arrives with the outcome verbs"* (`docs/user/manpages/wp-close.md`) | 0 |
| Catalog REQ | model and validator only | none; its intake is RP-11's | 0 |
| Repair requirement | as a repair-kind REQ, not a FIX | `gz wp req new`; bound by `gz wp order freeze` | 10 |
| FIX | identifier class only | none | 0 |
| ADR, new form | identifier classes only | none | 0 |
| Feature package | identifier class only | none | 0 |
| Return to service package | yes, except its close | `gz mx rts new`, `gz mx rts carry`, `gz mx enter --rts`, `gz mx rts bind`; closed today by `gz mx exit` | 1 |
| Work package | partly: lifecycle, no footprint, no orders | `gz wp new --kind work`, `initiate`, `freeze`, `commence`, `accept`, `close` | 0 |
| Repair package | yes | `gz wp new --kind repair`, `attach`, `initiate`, `change`, `evidence`, `resolve`, `close` | 16 |
| Work order | no: the store refuses an order in a work package | none that works | 0 |
| Repair order | yes | `gz wp order new`, `freeze`, `commence`, `accept`, `close` | 2 |
| Task, new form | identifier class only | none; an order's unit of work is a dispatch, `gz wp dispatch` | — |
| Release Package | identifier class and a template | none | 0 |
| Tag, entry, discrepancy | yes | `gz wp tag …`, `gz wp entry book`, `gz wp discrepancy …` | 0 ledger rows each |

The prior structure is fully built and was used heavily. The verbs are `gz plan create`, `gz adr promote`, `gz specify`, `gz obpi pipeline`, `gz obpi complete`, `gz task start` and `gz task complete`, `gz closeout`, `gz attest` and `gz patch release`. The ledger holds 21,692 events across 86 event types. The new structure's own catalog and tag-out events, `outcome_transitioned`, `req_proof_recorded`, `tag_*`, `entry_booked` and `discrepancy_*`, have never been written.

The drydock's construction side is mostly not built. Canon names each gap as an open line on the contract's list of discrepancies, owned by a repair package (RM § 13.2 and § 13.4, *Today*; C § List of discrepancies).

---

## Appendix A. The corpus

Every file listed here was read in full at `f37043917` by one of the readers. The one exception is a folder of external source extracts: there a reader read each file's opening and every passage the parent record cites, and its manifest says so.

The *Weight* column says how much a file bears on the structure:
- **core**: a file that defines, designs or rules on it;
- **supporting**: rationale, measurement or reference material;
- **peripheral**: a file that touches it in one passage.

Files that bear on nothing here were left out. Appendix C lists the files the corpus cites only in passing.

**A suggested reading order, for a reader new to it:**

1. **The canon.** The requirements model, whole, and this record's §§ 1 to 3 beside it.
2. **The prior structure.**
   - `docs/governance/GovZero/charter.md` (the gates and lanes);
   - `docs/governance/GovZero/adr-lifecycle.md`;
   - `docs/design/adr/meta/README.md`;
   - `.gzkit/skills/gz-obpi-pipeline/SKILL.md`;
   - one ADR in use, such as `docs/design/adr/pre-release/ADR-0.31.0-obpi-state-machine/` with its OBPIs.
3. **Why it changed.** In order:
   - `docs/governance/ieee/README.md`, `FINDINGS.md` and `design-candidates.md`;
   - `docs/rnd/four-records.md`;
   - the contract's § Rulings of 2026-10-29 and 2026-10-30;
   - `docs/rnd/repair-work-organization.md` (the four levels).
4. **How it was settled.** `docs/governance/drydock-taxonomy.md` § 9, W1 to W95, each with its options and the operator's words, and the requirements model's § 13 beside it.
5. **The drydock that is building it.** The contract, `docs/governance/harbor-pilotage-candidate-2026-10-15.md`: § Purpose, § The general arrangement, § The records, by band, § How work moves, § Repair packages and § Exit. Then the package pages `docs/governance/harbor-ro*.md`.
6. **The code.** `src/gzkit/core/domain/identifiers.py`, `src/gzkit/models/catalog.py`, the stores under `data/catalog/`, and `src/gzkit/governance/trust_audits/catalog.py`.

The agent's earlier review draft of the work structure is not in the corpus. It was never committed, and this record replaces it.

### A.1 The model, its contract and its record of rulings

| Path | Lines | Kind | Era | Weight |
|---|---|---|---|---|
| `docs/governance/ieee/requirements-model.md` | 937 | canon | new | core |
| `docs/governance/ieee/README.md` | 825 | R&D record | both | core |
| `docs/governance/ieee/FINDINGS.md` | 934 | R&D record | prior | core |
| `docs/governance/ieee/OPEN-QUESTIONS.md` | 755 | R&D record | both | core |
| `docs/governance/ieee/design-candidates.md` | 651 | rationale | both | core |
| `docs/governance/ieee/design-pivot-session-2026-09-25.md` | 361 | dated record | both | core |
| `docs/governance/ieee/01-engineering-method-2026-09-22.md` | 525 | dated record | prior | core |
| `docs/governance/ieee/02-requirements-vs-release-2026-09-22.md` | 550 | dated record | prior | core |
| `docs/governance/ieee/gzkit-engineering-assessment-adversarial-review.md` | 341 | R&D record | prior | core |
| `docs/governance/ieee/DISAGREEMENTS.md` | 247 | R&D record | prior | supporting |
| `docs/governance/ieee/consequence-bands.md` | 217 | R&D record | prior | supporting |
| `docs/governance/ieee/03-gate4-gate2-duplication-2026-09-23.md` | 258 | dated record | prior | supporting |
| `docs/governance/ieee/02-requirements-vs-release-evidence/measure.py` | 318 | code | prior | supporting |
| `docs/governance/ieee/03-gate4-gate2-duplication-evidence/measure.py` | 362 | code | prior | supporting |
| `docs/governance/ieee/raw/dex-horthy-successive-change-2026-09-23.md` | 48 | source extract | reference | supporting |
| `docs/governance/ieee/raw/README.md` | 51 | view | prior | peripheral |
| `docs/governance/ieee/act1-cold-read-2026-09-23.md` | 222 | dated record | prior | peripheral |
| `docs/governance/ieee/references/README.md` | 15 | data | reference | supporting |
| `docs/governance/ieee/references/FAA-AR-08-32.pdf` | 146 pp | source extract | reference | supporting |
| `docs/governance/harbor-pilotage-candidate-2026-10-15.md` | 2728 | canon | both | core |
| `docs/governance/safe-mode-doctrine.md` | 104 | canon | both | core |
| `docs/governance/harbor-ro12-contractor-kit.md` | 1082 | canon | both | core |
| `docs/governance/drydock-taxonomy.md` | 1716 | dated record | both | core |
| `docs/governance/drydock-w35-amendment.md` | 288 | dated record | new | core |
| `docs/governance/harbor-ro2-identity-seam.md` | 310 | canon | both | core |
| `docs/governance/harbor-ro3-requirements-store.md` | 187 | canon | new | core |
| `docs/governance/harbor-ro4-release.md` | 86 | canon | both | core |
| `docs/governance/harbor-ro5-work-packages.md` | 129 | canon | both | core |
| `docs/governance/harbor-ro6-canon-retirement.md` | 95 | canon | both | core |
| `docs/governance/harbor-ro8-in-flight-work.md` | 68 | canon | both | core |
| `docs/governance/harbor-ro11-intake.md` | 67 | canon | new | core |
| `docs/governance/harbor-ro14-obpi-forward-migration.md` | 200 | canon | both | core |
| `docs/governance/harbor-classic-adr-change-order.md` | 170 | dated record | both | core |
| `docs/governance/harbor-contractor-brief.md` | 64 | canon | new | supporting |
| `docs/governance/harbor-ro10-safe-mode-classification.md` | 84 | canon | new | supporting |
| `docs/governance/harbor-ro13-mode-contract.md` | 85 | canon | new | supporting |
| `docs/governance/harbor-ro1-cut-measurement.md` | 58 | canon | new | peripheral |
| `docs/governance/harbor-ro7-context-cut.md` | 104 | canon | new | peripheral |
| `docs/governance/harbor-ro7-placement.md` | 204 | dated record | new | peripheral |
| `docs/governance/harbor-ro9-astral-toolchain.md` | 382 | canon | new | peripheral |
| `docs/governance/harbor-ro15-project-structure.md` | 152 | canon | new | peripheral |
| `docs/governance/harbor-1273-mx-signal-review.md` | 118 | dated record | new | peripheral |

### A.2 The R&D that designed it, with its sources

| Path | Lines | Kind | Era | Weight |
|---|---|---|---|---|
| `docs/rnd/four-records.md` | 353 | R&D record | both | core |
| `docs/rnd/four-records/review.md` | 85 | R&D record | both | supporting |
| `docs/rnd/four-records/sources/fdau-backlog-model.md` | 167 | source extract | reference | supporting |
| `docs/rnd/four-records/sources/backplane-governance.md` | 79 | source extract | reference | supporting |
| `docs/rnd/four-records/sources/shape-up.md` | 115 | source extract | reference | supporting |
| `docs/rnd/four-records/sources/wbs.md` | 81 | source extract | reference | supporting |
| `docs/rnd/four-records/sources/ifm-mmf.md` | 70 | source extract | reference | supporting |
| `docs/rnd/four-records/sources/release-planning.md` | 94 | source extract | reference | supporting |
| `docs/rnd/four-records/sources/bom-kits.md` | 83 | source extract | reference | supporting |
| `docs/rnd/four-records/sources/feature-models.md` | 55 | source extract | reference | supporting |
| `docs/rnd/four-records/sources/iso-29148-grouping.md` | 66 | source extract | reference | supporting |
| `docs/rnd/four-records/sources/other-candidates.md` | 37 | source extract | reference | peripheral |
| `docs/rnd/repair-work-organization.md` | 612 | R&D record | both | core |
| `docs/rnd/repair-work-organization/review.md` | 86 | R&D record | both | core |
| `docs/rnd/repair-work-organization/row3-chore-levels.md` | 71 | R&D record | new | supporting |
| `docs/rnd/repair-work-organization/sources/census-chores.md` | 181 | dated record | both | supporting |
| `docs/rnd/repair-work-organization/sources/letter-checks.md` | 546 | source extract | reference | supporting |
| `docs/rnd/repair-work-organization/sources/faa-8900-1-vol20-extract.md` | 39 | source extract | reference | supporting |
| `docs/rnd/repair-work-organization/sources/20_000_000.pdf` | 1727 (text) | source extract | reference | supporting |
| `docs/rnd/repair-work-organization/sources/20_008_001.pdf` | 1053 | source extract | reference | supporting |
| `docs/rnd/repair-work-organization/sources/020_008_004.pdf` | 1316 | source extract | reference | supporting |
| `docs/rnd/repair-work-organization/sources/20_008_005.pdf` | 716 | source extract | reference | supporting |
| `docs/rnd/repair-work-organization/sources/20_005_001.pdf` | 1853 | source extract | reference | supporting |
| `docs/rnd/repair-work-organization/sources/20_005_002.pdf` | 1338 | source extract | reference | supporting |
| `docs/rnd/repair-work-organization/sources/20_005_003.pdf` | 2473 | source extract | reference | supporting |
| `docs/rnd/repair-work-organization/sources/020_001_002.pdf` | 1268 | source extract | reference | peripheral |
| `docs/rnd/repair-work-organization/sources/20_001_001.pdf` | 785 | source extract | reference | peripheral |
| `docs/rnd/repair-work-organization/sources/20_001_003.pdf` | 4594 | source extract | reference | peripheral |
| `docs/rnd/repair-work-organization/sources/20_004_001.pdf` | 3691 | source extract | reference | peripheral |
| `docs/rnd/repair-work-organization/sources/20_006_001.pdf` | 2127 | source extract | reference | peripheral |
| `docs/rnd/repair-work-organization/sources/20_007_001.pdf` | 1279 | source extract | reference | peripheral |
| `docs/rnd/repair-work-organization/sources/20_007_002.pdf` | 810 | source extract | reference | peripheral |
| `docs/rnd/repair-work-organization/sources/20_007_003.pdf` | 1365 | source extract | reference | peripheral |
| `docs/rnd/repair-work-organization/sources/20_008_002.pdf` | 853 | source extract | reference | peripheral |
| `docs/rnd/repair-work-organization/sources/20_008_003.pdf` | 1126 | source extract | reference | peripheral |
| `docs/rnd/repair-work-organization/sources/8900_1_Contents_11012026.accdb` | binary | data | reference | peripheral |
| `docs/rnd/repair-work-organization/sources/8900_1_Contents_11012026.zip` | binary | data | reference | peripheral |
| `docs/rnd/repair-work-organization/sources/8900.1, Contents.xlsx` | binary | data | reference | peripheral |
| `docs/rnd/design-amendment.md` | 751 | R&D record | prior | core |
| `docs/rnd/conceptual-model.md` | 1328 | R&D record | new | core |
| `docs/rnd/conceptual-model/review.md` | 134 | R&D record | new | supporting |
| `docs/rnd/conceptual-model/sources/prompt-audit-2026-11-25.md` | 399 | dated record | both | supporting |
| `docs/rnd/ghi-landscape-reorganization.md` | 304 | R&D record | prior | supporting |
| `docs/rnd/ghi-batch-closure.md` | 396 | R&D record | prior | supporting |
| `docs/rnd/ghi-batch-closure/sources/rubric.md` | 21 | rationale | prior | peripheral |
| `docs/rnd/renewing-vows.md` | 5235 | R&D record | both | core |
| `docs/rnd/renewing-vows/doctrine-merge.md` | 797 | R&D record | both | core |
| `docs/rnd/renewing-vows/identifier-migration-program.md` | 116 | R&D record | both | core |
| `docs/rnd/renewing-vows/maintenance-visit-advice.md` | 98 | R&D record | prior | supporting |
| `docs/rnd/renewing-vows/review.md` | 184 | view | both | supporting |
| `docs/rnd/renewing-vows/where-things-stand-2026-10-11.md` | 169 | dated record | both | supporting |
| `docs/rnd/renewing-vows/sources/README-standards.md` | 63 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/README-us-gov.md` | 40 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/std-iso-iec-ieee-29148.md` | 39 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/std-iso-iec-ieee-42010.md` | 33 | source extract | reference | core |
| `docs/rnd/renewing-vows/sources/std-iso-iec-ieee-12207.md` | 41 | source extract | reference | peripheral |
| `docs/rnd/renewing-vows/sources/std-iso-iec-ieee-14764.md` | 44 | source extract | reference | core |
| `docs/rnd/renewing-vows/sources/std-ieee-828.md` | 26 | source extract | reference | peripheral |
| `docs/rnd/renewing-vows/sources/std-ieee-1012.md` | 37 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/std-ieee-1028.md` | 24 | source extract | reference | peripheral |
| `docs/rnd/renewing-vows/sources/std-sae-eia-649.md` | 40 | source extract | reference | peripheral |
| `docs/rnd/renewing-vows/sources/std-rtca-do-178c.md` | 54 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/std-rtca-do-330.md` | 42 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/std-sae-arp4754a.md` | 47 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/std-sae-arp4761.md` | 35 | source extract | reference | peripheral |
| `docs/rnd/renewing-vows/sources/std-icao-annex-19.md` | 44 | source extract | reference | peripheral |
| `docs/rnd/renewing-vows/sources/std-ata-msg-3.md` | 34 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/std-easa-part-145.md` | 68 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/eu-easa-amp-compliance-checklist.md` | 23 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/src-krishnan-sdd-meap.md` | 34 | source extract | reference | peripheral |
| `docs/rnd/renewing-vows/sources/src-vaughan-1996.md` | 29 | source extract | reference | peripheral |
| `docs/rnd/renewing-vows/sources/src-parasoft-do-178c-overview.md` | 45 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/src-nasa-jacklin-2012-do-178c.md` | 119 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/us-gov-14cfr-43-9.md` | 117 | source extract | reference | core |
| `docs/rnd/renewing-vows/sources/us-gov-14cfr-121-subpart-L.md` | 116 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/us-gov-14cfr-part119.md` | 110 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/us-gov-14cfr-part5-sms.md` | 149 | source extract | reference | peripheral |
| `docs/rnd/renewing-vows/sources/us-gov-faa-ac-120-82-foqa.md` | 119 | source extract | reference | peripheral |
| `docs/rnd/renewing-vows/sources/us-gov-mil-hdbk-61.md` | 139 | source extract | reference | core |
| `docs/rnd/renewing-vows/sources/us-gov-faa-ac-121-22-mrb.md` | 118 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/us-gov-faa-ac-120-16g-maintenance-programs.md` | 120 | source extract | reference | core |
| `docs/rnd/renewing-vows/sources/us-gov-faa-ac-120-71b-sop-pm.md` | 164 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/us-gov-faa-ac-20-115d-do-178c.md` | 111 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/us-gov-faa-ac-00-71-open-problem-reports.md` | 87 | source extract | reference | core |
| `docs/rnd/renewing-vows/sources/us-gov-faa-ac-20-189-open-problem-reports.md` | 84 | source extract | reference | core |
| `docs/rnd/renewing-vows/sources/us-gov-faa-jo-7110-65-position-relief.md` | 153 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/us-gov-faa-jo-7210-3-para-2-2-4.md` | 112 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/us-gov-far-part-2-definitions.md` | 62 | source extract | reference | peripheral |
| `docs/rnd/renewing-vows/sources/us-gov-dsca-esamm-glossary-ioc.md` | 32 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/us-gov-dau-glossary-ioc-foc.md` | 36 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/us-gov-jp-3-30.md` | 150 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/us-gov-jp-3-60.md` | 221 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/us-gov-jp-3-60-2018.md` | 194 | source extract | reference | core |
| `docs/rnd/renewing-vows/sources/us-gov-nasa-cr-177549-degani-wiener-1990.md` | 40 | source extract | reference | supporting |
| `docs/rnd/renewing-vows/sources/us-gov-nasa-tm-2001-210876-hayhurst-mcdc.md` | 34 | source extract | reference | peripheral |
| `docs/rnd/contractor-kit.md` | 3404 | R&D record | both | core |
| `docs/rnd/contractor-kit/review.md` | 161 | view | new | core |
| `docs/rnd/contractor-kit/vocabulary-matrix.md` | 105 | view | both | core |
| `docs/rnd/contractor-kit/defect-review.md` | 75 | view | both | supporting |
| `docs/rnd/contractor-kit/sources/census-code-controls.md` | 870 | dated record | both | supporting |
| `docs/rnd/contractor-kit/sources/census-model-surfaces.md` | 550 | dated record | both | supporting |
| `docs/rnd/contractor-kit/sources/pipeline-regressions-2026-10-25.md` | 201 | dated record | prior | core |
| `docs/rnd/contractor-kit/sources/14cfr-part65-145-gaps.md` | 719 | source extract | reference | peripheral |
| `docs/rnd/contractor-kit/sources/14cfr121-371.md` | 147 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/14cfr43-appendices.md` | 412 | source extract | reference | peripheral |
| `docs/rnd/contractor-kit/sources/14cfr43.md` | 325 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/14cfr91-119-121-maintenance-gaps.md` | 248 | source extract | reference | peripheral |
| `docs/rnd/contractor-kit/sources/14cfr91-213-121-628-mel.md` | 102 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/dfars-217-71-master-agreement.md` | 144 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/dfars-252-217-7003-changes.md` | 25 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/dfars-252-217-master-agreement-clauses.md` | 441 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/faa-mel-guidance-ac91-67-n8900-748.md` | 649 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/faa-rii-return-to-service.md` | 499 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/far-2-101-46-101-definitions.md` | 76 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/inventory-aviation-civil.md` | 354 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/inventory-maritime.md` | 182 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/inventory-navy-jfmm-v5.md` | 591 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/inventory-navy-tum.md` | 280 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/meyer-design-by-contract.md` | 176 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/navy-jfmm-vol5-glossary.md` | 969 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/navy-jfmm.md` | 110 | source extract | reference | peripheral |
| `docs/rnd/contractor-kit/sources/navy-namp.md` | 98 | source extract | reference | peripheral |
| `docs/rnd/contractor-kit/sources/navy-tagout.md` | 24 | source extract | reference | peripheral |
| `docs/rnd/contractor-kit/sources/navy-tum-rev08.md` | 209 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/osha-1915-11-definitions.md` | 82 | source extract | reference | peripheral |
| `docs/rnd/contractor-kit/sources/osha-1915-80-definitions.md` | 100 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/ship-repair.md` | 573 | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/uscg-46-cfr-70-10-1-definitions.md` | 19 | source extract | reference | peripheral |
| `docs/rnd/contractor-kit/sources/verify-inventory-aviation.md` | 75 | dated record | reference | supporting |
| `docs/rnd/contractor-kit/sources/verify-inventory-jfmm5.md` | 113 | dated record | reference | supporting |
| `docs/rnd/contractor-kit/sources/verify-inventory-maritime.md` | 70 | dated record | reference | supporting |
| `docs/rnd/contractor-kit/sources/verify-inventory-tum.md` | 68 | dated record | reference | supporting |
| `docs/rnd/contractor-kit/sources/TUM_REV_8_28Oct20.pdf` | binary, 2.6 MB | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/Volume_V_D5.pdf` | binary, 9.4 MB | source extract | reference | supporting |
| `docs/rnd/contractor-kit/sources/CNAF 4790.2E release LTR.PDF` | binary, 0.6 MB | source extract | reference | peripheral |
| `docs/rnd/hexagonal-specification.md (whole file)` | 2646 | R&D record | both | supporting |
| `docs/rnd/hexagonal-specification/review.md` | 220 | view | both | peripheral |
| `docs/rnd/hexagonal-specification/sources/cosmic-python-reading-2026-11-08.md` | 303 | source extract | reference | peripheral |
| `docs/rnd/ddd-discipline.md` | 881 | R&D record | both | core |
| `docs/rnd/ddd-discipline/review.md` | 90 | view | both | supporting |
| `docs/rnd/ddd-discipline/sources/pocock-evans-primary-texts.md` | 216 | source extract | reference | supporting |
| `docs/rnd/ddd-discipline/sources/rnd-term-inventory.md` | 616 | R&D record | both | core |
| `docs/rnd/inspection-method.md` | 294 | R&D record | new | core |
| `docs/rnd/inspection-method/review.md` | 79 | view | new | supporting |
| `docs/rnd/eleven-techniques.md` | 721 | R&D record | new | supporting |
| `docs/rnd/eleven-techniques/review.md` | 97 | view | new | peripheral |
| `docs/rnd/eleven-techniques/sources/change-and-testing-primary-texts.md` | 444 | source extract | reference | peripheral |
| `docs/rnd/subagent-folding.md` | 572 | R&D record | prior | supporting |
| `docs/rnd/subagent-folding/review.md` | 72 | view | prior | peripheral |
| `docs/rnd/house-style.md` | 1239 | R&D record | new | supporting |
| `docs/rnd/house-style/review.md` | 123 | view | new | peripheral |
| `docs/rnd/house-style/sources/candidate-inventory-2026-11-08.md` | 164 | dated record | prior | peripheral |
| `docs/rnd/check-outcome-reporting.md` | 398 | R&D record | both | supporting |
| `docs/rnd/check-outcome-reporting/review.md` | 82 | view | both | peripheral |
| `docs/rnd/check-outcome-reporting/sources/sweep-git-hooks-2026-11-22.md` | 78 | dated record | prior | peripheral |
| `docs/rnd/check-outcome-reporting/sources/population-read-2026-11-22.md` | 355 | dated record | prior | peripheral |
| `docs/rnd/check-outcome-reporting/sources/sweep-ci-arb-runners-2026-11-22.md` | 62 | dated record | prior | supporting |
| `docs/rnd/check-outcome-reporting/sources/sweep-validators-2026-11-22.md` | 69 | dated record | prior | supporting |
| `docs/rnd/big-picture-skill.md` | 229 | R&D record | prior | peripheral |
| `docs/rnd/big-picture-skill/sources/reporting-mechanisms.md` | 91 | dated record | prior | peripheral |
| `docs/examples/glossary.md` | 244 | canon | prior | supporting |
| `docs/governance/drydock-taxonomy/sources/gather-A-drydock-vocab.md` | 323 | dated record | both | core |
| `docs/governance/drydock-taxonomy/sources/gather-B-roles-personas.md` | 511 | dated record | both | core |
| `docs/governance/drydock-taxonomy/sources/gather-C-rp-subunits.md` | 344 | dated record | both | core |
| `docs/governance/drydock-taxonomy/sources/gather-D-reqs-gates-states.md` | 396 | dated record | both | core |
| `docs/governance/drydock-taxonomy/sources/gather-E-events-aliases-census.md` | 417 | dated record | both | core |
| `docs/governance/drydock-taxonomy/sources/gather-F-rnd-ghi-chores-hex.md` | 523 | dated record | both | core |
| `docs/governance/drydock-taxonomy/sources/gather-G-naming-lineage.md` | 264 | dated record | both | core |
| `docs/governance/attested-req-subject-retirement.md` | 289 | canon | prior | supporting |
| `docs/governance/req-scope-discipline.md` | 419 | canon | prior | core |
| `docs/governance/acceptance-obligations.md` | 150 | canon | prior | supporting |
| `docs/governance/token-block-doctrine.md` | 204 | rationale | prior | supporting |
| `docs/governance/pool-curation.md` | 173 | canon | prior | core |
| `docs/governance/defect-fix-routing.md` | 125 | rationale | prior | supporting |
| `docs/governance/work-phases-and-airlock.md` | 171 | canon | prior | supporting |
| `docs/governance/layer-three-derived-views.md` | 59 | dated record | prior | peripheral |
| `docs/governance/storage-tiers.md` | 211 | canon | both | supporting |
| `docs/governance/evidence-record-contract.md` | 101 | rationale | prior | supporting |
| `docs/governance/chore-class-system.md` | 1600 | dated record | both | core |
| `docs/governance/mpas-appropriation-analysis.md` | 1274 | R&D record | reference | supporting |
| `docs/governance/general-arrangement-2026-10-17.svg` | 73 | dated record | new | supporting |

### A.3 The prior structure: doctrine, operating surfaces, plans, commands

| Path | Lines | Kind | Era | Weight |
|---|---|---|---|---|
| `docs/rnd/conceptual-model/sources/prompt-audit-2026-11-25-proposed.diff` | 1,161 | dated record | prior | peripheral |
| `docs/user/concepts/reporter-architecture.md` | 98 | rationale | prior | peripheral |
| `docs/governance/gate-value-read-2026-10-03-evidence/README.md` | 113 | dated record | prior | supporting |
| `docs/governance/obpi-run-cost-2026-10-03-evidence/README.md` | 90 | dated record | prior | supporting |
| `docs/governance/obpi-run-cost-2026-10-03-evidence/trial-evaluation.md` | 243 | dated record | prior | supporting |
| `docs/governance/completion-cost-2026-10-02-evidence/README.md` | 72 | dated record | prior | supporting |
| `docs/governance/control-switchboard-2026-10-04.md` | 150 | dated record | prior | supporting |
| `docs/governance/maintenance-guide.md` | 330 | rationale | prior | peripheral |
| `docs/governance/GovZero/adr-lifecycle.md` | 285 | canon | prior | core |
| `docs/governance/GovZero/adr-obpi-ghi-audit-linkage.md` | 217 | canon | prior | core |
| `docs/governance/GovZero/adr-status.md` | 101 | view | prior | supporting |
| `docs/governance/GovZero/agent-era-prompting-summary.md` | 105 | source extract | reference | peripheral |
| `docs/governance/GovZero/architectural-enforcement.md` | 82 | canon | prior | peripheral |
| `docs/governance/GovZero/audit-protocol.md` | 174 | canon | prior | core |
| `docs/governance/GovZero/audits/AUDIT-BRIEF-governance-harmonization.md` | 137 | dated record | prior | supporting |
| `docs/governance/GovZero/audits/AUDIT-TEMPLATE-agent-readiness.md` | 196 | template | reference | peripheral |
| `docs/governance/GovZero/audits/governance-harmonization-2026-01-11.md` | 330 | dated record | prior | supporting |
| `docs/governance/GovZero/charter.md` | 119 | canon | prior | core |
| `docs/governance/GovZero/command-doctrine.md` | 227 | canon | both | core |
| `docs/governance/GovZero/gate5-architecture.md` | 184 | canon | prior | supporting |
| `docs/governance/GovZero/governance-registry-design.md` | 656 | R&D record | prior | supporting |
| `docs/governance/GovZero/gzkit-structure.md` | 138 | canon | prior | peripheral |
| `docs/governance/GovZero/handoff-chaining.md` | 132 | canon | prior | peripheral |
| `docs/governance/GovZero/handoff-validation.md` | 176 | canon | prior | peripheral |
| `docs/governance/GovZero/layered-trust.md` | 301 | canon | prior | supporting |
| `docs/governance/GovZero/ledger-schema.md` | 383 | canon | prior | supporting |
| `docs/governance/GovZero/obpi-decomposition-matrix.md` | 127 | canon | both | core |
| `docs/governance/GovZero/obpi-pipeline-runbook.md` | 535 | canon | prior | core |
| `docs/governance/GovZero/obpi-runtime-contract.md` | 327 | canon | prior | core |
| `docs/governance/GovZero/obpi-transaction-contract.md` | 193 | canon | prior | core |
| `docs/governance/GovZero/releases/README.md` | 260 | canon | prior | core |
| `docs/governance/GovZero/releases/major-release.md` | 170 | canon | prior | core |
| `docs/governance/GovZero/releases/minor-release.md` | 184 | canon | prior | core |
| `docs/governance/GovZero/releases/patch-release.md` | 166 | canon | prior | core |
| `docs/governance/GovZero/session-handoff-obligations.md` | 112 | canon | prior | peripheral |
| `docs/governance/GovZero/session-handoff-schema.md` | 251 | canon | prior | peripheral |
| `docs/governance/GovZero/staleness-classification.md` | 167 | canon | prior | peripheral |
| `docs/governance/GovZero/validation-receipts.md` | 201 | canon | prior | supporting |
| `docs/governance/obpi-pipeline-control-rationale.md` | 1601 | rationale | prior | core |
| `docs/governance/agent-contract-rationale.md` | 864 | rationale | both | core |
| `docs/governance/state-doctrine.md` | 190 | canon | prior | core |
| `docs/governance/trust-doctrine.md` | 192 | canon | prior | supporting |
| `docs/governance/governance-core-rationale.md` | 95 | rationale | prior | peripheral |
| `docs/governance/behavior-rules.md` | 192 | rationale | prior | supporting |
| `docs/governance/documentation-taxonomy.md` | 269 | canon | prior | peripheral |
| `docs/governance/session-handoff-rationale.md` | 51 | rationale | both | supporting |
| `docs/governance/tests-rationale.md` | 174 | rationale | prior | supporting |
| `docs/governance/tool-skill-runbook-rationale.md` | 88 | rationale | prior | peripheral |
| `docs/governance/model-regression-taxonomy.md` | 217 | canon | reference | peripheral |
| `docs/governance/advisory-rules-audit.md` | 897 | canon | both | supporting |
| `AGENTS.md` | 248 | canon | both | core |
| `docs/design/prd/PRD-GZKIT-1.0.0.md` | 1272 | canon | both | core |
| `docs/design/adr/meta/README.md` | 59 | canon | prior | core |
| `docs/design/adr/AGENTS.md` | 306 | rule | prior | supporting |
| `.gzkit/skills/gz-adr-create/SKILL.md` | 313 | skill | prior | core |
| `.gzkit/skills/gz-adr-create/references/govzero-compliance-rules.md` | 86 | skill | prior | core |
| `.gzkit/skills/gz-adr-promote/SKILL.md` | 207 | skill | prior | core |
| `.gzkit/skills/gz-adr-promote/agents/openai.yaml` | 4 | skill | prior | peripheral |
| `.gzkit/skills/gz-adr-closeout-ceremony/SKILL.md` | 416 | skill | prior | core |
| `.gzkit/skills/gz-adr-closeout-ceremony/references/cli-reference.md` | 9 | skill | prior | supporting |
| `.gzkit/skills/gz-adr-closeout-ceremony/references/folder-structure.md` | 19 | skill | prior | supporting |
| `.gzkit/skills/gz-adr-emit-receipt/SKILL.md` | 61 | skill | prior | supporting |
| `.gzkit/skills/gz-adr-emit-receipt/agents/openai.yaml` | 4 | skill | prior | peripheral |
| `.gzkit/skills/gz-adr-audit/SKILL.md` | 386 | skill | prior | core |
| `.gzkit/skills/gz-adr-audit/assets/AUDIT.template.md` | 74 | template | prior | supporting |
| `.gzkit/skills/gz-adr-audit/assets/AUDIT_PLAN.template.md` | 64 | template | prior | supporting |
| `.gzkit/skills/gz-adr-evaluate/SKILL.md` | 362 | skill | prior | core |
| `.gzkit/skills/gz-adr-evaluate/assets/ADR_EVALUATION_FRAMEWORK.md` | 496 | template | prior | core |
| `.gzkit/skills/gz-adr-sync/SKILL.md` | 74 | skill | prior | supporting |
| `.gzkit/skills/gz-adr-status/SKILL.md` | 95 | skill | prior | supporting |
| `.gzkit/skills/gz-adr-map/SKILL.md` | 48 | skill | prior | supporting |
| `.gzkit/skills/gz-plan/SKILL.md` | 128 | skill | prior | core |
| `.gzkit/skills/gz-plan/agents/openai.yaml` | 4 | skill | prior | peripheral |
| `.gzkit/skills/gz-plan-audit/SKILL.md` | 339 | skill | prior | core |
| `.gzkit/skills/gz-plan-audit/agents/openai.yaml` | 4 | skill | prior | peripheral |
| `.gzkit/skills/gz-obpi-pipeline/SKILL.md` | 251 | skill | prior | core |
| `.gzkit/skills/gz-obpi-pipeline/AGENTS.md` | 31 | rule | both | supporting |
| `.gzkit/skills/gz-obpi-pipeline/references/stage-1-load-context.md` | 246 | skill | prior | core |
| `.gzkit/skills/gz-obpi-pipeline/references/stage-2-implement.md` | 397 | skill | prior | core |
| `.gzkit/skills/gz-obpi-pipeline/references/stage-3-verify.md` | 281 | skill | prior | core |
| `.gzkit/skills/gz-obpi-pipeline/references/stage-4-present-evidence.md` | 675 | skill | prior | core |
| `.gzkit/skills/gz-obpi-pipeline/references/stage-5-sync-and-account.md` | 287 | skill | prior | core |
| `.gzkit/skills/gz-obpi-pipeline/references/design-notes.md` | 15 | skill | prior | supporting |
| `.gzkit/skills/gz-obpi-pipeline/references/evidence-capture.md` | 11 | skill | prior | supporting |
| `.gzkit/skills/gz-obpi-pipeline/references/plan-audit-receipt-contract.md` | 18 | skill | prior | supporting |
| `.gzkit/skills/gz-obpi-specify/SKILL.md` | 376 | skill | prior | core |
| `.gzkit/skills/gz-obpi-specify/agents/openai.yaml` | 4 | skill | prior | peripheral |
| `.gzkit/skills/gz-obpi-specify/assets/OBPI_BRIEF-template.md` | 803 | template | prior | core |
| `.gzkit/skills/gz-obpi-specify/assets/HEAVY_LANE_PLAN_TEMPLATE.md` | 94 | template | prior | supporting |
| `.gzkit/skills/gz-obpi-lock/SKILL.md` | 228 | skill | prior | core |
| `.gzkit/skills/gz-obpi-sync/SKILL.md` | 330 | skill | prior | core |
| `.gzkit/skills/gz-obpi-brief-drift/SKILL.md` | 85 | skill | prior | supporting |
| `.gzkit/skills/gz-obpi-simplify/SKILL.md` | 197 | skill | prior | peripheral |
| `.gzkit/skills/gz-wp/SKILL.md` | 311 | skill | new | core |
| `.gzkit/skills/gz-mx/SKILL.md` | 272 | skill | new | core |
| `.gzkit/skills/gz-mx/AGENTS.md` | 173 | rule | new | supporting |
| `.gzkit/skills/gz-patch-release/SKILL.md` | 455 | skill | prior | core |
| `.gzkit/skills/gz-prd/SKILL.md` | 67 | skill | prior | supporting |
| `.gzkit/skills/gz-prd/agents/openai.yaml` | 4 | skill | prior | peripheral |
| `.gzkit/templates/adr.md` | 139 | template | prior | core |
| `.gzkit/templates/adr_pool.md` | 31 | template | prior | core |
| `.gzkit/templates/obpi.md` | 286 | template | prior | core |
| `.gzkit/templates/prd.md` | 42 | template | prior | supporting |
| `.gzkit/templates/release_package.md` | 48 | template | new | core |
| `.gzkit/templates/release_notes.md` | 59 | template | prior | supporting |
| `.gzkit/templates/closeout.md` | 51 | template | prior | supporting |
| `.gzkit/templates/safe_mode_contract.md` | 141 | template | new | core |
| `.gzkit/rules/adr-audit.md` | 70 | rule | prior | core |
| `.gzkit/rules/agent-failure-modes.md` | 30 | rule | prior | peripheral |
| `.gzkit/rules/agents-md-map-doctrine.md` | 71 | rule | prior | peripheral |
| `.gzkit/rules/AGENTS.md` | 169 | rule | prior | peripheral |
| `.gzkit/rules/brief-heading-conventions.md` | 56 | rule | prior | supporting |
| `.gzkit/rules/changelog-release-notes.md` | 55 | rule | prior | supporting |
| `.gzkit/rules/chores.md` | 174 | rule | prior | peripheral |
| `.gzkit/rules/cli.md` | 93 | rule | prior | supporting |
| `.gzkit/rules/complexity-doctrine.md` | 123 | rule | prior | peripheral |
| `.gzkit/rules/complexity-thresholds.md` | 104 | rule | prior | peripheral |
| `.gzkit/rules/gate5-runbook-code-covenant.md` | 46 | rule | prior | supporting |
| `.gzkit/rules/gh-cli.md` | 63 | rule | prior | peripheral |
| `.gzkit/rules/guardrail-feedback-prose.md` | 79 | rule | prior | peripheral |
| `.gzkit/rules/hexagonal-architecture.md` | 138 | rule | both | peripheral |
| `.gzkit/rules/mode-contract.md` | 28 | rule | new | supporting |
| `.gzkit/rules/model-selection.md` | 83 | rule | prior | peripheral |
| `.gzkit/rules/models.md` | 55 | rule | both | peripheral |
| `.gzkit/rules/mx-mode.md` | 178 | rule | new | supporting |
| `.gzkit/rules/security-sensitivity.md` | 52 | rule | prior | supporting |
| `.gzkit/rules/skill-authoring.md` | 53 | rule | prior | peripheral |
| `.gzkit/rules/skill-surface-sync.md` | 66 | rule | prior | peripheral |
| `.gzkit/rules/task-discovery.md` | 59 | rule | prior | core |
| `.gzkit/rules/tests.md` | 113 | rule | both | supporting |
| `.gzkit/rules/token-block-discipline.md` | 81 | rule | prior | core |
| `.gzkit/rules/tool-skill-runbook-alignment.md` | 78 | rule | prior | peripheral |
| `.gzkit/rules/weaponeering.md` | 34 | rule | both | supporting |
| `docs/design/adr/foundation/ (tree)` | — | canon | prior | core |
| `docs/design/adr/pre-release/ (tree)` | — | canon | prior | core |
| `docs/design/adr/pool/ (tree)` | — | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.9-state-doctrine-source-of-truth/ADR-0.0.9-state-doctrine-source-of-truth.md` | 264 | canon | both | core |
| `docs/design/adr/foundation/ADR-0.0.14-deterministic-obpi-commands/ADR-0.0.14-deterministic-obpi-commands.md` | 355 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.17-adr-taxonomy-mechanical/ADR-0.0.17-adr-taxonomy-mechanical.md` | 179 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.18-adr-taxonomy-doctrine/ADR-0.0.18-adr-taxonomy-doctrine.md` | 203 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.24-attestation-receipt-binding/ADR-0.0.24-attestation-receipt-binding.md` | 189 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.25-obpi-completion-req-coverage-gate/ADR-0.0.25-obpi-completion-req-coverage-gate.md` | 170 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.36-universal-obpi-attestation/ADR-0.0.36-universal-obpi-attestation.md` | 181 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.41-token-block-lock-discipline/ADR-0.0.41-token-block-lock-discipline.md` | 230 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.57-foundation-adr-nominal-id-triage/ADR-0.0.57-foundation-adr-nominal-id-triage.md` | 203 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.59-req-scope-discipline-and-test-shape-doctrine/ADR-0.0.59-req-scope-discipline-and-test-shape-doctrine.md` | 244 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.63-closeout-ceremony-runtime-engine-parity/ADR-0.0.63-closeout-ceremony-runtime-engine-parity.md` | 170 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.64-task-envelope-and-planning-decomposition/ADR-0.0.64-task-envelope-and-planning-decomposition.md` | 335 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.69-channels-first-closeout-proof/ADR-0.0.69-channels-first-closeout-proof.md` | 390 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.71-completion-repudiation/ADR-0.0.71-completion-repudiation.md` | 242 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.74-mx-mode-maintenance-hangar/ADR-0.0.74-mx-mode-maintenance-hangar.md` | 444 | canon | both | core |
| `docs/design/adr/foundation/ADR-0.0.15-ghi-driven-patch-release-ceremony/ADR-0.0.15-ghi-driven-patch-release-ceremony.md` | 327 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.16-frontmatter-ledger-coherence-guard/ADR-0.0.16-frontmatter-ledger-coherence-guard.md` | 295 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.19-pre-execution-reasoning-walkthrough/ADR-0.0.19-pre-execution-reasoning-walkthrough.md` | 195 | canon | prior | supporting |
| `docs/design/adr/foundation/ADR-0.0.22-security-sensitivity-doctrine/ADR-0.0.22-security-sensitivity-doctrine.md` | 336 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.26-evaluation-feedback-loop-doctrine/ADR-0.0.26-evaluation-feedback-loop-doctrine.md` | 244 | canon | prior | supporting |
| `docs/design/adr/foundation/ADR-0.0.35-foundation-feature-invariance-test/ADR-0.0.35-foundation-feature-invariance-test.md` | 178 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.37-constitutional-invariant-composition/ADR-0.0.37-constitutional-invariant-composition.md` | 474 | canon | prior | core |
| `docs/design/adr/foundation/ADR-0.0.73-verification-layer-binding-audit/ADR-0.0.73-verification-layer-binding-audit.md` | 381 | canon | prior | core |
| `docs/governance/build-to-1.0-campaign-2026-09-20.md` | 3052 | canon | both | core |
| `docs/governance/build-to-1.0-campaign-2026-06-10.md` | 1602 | dated record | prior | core |
| `docs/governance/build-to-1.0-campaign-2026-06-30.md` | 596 | dated record | prior | core |
| `docs/reports/big-picture/2026-09-19.md` | 440 | dated record | prior | supporting |
| `docs/design/lodestar/architectural-identity.md` | 389 | canon | prior | core |
| `docs/design/lodestar/README.md` | 56 | canon | prior | supporting |
| `docs/design/lodestar/govzero-doctrine.md` | 233 | rationale | prior | supporting |
| `docs/design/constitutions/.gitkeep` | 0 | data | prior | peripheral |
| `docs/user/concepts/adr-taxonomy.md` | 202 | canon | prior | core |
| `docs/user/concepts/workflow.md` | 82 | canon | prior | core |
| `docs/user/concepts/foundation-feature-invariance-test.md` | 196 | canon | prior | supporting |
| `docs/examples/index.md` | 102 | canon | prior | supporting |
| `docs/examples/guide-adr.md` | 311 | canon | prior | supporting |
| `docs/examples/guide-tasks.md` | 275 | canon | prior | supporting |
| `docs/examples/guide-prd.md` | 202 | canon | prior | peripheral |
| `docs/examples/tutorial-first-project.md` | 707 | canon | prior | supporting |
| `docs/developer/release_process.md` | 106 | canon | prior | supporting |
| `docs/user/reference/charter.md` | 66 | canon | prior | supporting |
| `docs/releases/ (listing)` | 40 files | view | prior | supporting |
| `docs/releases/PATCH-v0.34.0.md` | 66 | dated record | prior | supporting |
| `docs/user/manpages/adr-audit-check.md` | 209 | canon | prior | supporting |
| `docs/user/manpages/adr-covers-check.md` | 39 | canon | prior | supporting |
| `docs/user/manpages/adr-demote.md` | 103 | canon | prior | core |
| `docs/user/manpages/adr-emit-receipt.md` | 49 | canon | prior | core |
| `docs/user/manpages/adr-evaluate.md` | 170 | canon | prior | supporting |
| `docs/user/manpages/adr-fidelity.md` | 83 | canon | prior | supporting |
| `docs/user/manpages/adr-promote.md` | 110 | canon | prior | core |
| `docs/user/manpages/adr-report.md` | 65 | canon | prior | supporting |
| `docs/user/manpages/adr-status.md` | 101 | canon | prior | supporting |
| `docs/user/manpages/attest.md` | 75 | canon | prior | core |
| `docs/user/manpages/closeout.md` | 168 | canon | prior | core |
| `docs/user/manpages/mx-enter.md` | 101 | canon | both | core |
| `docs/user/manpages/mx-exit.md` | 145 | canon | both | core |
| `docs/user/manpages/mx-renew.md` | 69 | canon | both | supporting |
| `docs/user/manpages/mx-repair.md` | 60 | canon | both | supporting |
| `docs/user/manpages/mx-rts-bind.md` | 67 | canon | new | core |
| `docs/user/manpages/mx-rts-carry.md` | 64 | canon | new | core |
| `docs/user/manpages/mx-rts-new.md` | 76 | canon | new | core |
| `docs/user/manpages/mx.md` | 206 | canon | both | core |
| `docs/user/manpages/obpi-acceptance.md` | 312 | canon | prior | core |
| `docs/user/manpages/obpi-adversary-workspace.md` | 91 | canon | prior | supporting |
| `docs/user/manpages/obpi-audit.md` | 47 | canon | prior | supporting |
| `docs/user/manpages/obpi-block.md` | 85 | canon | prior | core |
| `docs/user/manpages/obpi-brief-drift.md` | 190 | canon | prior | supporting |
| `docs/user/manpages/obpi-complete.md` | 168 | canon | prior | core |
| `docs/user/manpages/obpi-dispatch.md` | 94 | canon | prior | core |
| `docs/user/manpages/obpi-emit-receipt.md` | 69 | canon | prior | core |
| `docs/user/manpages/obpi-lock-check.md` | 51 | canon | prior | supporting |
| `docs/user/manpages/obpi-lock-claim.md` | 56 | canon | prior | supporting |
| `docs/user/manpages/obpi-lock-list.md` | 66 | canon | prior | supporting |
| `docs/user/manpages/obpi-lock-release.md` | 98 | canon | prior | supporting |
| `docs/user/manpages/obpi-pipeline.md` | 365 | canon | prior | core |
| `docs/user/manpages/obpi-present-evidence.md` | 88 | canon | prior | supporting |
| `docs/user/manpages/obpi-repudiate.md` | 81 | canon | prior | core |
| `docs/user/manpages/obpi-status.md` | 87 | canon | prior | supporting |
| `docs/user/manpages/obpi-supersede.md` | 66 | canon | prior | core |
| `docs/user/manpages/obpi-sync.md` | 74 | canon | prior | supporting |
| `docs/user/manpages/obpi-unblock.md` | 64 | canon | prior | core |
| `docs/user/manpages/obpi-validate.md` | 99 | canon | prior | supporting |
| `docs/user/manpages/obpi-withdraw.md` | 59 | canon | prior | core |
| `docs/user/manpages/plan-audit.md` | 56 | canon | prior | supporting |
| `docs/user/manpages/plan-create.md` | 176 | canon | prior | core |
| `docs/user/manpages/plan.md` | 65 | canon | prior | supporting |
| `docs/user/manpages/state.md` | 243 | canon | prior | supporting |
| `docs/user/manpages/status.md` | 197 | canon | prior | supporting |
| `docs/user/manpages/task-block.md` | 36 | canon | prior | core |
| `docs/user/manpages/task-complete.md` | 35 | canon | prior | core |
| `docs/user/manpages/task-envelope-diagnose.md` | 52 | canon | prior | supporting |
| `docs/user/manpages/task-escalate.md` | 36 | canon | prior | core |
| `docs/user/manpages/task-fanout.md` | 75 | canon | prior | supporting |
| `docs/user/manpages/task-list.md` | 38 | canon | prior | supporting |
| `docs/user/manpages/task-start.md` | 63 | canon | prior | core |
| `docs/user/manpages/wp-accept.md` | 77 | canon | new | core |
| `docs/user/manpages/wp-acceptance.md` | 89 | canon | new | core |
| `docs/user/manpages/wp-attach.md` | 79 | canon | new | core |
| `docs/user/manpages/wp-block.md` | 215 | canon | new | core |
| `docs/user/manpages/wp-change.md` | 109 | canon | new | core |
| `docs/user/manpages/wp-close.md` | 138 | canon | new | core |
| `docs/user/manpages/wp-commence.md` | 74 | canon | new | core |
| `docs/user/manpages/wp-discrepancy-clear.md` | 142 | canon | new | core |
| `docs/user/manpages/wp-discrepancy-record.md` | 124 | canon | new | core |
| `docs/user/manpages/wp-discrepancy-show.md` | 93 | canon | new | supporting |
| `docs/user/manpages/wp-dispatch.md` | 231 | canon | new | core |
| `docs/user/manpages/wp-entry-book.md` | 118 | canon | new | core |
| `docs/user/manpages/wp-entry-show.md` | 135 | canon | new | supporting |
| `docs/user/manpages/wp-evidence.md` | 62 | canon | new | supporting |
| `docs/user/manpages/wp-freeze.md` | 77 | canon | new | core |
| `docs/user/manpages/wp-initiate.md` | 54 | canon | new | core |
| `docs/user/manpages/wp-inspect.md` | 160 | canon | new | core |
| `docs/user/manpages/wp-new.md` | 94 | canon | new | core |
| `docs/user/manpages/wp-order-accept.md` | 151 | canon | new | core |
| `docs/user/manpages/wp-order-close.md` | 267 | canon | new | core |
| `docs/user/manpages/wp-order-commence.md` | 109 | canon | new | core |
| `docs/user/manpages/wp-order-freeze.md` | 226 | canon | new | core |
| `docs/user/manpages/wp-order-new.md` | 140 | canon | new | core |
| `docs/user/manpages/wp-order-show.md` | 86 | canon | new | supporting |
| `docs/user/manpages/wp-req-new.md` | 146 | canon | new | core |
| `docs/user/manpages/wp-resolve.md` | 70 | canon | new | core |
| `docs/user/manpages/wp-runs.md` | 118 | canon | new | supporting |
| `docs/user/manpages/wp-show.md` | 76 | canon | new | supporting |
| `docs/user/manpages/wp-tag-authorize.md` | 121 | canon | new | core |
| `docs/user/manpages/wp-tag-clear.md` | 189 | canon | new | core |
| `docs/user/manpages/wp-tag-hang.md` | 114 | canon | new | core |
| `docs/user/manpages/wp-tag-issue.md` | 147 | canon | new | core |
| `docs/user/manpages/wp-tag-show.md` | 255 | canon | new | supporting |
| `docs/user/manpages/wp-unblock.md` | 294 | canon | new | core |
| `docs/user/manpages/wp-withdraw-legacy.md` | 46 | canon | both | core |
| `docs/user/runbook.md` | 2272 | canon | both | core |
| `docs/governance/governance_runbook.md` | 1179 | canon | both | core |
| `docs/user/concepts/closeout.md` | 55 | canon | prior | core |
| `docs/user/concepts/gates.md` | 46 | canon | prior | core |
| `docs/user/concepts/lanes.md` | 61 | canon | prior | core |
| `docs/user/concepts/lifecycle.md` | 83 | canon | prior | core |
| `docs/user/concepts/obpis.md` | 134 | canon | prior | core |
| `docs/user/concepts/subagent-pipeline.md` | 70 | canon | prior | supporting |
| `docs/user/concepts/task-overview.md` | 88 | canon | both | core |
| `docs/user/concepts/test-traceability.md` | 320 | canon | prior | core |
| `docs/user/skills/gz-obpi-pipeline.md` | 74 | skill | prior | supporting |
| `docs/user/skills/index.md` | 147 | skill | both | peripheral |
| `docs/user/storybook/from-init-to-first-attested-release.md` | 285 | dated record | prior | supporting |
| `docs/user/quickstart.md` | 143 | canon | prior | supporting |
| `docs/user/why.md` | 87 | canon | prior | peripheral |
| `docs/governance/build-to-1.0-campaign-2026-06-20.md` | 22 | dated record | prior | peripheral |
| `docs/governance/build-to-1.0-campaign-2026-07-18.md` | 1081 | dated record | prior | supporting |
| `docs/governance/build-to-1.0-campaign-2026-08-16.md` | 1984 | dated record | prior | supporting |
| `docs/governance/four-phases-of-work.md` | 69 | canon | both | core |
| `docs/governance/return-to-health-plan-2026-05-30.md` | 1302 | dated record | prior | supporting |
| `docs/governance/state-of-gzkit-2026-06-20.md` | 220 | dated record | prior | supporting |
| `docs/design/lodestar/foundational-adr-pattern.md` | 129 | canon | prior | supporting |
| `docs/design/lodestar/project-structure.md` | 62 | canon | prior | supporting |
| `docs/design/ARCHITECTURE-PLANNING-MEMO.md` | 963 | R&D record | prior | core |
| `docs/design/restore-health-convergence-roadmap.md` | 275 | dated record | prior | supporting |

### A.4 The code and data, and the surfaces around the work

| Path | Lines | Kind | Era | Weight |
|---|---|---|---|---|
| `src/gzkit/core/domain/identifiers.py` | 668 | code | new | core |
| `src/gzkit/core/models.py` | 729 | code | both | core |
| `src/gzkit/core/id_resolver.py` | 586 | code | both | core |
| `src/gzkit/models/catalog.py` | 686 | code | new | core |
| `src/gzkit/events.py` | 3177 | code | both | core |
| `src/gzkit/governance/trust_audits/catalog.py` | 849 | code | new | core |
| `src/gzkit/governance/trust_audits/catalog_edges.py` | 246 | code | new | supporting |
| `src/gzkit/governance/trust_audits/catalog_forward.py` | 121 | code | new | supporting |
| `src/gzkit/governance/trust_audits/identifier_kinds.py` | 143 | code | new | supporting |
| `src/gzkit/catalog_ledger.py` | 170 | code | new | core |
| `src/gzkit/req_store.py` | 96 | code | new | supporting |
| `src/gzkit/catalog_seed.py` | 64 | code | new | peripheral |
| `data/catalog/families.json` | 71 | data | new | core |
| `data/catalog/outcomes.json` | 4 | data | new | core |
| `data/catalog/reqs.json` | 440 | data | new | core |
| `data/catalog/externals.json` | 4 | data | new | supporting |
| `data/catalog/work_packages.json` | 646 | data | new | core |
| `data/catalog/orders.json` | 19 | data | new | core |
| `data/catalog/return_to_service.json` | 30 | data | new | core |
| `data/catalog/delivery_events.json` | 15 | data | both | supporting |
| `data/foundation_grandfather.json` | 308 | data | prior | supporting |
| `.gzkit/ledger.jsonl` | 21692 at f37043917 (21695 in the working tree) | data | both | core |
| `src/gzkit/commands/wp.py` | 1067 | code | new | core |
| `src/gzkit/commands/wp_order.py` | 535 | code | new | core |
| `src/gzkit/commands/wp_req.py` | 143 | code | new | core |
| `src/gzkit/commands/wp_tag.py` | 370 | code | new | core |
| `src/gzkit/commands/wp_entry.py` | 150 | code | new | core |
| `src/gzkit/commands/wp_discrepancy.py` | 322 | code | new | core |
| `src/gzkit/commands/wp_inspect.py` | 114 | code | new | supporting |
| `src/gzkit/work_package_store.py` | 150 | code | new | core |
| `src/gzkit/order_store.py` | 106 | code | new | core |
| `src/gzkit/work_package_ledger.py` | 1417 | code | new | core |
| `src/gzkit/order_ledger.py` | 1167 | code | new | core |
| `src/gzkit/work_package_run.py` | 2329 | code | new | core |
| `src/gzkit/work_package_fence.py` | 440 | code | new | core |
| `src/gzkit/work_package_transit.py` | 332 | code | new | core |
| `src/gzkit/work_package_github.py` | 88 | code | new | supporting |
| `src/gzkit/mx/tag_out.py` | 840 | code | new | core |
| `src/gzkit/mx/tag_rows.py` | 137 | code | new | supporting |
| `src/gzkit/mx/entries.py` | 497 | code | new | core |
| `src/gzkit/mx/discrepancies.py` | 763 | code | new | core |
| `src/gzkit/mx/record_rows.py` | 147 | code | new | supporting |
| `src/gzkit/cli/parser_wp.py` | 882 | code | new | supporting |
| `src/gzkit/cli/parser_wp_order.py` | 327 | code | new | supporting |
| `src/gzkit/cli/parser_wp_req.py` | 100 | code | new | supporting |
| `src/gzkit/cli/parser_wp_tag.py` | 259 | code | new | supporting |
| `src/gzkit/cli/parser_wp_entry.py` | 133 | code | new | supporting |
| `src/gzkit/cli/parser_wp_discrepancy.py` | 242 | code | new | supporting |
| `src/gzkit/mx/AGENTS.md` | 173 | rule | both | core |
| `src/gzkit/mx/__init__.py` | 17 | code | prior | peripheral |
| `src/gzkit/mx/alarms.py` | 56 | code | new | supporting |
| `src/gzkit/mx/awareness.py` | 223 | code | both | supporting |
| `src/gzkit/mx/checkpoint.py` | 125 | code | prior | supporting |
| `src/gzkit/mx/contract.py` | 126 | code | new | supporting |
| `src/gzkit/mx/disposition.py` | 83 | code | prior | peripheral |
| `src/gzkit/mx/git_commits.py` | 223 | code | new | supporting |
| `src/gzkit/mx/hardening.py` | 352 | code | prior | supporting |
| `src/gzkit/mx/inspection.py` | 680 | code | new | core |
| `src/gzkit/mx/inspection_points.py` | 466 | code | new | core |
| `src/gzkit/mx/invariants.py` | 253 | code | prior | supporting |
| `src/gzkit/mx/lease.py` | 71 | code | new | peripheral |
| `src/gzkit/mx/levels.py` | 41 | code | prior | peripheral |
| `src/gzkit/mx/log.py` | 446 | code | both | core |
| `src/gzkit/mx/marker.py` | 295 | code | both | core |
| `src/gzkit/mx/position.py` | 185 | code | new | supporting |
| `src/gzkit/mx/proxy_reality.py` | 188 | code | prior | peripheral |
| `src/gzkit/mx/reinspection.py` | 129 | code | new | supporting |
| `src/gzkit/mx/rts.py` | 182 | code | new | core |
| `src/gzkit/mx/rts_store.py` | 129 | code | new | core |
| `src/gzkit/mx/series.py` | 67 | code | new | supporting |
| `src/gzkit/mx/turnover.py` | 697 | code | new | supporting |
| `src/gzkit/commands/mx_cmd.py` | 783 | code | both | core |
| `src/gzkit/commands/mx_rts.py` | 202 | code | new | core |
| `src/gzkit/cli/parser_governance.py` | 1339 | code | both | supporting |
| `src/gzkit/governance/trust_audits/mx_hardening.py` | 167 | code | prior | supporting |
| `src/gzkit/commands/obpi_complete.py` | 2082 | code | prior | core |
| `src/gzkit/commands/obpi_cmd.py` | 1073 | code | prior | core |
| `src/gzkit/commands/adr_audit.py` | 1345 | code | prior | core |
| `src/gzkit/legacy_units.py` | 101 | code | both | core |
| `src/gzkit/commands/closeout.py` | 851 | code | prior | core |
| `src/gzkit/commands/closeout_ceremony.py` | 670 | code | prior | core |
| `src/gzkit/commands/ceremony_state.py` | 260 | code | prior | core |
| `src/gzkit/commands/ceremony_steps.py` | 454 | code | prior | supporting |
| `src/gzkit/commands/task.py` | 901 | code | prior | core |
| `src/gzkit/tasks.py` | 751 | code | prior | core |
| `src/gzkit/obpi_lifecycle.py` | 419 | code | both | core |
| `src/gzkit/lifecycle.py` | 230 | code | prior | core |
| `src/gzkit/core/lifecycle.py` | 129 | code | prior | core |
| `src/gzkit/core/obpi_state_machine.py` | 175 | code | prior | core |
| `src/gzkit/obpi_completion_fence.py` | 259 | code | prior | core |
| `src/gzkit/commands/patch_release.py` | 1207 | code | prior | core |
| `src/gzkit/commands/version_sync.py` | 331 | code | prior | core |
| `src/gzkit/governance/trust_audits/release.py` | 1296 | code | prior | core |
| `src/gzkit/governance/req_coverage.py` | 165 | code | prior | core |
| `src/gzkit/commands/gates.py` | 471 | code | prior | core |
| `src/gzkit/templates/release_package.md` | 48 | template | new | core |
| `.gzkit/skills/ghi-close/SKILL.md` | 513 | skill | both | core |
| `.gzkit/skills/ghi-close/references/problem-report-states.md` | 40 | canon | new | core |
| `.gzkit/skills/ghi-author/SKILL.md` | 390 | skill | both | core |
| `.gzkit/skills/ghi-triage/SKILL.md` | 242 | skill | both | supporting |
| `.gzkit/skills/ghi-triage/scripts/triage.py` | 1285 | code | both | supporting |
| `.gzkit/personas/main-session.md` | 43 | canon | both | supporting |
| `.gzkit/personas/implementer.md` | 52 | canon | prior | supporting |
| `.gzkit/personas/spec-reviewer.md` | 49 | canon | prior | supporting |
| `.gzkit/personas/quality-reviewer.md` | 49 | canon | prior | supporting |
| `.gzkit/personas/narrator.md` | 47 | canon | prior | supporting |
| `.gzkit/personas/pipeline-orchestrator.md` | 59 | canon | prior | supporting |
| `.gzkit/personas/flight-test-engineer.md` | 57 | canon | both | supporting |
| `.gzkit/agents/README.md` | 27 | rationale | both | supporting |
| `.gzkit/agents/roles.json` | 27 | data | both | supporting |
| `.claude/agents/implementer.md` | 50 | view | prior | supporting |
| `.claude/agents/spec-reviewer.md` | 65 | view | prior | supporting |
| `.claude/agents/quality-reviewer.md` | 53 | view | prior | supporting |
| `.claude/agents/narrator.md` | 40 | view | prior | supporting |
| `.claude/agents/git-sync-repo.md` | 31 | view | prior | peripheral |
| `.gzkit/governance/ontology.json` | 150 | data | prior | supporting |
| `.gzkit/schemas/ledger_events.json` | 136 | data | prior | peripheral |
| `.gzkit/skills/gz-status/SKILL.md` | 99 | skill | both | supporting |
| `.gzkit/skills/gz-design/SKILL.md` | 218 | skill | prior | supporting |
| `.claude/hooks/README.md` | 125 | rationale | both | supporting |
| `.claude/hooks/pipeline-gate.py` | 272 | code | both | core |
| `.claude/hooks/obpi-completion-validator.py` | 429 | code | prior | core |
| `.claude/hooks/plan-audit-gate.py` | 387 | code | prior | supporting |
| `.claude/hooks/pipeline-router.py` | 70 | code | prior | supporting |
| `.claude/hooks/pipeline-completion-reminder.py` | 82 | code | prior | supporting |
| `.claude/hooks/ledger-writer.py` | 88 | code | both | peripheral |
| `.claude/hooks/dispatch-stamp.py` | 114 | code | new | supporting |
| `.claude/hooks/mx-awareness.py` | 160 | code | new | supporting |
| `.gzkit/ceremonies/ (48 files)` | 3261 | data | prior | supporting |
| `.gzkit/ceremonies/ADR-0.31.0-obpi-state-machine.ceremony.json` | 72 | dated record | prior | supporting |
| `data/dock_trial_order.json` | 4 | data | new | supporting |
| `data/one_home_terms_baseline.json` | 4 | data | new | supporting |
| `data/id_seam_baseline.json` | 65 | data | both | supporting |
| `data/obpi_pipeline_control_inventory.json` | 9824 | data | prior | core |
| `docs/governance/harbor-ro12-dock-trial-evidence/dock_trial.py` | 337 | code | new | supporting |
| `docs/governance/harbor-ro12-dock-trial-evidence/trial-2026-11-05.json` | 236 | dated record | new | peripheral |
| `docs/governance/harbor-ro12-dock-trial-evidence/o2_mutation_sweep.py` | 592 | code | new | peripheral |
| `docs/governance/harbor-ro12-dock-trial-evidence/o2_red_proofs.py` | 114 | code | new | peripheral |
| `docs/governance/harbor-ro12-dock-trial-evidence/o3_flight.py` | 355 | code | new | peripheral |
| `docs/governance/harbor-ro12-dock-trial-evidence/o3_mutation_sweep.py` | 269 | code | new | peripheral |
| `docs/governance/harbor-ro12-dock-trial-evidence/o4_mutation_sweep.py` | 320 | code | new | peripheral |
| `docs/governance/harbor-ro12-dock-trial-evidence/o2-red-proofs-2026-11-15.json` | 1265 | dated record | new | peripheral |
| `docs/governance/harbor-ro12-dock-trial-evidence/o2-sweep-2026-11-15.json` | 62103 | dated record | new | peripheral |
| `docs/governance/harbor-ro12-dock-trial-evidence/o3-flight-2026-11-19.json` | 652 | dated record | new | peripheral |
| `docs/governance/harbor-ro12-dock-trial-evidence/o3-sweep-2026-11-18.json` | 26019 | dated record | new | peripheral |
| `docs/governance/harbor-ro12-dock-trial-evidence/o4-sweep-2026-11-21.json` | 27265 | dated record | new | peripheral |

## Appendix B. Paths the corpus cites that do not exist at `f37043917`

Each of these is named in the corpus as a path, and none exists in the tree at `f37043917`. Some are old names of moved files, some are files a ruling planned and nobody built, and some appear only in dated records.

| Path | Cited in |
|---|---|
| `.claude/hooks/handoff-resume-gate.py` | `.gzkit/insights/agent-insights.jsonl`, `docs/design/adr/pool/ADR-pool.convergence-moment-cross-family-critic/appendices/A3-codex-verdict-pass2-perforated.txt`, `docs/design/adr/pre-release/ADR-0.36.0-convergence-moment-cross-family-critic/appendices/A3-codex-verdict-pass2-perforated.txt` and 3 more |
| `.claude/plans/.pipeline-active` | `.gzkit/chores/instructions-files-diet/proofs/pipeline-review-2026-09-19/before-SKILL.md.txt`, `.gzkit/chores/instructions-files-diet/proofs/pipeline-review-2026-09-19/candidate-SKILL.md.txt`, `.gzkit/insights/agent-insights.jsonl` and 37 more |
| `.claude/plans/rescue-and-repair-roadmap-2026-05-27.md` | `docs/governance/return-to-health-plan-2026-05-30.md` |
| `.claude/rules/arb.md` | `.gzkit/chores/control-surface-skill-rule-reachability/proofs/reachability-matrix.md`, `.gzkit/skills/ghi-close/SKILL.md`, `docs/design/adr/foundation/ADR-0.0.13-portable-persona-control-surface/EVALUATION_SCORECARD.md` and 5 more |
| `.claude/rules/governance-core.md` | `.gzkit/chores/instructions-files-diet/proofs/CHORE-LOG.md`, `.gzkit/chores/instructions-files-diet/proofs/baseline-2026-04-26.txt`, `.gzkit/chores/instructions-files-diet/proofs/baseline-2026-04-30.txt` and 49 more |
| `.claude/settings.local.json` | `.gzkit/chores/control-surface-permission-consent-drift/CHORE.md`, `.gzkit/chores/control-surface-permission-consent-drift/README.md`, `.gzkit/chores/control-surface-permission-consent-drift/proofs/permission-inventory.md` and 23 more |
| `.claude/worktrees` | `.gzkit/chores/instructions-files-diet/proofs/CHORE-LOG.md`, `.gzkit/chores/instructions-files-diet/proofs/audit-rules-2026-11-08.md`, `.gzkit/insights/agent-insights.jsonl` and 5 more |
| `.gzkit/agents.local.md` | `.gzkit/chores/instructions-files-diet/proofs/CHORE-LOG.md`, `.gzkit/chores/memory-hygiene/CHORE.md`, `.gzkit/insights/agent-insights.jsonl` and 19 more |
| `.gzkit/cache/check-verified.json` | `docs/governance/drydock-taxonomy/sources/gather-F-rnd-ghi-chores-hex.md` |
| `.gzkit/cache/triage` | `.gzkit/insights/agent-insights.jsonl`, `.gzkit/skills/ghi-triage/SKILL.md`, `.gzkit/skills/ghi-triage/scripts/triage.py` and 3 more |
| `.gzkit/canon` | `docs/governance/return-to-health-plan-2026-05-30.md` |
| `.gzkit/design` | `docs/governance/return-to-health-plan-2026-05-30.md` |
| `.gzkit/insights/advisor-failures.jsonl` | `.gzkit/skills/gz-complexity-advisor/SKILL.md`, `docs/design/adr/foundation/ADR-0.0.29-complexity-advisor/ADR-0.0.29-complexity-advisor.md`, `docs/design/adr/foundation/ADR-0.0.29-complexity-advisor/adr-interview.json` and 5 more |
| `.gzkit/locks/obpi/mx-session.lock.json` | `.gzkit/insights/agent-insights.jsonl`, `.gzkit/locks/exchange/20260822T013406Z-mx-session-abandoned.md`, `src/gzkit/commands/mx_cmd.py` |
| `.gzkit/pipeline` | `.gzkit/insights/agent-insights.jsonl`, `docs/design/adr/pool/ADR-pool.investigator-tracing-skill.md`, `docs/design/adr/pre-release/ADR-0.18.0-subagent-driven-pipeline-execution/logs/obpi-audit.jsonl` and 3 more |
| `.gzkit/pipeline-config.json` | `docs/design/adr/pre-release/ADR-0.18.0-subagent-driven-pipeline-execution/logs/obpi-audit.jsonl`, `docs/user/concepts/subagent-pipeline.md`, `src/gzkit/pipeline_runtime.py` |
| `.gzkit/receipts` | `docs/design/adr/foundation/ADR-0.0.32-canonical-surface-packaging/ADR-0.0.32-canonical-surface-packaging.md`, `docs/design/adr/foundation/ADR-0.0.32-canonical-surface-packaging/obpis/OBPI-0.0.32-13-chores-normalization.md`, `docs/design/adr/pool/ADR-pool.canonical-vs-runtime-separation.md` and 6 more |
| `.gzkit/renditions/AGENTS.md/claude.md` | `.gzkit/insights/agent-insights.jsonl`, `docs/design/adr/foundation/ADR-0.0.37-constitutional-invariant-composition/obpis/OBPI-0.0.37-22-committed-rendition-store-deterministic-playback.md`, `docs/design/adr/foundation/ADR-0.0.72-meta-governance-coherence/obpis/OBPI-0.0.72-03-insight-record-reconcile.md` and 1 more |
| `.gzkit/work` | `docs/governance/build-to-1.0-campaign-2026-06-10.md`, `docs/governance/return-to-health-plan-2026-05-30.md` |
| `artifacts/receipts/arb-pair` | `src/gzkit/cli/parser_wp.py` |
| `artifacts/receipts/archive` | `.gzkit/skills/gz-arb/SKILL.md`, `docs/governance/drydock-taxonomy/sources/gather-F-rnd-ghi-chores-hex.md`, `docs/user/manpages/arb-archive.md` and 5 more |
| `artifacts/reports/ghi-517-cross-analyst-reconciliation.md` | `docs/design/adr/foundation/ADR-0.0.63-closeout-ceremony-runtime-engine-parity/ADR-0.0.63-closeout-ceremony-runtime-engine-parity.md`, `docs/design/adr/pool/ADR-pool.adr-promote-force-bypass-attestation.md`, `docs/design/adr/pool/ADR-pool.closeout-ceremony-runtime-engine-parity.md` and 5 more |
| `config/governance_manifest.json` | `docs/design/adr/pre-release/ADR-0.3.0-airlineops-canon-reconciliation/audit/proofs/docs.txt`, `docs/design/adr/pre-release/ADR-0.4.0-skill-capability-mirroring/audit/proofs/docs.txt`, `docs/design/adr/pre-release/ADR-0.5.0-skill-lifecycle-governance/audit/proofs/docs.txt` and 5 more |
| `config/opsdev/chores.json` | `docs/design/adr/pool/ADR-pool.chores-system-maturity-absorption.md`, `docs/design/adr/pool/ADR-pool.config-schema-settings-absorption.md`, `docs/governance/GovZero/governance-registry-design.md` |
| `config/settings.json` | `docs/design/adr/pre-release/ADR-0.39.0-gzkit-internal-config-surface/ADR-0.39.0-config-surface-interview.json`, `docs/design/adr/pre-release/ADR-0.39.0-gzkit-internal-config-surface/ADR-0.39.0-gzkit-internal-config-surface.md`, `docs/design/adr/pre-release/ADR-0.39.0-gzkit-internal-config-surface/obpis/OBPI-0.39.0-01-entry-point-and-key-grammar.md` and 2 more |
| `data/constitutional_invariant.json` | `docs/governance/attested-req-subject-retirement.md` |
| `data/positions.json` | `docs/rnd/conceptual-model.md`, `docs/rnd/conceptual-model/review.md` |
| `data/release_pressure.json` | `docs/governance/harbor-pilotage-candidate-2026-10-15.md` |
| `data/requirements_catalog.json` | `docs/governance/drydock-taxonomy.md`, `docs/governance/harbor-pilotage-candidate-2026-10-15.md` |
| `docs/adr` | `docs/design/adr/pool/ADR-pool.gz-architecture-review-skill.md`, `docs/design/adr/pre-release/ADR-0.1.0-enforced-governance-foundation/ADR-0.1.0-enforced-governance-foundation.md`, `docs/design/adr/pre-release/ADR-0.1.0-enforced-governance-foundation/obpis/OBPI-0.1.0-09-ledger-writer-hook.md` and 7 more |
| `docs/audit` | `docs/design/adr/pre-release/ADR-0.1.0-enforced-governance-foundation/ADR-0.1.0-enforced-governance-foundation.md`, `docs/design/adr/pre-release/ADR-0.1.0-enforced-governance-foundation/obpis/OBPI-0.1.0-09-ledger-writer-hook.md`, `docs/design/prd/PRD-GZKIT-1.0.0.md` and 1 more |
| `docs/briefs` | `docs/design/adr/pre-release/ADR-0.1.0-enforced-governance-foundation/ADR-0.1.0-enforced-governance-foundation.md`, `docs/design/adr/pre-release/ADR-0.1.0-enforced-governance-foundation/obpis/OBPI-0.1.0-09-ledger-writer-hook.md`, `docs/design/prd/PRD-GZKIT-1.0.0.md` and 1 more |
| `docs/design/audit` | `docs/governance/GovZero/adr-obpi-ghi-audit-linkage.md`, `docs/governance/GovZero/audits/governance-harmonization-2026-01-11.md`, `docs/rnd/conceptual-model/sources/prompt-audit-2026-11-25-proposed.diff` and 1 more |
| `docs/design/briefs/adr-X.Y.x` | `docs/governance/GovZero/adr-obpi-ghi-audit-linkage.md` |
| `docs/design/domain` | `docs/design/adr/pool/ADR-pool.ddd-domain-cascade.md`, `docs/rnd/ddd-discipline.md`, `docs/rnd/design-amendment.md` |
| `docs/design/domain/glossary.md` | `docs/design/adr/pool/ADR-pool.ddd-domain-cascade.md`, `docs/rnd/design-amendment.md` |
| `docs/design/obpis` | `docs/design/adr/meta/README.md`, `docs/design/lodestar/project-structure.md`, `docs/proposals/REPORT-airlineops-govzero-mining-2026-02-15.md` and 3 more |
| `docs/di/DI-027-di-revision-taxonomy.md` | `docs/rnd/repair-work-organization.md` |
| `docs/evals/control-plane-cut-baseline-2026-10-16.md` | `docs/governance/harbor-ro1-cut-measurement.md` |
| `docs/evals/three-pillars` | `.gzkit/chores/control-surface-rule-conflicts/proofs/archive/2026-09-19/summary.md`, `.gzkit/insights/agent-insights.jsonl`, `data/ruff_baseline.json` and 6 more |
| `docs/governance/ADR_DISPOSITION_RUBRIC.md` | `docs/governance/GovZero/audits/governance-harmonization-2026-01-11.md` |
| `docs/governance/GOVERNANCE_AND_AGENT_TOOLING_INDEX.md` | `docs/governance/GovZero/adr-obpi-ghi-audit-linkage.md`, `docs/governance/GovZero/audits/governance-harmonization-2026-01-11.md` |
| `docs/governance/agents-md-map-doctrine.md` | a reader manifest only (the path spelled in prose) |
| `docs/governance/canon-foundation-design-2026-05-31.md` | a reader manifest only (the path spelled in prose) |
| `docs/governance/get-out-of-jail-plan-2026-05-23.md` | `.gzkit/insights/agent-insights.jsonl`, `docs/governance/return-to-health-plan-2026-05-30.md` |
| `docs/governance/harbor-contract.md` | `docs/user/manpages/mx-enter.md`, `docs/user/manpages/mx-rts-new.md` |
| `docs/governance/index.md` | `docs/governance/GovZero/audits/governance-harmonization-2026-01-11.md` |
| `docs/governance/token-block-discipline.md` | a reader manifest only (the path spelled in prose) |
| `docs/project/backlog-governance-model.md` | `.gzkit/insights/agent-insights.jsonl`, `docs/governance/ieee/README.md`, `docs/governance/ieee/design-pivot-session-2026-09-25.md` and 1 more |
| `docs/project/backlog-method.md` | `docs/governance/ieee/README.md`, `docs/governance/ieee/design-pivot-session-2026-09-25.md`, `docs/rnd/four-records/sources/fdau-backlog-model.md` |
| `docs/proposals/REPORT` | `.gzkit/skills/airlineops-parity-scan/SKILL.md`, `docs/design/adr/foundation/ADR-0.0.9-state-doctrine-source-of-truth/audit/proofs/state-json.txt`, `docs/design/adr/pre-release/ADR-0.11.0-airlineops-obpi-completion-pipeline-parity/obpis/OBPI-0.11.0-01-obpi-transaction-contract-and-scope-isolation.md` and 16 more |
| `docs/requirements.txt` | `docs/governance/harbor-pilotage-candidate-2026-10-15.md` |
| `docs/superpowers-backplane/governance.md` | `.gzkit/insights/agent-insights.jsonl`, `docs/governance/ieee/requirements-model.md`, `docs/rnd/conceptual-model.md` and 2 more |
| `docs/user/charter.md` | a reader manifest only (the path spelled in prose) |
| `docs/user/commands/obpi.md` | `docs/design/adr/foundation/ADR-0.0.14-deterministic-obpi-commands/ADR-0.0.14-deterministic-obpi-commands.md`, `docs/design/adr/foundation/ADR-0.0.14-deterministic-obpi-commands/obpis/OBPI-0.0.14-01-obpi-lock-command.md`, `docs/design/adr/foundation/ADR-0.0.14-deterministic-obpi-commands/obpis/OBPI-0.0.14-02-obpi-complete-command.md` |
| `docs/user/operator_runbook.md` | `.gzkit/chores/control-surface-skill-rule-reachability/proofs/reachability-matrix.md`, `docs/governance/GovZero/gate5-architecture.md`, `docs/governance/drydock-taxonomy/sources/gather-F-rnd-ghi-chores-hex.md` and 2 more |
| `docs/user/sources/RFC-GZKIT-FOUNDATION-airlineops.md` | a reader manifest only (the path spelled in prose) |
| `docs/user/sources/govzero-release-doctrine-airlineops.md` | a reader manifest only (the path spelled in prose) |
| `scripts/mx.py` | `.gzkit/chores/coverage-40pct/proofs/CHORE-LOG.md`, `.gzkit/chores/pep257-docstring-compliance/proofs/CHORE-LOG.md`, `.gzkit/chores/pep257-docstring-compliance/proofs/interrogate-report.txt` and 7 more |
| `scripts/quality.py` | `.gzkit/chores/coverage-40pct/proofs/CHORE-LOG.md`, `.gzkit/chores/pep257-docstring-compliance/proofs/CHORE-LOG.md`, `.gzkit/chores/pep257-docstring-compliance/proofs/interrogate-report.txt` and 12 more |
| `scripts/radar.py` | `.gzkit/chores/competitor-radar-currency/CHORE.md`, `.gzkit/chores/competitor-radar-currency/acceptance.json`, `.gzkit/skills/gz-competitor-radar/SKILL.md` and 5 more |
| `scripts/routing.py` | `.gzkit/chores/coverage-40pct/proofs/CHORE-LOG.md`, `.gzkit/chores/pep257-docstring-compliance/proofs/CHORE-LOG.md`, `.gzkit/chores/pep257-docstring-compliance/proofs/interrogate-report.txt` and 11 more |
| `src/airlineops/governance/wo_model.py` | `docs/rnd/repair-work-organization.md` |
| `src/tmp_ru5yje` | `docs/governance/harbor-pilotage-candidate-2026-10-15.md` |
| `tests/fakes` | `.gzkit/chores/instructions-files-diet/proofs/rules-validity-A-2026-11-08.md`, `.gzkit/insights/agent-insights.jsonl`, `docs/design/adr/foundation/ADR-0.0.3-hexagonal-architecture-tune-up/ADR-0.0.3-hexagonal-architecture-tune-up.md` and 11 more |
| `tests/fixtures/advisor` | `docs/design/adr/foundation/ADR-0.0.29-complexity-advisor/logs/obpi-audit.jsonl`, `docs/design/adr/foundation/ADR-0.0.29-complexity-advisor/obpis/OBPI-0.0.29-08-verdict-proof-binding.md`, `docs/design/adr/foundation/ADR-0.0.37-constitutional-invariant-composition/audit/proofs/gates.txt` and 9 more |
| `tests/governance/test_handoff_chaining.py` | `docs/governance/GovZero/handoff-chaining.md` |
| `tests/test_adr_status.py` | `src/gzkit/governance/trust_audits/release.py` |
| `tests/test_doctest_examples.py` | `docs/governance/return-to-health-plan-2026-05-30.md` |
| `tests/test_obpi_complete_ln_producer.py` | `docs/design/adr/foundation/ADR-0.0.69-channels-first-closeout-proof/obpis/OBPI-0.0.69-04-retire-ln-closeout-proof-binding-surface.md`, `docs/design/restore-health-convergence-roadmap.md` |
| `covered paths: 725; cited paths: 1113` | a reader manifest only (the path spelled in prose) |

## Appendix C. Files the corpus cites only in passing

The readers met these paths in the corpus and did not read them, because they bear on the work structure only as evidence or as neighbours: tests, baselines, chores, hooks, evals and other governance surfaces. They are listed so that nothing behind this record is hidden. Each is in the tree at `f37043917`; a trailing `/` marks a folder.

- **`.claude/agents`** (1): `.claude/agents/`
- **`.claude/hooks`** (5): `.claude/hooks/`, `.claude/hooks/ghi-triage-chat-silence.py`, `.claude/hooks/post-edit-ruff.py`, `.claude/hooks/prefer-lsp.py`, `.claude/hooks/verifier-pipe-gate.py`
- **`.claude/personas`** (1): `.claude/personas/`
- **`.claude/plans`** (2): `.claude/plans/`, `.claude/plans/.plan-audit-receipt.json`
- **`.claude/rules`** (12): `.claude/rules/`, `.claude/rules/adr-audit.md`, `.claude/rules/agent-failure-modes.md`, `.claude/rules/agents-md-map-doctrine.md`, `.claude/rules/cli.md`, `.claude/rules/cross-platform.md`, `.claude/rules/gate5-runbook-code-covenant.md`, `.claude/rules/model-selection.md`, `.claude/rules/mx-mode.md`, `.claude/rules/pythonic.md`, `.claude/rules/skill-authoring.md`, `.claude/rules/tests.md`
- **`.claude/settings.json`** (1): `.claude/settings.json`
- **`.claude/skills`** (3): `.claude/skills/`, `.claude/skills/gz-obpi-pipeline/SKILL.md`, `.claude/skills/gz-plan-audit/SKILL.md`
- **`.gzkit/README.md`** (1): `.gzkit/README.md`
- **`.gzkit/chores`** (19): `.gzkit/chores/`, `.gzkit/chores/README.md`, `.gzkit/chores/control-surface-skill-rule-reachability/proofs/reachability-matrix.md`, `.gzkit/chores/control-surface-validator-reachability/check_reachability.py`, `.gzkit/chores/ghi-cross-reference-staleness/`, `.gzkit/chores/ghi-cross-reference-staleness/check_cross_reference_staleness.py`, `.gzkit/chores/instructions-files-diet/`, `.gzkit/chores/instructions-files-diet/CHORE.md`, `.gzkit/chores/instructions-files-diet/proofs/`, `.gzkit/chores/ledger-vocabulary-inertness/check_ledger_inertness.py`, `.gzkit/chores/memory-hygiene/CHORE.md`, `.gzkit/chores/module-sloc-cap-radon/check_module_size.py`, `.gzkit/chores/owasp-top10-2025-scan/`, `.gzkit/chores/registry.json`, `.gzkit/chores/skill-trigger-testing/acceptance.json`, `.gzkit/chores/skill-trigger-testing/proofs/routing-2026-10-17-report.md`, `.gzkit/chores/test-consolidation-subtest-sweep/CHORE.md`, `.gzkit/chores/waiver-ratchet-drawdown/`, `.gzkit/chores/waiver-ratchet-drawdown/CHORE.md`
- **`.gzkit/corpus`** (1): `.gzkit/corpus/AGENTS.md.jsonl`
- **`.gzkit/governance`** (3): `.gzkit/governance/`, `.gzkit/governance/knowledge/index.md`, `.gzkit/governance/knowledge/trust-doctrine.md`
- **`.gzkit/gzkit-companion-adr-prompt.md`** (1): `.gzkit/gzkit-companion-adr-prompt.md`
- **`.gzkit/hooks`** (2): `.gzkit/hooks/pre-commit-complexity-advisor`, `.gzkit/hooks/prepare-commit-msg-task-trailers`
- **`.gzkit/insights`** (1): `.gzkit/insights/agent-insights.jsonl`
- **`.gzkit/invariants`** (1): `.gzkit/invariants/`
- **`.gzkit/lessons`** (1): `.gzkit/lessons/`
- **`.gzkit/locks`** (2): `.gzkit/locks/`, `.gzkit/locks/exchange/`
- **`.gzkit/ownership`** (1): `.gzkit/ownership/`
- **`.gzkit/prompts`** (1): `.gzkit/prompts/`
- **`.gzkit/renditions`** (2): `.gzkit/renditions/AGENTS.md/`, `.gzkit/renditions/AGENTS.md/root.retention.json`
- **`.gzkit/schemas`** (3): `.gzkit/schemas/`, `.gzkit/schemas/rule.schema.json`, `.gzkit/schemas/skill.schema.json`
- **`.gzkit/templates`** (3): `.gzkit/templates/`, `.gzkit/templates/agents.md`, `.gzkit/templates/changelog.md`
- **`CLAUDE.md`** (1): `CLAUDE.md`
- **`artifacts/justify`** (1): `artifacts/justify/`
- **`artifacts/receipts`** (2): `artifacts/receipts/`, `artifacts/receipts/frontmatter-coherence/`
- **`artifacts/reports`** (2): `artifacts/reports/competitor-radar/`, `artifacts/reports/competitor-radar/scans/2026-10.json`
- **`config/doc-coverage.json`** (1): `config/doc-coverage.json`
- **`config/eval_thresholds.json`** (1): `config/eval_thresholds.json`
- **`data/adversarial_validation_grandfather.json`** (1): `data/adversarial_validation_grandfather.json`
- **`data/advisory_scorecard_grandfather.json`** (1): `data/advisory_scorecard_grandfather.json`
- **`data/advisory_scorecard_identities.json`** (1): `data/advisory_scorecard_identities.json`
- **`data/agents_md_survival_declaration.json`** (1): `data/agents_md_survival_declaration.json`
- **`data/astral_discipline_baseline.json`** (1): `data/astral_discipline_baseline.json`
- **`data/astral_exceptions.json`** (1): `data/astral_exceptions.json`
- **`data/behave_coverage_waivers.json`** (1): `data/behave_coverage_waivers.json`
- **`data/check_scope_membership.json`** (1): `data/check_scope_membership.json`
- **`data/cognitive_complexity_baseline.json`** (1): `data/cognitive_complexity_baseline.json`
- **`data/config_registry.json`** (1): `data/config_registry.json`
- **`data/distribution_baseline_manifest.json`** (1): `data/distribution_baseline_manifest.json`
- **`data/eval`** (1): `data/eval/`
- **`data/eval_feedback_thresholds.json`** (1): `data/eval_feedback_thresholds.json`
- **`data/exemplar_corpus.json`** (1): `data/exemplar_corpus.json`
- **`data/frontier_model_cards.json`** (1): `data/frontier_model_cards.json`
- **`data/guard_canaries.json`** (1): `data/guard_canaries.json`
- **`data/guard_canary_grandfather.json`** (1): `data/guard_canary_grandfather.json`
- **`data/hexagon_dependency_baseline.json`** (1): `data/hexagon_dependency_baseline.json`
- **`data/hexagon_test_baseline.json`** (1): `data/hexagon_test_baseline.json`
- **`data/historical_self_close_waivers.json`** (1): `data/historical_self_close_waivers.json`
- **`data/mandated_tier1_dispatch.json`** (1): `data/mandated_tier1_dispatch.json`
- **`data/mechanical_witness_grandfather.json`** (1): `data/mechanical_witness_grandfather.json`
- **`data/module_size_grandfather.json`** (1): `data/module_size_grandfather.json`
- **`data/release_tag_reachability_grandfather.json`** (1): `data/release_tag_reachability_grandfather.json`
- **`data/req_kind_grandfathering.json`** (1): `data/req_kind_grandfathering.json`
- **`data/ruff_baseline.json`** (1): `data/ruff_baseline.json`
- **`data/schemas`** (1): `data/schemas/`
- **`data/security_surfaces.json`** (1): `data/security_surfaces.json`
- **`data/sensitivity_floor_grandfather.json`** (1): `data/sensitivity_floor_grandfather.json`
- **`data/surface_weight_floor.json`** (1): `data/surface_weight_floor.json`
- **`data/tautological_test_baseline.json`** (1): `data/tautological_test_baseline.json`
- **`data/tautological_test_waivers.json`** (1): `data/tautological_test_waivers.json`
- **`data/transcribed_count_surfaces.json`** (1): `data/transcribed_count_surfaces.json`
- **`data/ty_strictness.json`** (1): `data/ty_strictness.json`
- **`data/unit_collection_floor.json`** (1): `data/unit_collection_floor.json`
- **`data/validator_reachability_grandfather.json`** (1): `data/validator_reachability_grandfather.json`
- **`data/vendor-manifest.json`** (1): `data/vendor-manifest.json`
- **`data/waiver_identity_baseline.json`** (1): `data/waiver_identity_baseline.json`
- **`data/waiver_ratchet_registry.json`** (1): `data/waiver_ratchet_registry.json`
- **`docs/AGENTS.md`** (1): `docs/AGENTS.md`
- **`docs/design`** (7): `docs/design/`, `docs/design/briefs/SPEC-session-handoff-picture.md`, `docs/design/cli-architecture-analysis.md`, `docs/design/cli-standards-v3.md`, `docs/design/constitutions/`, `docs/design/prd/`, `docs/design/research-persona-selection-agent-identity.md`
- **`docs/evals`** (6): `docs/evals/`, `docs/evals/compression-sweep-2026-09-24.md`, `docs/evals/gzkit-campaign-architecture-review-2026-08-17.md`, `docs/evals/test-suite-integrity-audit-2026-09-24.md`, `docs/evals/three-pillars-corrective-delivery-2026-09-19.md`, `docs/evals/three-pillars-remedy-2026-09-19/corpus.json`
- **`docs/examples`** (4): `docs/examples/gzkit-readiness-assessment.md`, `docs/examples/presentations/index.md`, `docs/examples/templates/prd-template.md`, `docs/examples/tutorial-rhea-bootstrap.md`
- **`docs/flighttest`** (2): `docs/flighttest/README.md`, `docs/flighttest/manifest.md`
- **`docs/governance`** (43): `docs/governance/`, `docs/governance/AGENTS.md`, `docs/governance/GovZero/`, `docs/governance/GovZero/releases/`, `docs/governance/agent-control-surface-rendering-substrate.md`, `docs/governance/agents-md-doctrine.md`, `docs/governance/airlock-in-constellation-2026-06-30.md`, `docs/governance/airlock-in-hatch-2026-07-07.md`, `docs/governance/arb-middleware.md`, `docs/governance/capability-control-review-2026-09-12.md`, `docs/governance/complexity/`, `docs/governance/complexity/AGENTS.md`, `docs/governance/complexity/distilled-characteristics-2026-10-22.md`, `docs/governance/config-derivation-census-2026-09-20.md`, `docs/governance/config-surface-design-2026-09-20.md`, `docs/governance/context-audit-2026-09-12/root-doctrine.md`, `docs/governance/context-phase-review-2026-10-04-evidence/README.md`, `docs/governance/distribution_invariant_catalog.md`, `docs/governance/enforcement-claim-nc-audit-2026-07-18.md`, `docs/governance/external-proving-ground-note-2026-06-24.md`, `docs/governance/f1-family-share-2026-09-20-evidence/measure.py`, `docs/governance/f1-family-share-measurement-2026-09-20.md`, `docs/governance/gpt-tuning.md`, `docs/governance/harbor-ro12-dock-trial-evidence/`, `docs/governance/harness-engineering-appraisal.md`, `docs/governance/harness-loop-engineering-strategy-note-2026-06-23.md`, `docs/governance/health-audit-2026-09-12.md`, `docs/governance/hexagonal-architecture.md`, `docs/governance/historical-self-close-waivers.md`, `docs/governance/instructions-files-budget-history.md`, `docs/governance/okf-cms-knowledge-structure-note-2026-06-23.md`, `docs/governance/ontology-ownership-plane-doctrine.md`, `docs/governance/opus-tuning.md`, `docs/governance/prior-art-scaffold-firewall-2026-06-14.md`, `docs/governance/reckoning-2026-09-20-evidence/reckon.py`, `docs/governance/research_sources/asd-ste100-issue-9.md`, `docs/governance/ro9-tranche7-red-sweep-2026-10-29-evidence/README.md`, `docs/governance/rule-version-history.md`, `docs/governance/rules-tools-audits-refactors-alignment.md`, `docs/governance/security-sensitivity-rationale.md`, `docs/governance/ultraplan-brief.md`, `docs/governance/untrusted-content.md`, `docs/governance/vocabulary-config-first-exorcism-GHI-615.md`
- **`docs/user`** (9): `docs/user/manpages/`, `docs/user/manpages/content.md`, `docs/user/manpages/covers.md`, `docs/user/manpages/index.md`, `docs/user/manpages/init.md`, `docs/user/manpages/validate.md`, `docs/user/reference/`, `docs/user/reference/agent-input-disciplines.md`, `docs/user/skills/`
- **`features/agent_sync.feature`** (1): `features/agent_sync.feature`
- **`features/distribution_invariant.feature`** (1): `features/distribution_invariant.feature`
- **`features/gates.feature`** (1): `features/gates.feature`
- **`features/init.feature`** (1): `features/init.feature`
- **`features/insights_remember.feature`** (1): `features/insights_remember.feature`
- **`features/mx_renew.feature`** (1): `features/mx_renew.feature`
- **`features/steps`** (3): `features/steps/acceptance_recovery_steps.py`, `features/steps/distribution_invariant_steps.py`, `features/steps/gz_steps.py`
- **`features/subagent_pipeline.feature`** (1): `features/subagent_pipeline.feature`
- **`features/validate_distribution.feature`** (1): `features/validate_distribution.feature`
- **`features/work_packages.feature`** (1): `features/work_packages.feature`
- **`scripts/check_proof_freshness.py`** (1): `scripts/check_proof_freshness.py`
- **`scripts/profile_unittest_modules.py`** (1): `scripts/profile_unittest_modules.py`
- **`scripts/session_orientation.py`** (1): `scripts/session_orientation.py`
- **`scripts/settings_local_backup.py`** (1): `scripts/settings_local_backup.py`
- **`tests/AGENTS.md`** (1): `tests/AGENTS.md`
- **`tests/__init__.py`** (1): `tests/__init__.py`
- **`tests/adr`** (1): `tests/adr/test_state_doctrine.py`
- **`tests/arb`** (4): `tests/arb/test_ruff_reporter.py`, `tests/arb/test_schemas.py`, `tests/arb/test_typecheck_scope_lockstep.py`, `tests/arb/test_unittest_runner_lockstep.py`
- **`tests/cli`** (6): `tests/cli/test_attestor_default.py`, `tests/cli/test_help_path_imports.py`, `tests/cli/test_lazy_exports_declared.py`, `tests/cli/test_retired_id_forms_in_help.py`, `tests/cli/test_validate_dispatch_consistency.py`, `tests/cli/test_validate_sensitivity_flag.py`
- **`tests/commands`** (33): `tests/commands/`, `tests/commands/test_brief_reconcile.py`, `tests/commands/test_common_fixtures.py`, `tests/commands/test_content_help_routes.py`, `tests/commands/test_content_retire.py`, `tests/commands/test_foundation_kind_closed.py`, `tests/commands/test_git_sync_flag_statement.py`, `tests/commands/test_id_seam_cli_driven.py`, `tests/commands/test_init.py`, `tests/commands/test_init_repair_announces_writes.py`, `tests/commands/test_init_update.py`, `tests/commands/test_insights_recurrence.py`, `tests/commands/test_mx_enter.py`, `tests/commands/test_mx_renew.py`, `tests/commands/test_obpi_audit_cmd.py`, `tests/commands/test_obpi_complete.py`, `tests/commands/test_specify.py`, `tests/commands/test_state.py`, `tests/commands/test_status.py`, `tests/commands/test_validate.py`, `tests/commands/test_wp.py`, `tests/commands/test_wp_acceptance.py`, `tests/commands/test_wp_airlock.py`, `tests/commands/test_wp_discrepancy.py`, `tests/commands/test_wp_entry.py`, `tests/commands/test_wp_fence.py`, `tests/commands/test_wp_inspect.py`, `tests/commands/test_wp_order.py`, `tests/commands/test_wp_req.py`, `tests/commands/test_wp_run.py`, `tests/commands/test_wp_runs.py`, `tests/commands/test_wp_tag.py`, `tests/commands/test_wp_withdraw_legacy.py`
- **`tests/complexity`** (1): `tests/complexity/test_citation.py`
- **`tests/core`** (1): `tests/core/domain/test_identifiers.py`
- **`tests/eval`** (1): `tests/eval/test_datasets.py`
- **`tests/governance`** (26): `tests/governance/`, `tests/governance/test_active_campaign_registry.py`, `tests/governance/test_adr_status_index.py`, `tests/governance/test_advances_decorator.py`, `tests/governance/test_audit_hexagon_tests.py`, `tests/governance/test_audit_instructions_files_budget.py`, `tests/governance/test_catalog.py`, `tests/governance/test_catalog_edges.py`, `tests/governance/test_catalog_forward_rule.py`, `tests/governance/test_ceremony_ln_consumption.py`, `tests/governance/test_check_scope_parity.py`, `tests/governance/test_chore_readme_class_contract.py`, `tests/governance/test_chore_rung_conformance.py`, `tests/governance/test_guard_canaries.py`, `tests/governance/test_handoff_archive.py`, `tests/governance/test_handoff_validation.py`, `tests/governance/test_id_seam_audit.py`, `tests/governance/test_identifier_kinds_audit.py`, `tests/governance/test_invariant_witness.py`, `tests/governance/test_one_home_terms_audit.py`, `tests/governance/test_path_separator_portability.py`, `tests/governance/test_pipeline_procedure_render.py`, `tests/governance/test_rendition_floor_coherence.py`, `tests/governance/test_security_surfaces_registry.py`, `tests/governance/test_skill_self_close_drift.py`, `tests/governance/test_subprocess_errors_replace.py`
- **`tests/hooks`** (2): `tests/hooks/test_mx_awareness.py`, `tests/hooks/test_stop_turn_feedback.py`
- **`tests/mx`** (6): `tests/mx/`, `tests/mx/held.py`, `tests/mx/test_alarms.py`, `tests/mx/test_check_step_checkpoint_seam.py`, `tests/mx/test_contract_pin.py`, `tests/mx/test_precommit_checkpoint_surface.py`
- **`tests/policy`** (4): `tests/policy/test_env_usage.py`, `tests/policy/test_executable_resolution.py`, `tests/policy/test_import_boundaries.py`, `tests/policy/test_ruff_runtime_annotations.py`
- **`tests/scripts`** (1): `tests/scripts/test_session_orientation.py`
- **`tests/test_adr_eval_dispatch.py`** (1): `tests/test_adr_eval_dispatch.py`
- **`tests/test_catalog_ledger.py`** (1): `tests/test_catalog_ledger.py`
- **`tests/test_catalog_req_record_ids.py`** (1): `tests/test_catalog_req_record_ids.py`
- **`tests/test_cli_parser.py`** (1): `tests/test_cli_parser.py`
- **`tests/test_closeout_pipeline.py`** (1): `tests/test_closeout_pipeline.py`
- **`tests/test_dispatch_stamp.py`** (1): `tests/test_dispatch_stamp.py`
- **`tests/test_handoff_cli.py`** (1): `tests/test_handoff_cli.py`
- **`tests/test_hooks.py`** (1): `tests/test_hooks.py`
- **`tests/test_id_resolver.py`** (1): `tests/test_id_resolver.py`
- **`tests/test_id_seam_adr_readers.py`** (1): `tests/test_id_seam_adr_readers.py`
- **`tests/test_id_seam_compose.py`** (1): `tests/test_id_seam_compose.py`
- **`tests/test_id_seam_grammar.py`** (1): `tests/test_id_seam_grammar.py`
- **`tests/test_id_seam_obpi_drivers.py`** (1): `tests/test_id_seam_obpi_drivers.py`
- **`tests/test_id_seam_obpi_readers.py`** (1): `tests/test_id_seam_obpi_readers.py`
- **`tests/test_id_seam_readers_driven.py`** (1): `tests/test_id_seam_readers_driven.py`
- **`tests/test_id_seam_req_task_drivers.py`** (1): `tests/test_id_seam_req_task_drivers.py`
- **`tests/test_id_seam_req_task_readers.py`** (1): `tests/test_id_seam_req_task_readers.py`
- **`tests/test_ledger_transaction_boundary.py`** (1): `tests/test_ledger_transaction_boundary.py`
- **`tests/test_obpi_complete_cmd.py`** (1): `tests/test_obpi_complete_cmd.py`
- **`tests/test_order_ledger_landed.py`** (1): `tests/test_order_ledger_landed.py`
- **`tests/test_package_reidentification.py`** (1): `tests/test_package_reidentification.py`
- **`tests/test_pipeline_dispatch.py`** (1): `tests/test_pipeline_dispatch.py`
- **`tests/test_pipeline_position.py`** (1): `tests/test_pipeline_position.py`
- **`tests/test_pipeline_procedure.py`** (1): `tests/test_pipeline_procedure.py`
- **`tests/test_plan_command.py`** (1): `tests/test_plan_command.py`
- **`tests/test_schemas.py`** (1): `tests/test_schemas.py`
- **`tests/test_skills.py`** (1): `tests/test_skills.py`
- **`tests/test_stale_marker_rule.py`** (1): `tests/test_stale_marker_rule.py`
- **`tests/test_stop_hold.py`** (1): `tests/test_stop_hold.py`
- **`tests/test_stop_record.py`** (1): `tests/test_stop_record.py`
- **`tests/test_stop_resolution.py`** (1): `tests/test_stop_resolution.py`
- **`tests/test_supply_chain_audit.py`** (1): `tests/test_supply_chain_audit.py`
- **`tests/test_sync.py`** (1): `tests/test_sync.py`
- **`tests/test_tasks.py`** (1): `tests/test_tasks.py`
- **`tests/test_triangle.py`** (1): `tests/test_triangle.py`
- **`tests/test_version_sync.py`** (1): `tests/test_version_sync.py`
