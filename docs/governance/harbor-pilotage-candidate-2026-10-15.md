<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# The harbor pilotage contract

**In force.** Ratified 2026-10-15, replaced by this short form on 2026-12-29 (operator, verbatim: *"Switch to the short. Make sure it captures the essentials from the old. Short, simple, sweet, direct. That's the rule of the day."*).

The long form is kept whole in [the history](harbor-pilotage-history-2026-12-29.md): every ruling, the full wording of every open line, and the passage log. A page or a comment that cites one of this contract's dated rulings, or a section not found here, means the history. Where the two disagree, this page governs.

## Purpose

GZKit is in drydock, out of service since 2026-10-20, so its structure can be repaired quickly with most safeguards lowered. It then returns to normal service under the new structure.

The structure being replaced is the ADR-to-OBPI process. One record carried a decision, its requirements, its work and its release, and that failed. The drydock is done when the replacement works end to end:

- **Requirements** live in a catalog, each with its own identity and proof.
- **ADRs** record one architecture decision each, and carry no work.
- **Work** runs in packages, orders and tasks. No new work uses the OBPI, and every work order runs [the OBPI's pipeline](#the-obpi-pipeline-comes-across-whole).
- **Repairs** run the same way, each fix answering one GitHub issue.
- **Releases** are planned and recorded on their own.

The drydock builds this structure and does not fill it. The one accepted exception is the Operator Addendum, a single outcome delivered here. The sea trial also needs some real new work, which the operator picks. Everything else in the backlog waits for normal service.

This contract is the specification of the return to service package `RTS-0001-harbor-pilotage`.

## The OBPI pipeline comes across whole

**This is the part of gzkit most worth keeping.** The operator, 2027-01-01: *"Easily the most effective and valuable part of gzkit prior to the dry dock was the OBPI pipeline."* And: *"we're going to fully replicate for work orders the OBPI pipeline. So that's given work."*

The drydock replaces where the OBPI sat, inside an ADR and tied to its release. It does not replace how the OBPI ran. The work order takes its place and runs the same pipeline:

1. **Load the context.** Work starts from a plan that has been approved and audited.
2. **Build.** A fresh builder takes one task at a time. A requirements reviewer and a quality reviewer pass each task before the next one starts.
3. **Verify.** Every requirement is shown to be met.
4. **Present the evidence.** The evidence is replayed, Codex reviews the work independently, and then the pipeline waits for the operator. It waits every time, whatever the size or level of the work. *"that always required my attention - by design"*.
5. **Sync and account.** The pipeline is finished only when this stage is.

- **Its own stage procedures are the design,** in `.gzkit/skills/gz-obpi-pipeline/`. This list is a signpost, not a shorter version to build from.
- **Nothing is dropped by silence.** Every control in `data/obpi_pipeline_control_inventory.json` is carried over, or changed by a ruling the operator gave knowing what it changes. An agent that finds a gap reports it.
- **The testing table still wins** on how often tests run.
- **The lighter way of running an order on the drydock page lasts only as long as the drydock.**

The details are in [the specification](specifications/moves-and-roles.md#the-work-order-pipeline).

## Authority

**The operator (`g0`)** rules every structural question, initiates every package, admits every outcome, attests Gate 5 at each order, closes each package by a separate act, and rules the lease and the exit.

**The agent** settles what the rulings or the code already answer, and says which it used. It brings the operator the rest, with the facts and at most three options. It never writes the operator's words.

**How work is done** is on the drydock page, `AGENTS.override.md`: how an order runs, how review ends, and the locked testing table. In addition:

- An order restores every safeguard it disconnected before it closes, to the old state or the new one.
- Give each task the cheapest model that can do it.
- Three records are kept: the tag-out log (what is switched off for now; empty at the exit), the maintenance record (what was done) and the list of discrepancies (what is still wrong).
- A ruling is recorded when it is given. Every session ends with a handoff.

**The scope is sealed.** The repair packages are `RP-0000` to `RP-0015`, and none is added. A new finding blocks return to service only if it makes an exit condition, or a planned package's own check, read false. Everything else becomes a GitHub issue for normal service.

**This contract changes only by its own amendment,** on the operator's word, never through a repair order. Each committed change is booked on the ledger, and this text is corrected in the same act.

## What is suspended, and what is not

**Suspended until the exit:**

- Every guard outside the floor is advisory.
- The maintenance lease runs a week at a time.
- The long checks do not run: the slow commit and push hooks, and `gz check` at push.
- The agent may cut and run repair orders without a separate initiation for each.
- No OBPI is initiated or completed.
- *Fix it immediately* becomes *put it on the list*. Lint is the exception: each task leaves its own files clean.

**Never suspended:**

- The floor: Gate 5 attestation, secrets, operator personal information, the ledger written only through `gz`, and no gaming a check.
- The Prime Directive.
- Lint and the fast static checks, the pytest ban, and commit authorship.
- No control is removed. One switched off here is restored by the exit.

Checks that break code to see if a test fails (canaries, mutants, red-green pairs) are chores. They block nothing and are not owed at the exit.

## The general arrangement

The terms are defined in the [requirements model, § 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14). This is how the parts work together.

- **A requirement enters** the catalog on the operator's word, inside an outcome: one reviewable deliverable that names its source and the code it owns. It comes from a draft feature package, an R&D sign-off, a deferred finding, the operator's word or an accepted ADR. Admitting it starts no work.
- **A work package** groups work orders and names no outcomes (operator, 2027-01-02: *"the outcomes sit with the orders and not the packages"*). **Its work orders** bind requirements, whose outcomes are theirs, freeze them, and run them as tasks of one commit each. The operator attests Gate 5 at each order (proceed, continue, redirect, pause or terminate), and closes the package separately.
- **An outcome is validated** when every approved requirement has passing proof and every order that delivered them closed as proceed. Nobody declares it; it is read.
- **A repair** runs the same way, through a repair package and repair orders. An issue closes when every fix answering it holds. In normal service a repair order closes on an independent reviewer's confirmation instead of Gate 5, unless a fault in what it repairs could do critical or catastrophic harm: then it needs Gate 5 too (operator, 2027-01-01: *"approve group 6"*).
- **A Release Package** carries the version and holds outcomes and repairs. Work comes from the lowest open version, in the operator's order. It closes at release attestation with one ledger record of what shipped.
- **A feature package** tells why a group of outcomes belongs together. A person attests its value when they ship.
- **An ADR** becomes current only when the operator approves a named edition. Finishing work never makes one current.
- **Links never drive lifecycles.** When a record changes, check the ones linked to it; amend one only when its own meaning changes. Old identifiers stay readable.

```mermaid
flowchart TB
  subgraph intent["Product intent"]
    PRD["PRD: FRs and § 7 attributes"]
  end
  subgraph truth["The product's truth: the catalog"]
    FAM["Family SES"] --> CAP["Capability SES1<br/>never carries work"] --> OUT["Outcome SES1.4<br/>source, modules (its contract)"]
    OUT --- REQ["REQ-nnnn-slug<br/>proof lives in the ledger"]
    OUT -.- FEAT["Feature file @SES1.4<br/>user-facing only"]
  end
  ADR["ADR: decision record, peer of the catalog"]
  FP["Feature package, the epic<br/>the story of why, and its outcomes"]
  subgraph doors["Intake: five doors"]
    D1["Draft feature package admitted"]
    D2["R&D sign-off"]
    D3["Deferred finding at handback"]
    D4["Operator's word"]
    D5["Accepted ADR"]
  end
  subgraph labor["Labor: work or repair package, order, task"]
    WPD["Work package, the story<br/>groups work orders; names no outcomes"]
    WPR["Repair package<br/>its issues, answered by FIXes"]
    WO["Work order<br/>REQs married to tasks, frozen"]
    RO["Repair order<br/>its FIXes; order freeze once known"]
    TASK["Tasks<br/>one commit each"]
  end
  RTS["Return to service package, the epic<br/>why the flag opened, and its measure"]
  subgraph version["Version"]
    GZ["Release Package GZ-version-slug<br/>plans outcomes and packages"]
    RR["release_recorded<br/>the completed work orders and issues"]
  end
  subgraph standing["Standing processes"]
    SES["Session: the handoff's bookends"]
    MODE["Mode: on the line, or out of service"]
    CHO["Chores"]
  end
  GHI["GitHub issue: a squawk's write-up"]
  AIR{{"Airlock: transit gate, slice from modules"}}
  PRD --> FAM
  D1 --> OUT
  D2 --> OUT
  D3 --> OUT
  D4 --> OUT
  D5 --> OUT
  ADR --> D5
  ADR -. governed_by .-> OUT
  GZ -- selects ready members --> OUT
  OUT -- cut, frozen, commenced --> AIR
  GHI --> AIR
  AIR -- construction --> WPD
  AIR -- repair --> WPR
  WPD --> WO
  WPR --> RO
  WO --> TASK
  RO --> TASK
  WO -- Gate 5; outcomes validated as derived --> RR
  RO -- Gate 5, or review on the line --> RR
  RTS -- groups --> WPR
  RTS -- groups --> WPD
  RTS -- return to service at close --> MODE
  FP -- lists, at most one package per outcome; draft until all admitted --> OUT
  GZ -- takes whole or in part --> FP
  GZ -- ships as --> RR
  RR -. value attested .-> FP
```

## Exit — return to service

In this order, with no earlier exit:

1. **The eight steps and the exit work are done,** and every blocking line is cleared on its evidence.
2. **The exit conditions below read true.**
3. **The sea trial passes.** Real new work runs from the catalog through several changes in a row, on the same records: a first release, a changed requirement, something put off, and a later release. One real repair runs from an issue to a release. Then an agent that had no part in the design works out, from the records alone, what was decided, by whom, and what shipped. No agent leads the judging of its own design: the operator decides whether the system holds. If not, each deficiency becomes a blocking line. Ruled 2027-01-02 (operator, verbatim: *"b"*, to running the whole test before the exit). The test in full: [whether the new structure works](specifications/standing-rules.md#whether-the-new-structure-works). *(Which work it runs is decision 4.)*
4. **Acceptance preparation is done.** This is the work of turning the lights back on. Every alarm is run at full strength while the drydock is still open, the overdue chores are run, and the skills are reviewed. What they turn up is fixed, carried by name, or dropped by the operator. The operator sees what turning the lights back on will mean before approving anything.
5. **The operator approves the handback,** in return-to-service words. The drydock stays open until then.
6. **`gz mx exit` runs on those words.** It runs the full set of checks, `gz check --full`, with every guard at full strength. Red keeps the drydock open; green closes `RTS-0001`.

Ruled 2026-12-29 (operator, verbatim: *"The dry dock stays open until I approve the handback. Full stop."* and *"We might even just say fixing all kinds of crap as a condition of turning the lights back on."*). The way of working in the drydock is expected to become the normal one: preparation brings a check back only where it earns its place.

### Exit conditions

| Condition | How it is read |
|---|---|
| One identifier module serves every record kind, and a record's parent is read from its stored field | `gz validate --id-seam` |
| The catalog, family and release records and their checks are in place, and the catalog holds only what this drydock admitted *(decision 6 is open)* | `gz validate --catalog` |
| `gz closeout` runs from a Release Package | a dry run, then the sea trial |
| New decisions use the new ADR form, and approving an edition is on the ledger | the `RP-0006` lines |
| The charter defines Gate 5 once, at the order; the constitution names return to service as the operator's own act; *work order* means only the order level | the `RP-0006` lines |
| Loaded instructions send new work to work packages, and every command that creates OBPI work or a version-shaped ADR refuses. History stays readable | each command's refusal |
| ADR-0.35.0 is locked, and the plan for its unfinished work is booked | the `RP-0008` plan |
| The toolchain follows Astral's project discipline | `gz validate --astral-discipline` |
| Every alarm is back on and the full check is green, with known debt held in its baselines | `gz check --full`, inside `gz mx exit` |
| A page for normal service replaces the drydock page and carries the testing table unchanged. An old instruction file returns only when needed | the page |
| The replacement is described in one clear place | § The general arrangement and the requirements model |

### The handback

One document, ratified by the operator, holding:

- every blocking line, cleared, with its evidence;
- every other open line, with its holder and the event it is due by;
- each order's Gate 5 decision, and each package closed or carried;
- the maintenance record, and the tag-out log, empty;
- the departures accepted, the Operator Addendum among them;
- known debt that no gate reads;
- the suspended rules, restored.

A package whose remaining lines are all due by a later event stays open as their holder. Normal service also takes up the context budgets, the removal of `gz obpi`, most of the outdated-documents sweep, the pool's conversion (#1435), the mode contract across all controls, the ADR inventory, the 0.35.0 release and the campaign plan.

## What may change, and what may not

Ruled 2026-12-29 (operator, verbatim: *"there's a kind of 2 tiers, right? Things you can't change, which are records of actual events, and things you can change"* and *"Logged receipts and things of that nature we don't change."*).

| Tier | What it holds | On a rename |
|---|---|---|
| **Records of events** | The ledger, receipts, insight logs, reported bugs, handoffs, recorded rulings and the operator's quoted words | Never changed. [Old names](old-names.md) says what each old name is called now |
| **Working artifacts** | Code, comments, tests and their `@covers` marks, help pages, skills, rules, designs, package pages, and the specifications of work items in the catalog | Changed to match what was settled. Git keeps what they said before |

- A working artifact the ledger also tracks, such as a catalog requirement, is changed through its `gz` verb.
- **Finished work gets no new records.** New and unfinished work uses the new ones.

Where the history's wording of a line below asks for more than this, this section governs.

## Correct afterwards, never mid-song

Ruled 2026-12-29 (operator, verbatim: *"We state what we want, we let you play the song, then we correct the shit later on. We'll fix it in the mix."* and *"Fingerprinting plus blame is the name of the game."*).

- **Reference, never retype.** Packages and orders hold the catalog's ids; the wording is read from the catalog. Only a record's own purpose is written in it.
- **Fingerprint.** The ledger holds what `gz` last wrote to each of the six catalog files it writes, field by field. A field that does not match was changed outside `gz`. Families, externals and delivery events have no `gz` command and are left out (operator, 2026-12-29: *"A"*).
- **Blame.** A mismatch names the commit, the package and the session that made it. Agents commit under the operator's identity, so the ledger records the session of each commit that changes one of these files. Commit messages gain no session line (operator, 2026-12-29: *"A"*; 2026-09-01: *"Never"*).
- **Repair.** The finding is one message, *changed outside gz, restore it*, and goes back to an agent as cleanup.
- **When.** As a chore, and once before an order closes or a release ships. It never blocks an edit or stops work midway, and has no canaries or mutants.
- **Reviews.** Three rounds at most. Then a fresh agent sizes up what is left, and then the operator rules.

## What is built, and in what order

Ruled 2027-01-02 (operator, verbatim: *"A"*). Each step is built to [the specification](specifications/README.md), in force since that day. The drydock builds only what its steps and the sea trial need. The rest is built in normal service, through the new pipeline.

| | Before the exit | Step below |
|---|---|---|
| 1 | Finish `RO-0008`. It goes back to work only on the operator's own words | none |
| 2 | Compare the OBPI pipeline with the specification, control by control. No code, and it may start before 1 | 6, its first task |
| 3 | Notice and trace a catalog file changed outside `gz` | 2b |
| 4 | Four commands, for packages and orders | 3 |
| 5 | Fix records, then orders and tasks: goals, outcomes, trials, levels, and the operator trying the work at Gate 5 | 4 and 5 |
| 6 | The full pipeline for work orders, as its own skill and tools | 6 |
| 7 | Feature packages and releases, changed promises included | 7 |
| 8 | New OBPI work is refused | 8 |
| 9 | The exit work, the sea trial and the handback | the exit |

**After the return to service:** risk records, measures, the sweep between minor releases, the full list of controls, the positions of agents, the glossary, fuller ruling records, the new campaign plan, and moving the old work over.

## Decisions still open

Asked one at a time. Each shows the recommended answer, and none is in force until the operator rules.

| # | Question | Recommended |
|---|---|---|
| 4 | Which pieces of new work does the sea trial run? That it runs end to end, through several changes, was ruled on 2027-01-02 | To be proposed. The Operator Addendum is now too small, since additions are kept in `HANDOFF.md`. `RO-0003` is the repair |
| 5 | Do the tests that name no requirement get requirements before the exit? | No. Hold them all in the baseline, which shrinks as requirements are admitted |
| 6 | May the withdrawn `OUT-0001` stay in the catalog beside its replacement? | Yes. Withdrawal keeps history whole |
| 7 | What grade do 3169, 3180, 3181, 3085 and 3097 take? | Due by a named event. 3169 as its record says; 3180 and 3181 first in normal service, held by `RP-0008`; 3085 held by `RP-0014`; 3097 dropped to the canary chore |
| 8 | Do three pieces of exit work get lines: #1271's repair, the [work-structure draft](work-structure-draft.md), and `RP-0008`'s plan for ADR-0.35.0? | Yes, one blocking line each |

Lines 3077 and 3079 also need a ruling on which of their gaps still matter.

## List of discrepancies

The number on each line is its line number in [the history](harbor-pilotage-history-2026-12-29.md), which never changes. **The full wording there, *cleared when* included, decides whether a line is cleared.** The cleared lines are there too. Four more lines block from the ledger, all exit work: `DSC-0021` and `DSC-0022`, the exit command's full set of checks (#1271), and acceptance preparation. New lines go on the ledger, through `gz wp discrepancy`.

### Step 1, tidy up

No order. What is built is closed on its evidence, and the names and wording are put right.

- `open` **blocks return to service** — 3077, RP-0014: Acceptance gaps on the work package: a ruling on which still matter.
- `open` **blocks return to service** — 3079, RP-0014: Airlock gaps on the work package: a ruling on which still matter.
- `open` **blocks return to service** — 3025, RP-0000: Old labels in the package pages and the catalog's work items. Code, tests, help pages and skills are done (`a7c265523`).

### Step 2, record when a save finishes

Done: `RO-0005`, signed off 2026-12-29.

### Step 2b, fingerprint and blame

One small order, after step 2 and before the four commands.

- `open` **blocks return to service** — new 2026-12-29, RP-0005: A catalog file changed outside `gz` is not noticed, nor traced to its commit, package and session.

### Step 3, the four commands

<!-- gz-validate-skip: command-shape -->
`gz wp` for the package of new work, `gz wo` for its orders, `gz rp` for the package of repairs, `gz ro` for its orders, all over one shared runtime.

- `open` **blocks return to service** — 3060, RP-0005: `gz wp` serves all four records.

### Step 4, fix records

Before orders, because an order lists its fixes.

- `open` **blocks return to service** — 3110, RP-0012: No fix record exists.
- `open` **blocks return to service** — 3111, RP-0012: Two proof paths where one is ruled.
- `open` **blocks return to service** — 3114, RP-0012: An issue's close is recorded against the package, not its fixes.
- `open` **blocks return to service** — 3120, RP-0012: The edit counter keeps its old name.

### Step 5, orders and tasks

- `open` **blocks return to service** — 3112, RP-0012: An order does not list what it binds, nor a task its order.
- `open` **blocks return to service** — new 2026-12-29, RP-0012: Packages and orders retype what the catalog says, where they should name its id.
- `open` **blocks return to service** — 3118, RP-0012: The maintenance record is not one entry per task.
- `open` **blocks return to service** — 3115, RP-0012: No way to close an in-service repair order on review.

### Step 6, new work runs

**The OBPI pipeline is replicated in full,** as [set out above](#the-obpi-pipeline-comes-across-whole): load, implement, verify, present, sync. **This step delivers its skill and tools for work orders:** the stage procedures, the `gz` commands, the hooks, and the builder and reviewers. The drydock page does not run it (operator, 2027-01-02: *"we're not running the pipeline from the temporary agents, that requires the skill and tools."*). The first task is to go through its inventory control by control. The operator and a working session move it.

- `open` **blocks return to service** — 3064, RP-0014: A work order cannot run to its Gate 5, and `gz wp freeze` still freezes requirements for a work package.
- `open` **blocks return to service** — 3093, RP-0014: No pipeline runs a work order.
- `open` **blocks return to service** — 3054, RP-0005: A work package names one outcome. It is to name none, and an order's outcomes are worked out from its requirements. *Changed 2027-01-02: the ruling that outcomes sit with orders replaces the history's* cleared when, *which asked for a declared list.*
- `open` **blocks return to service** — 3055, RP-0005: The package's change types cut to the four ruled.
- `open` **blocks return to service** — 3113, RP-0012: Closing a work package still asks for a Gate 5 decision.
- `open` **blocks return to service** — 3052, RP-0005: A work package's close does not move its outcome; the rest landed with `RO-0004`. *Since 2027-01-02 outcomes sit with orders, so a package's close has none to move. The operator may retire this line.*

### Step 7, releases

A release can be planned, closed and recorded without an ADR.

- `open` **blocks return to service** — 3101, RP-0011: Intake has no draft feature package.
- `open` **blocks return to service** — 3133, RP-0004: Version and closeout still keyed to the ADR.
- `open` **blocks return to service** — 3134, RP-0004: The old release event, to be replaced.
- `open` **blocks return to service** — 3135, RP-0004: The old release skill, to be replaced.
- `open` **blocks return to service** — 3136, RP-0004: The old release template, to be retired.
- `open` **blocks return to service** — 3137, RP-0004: The feature package has no store and no value attestation.

### Step 8, the switch-over

Last, because it needs the new route working. It touches about 45 test modules.

- `open` **blocks return to service** — 3066, RP-0014: Loaded instructions still send new work to the OBPI, and nothing refuses it.
- `open` **blocks return to service** — 3144, RP-0006: The old ADR template and `gz-plan`, which go when the command that uses them is switched off.
- `open` **blocks return to service** — 3051, RP-0005: New work goes to work packages, not OBPI briefs.

### Exit work

After the eight steps, though some can be done at any time.

- `open` **blocks return to service** — 3026, RP-0000: `RTS-0001` carries every work package that exists at the handback.
- `open` **blocks return to service** — 2999, RP-0000: The alarms switched off, run again at full strength.
- `open` **blocks return to service** — 3100, RP-0011: Contractor-kit tests with no requirement, label or fake.
- `open` **blocks return to service** — 3103, RP-0011: Five capability tests with no requirement.
- `open` **blocks return to service** — 3104, RP-0011: 25 catalog command tests with no requirement.
- `open` **blocks return to service** — 3166, RP-0007: Two OBPI-0.39.0 briefs lack their security marking.
- `open` **blocks return to service** — 3172, RP-0007: The hexagon test gates, confirmed with the alarms on.
- `open` **blocks return to service** — 3174, RP-0007: 69 test findings from direct fixes.
- `open` **blocks return to service** — 3182, RP-0008: The accepted departure, carried in the handback.
- `open` **blocks return to service** — 3219, Every open package: A flaky test: an entry named only in a commit body.
- `open` **blocks return to service** — 3220, Every open package: A test that breaks on long paths.
- `open` **blocks return to service** — 3222, Every open package: Eight skills past their review age.
- `open` **blocks return to service** — 3223, Every open package: Ten test findings in the catalog's package tests.
- `open` **blocks return to service** — 3224, Every open package: 185 test findings no line had carried.

### Cleared since 2026-12-29

- `cleared` — 3027, RP-0000: Package pages renamed to their package's id, with old paths resolving. Evidence: `f9a95c425`, `data/path_aliases.json`. This contract is `RP-0000`'s page; records that cite an old path are read through it.
- `cleared` — 3050, RP-0005: The delivery rule refuses, read at full strength 2026-12-29. Evidence: `gz validate --catalog` passes at full strength, 2026-12-29.
- `cleared` — 3056, RP-0005: *Task card* in three places. Evidence: corrected 2026-12-29.
- `cleared` — 3069, RP-0014: The checked `reopen` exit. Evidence: `RO-0004`, signed off 2026-12-29.
- `cleared` — 3090, RP-0014: *Run id* used for a package id. Evidence: corrected 2026-12-29.
- `cleared` — 3105, RP-0011: A hand-written record no longer passes as an admission. Evidence: `RO-0004`, signed off 2026-12-29.
- `cleared` — 3145, RP-0006: New decisions take sequential ids. Evidence: `2060e8cee`; `gz validate --identifier-kinds` passes.
- `cleared` — 3146, RP-0006: Approving an ADR edition is on the ledger. Evidence: `10241ccf4`, `gz adr approve`.
- `cleared` — 3148, RP-0006: The charter's definition of Gate 5. Evidence: corrected 2026-12-29.
- `cleared` — 3149, RP-0006: The constitution equates Gate 5 with return to service. Evidence: corrected 2026-12-29.
- `cleared` — 3152, RP-0006: *Work order* used for a GitHub issue. Evidence: corrected 2026-12-29.
- `cleared` — 3091, RP-0014: *Fix cycle* renamed *rework*. Evidence: `bcd3f706b`.
- `cleared` — 3024, RP-0000: Past work units made into records. Evidence: ruled unneeded 2026-12-29; the decoder names them.
- `cleared` — 3042, RP-0002: One identifier module for every record kind. Evidence: `gz validate --identifier-kinds` and `--id-seam` pass at full strength; its tests need no fix records (2026-12-29).
- `cleared` — 3059, RP-0005: A store write books its start and never its finish. Evidence: `RO-0005`, signed off 2026-12-29.

### To review with the operator

Asked for on 2026-12-29. Nothing here blocks until it is ruled.

- The FDAU model: audit that what the operator valued in it is in the catalog, and why.
- Capabilities, their codes, and each new structured record, walked through in plain words.
- How the PRD's functional and non-functional requirements reach the catalog. Today 35 of its 36 needs have no requirement.
- A manifest for each package, so work cannot be filed under the wrong one. Set aside for now.

### Carried into normal service

None of these blocks the exit. Each passes to its holder at the handback.

- `open` **due by a named event** — 3000, RP-0000: The commit witness as a per-task record. Due: #1268 is fixed.
- `open` **due by a named event** — 3005, RP-0000: The three-level handoff picture. Due: the operator's reading of the first handoffs after handback.
- `open` **due by a named event** — 3015, RP-0000: Session, R&D and chore edges with no ledger record. Holder: `SES`, `MNT`; R&D's when specified. Due: the three-level brief is specified.
- `open` **due by a named event** — 3028, RP-0000: `gz mx exit` holding until ratification. Due: the next return to service package opens.
- `open` **due by a named event** — 3029, RP-0000: An outdated safe-mode sentence in `AGENTS.md`. Due: first documents-consolidation chore run after handback.
- `open` **due by a named event** — 3031, RP-0000: Packages that carry no issue. Holder: each package. Due: its own close.
- `open` **due by a named event** — 3035, RP-0001: The effectiveness flight, #1252. Holder: `RP-0007`. Due: normal service's first context cut.
- `open` **due by a named event** — 3036, RP-0001: Session-start text and skill descriptions over budget. Holder: `RP-0007`. Due: normal service's first context cut.
- `open` **due by a named event** — 3048, RP-0005: Brief-lane checks confirmed. Holder: `RP-0014`. Due: before the 1.0 Release Package closes.
- `open` **due by a named event** — 3049, RP-0005: The retired checklist-count step. Holder: `RP-0014`. Due: before the 1.0 Release Package closes.
- `open` **due by a named event** — 3058, RP-0005: A missing forward note on Gate 5. Due: first documents-consolidation chore run after handback.
- `open` **due by a named event** — 3065, RP-0014: `gz obpi` and its live surfaces removed. Due: before the 1.0 Release Package closes.
- `open` **due by a named event** — 3071, RP-0014: Two lock files that stop `gz preflight`. Due: before the 1.0 Release Package closes.
- `open` **due by a named event** — 3073, RP-0014: Unread OBPI run leftovers. Due: before the 1.0 Release Package closes.
- `open` **due by a named event** — 3075, RP-0014: Gaps in the work-package fence. Due: first work package commenced after handback.
- `open` **due by a named event** — 3083, RP-0014: A circular import. Due: before the 1.0 Release Package closes.
- `open` **due by a named event** — 3085, RP-0014: The documentation folders reorganized. Due after the handback. No holder yet (decision 7).
- `open` **due by a named event** — 3087, RP-0014: OBPI lane spelling, #1319. Due: before the 1.0 Release Package closes.
- `open` **due by a named event** — 3088, RP-0014: The OBPI-reference baseline. Due: before the 1.0 Release Package closes.
- `open` **due by a named event** — 3089, RP-0014: The legacy-to-successor map. Due: before the 1.0 Release Package closes.
- `open` **due by a named event** — 3092, RP-0014: `AGENTS.md` on undoing a completion. Due: before the 1.0 Release Package closes.
- `open` **due by a named event** — 3097, RP-0011: A canary for the deciding-ADR check. Written as due at the exit (decision 7).
- `open` **due by a named event** — 3109, RP-0012: Composing the transfer of custody. Due: the next return to service package's handback.
- `open` **due by a named event** — 3116, RP-0012: The positions record. Due: the next return to service package opens.
- `open` **due by a named event** — 3117, RP-0012: Three refusals that say *handback*. Due: the next return to service package opens.
- `open` **due by a named event** — 3119, RP-0012: The MX log's description. Due: the next return to service package opens.
- `open` **due by a named event** — 3121, RP-0012: The glossary held to the one home. Due: `data/glossary.json` lands.
- `open` **due by a named event** — 3125, RP-0013: Controls with no named contract, counted. Due: the next return to service package opens.
- `open` **due by a named event** — 3126, RP-0013: The checkpoint's undeclared demotion. Due: the next return to service package opens.
- `open` **due by a named event** — 3127, RP-0013: The standby level, #1304. Due: the next return to service package opens.
- `open` **due by a named event** — 3128, RP-0013: Entries for controls altered in the drydock. Due: the next return to service package opens.
- `open` **due by a named event** — 3129, RP-0013: The remaining controls, to zero. Due: each retrofit order's close.
- `open` **due by a named event** — 3138, RP-0004: The amendment's release route. Due: first shipped amendment.
- `open` **due by a named event** — 3142, RP-0006: Snapshots of replaced text. Due: first documents-consolidation chore run after handback.
- `open` **due by a named event** — 3143, RP-0006: The engineering-order rung. Due: first documents-consolidation chore run after handback.
- `open` **due by a named event** — 3147, RP-0006: Witnesses for the canon work. Due: first documents-consolidation chore run after handback.
- `open` **due by a named event** — 3150, RP-0006: The constitution's maintenance visit. Due: first documents-consolidation chore run after handback.
- `open` **due by a named event** — 3151, RP-0006: The October 5 ladder made a dated record. Due: first documents-consolidation chore run after handback.
- `open` **due by a named event** — 3153, RP-0006: Corrections to `doctrine-merge.md`. Due: first documents-consolidation chore run after handback.
- `open` **due by a named event** — 3154, RP-0006: Gate 5 tied to the heavy lane in three documents. Due: first documents-consolidation chore run after handback.
- `open` **due by a named event** — 3158, RP-0007: Generated nested `AGENTS.md` files. Due: normal service's first context cut.
- `open` **due by a named event** — 3159, RP-0007: The skill-body exceptions list. Due: normal service's first context cut.
- `open` **due by a named event** — 3160, RP-0007: Merged skills. Due: normal service's first context cut.
- `open` **due by a named event** — 3161, RP-0007: Archived memory files. Due: normal service's first context cut.
- `open` **due by a named event** — 3162, RP-0007: Memory rules moved to canon. Due: normal service's first context cut.
- `open` **due by a named event** — 3163, RP-0007: 18 corrected rules. Due: normal service's first context cut.
- `open` **due by a named event** — 3164, RP-0007: Four witness exceptions. Due: normal service's first context cut.
- `open` **due by a named event** — 3165, RP-0007: Five checks that run on no gate. Due: first `quality-check` chore run after handback.
- `open` **due by a named event** — 3167, RP-0007: The empty security walkthrough. Due: the next security-sensitive Gate 5.
- `open` **due by a named event** — 3168, RP-0007: The placement review's remaining findings. Due: first `quality-check` chore run after handback.
- `open` **deferred** — 3169, RP-0007: Six deferred placement findings. Holder and event as its record says.
- `open` **due by a named event** — 3170, RP-0007: Compression that forgets a fact's readers. Due: normal service's first context cut.
- `open` **due by a named event** — 3171, RP-0007: Re-tiering root `AGENTS.md`. Due: normal service's first context cut.
- `open` **due by a named event** — 3173, RP-0007: The variant gate. Due: first hexagon REQ admitted.
- `open` **due by a named event** — 3175, RP-0007: The budget check that cannot fail. Due: normal service's first context cut.
- `open` **due by a named event** — 3176, RP-0007: Control-plane regrowth. Due: normal service's first context cut.
- `open` **retired** — 3180, RP-0008: Unfinished ADR-0.35.0 briefs withdrawn. No event named yet (decision 7).
- `open` **replaced** — 3181, RP-0008: Their obligations carried to the catalog. No event named yet (decision 7).
- `open` **due by a named event** — 3198, RP-0010: Safe-mode guard classification. Due: its outcome is admitted.
- `open` **due by a named event** — 3202, RP-0015: `gz init` breaks an existing build. Due: first `gz init` on an existing project after exit.
- `open` **due by a named event** — 3203, RP-0015: Project-structure rules. Due: the best-form sea trial.
- `open` **due by a named event** — 3204, RP-0015: Gaps in the hexagon checker. Due: first use case migrated into `core/domain`.
- `open` **due by a named event** — 3205, RP-0015: The locked `gz` and clean-install proof. Due: the best-form sea trial.
- `open` **due by a named event** — 3206, RP-0015: The domain boundary check, #1267. Due: first use case migrated into `core/domain`.
- `open` **due by a named event** — 3217, Every open package: Kills with no named test. Holder: `RP-0012`. Due: first guard canary sweep after handback.
- `open` **due by a named event** — 3218, Every open package: A stale dock-trial entry. Holder: `RP-0012`. Due: first guard canary sweep after handback.
- `open` **due by a named event** — 3221, Every open package: A kill that depends on its folder. Holder: `RP-0012`. Due: first guard canary sweep after handback.

## Passage log

Closed on 2026-11-24. The maintenance record succeeds it, and the rows are in [the history](harbor-pilotage-history-2026-12-29.md#passage-log).

| Date | Act |
|---|---|
| 2026-12-06 | The last row written: findings, grades and the order of work ruled |
