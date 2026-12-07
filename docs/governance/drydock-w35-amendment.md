<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# W35's contract amendment

> **Status: RATIFIED 2026-12-07** (operator, verbatim: *"yes, ratified"*), after a review with the
> operator section by section, each section confirmed. A dated record: the contract's § Rulings of
> 2026-12-07 carries § A, and the contract's live text carries § B. Drafted as the amendment
> W35 calls for (`drydock-taxonomy.md` § 9, 2026-11-23, operator *"A"*): *"one contract amendment
> (the operator's act) adopting the walk's rulings as canon and correcting the contract's text, plus
> a revision (W27's rung) on each owning package for its new scope, with each U-correction assigned
> to the package that owns its text."* The `[proposal]` marks below were ratified with the
> whole and stand as the operator's.
>
> **Where it sits.** Finding 5's order of work (the contract's § Rulings of 2026-12-06, operator
> *"a"*): the conceptual-model R&D (funded 2026-12-06), the taxonomy walk (finished at W79), **this
> amendment**, then the identifier kinds under W34, then every unit minted, then RP-14's baseline
> seeded. Executing W35 is part of clearing finding 5, a line graded *blocks return to service*, so
> the revisions it carries fall inside the seal's exception (*"except to repair a blocking
> finding"*, § Repair orders).
>
> **How it was read.** Whole, for this draft: the contract (2,116 lines) and RP-12's page (1,028
> lines), each by a read-only reader that quoted every touched passage with its line; the taxonomy
> (1,588 lines) and the RP-2, RP-4, RP-6, RP-11 and RP-14 pages by the drafting session; the
> conceptual-model record's decisions from the construction question to its close. The readers'
> reports are this draft's evidence; where this page summarizes a row, the cited line governs.
>
> **Marks.** `[ruled Wn]` cites an operator ruling. `[canon]` names the rule that already settles a
> point no question was put on. `[proposal]` is the agent's, ratified with the whole or struck.

## A. The amendment, as it would enter the contract

To be inserted as **§ Rulings of 2026-12-07 — W35's amendment**, after § Rulings of 2026-12-06,
with a status-banner line *"AMENDED 2026-12-07 by W35's amendment"*.

1. **The walk's rulings are canon.** W1 to W86 of `docs/governance/drydock-taxonomy.md` § 9 are
   adopted as canon for the work, repair and catalog taxonomy, with the conceptual-model run's
   decisions they cite (`docs/rnd/conceptual-model.md`, funded 2026-12-06). Where a ruling of this
   contract, a package page or the settled-ruling store states what a W ruling replaced, the W
   ruling governs, and the older text is corrected (live text) or carries a forward note (dated
   record), never rewritten.
2. **The one home.** The requirements model (`docs/governance/ieee/requirements-model.md`) is the one
   home of the ruled taxonomy (W14). The taxonomy page closes as a dated record once its rulings are
   folded there `[proposal: the fold is RP-0's, part of this amendment's execution]`, and the
   witness that refuses a units-of-work term or identifier grammar defined elsewhere is RP-2's,
   with W34's identifier module.
3. **The drydock is a return to service package.** This drydock is `RTS-0001-harbor-pilotage`
   (W32), carrying its packages `RP-0000` to `RP-0015` and the work packages W80 splits out
   (*"the packages it carries"*, the conceptual-model decision on construction). This contract is
   its specification. Return to service closes `RTS-0001` on the operator's return-to-service
   words, which ratify the handback (W48), and is no package's act (W85).
4. **Packages, orders, obligations and tasks.** A repair package `RP-nnnn-<slug>` holds repair
   orders `RO-nnnn-<slug>`, each binding FIXes `FIX-nnnn-<slug>`; a work package `WP-nnnn-<slug>`
   holds work orders `WO-nnnn-<slug>`, each binding catalog REQs `REQ-nnnn-<slug>`; a task
   `TASK-nnnnnn-<slug>` sits under one REQ or FIX (W6, W17, W22, W29, W30). Nothing sits below the
   task (W37). Every past and open unit of this drydock is minted as an order of its own kind; a
   past Gate 5 reaches the ledger only on the operator's re-attestation, and the unit is a
   discrepancy until then (W31, W80).
