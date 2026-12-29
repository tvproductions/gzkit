<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# The harbor pilotage contract, rewritten (draft for review, 2026-12-23)

**Draft. Not in force.** The binding text is still [the contract](harbor-pilotage-candidate-2026-10-15.md). This draft states the current agreement from start to finish, then shows what it did with the old text. It was read against all of that contract's current sections, its rulings from October 17 to December 22 and its register. Its superseded sections and passage log were not re-read, because the draft leaves them as history.

- **The proposed contract** runs from § Purpose to § Passage log.
- **For your review** follows it: nine decisions, the first ruled on 2026-12-23 and eight open, the readings made, where every open line goes, and where every old section goes.

*[Decision: …]* marks wording that depends on one still open; the text shows the recommended answer.

---

## Purpose

GZKit is in drydock so its structure can be repaired quickly, with most safeguards lowered, and then returned to normal operation under the new structure. It has been out of service since 2026-10-20.

The structure being replaced is the ADR-to-OBPI process. One record carried a decision, its requirements, its work and its release, and that failed. The drydock is done when the replacement works end to end:

- **Requirements** live in a catalog, each with its own identity and proof.
- **Decisions** live in ADRs, used for their true purpose: one architecture decision each. A requirement significant enough to force a decision is marked so in the catalog and names its ADR.
- **Work** runs in packages, orders and tasks. No new work uses the OBPI.
- **Repair** runs beside it in the same shape, each fix answering one GitHub issue.
- **Releases** are planned and recorded on their own, no longer carried by an ADR.

The drydock lands this structure and does not fill it. There is one accepted exception: the Operator Addendum, one outcome delivered here (operator, 2026-12-20: *"Choose A. Amend the contract for this one outcome"*). The rest of the backlog waits for normal operation, which this contract calls civil rule.

This contract is the specification of the return to service package `RTS-0001-harbor-pilotage`.

## Authority

**The operator (`g0`) decides.** The operator:

- rules every structural question, put with the facts and at most three options;
- initiates every package and admits every outcome to the catalog;
- attests Gate 5 at each order, and closes each package by a separate act;
- rules lease renewal and exit, which the agent performs on the operator's word through the `gz-mx` skill.

**The agent** settles what the rulings, the canon or the code already answer, and says which it relied on. It brings the operator only what they leave open, gathered per task where possible. It drafts, builds, measures and reports, and never writes the operator's words.

**How work is done.**

- One commit per task, with its `Task:` trailer. A task runs the tests it writes. Heavier checks wait for the operator's call, and each report says what ran.
- Each order takes two reviews. Before its freeze, a nine-criteria review checks the requirements it will bind. At its end, one independent reviewer who did none of its work covers specification, quality and adversarial evidence in one consolidated review. The required inspections, the final one included, stay as separate evidence, and the operator's Gate 5 then closes the order.
- An order restores every safeguard it disconnected, to the old state or the new one, before it closes.

**The scope is sealed.** The packages are `RP-0000` to `RP-0015`; no other repair package is added. A new finding blocks return to service only if it makes an exit condition, or a planned package's own witness, read false. Everything else becomes a GitHub issue for civil rule. Until exit, no R&D run opens and no scope is widened, except to repair a blocking finding or by a ruling that names the exception.

**This contract changes only by its own amendment,** on the operator's word, never through a repair order. Each committed change is booked to the ledger. A ruling is recorded when given, as an insight record and a handoff entry, and this text is corrected in the same act, so it always reads as the current agreement.

## What is suspended, and what is not

**Suspended while the drydock is open:**

- Every guard outside the floor is advisory.
- The long checks do not run: the slow commit and push hooks, `gz check` at push, and the guard canary sweep.
- The agent may cut and run repair orders without a separate initiation for each. Initiating a package stays the operator's.
- The OBPI ceremony. None is initiated or completed.
- *Fix it immediately* becomes *put it on the list of discrepancies*. Lint is the exception: each task leaves its own files clean.

**Never suspended:**

