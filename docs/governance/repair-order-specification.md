<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# The Repair Order

**Status: DRAFT for the operator's review, 2027-01-01. It changes nothing until approved.** It gathers rulings already made, with the operator's of 2027-01-01 (§§ 2, 3 and 10); anything the draft only proposes says so. Where the rulings conflict or stop short, § 9 says so and leaves the answer to the operator. Until approval, [the requirements model § 13](ieee/requirements-model.md#13-the-taxonomy-the-one-home) stays the home of these terms.

**Sources.** *K30* is ruling 30 of [RP-0012](RP-0012-contractor-kit.md#rulings). *RM* is the requirements model. *R&D* is the signed-off [contractor-kit record](../rnd/contractor-kit.md), which RP-0012 says governs wherever the two disagree. *Page* is the drydock page, `AGENTS.override.md`. **Built** is what `gz` does today, read from the code on 2027-01-01.

## 1. What it is

A Repair Order, `RO-nnnn-<slug>`, is one piece of repair: the requirements that must hold again, and the tasks that make them hold. It sits in one Repair Package, `RP-`, which holds the scope and the reason. Gate 5 sits at the order (RM § 12, K2, K30).

| Level | Holds | Closes by |
|---|---|---|
| Repair Package | why, scope, the files it may change, its orders | the operator's separate act, once every order is closed (K76) |
| **Repair Order** | **its requirements, their proof, its inspection** | **Gate 5, on the operator's words** |
| Task | one recorded action | one commit with its `Task:` trailer |

In normal service an independent reviewer's confirmation closes a Repair Order, and Gate 5 is not used (W79, RM § 13.1).

## 2. What it must say before work starts

On 2026-10-25 the operator ruled (*"A"*) what the repair unit then called an RO must say: a **job order**, *"goal, scope (what may be disconnected), trials that show the work done, structural stops"*, changed only by the operator's change order, since renamed a *revision* (R&D, `contractor-kit.md` line 425). That RO is now the **repair package**; the order came later, one level down (`repair-work-organization.md` line 128). The name *job order* was then retired (`contractor-kit.md` line 1324), and the package took four sections in its place, none of them a goal or stops (`RP-0005-work-packages.md` lines 42 and 50).

**So the rule for the order is new, and it is this one. All four parts are required before the freeze, and the trials name the systems and versions the repair must work on** (operator, 2027-01-01, asked both together: *"yes, require all four parts before the freeze"*).

| Part | What the ruling says of it | Built |
|---|---|---|
| **Goal** | the word alone | `purpose`, *"What the order delivers or restores"* |
| **Scope** | *"what may be disconnected"*; *"work wholly outside scope is a new job order"* | **No field.** The package's list of files is the nearest thing |
| **Trials** | *"trials that show the work done"* | **No field on the order.** The package's `test_and_inspection` holds *"closing test and dock trial"* |
| **Structural stops** | the words alone; not defined | **No field** |
| Starting plan | *"the repairer may reorder or rework within scope, recording each revision"* | `procedure` |
| Requirements | what the order binds: at least one (K61), each in one live order at a time (K53), listed in its record (RM § 13.1) | On the freeze event, not in the record |

Its remaining fields are its id, its package and its short names (K46, K49); the short names are retired (RM § 13.3) and not yet removed.

### The fields (proposed)

The operator ruled the four parts. The shape below is this draft's proposal, and none of its new fields is built.

| Field | Holds | Required |
|---|---|---|
| `id` | `RO-nnnn-<slug>` | yes |
| `work_package` | its `RP-` id | yes |
| `goal` | one or two sentences: what will work again. Takes the place of `purpose` | yes |
| `scope.includes` | the parts of gzkit it may change or disconnect | at least one |
| `scope.excludes` | what it leaves alone, and the systems and versions it does not serve | at least one |
| `requirements` | the ids it binds | at least one |
| `trials` | a list, each with the four fields below | every requirement shown by at least one |
| `trials[].shows` | the requirement ids it demonstrates, never their text | at least one |
| `trials[].do` | what is done, as a person would do it | yes |
| `trials[].expect` | what must be seen | yes |
| `trials[].where` | each system, with its versions | at least one |
| `stops` | conditions particular to this order that halt work until the operator rules, beside those in § 5 | at least one |
| `procedure` | the starting plan | yes, or `NA` |

An illustration, using the repair RO-0008 made. It is not that order's record, and the versions are examples:

```json
{
  "id": "RO-0008-fingerprints-nothing-lost",
  "work_package": "RP-0005-work-packages",
  "goal": "A catalog file changed outside gz is noticed, traced and handed back for repair.",
  "scope": {
    "includes": ["the catalog fingerprint check", "the hooks that record a session's commits"],
    "excludes": ["every other gz command", "Git older than 2.44"]
  },
  "requirements": [
    "REQ-0034-outside-change-check-runs",
    "REQ-0037-outside-change-nothing-lost",
    "REQ-0038-outside-change-session-from-git"
  ],
  "trials": [
    {
      "shows": ["REQ-0037-outside-change-nothing-lost", "REQ-0038-outside-change-session-from-git"],
      "do": "Edit a catalog file by hand in a fresh clone, commit it, and run the check.",
      "expect": "The check names the file, the commit, its package and its session.",
      "where": ["macOS, Git 2.44 and current", "Windows, current Git", "Linux, current Git"]
    },
    {
      "shows": ["REQ-0038-outside-change-session-from-git"],
      "do": "Rebase three commits with the hooks installed.",
      "expect": "The rebase completes, and each new commit is credited to its session.",
      "where": ["macOS, Git 2.44 and current", "Windows, current Git", "Linux, current Git"]
    },
    {
      "shows": ["REQ-0034-outside-change-check-runs"],
      "do": "Accept an order while a hand edit stands.",
      "expect": "The finding is printed, and the acceptance goes on.",
      "where": ["macOS, current Git"]
    }
  ],
  "stops": ["A trial cannot pass without changing something outside the scope."],
  "procedure": "One requirement at a time, one commit for each task."
}
```

## 3. Its states

`opened → frozen → commenced → accepted → closed`, one step at a time (K44).

| Move | Who | What it needs |
|---|---|---|
| Open | operator | the operator's words (K52) |
| Freeze | see § 9, item 9 | the requirements, a risk note and an independent review of them (K46, K61). This seals the package's file list (K56) |
| Commence | coordinator (K144) | every tag hung and inspected, or a stated reason for none (K108, K117, K243) |
| Accept | see § 9, item 9 | every requirement proved and reviewed, every changed file on the list, every tag cleared or carried (K60, K88, K142, K171); **every trial passed on the final code** (below; not built) |
| Close | operator | the final inspection signed (K271, K273), then Gate 5 |

**No order is accepted until its trials pass on its final code, on every system and version they name** (operator, 2027-01-01: *"yes, refuse acceptance until trials pass on the final code"*). Proposed: a later change to the code means the trials it affects run again. Trials are the order's own demonstrations, not the full suite, and no commit or push waits for them.

Work may start only once it is commenced (K57, K116). An accepted, blocked or stopped order holds all production code until it is closed or released (K58).

## 4. Who does what

- **Operator:** initiates the package, opens the order (K52), issues revisions, may lift any stop (K222) and decides Gate 5.
- **Coordinator:** the session the operator talks to. It performs no work (RP-0012 § Carried from the record).
- **Craftsman:** repairs and restores. *"The performer of the repair never performs the restoration"* (R&D).
- **Inspector:** always a separate agent from the performer (R&D). It is dispatched by the runtime, and its findings reach the operator unedited (K236).

## 5. When work stops

A stop holds the order until the one named to answer it does, or the operator lifts it (K11 to K13, K222). The triggers are an unclear procedure; rework; a tag discrepancy; a surveillance hold; a result outside its specification; a destructive command; a change of scope; an inspector's finding; and a decision the operator owes (K206). A tag discrepancy or surveillance hold also holds the surface, and a change of scope the whole package (K11).

## 6. Review and inspection

- **Before the freeze:** one independent review of the requirements (Page; RM § 11).
- **At the end:** one independent review of the whole order (Page). It approves every requirement's proof in one receipt (operator, 2026-12-23).
- **Or the operator ends it.** Once one independent review has covered every requirement, whatever its verdict, the operator's ruling closes the review: it accepts what the review found (`wp-acceptance` manpage; operator, 2026-12-28).
- **Limit:** three rounds. Then a fresh agent sizes up what is left, once, and the operator rules: accept, waive, redesign or stop (Page).
- **Blocking:** a finding blocks only if it can happen in normal use, or can damage the ledger or Gate 5. Every other one goes to the operator as a list (Page).
- **Final inspection:** that the record is complete, every tag cleared and every surface restored (K14).

## 7. Gate 5

| Decision | Meaning | Carries |
|---|---|---|
| Proceed | delivered; its requirements hold | the risk that remains |
| Redirect | a new order in the same package replaces it | the order that replaces it |
| Pause | put off | the condition for coming back |
| Terminate | withdrawn, never delivered | nothing; its requirements return unbound |

(K30, K73.) Once an order proceeds, new work on a requirement it delivered is a new requirement that supersedes it (K83).

## 8. When it is done

Read together, the rulings give this: a Repair Order is done when **its trials have passed on its final code**, its requirements are proved and reviewed, its final inspection is signed, and the operator closes it at Gate 5. `gz` checks all of these but the first, which is ruled and not yet built.

## 9. What does not fit, for the operator to rule

1. **The job order was ruled for the package, and only partly kept.** Its name was retired, its trials and plan went into the package's sections, its scope became the file list, and no entry was found that drops the goal or the stops. **Ruled 2027-01-01:** all four parts are required before the freeze. Still to build (step 5), and the fields in § 2 await approval. Trials now have two homes, the package's section and the order, and one must be chosen.
2. **Nothing asks where the repair must work.** No ruling names systems or versions. **Ruled 2027-01-01:** the trials name them.
3. **What remains of trials.** The R&D has each job order state its dock trial. K201 (2026-11-22) withdrew the full-strength trial of each order and deferred its checks to the sea trial. It does not say whether the order must still state what shows its own work done. **Ruled 2027-01-01:** it must, and its trials must pass before acceptance. K201's full-strength trial stays with the sea trial.
4. **Inspection comes after acceptance.** The R&D (C10) has the inspector's final inspection, then the operator's acceptance, *"Gate 5"*, then closed. Built, the order is accepted, then inspected, then closed (K271 and the `wp-order-accept` manpage). K69 refuses a block on an accepted order because *"Final inspection is done"*; as built, it is not. K271 (2026-12-01) chose this: the operator was offered the inspection before acceptance, as its option B, and took option A.
5. **A fault found after acceptance cannot be repaired in the order.** No move leads back (K44), production code is held (K58), and the order takes no stop or rework (K69, K263). K263 has an inspector's finding recorded and cleared by the operator. The ways on are a new order, or closing with the fault known.
6. **Who opens an order.** K52 wants the operator's words for each. The contract says the agent *"may cut and run repair orders without a separate initiation for each"*.
7. **What the order binds.** RM § 13.1 has it bind fixes, `FIX-`, kept in `data/catalog/fixes.json` and listed in the order's record. Built, it binds repair requirements, `REQ-`, and lists none. This is already on the contract's list, steps 4 and 5.
8. **Where this page lives.** RM § 13 calls itself the one home and any second definition a defect. On approval, either this page becomes part of § 13, or § 13 points here for the Repair Order.
9. **Who freezes and who accepts.** RM § 12 gives the order level to *"Coordinator, inspector, operator"* without dividing the moves. Only opening, commencing and closing are ruled by name.
10. **Drydock and normal service are mixed.** In normal service a reviewer's confirmation closes a Repair Order without Gate 5 (§ 1). §§ 3, 7 and 8 describe only the drydock close.
11. **The review rules are temporary.** The single end review, the three-round limit and what blocks come from the drydock page, which is replaced at the return to service. Nothing makes them permanent.

## 10. Two missing steps, and the build

The operator, 2027-01-01, on the gaps found in the review of what each record must contain (*"terrible, and terribly common with agents"*): *"attend to these deficiencies now"*. Two were steps no rule provided; the rest had been ruled and never built.

**The two steps.** The operator ordered both. How each works is this draft's proposal.

1. **The operator approves the chosen fix before work starts.** At the freeze the order shows what is wrong and why, what else the change touches, the options with the risk of each, and the one recommended. The freeze carries the operator's words choosing one.
2. **The operator can send an order back.** Gate 5 gains a fifth choice, **continue**: not done, and the operator says what is missing. The same order goes back to work, with the same requirements, and no new order is opened. For this to work the final inspection comes before acceptance, and *accepted* means the operator accepted it. That reverses K271. A fault found by the inspector is then repaired in the order as well, which ends the gap K69 and K263 leave.

The three-round review limit still holds. A *continue* may not add a requirement; that is a revision.

**The build.** These are the contract's own steps 4 to 7, and no step is added. The two new steps go first, so that the orders after them can use them.

| Order of work | What the operator will be able to do | Contract lines |
|---|---|---|
| 1. Send back, and approve the fix | Send an order back instead of replacing it; choose the fix before it is built | new, from this page |
| 2. Fix records (step 4) | See each fix, the issue it answers, its cause and its one proof | 3110, 3111, 3114, 3120 |
| 3. Orders and tasks (step 5) | Read on the order itself its goal, scope, trials, stops and what it binds; see each task's order | 3112, 3118, 3115, and the retyping line |
| 4. The work package's outcomes (in step 6) | Name several outcomes, with the original scope and every change | 3054, 3055, 3113 |
| 5. Releases (step 7) | Plan, close and record a release, with its known errors | 3101, 3133 to 3137 |

**A ruling counts as done only when it is built.** Each ruling on this page names the line that holds it, and the line clears when a trial shows it working, never when the page says so.