5. **Gate 5 and the closes.** Gate 5 is defined once, in the charter: the operator's attestation
   closing a work order or an out-of-service repair order with proceed, redirect, pause or
   terminate (W36). A line repair order closes on the independent reviewer's confirmation (W79). A
   package closes by the operator's separate act, a repair package on a read of its orders' final
   inspections and Gate 5s (W85); a feature package by its value attestation; the RTS package by
   return to service.
6. **The construction the drydock builds.** It is carried in work packages of work orders binding
   catalog REQs admitted in the drydock (W80); a package holding both kinds is split by what each
   part is, RP-12 now and the others at their order's opening (W80, W84). It ships in a minor
   Release Package `GZ-<maj>.<min>.<patch>-<slug>` at return to service; repairs and refactors ride
   patches (W78; the requirements model's input table).
7. **The pool.** A pool entry is a feature package in draft status, `FP-nnnn-<slug>` with its
   `ADR-pool.<slug>` alias, out of draft when every listed outcome is admitted; a real decision in
   it becomes a proposed ADR (W71, W73 to W75). The drydock lands the definition; the conversion of
   the entries is #1435, at civil rule (W76).
8. **Change.** A package changes by pen and ink, revision, attachment or supplement, each a ledger
   event on the package; alteration and departure from specification are two lists on the package
   (W27, W43). `CO-n` retires; the contract's text changes only by contract amendment beside a
   revision on the owning package (W43). The ADR's counter is its edition (W82).
9. **Words.** *Level*, the noun *run*, the noun *block*, *package* and *freeze* are never written
   bare as terms of art (W53 to W58, W81, W83); bare *order* means the order level (W26, W84); bare
   *repair* is the kind of work (W57). A term canonical to Python is not renamed (W56).
10. **Records.** The passage log is a closed dated record from 2026-11-24 (W50); the six rows
    appended after that date stand as written and are marked as appended after the close. The
    maintenance record takes one `ENT-` entry per task. A contract amendment is recorded by
    `mx_contract_amended` at its commit and by its § Rulings entry. Until the decision events of
    the conceptual-model run's row 1(a) land, an operator ruling stays an insight record and a
    handoff entry, as § Records reads today.
11. **The floor.** The floor is `GATE5_INVARIANTS`: gate5-attestation, secrets, operator-pii,
    ledger, grader-gaming. What safe mode never suspends is the floor plus the PRIME DIRECTIVE, no
    control removed, and the checks pinned by check level (W47). The operator rules entry, exit and
    lease renewal; the agent performs them through `gz-mx` on the operator's word (W47).
12. **Exit.** `gz mx exit` runs the full-strength re-run and holds the marker; the session drafts the
    handback; the operator's ratification, the return-to-service words, closes the flag (W48). § Exit
    item 9 carries the maintenance record, not the passage log (W50). The clause *"or earlier at the
    operator's word"* is struck, as the ruling of 2026-12-06 put it out of use `[canon]`.
13. **Revisions.** Each owning package takes the revision in § C of this amendment as its page's
    dated revision section today; its ledger event is booked when the package is minted, since no
    package is a record yet `[proposal]`.

## B. The contract's live text, corrected

The live sections are corrected in the same commit as § A. Grouped by section; the reader's line
numbers are those of the contract at `943e07106`.

| Section (lines) | Correction | Rule |
|---|---|---|
| Status banner (3–12) | add *"AMENDED 2026-12-07 by W35's amendment"*; add the missing banner lines for 2026-11-08, 2026-11-30 and 2026-12-06 | W35; drift |
| § Purpose (78–84) | the drydock is `RTS-0001-harbor-pilotage`, carrying repair packages `RP-nnnn` of repair orders `RO-nnnn`, FIXes and tasks, and the work packages W80 splits out | U2, W6, W29, W30, W32, W80 |
| Diagram (95–149) | `REQ-nnnn-<slug>`; *"Draft feature package admitted"*; work package *"REQs from its declared outcomes"*; repair order *"its FIXes, order freeze once known"*; `RTS` groups `WPD` too; the Release Package node relabeled `GZ`; *"a squawk's write-up"*; `AIR -- construction --> WPD`; line repair orders close on review; a draft FP may list unadmitted outcomes | W17, W20, W71, W74, W58, W80, W78, W40, W46, W79 |
| § General arrangement (107, 159–160) | *"four work levels"*; *"work or repair package, work or repair order, task"* | W53, W56 |
| Records table (165–179) | rows added for `FIX-`, `RP-`, `RO-`, `RTS-`; ids given for `WO-` and `FP-`; REQ `REQ-nnnn-<slug>` with `edits`; FP draft status and its value attestation as its own act; ADR `ADR-nnnn-<slug>`, proposed, Current or Retired, counted by edition; work package `WP-nnnn-<slug>`, kind `work`, a declared outcomes list, closed by the operator's act; work order with its REQ list and order freeze; task under one REQ or FIX; Release Package `GZ-…`, *"the lowest-version open Release Package"*; ledger *"order and package freezes, attestations and decisions"*; *"exactly three catalog levels"* | W6, W13, W16, W17, W20 to W22, W28 to W33, W36, W46, W58, W71, W73 to W75, W78, W82, W83 |
| § How work moves (184–214) | a draft FP admitted in place of *"a pool entry pulled"*; work package with declared outcomes; repair package closes by the operator's act; a GHI closes when every FIX answering it holds; *"kept as legacy"* in place of *"frozen"* for legacy ids | W11, W20, W36, W46, W58, W71, W74 |
| Processes table (230–236) | *"for its check level"*; *"the R&D run"*, *"the chore run"*; orders closed through Gate 5, the package by the operator's act; a squawk as one reported discrepancy | W36, W40, W53, W54, W85 |
| § The rails (252–253) | *"holding repair packages, each of repair orders"* | U2 |
| § What is suspended (274–300) | *"outside the floor (`GATE5_INVARIANTS`)"*; *"each task sweeps"*; the floor and what never suspends named apart, as § A item 11 | W37, W47 |
| § Division of labor (316–322) | the operator rules entry, exit and renewal, the agent acts through `gz-mx`; *"each task one commit"*; *"cleared by the tag-out log's clearance"* | W37, W47, U10 |
| § Mandate (332, 338) | ids under W17 and W30, old names resolving as aliases; *"the work and repair package, order, FIX and task structure and the RTS record"* | W29, W30, W32, W38, W6 |
| § Records (348–374) | `Task: TASK-nnnnnn`; per task; maintenance record one entry per task, the passage log closed; § Repair packages the list of this drydock's packages, state moving only by ledger events; *"never through a package revision"*; § A item 10 for rulings | W22, W30, W37, W43, W50, U2, U10 |
| § Repair orders (377–416) | heading *"§ Repair packages"*, column *"Package"*; `RP-0000` to `RP-0015`; *"its owning package or a revision"*; *"the induction freeze"*, *"a planned package's own witness"*, *"no revision or widening ruling"*; *"a repair order disconnects … its last repair order owns it"* (the operator's quote at 394 verbatim); each row's wording per § C | U2, W26, W27, W30, W58 |
| § Exit (421–470) | the preamble per § A item 12; item 6 *"tasks"*; item 8 *"its owning package"*; item 9 per W48 and W50; *"Pool entries are draft feature packages, converted under #1435 at civil rule"*; item 11 *"the package specifications"* | W26, W37, W48, W50, W71, W76, U2 |
| § List of discrepancies (1757–1772, headings, lines) | *"stands as the list's record"*; *"Each repair package … This list is its compliance record … every item a package touches"*; *"cleared with the alarms on; a package closes by the operator's act when all its lines are cleared; each repair order by Gate 5"*; headings `RP-0000` …; *"Every open package"*; line wording: *"per-task record"*, three-letter families `SES`, `DEC`, `MNT`, `CO-6` → *"a revision on RP-6"*, *"order-freeze lock"*, `edits`, *"reworks"*, *"a work package"*, *"the revision of 2026-10-30"*, `RP-0009-astral-toolchain` (alias `WP-0001`). A line's grade, state and authority never change | U2, U10, W19, W26, W27, W28, W29, W30, W37, W46, W58, the 2026-10-30 recode |
| § Passage log header (1939–1941) | a note: *"Closed 2026-11-24 (W50) as a dated record; Act column kept as history; rows after 2026-11-24 appended after the close; the maintenance record succeeds it."* | W50 |
| Dated records named as owed (1030; 1350–1353) | forward note at line 1030: *"Each `RP-n` is a repair package holding repair orders `RO-nnnn` (W29, W30)"*; the superseded section's *"Standing from it: the WP-4 shapes"* amended to *"the WP-4 shapes withdrawn 2026-11-22 (W24)"* as W24 itself directs | U2, W24 |

The contract's other dated records (about 25 passages the reader listed, the 2026-10-17 to
2026-12-06 rulings and the superseded sections) are not rewritten; § A item 1 is their forward note.

## C. The revision on each owning package

Each is a dated *Revision of 2026-12-07 (W35)* section on the package's page, listing its new scope
and the corrections to its own text. Wording-only corrections follow W53 to W58 and W26 on every
page; they are listed once here and not repeated per package.

**RP-0, the drydock itself** (the contract; its own page carved by W51). New scope: this
amendment's execution, the requirements-model fold `[proposal]`; the RTS record and `gz mx enter`
requiring it (W32, #1303); the page renames behind a path-alias map and RP-0's own page (W51);
the minting of every unit (W31, W80; finding 5); `gz mx exit` holding the marker until ratification
and the `gz-mx` skill's step order (W48); the doctrine's, skill's and banner's wording for W37, W40,
W47 and W48; the template `safe_mode_contract.md` (U2, U6, U9).

**RP-2, the identity seam, reopened as `RP-0002`** (W34). New scope: one domain module of
identifier value objects, one class per kind, for every record kind (`REQ`, `FIX`, `TASK`, `WP`,
`RP`, `WO`, `RO`, `RTS`, `FP`, `GZ`, `ADR`, `TAG`, `ENT`, `DSC`, `D`), each with its prefix, minimum
width (four, six for `TASK`), frozen slug, `create`, short-form resolution and numeric ordering
(W17, W29, W30, W33, W78); the table of kinds derived from the classes and witnessed against the
requirements model's list (W14, W34); old names resolving as aliases (`RO-n`, `WP-01`, `ORD-…`,
`O2`-style citations staying citations, the conceptual-model sub-ids table); findings 1 and 2's
lines (the blind witness, the parent fields). The ADR's identity is put at the order's opening
against H2's RP-6 (W84; the handoff's advised step 4). Its past close is a discrepancy until
re-attested (W31).