- The floor, five guards pinned by name: Gate 5 attestation, secrets, operator personal information, the ledger written only through `gz`, and grader-gaming.
- The Prime Directive.
- Lint and the fast static checks, the pytest ban, and commit authorship.
- No control is removed. One switched off here is restored by the exit.

A control built in the drydock owes no guard canary by the exit; canaries are ordinary repair afterward.

## The general arrangement

The one home of these terms is the [requirements model, § 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home-w14); this section says how the parts work together.

**A requirement enters** the catalog on the operator's word, inside an outcome: one reviewable deliverable that names its source and the code it owns. An outcome comes from a draft feature package, an R&D sign-off, a deferred finding with no owning outcome yet, the operator's word, or an accepted ADR. Admitting it starts no work.

**An outcome is approved** when the operator approves its written specification and at least one requirement covers it.

**Work is cut** as a work package, which records the outcomes it is authorized to deliver. Its work orders bind the requirements, freeze them, and run them as tasks of one commit each. The operator attests Gate 5 at each order: proceed, redirect, pause or terminate. The operator then closes the package separately, after accounting for every order and anything unfinished. Ending an order leaves its outcome in place.

**An outcome is validated** when every approved requirement has passing proof at the commit under review and every order that delivered them closed as proceed. Nobody declares it; it is read.

**A repair** runs the same way through a repair package and repair orders. Each fix answers one GitHub issue, and the issue closes when every fix answering it holds. In normal service a repair order closes on an independent reviewer's confirmation instead of Gate 5.

**A release** is planned in a Release Package, which carries the version and holds outcomes and repairs. Work is chosen from the lowest-version open one, in the operator's order. It closes at release attestation with one ledger record of what shipped.

**A feature package** tells why a group of outcomes belongs together. A person attests its value when they ship.

**An ADR** records one architecture decision and becomes current only when the operator approves a named edition. Finishing work never makes one current.

**Links never drive lifecycles.** A change to one record calls for checking the records linked to it; each is amended only when its own meaning changes. Old identifiers stay readable as legacy.

The Mermaid drawing in the contract today moves here unchanged.

## Remaining work

The register holds 119 open lines. 46 block return to service and are listed here, each under the path that clears it. The other 73 carry into civil rule. *Line* is the line's number in the contract as it stands today.

The work runs in five paths, in this order. A path may need orders in more than one package, since an order belongs to one package; each such order closes on its own.

### Path 1, intake

Accepted 2026-12-21. Its leftovers sit in the later paths.

### Path 2, identity and decisions

The identifier module first, then the ADR in its true form.

| Line | Package | What is left |
|---|---|---|
| 3023 | RP-0002 | One identifier module for every record kind |
| 3122 | RP-0006 | New ADRs still written in the old form |
| 3123 | RP-0006 | The point where new decisions take sequential ids |
| 3124 | RP-0006 | The operator's approval of an ADR edition is not on the ledger |
| 3130 | RP-0006 | *Work order* used for a GitHub issue |

### Path 3, the work path

A real piece of new work can run from the catalog to a closed package.

| Line | Package | What is left |
|---|---|---|
| 3031 | RP-0005 | The rule that new delivery events name a requirement, an outcome or a package, at full strength |
| 3032 | RP-0005 | New work goes to work packages, not OBPI briefs |
| 3033 | RP-0005 | No command edits, reopens or withdraws a catalog record; no freeze lock (`RO-0004`) |
| 3035 | RP-0005 | A work package names one outcome, not a declared list |
| 3036 | RP-0005 | The package's change types cut to the four ruled |
| 3043 | RP-0014 | A work order cannot run to its Gate 5, and `gz wp freeze` still freezes requirements for a work package |
| 3045 | RP-0014 | Loaded instructions still send new work to the OBPI, and nothing refuses it |
| 3048 | RP-0014 | The `reopen` exit is unchecked, and a hand-raised counter resets the rework count (`RO-0004`) |
| 3056 | RP-0014 | Acceptance gaps on the work package |
| 3058 | RP-0014 | Airlock gaps on the work package |
| 3083 | RP-0011 | A hand-written record passes as a finished admission (`RO-0004`) |
| 3090 | RP-0012 | An order does not list what it binds, nor a task its order |
| 3096 | RP-0012 | The maintenance record is not one entry per task |
| 3126 | RP-0006 | The charter's definition of Gate 5 |

