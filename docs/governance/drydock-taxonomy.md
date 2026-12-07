# Work and Repair Taxonomy (dated record)

> **Closed 2026-12-07 as a dated record.** Its rulings, W1 to W95, are canon in the requirements
> model's [§ 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14), the one home of the
> work, repair and catalog taxonomy (W14), folded under W35's contract amendment. This page keeps
> each ruling's question, its options and the operator's verbatim words; where it and § 13 differ,
> § 13 governs. The status paragraph below is the draft's, kept as written.

> **Status: DRAFT for the operator's rulings, 2026-11-22. High consequence.** Not canon. It
> gathers in one place every level, record, identifier, short name, closed set and term of art
> that gzkit's work and repair structure uses today. For each it gives where it is defined, where
> code holds it, and where the places disagree. The open points are numbered **T1 to T35** for
> rulings. Where this page and a ruled source disagree, the source governs until a ruling here
> says otherwise.
>
> **Why it exists.** Opening RP-12's repair order 5 showed that the drydock's own packages and
> orders have no record in the system the drydock built. The operator, 2026-11-22: *"if this
> isn't documented in one place, we are in trouble already"*; *"this is a HIGH CONSEQUENCE
> document and decision set, this is meant to bring sanity out of the dry dock - high priority"*;
> *"we'll review ALL of the taxonomy (make sure it is thorough and exhaustive), and then settle
> this, finally and once-and-for-all."* Insight scope `drydock-formalism`.
>
> **How it was gathered.** The first draft (sections 1 to 6, `dd6cc87cc`) was measured by reading
> the code, the stores and the canon pages. The exhaustive pass of 2026-11-22 ran seven read-only
> tracks, A to G. Each track read its sources whole, checked every term against the 2,463 booked
> rulings (`gz handoff rulings`), and marked each term **ruled**, **sourced**, **contradicted** or
> **unsourced**. Its tables, verbatim quotations and line citations are kept as dated records
> under [`drydock-taxonomy/sources/`](drydock-taxonomy/sources/gather-G-naming-lineage.md). This
> page is their synthesis, and a source row governs where this page summarizes it.

## 0. What the gathering found, in brief

- **The level table holds.** Nothing later than its ruling contradicts the four levels of
  2026-11-03 (§ 1). The trouble lies around it, in five places:
  1. Older names that were never withdrawn from the surfaces that carry them.
  2. One word ruled in several senses.
  3. Code that was never brought up to the ruling.
  4. Sub-units below the task that the 2026-11-02 strata ruling retired and practice kept.
  5. Gate 5, found at four levels.
- **Naming was ruled again and again.** The lineage (§ 6) holds 73 naming rulings dated 2026-08
  to 2026-11-22. A second, complete ladder was ruled on 2026-10-05: engineering order, change
  proposal, task card and block. Its parts were retired one at a time, and the program page and
  the pool ADR that state it were never amended.
- **The terms and their status**, by track:

| Track | Domain | Term rows | Ruled | Sourced | Contradicted | Unsourced |
|---|---|---|---|---|---|---|
| A | drydock vocabulary, change ladder | 119 | 89 | 15 | 14 | 1 |
| B | control roles, personas, positions, crosswalk, the constitution | 119 (+28 rejected synonyms) | 66 | 37 | 13 | 3 |
| C | the RP-n pages' self-names and sub-units | 17 pages, 30 unit names | — | — | 23 contradictions | — |
| D | REQ kinds and specializations, records, gates, lanes, kinds, states, undo verbs | 117 | 52 | 24 | 40 | 1 |
| E | ledger events, alias mechanisms, identifier census | 107 events, 10 alias mechanisms, 28 identifiers | — | — | 10 contradictions | — |
| F | R&D, insights, GHI labels and states, chores, receipts and runs, handoff and ceremony files, the hexagon map | 165 | 71 | 67 | 17 | 10 |
| G | the naming lineage | 73 rulings | — | — | 24 unresolved supersessions | — |

Read for this page directly: `docs/governance/GovZero/charter.md`, whole (119 lines), the sole
authority for gate definitions (§ 5.4).

## 1. The four levels

Canon: `docs/governance/ieee/requirements-model.md` § 12, the level table (operator, 2026-11-03:
*"the table needs to kept and associated as canon - it captures the design very well"*; lineage
row 58).

| Level | Construction | Repair | Decides | Who |
|---|---|---|---|---|
| Epic | Feature package | Return to service package | why; value delivered, or seaworthiness | Operator |
| Story | Work package | Repair package | the cohesive grouping of orders; scope and footprint; initiation | Operator |
| Order | Work order | Repair order | the REQ-to-task binding; the freeze; inspection and buy-back; **Gate 5** | Coordinator, inspector, operator |
| Action | Task | Task | one recorded action, its measure, its (V) mark | Craftsman |

**What sits beside the levels** (requirements model § The records, § 7, § 12). The levels are the
work; three records frame it, and two more record and show it:

- **The catalog** says what must be true: PRD → family (`SES`) → capability (`SES1`) → outcome
  (`SES1.4`) → REQ (`REQ-1207`), with a feature file for each user-facing outcome. **The ADR**
  records one architecture decision, a peer of the catalog, never its parent.
