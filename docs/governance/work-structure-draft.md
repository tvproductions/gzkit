<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# The drydock work structure — full articulation (REVIEW DRAFT 1)

**Status: review draft, 2026-12-12, not canon.** Drafted by the agent at the operator's direction (*"I want a full articulation, a full expansion, a full definition, a full scoping, structuring in a table with definitions. I want that entire work structure, organization structure, transformation written out"*; *"I want this locked down, I want it locked down tight"*). It defines nothing on its own: the one home of this taxonomy is [the requirements model § 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) (W14), and once the operator and the agent agree this articulation is right, it lands there and this draft is removed. Until then it is uncommitted.

**How it was built.** Five first-hand reads on 2026-12-12, each citing file and line: the taxonomy walk (`drydock-taxonomy.md`, `drydock-w35-amendment.md`), the drydock contract (`harbor-pilotage-candidate-2026-10-15.md`), the package specifications (`harbor-ro2`, `ro3`, `ro4`, `ro5`, `ro11`, `ro12`, `ro13`, `ro14`), the R&D records (`docs/rnd/conceptual-model.md`, `four-records.md`, `repair-work-organization.md`, `contractor-kit.md`, `hexagonal-specification.md`), and the code and data at `7dd708bac`. The agent read the requirements model in full and checked a sample of the readers' claims against the files. **Not read:** most of the contract's closed passage log, about half of the contractor kit's numbered rulings, and the parts of `hexagonal-specification.md` outside its domain decisions.

**Citation keys.** RM `docs/governance/ieee/requirements-model.md` · TX `docs/governance/drydock-taxonomy.md` · AM `docs/governance/drydock-w35-amendment.md` · C the drydock contract · ro*N* `docs/governance/harbor-ro<N>-*.md` · CM `docs/rnd/conceptual-model.md` · FR `docs/rnd/four-records.md` · RWO `docs/rnd/repair-work-organization.md` · CK `docs/rnd/contractor-kit.md` · HX `docs/rnd/hexagonal-specification.md`. W*n* is a ruling of the taxonomy walk; its question, options and the operator's verbatim words are in TX.

---

## Part 1 — The frame

### 1.1 What the structure answers

| Question | Answered by | Layer | Source |
|---|---|---|---|
| Why does the product exist? | the PRD: functional requirements `FR-nnn` and the § 7 quality attributes | 1 | RM:28 |
| What must be true? | the **catalog**: family → capability → outcome → REQ | 1 | RM:465-468 |
| Which choice was made, and why? | the **ADR**, one decision, a peer of the catalog, never its parent | 1 | RM:47, 469-471 |
| What work is done, grouped how, under whose authority? | the **work levels**: epic, story, order, action, on two sides, construction and repair | 1 | RM:343-351, 406-415 |
| What must hold again after a failure? | the **FIX**, answering one GitHub issue | 1 | RM:33, 424-428 |
| What ships, in which version? | the **Release Package** and the ledger's release record | 1 and 2 | RM:43, 472-473 |
| What happened? | the **ledger**: every state move, freeze, proof, Gate 5, release | 2 | RM:44, 59-63 |
| Where does everything stand? | **views** composed from the two above, never edited (backlog board, `gz status`, the work package log) | 3 | RM:45, 62-63 |

Two rules hold across every record: **no record carries its own lifecycle state, and no REQ carries its own proof**. Both live only in the ledger (RM:65-66, decisions 3 and 4). **A child names its parent in a field, never by the spelling of its code** (W3; RM:74-75, 466-467).

### 1.2 The work levels (canon form)

The operator, 2026-11-03: *"the table needs to kept and associated as canon - it captures the design very well"* (RM:343-344).