### Path 4, the repair path

A real repair can run from an issue to a closed package.

| Line | Package | What is left |
|---|---|---|
| 3088 | RP-0012 | No fix record exists |
| 3089 | RP-0012 | Two proof paths where one is ruled |
| 3091 | RP-0012 | Closing a package still asks for a Gate 5 decision |
| 3092 | RP-0012 | An issue's close is recorded against the package, not its fixes |
| 3093 | RP-0012 | No way to close an in-service repair order on review |
| 3098 | RP-0012 | The edit counter keeps its old name |

### Path 5, the release path

A release can be planned, closed and recorded without an ADR.

| Line | Package | What is left |
|---|---|---|
| 3079 | RP-0011 | Intake has no draft feature package |
| 3111 | RP-0004 | Version and closeout still keyed to the ADR |
| 3112 | RP-0004 | The old release event, to be replaced |
| 3113 | RP-0004 | The old release skill, to be replaced |
| 3114 | RP-0004 | The old release template, to be retired |
| 3115 | RP-0004 | The feature package has no store and no value attestation |

### Exit work

Done after the paths. Some can be repaired at any time.

| Line | Package | What is left |
|---|---|---|
| 2980 | RP-0000 | The alarms switched off, run again at full strength |
| 3007 | RP-0000 | `RTS-0001` does not yet carry its work packages |
| 3078 | RP-0011 | Contractor-kit tests with no requirement, label or fake |
| 3081 | RP-0011 | Five capability tests with no requirement |
| 3082 | RP-0011 | 25 catalog command tests with no requirement |
| 3127 | RP-0006 | The constitution equates Gate 5 with return to service |
| 3144 | RP-0007 | Two OBPI-0.39.0 briefs lack their security marking |
| 3150 | RP-0007 | The hexagon test gates, confirmed with the alarms on |
| 3152 | RP-0007 | 69 test findings from direct fixes |
| 3160 | RP-0008 | The accepted departure, carried in the handback |
| 3197 | Every open package | A flaky test: an entry named only in a commit body |
| 3198 | Every open package | A test that breaks on long paths |
| 3200 | Every open package | Eight skills past their review age |
| 3201 | Every open package | Ten test findings in the catalog's package tests |
| 3202 | Every open package | 185 test findings no line had carried |

**The instructions at the exit** (operator, 2026-12-29, verbatim: *"I am already SOLD, we'll reconstruct/readd these as needed."*)**.** The old instruction files do not all return. The drydock page is replaced by one for normal service, and an old file, or a part of one, comes back only when it is needed. `DSC-0021-normal-service-instructions` holds it, in `RP-0005`, and blocks return to service.

**Testing after the exit** (operator, 2026-12-29, verbatim: *"That 4-row table, that's it. That's the answer. Lock it, book it, make it etched in stone."*)**.** The page for normal service carries this table unchanged, and what returns at the exit is fitted to it:

| When | What runs | How long |
|---|---|---|
| While working | The one test for what you are changing. That is all TDD asks for | Seconds |
| On a push | Lint, plus tests for the code that changed | A minute or two |
| On a schedule | The full suite; failures become a to-do list | Nobody waits |
| Before a release | The full suite, and it must pass | Once |

Lint means the Astral tools: Ruff (check and format) and ty. A check is owed again only when something it depends on changes. The GitHub run may stay, as long as nobody waits for it. This replaces the earlier ruling that the full suite stays at the gate.

### Work already authorized or decided

- `RO-0004-catalog-verbs-after-entry` is open in `RP-0005`: editing, reopening and withdrawing catalog records, and the lock an order's freeze sets. It clears three lines of the work path. Its freeze, reviews and implementation each wait for the operator.
- `RO-0003-landed-close-under-lock` is open and holds nothing. It waits for the fix record and is then the repair run in the sea trial.
- The Operator Addendum's new design is approved. `OUT-0001` is replaced by it once the withdraw verb lands, on the operator's word.