**RP-4, release.** New scope: the Release Package's id `GZ-<maj>.<min>.<patch>-<slug>` (W78); the
feature-package store holding `draft` `FP-nnnn` records with the `ADR-pool.<slug>` alias, a package
leaving draft when every listed outcome is admitted, and the value attestation its own named act
closing a feature package (W36, W71, W73, W74); the amendment's release ride-along (W42); the
template's `REQ-C0000` with the template (W1, W24). Corrections: *"change order"* → *"revision"*
(W27); ruling 9's *"work order"* holds under W80, the drydock's construction now having work
orders.

**RP-5, work packages.** New scope: the store kind `delivery` renamed `work`, agreeing with the
`WP-` prefix (W46, W86); the declared outcomes list on the work package (W20) `[proposal: W23 had
put W17 and W20 to W22 on RP-14; under W80 the drydock's construction needs them now, so W20
goes to RP-5, which owns the work-package model, and W21 and W22 to RP-12, which built the order
record and the task start]`; the four-rung ladder in `WorkPackageRung` and the supplement as a new
package record naming its parent (W27, W43); *task card* out of the RP-5 title, the matrix and
`models/catalog.py:218` (U6); `parser_wp.py:272`'s `RO-n` help (U3); the WP-01 store's retired
terms (U6, U10).