| Work level | Construction | Repair | Succeeds | Decides | Who | Closed by |
|---|---|---|---|---|---|---|
| **Epic** | Feature package `FP-` | Return to service package `RTS-` | nothing (new) | why, and the measure of success: value delivered, or seaworthiness | Operator | FP: the value attestation. RTS: the operator's return-to-service words. Each a named act, never Gate 5 (W32, W36); [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| **Story** | Work package `WP-` | Repair package `RP-` | the mADR | the cohesive grouping of orders; scope and footprint; initiation | Operator | the operator's separate act, no Gate 5 decision; a repair package on a read of its orders' final inspections and Gate 5s (W36, W85); [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| **Order** | Work order `WO-` | Repair order `RO-` | the OBPI | the binding of REQs (or FIXes) to tasks, and their order; the order freeze; inspection and buy-back; **Gate 5** | Coordinator, inspector, operator | Gate 5: proceed, redirect, pause or terminate. A *line* repair order closes on the independent reviewer's confirmation instead (W36, W79); [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| **Action** | Task `TASK-` | Task `TASK-` | the TASK | one recorded action, its measure, its (V) mark | Craftsman | one commit with its `Task:` trailer; nothing sits below the task (W37); [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |

Sources: RM:346-351, 410-415; RWO:528-533. Successions, operator 2026-11-03: *"work package is the mADR successor, the WO is the OBPI successor"* (RWO:475); *"I'm saying that the WO IS the OBPI, which is a correction"* (RWO:447). The epic, operator: *"A wins because you elevate the feature pack to "epic" and keep the WP (mADR) as a story"* (RWO:500-513).

### 1.3 What sets a REQ's relationship and the release

Operator: *"the inputs are different, but execuation patterns are not"* (RWO:140-142).

| Input | Relationship to a REQ | Release | Source |
|---|---|---|---|
| New construction | states a new one | Release Package, minor | RM:383 |
| Repair (restore) | answers what must hold again (a FIX) | patch | RM:384 |
| Remodel | supersedes one: a new REQ transcends the prior, which stays whole with its evidence | Release Package, minor | RM:385, 388-390; operator *"we revise forward into a new req"* (RWO:545) |
| Refactor | preserves them as invariants | patch | RM:386 |

### 1.4 Out of service and line work

| Term | Definition | Source |
|---|---|---|
| Out of service | one state, on or off: the MX marker is open. *Hangar* and *drydock* are synonyms for it | RM:640, 730; operator *"So out of service is a flag. The plan is return to service"* (RWO:255) |
| On the line | the vessel in service; a repair made while every alarm stays on | RWO:203-205; RM:459-461 |
| Check level | A to D. A and B are line work; C and D take the vessel out of service; the alarm test decides | RM:640-642; RWO:331-357 |
| Alarm test | a finding is answered on the line when every alarm can stay on; out of service when an alarm must come down or a control or its standard changes | C § Rulings of 2026-12-06 |
| One repair discipline | drydock, safe mode and line GHI work all run as repair package, repair order, FIX and task; what differs is the epic (an RTS package only while the flag is open) and a line repair order's close | W10; RM:459-461 |

---

## Part 2 — The records

### 2.1 Master table

| Record | Side and level | Definition | Identifier | Store | Built today |
|---|---|---|---|---|---|
| PRD | catalog, above the families | the parent obligation set: functional requirements and § 7 quality attributes; every FR and attribute has a disposition | `PRD-…`; `FR-nnn` | `docs/design/prd/` | yes |
| Family | catalog level 1 | one responsibility area with a one-sentence scope, in a banded legend (product and common elements) | three letters, `SES` (a code, not a record id) | `data/catalog/families.json` | partly: 11 families held in the superseded one-letter form |
| Capability | catalog level 2 | a named grouping of outcomes with a scope; never carries work | family + number, `SES1` | `data/catalog/capabilities.json` (ruled) | no |
| Outcome | catalog level 3 | one reviewable deliverable; what is delivered and planned with | capability + dotted number, `SES1.4` | `data/catalog/outcomes.json` | model only; 0 held; no admitting verb |
| REQ | catalog, under an outcome | one atomic obligation: what must be true; what work orders bind and `@covers` proves | `REQ-nnnn-<slug>`, area-free | `data/catalog/reqs.json` | model only; 0 catalog REQs |
| FIX | repair requirement | what must hold again: the REQ's shape and proof path, answering exactly one GitHub issue, living in one repair order | `FIX-nnnn-<slug>` | `data/catalog/fixes.json` | no (a repair REQ stands in) |
| Feature file | proof of user-facing behaviour | the executable behaviour of one user-facing outcome; each scenario tagged with the REQ it proves | the outcome's code as a tag, `@SES1.4` | `features/` | legacy form (tagged by legacy REQ ids) |
| Feature package | construction epic | a list of catalog outcomes and the story of why they belong together and the value they bring | `FP-nnnn-<slug>` | not yet named (RP-4) | no; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Return to service package | repair epic | one per opening of the out-of-service flag: why the vessel is out of service, its specification and the packages it carries | `RTS-nnnn-<slug>` | `data/catalog/return_to_service.json` | yes; `RTS-0001-harbor-pilotage` open; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Work package | construction story | a cohesive grouping of work orders drawing REQs from its declared outcomes; the mADR's successor | `WP-nnnn-<slug>` (first is `WP-0002`) | `data/catalog/work_packages.json`, kind `work` | machinery built to the older shape; 0 held; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Repair package | repair story | the repair grouping: repair orders and the GitHub issues their FIXes answer | `RP-nnnn-<slug>` | `data/catalog/work_packages.json`, kind `repair` | yes; `RP-0000` to `RP-0015`; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Work order | construction order | which REQs marry which tasks, in what order; its own freeze, inspection, buy-back and Gate 5; the OBPI's successor | `WO-nnnn-<slug>` | `data/catalog/orders.json` | no: the validator refuses an order in a work package; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Repair order | repair order | the work order's mirror, binding FIXes | `RO-nnnn-<slug>` | `data/catalog/orders.json` | yes, binding repair REQs; `RO-0001`, `RO-0002`; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Task | action, both sides | one recorded action sized to an agent's context: one commit, one trailer, driving one REQ or FIX | `TASK-nnnnnn-<slug>` (six digits) | the ledger | no: tasks run in the legacy OBPI form; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Release Package | shipping | the cart for one release: which outcomes (and repair packages) a version is planned to carry; mutable while a target | `GZ-<maj>.<min>.<patch>-<slug>`; `GZ-<version>` resolves | not yet named (RP-4) | no |
| Release record | shipping, Layer 2 | the shipped claim: the version, its members, and the completed orders that delivered them | ledger event `release_recorded` | the ledger | no |
| ADR | decision, peer of the catalog | one architecture decision: context, alternatives, consequences, status, supersession | `ADR-nnnn-<slug>`; edition `ADR-nnnn-nnn` | not yet named (RP-6) | no: live ADRs are the legacy `ADR-x.y.z` |
| GitHub issue (GHI) | repair input | a squawk's write-up: the problem report for one discrepancy, one failure mechanism | `#n` (GitHub) | GitHub | yes, in the old double role |
| Tag (tag-out line item) | drydock record | one temporary isolation with its removal procedure | `TAG-nnnn-<slug>` | the ledger | yes, never exercised |
| Maintenance record entry | drydock record | one permanent entry per task (14 CFR § 43.9(a)) | `ENT-nnnn-<slug>` | the ledger | yes, never exercised; names no task |
| Discrepancy | drydock record | one outstanding deficiency, graded | `DSC-nnnn-<slug>` | the ledger | yes, never exercised; the open lines still live in the contract's prose |
| Dispatch | runtime record | one bound dispatch of a position to a subject | `D-<16 hex>`, a nonce | the ledger | yes |
| Ledger | Layer 2 | what happened | event ids | `.gzkit/ledger.jsonl` | yes |
| Views | Layer 3 | where everything stands; composed, never edited | none | composed | partly |

Sources: RM:24-45 (records table), RM:479-529 (identifiers), RM:57-127 (store); built status from the code read at `7dd708bac`.

### 2.2 Record cards

Each card states what canon rules. Where the code or a page disagrees, the card says so under **Today**, and Part 8 carries the gap.

#### PRD

| Attribute | Value | Source |
|---|---|---|
| Is | the stakeholder need, written by the operator; the parent of the families | RM:28, 47-48; RM:324 |
| Holds | functional requirements `FR-nnn` and § 7 quality attributes (performance, determinism, explainability, accessibility) | RM:28, 824-827 |
| Rule | every FR and § 7 attribute receives a disposition (mapped, split, retired); an FR with no deriving REQ is reported | RM:243-246, 323 |
| Relation | a catalog REQ names the FR or attribute it refines in `derives_from` | RM:323 |

#### Family

| Attribute | Value | Source |
|---|---|---|
| Is | one responsibility area that stays put when the delivery method changes | RM:29, 777-779 |
| Code | a fixed three letters: `AIR` airlock and entry, `SES` session continuity, `CTL` control surfaces and corpus, `MNT` maintenance, `PKG` packaging and release, `DEC` decision records (product band); `RQW` requirements and work, `GAT` gates and verification, `ATT` attestation and closeout, `LED` ledger and state, `QUA` quality attributes (common band) | RM:283-298; C:854-869 (operator *"three"*, *"yes, those eleven"*) |
| Band | product elements (what gzkit delivers) or common elements (serving every product family), on MIL-STD-881's model | RM:288-298 |
| Placement rule | a gate or validator spanning families belongs to `GAT`; a unit's own `@covers` tests stay with its outcome | RM:300-303 |
| Caveat | the families were drawn top-down before any REQ existed and do not yet group any; whether they match the subdomains admitted REQs would show is unchecked | RM:749-754; HX:2287-2313 |
| Today | `families.json` holds the one-letter codes `X H C M P D R G A L Q`; `Family.code` is `^[A-Z]$` (`models/catalog.py`) | code |

#### Capability

| Attribute | Value | Source |
|---|---|---|
| Is | a named grouping of outcomes with a scope; never carries work | RM:30; C:635-644 |
| Code | family + number, `SES1` | RM:524-526 |
| Parent | its family, in a field `family` | W3; C:2437 |
| Written by | `gz catalog capability`, on the operator's word, taking a name and a scope; created when its first real outcome needs it | ro11 rulings 6-7 |
| Guard | admission refuses an outcome under a capability with no record; `gz validate --catalog` refuses one on stored data | ro11 ruling 7 |
| Today | no model, store, verb or id; outcome codes skip the capability level | code |

#### Outcome

| Attribute | Value | Source |
|---|---|---|
| Is | one reviewable deliverable; what is delivered and planned with | RM:31, 467-468 |
| Fields | `statement`, `owner`, `user_facing`, `governed_by` (ADR ids), `depends_on` (outcomes, gates, `external:<slug>`), `modules` (the code paths it owns: *the contract is the outcome*), `source` (one of five doors), its capability in a field | RM:31, 216-218; C:180; ro11 ruling 2 |
| Code | capability + dotted number, `SES1.4`; exactly three catalog levels, a fourth refused | RM:524-526; ro11 ruling 3 |
| Enters by | `gz catalog admit`, on the operator's word (*"yes, admission is on my word"*), as `queued`, booking `outcome_transitioned` | ro11 § Scope, ruling 1 |
| Five doors (`source`) | a draft feature package's outcome admitted; an R&D sign-off; a deferred finding at handback; the operator's word; an accepted ADR | ro11 ruling 2; C:199-203 |
| Lifecycle | `queued → designing → specified → planned → in_progress → implemented → reviewed → verified → validated → released`; side states `blocked`, `deferred`; terminal `withdrawn` (only before `released`); a reopening returns it to `designing` | RM:160-173, 632-633 |
| `verified` | every member REQ SATISFIED at its current revision and review findings resolved | RM:164-165 |
| `validated` | **derived**, never attested: every member REQ SATISFIED and every work order that bound one passed Gate 5; the last such Gate 5 is its evidence | RM:361-365 |
| `released` | from the ledger release record | RM:171 |
| User-facing | by the heavy-lane test (a CLI, API, schema or runtime contract used by humans or external systems): every BEHAVIOR REQ needs a passing tagged scenario; verified only with its feature file green | RM:266-276 |
| After entry | edit, transition, reopen, withdraw: RP-5's verbs (`gz catalog edit|transition|reopen|withdraw`) | C:782-790; ro5:81 |
| Today | model and a library writer only; no `source`, `modules` or capability field; no `withdrawn`; `validated` is booked with an attestor, not derived; 0 held | code |

#### REQ (catalog requirement)

| Attribute | Value | Source |
|---|---|---|
| Is | one atomic obligation: what must be true | RM:32, 467-468 |
| Fields | `statement` (effect and rationale), `criteria` (one or more: state or input → required outcome → evidence), `kind`, `edits`, `supersedes`; `member_of` an outcome; `derives_from` (PRD FRs or § 7 attributes); `applies_to` (an NFR's targets) | RM:32, 318, 375; W28 |
| Kind | `BEHAVIOR`, `SUPPORT`, `STRUCTURAL-FENCE`, each with one proof channel | RM:634-636 |
| Identifier | `REQ-nnnn-<slug>`, area-free, so moving it between outcomes keeps its id, tags and proof history | RM:136-148, 505 |
| `edits` | counts editorial amendments only (wording clarified, obligation unchanged), each with its approver; never resets proof | RM:181-184; RP-12 ruling 31; W28 |
| Supersession | a change a test asserting the prior statement would fail against is a **new** REQ carrying `supersedes`; the prior stays whole with its evidence | RM:181, 388-390 |
| Proof | `SATISFIED`, `UNSATISFIED`, `UNKNOWN`, held only in the ledger; missing evidence is UNKNOWN; evidence is bound to the commit; one proof path serves REQ and FIX | RM:175-184; W18 |
| Binding | bound by at most one open work order at a time; booked at its `edits` count at the order freeze | RM:421-423 |
| Quality | before freeze, the independent reviewer checks each baselined REQ against BABOK's nine criteria and returns failures by name; the validator checks *testable* and *atomic* | RM:320 |
| Cross-cutting NFR | owned by one outcome in `QUA`, carrying `applies_to`; SATISFIED only when every target is | RM:239-242 |
| Today | model only; 0 held; the counter is still `revision`; no writer verb (intake is RP-11's) | code |

#### FIX (repair requirement)

| Attribute | Value | Source |
|---|---|---|
| Is | what must hold again; the REQ's shape and proof path | RM:33; W6, operator *"fix is the repair requirement, otherwise, we have a bad name and semantic collision"* (TX:590-595) |
| Fields | the base requirement's (statement, criteria, kind, `edits`), its `order`, the GitHub issue it answers, `supersedes`, `repeats` | RM:33, 424-428 |
| Lives in | one repair order, and so one package, for its whole life; names its order and no package; never reused | W8, W13 |
| Answers | exactly one GitHub issue; one issue may be answered by many FIXes | W9 |
| Redirect | the superseding order writes new FIXes, each `supersedes` its counterpart; the redirected order's FIXes close with it as superseded | W8 |
| Terminate | the FIX is withdrawn with its order, and the issue stays open | W7 |
| Recurrence | a later repair of the same thing is a new FIX carrying `repeats` | W8 |
| Today | not built; `RepairReq` (`specialization: repair`, `held_on` a package, `problem_report`, `aligns_to`) in `reqs.json`: ten held, `REQ-0001` to `REQ-0010`, on `RP-0012` | code; C:2442 |

#### Feature package

| Attribute | Value | Source |
|---|---|---|
| Is | the construction epic: a list of outcomes already in the catalog, each in at most one feature package, and the story of why they belong together and the value they bring together | RM:36, 440-446; FR:224-246 |
| Why it exists | operator: *"it is my ability to recover what was useful about my mADRs"* (FR:224-233); the mADR *"bounded the intentions and expected value of grouped/packaged requirements"* (FR:42-47) | FR |
| Holds no | version, release, order or prerequisite field; prerequisites are outcome-to-outcome `depends_on` edges | C:184; FR:248-259 |
| States | `draft` until every listed outcome is admitted, then out of draft; closed by its value attestation | RM:630-631; W73, W74 |
| The pool | is draft-stage feature packages (operator: *"the pool is draft-stage FPs"*); each `ADR-pool.<slug>` becomes an `FP-` in `draft` with that alias; an entry recording a real decision also becomes a `proposed` ADR, each citing the other; the 221 entries convert at civil rule under #1435 | RM:440-446, 562; W71, W75, W76 |
| Fulfilled by | many combinations of work packages; it binds no release | RM:353-355 |
| Closed by | the value attestation, a named act of the operator, never Gate 5 | RM:412; W36 |
| Today | not built: id class only; no store, no value attestation | code; C:2467 |

#### Return to service package

| Attribute | Value | Source |
|---|---|---|
| Is | the repair epic: one per opening of the out-of-service flag; why the vessel is out of service, and whether it is seaworthy | RM:37, 435-439 |
| Fields | `why`; `specification` (the contract document for an incident, or the check level C or D for a scheduled check); the packages it carries, work and repair | RM:435-438; code |
| Rule | `gz mx enter` requires it; each package is carried by at most one | RM:437; code |
| Closed by | the operator's return-to-service words, which ratify the handback; the flag closes on it; return to service is the RTS package's alone, never a repair package's act | W32, W48, W85 |
| This drydock | `RTS-0001-harbor-pilotage`, its specification this contract, carrying `RP-0000` to `RP-0015` | RM:439; data |
| Today | built (`gz mx rts new|carry|bind`, `gz mx enter --rts`); its close is still `mx_session_closed`, not W48's ratification event; the drydock's work packages are not yet carried | code; C:2366 |

#### Work package

| Attribute | Value | Source |
|---|---|---|
| Is | the construction story, the mADR's successor: a cohesive grouping of work orders drawing REQs from its declared outcomes; bound to no feature package or release | RM:38, 447-450 |
| Declares | its `outcomes` at initiation; an order binding a REQ outside them is refused; widening them is a revision | W20, W27 |
| Charge | its tasking order, the operator's words on its `initiated` event | W26 |
| Carries | the bundle: the formal work package (initial conditions, procedure, test and inspection, system restoration) and its objective quality evidence; alterations and departures from specification as two lists | ro5:57, 89; RM:651-654 |
| States | `initiated → frozen → commenced → accepted → closed`; whether it keeps a freeze of its own once its work sits on its orders is open (Part 9) | RM:626-628 |
| Partial ship | it may ship part of its work; its remainder is rebundled; a Release Package may carry its completed work orders while it is incomplete | RM:356, 366-367 |
| Closed by | the operator's separate act, with no Gate 5 decision | W36 |
| Today | built to the 2026-10-28 shape: one `outcome`, a REQ baseline on the package, a Gate 5 close with a decision, six change rungs; no `kind: work` record held | code; C:2394-2395, 2445 |

#### Repair package

| Attribute | Value | Source |
|---|---|---|
| Is | the repair story: repair orders and the GitHub issues their FIXes answer | RM:39, 451-453 |
| Carries | GitHub issues as problem reports (`issues`); its lane; its footprint (`modules`) | W39; code |
| States | `initiated → closed` | RP-12 ruling 44 |
| Closed by | the operator's act, on a read of its orders' final inspections and Gate 5s; refused while any order is open, a tag hangs, an inspector's line is open, or an (I) point is unsigned | W85; ro12 rulings 76-77 |
| Today | built; sixteen held; no FIX answers its issues yet | code |

#### Work order and repair order

| Attribute | Value | Source |
|---|---|---|
| Is | the order work level: which obligations marry which tasks, in what order; the OBPI's successor | RM:40-41, 350 |
| Binds | a work order: catalog REQs; a repair order: FIXes. The record lists them, editable while `opened` and fixed at its order freeze | W6, W21 |
| Order freeze | books each obligation at its `edits` count, with the risk note and the review receipt; a REQ is bound by at most one open order | RM:421-423; ro12 ruling 56 |
| A repair order | freezes once its FIXes are known, so a repair package stays open through exploration | RM:368, 625 |
| States | `opened → frozen → commenced → accepted → closed`, one step at a time while its package is initiated; an `opened` order closes only as terminate | RM:623; ro12 rulings 44, 74 |
| Inspection and buy-back | (I) points at each tag hang, each clear, each red witness and the final; a refuted point is bought back on the QAI's re-inspection | ro12 rulings 14-16, 242, 266, 271 |
| Restoration duty | an order closes only when every safeguard it disconnected is reattached and reconfigured (operator: *"the renovation contractor must reattach all safeguards…"*) | C:432-436 |
| Closed by | Gate 5: the operator's attestation with proceed (the residual risk), redirect (a superseding order in the same package), pause (a revisit condition) or terminate; a **line** repair order closes on the independent reviewer's confirmation | W36, W79; ro12 rulings 30, 73, 75 |
| Today | repair orders built, binding repair REQs; work orders refused by the validator until RP-14; the record lists nothing it binds; no line close | code; C:2444, 2447 |

#### Task

| Attribute | Value | Source |
|---|---|---|
| Is | one recorded action sized to an agent's context; nothing sits below it | RM:42, 429-431; W37 |
| Parent | the one REQ or FIX it drives | W22 |
| Start event | names the order it ran under; a validator holds the obligation to that order's list | W22 |
| Lands as | one commit with its trailer `Task: TASK-<n>` | RM:495 |
| Carries | its measure and its (V) mark (the craftsman's own verification) | RM:351; CK:2414-2440 |
| Records | one maintenance record entry `ENT-` per task | W37, W50 |
| Splitting | larger work splits into more tasks | RM:431 |
| Today | not built: tasks run as `TASK-<semver>-NN-NN-NN` under an OBPI; task events require `obpi_id` and `adr_id`; trailers use the interim `TASK-<slug>` form | code; C:378-379 |

#### Release Package and release record

| Attribute | Value | Source |
|---|---|---|
| Is | the cart for one release: whole or partial feature packages, loose outcomes, and the repair packages a version carries; it alone drives the next minor | RM:43, 220-235; C:191; operator's cart (FR:22-34) |
| Plans and ships | plans in outcomes; ships in packages and orders | C:654-663 |
| Version | in its id; the operator's, with a floor; a slip changes membership and nothing else | RM:222-227; ro4 ruling 4 |
| Work selection | the lowest-version open Release Package is worked first; a member is ready when its `depends_on` edges are met; the operator's recorded pull order sorts the ready members; work outside a package only on the operator's word | RM:193-197 |
| Release record | `release_recorded`: version, members, the completed work orders that delivered them (a work package's among them whether or not it is complete) | C:192; RM:366-367 |
| Today | not built: id class only; releases run through the legacy patch-release path | code |

#### ADR

| Attribute | Value | Source |
|---|---|---|
| Is | one architecture decision, a peer of the catalog, never its parent; not every outcome needs one | RM:47, 253-258, 469-471 |
| Carries | context, alternatives, consequences, decision status, supersession links; no version, checklist or work | RM:35; C:185 |
| States | `proposed`, `Current`, `Retired`; counted by edition; made Current only by explicit human approval of an identified edition | W75, W82; C:185 |
| Relation | an outcome names it in `governed_by`; an accepted ADR's consequence enters the catalog as a queued outcome | RM:255-261 |
| Today | not built: live ADRs are `ADR-x.y.z` | code |

#### GitHub issue, squawk, problem report

| Attribute | Value | Source |
|---|---|---|
| Squawk | one reported discrepancy, the on-demand kind of maintenance | W40; RM:474-476 |
| GitHub issue | the squawk's write-up: the problem report; never a work order; one discrepancy, one failure mechanism | W39; CM:321-332, 676-690 |
| Carries | repair and refactor work, never feature or requirements work (operator: *"I don't do it for feature work or requirements work at all"*) | C:270-272, 538-540 |
| States | recorded, classified, resolved, closed | RM:638 |
| Closes | when every FIX answering it holds, the close comment citing each FIX and how its order closed | W11 |

#### Drydock records: tag, entry, discrepancy, dispatch

| Record | What it is | Fields and acts | Source |
|---|---|---|---|
| Tag `TAG-` | one temporary isolation on the tag-out log; the log is empty at return to service | class `Danger`/`Caution`; surface `validator`/`check`/`hook`/`path`; position hung `off`/`advisory`/`recording` (found adds `on`); source `order-work`/`standard-disconnect`/`mel-bypass`/`surveillant-stop`; check level C/D; hazard; removal procedure; order; held by the MX session. Acts: issue (coordinator), hang (`Repair` dispatch), clearance authorized (coordinator), clear (`Restoration` dispatch, never the hanger) | RM:658-660; ro12 rulings 3, 5-6, 108-114, 120 |
| Entry `ENT-` | one maintenance record entry per task: permanent work under 14 CFR § 43.9(a) | description, before, after, witness, performer's dispatch, order, package; approved by the order's Gate 5 | C:386-400; ro12 rulings 8, 173, 175 |
| Discrepancy `DSC-` | one outstanding deficiency on the list of discrepancies | grade `blocks-return-to-service` or `due-by-event`; source `left-broken`/`inspector-rejection`/`found-in-work`; root cause and corrective action on a blocking or recurring line; cleared by the coordinator on evidence the ledger resolves; a line leaving the package becomes a GitHub issue | RM:661-662; ro12 rulings 9, 172, 185 |
| Dispatch `D-` | one bound dispatch of a position to a subject; a nonce, the one named exception to the id rule | position, persona, subject, intended root; claimed, ended, voided | W88; ro12 ruling 1 |

---

## Part 3 — Relationships

| From | Relation | To | Cardinality | Rule | Source |
|---|---|---|---|---|---|
| PRD FR / § 7 attribute | refined by | REQ | 1 to many | `derives_from` on the REQ | RM:323 |
| Family | groups | capability | 1 to many | `family` field on the capability | W3 |
| Capability | groups | outcome | 1 to many | capability field on the outcome | W3; ro11 |
| Outcome | owns | REQ | 1 to many | `member_of`; a REQ belongs to exactly one outcome | RM:136-138 |
| Outcome | depends on | outcome, gate, `external:<slug>` | many to many | explicit, acyclic; readiness derives only from these edges | RM:186-189 |
| ADR | governs | outcome | many to many | `governed_by` on the outcome | RM:255 |
| Feature package | lists | outcome | 1 to many; an outcome in at most one FP *for now* | revisit on the first outcome that belongs to two stories | RM:36; FR:235-246; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Work package | declares | outcome | 1 to many | set at initiation; widening is a revision | W20; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Work package | holds | work order | 1 to many | | RM:38; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Work order | binds | REQ | 1 to many; a REQ in at most one open order | listed, fixed at the order freeze | W21; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Repair package | carries | GitHub issue | 1 to many | its problem reports | W39; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| GitHub issue | answered by | FIX | 1 to many; each FIX answers exactly one issue | | W9 |
| Repair package | holds | repair order | 1 to many | | RM:41; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Repair order | binds | FIX | 1 to many; a FIX lives in exactly one order for life | the FIX names its order, never a package | W8, W13; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Task | drives | REQ or FIX | many to 1 | its parent; the start event names the order | W22; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Commit | lands | task | 1 to 1 | `Task: TASK-<n>` trailer | RM:495 |
| Task | recorded by | maintenance record entry | 1 to 1 | | W37, W50; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| RTS package | carries | work package, repair package | 1 to many; a package in at most one RTS | add-only | RM:438; code |
| Release Package | plans | outcome, feature package (whole or part), repair package | many to many | membership is mutable while a target | RM:228-231; C:191 |
| Release record | names | completed work order | 1 to many | including those of an incomplete work package | RM:366-367 |
| REQ | supersedes | REQ | 1 to 1 | the prior stays whole | RM:388-390 |
| FIX | supersedes / repeats | FIX | 1 to 1 | redirect / recurrence | W8 |
| Supplement package | supplements | package | many to 1 | a new package record naming its parent | W27, W43 |
| Superseding order | redirects | order | 1 to 1 | an opened, unfrozen order of the same package | ro12 ruling 75 |
| Feature file | proves | user-facing outcome's BEHAVIOR REQs | 1 to 1 outcome | scenario tagged with the REQ | RM:249-250, 270-273 |

---

## Part 4 — Lifecycles and closing acts

| Record | States (held in the ledger) | Closing act | Who | Source |
|---|---|---|---|---|
| Outcome | queued → designing → specified → planned → in_progress → implemented → reviewed → verified → validated → released; blocked, deferred; withdrawn | `released` from the release record; `validated` derived | operator admits; release records | RM:160-173 |
| REQ / FIX proof | UNKNOWN, SATISFIED, UNSATISFIED | none: proof only | — | RM:175-184 |
| Feature package | draft → (out of draft) → closed | value attestation | operator | W36, W73, W74; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| RTS package | open → closed | return-to-service words ratifying the handback | operator | W32, W48 |
| Work package | initiated → frozen → commenced → accepted → closed (own freeze: open) | separate act, no Gate 5 decision | operator | W36; RM:626-628; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Repair package | initiated → closed | separate act on a read of its orders | operator | W85; ro12 ruling 44; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Work order / repair order | opened → frozen → commenced → accepted → closed | Gate 5 (proceed, redirect, pause, terminate); line repair order: reviewer's confirmation | operator; independent reviewer | W36, W79 |
| Task | started → landed | one commit with its trailer | craftsman | W22, W37; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Tag | issued → hung → clearance authorized → cleared | clear by `Restoration`, never the hanger | coordinator; craftsman | ro12 ruling 6 |
| Discrepancy | open → cleared | clearance on evidence | coordinator; QAI for an inspector's line | ro12 rulings 9, 185 |
| ADR | proposed → Current → Retired | approval of an identified edition | operator | W75, W82 |
| GitHub issue | recorded → classified → resolved → closed | every answering FIX holds | (by its FIXes' orders) | W11, W39 |
| Release Package | target (mutable) → released | `release_recorded` | operator | RM:222-235 |
| Out of service | on ↔ off | `gz mx enter` / the RTS close | operator rules, agent acts | W47, W48 |

**Gate 5**, defined once in the charter: the operator's attestation closing a work order or an out-of-service repair order, with one of proceed, redirect, pause, terminate (W36; C:1374-1376). It is in the floor that never suspends (RM:683-687).

**The change ladder** (W27, W43): pen and ink, revision, attachment, supplement. A supplement is a new package naming the package it supplements. Alteration and departure from specification are two lists on the package, recorded on `work_package_changed`. *Amendment* is not a record kind: a change to an obligation is a new REQ that supersedes the prior (W42).

---

## Part 5 — Organization

### 5.1 Positions

A **position** is an obligation, the authority to meet it and the responsibility for it; a **persona** is a disposition. A guard can refuse on a position, told by its dispatch record, never on a persona (W45; RM:671-673). Operator: *"The human, in gzkit, is always the commander"* (CK:1514-1534).

| Position | Obligation | Authority (acts it performs) | Never | Dispatch role | Source |
|---|---|---|---|---|---|
| Operator (`g0`) | final judgment | admits outcomes and capabilities; initiates packages; Gate 5 at each order; closes packages; value attestation; return-to-service words; enters and exits the hangar; lifts a hold; dispatches the surveillant | — | none (a human) | RM:348-350; CK:1514-1534; ro12:22; W47 |
| Coordinator | orchestration; the Authorizing Officer | commences orders; issues and authorizes the clearance of tags; records and clears discrepancies; lands the commit | does no work; may not issue change orders, override the inspector or approve return to service | none (the orchestrating session) | CK:485-503, 1696-1726; ro12:22 |
| Craftsman (repair) | the repair | hangs tags; performs the work; books entries; its (V) mark on each task | inspecting its own work | `Repair` (frozen order); `Implementer` | W45, W57; ro12 ruling 109 |
| Craftsman (restoration) | restoring what was disconnected | clears tags it did not hang; reattaches safeguards | clearing its own tag | `Restoration` (commenced order) | ro12 ruling 6; C:432-436 |
| Reviewer (spec, quality) | the second-person check | the nine-criteria REQ review before freeze; spec and quality review; confirms a line repair order's close | rewriting a REQ (returns failures by name) | `SpecReviewer`, `QualityReviewer` | W45; RM:320; W79 |
| QAI (inspector) | quality assurance, the (I) tier | inspects (I) points; accepts a control on one red-green pair; buys back a refuted point | being dispatched by the coordinator | `QAI` (minted only by `gz wp inspect`) | CK:1492-1512; ro12:510-511, ruling 267 |
| Surveillant | a stop from outside the chain | requests a stop, which becomes a runtime hold | — | dispatched only by the operator | CK:1667-1694; ro12:22 |
| Crew | the normal crew, not the contractors | flies the dock trial and the sea trial | — | — | C:500-501, 1238-1239 |
| Captain | listed in § 13.4, defined nowhere | — | — | — | RM:675 (Part 9) |
| Orchestrating session | runs the session | — | — | — | RM:676 |

### 5.2 Checks

| Tier | Who | Where | Source |
|---|---|---|---|
| (V) verification | the craftsman, on its own task | every task | CK:2414-2440; RM:351 |
| Second person | the reviewer | REQ review before freeze; spec and quality review; a line order's close | CK:2414-2440; W79 |
| (I) inspection | the QAI | tag hangs and clears, red witnesses, each order's final | ro12 rulings 14, 242 |

### 5.3 Control roles (MEL)

gate, safeguard, **interlock** (the census's tripwire), **annunciator** (the census's alarm), monitor. An *alarm* stops the work; a *tripwire* records and does not stop it (W44; RM:664-667).

### 5.4 The floor

`GATE5_INVARIANTS`, five guards pinned by name: Gate 5 attestation, secrets, operator PII, the ledger through verbs, grader-gaming. Safe mode never suspends the floor, the PRIME DIRECTIVE, *no control removed*, or the checks pinned by check level (W47; RM:683-687).

---

## Part 6 — How work moves

### 6.1 New construction, end to end (the goal's test of done, new-work column)

| Step | Record | Act and verb | Who | Built today |
|---|---|---|---|---|
| 1 | capability | `gz catalog capability` (name, scope) | operator | no |
| 2 | outcome + REQs | `gz catalog admit` → `queued`, with `source` and `modules` | operator | no |
| 3 | feature package | written, `draft` until its outcomes are admitted; the story | operator | no |
| 4 | Release Package | membership: the outcome or feature package planned into a version | operator | no |
| 5 | work package | `gz wp new --kind work`, declaring `outcomes`; `initiate` with the tasking order | operator | partly (single `outcome`) |
| 6 | work order | `gz wp order new` in the work package | operator's words | **refused** by the validator |
| 7 | REQ review | nine-criteria check; risk note | reviewer | partly |
| 8 | order freeze | the order's REQ list fixed and booked at `edits` | coordinator | no (freeze takes only repair REQs) |
| 9 | commencement | `gz wp order commence` | coordinator | yes (repair side) |
| 10 | tasks | each `TASK-nnnnnn` driving one REQ, start naming the order; one commit each, with its entry | craftsman | no |
| 11 | proof | `proof_recorded` per REQ, bound to the commit | runtime | no (two proof paths) |
| 12 | acceptance and final | `gz wp order accept`; the QAI's final inspection | coordinator; QAI | yes (repair side) |
| 13 | Gate 5 | `gz wp order close --decision proceed` | operator | yes (repair side) |
| 14 | outcome `validated` | derived from REQs SATISFIED and Gate 5s | runtime | no |
| 15 | package close | the operator's separate act | operator | no (Gate 5 close today) |
| 16 | release | `gz closeout <version>` → `release_recorded` → outcome `released` | operator | no |
| 17 | value | the feature package's value attestation | operator | no |

### 6.2 Repair, end to end (repair column)

| Step | Record | Act and verb | Who | Built today |
|---|---|---|---|---|
| 1 | squawk → GitHub issue | the problem report, via `ghi-author` | anyone | yes |
| 2 | alarm test | line (every alarm stays on) or out of service | operator / coordinator | prose only |
| 3 | RTS package | only out of service: `gz mx rts new`, `gz mx enter --rts` | operator rules, agent acts | yes |
| 4 | repair package | `gz wp new --kind repair --issue`; `initiate` | operator | yes |
| 5 | repair order | `gz wp order new` | operator's words | yes |
| 6 | FIXes | each answering one issue, living in the order | craftsman / coordinator | **no** (repair REQ) |
| 7 | order freeze | once its FIXes are known; tags issued | coordinator | yes (on repair REQs) |
| 8 | commencement | tags hung, hanging points signed | coordinator; craftsman | yes |
| 9 | tasks | one commit each, driving one FIX | craftsman | no |
| 10 | restoration | tags cleared by restoration; safeguards reattached | craftsman (restoration) | yes, never exercised |
| 11 | final and Gate 5 | QAI final; operator's Gate 5 (out of service) or reviewer's confirmation (line) | QAI; operator / reviewer | yes / **no** (line) |
| 12 | issue close | when every answering FIX holds, citing each | — | no |
| 13 | package close | the operator's act on a read of its orders | operator | yes |
| 14 | release | patch | operator | legacy |
| 15 | return to service | the RTS package closed by the operator's words, after `gz mx exit`'s re-run | operator | partly (interim close) |

### 6.3 Intake, selection and change

- **Intake** is one act: admitting an obligation into the catalog, on the operator's word (*"yes, it is just admitting/registering a new requirement into the requirements catalog, nothing more"*, ro11 § Scope). Work selection is the Release Package's rule, separate from admission.
- **Selection:** RM:193-197 (Part 2, Release Package card).
- **Change:** the ladder (Part 4). After the order freeze, an edit to a baselined REQ is refused except a reopening carrying the operator's words (RM:319).

---

## Part 7 — The transformation, old to new

| Old | What it did | New | Source |
|---|---|---|---|
| Feature ADR `ADR-x.y.z` | five jobs: decision, bundle of intent, checklist, release version, queue position | only the **decision** stays, as a classic `ADR-nnnn-<slug>`; the bundle → feature package / work package story; checklist items → catalog outcomes; the semver → the Release Package's version; its closeout → the release-level act | FR:100-103; HX:2075-2091; C:185 |
| Why the coupling failed | a feature ADR's number was its identity, its release version and its queue position at once, so urgent work always landed last; operator: *"I was pre-registering releases in ADRs because I was naive about how linear I imagined the work would be"* | the Release Package alone carries the version | DA:715-722; FR:51-53 |
| mADR | bounded the intentions and expected value of grouped requirements | **work package** (story); its value story recovered by the **feature package** (epic) | RWO:475, 500-513; FR:42-47 |
| Pool entry `ADR-pool.<slug>` | an intention | a **draft feature package** `FP-`, the pool id its alias; a real decision also a `proposed` ADR | W71, W75 |
| OBPI | one unit of work with its REQs, Gate 5 at completion | **work order**; operator: *"The OBPI, was NOT failing, at all actually"* | RWO:447; FR:30-31 |
| Brief REQ `REQ-<semver>-NN-MM` | an obligation scoped to its brief | catalog **REQ** `REQ-nnnn-<slug>`, a member of an outcome | HX:2075-2079; RM:561 |
| `TASK-<semver>-NN-NN-NN` | a task inside an OBPI | **task** `TASK-nnnnnn-<slug>` under one REQ or FIX | W22, W30; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| `TASK-<slug>[-#ghi]` trailer | direct-fix labour attribution | `Task: TASK-<n>` | W22; RM:561 |
| GitHub issue as work order | both the defect report and the unit of work; a direct fix closed it | the issue is the **problem report** only; FIXes answer it; it closes when they hold | W9, W11, W39 |
| Direct GHI fix on the line | `AGENTS.md` § Defect-fix routing | **line repair**: repair package, repair order, FIX, task; the order closes on the independent reviewer's confirmation | W10, W79 |
| Repair REQ (`specialization: repair`) | the repair requirement, held on a package | **FIX**, naming its order | W6, W13 |
| ADR lane (lite / heavy) | which gates bind | the outcome's `user_facing`; a repair package holds its own lane | T24 (TX:524); RM:266-276 |
| Gate 5 at OBPI completion / ADR closeout | completion attestation | Gate 5 at each **order**; packages close by the operator's separate act; return to service is the RTS package's | W36, W85 |
| `gz closeout` per ADR | the minor release | `gz closeout <version>` on the Release Package | ro4 ruling 3 |
| Patch release per GHI | the patch | patches carry repairs and refactors (Part 9 on whether a patch has a Release Package) | RM:384-386; W78 |
| `RO-n` (drydock packages) | a package | `RP-nnnn-<slug>` | W29, W30 |
| `ORD-<NN>-<slug>` | an order | `WO-` / `RO-` | W30 |
| `WP-01-astral-toolchain` | the first work package | `RP-0009-astral-toolchain` | RM:559 |
| tranche, `O`*n* | a slice of a package | a repair or work order | RM:586; W37 |
| act, step | an action | a task | RM:587; W37 |
| change order, `CO-`*n* | a change to a package | a revision on the ladder | W27 |
| amendment `AMD-` | a change to an obligation | a new REQ superseding the prior | W42 |
| punch list | the compliance register | the list of discrepancies | RM:737 |
| passage log | the drydock's log | closed dated record; succeeded by the maintenance record | W50 |
| repairer, restorer, restoration contractor | contractor roles | the craftsman's repair or restoration position | W45 |
| crosswalk | persona-to-role mapping | the positions record beside the project glossary | ruling 301; RM:677-679 |
| hangar / drydock / standby levels | depths of maintenance | one out-of-service state; check levels A to D | T17; W10, W41 |
| sub-ids (ruling *n*, `W`*n*, finding *n*…) | numbers a page coined | the record that replaces each (typed decision events, GitHub issues, orders, tasks) | W90, W91 |

---

## Part 8 — Built today: the gap, record by record

| Record | Canon | Code at `7dd708bac` | Owner | Contract line |
|---|---|---|---|---|
| Family | three letters | one letter | RP-11 | C:2434 |
| Capability | record, verb, parent field | none | RP-11 | C:2437 |
| Outcome | `source`, `modules`, capability, `withdrawn`, derived `validated`, admit verb | none of these; library writer only | RP-11, RP-5 | C:2433, 2392 |
| Catalog REQ | `edits`, admission | `revision`, no writer | RP-12, RP-11 | C:2452 |
| FIX | `fixes.json`, own sequence, names its order | `RepairReq` on a package, shared sequence | RP-12 | C:2442 |
| Proof | one `proof_recorded` with `obligation` | `req_proof_recorded` (never written) beside the OBPI-shaped acceptance store | RP-12 | C:2443 |
| Task | `TASK-nnnnnn`, parent REQ/FIX, start names order | semver, OBPI- and ADR-keyed | RP-12 | C:2444; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Work order | lists REQs; binds catalog REQs within declared outcomes | refused by the validator; freeze takes only repair REQs | RP-12, RP-14 | C:2444, 2402; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Repair order | binds FIXes; line close on review | binds repair REQs; no line close | RP-12 | C:2447; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Work package | `outcomes`, close by separate act, four rungs | one `outcome`, Gate 5 close, six rungs | RP-5, RP-12 | C:2394, 2395, 2445; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Repair package | GHI close on FIXes | close against the package | RP-12 | C:2446; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| RTS package | W48 ratification close; carries work packages | interim `mx_session_closed` | RP-0 | C:2366, 2368 |
| Feature package | store, draft, value attestation | id class only | RP-4, RP-11 | C:2467, 2436; [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14) |
| Release Package | store, membership, `release_recorded`, `gz closeout <version>` | id class only | RP-4 | C:2463-2466 |
| ADR | `ADR-nnnn`, editions, three states | legacy only | RP-6, RP-2 | C:2474-2477 |
| Entry | one per task, naming it | keyed on dispatch and order | RP-12 | C:2450 |
| Positions | a positions record | roles map straight to personas | RP-12 | C:2448 |
| Identifiers | one module, all fifteen kinds | built (`core/domain/identifiers.py`); several classes have no consumer | RP-2 | C:2382 |

---

## Part 8a — The pipelines: how work ran, and where it runs now

The operator, 2026-12-12: *"the actual pipelines I made around these when they were called ADRs and OBPIs, they mattered quite a bit to me, and there were times they were working pretty well."* The drydock's own ruling on carrying them: *"The pipeline is carried forward, not replaced. The contractor-kit record holds that the kit must leave the pipeline skill, its personas and its runtime no worse"* (ro14:16); operator, verbatim: *"we will adapt, as much as possible, the current gz-obpi-pipeline"* (ro14:120).

### 8a.1 The prior pipeline, end to end

| Phase | What happened | Surface | Enforced by | Source |
|---|---|---|---|---|
| Decide | an interview, then the ADR: intent, decision, consequences, a Feature Checklist of items, a lane, a semver | `gz-adr-create` (Step 0 interview, mandatory) | Gate 1 (ADR recorded) | `.gzkit/skills/gz-adr-create/SKILL.md` |
| Specify | one OBPI brief per checklist item (1:1): objective, Allowed and Denied Paths verified against the tree, REQs each tagged BEHAVIOR / SUPPORT / STRUCTURAL-FENCE with one proof channel | `gz-obpi-specify` | `gz validate --req-kind-discipline`; pre-save ground-truth check | `.gzkit/skills/gz-obpi-specify/SKILL.md` |
| Plan | plan mode; a plan for the one OBPI | Claude Code plan mode | — | |
| Audit the plan | ADR ↔ OBPI and plan ↔ OBPI alignment; is the objective already met; a PASS/FAIL receipt | `gz-plan-audit` | `plan-audit-gate.py`: plan mode cannot exit without the receipt; `pipeline-router.py` routes a PASS to the pipeline | `.gzkit/skills/gz-plan-audit/SKILL.md`; `.claude/hooks/` |
| Stage 1, load context | read the receipt and the plan; resolve the brief; inherit the ADR's lane; resume any handoff; **claim the OBPI lock**; write the pipeline marker; take the Allowed Paths as the scope contract; initialize the acceptance population; a justification gate for an ambiguous scope | `gz obpi pipeline`, `gz obpi lock claim`, `gz obpi acceptance init` | `pipeline-gate.py`: no write to `src/` or `tests/` outside an active pipeline and the brief's Allowed Paths | `references/stage-1-load-context.md` |
| Stage 2, implement | per plan task, one at a time: an **implementer** subagent under red-green-refactor (a test watched failing first), then a **spec reviewer** and a **quality reviewer** (*"The implementer may be optimistic. Verify everything independently"*); a critical finding sends the task back; at most two rework cycles per task; each dispatch recorded | `implementer`, `spec-reviewer`, `quality-reviewer` agents; `gz obpi dispatch` | `MAX_REVIEW_FIX_CYCLES`; dispatch records | `references/stage-2-implement.md` |
| Stage 3, verify | lint, typecheck, tests (docs and behave on heavy), each wrapped in an ARB receipt; REQ → `@covers` parity; a RED falsifiability witness; REQ-level verification subagents, in parallel by path overlap | `gz arb`, `gz covers` | the REQ-coverage gate; ARB receipts | `references/stage-3-verify.md` |
| Stage 4, present evidence | the evidence packet, its transcripts re-run (*"paste only what the command produced"*); **independent adversarial validation** (Codex first, an independent Claude subagent only if Codex is unavailable, a declared human-only floor otherwise); then **the human gate**: the operator attests, every lane | the narrator persona; `codex` | Gate 5, universal (ADR-0.0.36) | `references/stage-4-present-evidence.md` |
| Stage 5, sync and account | pre-flight check; the closure narrative shown to the operator; `gz obpi complete` records the attestation, the brief and the receipt atomically and **surrenders the lock**; two git syncs | `gz obpi precomplete`, `gz obpi complete`, `gz git-sync` | `obpi-completion-validator.py`; the ledger | `references/stage-5-sync-and-account.md` |
| Close the ADR | when every OBPI is done: docs alignment, a walkthrough, the operator's attestation, `gz closeout` running the lane's gates and recording each, GitHub issues, the release steps (the minor release), two syncs | `gz-adr-closeout-ceremony`, `gz closeout` | Gates 1-5 per lane | `.gzkit/skills/gz-adr-closeout-ceremony/SKILL.md` |

**What made it work**, read from its own design notes and the operator's words:

- **It never stopped halfway.** *"THE PIPELINE IS NOT COMPLETE UNTIL STAGE 5 FINISHES"*: every stage flows into the next, stopping only at the human gate, a recorded block or an abort (the skill's Iron Law). *"The pipeline's value is sequencing and governance memory — ensuring the ceremony and sync stages happen, which is exactly what gets lost in freeform execution"* (`references/design-notes.md`).
- **Hooks, not narrative, did the hard enforcement:** the plan-audit gate, the pipeline gate on writes, the completion validator (`references/design-notes.md`).
- **The unit was right-sized.** One OBPI, one scope (Allowed Paths), one lock, one plan, one human attestation. *"The OBPI, was NOT failing, at all actually"* (FR:30-31).
- **Independent eyes at three points:** two reviewers per task, an adversarial validator before the human, and the human last.
- **Each stage's procedure was served to the agent at entry**, hash-pinned, so it could not drift (`OBPI-0.35.0-17`).
- **What broke was above it, not in it:** the ADR pegging the release and the queue (FR:22-34, 51-53; DA:715-722).

### 8a.2 The new structure's pipeline, as built and as planned

| Prior stage | Where it goes in the new structure | Built today | Source |
|---|---|---|---|
| ADR interview and ADR | admission of outcomes and REQs to the catalog (`gz catalog admit`); the decision alone, if there is one, to a classic ADR; the bundle's story to the feature package or the work package | no | ro11; C:185 |
| OBPI brief (1:1 with a checklist item) | the **work order**: its REQ list, its purpose and procedure; the package's footprint `modules` in place of Allowed Paths | no (work orders refused) | W21; ro14 ruling 21 |
| Plan and plan audit | none named for an order; the REQ review against BABOK's nine criteria and the risk note sit at the order freeze | review yes, plan audit no | RM:320-321; ro12 ruling 56 |
| Stage 1: lock, marker, scope | initiation on the operator's words; commencement crossing the airlock (`airlock_in`); the run's position replayed from the rows its verbs book, no marker (ruling 18); the fence holding a blocked or stopped package | yes for packages; orders on the repair side only | ro14 rulings 18, 23; gz-wp § The lifecycle |
| Stage 2: implementer, two reviewers, rework bound | `gz wp dispatch --role Implementer|SpecReviewer|QualityReviewer --req …`, each minting a dispatch id the agent must carry; the bound refuses at the limit and the operator rules an exit (`reopen`, `departure`, `hold`, `terminate`) | yes | gz-wp § The run; ro12 rulings 1, 35-36 |
| Repair work in Stage 2 | the kit: tags issued, hung by `Repair`, cleared by `Restoration`; (I) points; entries booked per act | yes, never exercised | ro12 |
| Stage 3: verify, coverage, RED witness | `gz wp acceptance prove|review`, the obligations being the frozen REQs at their frozen revisions, bound by mutation sweep; `gz arb pair` red-green pairs for controls | yes (acceptance store); one proof path no | acceptance_package.py; ro12 |
| Stage 4: adversarial validation and the human gate | three adversarial rounds per package (#1028); the QAI's final inspection; Gate 5 at the order | adversarial yes; Gate 5 at the order on the repair side only | ro14:124; W36 |
| Stage 5: complete, surrender, sync | `gz wp order close` (Gate 5); `gz wp close` (the operator's act); the commit under `Task:` | partly (package close still Gate 5) | code |
| ADR closeout and the minor release | `gz closeout <version>` on the Release Package → `release_recorded`; the feature package's value attestation | no | ro4 |
| The pipeline skill itself | **moved by the operator and a working session in RP-14 tranche 2**: the delivery procedure, its stages, its persona, the skill | no | ro14 ruling 11, :61 |
| The repair pipeline skill | `gz-repair-pipeline`, RP-12 O8 | no | ro12:59-60 |
| The hooks | the pipeline gate, plan-audit gate, router and completion validator all key on the OBPI | not moved | `.claude/hooks/` |

**What this means.** The new structure has the pieces of a pipeline — dispatch with a rework bound, acceptance, adversarial rounds, inspection, Gate 5 at the order — but no single served procedure that walks a work order from opening to close the way `gz-obpi-pipeline` walked an OBPI, and no hooks keyed to it. The contract carries that as a blocking line: *"the work package has no pipeline"* (C:2402). Its successor's shape is unruled: whether the pipeline runs per **order** (as the OBPI did, and as Gate 5 now sits) or per package (as RP-14's ruling 4 and the `gz wp` verbs today assume). That is Part 9's item 21.

---

## Part 9 — For the operator's ruling

Nothing here is decided by this draft. Each item names both sides with their sources. Items marked **ruling** need the operator's words; items marked **repair** are stale text that canon already settles.

### 9.1 Open questions that need a ruling

1. **Does a patch release have a Release Package?** C:191 makes the Release Package carry repair packages; W78 and RM:384 say repairs ride a patch; operator, 2026-11-02: *"release package is N/A for return to service other than bumping patch"* (RWO:421-424); the goal table reads *"Release package (patch)"*. **ruling**
2. **Chores and the one repair discipline.** W10 runs all repair as package, order, FIX and task; W57 puts chores outside it; W41 and W46 make a check's visit a packaged group of chores, and W10 makes A and B checks line work (TX:626-633, 1302-1329). **ruling**
3. **Who decides line versus out of service:** the check level (A/B line, C/D out of service) or the alarm test? RM:641-642 asserts both. **ruling**
4. **The line repair order's review is circular.** W11 closes an issue on its FIXes, with *"the order's close is the review on record"*; W79 closes a line order *on* the independent reviewer's confirmation (TX:636-642, 1570-1572). **ruling**
5. **Does the discrepancy record `DSC-` survive?** The conceptual model, funded, rules one discrepancy is one GitHub issue and the `DSC-` lines retire (CM:321-332; its row 1(d) not executed); RM:518 and § 13.4 keep `DSC` as a record kind. **ruling**
6. **The feature package's value attestation:** its own named act (W36; RM:412) or riding an existing moment, *"it is attested during release and/or work package attestation"* (FR:261-272, which the operator said binds every later design question; RM:36 unamended). **ruling**
7. **Two "stories".** RM uses *story* for the work package (the story level) and for the feature package's content (*"the story of why they belong together"*). Name them apart. **ruling**
8. **Does a work package keep its own freeze** now that its REQ baseline sits on its orders (RM:626-628; C:444)? **ruling**
9. **The runtime's roles against the positions.** `dispatcher` was in the census role set and was dropped without a ruling (TX:298, 521); `QAI` is a dispatch role missing from RM:680's closed set; `SingleDriver` has no position (#1353), and ro14 ruling 9 bars it from repair work while ro12 ruling 175 lets it book repair entries; `Implementer` against the craftsman (ro12 ruling 175 left the tension standing); `Restoration` and the two craftsman sub-positions are not mapped one to one. **ruling**
10. **Captain** is listed among the positions (RM:675) and defined nowhere. Define it or drop it. **ruling**
11. **A FIX's source and the issue's classification.** The taxonomy walk sent *"a FIX's source"* and *"the GHI's kind"* to the conceptual model (TX:1225-1228), which ruled the class axis (behaviour, process, life-cycle data in a `class:*` label, CM:397-420); § 13.4's *classified* state names a scheme no ruling of the walk made (TX:1217-1218). Carry the conceptual model's class axis into § 13, or rule otherwise. **ruling**
12. **What the canon range is.** TX:3 says W1 to W95 are canon; RM:396 and AM:35 say W1 to W86; § 13 already uses W88, W90 and W91. Rule whether W87 to W95 are adopted. **ruling**
13. **Lane.** T24 is *"settled by canon"* (the outcome's `user_facing`; a repair package's own lane; the ADR lane retires), but § 13 never mentions lane, and `AGENTS.md` § Gate Covenant still keys lanes on ADR-scoped CLI change (TX:524). Carry it into § 13. **ruling**
14. **Are the eleven families fixed or provisional?** W83 and decision 8.3 state them; the hexagonal run holds them provisional until REQs show the subdomains (operator: *"These are VERY IMPORTANT and I am disappointed that they are not canonized"*, HX:2287-2313). **ruling**
15. **What the release record names:** the closed work packages and issues (ro4:22, 44) or the completed work orders (RM:366-367; C:192). **ruling**
16. **The one proof path.** W18 rules one path; two exist: `req_proof_recorded` (never written) and the acceptance store (720 rows, OBPI-shaped). Which becomes the one? **ruling (design)**
17. **Who builds the work order.** W21 and W22 are RP-12's, W20 is RP-5's, the validator waits on RP-14 (*"until RP-14 moves construction onto the order"*); the code refuses a work order today. Name the one owner and order of building. **ruling (sequencing)**
18. **ADR identity.** W71 ruled `ADR-nnnn-<slug>`, but AM:146-147 still puts ADR identity *"at the order's opening against H2's RP-6 (W84)"*. Confirm W71 settles it. **ruling (confirm)**
19. **An outcome in more than one feature package.** *"at most one for now"*, with a revisit condition (FR:235-246). Confirm it stands. **ruling (confirm)**
20. **Visit and package kinds.** A maintenance visit is not a third package kind (W46), and a scheduled check's RTS package is *"generated from the level"* (W32); how a check-level visit's chores become records is unruled (with item 2). **ruling**
21. **The pipeline's unit.** Gate 5 sits at the order (W36), as it sat at the OBPI; the `gz wp` run verbs and RP-14's ruling 4 run dispatch, acceptance and accept per **package**. Does the successor of `gz-obpi-pipeline` walk one work order from opening to Gate 5, or one work package? And what replaces the plan and the plan audit for an order (Part 8a.2)? **ruling**

### 9.2 Stale text that canon already settles (repair, no ruling)

| Where | Stale text | Settled by | Source |
|---|---|---|---|
| RM:36 | feature package value *"attested by a human at the release or work package attestation"* | W36 (but see 9.1 item 6) | RM:412 |
| RM:40 | work order id *"ruled 2026-11-05 as `ORD-<NN>-<slug>`"* | W30 | RM:560 |
| RM:42 | a task carries *"the REQ ids it drives"* (plural) | W22 | RM:429 |
| RM:323 | redirect and terminate *"returning the REQ to the package unbound"* | W7, W8 | RM:424-427 |
| RM:368, 377 | a repair order freezes once *"its REQ"* is known; the repair requirement *"held on its repair package"* | W6, W13 | RM:417-428 |
| RM:374, 390-391 | the base requirement carries *"revision"*; *"`revision` counts editorial amendments only"* | W28 | RM:183, 722 |
| RM:340, 410; TX:65 | bare *level* | W53 | RM:715 |
| RM § 13.2, § 13.4 *Today* | package kind `delivery`, `ORD-` grammars, two-digit TAG/ENT/DSC | landed since | code |
| C:184, 186, 205-208, 444 | work package closes through Gate 5 per outcome; one outcome | W20, W36 | RM:413 |
| C:1236-1237; ro12 rulings 2, 14, 22, 44 | a repair package *returns to service* | W85 | RM:413, 435-439 |
| C:2336 | a package closes only when all its lines are cleared, against RP-8 closing with two lines handed over | the 2026-12-06 regrading | C:1784-1786 |
| C:2498 | grade *deferred*, outside the closed set | RM:661 | |
| C:256 | a squawk *"closed on its order's close"* | W11 | RM:453 |
| ro4:13, 23; ro5:27, 36 | Gate 5 at the work package | W36 | RM:357, 413 |
| ro5:76; ro14:39, 170 | a revision resets proof | RP-12 ruling 31; W28 | RM:181 |
| ro5:93 | `WP-01` tranche 5 *in flight* | closed 2026-10-29 | ro12:597 |
| code | `WorkPackageRung` six values; `change-order` answers; *fix-cycle* comment; `--alias O<n>`; *"one series"* help text | W27, W43, W19, W90, W29 | events.py; parser_wp.py |

Dated records (the R&D pages, the taxonomy page, the handoffs) keep their words; the contradictions the R&D readers found inside them (for example RWO:205's *"A GHI fixed at the gate needs no package"* against W10, or CK:1105's *"we can retain gzkit's work package and they can bundle repair orders, work orders, release package"* against W29 and W80 and CM:940-972) are settled by the later rulings and need no repair.