## Exit — return to service

The vessel returns to service in this order.

1. **The five paths are complete** and every line graded *blocks return to service* is cleared with its evidence.
2. **The exit conditions below read true,** each from its witness.
3. **The sea trial passes.** *[Decision: the sea trial]* One real piece of new work and one real repair each run from start to finish through the new structure, the first from the catalog to a release and the second from an issue to a release. The operator and the agent run it in a working session, and the operator decides whether the system holds. If not, each deficiency becomes a blocking line and the work goes back.
4. **The handback is put to the operator,** as described below.
5. **The operator ratifies it** in return-to-service words, and `gz mx exit` runs on them. *[Decision: the exit command]* It re-runs `gz check --full` with every guard at full strength while the drydock is still marked open. A red result keeps it open; a green one closes `RTS-0001`.

There is no earlier exit.

### Exit conditions

| Condition | Witness |
|---|---|
| One identifier module serves every record kind, and every reader takes a parent from its stored field. The marked spelling fallback remains only where no stored field exists | `gz validate --id-seam` |
| The catalog, family and release records and their checks are in place. The catalog holds only what this drydock admitted *[Decision: the catalog at handback]* | `gz validate --catalog` |
| `gz closeout` runs from a Release Package | a dry-run closeout, then the sea trial |
| New decisions use the new ADR form, and approving an edition is on the ledger | the `RP-0006` lines |
| The charter defines Gate 5 once, at the order; the constitution names return to service as the operator's own act; *work order* means only the order level | the `RP-0006` lines |
| Loaded instructions send new work to work packages, and every command that creates new OBPI work or a new version-shaped ADR refuses. History stays readable | each command's refusal |
| ADR-0.35.0 is locked down and the plan for its unfinished work is booked | the `RP-0008` plan |
| The toolchain follows Astral's project discipline | `gz validate --astral-discipline`; read true 2026-12-17 |
| Every alarm is back on and the full check is green, with known debt held in its recorded baselines | `gz check --full` inside `gz mx exit` |
| The replacement is described in one clear place | § The general arrangement and the requirements model |

### What may carry into civil rule

A line carries only when it is graded *due by a named event*, with a named holder and an event the operator accepted. A package whose remaining lines are all of that kind stays open as their holder and closes when the last one clears. Nothing carries silently: the handback lists every such line.

Civil rule also takes up, by earlier rulings: the context budgets; removal of `gz obpi`; most of the superseded-documents sweep; the pool's conversion (#1435); the mode contract across all controls; the ADR inventory; the 0.35.0 release's contents; and updating the campaign plan.

### The handback

One document, ratified by the operator, holding:

- every blocking line, cleared, with its evidence;
- every other open line, with its holder and event;
- each order's Gate 5 decision, and each package closed or carried;
- the maintenance record, and the tag-out log, empty;
- the departures accepted, the Operator Addendum among them;
- known debt no gate reads, such as guard canaries never reviewed;
- the suspended rules, restored.

Afterward, a finding is handled under its issue when every alarm can stay on. When an alarm must come down, it needs a hangar visit with its own return to service package.

## List of discrepancies

*The register moves here word for word: every heading, line, grade and state. The tools count it by its line grammar, so none of that changes in this rewrite.*

## Passage log

*Closed on 2026-11-24. The maintenance record succeeds it. The heading stays because the tools read it, with the log's newest row and a link to the history.*

---

## For your review: decisions

Each is a place where rulings conflict or leave something open. The first is ruled; the other eight are open, and none has been settled in the draft without a mark.

**1. Independent review. Ruled A on 2026-12-23,** for the remaining drydock paths (operator, verbatim: *"Choose A. Keep the nine-criteria requirements review before freeze. At the end, have one independent reviewer cover specification, quality, and adversarial evidence in one consolidated review."* and *"Keep the required inspection evidence and my Gate 5 decision."*). The runtime takes the consolidated review on this drydock's orders since 2026-12-23, on your approval. The question as put: on 2026-12-20 you ruled that each order is closed by *one* independent review and that the per-task reviewer is retired. The runtime asks for more: a nine-criteria review before the freeze, three reviews of the proof (specification, quality and adversarial), and a final inspection. `RO-0004` meets this first.
- **A (ruled):** the nine-criteria review stays, because it reads the requirements and not the work; then one independent reviewer covers the rest in a single pass at the end. The runtime may need a change to accept that, which would come back to you.
- **B:** the runtime's reviews stand as built, and the ruling is amended.