**RP-6, superseded canon.** New scope: the charter's one Gate 5 (W36, W79) and its acknowledgement
of an amendment (W42); the constitution's *Order* split into standing and tasking order (W26), its
*"which is return to service"* (U7) and its maintenance visit (W46); the identifier program and
`ADR-pool.identifier-ladder-migration` made dated records, *change proposal* and `ECP-` retired,
`AGENTS.md`'s *"pool is an ADR kind"* corrected through the content skills (W38, U4, U5); the pool
wording in the requirements model corrected from *intentions* to *draft feature packages* (W71,
replacing RP-6's own *"Pool entries are intentions"*); the classic ADR's id `ADR-nnnn-<slug>` under
W17 with its editions and `proposed` status (W71, W75, W82, U14); the GHI sense of *work order*
retired in `rnd-discipline.md`, `ghi-author`, `ghi-close` and `chore-class-system.md` (W39), with
`rnd-discipline.md:300`'s *freeze* and Gate 5 rows (W58, W66); `doctrine-merge.md` (U1, U4, U5,
U8, U9, U13); the heavy-only Gate 5 texts (U12). Corrections: *"CO-1"*, *"CO-2"* → *"RP-6's
revision of 2026-11-08"* (W27).

**RP-11, intake.** New scope: intake takes the draft feature package's shape, an entry being
`FP-nnnn` in `draft` from the start, admission changing its status (W71, W73, W74), replacing
*"The pool stays a store of intentions"* and ruling 8's `Pulled` mark; the parent field on each
catalog record (W3); the shipped seed `src/gzkit/catalog_seed.json` re-coded with the store (T8,
W33). Corrections: *"exactly three catalog levels"* (W83); *"change order"* → *"revision"* (W27).