- **The Release Package** says what is planned to ship. Its identifier is the version. It holds
  which outcomes a version is planned to carry and the repair packages it carries, and it may
  carry completed work orders from a work package that is not complete (operator, 2026-11-03:
  *"c - it is possible that a release package includes some completed work orders from a work
  package without completing the whole package, this is the decoupling we were working
  towards."*). It is mutable while a target. The ledger's release record is the shipped claim.
- **The input sets the release.** New construction and a remodel go to a Release Package, as a
  minor. A repair and a refactor go to a patch.
- **The ledger** records what happened, and **the backlog board** is a view of it, never edited.

Text that disagrees on the release:

- `templates/release_package.md` advances REQ states with `REQ-C0000` and `WP-0000` grammars
  (D C7).
- `adr-lifecycle.md:253` tags a release by the highest validated feature ADR (D C33).
- The 2026-10-05 ladder's *block* for the release was never withdrawn from the program page or
  the pool ADR (lineage row 12) (T14).

Canon already rules all three, and each has an owner in the drydock (read 2026-11-22):

- The template retires under RP-4 ruling 7: *"the package is a catalog record, not a document"*
  (`harbor-ro4-release.md:30`).
- The release-tag rule goes with RP-4 tranche 4, which retires the ADR-as-carrier text in
  `adr-lifecycle.md:227-277` (`harbor-ro4-release.md:44`).
- *Block* goes with RP-6 item 2, which corrects *"release → block"* in the ladder records
  (`harbor-ro6-canon-retirement.md:12, 44`). RP-6 leaves the pool ADR as is, because a pool entry
  is an intention (`:17`); that pool ADR is T14's.

All three are open because the owning work has not landed: *"Nothing of RO-4 has landed"*
(`harbor-ro4-release.md:56`).

The successions it rests on (lineage rows 56 and 57; operator, 2026-11-03: *"work package is the
mADR successor, the WO is the OBPI successor"*; *"A wins because you elevate the feature pack to
"epic" and keep the WP (mADR) as a story"*).

**Text that defines these levels otherwise, still live:**

- **The constitution's Order.** `command-doctrine.md:66-67` defines it as *"How command reaches
  the work: a standing order binds every position; a tasking order binds one work package"*, one
  order for the whole package (B 15) (T1).
- **The constitution's maintenance visit.** `command-doctrine.md:167-168` makes it *"a scheduled
  work package of the operator's own design"*, a third kind the store cannot hold (B 17) (T23).
- **The construction side's three names.** It is called *construction* (level table), `catalog`
  (the REQ specialization) and `delivery` (the package `kind`) (D C16) (T23).
- **Gate 5 sits at four levels.** By the source:
  - the order (§ 12);
  - the package close (`events.py:1819,1826`, RP-12 ruling 77, WP-01's close);
  - the outcome into `validated` (`events.py:1764`);
  - ADR and OBPI closeout (`charter.md:74-80`).

  The constitution also makes Gate 5 *the* return to service (`command-doctrine.md:68-69`) (T12).

## 2. Record identifiers

| Record | Identifier today | Grammar defined in | In the store, 2026-11-22 |
|---|---|---|---|
| PRD | `PRD-…` | identity seam (prefix) | live |
| Constitution | `CONSTITUTION-…` | seam (E census) | live |
| Family | three-letter mnemonic, `SES` (ruled 2026-10-30, lineage row 37) | requirements model § The records, § Family schemes | **single letters** `X H C M P D R G A L Q` in `data/catalog/families.json` and in the seed shipped to adopters, `src/gzkit/catalog_seed.json` (T8) |
| Capability | family + number, `SES1` | requirements model; its store `capabilities.json` and its `catalog capability` verb are ruled, not built (D C36) | **no store file exists** |
| Outcome | capability + dotted number, `SES1.4`, exactly three levels | requirements model; `OUTCOME_CODE_PATTERN` (`models/catalog.py:40`) accepts **one letter at any depth** (`H1`, `H1.4.2`) | 0 (T8) |
| Catalog REQ / repair REQ | `REQ-<n>`, area-free; `specialization: catalog \| repair` | seam `CATALOG_REQ_ID_BODY` | 0; a repair REQ **does** resolve through the seam, its `WP-` package as parent (E C8) |
| Legacy REQ | `REQ-<semver>-<NN>-<NN>` | seam | in OBPI briefs |
| Work package / repair package | `WP-<NN>-<slug>`, kind in the `kind` field (`delivery \| repair`) | `WORK_PACKAGE_ID_PATTERN`, `models/catalog.py:46` (RO-5 ruling 6, 2026-10-25) | 1: `WP-01-astral-toolchain` (repair, alias `RO-9`, closed) (T2) |
| Work order / repair order | `ORD-<NN>-<slug>`, kind read from its package | `ORDER_ID_PATTERN`, `models/catalog.py:49` (RP-12 ruling 43, 2026-11-05) | **0** (T3, T5) |
| Return to service package | **none** | none: no record, event or verb (#1303) | none (T6) |
| Feature package | *"to be named when its store lands"* | requirements model | none (T7) |
| Task | `TASK-<semver>-<NN>-<NN>-<NN>`, or `TASK-<slug>[-#<ghi>]` | seam (the slug form is classified, never resolved) | commit trailers in four spellings (T29) |
| ADR | `ADR-x.y.z-<slug>`, `ADR-pool.<slug>`; the classic ADR's `ADR-[0-9]{4,}-<slug>` is ruled, not landed (RP-6 H5) | seam | live (T33) |
| OBPI (legacy order) | `OBPI-x.y.z-NN-<slug>` | seam | live |
| Event | `EV-…` | `IDENTITY_MODELS`, not `IdKind` (E C9) | live |
| Release Package | the version | requirements model | live |
| Amendment | `AMD-<semver>-NN`, `REQ-<semver>-ANN-NN` (ruled 2026-09-27) | design-amendment R&D; ADR-0.40.0 | not built (T19) |
| Engineering order, change proposal | `EO-<semver>-<slug>`, `ECP-<slug>` (ruled 2026-10-05) | identifier migration program; `ADR-pool.identifier-ladder-migration` | never built; EO retired 2026-10-17 (T14) |

The identity seam (`src/gzkit/core/models.py`, `IdKind`) knows four kinds: **ADR, OBPI, REQ,
TASK**. `IDENTITY_MODELS` holds five, adding `EV`. The `gz validate --id-seam` witness scans only
those kinds, so at least nine drydock parse sites have none. The grammars live in three homes:
`core/models.py`, `models/catalog.py` and `events.py`. Folding them into one seam is sized at
about nine new kinds, nine grammar constants and six mint functions (E § 3a) (T9).

### 2.1 How a REQ relates to its place in the catalog (review called for in W2)

Read 2026-11-22 against the requirements model and `src/gzkit/models/catalog.py`, whole.

Canon: a catalog REQ is a member of exactly one outcome. The outcome sits in one capability, and
the capability in one family. The REQ's id is area-free (`REQ-1207`), so its place is the
`member_of` field and never the id. A work package draws REQs from any outcomes (amended
2026-11-03), and the order binds REQs to tasks.

Code, against that:

1. **The chain above the outcome is a string, not a record.** `member_of` names an outcome code.
   The capability exists only as that code's prefix, because no capability store is built. The
   family is a one-letter field (`Family.code`, pattern `^[A-Z]$`, *"The family's one letter"*).
   Nothing checks that `SES1` exists or that `SES` is a family.
2. **The outcome pattern takes any depth**, so `member_of` accepts `H1` (a capability's shape) or
   `H1.4.2` (four levels).
3. **A delivery package names one outcome.** `WorkPackage.outcome` is a single code, the
   2026-10-30 reading (*"one dated attempt to deliver one outcome"*). The 2026-11-03 amendment
   says a work package draws REQs from any outcomes.
4. **The order holds no REQs.** The REQ-to-task binding the level table gives the order lives
   only in its `frozen` event (ruling 46, thin record). The R&D ruled the order *"a real record
   with an id, an ordered task list, its REQ bindings"* (C 18). No task event can name an order
   (E C4).
5. **A repair REQ sits on the package, not the order.** `RepairReq.held_on` is a `WP-` id, and
   its only catalog link is an optional `aligns_to` a catalog REQ.
6. **Two other REQ forms place themselves by id.** The legacy `REQ-<semver>-NN-NN` encodes its
   ADR and OBPI. `REQ-C<n>` (executive decision 1, 2026-10-16) is still kept as design input
   (T35).
7. **The construction side has no orders yet, by ruling.** A delivery package holds no orders and
   keeps the five package states until RP-14 moves construction onto the order (RP-12 rulings 2,
   44 and 103). Until then a construction REQ has no order to bind it, so the level table's Order
   row is built for repair only.
8. **Stale docstrings in the same file**: *"task cards"* (`procedure`), *"Drydock names such as
   `RO-9`"* (`aliases`), *"its family letter"* (`OUTCOME_CODE_PATTERN`).

**Owners, read 2026-11-22.**

- RP-11 (`harbor-ro11-intake.md`, rulings 3 to 7, tranches 1 to 3) owns items 1 and 2: the
  three-letter re-code, the exact three-level pattern
  `^[A-Z]{3}[1-9][0-9]*\.[1-9][0-9]*$`, the capability records and the outcome's `source` and
  `modules`. Its tranche 1 does not list the seed shipped to adopters,
  `src/gzkit/catalog_seed.json`, which holds the single letters too: a gap in RP-11's scope.
- RP-5 ruling 7 owns the outcome's `withdrawn`.
- RP-14 owns the derived `validated` (RP-12 ruling 78).
- `member_of` is held to an existing outcome by `catalog_edges.py:186`.

## 3. Drydock records

| Record | Identifier | Defined in |
|---|---|---|
| Tag (tag-out log) | `TAG-<NN>-<slug>` | `src/gzkit/events.py` `TAG_ID_PATTERN`; RP-12 ruling 111 |
| Maintenance-record entry | `ENT-<NN>-<slug>` | `ENTRY_ID_PATTERN`; ruling 169 |
| Discrepancy | `DSC-<NN>-<slug>` | `DISCREPANCY_ID_PATTERN`; ruling 169 |
| Dispatch | `D-<16 hex>` | `DISPATCH_ID_PATTERN`; RP-12 ruling 1, built in O1 |
| MX session | a UUID | the marker |
| Change order (as numbered on pages) | `CO-1` to `CO-7` | page prose only; 0 `work_package_changed` rows (C gap-fill) |

The ids differ in digit width. The seam's ids take exactly two digits and the drydock ids two or
more, and two slug grammars stand side by side (E).

## 4. Short names and aliases

| Name | Means | Held where | Problem |
|---|---|---|---|
| `RP-0` to `RP-15` | the drydock's repair packages | the contract's § Repair orders table; the `harbor-roN-*.md` pages | not in the store; `gz wp show RP-14` fails (#1302); RP-0 has no page (T4, T30) |
| `RO-n` | the old name of those packages, an alias since 2026-11-03 | live text of every RP page but RP-12; `gz wp new --alias` help; `aliases` on WP-01 only | never resolved (#1302); the operator's *"RP-12/RO-5"* (2026-11-22) uses `RO-5` for an order, colliding with RP-5's alias (T3) |
| `O1` to `O9` | RP-12's repair orders | the kit page | *"build orders, not ledger orders"* (ruling 165); their Gate 5s are dated prose (T5) |
| tranches of RP-2 to RP-15 | what the 2026-11-02 strata made repair orders | each page | only RP-12 recut its tranches as orders; the others have no order record, freeze or Gate 5 (C 17) (T5) |
| `WO-1` to `WO-11` | work packages before 2026-10-16 | dated rows | retired 2026-10-16 (*"retire it, work package everywhere"*); requirements model § 2: *"a retired code is never reused"* (T3) |
| legacy `WP-1` to `WP-16` | the same packages renamed 2026-10-16, each keyed to a GHI | the contract (RP-1 and RP-7 rows, *"WP-16's effectiveness read"*) | a second `WP-` series beside `WP-01-astral-toolchain` (G 21) (T2) |
| an order alias | any word, such as `O2` | `ORDER_ALIAS_PATTERN` (ruling 43); ruling 49: *"resolves with the package beside it"* | no order exists; `gz wp order` matches the exact id only (E C2) |
| bare sub-ids | `F2`, `R1` to `R3`, `H1`, `T0` | RP-7, RP-13, the classic-ADR record, the contract's 2026-10-17 rulings | each names two or three different things (C 10, G 22) (T30) |

Ten alias mechanisms exist (E § 2). Three bear on T9:

- the free-text `WorkPackage.aliases`, with one instance, `RO-9`;
- `Order.aliases`, with none;
- the `artifact_renamed` fold, with 187 rows over ADR and OBPI ids.

Nothing resolves the first two.

## 5. Closed sets and vocabularies

### 5.1 What the drydock built (`src/gzkit/events.py` unless named)

- **Package states:** `initiated → frozen → commenced → accepted → closed`; a repair package
  uses `initiated → closed` (ruling 44). **Order states:** `opened → frozen → commenced → accepted
  → closed`.
- **Gate 5 decisions:** `proceed, redirect, pause, terminate`. **Exits:** `reopen, departure,
  hold, terminate`. `proceed`, `pause` and `hold` mean different things in these sets and in the
  handoff decision `proceed | pause | hold | revert` (F C8) (T31).
- **Change ladder:** canon has **four rungs**: pen and ink, change order, attachment and
  supplement. Alteration and departure from specification are separate records (RP-5 spec:57;
  kit:26). `WorkPackageRung` codes **six values** (`events.py:1787`), which the first draft
  copied (A 10) (T20).
- **Dispatch roles: six**, not four. They are `Implementer, SingleDriver, Repair, Restoration,
  SpecReviewer, QualityReviewer` (`work_package_run.py:87-94`). The reviewer is also named
  `"Reviewer"` (`pipeline_dispatch.py:31`) and split into spec and quality sub-roles in
  `roles.py:130` (B 3, 5) (T22).
- **Tag:** class `Danger | Caution`; position hung `off | advisory | recording`, found adds `on`;
  source `order-work | standard-disconnect | mel-bypass | surveillant-stop`; surface kind
  `validator | check | hook | path`; check level `C | D`.
- **Discrepancy:** grade `blocks-return-to-service | due-by-event`; source `left-broken |
  inspector-rejection | found-in-work`.
- **The out-of-service condition:** one state, level `hangar | drydock`; the marker's older
  `mode` `mx | safe` reads as its alias, and `mx_session_opened` still writes `mode` (E C7). Ruled
  2026-11-02 as synonyms with *one* depth, yet the code keeps two levels (A 1) (T17).

### 5.2 Drydock vocabulary (track A: 119 terms, 89 ruled)

Its terms of art are ruled and live:

- drydock, hangar, out of service, standby level, dock trial, sea trial, handback, transfer of
  custody, return to service, MEL with its (M) and (O) entries;
- seaworthiness, harbor pilot, pilotage chart, passage log, carry, sealed footprint and held REQ.

Contradicted:

- **Sea trial:** two approved forms against Part 0's fresh install only (A 3).
- **Handback:** whether the ratified handback comes before the exit (contract exit 9) or after it
  (doctrine, skill) (A 4). The same word is also used for a subagent's report back
  (`mx/discrepancies.py`, A 19) (T26).
- **Who opens and closes the hangar:** rulings 447 and 448 say the agent, *"Standing from this
  session forward"*; the skill, doctrine, contract and rule say the operator (A 17) (T25).
- **The floor:** the doctrine lists Gate 5, ledger, PII, the PRIME DIRECTIVE and no-control-removed;
  `mx/invariants.py` lists gate5-attestation, secrets, operator-pii, ledger and grader-gaming
  (A 9) (T25).

Unsourced: `quay`, found only in two superseded passage-log rows.

`src/gzkit/commands/mx_cmd.py` was read whole for this page (657 lines). It sides with the skill
on T25: *"The agent never opens the hangar on its own"* (line 5); *"Only the operator renews the
lease"* (line 606). It mixes two vocabularies in one function: `--mode must be mx or safe`
(line 324) beside *"--level drydock requires --contract"* (line 277). It prints the one condition
under two names, *"Safe mode opened"* and *"MX session opened"* (lines 390, 512) (T17).

### 5.3 Control roles, positions and personas (track B: 119 terms, 66 ruled)

- **Control roles.** The census defines gate, safeguard, tripwire, alarm, monitor and dispatcher
  (`census-code-controls.md:66-71`). That is the auditor's reading, and no operator ever ruled on
  it.
  - **Tripwire:** the census's *"any other blocking check"* against RP-10's *"does not stop the
    work … it records"*.
  - **Alarm:** the census's *"only announces or warns"* against RP-10's *"An alarm stops the work"*,
    which the doctrine's alarm test and `gzkit.mx.alarms` follow.

  RP-13 rulings 5 and 8 make the role label a ruled field of every MEL entry, so these contested
  definitions carry weight (B 1, 2, 13) (T21).
- **Positions.** The positions are craftsman, QAI/inspector, coordinator, surveillant, operator,
  captain, crew and orchestrating session, all ruled. No ruling maps the seven persona files to
  them.
  - `main-session` *"executes pipelines"*; the coordinator *"performs no work itself"*.
  - The craftsman performs the repair (A4), and the runtime gives that work to `Implementer`;
    ruling 175 *"leaves [it] standing"*.
  - Ruling 175 admits SingleDriver on an order, and `work_package_run.py:514` refuses SingleDriver
    on every repair package (B 4, 10) (T22).
- **Not built, though ruled:** the crosswalk JSON (`data/maintenance_crosswalk.json`), the term
  witness, the four kit personas, `gz-repair-pipeline`, and the QAI and surveillance dispatches.
  All are owed to RP-12 O6 and O8.
- **Rejected synonyms (28), each with its ruling** (B § 5a). Some are still live:
  - *punch list*, in the safe-mode banner itself (`mx/awareness.py:39`) and in `mx-mode.md`;
  - *fix cycle*, in kit rulings 57, 72 and 132, `count_fix_cycles` and `events.py:1793`;
  - *register*, in the gz-mx skill;
  - *restoration contractor*, in the WP-01 store.

  *Task card* is a rejected synonym under ruling 21 and was dropped on 2026-11-03, yet it is still
  in `models/catalog.py:218` and the decomposition matrix.

### 5.4 Gates, lanes, kinds and states (track D: 117 terms, 40 contradicted)

- **The charter.** `charter.md` is the *"sole authority for gate definitions"*. It defines Gate 5
  as ADR closeout and OBPI completion, with the closeout terms Completed, Completed — Partial and
  Dropped. It knows no order and no package, and none of the order-level decisions `proceed,
  redirect, pause, terminate`.
  - It says Gate 1 *"applies to all work"*, against an outcome with zero or more ADRs (D C26).
  - Its reference `config/governance_manifest.json` does not exist.
  - Its header reads *Last reviewed 2026-01-08*, but it was edited on 2026-10-10.
- **Gate 5 universality** (ADR-0.0.36) is contradicted by three sources:
  - `obpi-runtime-contract.md` and `obpi-transaction-contract.md` (heavy and foundation only);
  - `gate5-architecture.md:10` (*"code-documentation-intent alignment for Heavy lane work"*);
  - the manifest's `lite: [1,2]`. That one is ruled, so the conflict left is with the charter's
    lite *"1, 2, 5"* (D C1).
- **Lane's home.** Lane is keyed on the ADR (`AGENTS.md`), on the outcome's `user_facing`
  (§ 10), and on repair packages only (`catalog.py`). Gate 4 is bound to the heavy lane in one
  source and to `user_facing` outcomes in another (D C25, C27) (T24).
- **The pool.** It is *"intentions, not ADRs"* with an entry status `Pulled` (2026-10-25). Against
  that, `AGENTS.md` makes it an ADR kind and `adr-lifecycle.md` allows status `Pool` only. Its id
  is `ADR-pool.<slug>` in code and `ADR-0.2.0-pool.<slug>` in the lifecycle page (D C21, C22,
  C38) (T14, T33).
- **ADR states, OBPI states and the undo verbs.** Five state sets disagree. A dropped closeout
  ends `Deprecated` in one module and `Abandoned` in another. OBPI runtime states number 6, 7 or
  8 by source. `AGENTS.md` says *"Two verbs undo a completion"*, and the code has five. Repudiation
  *"reverses, it does not retire"* by ruling, yet it is listed among the terminal events
  (D C18 to C31) (T34).
- **REQ kinds and their checks** (BEHAVIOR, SUPPORT, STRUCTURAL-FENCE). Catalog and repair
  `REQ-<n>` cannot be resolved or checked by the fence resolver or `--req-kind-discipline`; it
  always reads `unproven-fence`. `proof_status` has three vocabularies. The doc and the code
  disagree on what the SUPPORT and STRUCTURAL-FENCE brief checks require (D C8 to C15) (T34).
- **The catalog's outcome.** Its ruled fields `withdrawn`, `modules` and `source` are missing from
  the model, which has `extra="forbid"`. `validated` is *"derived, not attested"* by § 12, yet
  requires an attestor in code (D C4 to C6, C37).

### 5.5 Ledger events (track E: 107 types)

- **78** of the 107 types record work or repair at some level. **29** have no ledger row: every
  order, tag, entry, discrepancy and dispatch event, `work_package_changed`,
  `outcome_transitioned` and `req_proof_recorded`.
- Only `WP-01-astral-toolchain` has package events: 5 transitions and 2 issue closes.
- **No event exists at the Epic level.**
- **TASK events cannot name an order.** They require `obpi_id` and `adr_id`, against RP-12
  ruling 46, *"A task binds to its order by its own ledger events naming the order"* (E C4).
  `tasks.py` chains task → REQ → OBPI → ADR (F C24) (T29).

### 5.6 R&D, GHI, chores, receipts, files, hexagon (track F: 165 rows)

- **"Work order" means a GHI** in `rnd-discipline.md:301`, `agents-md-map-doctrine.md`, the
  `ghi-author` description, `ghi-close` and `chore-class-system.md`. It is the order level in
  `rnd-discipline.md:432` and § 1 (F C1, C25; G 4) (T15).
- **"Freeze"** is fenced out of R&D (*"do not import it"*), yet it is a package and order state
  (F C2) (T31).
- **Run** has six senses, and the acceptance "run id" is a `WP-` or `ORD-` id. **Block** has
  three: the release, the token block and `gz wp block`. **Package** is also the hexagon's Python
  package (F C7, C9, C21) (T31).
- **The hexagonal specification holds both mappings** of what the work package succeeds, and
  neither is retracted: OBPI → work package (lines 906-914), and *"the work package is the old
  mADR, the work order is the old OBPI"* (line 2066) (F C5, C23).
- The **receipt-id grammar** has three forms, and the strict regex rejects ids the code itself
  mints (F C15).
- `enhancement`'s GitHub description, *"New feature or request"*, contradicts the correction
  doctrine (F C10).
- Labels defined nowhere in canon: `chore`, `session-handoff`, `emergency` and
  `recovery-prerequisite`.

### 5.7 The RP-n pages' sub-units (track C)

Thirty unit names are in use: tranche, act, stage, step, item, change order (CO-n), order, O-n,
task, task card, phase, ruling n, refusal n, open point, F-n, T0, R-n, H-n, dock trial, sweep,
flight, probe, inspection, and lean or heavy version, among others.

- **The 2026-11-02 strata.** That ruling made the repair order what a tranche was and the task
  what an act was, and *tranche* and *act* retired. Practice since:
  - RP-12 writes *"O2 task 3 act 1"*;
  - RP-14 and RP-15 still cut tranches;
  - the contract itself ruled *"RP-15 as tranche 6"* on 2026-11-12.

  That makes a fifth level beneath the task (C 16, G 7) (T13).
- **The passage log** files every row under "Act". It has no rows for RP-12's rulings 1 to 205
  or its O1 to O4 work, although § Records still requires one per act (C 20, 21) (T28).
- **The pages' file names** are `harbor-roN-*.md`. Two pages share `ro7` and two share `ro9`, and
  RP-0 has no page (C) (T30).

## 6. The naming lineage

Full table: [`sources/gather-G-naming-lineage.md`](drydock-taxonomy/sources/gather-G-naming-lineage.md),
73 rulings with the operator's verbatim words, what each supersedes and whether it says so.

The main line, in order:

| Date | Ruling | Lineage row |
|---|---|---|
| Aug–Oct | a GHI *is* the work order | 1 |
| 2026-10-05 | the artifact ladder: change proposal `ECP-`, engineering order `EO-`, **OBPI → work package**, task card, block | 8 |
| 2026-10-16 | work order retired, *"work package everywhere"*; the Release Package named | 21, 23 |
| 2026-10-17 | the engineering order rung retired; R1, *"the repair order mirrors the work package"* | 24, 25 |
| 2026-10-18 | `WP-<NN>-<slug>`; *"a retired code is never reused"* | 28 |
| 2026-10-25 | RO-5 ruling 1, *"A repair order is a work package"*; one `WP-` series for both kinds | 31, 32 |
| 2026-10-30 | the four records; work package = the OBPI's successor; three-letter families | 37 to 40 |
| 2026-11-02 | repair strata (tranche → repair order, act → task, both words retire); four levels on both sides, **work order returns**; return to service package | 46, 47, 50 |
| 2026-11-03 | `RP-n` replaces `RO-n`; card dropped; **work order = the OBPI's successor, work package = the mADR's**; epic and story; **the level table is canon**; return to service a separate act; Gate 5 at the order | 52, 53, 55 to 59 |
| 2026-11-05 | `ORD-<NN>-<slug>` for both kinds; the order alias | 61, 62 |
| 2026-11-20 | O1 to O9 are build orders, not ledger orders | 66 |

**Unresolved supersessions (G § 3 and gap-fill, 24 items).** Each is either *silent*, where two
rulings conflict and neither cites the other, or *unapplied*, where the later ruling was explicit
but the surfaces stating the earlier one were never amended. The *unapplied* ones are listed in
§ 7.1; the *silent* ones are decisions in § 8.

## 7. What the gathering found that needs no new ruling

### 7.1 Unapplied: a later ruling governs and the surface still states the earlier one

Canon already rules these. The surfaces are corrected to the ruling named, routed under **T10**,
and no choice is put.

| # | Stale statement | Where | Ruling that governs |
|---|---|---|---|
| U1 | "work order" retired | `safe-mode-doctrine.md:52`; `doctrine-merge.md:141-142` | 2026-11-02/03, work order returns (rows 47, 56) |
| U2 | "a repair order is a work package" / "each order is a repair package" | `safe-mode-doctrine.md:52, 67`; contract § Purpose 78-84, § Repair orders "Order" column, its own § Rulings of 2026-11-03 line 1023; `safe_mode_contract.md:10`; `harbor-ro5:21`; `harbor-ro15:8` | 2026-11-02 strata (row 46); level table (row 58) |
| U3 | `RO-n` in live text | every RP page body, RP-12's included (its line 55, *"RO-13's F1"*; corrected 2026-12-07, W35); `parser_wp.py:272` help | 2026-11-03, `RP-n` replaces `RO-n` (row 53) |
| U4 | work package = the OBPI's successor | `identifier-migration-program.md`; `ADR-pool.identifier-ladder-migration.md`; `doctrine-merge.md` Part 0 safe-mode term, Part III, statement line 2; `hexagonal-specification.md:906-914` | 2026-11-03 (row 56) |
| U5 | engineering order "ruled" | program; pool ADR (lines 9, 24, 83); `doctrine-merge.md:435, 632` | 2026-10-17, rung retired (row 24); RP-6 owns it |
| U6 | task card | program:18; pool ADR; RP-5 title; `safe_mode_contract.md:89`; `obpi-decomposition-matrix.md`; `models/catalog.py:218`; WP-01's `procedure` | 2026-11-03, *card* dropped (row 55) |
| U7 | Gate 5 *is* the return to service | `command-doctrine.md:68-69`; matrix A2 | 2026-11-03 Option A, a separate act (row 59) |
| U8 | "one exceptional period through harbor, drydock and sea trial" | `AGENTS.md` (through its corpus); `doctrine-merge.md:131-132` | corrected 2026-10-17 (`safe-mode-doctrine.md:103`) |
| U9 | sea trial = fresh install only | `doctrine-merge.md:136`; `safe_mode_contract.md:117` | the contract's two approved forms (*"Make the two an OR"*) |
| U10 | retired terms in live use: punch list, register, fix cycle, restoration contractor, `restorer` | `mx/awareness.py:39`; `mx-mode.md:144`; gz-mx skill:90, 231; kit rulings 57, 72, 132; `events.py:1793`; WP-01 store; `ledger_producer_probe.py` | B′, B11, C5, ruling 21 |
| U11 | the MX log *is* the maintenance record | `mx/log.py:1` | kit ruling 166 (the log is the view) |
| U12 | Gate 5 heavy and foundation only | `obpi-runtime-contract.md`; `obpi-transaction-contract.md`; `gate5-architecture.md:10` | ADR-0.0.36 |
| U13 | Part I "copied byte for byte" | `doctrine-merge.md:11-12, 478` | the constitution's 2026-10-10 amendments |
| U14 | the classic ADR id `ADR-<n>` | `requirements-model.md:34`; program:19 | RP-6 H5, owned by CO-2 |
| U15 | Gate 5 at the package's close (2026-10-29) | the settled-ruling corpus, unmarked under *"do NOT re-open"* | 2026-11-03, Gate 5 at the order (row 52) |

### 7.2 Ruled and not yet built (owed work, already planned)

- The three-letter recode, in the store, the pattern and the shipped seed (T8).
- `RP-n` resolution (#1302).
- The return to service package (#1303).
- One depth for hangar and drydock (#1304).
- The capability store.
- The outcome's `withdrawn`, `modules` and `source`.
- Order alias resolution (ruling 49).
- The task's binding to its order (ruling 46).
- The crosswalk and the term witness (rulings 20 and 21, O8).
- The operator's verbatim words in place of a typed approver (ruling 32, witness row 14, O5).

### 7.3 Defects found in flight, not taxonomy

Filed 2026-11-22 through `ghi-author` on the operator's *"file them as GHIs first"*, each with its prior-art lookup; the issue number leads each row.

| # | Defect | Evidence |
|---|---|---|
| X1 | **#1351.** `next_id` mints a work-package number from the store alone, so a number the ledger holds can be reissued | `work_package_store.py:31` against `order_store.py:43-44` (E C3) |
| X2 | **#1350 (operator question: OBPI-0.0.26-04 REQ 1 asserts the retired mechanism).** `gz chores propose-ghi` calls `gh issue create` directly, skipping `ghi-author`'s prior-art lookup | `chores_propose_ghi_cmd.py:91-109` (F C14) |
| X3 | **#1345.** the audit report looks for `closeout/CLOSEOUT.md` (0 files), not `ADR-CLOSEOUT-FORM.md` (79 files) | `audit_cmd.py:124` (F C17) |
| X4 | **#1352.** an ADR attested by audit receipt may derive Pending or Accepted, not Completed: free text overwrites `attestation_status` and the derivation matches three tokens (read, not run) | `ledger.py:1244-1250` (D C43) |
| X5 | **#1346.** the closeout-ceremony skill names a state file, a folder layout and a runbook path that do not exist | the skill:105, 415; `references/folder-structure.md` (F C18 to C20) |
| X6 | **#1349 (the rule's list, not the code; open ruling (11)).** `gz wp attach` runs `gh issue edit`, which is not on the allowed list | `work_package_github.py:82` (F C11) |
| X7 | **#1353 (a conflict between rulings 175 and RP-14 ruling 9, for the operator).** the SingleDriver arm of ruling 175 is unreachable | `work_package_run.py:514-515` (B 4) |
| X8 | **#1354.** `derive_obpi_semantics` never reads `superseded`, `parked` or `blocked_on_operator` | `obpi_lifecycle.py` (D C42) |
| X9 | **filed as evidence on #1188, its duplicate.** the charter links `config/governance_manifest.json`, which does not exist | `charter.md:119` |
| X10 | **Withdrawn 2026-11-22; the narrower real defect filed as #1355 on the operator's *"A"*.** The draft said RP-6's status, *"Nothing of RO-6 has landed"*, is stale against 190 `TASK-ro6-` commits. The GHI drafting read showed 190 of 194 carry the free-text trailer `TASK-ro6-classic-adr` stamped on unrelated work, only 6 concern RP-6, and nothing of RP-6 has landed: the status is true (C 13 is wrong) | `harbor-ro6-canon-retirement.md` |
| X11 | **#1347.** requirements-model decision 1 (REQ grain) is missing; the numbering starts at 2 | `requirements-model.md` (D) |
| X12 | **#1348.** the strict receipt regex rejects `arb-meta-receipt-bind-…` and `arb-red-…` ids the code mints | `step_reporter.py:21-25` (F C15) |

## 8. Decisions for the operator

T1 to T11 are the first draft's, sharpened by the gathering; T12 to T35 are what the exhaustive
pass adds. Each is put one at a time, with its options and a recommendation, and recorded in § 9.

| # | Decision | Today |
|---|---|---|
| T1 | **Ruled W26: the table stays canon, and the constitution's tasking order is correct as written.** Keep § 1's four levels and names as canon, and amend the constitution's *Order* (*"a tasking order binds one work package"*) to them | canon since 2026-11-03; the constitution defines Order otherwise |
| T2 | **Ruled W29: `WP-` and `RP-`, each kind its own sequence.** Package identifiers: one `WP-` series for both kinds, or the kind spelled in the id (`RP-` repair, `WP-` work); and what becomes of the legacy `WP-1` to `WP-16` | one `WP-` series (RO-5 ruling 6); the operator, 2026-11-22: *"I am happy for RP/RO and WP/WO"* |
| T3 | **Ruled W30: `WO-nnnn-<slug>`, `RO-nnnn-<slug>`; four-digit minimum, six for `TASK-`.** Order identifiers: one `ORD-` series, or the kind spelled (`RO-` repair, `WO-` work); whether *"a retired code is never reused"* binds work identifiers; and what becomes of the old `RO-n` and `WO-n` | one `ORD-` series (ruling 43); `RO-n` is RP-n's alias; `WO-n` retired |
| T4 | **Settled by W29: records.** The contract's `RP-0` to `RP-15`: records in the store, or short names resolving to records | prose; #1302 open |
| T5 | **Ruled W31: every unit, past and open; past Gate 5s only on re-attestation.** Which repair orders are ledger records: RP-12's O1 to O9, the tranches of the other packages, and when O1 to O4's prose Gate 5s reach the ledger | prose until O9's carry (rulings 10, 165); the R&D ruled the order *"a real record"* |
| T6 | **Ruled W32: `RTS-nnnn-<slug>`, the contract its specification.** The return to service package: its identifier, its record, the operator's act, and whether the drydock contract is that package | none; the doctrine calls the contract it, the contract does not |
| T7 | **Ruled W33: `FP-nnnn-<slug>`.** The feature package's identifier | unnamed |
| T8 | **Settled by W2 and RP-11 ruling 4; RP-11's, its scope widened under T10.** Family and outcome codes: apply the three-letter recode of 2026-10-30, with the depth rule, to the store, the pattern and the shipped seed | single letters in code, store and seed |
| T9 | **Ruled W34: one domain module of identifier value objects, a correction under RP-2.** One identity seam: every identifier in §§ 2 to 4 resolves through it, with its witness | four kinds; three grammar homes |
| T10 | **Ruled W35: one contract amendment and a revision per owning package.** The route for § 7.1's fifteen corrections: one contract amendment, change orders per package, or GHIs | unrouted |
| T11 | **Ruled W14: the requirements model.** Where the ruled taxonomy lives as the one home, and what witnesses it | nowhere |
| T12 | **Ruled W36: Gate 5 at the order, defined once in the charter.** Gate 5's home: the order alone, or also the package close and the outcome; and the charter's closeout terms against the order's decisions | four homes in text and code |
| T13 | **Ruled W37: nothing below the task; act only as a named position act.** Below the task: apply the retirement of *act* and *tranche*, or rule a named sub-unit | retired 2026-11-02 and still in use |
| T14 | **Ruled W38: the ladder retired whole; the pool is intentions, not ADRs.** The 2026-10-05 ladder: retire the whole of it (EO, ECP, task card, block) and amend the program and the pool ADR; and whether the pool is ADRs or intentions | parts retired one by one; the pool ADR unamended |
| T15 | **Ruled W39: the GHI sense retired; a GHI carries a problem report.** "Work order" meaning a GHI: retire that sense, and name what a GHI is in the taxonomy | both senses live |
| T16 | **Ruled W40: a squawk is one reported discrepancy; the GHI is its write-up.** Squawk: one meaning (a GHI; a hangar visit on a reason; answered on the line) | three rulings |
| T17 | **Settled by canon (2026-11-02, 2026-11-03); built under #1304.** Hangar and drydock: one depth as ruled 2026-11-02, or the two levels the marker field and the code keep; and the standby level | ruled one; built two |
| T18 | **Ruled W41: the letters are the check levels; a visit is named by its subject.** Letters A to E (maintenance visits) against A to D (check levels) | both live |
| T19 | **Ruled W42: the catalog absorbs the amendment; `AMD-` retires unbuilt.** The amendment (`AMD-`, ruled 2026-09-27) against the change ladder and the superseding REQ | never reconciled; `AMD-` was planned for an amendment ADR numbered `ADR-0.40.0` "as the queue stands" (`design-amendment.md:741`), never authored; the ledger's `ADR-0.40.0` is an unrelated ADR of 2026-03-28 |
| T20 | **Ruled W43: a supplement is a new package record naming its parent; the rest settled by canon.** The change ladder: four rungs or six; the supplement's record; whether a change order may change a contract row; the numbering of `CO-n` | canon four, code six |
| T21 | **Ruled W44: alarm and tripwire keep RP-10's senses; the census role set is the MEL role field, its colliding names renamed interlock and annunciator.** Control roles: the senses of tripwire and alarm (and dispatcher), which MEL entries are keyed on | the census's reading, unruled |
| T22 | **Ruled W45: a position is obligation, authority and responsibility, a persona is disposition; the crosswalk binds them and the dispatch record names both; one reviewer position with spec and quality sub-roles; the craftsman is a position, repair and restoration its sub-positions.** Positions, personas and dispatch roles: the mapping of each persona file to a position, the reviewer's name, the craftsman against `Implementer` | unmapped |
| T23 | **Ruled W46: the side is construction and its package the work package, store kind `delivery` renamed `work`, `catalog` kept as the REQ specialization; the maintenance visit settled by W41, not a third kind.** The construction side's one name (construction, catalog, delivery), and whether the maintenance visit is a third kind of package | three names; the store holds two kinds |
| T24 | **Settled by canon (2026-10-18, RO-5 tranche 1): construction work takes its lane from the outcome's `user_facing`, which binds Gate 4 (`requirements-model.md` § 10, decision 10); a repair package holds its own lane (`catalog.py`, `WorkPackage`); the ADR lane retires, and `AGENTS.md` § Gate Covenant's wording is the coupled surface the model names.** Lane's home: the ADR, the outcome's `user_facing`, or the package | three homes |
| T25 | **Ruled W47: the operator rules and the agent acts through the skill; the floor is `GATE5_INVARIANTS`, and what safe mode never suspends is the floor plus the conduct rules and the level-pinned checks.** Who opens and closes the hangar (rulings 447 and 448 against the skill and the doctrine), and the floor's one list | contradicted |
| T26 | **Ruled W48: `gz mx exit`'s re-run, then the handback, then the flag closes on the operator's return-to-service words; the subagent's report is the dispatch report.** The handback: before or after the exit, and the subagent's "handback" renamed | contradicted |
| T27 | **Ruled W49: different acts; the briefing gates no work, and the record is validated.** *"The briefing gates nothing"* (the constitution) against kit ruling 19's turnover gate | contradicted |
| T28 | **Ruled W50: the passage log closes as a dated record; the maintenance record is its successor, one entry per task; no backfill.** The passage log: rows per act after *act* retired, and RP-12's missing rows | stale since 2026-11-04 |
| T29 | **Settled by W22 and W30: a task's parent is its one REQ or FIX and its start event records the order it ran under; a commit carries `Task: TASK-<n>`, six digits minimum; legacy forms frozen. The four live spellings and TASK events requiring `obpi_id` and `adr_id` are defects owed on T10's route.** The task trailer for order work, and the task's ledger binding to its order | four trailer spellings; TASK events lack `order` |
| T30 | **Ruled W51 in part: pages renamed `RP-nnnn-<slug>` (*harbor* allowed in the slug) behind a path-alias map; RP-0 gets its own page. Sub-ids settled by the conceptual-model R&D (2026-12-06): none survives as an identifier.** The specification pages' file names (`harbor-roN`), RP-0's page, and how sub-ids are namespaced | unruled |
| T31 | **Ruled, word by word (W52): *order* (W26), *level* (W53), *run* (W54), *block* (W55), *package* (W56), *repair* (W57), *freeze* (W58), *proceed* (W59, no change), *pause* (W60, no change), *hold* (W61, no change), *departure* (W62, no change), *terminate* (W63, no change), *advisory* (W64, no change), *clearance* (W65, no change), *gate* (W66, no change), *sortie* (W67, no change), *checkpoint* (W68, no change), *dispatch* (W69, no change). Qualified where the senses mislead; latitude for natural language (W58, W59).** The overloaded words: order, level, run, block, package, repair, freeze, proceed, pause, hold, departure, terminate, advisory, clearance, gate, sortie, checkpoint, dispatch | each with two to six senses (A, B, F collisions) |
| T32 | **Ruled W70: supersession is a field of the decision event (Movement D); until it lands, three forward notes through `--settled`.** The settled-ruling corpus: mark a superseded ruling under its *"do NOT re-open"* banner | three unmarked instances found (B 14) |
| T33 | **Ruled W71: the ADR id is `ADR-nnnn-<slug>` under W17 (H5's editions standing); a pool entry is a feature package in draft status (record W73, draft exit W74, real ADRs W75, converted after return to service under a GHI W76).** The ADR and pool identifiers: `ADR-[0-9]{4,}-<slug>`, `ADR-pool.<slug>` against `ADR-0.2.0-pool.<slug>` | ruled in RP-6, not applied |
| T34 | **Ruled W77: reconciled in full, the legacy states as RP-14's migration map, live canon on W35's route, the REQ-kind checks as live.** The legacy vocabularies (ADR and OBPI states, undo verbs, REQ kinds and their checks): reconcile them now, or freeze them as legacy with their contradictions owned by RP-6 and RP-14 | 40 contradictions in D |
| T35 | **Ruled W24 and W72: `REQ-C<n>` withdrawn; the feature package supersedes the 2026-10-17 ruling's no-feature-bundle part, its other two parts standing.** `REQ-C<n>` (executive decision 1, 2026-10-16) against `REQ-<n>`, and the *"no separate document"* rulings against the feature package (G 23, 24) | silent |
| T36 | **Ruled W78: `GZ-<maj>.<min>.<patch>-<slug>`; `RP-` is the repair package's alone.** The Release Package's identifier, and the `RP` collision: *repair package* and *Release Package* both abbreviate to RP. The contract's own diagram already labels the Release Package node `RP` (`harbor-pilotage-candidate-2026-10-15.md:116`). The operator, 2026-11-22: releases are *"where we DO use semver so it would likely NOT be RP but rather use something like gzkit (or GZ-) maj.min.patch-slug"* | the version is the identity (requirements model); the template mints `RELEASE-{{version}}` |
| T38 | **Ruled W10.** One repair discipline in every condition: drydock, safe mode and line GHI work all run as repair package → repair order → FIX + task (operator, 2026-11-22: *"this discipline works for dry dock, safe mode and "normal" GHI work I would imagine"*). What differs by condition: the epic (a return to service package only when the marker is open), whether one GHI is a package of one order, and Gate 5 on a line order | line GHI work leaves one `fix(…): (GHI #N)` commit and no record |
| T39 | **Ruled W79: a line repair order closes on the independent reviewer's confirmation, not Gate 5; W36 carries the exception.** Gate 5 on a line repair order, against `AGENTS.md` § Attestation's *"a GHI needs no completion attestation"* | line GHIs close on a reviewer subagent |
| T40 | **Done W13**, in the requirements model § The store. The catalog store documented in one place: every file under `data/catalog/`, its kind, its writer verb and its schema (W12) | spread over `harbor-ro3`, `harbor-ro5`, the kit and the model docstrings |
| T37 | **Settled by the conceptual-model R&D (2026-12-06, funded): *ruling n* is retired as a unit and each former sub-id has a record (`docs/rnd/conceptual-model.md` § decision · the sub-ids are settled).** Numbered rulings on each package's specification page (RP-12 holds 205, RP-11 holds 11), cited as *"RP-11 ruling 4"*: a fourth id family, scoped by page, never in the store or the identity seam | prose only |

## 9. Rulings

Each ruling is recorded here with its question, the options put and the operator's verbatim
words, as it is made. Rulings made during the walk-through are numbered W1 onward. T1 to T35 are
put after it.

- **W1 (2026-11-22, step 1).** The question: what happens to the three surfaces that disagree on
  the release (the template, `adr-lifecycle.md`'s release-tag rule, *block*)? Two options were
  put: leave them with their owners, RP-4 ruling 7, RP-4 tranche 4 and RP-6 item 2 (recommended),
  or fix them ahead of RP-4's sequence. Operator: *"agreed, leave them with their owners"*.
- **W2 (2026-11-22, step 2b).** The operator confirmed the catalog and ADR identifiers, and called
  for two reviews. Verbatim: *"family, those single letters are superseded. capability, yes.
  outcome, yes. REQ - yes. but how does a REQ relate to its place in the catalog? there seems to
  be drift here. We need review. ADR - yes."* On the identity seam: *"this is insane and all over
  the place (looks like terrible drift to me)"*. The REQ review is § 2.1. The seam is T9, carried
  with the operator's reading of it as drift.
- **W3 (2026-11-22, disentangling link 2).** The question: where does a catalog record's parent
  link live, given decision 2's *"Codes are never derived into parentage: the catalog holds the
  relationships, and a code's spelling proves nothing"* and the family lookup's `o.code[0]`
  (`trust_audits/catalog.py:121`)? Three options were put:
  - A: a field on each record. The capability carries `family`, the outcome carries
    `capability`, and a validator holds each parent to a record and the code to its parent.
    Recommended.
  - B: the code is the link, which reverses decision 2.
  - C: membership lists on the parent.

  Operator: *"A, a field on each record"*. RP-11's tranches 1 and 2 (the re-code and the
  capability records) are where it lands. Neither names the field today, so this is a change to
  RP-11's scope, routed with T10.
- **W4 (2026-11-22, direction).** On being shown that a package's specification page divides its
  work by numbered rulings, tranches and acts, the operator said, verbatim: *"those rulings are
  not good. We should have Repair Package, that contains Repair Orders. Repair Orders can then
  have tasks (and perhaps repair REQs?). Let's get that clear first"*.
- **W5 (2026-11-22, direction).** Shown how the drydock's work came to live in page prose, the
  operator said, verbatim: *"we are in safe mode, we need to (other than spent ledgers), "nuke
  the planet from orbit, it's the only way to be sure"-level repair here. This vibe coding is very,
  very poisonous and destructive. Agents kept vibe coding this because we allowed it and an
  agent's "copy cat" tendencies are very, very strong and certain."* and *"Let's get this
  repair-side hierarchy down first before we worry about an 8-step rectification plan."* The repair
  is total: everything except the spent ledger. The repair-side hierarchy is settled first.
- **W6 (2026-11-22, the repair hierarchy).** The hierarchy as the operator stated it: a repair
  package contains repair orders, and a repair order contains its tasks. The question put was
  where the repair requirement lives:
  - A: in its repair order. Recommended.
  - B: on the package, as built under RP-12 ruling 45.
  - C: both.

  Shown that A mirrors the construction side's work while a catalog REQ lives in the catalog,
  the operator named a new concept. Verbatim: *"okay, then we need a new concept, how about
  FIX?"*, and, confirming the agent's reading (*FIX as the repair requirement, its own `FIX-<n>`
  series, living in the repair order, sharing the base requirement's shape and proof path*):
  *"yes, that's the concept ==> fix is the repair requirement, otherwise, we have a bad name and
  semantic collision."* This reverses RP-12 ruling 45's one shared `REQ-<n>` sequence.
  `REQ` names a catalog requirement only.
- **W7 (2026-11-22, FIX question 1).** The question: does a FIX belong to exactly one repair order,
  and what becomes of it under each Gate 5 outcome? Three options were put:
  - A: one order at a time. On proceed it holds. On redirect it moves to the superseding order by
    a ledger event and is re-frozen there. On pause it stays. On terminate it is withdrawn with
    the order, the GHI stays open, and a new attempt writes a new FIX that may `supersedes` it.
    Recommended.
  - B: terminate returns it to the package unbound, as ruling 30 reads today.
  - C: bound by several orders over its life.

  Operator: *"A, one order at a time"*. This amends RP-12 ruling 30's terminate clause (*"its REQ
  returns to the package unbound"*). *Amended by W8*: on a redirect no FIX moves.
- **W8 (2026-11-22, FIX identity).** The operator, verbatim: *"a fix is unique to the RP/RO it
  lives within (we may find ourselves fixing something again in the future)."* So a FIX lives in
  one package and one order for its whole life and is never reused, and a later repair of the
  same thing is a new FIX carrying a `repeats` link to the earlier one, distinct from
  `supersedes`. The question put, on the tension with W7's redirect clause:
  - A: a redirect writes new FIXes in the superseding order, each `supersedes` its counterpart,
    and the redirected order's FIXes close with it as superseded. Recommended.
  - B: keep W7's move, unique to the package only.

  Operator: *"A, a redirect writes new FIXes (the referene chains will help with traceability and
  analyses)"*.
- **W9 (2026-11-22, FIX question 2).** The question: how do GHIs and FIXes relate? Three options
  were put:
  - A: one GHI yields many FIXes; each FIX answers exactly one GHI, which its package carries;
    a recurrence is a new GHI and a new FIX with `repeats`. Recommended.
  - B: a FIX may answer several GHIs.
  - C: one GHI, one FIX.

  Operator: *"A"*.
- **W10 (2026-11-22, T38 and the check levels).** The question: does canon stand as one repair
  discipline at every level (repair package → repair order → FIX + task), with A and B on the line,
  C and D out of service, and the alarm test deciding (`safe-mode-doctrine.md`, the four check
  levels, ruled 2026-11-03)? Or do C and D also run on the line? Operator, verbatim: *"yes, and I
  wanted that to be solidly confirmed as we now have an organizational discipline for repair work
  that gzkit has never had. All GHI work for repair was woefully ad hoc and sometimes that is not
  useful. This is an emerging discipline that is much better."* T38 is ruled. Line GHI work joins
  the discipline. T39, Gate 5 on a line order, stays open.
- **W11 (2026-11-22, FIX question 2b).** The question: when does a GHI close? Three options were
  put:
  - A: when every FIX answering it holds. The close comment cites each FIX and how its order
    closed, the order's close standing as the review. Recommended.
  - B: the FIXes mark it resolved and a separate `ghi-close` reviewer pass closes it.
  - C: at its package's close.

  Operator: *"A"*. This amends `ghi-close`'s review-closes step (decision B12) for a GHI worked
  through the repair discipline: the order's close is the review on record.
- **W12 (2026-11-22, the store).** The operator asked: *"are we really using all of these .json
  files to hold the entire structure? not critiquing, but this seems new to me."* Shown:
  - the three layers: records under `data/catalog/`, state only in the ledger, views composed;
  - RP-3 ruling 1, *"One file per kind (Rec.)"*, 2026-10-21;
  - that JSON as the format was never put as its own question.

  Operator: *"it stands for now, finish FIX question 3 - (that design is fine, I hope it is
  well-documented)"*. Measured 2026-11-22, it is not documented in one place. `harbor-ro3` §
  The store describes four files, `harbor-ro5` the work packages, the kit the orders, and the
  model docstrings the rest. No page describes the whole store (T40).
- **W13 (2026-11-22, FIX question 3).** The question: where are FIXes stored? Three options were
  put:
  - A: their own file, `data/catalog/fixes.json`, each FIX naming its `order`, with no `package`
    field. Recommended.
  - B: nested in each order's record.
  - C: their own file naming both `order` and `package`.

  Operator: *"A, and for God's sake, please tighten up that documentation, NOW. Where is the
  canonical and collated location for the documentation for these things? I am increasingly
  finding that they are strewn all about."* The store is collated the same day in
  `docs/governance/ieee/requirements-model.md` § The store, and `harbor-ro3` points there. T40 is
  done.
- **W14 (2026-11-22, T11).** The question: where does the ruled work, repair and catalog taxonomy
  live as its one home? Three options were put:
  - A: the requirements model, each ruled part folding into it, the RP-n pages becoming dated
    records that point there, and a validator refusing a units-of-work term or id grammar
    defined elsewhere. Recommended.
  - B: a new canon page for work and repair.
  - C: this page as canon.

  Operator: *"A, the requirements model is the one home. however, also, we need a GIANT step back
  here... how disorganized is our big picture documentation of gzkit? I suspect it is a shambles
  right now."* T11 is ruled. Its witness is owed.
- **W15 (2026-11-22, direction).** Shown the documentation tree measured: 2,030 pages, 124 flat
  governance pages, no governance index, a `docs/README.md` map naming two of fifteen directories,
  38 of 238 governance pages in the site's navigation, and 183 pages claiming sole or canonical
  authority. Operator, verbatim: *"finish the taxonomy walk first, then open the R&D (this is most
  CERTAINLY dry dock fodder too, the vibe code kudzu is excessive and accelerating)."* So a
  documentation R&D run (`gz-rnd`) opens when this walk ends, and its outcome is drydock work.
- **W16 (2026-11-22, FIX question 4).** The question: the FIX identifier. Three options were put:
  - A: `FIX-<n>`, one sequence, never reused, minted from the store and the ledger. Recommended.
  - B: numbered within its order.
  - C: `FIX-<n>-<slug>`.

  Operator: *"A, FIX-<n> (however, what is the harm in anything having a slug? slugs are much
  friendlier to quick human examination, plus, for context and conversation, I can always refer
  to a briefer expression - REQ-99, FIX-1003. discuss)"*.
- **W17 (2026-11-22, one rule for every record id).** The harms were weighed: a stale slug,
  renames, long references, parse ambiguity. The question put: one rule for every record id, REQ
  and FIX included?
  - `PREFIX-<n>-<slug>`.
  - The slug is frozen at minting and starts with a letter.
  - The number is the key.
  - The short form `PREFIX-<n>` always resolves.

  Operator: *"yes, one rule for every record id"*. This amends `REQ-<n>` (area-free, no slug) and
  W16 to carry a frozen slug. The prefixes themselves stay T2, T3 and T36. Short-form resolution
  is the identity seam's (T9).
- **W18 (2026-11-22, FIX question 5).** The question: how is a FIX proved? Three options were
  put:
  - A: one path for REQ and FIX. `@covers` and the resolver accept both, the proof event (0 rows
    today) is renamed to name either, such as `proof_recorded` with an `obligation` field, and a
    FIX carries the same three kinds and rules. Recommended.
  - B: keep `req_proof_recorded` for both.
  - C: a separate FIX path.

  Operator: *"A, one proof path for both"*.
- **W19 (2026-11-22, FIX question 6).** C5 (2026-10-27) retired *fix cycle* for *rework* and
  *buy-back*, and about 25 live uses remain in `src/gzkit`. The renaming put, applying C5:
  - fix cycle → rework;
  - the fix-cycle bound → the rework bound;
  - the fix-cycle exit → the rework exit;
  - the `fix_cycles` field → `reworks`.

  Old ledger rows are read under their old field name, because the spent ledger is never
  touched (W5). Operator: *"yes, confirm the renaming as listed"*. *Fix* now names the FIX
  record and the ordinary-English `fix(…):` commit type only.
- **W20 (2026-11-22, disentangling link 5).** The question: a work package and its outcomes,
  given § 12's *"drawing REQs from any outcomes"* against the code's single `outcome` field. Three
  options were put:
  - A: no field, the outcomes derived from the REQs its orders bind.
  - B: a declared `outcomes` list set at initiation. An order binding a REQ outside it is refused,
    and widening it is a change order. Recommended.
  - C: keep one outcome.

  Operator: *"B, a declared outcomes list at initiation"*. The operator then asked: *"so does the
  catalog hold outcomes or requirements? I am confused"*.
  Shown: the catalog holds both, as two levels of one tree. Outcomes are what is delivered and
  what feature packages, work packages and Release Packages plan with. REQs are what must be
  true, what work orders bind and `@covers` proves. They meet at the derived `validated`.
  Operator: *"yes, that clears it up; go to link 6"*.
- **W21 (2026-11-22, disentangling link 6).** The question: does a work order's record list the
  REQs it binds? The R&D ruled the order *"a real record with … its REQ bindings"* (2026-11-02,
  *"a"*), and RP-12 ruling 46 ruled it thin, with *"no REQ list"* (2026-11-05, *"b"*). Three
  options were put:
  - A: the record lists the REQ ids it binds, editable while `opened` and fixed at freeze. The
    `frozen` event books each REQ at its revision, and a catalog REQ is bound by at most one open
    order at a time. Recommended.
  - B: keep ruling 46.
  - C: the record's list alone, with no baseline in the event.

  Operator: *"A"*. This reverses ruling 46's *"no REQ list"* and mirrors W13's FIXes.
- **W22 (2026-11-22, disentangling link 7).** The question: how does a task bind? Asked
  *"aren't tasks connected to a REQ or (now) a FIX?"*, the agent showed the whole hierarchy. Three
  options were put:
  - A: the task's parent is the one REQ or FIX it drives, and its start event records the order
    it ran under, as a fact. A validator holds the REQ or FIX to that order's list. Recommended.
  - B: the order as parent, the task naming one or more obligations.
  - C: the obligation as parent, with the order derived.

  Operator: *"A, a task under one REQ or FIX"*. By W17 the task's id is `TASK-<n>-<slug>`, and a
  commit carries `Task: TASK-<n>`. The legacy task forms stay frozen for past work.
- **W23 (2026-11-22, disentangling link 8).** The question: construction has no orders until
  RP-14 moves it from the OBPI to the work order (RP-12 ruling 2; RP-14 as amended 2026-11-03,
  *"RO-14's migration really runs from OBPI to work order"*). Explained: construction is suspended
  in safe mode, and the repair side's records come first. Two options were put: keep it with
  RP-14, with W17 and W20 to W22 added to RP-14's scope (recommended), or move it earlier.
  Operator: *"keep it with RP-14"*.
- **W24 (2026-11-22, disentangling link 9; T35, first half).** The legacy
  `REQ-<semver>-NN-NN` stays frozen under decision 2, and nothing was put on it. The question put:
  do the 2026-10-16 *"WP-4 shapes"* stop standing as design input? Those are `REQ-C<n>`, one
  `data/requirements_catalog.json` and feature areas. The contract's superseded section keeps
  them standing (*"Standing from it: the WP-4 shapes as civil-rule design input"*), and the
  requirements model replaced them on 2026-10-18. Operator: *"withdraw them"*. The contract's
  sentence is amended under T10's route. The template's `REQ-C0000` goes with RP-4 (W1).
- **W25 (2026-11-22, observation on step 5).** Shown Gate 5 in eight places: the order (canon),
  the charter (ADR and OBPI closeout only), the package close in code and RP-12 ruling 77, the
  contract's exit item 9, the outcome in code, the constitution (*"which is return to service"*),
  the unmarked corpus ruling of 2026-10-29, and the heavy-only OBPI contracts. The operator,
  verbatim: *"those were all over the place, not good - we have no consistent canonical
  manifestation of gate 5"*. This sharpens T12: Gate 5 needs one canonical definition, in the
  charter, matching the order.
- **W26 (2026-11-23, T1 and the word "order").** The question first put was to amend the
  constitution's *"a tasking order binds one work package"* to the level table. The operator, verbatim:
  *"a standing order seems to be a overarching rule or law, a tasking order is as you state. what
  is the issue?"*, then *"tasking order is the purpose or goal of the work package the way that an
  mADR would have had. and the work package and work order relationship is the mADR relationship.
  so, are we concerned that we are overloading the term 'order' too much?"* On that reading the
  constitution is correct as written. The tasking order is the work package's charge, recorded
  today as the operator's words on its `initiated` event, so no amendment is owed. The policy
  then put:
  - A: bare *order* means the Order level only.
  - *Standing order*, *tasking order* and *change order* are always written in full.
  - The unruled uses go: build orders, the contract's "Order" column, the *campaign order* and
    the *order of working*.
  - The constitution's § Terms "Order" becomes *Standing order* and *Tasking order*.

  Operator: *"this is the only one that needs discussion for possible removal: "Change order""*.
  The agent took that as A for the rest and asked the operator to confirm. Operator: *"yes,
  confirm A for the rest"*. T1 is ruled: the level table stays canon. T31 is ruled for *order*.
- **W27 (2026-11-23, the change order).** The rung's source is JFMM I-2.3.7's *revision*. It was
  renamed on 2026-10-26 (*"change order from dfars is worth mixing in"*; *"B avoids collision and
  fits"*) to avoid the REQ's `revision` field. Four options were put:
  - A: keep it in full.
  - B: *modification*.
  - C: back to JFMM's *revision*, with the REQ's editorial counter renamed, for example to
    `edition`. Recommended.
  - D: *amendment*.

  Operator: *"c"*. The ladder is pen and ink, revision, attachment, supplement. `CO-n` retires,
  and each change becomes a ledger event on its package. The REQ counter's new name is still to
  be ruled, and `edition` was only an example.
- **W28 (2026-11-23, the REQ's editorial counter).** The question: what replaces `revision` as
  the name of the counter of editorial amendments (RP-12 ruling 31) on a REQ and a FIX? Three
  options were put:
  - A: `edits`, matching RP-5's `catalog edit` verb and `catalog_edited` event. Recommended.
  - B: `edition`.
  - C: `errata`.

  Operator: *"a"*.
- **W29 (2026-11-23, T2, package identifiers).** Two options were put:
  - A: the kind spelled in the id, `WP-<n>-<slug>` for a work package and `RP-<n>-<slug>` for a
    repair package, each kind with its own sequence. RP-0 to RP-15 keep their numbers as
    records. `WP-01-astral-toolchain` becomes `RP-09-astral-toolchain`, with `WP-01` kept as its
    alias and never reused, so the first work package is `WP-02`. The `kind` field must agree
    with the prefix. Recommended.
  - B: one `WP-` series, as RO-5 ruling 6 has it.

  Operator: *"a"*. RO-5 ruling 6 is reversed. T2 is ruled.
- **W30 (2026-11-23, T3, order identifiers and id widths).** The agent first put
  starting-number and series options. The operator: *"ID-nnnn-<slug>? what about that? we
  already decided this earlier."* That was right: W17 ruled the shape, and RP-6 held ruling H5
  (2026-11-08) ruled zero-padded minimum widths. Padded, a new id never matches an old bare name
  (`RO-5`, `WO-3`, `WP-16`), so every sequence starts at `0001`. Asked *"i guess we run the risk
  of exceeding the namepace this way?"*, the agent answered that the width is a minimum, so a
  number grows past it. Measured: about 40 commits a day, so tasks would pass 9999 within
  months. Three options were put:
  - A: a four-digit minimum for every kind.
  - B: a four-digit minimum, and six for tasks. Recommended.
  - C: six for every kind.

  Operator: *"b"*. So:
  - work orders are `WO-nnnn-<slug>` and repair orders `RO-nnnn-<slug>`, each from `0001`, and
    RP-12 ruling 43's single `ORD-` series is reversed;
  - every record id is padded to at least four digits, and `TASK-` to at least six;
  - under W29 the repair package becomes `RP-0009-astral-toolchain`, with `WP-0001` its
    never-reused alias.

  T3 is ruled. T4 is settled by W29: RP-0 to RP-15 become records.
- **W31 (2026-11-23, T5, which repair work becomes records).** The limit stated: no Gate 5 goes
  on the ledger after the fact without the operator's words. Three options were put:
  - A: every unit becomes a record now, past and open. Each past tranche and O-number is minted
    as an `RO-nnnn` in its `RP-nnnn` with its commits as evidence. A past Gate 5 reaches the
    ledger only on the operator's re-attestation citing the dated prose, and until then the order
    is a discrepancy, as are RP-2's and RP-3's Gate-5-less closes. Open work (O5 to O9 and open
    tranches) is minted before any more work is done. Ruling 165 is reversed. Recommended.
  - B: only open work becomes records.
  - C: keep ruling 165.

  Operator: *"a"*. T5 is ruled.
- **W32 (2026-11-23, T6, the return to service package).** The doctrine already rules that every
  opening of the flag has one (an incident's written from diagnosis, where the drydock contract is
  that package; a scheduled check's generated from the level), and that return to service is the
  operator's act at its close. Three options were put:
  - A: a record `RTS-nnnn-<slug>`, one per opening of the flag, naming its specification (the
    contract document, or the check level) and the repair packages it carries. `gz mx enter`
    requires it (#1303). The operator's return-to-service words are its closing event, and the
    flag closes on it. This drydock is `RTS-0001-harbor-pilotage`, carrying `RP-0000` to
    `RP-0015`. Recommended.
  - B: the contract document is the record.
  - C: the MX session is the record.

  Operator: *"A"*. T6 is ruled.
- **W33 (2026-11-23, T7, the feature package's identifier).** Checked: neither `FP-` nor `FEAT-`
  is used, and the PRD's `FR-nnn` looks close. Three options were put:
  - A: `FP-nnnn-<slug>`. Recommended.
  - B: `FEAT-nnnn-<slug>`.
  - C: `FPK-nnnn-<slug>`.

  Operator: *"A"*. T7 is ruled. T8 needs no question: canon rules it (W2, *"those single letters
  are superseded"*; RP-11 ruling 4) and RP-11 owns it, with the shipped seed and W3's parent
  fields added to RP-11's scope under T10.
- **W34 (2026-11-23, T9, one identity seam).** RP-2 promised *"the keystone: one id-resolution
  seam shared by every reader"* and is marked closed, while the seam knows four kinds over three
  grammar homes. So this is a correction, owned by RP-2. Three options were put:
  - A: one seam for every record kind, as a correction under RP-2 reopened as `RP-0002`.
    Recommended.
  - B: keep three homes and add a witness.
  - C: a seam per family.

  The operator agreed to A and asked: *"doesn't all of this belong in config? or, do we need the
  grammar in code? if so, consolidatng into one package/module?"* Answered from the hexagonal
  specification's ruled value-object rule (*"A rule about a value is a method on its type"*;
  *"Raw strings with rules never enter the domain"*):
  - grammar is a domain rule, so it lives in code, not in adopter-overridable configuration;
  - there is one domain module of identifier value objects, one class per kind, each holding its
    prefix, minimum width, slug rule, `create`, short-form resolution and numeric ordering;
  - the table of kinds is derived from the classes;
  - the requirements model lists the kinds, witnessed against the code;
  - no id grammar goes in config.

  Operator: *"yes, A in code, one domain module"*. T9 is ruled.
- **W35 (2026-11-23, T10, the route).** What travels: the canon fold into the requirements model
  (W14), the corrections U1 to U15, the scope changes to RP-2, RP-4, RP-6, RP-11, RP-12 and RP-14,
  and the contract's own text. Three options were put:
  - A: one contract amendment (the operator's act) adopting the walk's rulings as canon and
    correcting the contract's text, plus a revision (W27's rung) on each owning package for its
    new scope, with each U-correction assigned to the package that owns its text. Recommended.
  - B: package revisions only.
  - C: a GHI per item.

  Operator: *"A"*. T10 is ruled. The execution plan follows the walk.
- **W36 (2026-11-23, T12, one canonical Gate 5).** Shown that RP-12 rulings 76 and 77 agree: the
  package close is an operator act with an attestor and no Gate 5 decision, and subagents are
  refused. Three options were put:
  - A: Gate 5 is defined once, in the charter, as the operator's attestation closing an order
    (work or repair) with proceed, redirect, pause or terminate. The package close is a separate
    operator act, and the leftover decision field goes. Return to service closes an RTS package
    and the value attestation closes a feature package, each a named act and not Gate 5. ADR
    and OBPI closeout terms are legacy until RP-14. The constitution's *"which is return to
    service"* is corrected (U7), the 2026-10-29 corpus ruling is marked superseded, and the
    heavy-only OBPI contracts are corrected (U12). Recommended.
  - B: Gate 5 at both the order and the package close.
  - C: Gate 5 at the package only.

  Operator: *"A gate 5 came at obpi closeout/completion"*. That is A, with its lineage stated:
  Gate 5 sat at OBPI completion, and the work order is the OBPI's successor. T12 is ruled.
- **W37 (2026-11-23, T13, below the task).** Three options were put:
  - A: apply the 2026-11-02 retirement, so nothing sits below the task. *Tranche* retires
    everywhere, the RP pages keeping it as dated history. *Act* survives only as a named act of a
    position (initiation, commencement, stop work, return to service). The banner and doctrine say
    *"every task is one commit with its `Task:` trailer"*. The maintenance record has one entry per
    task, each `ENT-` naming its task, and larger work splits into more tasks (W22). Recommended.
  - B: a named sub-unit, *step*.
  - C: *act* kept as a sub-unit.

  Operator: *"A"*. T13 is ruled.
- **W38 (2026-11-23, T14, the 2026-10-05 ladder and the pool).** *Engineering order* (U5), *task
  card* (U6) and *block* (W1) are already settled. Three options were put:
  - A: retire the whole ladder. `identifier-migration-program.md` becomes a dated record marked
    superseded by the level table. `ADR-pool.identifier-ladder-migration` is withdrawn, its intent
    fulfilled and replaced by this taxonomy. *Change proposal* and `ECP-` retire. A pool entry is
    an intention, not an ADR, entering construction only through RP-11's pool door, and
    `AGENTS.md`'s *"pool is an ADR kind"* is corrected. The pool's identifier and location are
    T33. Recommended.
  - B: retire the ladder and keep the pool as an ADR kind.
  - C: keep *change proposal*.

  Operator: *"A - and, i need a fresh handoff and git sync now"*. T14 is ruled.
- **W39 (2026-11-23, T15, "work order" meaning a GHI).** The GHI sense lives in
  `rnd-discipline.md:301` (*"a GHI is the work order and the receipt"*), the `ghi-author`
  description and body, `ghi-close` and `chore-class-system.md` (lineage row 1, Aug–Oct); the order
  sense in `rnd-discipline.md:432`, § 1 and W30. Three options were put:
  - A: retire the GHI sense. *Work order* names only the order level (`WO-`, a work package's
    order). A GHI is the carrier of a **problem report** (contractor kit B12: states recorded,
    classified, resolved, closed; *GHI* and *write-up* kept), repaired by FIXes in a repair order
    (W6, W9, W11). The surfaces carrying the old sense are corrected on T10's route (W35); the
    meaning of *squawk* stays T16's. Recommended.
  - B: keep both senses, told apart by context.
  - C: retire the GHI sense and leave the GHI unnamed in the taxonomy.

  Operator: *"A"*. T15 is ruled.
- **W40 (2026-11-23, T16, squawk).** Three senses stood (lineage rows 7, 27, 49): the GHI itself
  (2026-10-05; `maintenance-guide.md:99` widens it to *"GHI / ARB / insight"*); a hangar visit on a
  reason (2026-10-17); and a discrepancy answered on the line (2026-11-02, the doctrine as amended
  2026-11-03, `safe-mode-doctrine.md:15`). Row 49 never cited row 27. Three options were put:
  - A: a squawk is **one reported discrepancy**, the on-demand kind of maintenance against the
    scheduled A to D checks. Its write-up is the GHI, carrying the problem report (W39, B12); the
    alarm test decides where it is answered, on the line by direct repair or out of service. Row 7
    becomes *the GHI is the squawk's write-up*, its ARB and insight widening dropped; row 27 retires,
    superseded by the one-depth ruling of 2026-11-02. Live surfaces carrying a retired sense are
    corrected on T10's route (W35); the dated campaign plans are records and stand. Recommended.
  - B: squawk is a synonym for the GHI; the other senses retire.
  - C: retire *squawk*; *problem report* and *GHI* only.

  Operator: *"A"*. T16 is ruled. T17 needs no question: canon rules it. Hangar and drydock are
  synonyms and out of service is one state (`repair-work-organization.md`, 2026-11-02: *"These are
  synonyms for sure, so option A"*); what comes down within it is the check level's standard
  disconnect list, not a standby level chosen at the door (2026-11-03: *"each level means more
  disassembly and disconnection"*; `safe-mode-doctrine.md` § Out of service and the four levels).
  The two levels the marker, `--level`/`--mode` and the banners keep (*"Safe mode opened"* beside
  *"MX session opened"*) are the defect #1304 owns, its boundary covering every reader and banner.
- **W41 (2026-11-23, T18, the letters A to E against A to D).** The visits A to E of 2026-10-10
  (`renewing-vows/maintenance-visit-advice.md` § Advice 2: the light check, the debt check, the
  mining visit, the conformance sweep, control-surface coherence; *"the operator's label, not a term
  with a source"*) and the check levels A to D of 2026-11-02/03 (`repair-work-organization.md:343`,
  *"yes, adopt the four levels"*) share letters, neither citing the other, and their contents do not
  align. Three options were put:
  - A: the letters A to D name the check levels only. The visit letters retire; a packaged group of
    chores is a **visit**, a phase of a check at its level (*"a check may be phased into smaller
    visits"*), named by its subject, never by a letter. The dated citations of *"maintenance visit
    A 2026-10-10"* (`memory-hygiene/CHORE.md:86`, `check_memory_drift.py:45`) are records and
    stand. Each chore's level is the census's classification. Recommended.
  - B: keep the visits under their own ids (`V1` to `V5`) beside the check levels.
  - C: map the visits onto the check levels by letter.

  Operator: *"A"*. T18 is ruled.
- **W42 (2026-11-23, T19, the amendment).** The design-amendment R&D (2026-09-27) ruled the old
  REQ *"supersede[d] via ledger event"*, *"mark it, but not erase it"* (Q2), the ids `AMD-<semver>-NN`,
  `REQ-<semver>-ANN-NN` and `TASK-<semver>-ANN-NN-NN`, and *"build it now and map to the catalog
  later"* (Q10); none was built. Since then: requirements model § 12 (a change to the obligation
  *"revises forward into a new REQ that supersedes the prior, and the prior REQ stays whole with its
  evidence"*), W28 (`edits`), W27 (the package ladder), W16 and W17 (one id rule), W36 (Gate 5 at
  the order). Three options were put:
  - A: the catalog absorbs the amendment. A change to an obligation is a new REQ that `supersedes`
    the prior, which stays whole with its evidence (Q2 in catalog form); wording only is an `edits`
    bump; a package change is a ladder rung; the approving decision is Gate 5 at the order and
    applicability comes from the release package. `AMD-`, `REQ-<semver>-ANN-NN` and
    `TASK-<semver>-ANN-…` retire unbuilt, the catalog being Q10's mapping. The run's release
    ride-along (Q1) and its Gate 5 acknowledgement of an amendment go to their owners, RP-4 and the
    charter's Gate 5 (W36), on T10's route. Recommended.
  - B: keep `AMD-<n>-<slug>` as its own record kind grouping the superseding REQs.
  - C: leave it unreconciled until RP-4 and RP-6 land.

  Operator: *"A"*. T19 is ruled.
- **W43 (2026-11-23, T20, the change ladder).** Three parts are settled by canon. *Four rungs*:
  `harbor-ro5-work-packages.md` items 3 and 4 rule pen and ink, revision (W27), attachment and
  supplement as the rungs, and alteration and departure from specification as a separate pair of
  lists on the package, recorded on the same `work_package_changed` event; the code's six-valued
  `WorkPackageRung` is RP-5's defect on T10's route. *A contract row*: *"A change order never changes
  the contract"* (B1, DFARS 217.7103-6(b)); a row's text changes by contract amendment beside a
  revision on the owning package, W35's pairing. *`CO-n`*: retired by W27. The open part, the
  supplement's record, stood three ways: item 3, *"a new formal work package within the package"*;
  the 2026-10-28 ruling, *"A change order that changes the frozen test opens a new work package, a
  supplement"*; and `work_package_lifecycle.py:535-540`, which requires another work package the
  store holds. Three options were put:
  - A: a supplement is a new package record naming the package it supplements in a field (W3); the
    opening package stays whole with its frozen test and evidence. Item 3's wording is corrected on
    T10's route. Recommended.
  - B: a new formal work package section inside the same record; the reopening ruling and the code
    corrected.
  - C: a section within the boundary, a new record on a reopening.

  Operator: *"A (why is this important? are we being too pendantic?)"*. T20 is ruled.
- **W44 (2026-11-24, T21, control roles).** The census
  (`docs/rnd/contractor-kit/sources/census-code-controls.md:66-71`) classes each control as gate,
  safeguard, tripwire, alarm or monitor, an auditor's reading no operator ruled on. Two of its
  names mean the opposite of RP-10, which is in force: the census tripwire is *"any other blocking
  check"* where RP-10's tripwire *"does not stop the work … it records"*, and the census alarm
  *"only announces or warns"* where RP-10's *"An alarm stops the work"*, the sense the doctrine's
  alarm test and `gzkit.mx.alarms` follow. RP-13 rulings 5 and 8 make the role label a ruled field
  of every MEL entry, so the clash carries weight (§ 5.3). Three options were put:
  - A: alarm and tripwire keep RP-10's senses. The census role set stays the MEL role field with
    its two colliding names renamed, interlock for the census tripwire and annunciator for the
    census alarm, so a MEL entry carries a role and an out-of-service behaviour; the census's
    other roles stand. The code and doctrine already follow RP-10 and do not change. Recommended.
  - B: the census senses win; RP-10, the alarm test and `gzkit.mx.alarms` are reworded or renamed.
  - C: drop the census role set; MEL entries are keyed on something else, and the census stays an
    auditor's working note.

  Operator: *"A: RP-10 senses (Recommended)"*. T21 is ruled.
- **W45 (2026-11-24, T22, positions, personas and dispatch roles).** Put in three parts after a
  clarifying question. The operator asked *"what will actually distinguish a position, which a
  role, from a persona, which is a disposition?"*. Canon answers it: a position is *"An obligation
  and a role to fulfil it"* and the role *"has bounds and auspices, and the holder has no authority
  apart from it"* (`command-doctrine.md`, ruling of 2026-10-08); *"A position is told by its
  dispatch record"* (kit ruling 1), so a guard can refuse on it; a persona is traits, anti-traits
  and grounding, delivered as prompt lines by `pipeline_dispatch._persona_frame`, and no guard keys
  on it. The code collapses the two: `ROLE_PERSONA_MAP` keys a dispatch role straight to a persona
  file, and the persona files call themselves *"operating in the X role"*. Operator: *"yes on
  obligation/authority/responsibility (role) vs. disposition"*.
  - *The binding.* Options put: A, `data/maintenance_crosswalk.json` (owed to RP-12 O6 and O8)
    declares which personas may fill which positions, each dispatch record names both the position
    and the persona it was given, the persona files stop calling themselves roles, and
    `ROLE_PERSONA_MAP` becomes a reader of the crosswalk; B, the record only, any persona in any
    position; C, the code map stays the authority, rekeyed by position. Operator: *"A: Crosswalk +
    record"*.
  - *The reviewers.* The handoff's carried draft, *"the reviewer position is inspector"*,
    contradicted C3 (`docs/rnd/contractor-kit.md`, *"A: three tiers (Recommended)"*), which places
    the pipeline's spec and quality reviewers in the second-person tier, below and apart from the
    QAI's inspection, and *"A lower tier never satisfies a higher mark"*; it was dropped. Options
    put: A, one reviewer position at the second-person tier holding two sub-obligations, spec and
    quality, the dispatch roles spelled `SpecReviewer` and `QualityReviewer` everywhere and
    `pipeline_dispatch`'s bare `"Reviewer"` renamed; B, two peer positions; C, the position named
    *second person*. Operator: *"A: One reviewer, 2 subs"*.
  - *The craftsman.* The operator cautioned: *"be careful, some of the documentation we referenced
    called repair/drydock workers \"craftsman\""*. In JFMM the craftsman is a position: duties
    (I-1.6.11, I-1.7.9), a qualification (301, the prerequisite of the 303 QAI) and the (V) mark.
    A4's *"craftsman persona carrying the trade"* holds those duties; only what each position
    resists (*"bias toward the present shape"*, *"green by the wrong route"*) is disposition.
    Options put: A, the craftsman is a position in JFMM's sense with repair and restoration its two
    sub-positions, A4's duties move to the position and only the resistances stay persona, the
    crosswalk maps the runtime's `Implementer` dispatch on a repair package to the craftsman
    position so ruling 175 stands and no dispatch rule changes, A4's wording amended; B, as A with
    the persona renamed away from *craftsman*; C, A4 kept and JFMM's sense noted as a liberty.
    Operator: *"A: Craftsman = position"*.

  § 5.3's position list stands; A4's *"craftsman persona"* is read as the craftsman position under
  this ruling. The crosswalk, the dispatch record's persona field, the persona files' wording and
  the reviewer spelling are owed on T10's route. The SingleDriver arm stays with GHI #1353. T22 is
  ruled.
- **W46 (2026-11-24, T23, the construction side's name and the maintenance visit).** The visit part
  is settled by W41: a packaged group of chores is a visit, *"a phase of a check at its level"*,
  so the constitution's *"a scheduled work package of the operator's own design"*
  (`command-doctrine.md:167-168`) is corrected on T10's route and the store keeps two kinds. The
  name stood three ways: *construction* with *work package* at the story level (the level table,
  `requirements-model.md` § 12, canon), `delivery` (the package `kind`, `catalog.py:204`; kit
  rulings 44, 47, 61, 69, 76, 78, 103, 209 and 239, *"delivery package"*; *corrected 2026-12-07*,
  W35: this entry had cited rulings 80 and 81, which do not carry the phrase) and `catalog` (the REQ specialization, `catalog.py:123`). W29
  requires the `kind` field to agree with the `WP-` prefix. Three options were put:
  - A: the side is construction and its story package the work package; the store kind
    `delivery` is renamed `work` to agree with the prefix, and rulings 80 and 81's *delivery
    package* reads work package; `catalog` stays as the REQ specialization, naming the record
    that holds the REQ, not the side. Recommended.
  - B: the side is delivery, the kind kept, the level table's column renamed.
  - C: as A, with the REQ specialization also renamed `construction`.

  Operator: *"A: Construction / work"*. The `kind` rename is owed on T10's route. T23 is ruled.
- **W47 (2026-11-24, T25, who opens the hangar and the floor's one list).** Put in two parts.
  - *Who opens and closes.* Ruling 447 (2026-08-22, `.gzkit/handoffs/rulings.jsonl`): *"The agent
    opens and closes the MX hangar, not the operator (verbatim: "the mx system isn't going to work
    if you expect me to open and close it"). Standing from this session forward."* Later text says
    the operator: *"Entry: the operator invokes the `gz-mx` skill"* (`safe-mode-doctrine.md:98`,
    2026-10-16) and *"enters and exits through the `gz-mx` skill"* (the contract, 2026-10-17); the
    skill reads *"The operator operates this skill … The operator never types the verb"*, and
    `mx_cmd.py:5` *"The agent never opens the hangar on its own"*. Options put: A, entry, exit and
    lease renewal happen only on the operator's word and the agent performs them through the
    `gz-mx` skill, ruling 447 standing for who performs the act and the doctrine's and contract's
    *"the operator invokes"* amended to *"on the operator's word"*; B, the agent on its own
    judgment, the doctrine, contract and code amended; C, the operator runs it, 447 reversed.
    Operator: *"A: Operator rules, agent acts"*.
  - *The floor's one list.* The doctrine (§ What safe mode never suspends): *"Gate 5 attestation;
    the ledger through verbs; operator PII; the PRIME DIRECTIVE; and no control is removed. These
    are the hangar's `gate5_invariants`"*. `GATE5_INVARIANTS` (`mx/invariants.py`, ADR-0.0.74
    item 3): gate5-attestation, secrets, operator-pii, ledger, grader-gaming. Options put: A, two
    lists named apart, the floor being `GATE5_INVARIANTS`, the five guards pinned by name, which
    the doctrine gains secrets and grader-gaming to match, and *what safe mode never suspends*
    being the floor plus the two conduct rules (the PRIME DIRECTIVE, no control removed) and the
    checks pinned by level (lint and the fast static checks, the pytest ban, authorship), the
    doctrine's *"These are the hangar's `gate5_invariants`"* amended to say so; B, one list of
    seven under the constant, the two conduct rules named but not enforced; C, the constant trimmed
    to the doctrine's three, demoting secrets and grader-gaming against *"no control is removed"*.
    Operator: *"A: Floor + never-suspended"*.

  The doctrine, contract and skill wording is owed on T10's route. T25 is ruled.
- **W48 (2026-11-24, T26, the handback).** Put in two parts.
  - *Before or after the exit.* The contract makes the ratified handback a condition of safe
    mode's end (exit item 9, *"Safe mode ends when … 9. The handback amendment is ratified"*), and
    item 8 takes `gz mx exit`'s re-run as its witness. The doctrine (2026-10-16) and the skill put
    it after: *"The handback amendment follows the exit and precedes civil rule"*
    (`safe-mode-doctrine.md:99`), the skill's step 6 after step 5, and the code's exit removes the
    marker at once. The skill's step 4 stops the exit on *"one unmet condition"*, item 9 included,
    which cannot be met before the exit. W32 rules that *"The operator's return-to-service words
    are its closing event, and the flag closes on it."* Options put: A, `gz mx exit` runs the
    full-strength re-run and holds the marker, the session drafts the handback, and the operator's
    ratification, the return-to-service words, closes the flag and resumes civil rule; the
    doctrine's *"follows the exit"*, the skill's step order and step 4's reading of item 9 amended,
    and exit's marker removal moved to the ratification; B, exit closes the flag and the handback
    follows, W32 and item 9 amended; C, the handback ratified before the exit's re-run. Operator:
    *"A: Re-run, handback, close"*.
  - *The second sense.* `mx/discrepancies.py:217, 228, 567` tell a stamped performer to *"report
    it in the handback"*, the subagent's report to the coordinator (KIT:104, `handbackReport`),
    against the doctrine's handback, *"The amendment the operator ratifies at seaworthiness"*.
    Options put: A, the subagent's return is the **dispatch report**, made on its dispatch record
    and read by the coordinator, and *handback* is kept for the transfer of custody; B, a plain
    *report*; C, both senses kept as a collision. Operator: *"A: "Dispatch report""*.

  The doctrine, skill, contract and `gz mx exit` amendments and the three refusal messages are
  owed on T10's route. T26 is ruled.
- **W49 (2026-11-24, T27, the briefing and the turnover gate).** The constitution
  (`command-doctrine.md:154-158`, ruling of 2026-08-17): *"The briefing gates nothing; the
  relieving session owns the completeness of its own briefing as much as the one leaving"*, and
  *"no tier gates: staleness announces"* (`:176`); the handoff resume gate was retired on it. Kit
  ruling 19 (2026-11-04, *"A"*): `gz handoff create` composes § Shift turnover from the views, and
  a hangar handoff *"whose turnover lacks a tag hung at that moment fails `gz check`"*. Neither
  cites the other. Three options were put:
  - A: different acts. The briefing, reading a handoff and acting on it, gates no work; ruling 19
    refuses a defective record, as the seven-section validator already refuses a handoff with an
    empty section. The constitution gains *"the record is validated; the briefing gates no work"*.
    Recommended.
  - B: the constitution wins; ruling 19 reduced to an announcement.
  - C: ruling 19 a drydock exception; the constitution amended to say the turnover gates the
    handoff while the hangar is open.

  Operator: *"A: Different acts"*. The constitution's clause is owed on T10's route. T27 is ruled.
  The clause landed 2026-12-05 in `command-doctrine.md`'s briefing passage, under RP-12 ruling
  294, once O7 task 3 made ruling 19's refusal live.
- **W50 (2026-11-24, T28, the passage log).** The contract's ruling of 2026-10-28 makes the
  maintenance record *"absorbing the passage log's per-act role"*, and W37 gives it one `ENT-`
  entry per task. The contract still requires *"§ Passage log is appended per act"* (§ Records)
  and carries *"this passage log"* at exit item 9. Measured: 169 rows, the last of 2026-11-19, none
  for RP-12's rulings or its O1 to O4 work; `gz wp entry book` is built and no entry is booked.
  Three options were put:
  - A: the passage log closes as a dated record, its rows standing and its *Act* column kept as
    history; the maintenance record succeeds it, one entry per task from the next task on;
    RP-12's work is not backfilled, its rulings standing on its page and its commits carrying
    their `Task:` trailers; § Records and exit item 9 amended to carry the maintenance record.
    Recommended.
  - B: the log kept live beside the maintenance record, *Act* renamed *Task*, RP-12 backfilled.
  - C: as A, RP-12's O1 to O4 backfilled first.

  Operator: *"A: Close, no backfill"*. The contract amendments are owed on T10's route. T28 is
  ruled.
- **W51 (2026-11-24, T30, the specification pages; the walk paused).** Ruled in three parts, and a
  fourth paused.
  - *File names.* Every page is `harbor-roN-*` while its record is RP-N; two pairs share a prefix
    (`ro7`, `ro9`). Asked *"shouldm't we rename to RP-nnnn-<slug>? why use "harbor" as a
    prefix?"*, the agent answered that *harbor* names this drydock (`RTS-0001-harbor-pilotage`,
    W32), which an RP record already names as its parent (W29, W32), and measured about 400
    citing files, 93 handoffs, `rulings.jsonl` and the ledger that cannot be edited, and the
    contract pinned by path in the open MX session. Options put: A, rename the RP pages now, fix
    every live citation, old paths resolving through an alias table, the contract's path kept
    until the flag closes; B, the contract renamed too, with `mx_contract_amended`; C, the names
    ruled and the move made at civil rule. Operator: *"A. and harbor can be used in thed slug if
    that helps them stand out"*.
  - *Timing.* The agent then corrected option A: no alias table exists; `artifact_renamed` maps
    ids, never paths. Options put: A, the rename is one item of the execution plan, its commit
    adding a path-alias map under `data/` checked to cover every renamed path, the old names
    standing until then; B, rename now with stub files at the old paths; C, rename now, dated
    citations left broken. Operator: *"A: Alias map, then rename"*.
  - *RP-0.* RP-0 (*"the drydock itself"*) has no page, only its contract row and a five-line
    discrepancy subsection, while W32 makes the contract RTS-0001's specification. Options put:
    A, carve its own page `RP-0000-<slug>.md` in the rename commit, the contract keeping only the
    return to service specification; B, the contract stays RP-0's specification; C, RP-0 retires
    into the return to service package. Operator: *"A: Carve its own page"*.
  - *Sub-ids, paused.* Asked *"since when did these enter canon? is there even a designed and
    vetted structure for these?"*, the agent found none: gather C counts 30 sub-unit names across
    17 pages, each coined by its page; only `tranche`, `act` and the O-numbers were later ruled out
    or absorbed (W37, W31). Asked their purpose, the agent measured the citations: *"ruling n"*
    2,591 (885 in `src/`), *"tranche n"* 537, held rulings 68, open points 15. The thread then
    showed the numbered rulings are mostly requirements without a requirement record (W6's FIX,
    `@covers` under W18; `data/catalog/reqs.json` holds 0 REQs; requirements model § 12 still
    states the design W6 reversed), that W9's *"exactly one GHI"* carries no recorded reason, that
    RP-12 builds new capability against § 1's *"a remodel go[es] to a Release Package"*, and that
    the GHI has no designed kind taxonomy (24 labels mixing kind, process and packaging; B12's
    *"classified"* names a scheme no ruling made). The operator: *"you keep offering easy
    solutions, but we are learning that there is a signifocant amount of conflation here"*; the
    agent listed thirteen conflations surfaced in this session, among them position and persona,
    ruling and requirement, repair and construction, discrepancy and GHI, and identifier and
    citation. Operator: *"record the T30 rulings first, then pause for the R&D (this is classic
    LLM drift: a vibe coded variant of whimsy and copycat convenience)"*.

  The walk pauses here. T30's sub-ids, T37, W9's cardinality, a FIX's source, the GHI's kind and
  the construction reading of RP-12's rulings go to the conceptual-model R&D, which W15's
  documentation run follows or absorbs as that R&D rules. W44 to W50 were ruled in the same
  vocabulary and are open to that R&D's review. T31 to T36 and T39 stay unruled.
- **W52 (2026-12-06, T31, the walk resumed; the method for the overloaded words).** The walk
  resumed after the conceptual-model R&D was funded (`docs/rnd/conceptual-model.md` § Close),
  which settled T30's sub-ids, T37, W44 and W46 to W50, and corrected W45's store. T31 opened on
  W26's settlement of *order*, shown and not put again. The 17 words left (level, run, block,
  package, repair, freeze, proceed, pause, hold, departure, terminate, advisory, clearance, gate,
  sortie, checkpoint, dispatch) were shown with their senses from gathers A, B and F and the later
  rulings fixing a sense of *package*, *repair*, *gate* and *dispatch*. Asked how they are settled:
  one rule for all, W26's pattern (one sense owns the bare word, every other sense written
  qualified, unruled uses going), the draft of 2026-11-23; or word by word; or another way.
  Operator: *"take each word"*. Each word is put on its own, in the order listed.
- **W53 (2026-12-06, T31, *level*).** Five senses: the work level (Epic, Story, Order, Action; the
  level table, canon, T1); the check level (Transit, A to D; 2026-11-02/03, W41); the standby level
  chosen at entry (retired by canon under T17, the code's two levels owned by #1304); the
  `GZ_<LEVEL>` severity ladder (`src/gzkit/mx/levels.py`, ADR-0.0.74 item 11); and the MEL's checking
  level (*"Level is Meyer's word for the setting"*). The safe-mode doctrine's *"Out of service and
  the four levels"* heads both the check levels and the work levels. Three options were put:
  - A: bare *level* means the work level; the other senses are always written qualified (*check
    level*, *severity level*, the MEL's *setting*); the standby level goes as canon rules, its code
    left to #1304. W26's pattern. Recommended.
  - B: no sense owns the bare word; it is always written *work level*, *check level*, *severity
    level* or *MEL setting*.
  - C: the check level owns bare *level* and the work levels are renamed, reopening the level
    table.

  Operator: *"b"*. *Level* is never written bare: *work level*, *check level*, *severity level*, and
  the MEL's *setting*. Surfaces using it bare are corrected on T10's route (W35).
- **W54 (2026-12-06, T31, *run*).** Six senses of the noun, read in the code: the R&D run
  (`rnd-discipline.md:18`, ruled 2026-09-15); the chore run (`gz chores run`); the ARB receipt's
  `run_id` (`arb/red_reporter.py:47`); the acceptance "run id", which `is_run_id()` returns true for
  a `WP-` or `ORD-` id (`acceptance_package.py`), a misnomer; `gz wp runs`, the packages and orders
  in flight; and the flight-test run (*"one run = one sortie"*, `gz-flighttest`). `gz-wp`'s
  `review --receipt <run-id>` names an ARB receipt while the code beneath calls a package id the run
  id. The verb was put out of scope. Three options were put:
  - A: bare *run* means the R&D run; the others always qualified; the acceptance "run id" renamed to
    the package or order id it holds.
  - B: no sense owns the bare noun, as W53; always qualified; the acceptance misnomer renamed as in
    A. Recommended.
  - C: only the R&D run keeps the noun; `run_id` renamed `receipt_id`, the acceptance id a unit id,
    `gz wp runs` renamed, flight test *sortie* only; two external contracts change.

  Operator: *"b"*. The noun *run* is never written bare; the acceptance "run id" is renamed to the
  package or order id it holds. Corrected on T10's route (W35).
- **W55 (2026-12-06, T31, *block*).** Three senses of the noun: the 2026-10-05 release ladder's
  block (retired with the whole ladder by W38); the token block (operator canon, verbatim in root
  `AGENTS.md`, *"exchange is one block's occupancy"*, *"Token blocks implement features through the
  airlock's Build door"*, ADR-0.0.41); and `gz wp block`, a stop on a package at the fix-cycle
  bound, lifted by `gz wp unblock --exit`. The verb (*"blocks return to service"*) was put out of
  scope, as in W54. Three options were put:
  - A: bare *block* means the token block; the `gz wp` sense always a *fix-cycle block*.
  - B: no sense owns the bare noun, as W53 and W54: *token block* or *fix-cycle block*.
    Recommended.
  - C: the token block keeps the word and `gz wp block` is renamed, a CLI change.

  Operator: *"b"*. The noun *block* is never written bare: *token block*, *fix-cycle block*.
  Corrected on T10's route (W35).
- **W56 (2026-12-06, T31, *package*).** Senses: the feature package, work package (W29, W46; the
  store kind `delivery` renamed `work`, though code prose still says *"A delivery package"*), repair
  package, return to service package (both kinds, 2026-12-06) and Release Package (T36) of the level
  table; and the Python package of the hexagon's package map (`pyproject.toml`
  § `[tool.py-gzkit.hexagon]`, first key `package = "gzkit"`). Three options were put:
  - A: bare *package* means the Story-level record; everything else qualified.
  - B: no sense owns the bare noun, as W53 to W55; *package map* stays a compound term; *delivery
    package* corrected under W46. Recommended.
  - C: as B, and the Python sense gives up the word too.

  Operator: *"c"*. The agent then corrected its own offer: it had named *region* as a replacement,
  but a region is the hexagon's part (kernel, domain, ports, handlers, adapters, configurator) to
  which the map assigns Python packages, so the rename would merge what the map relates; its other
  offer, *module tree*, was unsourced. Put next: *module*, *import path*, or the operator's word.
  Operator, amending *"c"*: *"we won't rename anything that is canonical to"*, then, asked how the
  sentence ended, *"Python"*. The Python sense keeps the word, always written *Python package*; the
  record senses are written in full as C and B both read. Standing from this ruling: a term
  canonical to Python is not renamed by gzkit.
- **W57 (2026-12-06, T31, *repair*).** Seven senses, read in the code: the kind of work, restoring
  declared intent as against construction (2026-11-27, W10); the repair package (`kind` `repair`,
  `models/catalog.py:204`); the repair order (W29 and W30 separating `RP-` packages from `RO-`
  orders, against the contract's "repair orders" for its `RP-n` rows); the repair requirement
  (`specialization: Literal["repair"]`, `catalog.py:130`), which W6 named the FIX; the GHI label
  `repair` (`work_package_github.py:16`); the chore rung `repair` and `operator-only-repair`, a
  chore's writing license (17 and 4 registry entries); and the dispatch role `Repair`
  (`work_package_run.py:104`), a sub-position of the craftsman under W45. Put with the reason it
  could differ from W53 to W56: the kind of work is the concept the other senses derive from, as
  the record was for *order* under W26. Three options were put:
  - A: bare *repair* means the kind of work; every other sense qualified. Recommended.
  - B: no sense owns the bare noun; the kind written *repair work*.
  - C: as A, and the gzkit-coined collisions renamed: the chore rung `repair`, and the catalog's
    repair requirement named the FIX in code as W6 reads.

  Operator: *"c"*. The FIX rename applies W6. Put next, the rung's name (`write`, the agent's
  recommendation), the operator asked *"what is the issue with repair?"*; the agent conceded that a
  `repair` chore restores a subject to its declared authority, which is W57's sense, so the
  collision it had claimed was not one. Operator: *"repair x, x repair? we are either repairing a
  thing or doing a kind of repair action."* *Repair* is one concept, qualified by the thing
  repaired (*repair the frontmatter*) or by the kind of repair action (*chore repair*, *line
  repair*, *drydock repair*). The chore rung keeps `repair` and `operator-only-repair`; of C's
  renames only the FIX's stands. Put from the same exchange: a chore repair writes with no
  package, order, FIX or task, against W10's *one repair discipline in every condition*. Operator:
  *"chores are their own kind of repeating maintenance."* A chore is scheduled, repeating
  maintenance, its own kind beside the three conditions W10 names (drydock, safe mode, line GHI
  work); its repair rung writes under the chore's own records, and W10's package, order, FIX and
  task discipline does not reach it.
- **W58 (2026-12-06, T31, *freeze*).** Senses: the order and package state (`frozen`; the level
  table's Order *"the freeze"*; the sealed footprint, kit ruling 56), a lock-down; the drydock's
  induction freeze (2026-10-29, *"No order is added after it"*), which the 2026-12-06 seal extends,
  a lock-down; freezing as legacy (T29, T34), a set-aside; Pydantic's `frozen=True`, canonical to
  Python and not renamed (W56); and the identifier program's new-prefix freeze, retired with it
  (W38). `rnd-discipline.md:300` fences the word because its source *"collides with itself"*
  (lock-down against set-aside), and does not say gzkit now owns it as a state. Three options were
  put, the fence row corrected and Pydantic's `frozen` untouched under each:
  - A: bare *freeze* means the order or package state; *induction freeze*, *frozen as legacy*.
  - B: no sense owns the bare noun: *order freeze*, *package freeze*, *induction freeze*, *legacy
    freeze*.
  - C: as B, and the set-aside sense gives up the word (*kept as legacy*), so *freeze* means
    lock-down only. Recommended.

  Operator: *"c (we don't want to fully block natural language use here)"*. As a term of art
  *freeze* is always qualified and means lock-down only; the set-aside sense is written *kept as
  legacy*; ordinary English use is not barred. Corrected on T10's route (W35).
- **W59 (2026-12-06, T31, *proceed*).** A value of two closed sets: the handoff and airlock
  decision `proceed | pause | hold | revert` (`airlock/model.py`, the crossing may go ahead; in a
  handoff, work the advised steps), and the Gate 5 decision `proceed | redirect | pause |
  terminate` (`events.py:1856`; an order closed with its residual risk accepted, an outcome to
  `validated`, PRD FR-009's *Completed*). Both read *go ahead*. Three options were put:
  - A: no change; the two values share the sense.
  - B: no sense owns the bare word, as W53 to W58; prose qualifies it by its set; the code's
    values unchanged. Recommended.
  - C: one set's value renamed (Gate 5's `proceed` to `validate`), a change to a closed set the
    ledger has recorded.

  Operator: *"a (we are getting pedantic here, we need some latitude for natural language use)"*.
  *Proceed* stands unchanged. The words still to come are put with that latitude: a collision is
  put for a ruling only where the senses differ enough to mislead.
- **W60 (2026-12-06, T31, *pause*).** The handoff and airlock decision `pause` (do not work the
  advised steps for now) and the Gate 5 decision `pause` (the order or outcome closed `deferred`
  with a revisit condition; ruling 273 lets it close without the final point) both read *stop for
  now, with a way back*. Put with the recommendation of no change. Operator: *"no change"*.
- **W61 (2026-12-06, T31, *hold*).** The handoff and airlock decision `hold` (do not go ahead);
  the exit `hold` at the fix-cycle bound (the stopped package stays stopped, naming no REQ); the
  surveillance hold, a stop trigger holding a surface (ruling 231); the hold on return to service,
  the grade MX reads (the conceptual-model run); and the ordinary verb. All read *keeps something
  from moving until a decision*. Put with the recommendation of no change. Operator: *"no
  change"*.
- **W62 (2026-12-06, T31, *departure*).** The three senses the gather listed are one concept in
  three places: the departure from specification (RP-5, 2026-10-28, a deviation or a waiver), the
  change-ladder rung `departure` that records one, and the exit `departure` at the fix-cycle bound,
  which moves the REQ out with a waiver recorded through `gz wp change`. Each is the operator
  accepting a shortfall against the specification. Put with the recommendation of no change.
  Operator: *"no change"*.
- **W63 (2026-12-06, T31, *terminate*).** The Gate 5 decision `terminate` (the work ends
  undelivered: an outcome withdrawn; an order's REQ returned to the package unbound, closable from
  `opened`) and the exit `terminate` at the fix-cycle bound (the stopped package ends, naming no
  REQ) both read *end this work without delivering it*. Put with the recommendation of no change.
  Operator: *"no change"*.
- **W64 (2026-12-06, T31, *advisory*).** A guard demoted while the hangar is open; a tag's
  position `advisory` (`off | advisory | recording`, kit ruling 140), which is that demotion
  recorded on the tag, so the gather's collision is one sense seen from two sides; an advisory rule,
  one with no mechanical witness; advisory debt; and a handoff that advises. All read *warns or
  informs, does not block*. Put with the recommendation of no change. Operator: *"no change"*.
- **W65 (2026-12-06, T31, *clearance*).** A tag's clearance in the tag-out log (*issue, hang,
  clearance, clear*: the authorization to remove, then the removal, kit ruling 6); *"the re-claim
  is the clearance"* for a reaped lock; the clearing gate of `mx/proxy_reality.py` (Gate 5 that
  *"cleared"* each repudiated completion); and cleared lines (`discrepancy_cleared`). All read *a
  stop lifted, or leave to pass*; the one distinction, permission against removal, the tag-out log
  already keeps. Put with the recommendation of no change. Operator: *"no change"*.
- **W66 (2026-12-06, T31, *gate*).** Gates 1 to 5 (ruled 2026-10-10; Gate 5 defined once by W36,
  the operator's attestation closing an order); the census's control role `gate`, a blocking check
  (kept by W44); and ordinary use (*"the per-change gate"*, the pre-push gate, the airlock's
  *"transit gate"*). Each reads *a check that stops work*, the numeral naming the covenant's.
  Put with the recommendation of no change. Operator: *"no change"*. Not a ruling of this entry:
  `rnd-discipline.md:300`'s *"Gate 5 is OBPI/ADR completion attestation and nothing else"* is
  stale against W36, which already rules it, and is corrected on T10's route (W35) with W58's
  *freeze* row.
- **W67 (2026-12-06, T31, *sortie*).** The airlock as *"a sortie into the environment"* (the
  constitution's session tier, operator-ratified 2026-07-18); a dispatch (the Part 0 glossary's
  *dispatch → sortie*; `ADR-pool.sortie-layer-crew-split`); the flight-test sortie, one flight in
  a sitting with its `S<N>` id; and the weaponeering sorties (constraints, red, green). All read *a
  mission out from base and back*. Put with the recommendation of no change. Operator: *"no
  change"*.
- **W68 (2026-12-06, T31, *checkpoint*).** The constitution's checkpoint cadence (Article 6, when
  the human reviews); `gzkit.mx.checkpoint`, the one place code reads the marker and resolves each
  guard's severity, a chokepoint; and the handoff mode `CHECKPOINT`, a bookmark mid-flight. The
  first and third read *a stopping point where state is looked at*; the second differs but lives
  only as a module name its docstring explains. Put with the recommendation of no change.
  Operator: *"no change"*.
- **W69 (2026-12-06, T31, *dispatch*).** Airline dispatch in the constitution's Article 5, an
  analogy (*"by explicit prior relief, not silent acceptance"*), and gzkit's subagent dispatch
  (`gz wp dispatch`; the dispatch record, W45; the dispatch report, W48). Both read *work released
  to go out under stated conditions*. Put with the recommendation of no change. Operator: *"no
  change"*. T31 is ruled.
- **W70 (2026-12-06, T32, superseded rulings in the corpus).** Shown settled by the
  conceptual-model run (2026-12-06): every decision is a typed ledger event carrying what it
  supersedes, and every decision already recorded is carried onto the ledger marked as carried, so
  each later ruling names the one it supersedes at the carry (Movement D, row 1(a)); the draft of
  2026-11-23 is overtaken. Put: the interim until Movement D lands, while gather B's three
  superseded rulings keep arriving under *"do NOT re-open"*. A: at the next handoff, one forward
  note per instance through `--settled`, the append-only route, which the carry later absorbs.
  Recommended. B: nothing until the carry. Operator: *"A"*. The three notes, to be seated at the
  next handoff:
  - Gate 5 sits at the order (2026-11-03; RP-12 rulings 2 and 30; W36); it supersedes *"attested
    once at the work package's close"* (2026-10-30).
  - Kit ruling 32 (2026-11-04) gates the operator's acts it names on verbatim words and replaces
    the typed `--approver operator` of `gz wp change`; for those acts it supersedes *"--approver
    and --operator stay typed names"* (2026-11-02).
  - The list of discrepancies (B8, *"B′"*, 2026-10-25, and question 20) supersedes *"The punch
    list is the compliance register"* (2026-10-25).

  T32 is ruled.
- **W71 (2026-12-06, T33, the ADR and pool identifiers).** The ADR half was shown settled: H5
  (2026-11-08, *"Minimum widths, seam slug (Recommended)"*) makes the id `ADR-[0-9]{4,}` alone and
  the edition file `ADR-[0-9]{4,}-[0-9]{3,}-<slug>.md`, so the row's `ADR-[0-9]{4,}-<slug>` was
  stale; H2 and H4 land it on RP-6 with CO-1 and CO-2. The pool half was put with W38 (*"A pool
  entry is an intention, not an ADR"*) and RP-11's intake (drained on demand, admission naming the
  entry as `source`, the first admission marking it `Pulled`): A, no re-id, `ADR-pool.<slug>` kept
  until each entry drains; B, re-id as `POOL-nnnn-<slug>`; C, drain the pool into the catalog now.
  Operator: *"the old pool was a mistaken use of adrs, now a pool is a feature pack in draft status
  - we should review this taxonomy. few of those pool adrs are actual adrs, but we do not want to
  lose those - i still they they are draft-status feature packs - discuss"*; *"however, c is
  closest to what needs to be done, but we need to revisit feature packages and requirements"*.
  Discussed: on record (`docs/rnd/four-records.md`, 2026-10-30) a feature package *"lists outcomes
  from the catalog, plus the story"* and the pool *"stays as intentions until brought down"*, each
  entry the predecessor of a feature package; the few entries recording a real architecture
  decision could keep it as a proposed ADR under H5 that the draft package cites. The repository
  holds no record of the recent conversation the operator cited; the operator's pasted summary of
  the 2026-11-10 conversation agrees with H5 and the 2026-11-03 succession and says nothing on the
  pool. The agent restated the model: *"a draft feature package would hold a story with outcomes
  not yet admitted, and admission would move it out of draft. That revises the 2026-10-30 pool
  ruling and the "lists outcomes from the catalog" ruling."* Operator: *"yes to this"*.

  A pool entry is a feature package in draft status: its story with outcomes not yet admitted;
  admission moves it out of draft. This supersedes the four-records rulings *"the pool stays as
  intentions until brought down"* and *"it lists outcomes from the catalog, plus the story"* (for a
  draft package), W38's *"A pool entry is an intention"*, and RP-11's intake shape. The real ADRs
  among the entries are not lost. Open, with the revisit of feature packages and requirements the
  operator called for: the draft package's record and id (W33's `FP-nnnn-<slug>`), how an entry's
  architecture decision is kept, and C's conversion of the 221 entries.

  *Corrected the same day.* The agent had read the ADR half against H5 alone and called the row's
  `ADR-[0-9]{4,}-<slug>` stale; W17 (2026-11-22, *"yes, one rule for every record id"*:
  `PREFIX-<n>-<slug>`, the slug frozen at minting and starting with a letter, the short form
  resolving) came later and covers the ADR. Put: A, W17 governs (the id `ADR-nnnn-<slug>`, its
  slug frozen, `ADR-nnnn` resolving; H5's edition numbering `ADR-0001-001` standing, unambiguous
  because a W17 slug starts with a letter); B, H5 as the ADR's exception, its slug free to change
  by edition. Operator: *"A"*. The ADR id is `ADR-nnnn-<slug>` under W17.
- **W72 (2026-12-06, T35, the feature package against *"no separate document"*).** The first half
  was shown settled by W24 (`REQ-C<n>` and the WP-4 shapes withdrawn; `REQ-<n>` stands). The
  2026-10-17 ruling (*"A, no separate document — retire the engineering order rung"*) did three
  things: retired the engineering-order rung; made *which work packages advance a feature
  together* a query, not a record; and retired *"the feature-bundle successor direction of
  Q-18"*. Checked against later rulings: the first stands (W38); the second stands (a work package
  draws REQs from any outcomes, 2026-11-03, and a feature package lists outcomes, so the answer is
  a query over outcomes); the third is reversed by the operator's later rulings, none citing it
  (2026-10-30, *"what I am searching for is a feature package/bundle"*, the four-records run
  funded; 2026-11-03, the epic; W33; W71). Put: the later rulings govern the third part, the other
  two standing. Operator: *"later rulings are correct (evolution of design)"*. T35 is ruled.
- **W73 (2026-12-06, W71's first open point, the draft feature package's record and id).** No
  feature package store exists yet (`data/catalog/` holds none; RO-4 owns it). Settled around it:
  W33's `FP-nnnn-<slug>`, W71's draft status, and H5 and W17 (an id never changes; old names
  resolve as aliases). Three options were put:
  - A: one record kind from the start: each entry becomes `FP-nnnn-<slug>` with status `draft`,
    its `ADR-pool.<slug>` kept as an alias, admission changing only the status. Recommended.
  - B: the draft keeps `ADR-pool.<slug>` and `FP-nnnn` is minted at admission, two ids in one
    life.
  - C: a separate draft store and kind, promoted at admission.

  Operator: *"A"*.
- **W74 (2026-12-06, W71's open point, when a feature package leaves draft).** Outcomes are
  admitted one at a time on the operator's word. Three options were put:
  - A: the first admitted outcome ends draft; a live package may still list unadmitted outcomes.
  - B: draft ends only when every listed outcome is admitted; a live feature package lists only
    catalog outcomes, keeping the 2026-10-30 *"lists outcomes from the catalog"* true of live
    packages; a draft may sit part-admitted with some outcomes in work. Recommended.
  - C: draft ends on the operator's own approval of the package, revising W71.

  Operator: *"B"*.
- **W75 (2026-12-06, W71's open point, the real ADRs among the pool entries).** The operator: the
  few entries that are real ADRs are not to be lost, and are draft feature packages too. Three
  options were put:
  - A: both: the entry becomes its draft feature package, and its architecture decision a classic
    ADR under H5 (`ADR-0001` onward) with status `proposed`, each citing the other. Recommended.
  - B: the decision stays in the draft package's story until written as an ADR.
  - C: an entry that is mostly a decision becomes an ADR only.

  Operator: *"A"*. Which entries hold a real decision is sorted entry by entry in the conversion.
- **W76 (2026-12-06, W71's last open point, converting the pool).** The contract places the
  feature package store and its value attestation on RP-4 (blocking, change order of 2026-10-30)
  and intake on RP-11 (*"The pool stays a store of intentions, drained on demand"*); W71 and W73 to
  W75 change both, and W35's route carries those revisions, so the definition lands in the drydock.
  The one-shot conversion of the 221 entries makes no exit condition and no planned order's witness
  read false, so the seal's test does not grade it blocking. Three options were put:
  - A: convert in the drydock under RP-11's revision, graded blocking against the seal's test.
  - B: the drydock lands the definition; the conversion and W75's sorting become a GHI for civil
    rule. Recommended.
  - C: no program; each entry converts when it is pulled, as RP-11's *"drained on demand"* reads.

  Operator: *"c"*. Then, asked to set out B: in the drydock only the definition lands (RP-4's store
  holding `draft` `FP-` records, RP-11's intake taking the draft shape, through W35's revisions);
  after return to service one tracked program works all 221 entries once (each its draft `FP-`
  record with the `ADR-pool.<slug>` alias, each sorted for a real decision under W75, the 17
  superseded, one archived and one promoted recorded as such, the pool directory retired at the
  end); B finds every real decision in bounded time and ends with one backlog, where C leaves
  decisions in unpulled entries and two systems side by side. Operator: *"change to B"*. The
  conversion and W75's sorting are #1435, for civil rule. W71's open points are closed.
- **W77 (2026-12-06, T34, the legacy vocabularies).** Gather D's 40 contradictions split in two.
  Group 1, ADR states, OBPI states and the undo verbs (D C18 to C31): five state sets disagree, a
  dropped closeout ends `Deprecated` in one module and `Abandoned` in another, OBPI runtime states
  number 6, 7 or 8 by source, `AGENTS.md`'s *"Two verbs undo a completion"* against five in code,
  repudiation listed terminal though it *"reverses, it does not retire"*; later rulings retire
  these vocabularies (the operator, *"this drydock will deprecate obpi/adr"*; RP-14 and exit item
  12; W36; H5). Group 2, the REQ kinds and their checks (D C8 to C15), is live: `ReqBase.kind`
  (`models/catalog.py:109`) carries BEHAVIOR, SUPPORT or STRUCTURAL-FENCE on every catalog REQ and
  FIX, yet the fence resolver and `--req-kind-discipline` read only brief-scoped REQs, so a
  catalog or repair `REQ-<n>` always reads `unproven-fence`, and `proof_status` has three
  vocabularies. Put: A, group 1 kept as legacy, group 2 reconciled as live (recommended); B, both
  kept as legacy; C, both reconciled now. The operator asked *"why not do C?"*; the agent answered
  that RP-14's migration needs a total mapping from every legacy state to its successor, which is
  the reconciliation, that the history read behind aliases needs one vocabulary, and that live
  canon (the undo-verb count) misleads now; so C done once as RP-14's migration map, not as a
  separate pass. Operator: *"yes, C as RP-14's migration map"*. Group 1 is reconciled in full as
  RP-14's total legacy-to-successor map, written once; live canon misstatements are corrected on
  T10's route (W35); group 2 is reconciled as live, its owning package assigned in W35's
  amendment. T34 is ruled.
- **W78 (2026-12-06, T36, the Release Package's identifier and the `RP` collision).** On record:
  the requirements model (*"Its identifier is the version"*, mutable while a target, the ledger's
  release record the shipped claim); the operator, 2026-11-22 (*"where we DO use semver so it would
  likely NOT be RP but rather use something like gzkit (or GZ-) maj.min.patch-slug"*); W17's
  `PREFIX-<n>-<slug>`, the version standing as the key; W29's `RP-` for repair packages against
  the contract diagram's `RP` node (`harbor-pilotage-candidate-2026-10-15.md:116`); git tags
  `vX.Y.Z`; the template's `RELEASE-{{version}}`, retiring under RP-4 ruling 7. Three options were
  put:
  - A: `GZ-<maj>.<min>.<patch>-<slug>`, the operator's suggestion in W17's shape, `GZ-<version>`
    resolving; `RP-` the repair package's alone, the diagram's node relabeled; git's `vX.Y.Z` tag
    kept as the tooling convention. Recommended.
  - B: the bare version as the id.
  - C: `REL-<version>-<slug>`.

  Operator: *"A"*. T36 is ruled.
- **W79 (2026-12-06, T39, Gate 5 on a line repair order).** W10 runs line GHI work as repair
  package, repair order, FIX and task, leaving *"Gate 5 on a line order"* open; W36 defines Gate 5
  as *"the operator's attestation closing an order (work or repair)"*; `AGENTS.md` § Attestation
  reads *"a GHI needs no completion attestation"* and § Defect-fix routing closes a GHI on a
  reviewer that did not do the fix, which is today's practice. Three options were put:
  - A: a line repair order closes on the independent reviewer's confirmation, not Gate 5; Gate 5
    binds work orders and out-of-service repair orders; W36 amended to carry the exception;
    `AGENTS.md` stands. Recommended.
  - B: Gate 5 on every repair order, line included; `AGENTS.md` § Attestation changed.
  - C: line GHI work is not a repair order, one GHI one direct-fix commit, W10's line arm reversed.

  Operator: *"A"*. T39 is ruled. The walk's open points T31 to T36 and T39 are all ruled; W35's
  amendment is drafted next.
- **W80 (2026-12-07, W35's drafting, W31 against the conceptual model's construction split).** Read
  whole for the draft: the contract and RP-12's page (each by a read-only reader), this page, the
  conceptual-model record's decisions and the RP-2, RP-4, RP-6, RP-11 and RP-14 pages. W31
  (*"a"*): *"Each past tranche and O-number is minted as an `RO-nnnn` in its `RP-nnnn` with its
  commits as evidence."* The conceptual-model run (2026-12-06, *"A"*): *"A package holding both kinds
  of work is split by what each part is. RP-12's kit construction becomes a work package"*, its
  split commissioned as row 1(b), *"admitted and initiated by the operator"*, and *"Construction the
  drydock builds is a work package of work orders binding catalog REQs, admitted in the drydock"*
  against W23's *"keep it with RP-14"*. Three options were put: A, the later decision governs and
  the ruling is row 1(b)'s go, W31 reading *each unit minted as an order of its own kind* and W23's
  deferral holding for legacy construction alone (recommended); B, W31 as written, the split later
  re-identifying; C, the decision adopted and RP-12's minting held for row 1(b). The operator asked,
  verbatim: *"i assume A proceeds with the new structures for new construction specified as a part
  of the drydock?"*; the agent confirmed, and corrected its own wording: row 1(b) splits *each*
  drydock package that holds construction, RP-12 the named case, the others identified at their
  order's opening. Operator: *"yes, A as clarified"*. So RP-12's kit construction is minted as
  `WO-nnnn` work orders in a work package `WP-nnnn`, binding catalog REQs admitted in the drydock,
  and only the cases where built work fails an obligation of record (kit rulings 157, 161 and 163)
  stay `RO-nnnn` repair orders of FIXes in `RP-0012`; `RTS-0001` carries both kinds.
- **W81 (2026-12-07, W35's drafting, W19 against W55).** W19 (*"yes, confirm the renaming as
  listed"*): *"the fix-cycle bound → the rework bound"*; W55 (*"b"*): *"token block, fix-cycle
  block"*, and W61 to W63 describing their senses *"at the fix-cycle bound"*. Put: A, W19 governs,
  W55's qualifier reading *rework block* and W61 to W63's descriptions *rework bound* (recommended);
  B, *fix-cycle block* kept as an exception. Operator: *"A"*.
- **W82 (2026-12-07, W35's drafting, the ADR's counter).** The classic ADR (2026-11-08, H4 to H6):
  *"Current or Retired with integer revisions"*, its edition file `ADR-nnnn-nnn-<slug>.md` (H5);
  W27 made *revision* the ladder rung, and W28 renamed the REQ's counter `edits` to avoid the clash.
  Put: A, the ADR's counter is its edition, H5's own word, an identified edition such as
  `ADR-0001-001` being what approval makes Current, and *revision* the rung alone (recommended);
  B, `edits`; C, *revision* kept as an exception. Operator: *"A"*. Not put, settled by canon: W75's
  `proposed` widens the classic ADR's *"Current or Retired"*, W75 being the recorded ruling a closed
  set's widening needs, so the ADR's states are proposed, Current and Retired.
- **W83 (2026-12-07, W35's drafting, the catalog's depth).** W53 (*"b"*): *"Level is never written
  bare"*; RP-11 ruling 3 and the contract's records table read *"exactly three levels"* for family,
  capability and outcome, a sense W53 did not list. Put: A, *catalog level* (recommended); B,
  *tier*; C, the three named with no collective noun. Operator: *"A"*. *"Exactly three catalog
  levels: family, capability, outcome."*
- **W84 (2026-12-07, W35's drafting, the owning order).** W26: *"bare order means the Order level
  only"*; the contract's ruling of 2026-12-06 (*"B"*): *"each other one is put to the operator at
  its order's opening, before that order's work proceeds"*, repeated in the conceptual model's
  sub-ids table. Put: A, the order, a contradiction put at the opening of the repair or work order
  whose work touches the contested text, the wording standing in W26's sense (recommended); B, the
  package, the text corrected. Operator: *"A"*.
- **W85 (2026-12-07, W35's drafting, W36 against RP-12 ruling 267).** W36: *"Return to service
  closes an RTS package"*, the package close a separate operator act; ruling 267 (2026-11-30,
  *"fund"*) and the contract's § Rulings of 2026-11-30: *"at the latest by its repair package's
  return to service … A repair package returns to service on a read of those."* Put: A, W36 governs
  the term, a repair package closing by the operator's act on a read of its orders' final
  inspections and Gate 5s, a control accepted at the latest by its repair package's close, return to
  service `RTS-0001`'s alone, ruling 267's method unchanged (recommended); B, each repair package
  its own return to service, W36 amended. Operator: *"A"*.
- **W86 (2026-12-07, W35's drafting, owners no ruling named).** W77 assigns group 2's owner in
  W35's amendment; W13 and W46 named none. Put: A, the proof path for REQ and FIX (W77 group 2 with
  W18) and the FIX record (W6, W13, W16) to RP-12, its construction work package under W80, and the
  store kind `delivery` renamed `work` (W46) to RP-5 (recommended); B, the proof path to RP-3
  reopened; C, the operator names them. Operator: *"A"*. W35's amendment is drafted from W1 to W86.

- **W87 (2026-12-07, the fold's shape, W14 executed).** The question: how the ruled taxonomy
  enters the requirements model. Three options were put:
  - A: one new section, § 13, in the taxonomy page's order (levels and records, one identifier
    table RP-2's witness reads, aliases and legacy forms, closed sets, terms), with the model's
    stale cells corrected in place under *Amended 2026-12-07* notes. Recommended.
  - B: each ruling amends the decision it touches, with no new section.
  - C: this page moved under `docs/governance/ieee/` as an annex.

  Operator: *"A"*. § 13 was then drafted and reviewed part by part, each confirmed: part 1 *"ok"*,
  part 2 *"yes, part 2 is ok"*, part 3 *"yes"*, part 4 *"yes"*, part 5 *"yes"*, part 6 *"yes"*
  with the operator's wording *"the pool is draft-stage FPs"* carried verbatim, part 7a *"yes"*.
- **W88 (2026-12-07, the dispatch id).** The runtime mints `D-{secrets.token_hex(8)}`
  (`work_package_run.py:765`), a nonce kit ruling 1 relies on (*"it stops mistakes and shortcuts
  and not forgery"*); W35's amendment had listed `D` among kinds holding a *"minimum width …
  frozen slug"*. Three options were put: A, `D-<16 hex>` kept as the one named exception to W17,
  its class in the identifier module holding the prefix and the nonce rule (recommended); B, `D`
  under W17 as `D-nnnn-<slug>`; C, `D` outside the identifier module. Operator: *"A"*.
- **W89 (2026-12-07, the identifier module tracked).** The operator asked of the draft's
  measurements, verbatim: *"what about the errors in here?"*; re-measured, the paragraph had four
  errors, and none of the grammar defects had a line on § List of discrepancies. Three options
  were put: A, one `open` line under RP-0002, *blocks return to service* (recommended); B, the
  same line *due by event*; C, no line. Operator: *"A"*.
- **W90 (2026-12-07, sub-ids).** Shown § 13.3 keeping page-coined sub-ids as dated citations under
  the conceptual-model decision *the sub-ids are settled*, the operator said, verbatim: *"we don't
  want any vibe-coded subids to remain"*. Three options were put: A, none in live text or code,
  each live citation rewritten to the record that replaces it, `Order.aliases` and
  `ORDER_ALIAS_PATTERN` retired, dated records keeping their words with a forward map, a witness
  refusing new coinage (recommended); B, A with dated records rewritten; C, as drafted plus the
  witness. Operator: *"A. i don't want sub ids because they are ad hoc and vibed"*. This
  supersedes the conceptual-model decision for live text.
- **W91 (2026-12-07, the decision citations; the seal).** A decision sub-id (*ruling n*, `H`*n*,
  `Q`*n*) is rewritten only to a typed decision event, Movement D's, which no drydock package
  carries. Three options were put: A, Movement D's work package comes into the drydock, `RTS-0001`
  carrying it (recommended); B, two lines, the decision citations due by event; C, page anchors
  until Movement D. Operator: *"A"*. The agent then put the seal of 2026-12-06 it had not quoted
  (*"Until exit, no R&D run opens and no change order or widening ruling is taken, except to
  repair a blocking finding"*); the operator, verbatim: *"i don't even see w90 and w91 and don't
  know what they say"*, the labels having been written nowhere yet. Shown them plainly, three
  options were put: A, both stand as a widening ruled knowingly, recorded in the contract; B, split
  along the seal, the decision citations and Movement D to a GHI for civil rule (recommended); C,
  both undone. Operator: *"A"*.
- **W92 (2026-12-07, W35's corrections with no line).** None of § 13.4's "Today" defects had a
  line on § List of discrepancies, and most of W35's placed code corrections likely did not.
  Three options were put: A, one sweep, every placed correction with no line given its own `open`
  line under its package, graded by the seal's test, the grades reviewed as one table
  (recommended); B, the seven of § 13.4 only; C, no lines. Operator: *"A"*.
- **W93 (2026-12-07, the sweep's grades).** A read-only sweep of the amendment, the fifteen
  revision sections and the list found 37 placed corrections with no line, each graded *blocks*
  by the seal's test under the ruling of 2026-12-06 (*"C"*): a placed correction is planned, so its
  package cannot close without it. The table, with two merges (the `RO-<n>` help into RP-2's
  aliases, the *fix cycle* rename into RP-14) and three lines added (the one-home term witness,
  one maintenance-record entry per task, matrix A2's forward note), was put as one, two lines
  marked as blocking on the package-close argument alone. Operator: *"accept"*. RP-6's line for the
  requirements model's pool and ADR wording was then dropped, the fold making that correction
  (*"yes"*). An independent check of the 40 lines' citations and scope, run on the operator's
  *"yes, run the independent check"*, corrected 13 of them before they were written.
- **W94 (2026-12-07, the editorial counter's code rename).** W28 renamed `revision` to `edits`;
  the field stands in `models/catalog.py:111` and `catalog_reqs.json`, and no package was given
  the code rename. Three options were put: A, RP-12, which builds the FIX on the same base
  (recommended); B, RP-3 reopened; C, RP-5. Operator: *"A"*.
- **W95 (2026-12-07, `AGENTS.md:135`'s undo-verb count).** *"Two verbs undo a completion"* against
  five in code; W77 sends live misstatements to W35's route and § C named no owner. Three options
  were put: A, RP-14, whose migration map decides the count (recommended); B, RP-6; C, RP-0.
  Operator: *"A"*.

## 10. The gathering, closed

Every domain the first draft listed as owed was gathered from its sources, each read whole, and
every term was checked against the booked rulings. The per-track **Files read in full** lists
give the line counts. What a track read only in part is named there, and no absence claim rests
on it; every part-read was closed by another track's whole read.

| Domain | Track | Source record |
|---|---|---|
| Drydock vocabulary; the change ladder and the change order (rulings 32, 76) | A | [`gather-A-drydock-vocab.md`](drydock-taxonomy/sources/gather-A-drydock-vocab.md) |
| Control roles; personas and positions; the crosswalk and rejected synonyms; the constitution | B | [`gather-B-roles-personas.md`](drydock-taxonomy/sources/gather-B-roles-personas.md) |
| Each RP-n page's sub-units; the passage log; the classic-ADR change order; the repair strata | C | [`gather-C-rp-subunits.md`](drydock-taxonomy/sources/gather-C-rp-subunits.md) |
| Requirement kinds and REQ specializations; gates, lanes, ADR kinds, OBPI states; undo verbs | D | [`gather-D-reqs-gates-states.md`](drydock-taxonomy/sources/gather-D-reqs-gates-states.md) |
| Ledger events; alias stores and grammars; the identifier census | E | [`gather-E-events-aliases-census.md`](drydock-taxonomy/sources/gather-E-events-aliases-census.md) |
| R&D kinds and dispositions; insight types; GHI labels and states; chores; receipt and run ids; handoff and ceremony files; the hexagon map | F | [`gather-F-rnd-ghi-chores-hex.md`](drydock-taxonomy/sources/gather-F-rnd-ghi-chores-hex.md) |
| The naming lineage across every R&D record, the contract's rulings and the settled-ruling store | G | [`gather-G-naming-lineage.md`](drydock-taxonomy/sources/gather-G-naming-lineage.md) |
| The gate definitions; the hangar's door | this page | `docs/governance/GovZero/charter.md` and `src/gzkit/commands/mx_cmd.py`, each read whole |