**2. Blocking lines that wait on deferred work.** Lines 3007 and 3023 block return to service, but part of each clears only when every past unit is minted as a record. That minting (line 3005) is due after the handback, so neither can clear in time.
- **A (recommended):** line 3007 clears when `RTS-0001` carries every work package that exists at the handback. Line 3023 clears on the identifier module itself, and its tests' links to fixes move to line 3005.
- **B:** the minting blocks again.

**3. The exit command.** The contract says `gz mx exit` holds the drydock open until you ratify the handback. The command closes it at once, and building the hold (line 3009) is due after this drydock.
- **A (recommended):** you ratify the handback first, then the command runs on those words. This needs only #1271's repair.
- **B:** build the hold now, and line 3009 blocks again.

**4. The sea trial.** On 2026-12-15 it had to run one new piece of work and one repair through every level. On 2026-12-20 its form became yours, with a working session allowed. It is unclear whether the end-to-end run is still required.
- **A (recommended):** both hold: the end-to-end run, judged by you in a working session. The new work is the Operator Addendum, so delivering it is part of the trial. The repair is `RO-0003`.
- **B:** the working session alone is enough, and the Addendum may finish later.

**5. The tests that name no requirement.** On 2026-12-20 you ruled that 801 findings go into the held baseline, including five capability tests (line 3081). Line 3081 still asks for admitted requirements instead. The next day you kept 25 more (line 3082) out of the baseline, and on December 22 left them for their own ruling.
- **A (recommended):** hold all of them in the baseline, so the count shrinks as requirements are admitted.
- **B:** admit requirements for the catalog commands and tag those 30 tests before exit.

**6. The catalog at handback.** The exit allows *only the one outcome*. Replacing `OUT-0001` leaves two records: one withdrawn, one live.
- **A (recommended):** the withdrawn record may stay, since withdrawal keeps history whole.
- **B:** another reading you prefer.

**7. Lines without a full grade.** The contract allows two grades. Line 3147 reads *deferred*, 3158 *retired* and 3159 *replaced*. Line 3064 has no holder. Line 3075 says its canary is due by the exit, which the ruling of 2026-12-20 reversed.
- **A (recommended):** grade the first three *due by a named event*: 3147 on the conditions its record names, 3158 and 3159 as the first work under civil rule, held by `RP-0008`. Give 3064 to `RP-0014`. Make 3075 due by the first guard canary sweep after handback.
- **B:** leave them as written.

**8. Exit work with no line.** Rulings require these before exit, but no line on the register holds them, so a shorter contract could lose them: #1271's repair; the canary failures named on 2026-12-20 (#1446, #1448, the `requirements-catalog-orders` mutant and the inconclusive `identifier-kinds` one); the unit-test failures that ruling refers to; landing or withdrawing [the work-structure draft](work-structure-draft.md); and `RP-0008`'s plan for ADR-0.35.0, which I have not confirmed is booked.
- **A (recommended):** add one blocking line for each of the five.
- **B:** keep them only in the exit text.

**9. Where the history lives.** About 222 lines in other tracked files cite the contract's dated rulings.
- **A (recommended):** the present file is copied whole to a dated record beside the contract, and the contract keeps its path. Links to ruling headings are repointed; dated records keep their words.
- **B:** the history stays below the register in the same file. No link changes, and the file stays long.

Two topics from the December 22 discussion are also still open, with no draft text in the contract to work from: the rulings store and CI.

## For your review: readings made

These follow a later or more specific ruling. Say so if one is wrong.