**RP-12, the contractor kit, split under W80.** New scope:
- the split itself: the kit construction carried in a work package of work orders binding catalog
  REQs admitted in the drydock, the FIX cases (kit rulings 157, 161, 163) in `RP-0012`'s repair
  orders (W80);
- the FIX record: `data/catalog/fixes.json`, `FIX-nnnn-<slug>`, naming its order and no package,
  `supersedes` and `repeats` (W6 to W9, W13, W16, W57), reversing kit rulings 45 and 50's repair
  REQ, and ruling 30's and 53's terminate and redirect clauses (W7, W8);
- one proof path for REQ and FIX, `proof_recorded` with an `obligation` field, and the REQ-kind
  checks reading catalog REQs and FIXes (W18, W77 group 2, W86);
- the order record listing the REQs or FIXes it binds, reversing ruling 46 (W21); the task's
  parent one REQ or FIX, its start event naming its order (W22) `[proposal, as under RP-5]`;
- `WO-`/`RO-` in place of ruling 43's `ORD-` series (W30); every O-number minted, ruling 165
  reversed, O1 to O7's Gate 5s re-attested (W31);
- the package close without a decision field (W36); a GHI closing when every FIX holds, `ghi-close`
  amended for repair work (W11); line repair orders closing on review (W79);