- **New version-shaped ADRs are refused at the exit,** not already. The 2026-11-08 ruling said from the crossover; December 22 put it among the exit refusals, and the contract left that open to you.
- **The dock trial is gone.** One sentence of the old exit still required it; the ruling of 2026-12-20 struck it.
- **Ten uses of the spelling fallback may remain,** by the rulings of 2026-12-08 and 2026-12-10.
- **Superseded documents:** the old exit item named only the charter and the constitution. The draft adds the four other `RP-0006` lines you made blocking on December 22.
- **Paths and orders:** the ruling of 2026-12-20 calls each path one repair order, but an order belongs to one package and three paths span several. The draft lets a path hold several orders, as `RO-0004` already does.

**Lines whose state may be out of date.** Nothing is cleared here; each needs its evidence read.
- 3122, 3123 and 3124: the new ADR commands and approval event landed on 2026-12-22 (`2060e8cee`, `10241ccf4`).
- 3043 says work orders are refused. Since `049192bea` one can be opened and frozen; dispatch is still refused, so it still blocks.
- 3151 is due by *the first hexagon REQ admitted*. Seven catalog requirements were admitted on 2026-12-22, so its event may have happened.

## For your review: where every open line goes

A script compared this with the register: all 119 open lines appear once, and none changes section, grade or state. The 46 blocking lines are in § Remaining work. The other 73 are below.

| Line | Section | Grade today | Holder | Due by | What it is |
|---|---|---|---|---|---|
| 2981 | RP-0000 | due by event | `RP-0000` | #1268 is fixed | The commit witness as a per-task record |
| 2986 | RP-0000 | due by event | `RP-0000` | The operator's reading of the first handoffs after handback | The three-level handoff picture |
| 2996 | RP-0000 | due by event | `SES`, `MNT`; R&D's when specified | The three-level brief is specified | Session, R&D and chore edges with no ledger record |
| 3005 | RP-0000 | due by event | `RP-0000` | First repair package opened after handback | Past work units minted as records |
| 3006 | RP-0000 | due by event | `RP-0000` | The typed decision events land | Page-coined numbers in live text |
| 3008 | RP-0000 | due by event | `RP-0000` | First documents-consolidation chore run after handback | Package pages renamed, with old paths resolving |
| 3009 | RP-0000 | due by event | `RP-0000` | The next return to service package opens | `gz mx exit` holding until ratification |
| 3010 | RP-0000 | due by event | `RP-0000` | First documents-consolidation chore run after handback | An outdated safe-mode sentence in `AGENTS.md` |
| 3012 | RP-0000 | due by event | Each package | Its own close | Packages that carry no issue |
| 3016 | RP-0001 | due by event | `RP-0007` | Civil rule's first context cut | The effectiveness flight, #1252 |
| 3017 | RP-0001 | due by event | `RP-0007` | Civil rule's first context cut | Session-start text and skill descriptions over budget |
| 3029 | RP-0005 | due by event | `RP-0014` | Before the 1.0 Release Package closes | Brief-lane checks confirmed |
| 3030 | RP-0005 | due by event | `RP-0014` | Before the 1.0 Release Package closes | The retired checklist-count step |
| 3037 | RP-0005 | due by event | `RP-0005` | First documents-consolidation chore run after handback | *Task card* in three places |
| 3039 | RP-0005 | due by event | `RP-0005` | First documents-consolidation chore run after handback | A missing forward note on Gate 5 |
| 3044 | RP-0014 | due by event | `RP-0014` | Before the 1.0 Release Package closes | `gz obpi` and its live surfaces removed |
| 3050 | RP-0014 | due by event | `RP-0014` | Before the 1.0 Release Package closes | Two lock files that stop `gz preflight` |
| 3052 | RP-0014 | due by event | `RP-0014` | Before the 1.0 Release Package closes | Unread OBPI run leftovers |
| 3054 | RP-0014 | due by event | `RP-0014` | First work package commenced after handback | Gaps in the work-package fence |
| 3062 | RP-0014 | due by event | `RP-0014` | Before the 1.0 Release Package closes | A circular import |
| 3064 | RP-0014 | due by event | None named | After the handback | The documentation folders reorganized |
| 3066 | RP-0014 | due by event | `RP-0014` | Before the 1.0 Release Package closes | OBPI lane spelling, #1319 |
| 3067 | RP-0014 | due by event | `RP-0014` | Before the 1.0 Release Package closes | The OBPI-reference baseline |
| 3068 | RP-0014 | due by event | `RP-0014` | Before the 1.0 Release Package closes | The legacy-to-successor map |
| 3069 | RP-0014 | due by event | `RP-0014` | Before the 1.0 Release Package closes | *Run id* used for a package id |
| 3070 | RP-0014 | due by event | `RP-0014` | Before the 1.0 Release Package closes | *Fix cycle* renamed *rework* |
| 3071 | RP-0014 | due by event | `RP-0014` | Before the 1.0 Release Package closes | `AGENTS.md` on undoing a completion |
| 3075 | RP-0011 | due by event | `RP-0011` | Written as the exit; see the decision on lines without a full grade | A canary for the deciding-ADR check |
| 3087 | RP-0012 | due by event | `RP-0012` | The next return to service package's handback | Composing the transfer of custody |
| 3094 | RP-0012 | due by event | `RP-0012` | The next return to service package opens | The positions record |
| 3095 | RP-0012 | due by event | `RP-0012` | The next return to service package opens | Three refusals that say *handback* |
| 3097 | RP-0012 | due by event | `RP-0012` | The next return to service package opens | The MX log's description |
| 3099 | RP-0012 | due by event | `RP-0012` | `data/glossary.json` lands | The glossary held to the one home |
| 3103 | RP-0013 | due by event | `RP-0013` | The next return to service package opens | Controls with no named contract, counted |
| 3104 | RP-0013 | due by event | `RP-0013` | The next return to service package opens | The checkpoint's undeclared demotion |
| 3105 | RP-0013 | due by event | `RP-0013` | The next return to service package opens | The standby level, #1304 |
| 3106 | RP-0013 | due by event | `RP-0013` | The next return to service package opens | Entries for controls altered in the drydock |
| 3107 | RP-0013 | due by event | `RP-0013` | Each retrofit order's close | The remaining controls, to zero |
| 3116 | RP-0004 | due by event | `RP-0004` | First shipped amendment | The amendment's release route |
| 3120 | RP-0006 | due by event | `RP-0006` | First documents-consolidation chore run after handback | Snapshots of replaced text |
| 3121 | RP-0006 | due by event | `RP-0006` | First documents-consolidation chore run after handback | The engineering-order rung |
| 3125 | RP-0006 | due by event | `RP-0006` | First documents-consolidation chore run after handback | Witnesses for the canon work |
| 3128 | RP-0006 | due by event | `RP-0006` | First documents-consolidation chore run after handback | The constitution's maintenance visit |
| 3129 | RP-0006 | due by event | `RP-0006` | First documents-consolidation chore run after handback | The October 5 ladder made a dated record |
| 3131 | RP-0006 | due by event | `RP-0006` | First documents-consolidation chore run after handback | Corrections to `doctrine-merge.md` |
| 3132 | RP-0006 | due by event | `RP-0006` | First documents-consolidation chore run after handback | Gate 5 tied to the heavy lane in three documents |
| 3136 | RP-0007 | due by event | `RP-0007` | Civil rule's first context cut | Generated nested `AGENTS.md` files |
| 3137 | RP-0007 | due by event | `RP-0007` | Civil rule's first context cut | The skill-body exceptions list |
| 3138 | RP-0007 | due by event | `RP-0007` | Civil rule's first context cut | Merged skills |
| 3139 | RP-0007 | due by event | `RP-0007` | Civil rule's first context cut | Archived memory files |
| 3140 | RP-0007 | due by event | `RP-0007` | Civil rule's first context cut | Memory rules moved to canon |
| 3141 | RP-0007 | due by event | `RP-0007` | Civil rule's first context cut | 18 corrected rules |
| 3142 | RP-0007 | due by event | `RP-0007` | Civil rule's first context cut | Four witness exceptions |
| 3143 | RP-0007 | due by event | `RP-0007` | First `quality-check` chore run after handback | Five checks that run on no gate |
| 3145 | RP-0007 | due by event | `RP-0007` | The next security-sensitive Gate 5 | The empty security walkthrough |
| 3146 | RP-0007 | due by event | `RP-0007` | First `quality-check` chore run after handback | The placement review's remaining findings |
| 3147 | RP-0007 | deferred | Named in its record | Named in its record | Six deferred placement findings |
| 3148 | RP-0007 | due by event | `RP-0007` | Civil rule's first context cut | Compression that forgets a fact's readers |
| 3149 | RP-0007 | due by event | `RP-0007` | Civil rule's first context cut | Re-tiering root `AGENTS.md` |
| 3151 | RP-0007 | due by event | `RP-0007` | First hexagon REQ admitted | The variant gate |
| 3153 | RP-0007 | due by event | `RP-0007` | Civil rule's first context cut | The budget check that cannot fail |
| 3154 | RP-0007 | due by event | `RP-0007` | Civil rule's first context cut | Control-plane regrowth |
| 3158 | RP-0008 | retired | `RP-0008` | None named; handed over at the handback | Unfinished ADR-0.35.0 briefs withdrawn |
| 3159 | RP-0008 | replaced | `RP-0008` | None named; handed over at the handback | Their obligations carried to the catalog |
| 3176 | RP-0010 | due by event | `RP-0010` | Its outcome is admitted | Safe-mode guard classification |
| 3180 | RP-0015 | due by event | `RP-0015` | First `gz init` on an existing project after exit | `gz init` breaks an existing build |
| 3181 | RP-0015 | due by event | `RP-0015` | The best-form sea trial | Project-structure rules |
| 3182 | RP-0015 | due by event | `RP-0015` | First use case migrated into `core/domain` | Gaps in the hexagon checker |
| 3183 | RP-0015 | due by event | `RP-0015` | The best-form sea trial | The locked `gz` and clean-install proof |
| 3184 | RP-0015 | due by event | `RP-0015` | First use case migrated into `core/domain` | The domain boundary check, #1267 |
| 3195 | Every open package | due by event | `RP-0012` | First guard canary sweep after handback | Kills with no named test |
| 3196 | Every open package | due by event | `RP-0012` | First guard canary sweep after handback | A stale dock-trial entry |
| 3199 | Every open package | due by event | `RP-0012` | First guard canary sweep after handback | A kill that depends on its folder |