- the positions record binding personas to positions beside the project glossary, `ROLE_PERSONA_MAP`
  reading it, each dispatch record naming position and persona, the persona files no longer calling
  themselves roles, `SpecReviewer` and `QualityReviewer` everywhere (W45, the conceptual-model
  decision on W45's store, ruling 301);
- the maintenance record, one `ENT-` per task (W37, W50); the dispatch report, the three refusal
  messages in `mx/discrepancies.py` (W48);
- `fix cycle` → `rework` in rulings 57, 72, 132 and `events.py:1793` (W19, U10, W81), the log's
  docstring (U11).

Corrections: *"by its repair package's return to service"* → *"by its repair package's close"*
in ruling 267 and every Mode Contract row (W85); *"change order"* → *"revision"* (W27);
`delivery package` → *work package* (W46); `revision` → `edits` (W28); *"crosswalk"* → the project
glossary (ruling 301) or the positions record (W45); *"act"* → *"task"* (W37); *"handback"* →
*"dispatch report"* where it means a subagent's return (W48); live `RO-13's F1` (line 55) → RP-13's
order (U3). The page's numbered rulings become a dated record pointing at the requirements model
(W14; the conceptual-model decision *the sub-ids are settled*).

**RP-13, the two-way mode contract** `[proposal: W35 named six packages; W44 adds MEL scope here]`.
New scope: the MEL role field's two census names renamed, interlock and annunciator, RP-10's alarm
and tripwire standing (W44); *"takes its check level"* in place of the retired standby level (W53,
T17).

**RP-14, the forward migration.** New scope: the migration to the work order, not the work package
(U4, the 2026-11-03 amendment); the total legacy-to-successor map of ADR states, OBPI states and the
undo verbs, written once (W77 group 1); the acceptance *run id* renamed to the package or order id
it holds (W54); `fix_cycles` → `reworks` in the bound and *rework block* (W19, W81); W17 and W20 to
W22 applied to legacy units as they migrate (W23, read under W80). Correction: *"tranche"* → its
orders by id (W37).

**Wording only** (no new scope): RP-1 and RP-7 (*"tasks (a) to (g)"*, *"revision of"*), RP-8
(*"kept as legacy"*, *"revision"*), RP-9 (`RP-0009-astral-toolchain`, alias `WP-0001`), RP-15
(*tranche* → orders; U2 at line 8), RP-3 (its close a discrepancy until re-attested, W31; *edits*;
*order freeze*).

## D. U1 to U15, each with its owner

| # | Owner | Note |
|---|---|---|
| U1 | RP-0 (doctrine), RP-6 (`doctrine-merge.md`) | |
| U2 | RP-0 (contract, doctrine, template), RP-5 (`harbor-ro5:21`), RP-15 (`harbor-ro15:8`) | |
| U3 | each package's own page; RP-5 (`parser_wp.py:272`); RP-12 (line 55) | the reader found U3's *"but RP-12's"* wrong at line 55 |
| U4 | RP-6; the hexagonal-specification record carries a forward note, as an R&D record | |
| U5 | RP-6 | |
| U6 | RP-5 (title, matrix, model, WP-01 store), RP-6 (program, pool ADR), RP-0 (template) | |
| U7 | RP-6 (constitution), RP-5 (matrix A2) | |
| U8 | RP-0, through the content skills | an `AGENTS.md` corpus change, attested |
| U9 | RP-6 (`doctrine-merge.md`), RP-0 (template) | |
| U10 | RP-0 (banner, `mx-mode.md`, `gz-mx`), RP-12 (kit rulings, `events.py`, the probe), RP-5 (WP-01 store) | |
| U11 | RP-12 | |
| U12 | RP-6 | |
| U13 | RP-6 | |
| U14 | RP-6 | with the classic ADR's revision |
| U15 | done | W70's forward note is seated in the settled-ruling store |

## E. Contradictions the readers found, settled by canon

Each was checked by the method of *W9 stands* (`docs/rnd/conceptual-model.md`); the seven that
were contradictions between rulings were put and are W80 to W86.

- *The seal against W35's revisions.* Finding 5's line names *"W31 and W35 unexecuted"* and is
  graded *blocks return to service*; executing W35 repairs it, which is the seal's exception.
- *Four, six or five guards.* W47 rules the floor `GATE5_INVARIANTS`, five guards (§ A item 11).
- *Discrepancy lines, live or dated.* The 2026-12-06 regrade edited lines in place while keeping
  their text; a line's wording is corrected under W26 to W58, its grade, state and authority never.
- *Executive decision 2's Release Package document.* RP-4 ruling 7 retired the template and W78
  rules the id; the decision stands for what it still says (§ Superseded on 2026-10-17's other
  parts).
- *W7 against W63.* W63 ruled the word *terminate* unchanged; its description of an order's REQ
  returning unbound describes the code as it stands and rules nothing on the FIX, which W7 governs.
- *W45 against ruling 25 (O6 and O8).* Both are overtaken by ruling 301 and the positions record.
- *W46's and U3's citations.* W46 cites kit rulings 80 and 81 for *"delivery package"*; the phrase
  is in rulings 44, 47, 61, 69, 76, 78, 103, 209 and 239. U3 excepts RP-12 though line 55 carries
  `RO-13`. Both are corrected on this page's ratification.

## F. What this amendment does not do

No code changes, no identifier is minted and no store is written by ratifying it. The identifier
kinds (W34), the minting (W31, W80) and RP-14's baseline follow it in finding 5's order, each its
own act. Each package's new scope is worked under that package's orders once minted, its
contradictions put at the order's opening (W84). Conceptual-model rows 1(a), 1(c), 1(d), 4, 5 and 7
keep waiting on their own go; W80 is row 1(b)'s.

## Ratification

Put to the operator whole. On ratification, in one commit with `mx_contract_amended` booked:
§ A enters the contract, § B's corrections are applied, the banner line is added, and this page
becomes the dated record of the amendment. Each § C revision lands on its package's page in the
same or the following commit, and the U-corrections in other files land with their owners' orders.