The cleared lines stay in the register, because `RP-0009`'s record cites its own.

## For your review: where every old section goes

| Old section | In this draft |
|---|---|
| Status banners | The history |
| Authority | § Authority; the full quotations go to the history |
| Purpose | § Purpose, with the December 22 purpose rulings |
| The general arrangement | § The general arrangement and its drawing. The records table, the process edges and the as-built lists go to the history once checked row by row against the requirements model; any row found nowhere else stays |
| What is suspended, and what is not | The same heading |
| Division of labor | § Authority |
| Mandate | § Purpose, § Remaining work and § Exit |
| Records | § Authority and the handback |
| Repair packages | § Remaining work, by path. The package table goes to the history; each package's record and page keep its scope |
| Exit | § Exit |
| Rulings, October 17 to December 22 | The history, unchanged |
| Superseded sections | The history, unchanged |
| List of discrepancies | The same heading, word for word |
| Passage log | The same heading, its newest row and a link; the rows go to the history |

**The thirteen exit items:** 1 moved to civil rule. 2, 3, 4, 5, 6, 7 and 11 are exit conditions. 8 is step 1 with the full-check condition. 9 is the handback. 10 is the sea trial. 12 moved to civil rule, except the refusal of new OBPI work. 13 moved to civil rule. References to old item numbers are repointed when the rewrite lands.

**What the tools read.** The contract's path, and four headings: *What is suspended*, *Exit*, *List of discrepancies* and *Passage log*. All four stay. Landing the rewrite books one contract amendment. The `gz-mx` skill and the contract template also name *Mandate*, *Records* and *Repair orders* as required at entry, so they change in the same commit.
