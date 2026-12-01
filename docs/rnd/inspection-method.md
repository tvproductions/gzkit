# R&D run — inspection-method

> Diamond 1 of the double diamond. This record defines the problem and names what is
> warranted; it produces no fan-out artifact and authorizes none. Opened 2026-11-30T09:30Z.

**Challenge.** Raised at RP-12 O6 task 4's opening (`docs/governance/harbor-ro12-contractor-kit.md`, ruling 266 booked, held question 2 open: whether the Mode Contract rows whose red witness O1's and O3's dock trials had already inspected are booked accepted now). Asked what distinguishes waiting for the sea trial from booking them now, the operator asked, verbatim: *"I like waiting for sea trial, but what is the distinction? Are we inspecting individual fixes or whole systems/subsystems?"* Shown the three levels (one control, one order, the whole system) and how each is inspected today, the operator, verbatim: *"you break it down well (fix, order, system) and we don't seem to have a consistent policy/method."* Offered a drafted ruling, an R&D session or a GHI, the operator selected *"B: R&D session first"*. RP-12 O6 task 4 waits on this run.

---

## source · the challenge's own inventory, as put to the operator

This session's reply to the operator, 2026-11-30, read against `docs/governance/harbor-ro12-contractor-kit.md` (§ Mode Contract, § The dock trial, § O2's dock trial, § O3's dock trial its inspection, § O4's dock trial its sweep, § Rulings 14, 18, 27, 165, 201, 242 to 248, 266) and `docs/governance/safe-mode-doctrine.md` line 53. Recorded as a source because it is the agent's reading, not a ruling:

> | | One control | One order | Whole system |
> |---|---|---|---|
> | How red is shown | Ruled only for repair orders: one red-witness review per restored control (rulings 14, 18, 266) | Varies by order. O1: a flight with the guard removed. O2 and O4: mutation sweeps plus red proofs. O3: both. O5 to O9: none, deferred (ruling 201) | Not defined. A normal end-to-end run takes the green path |
> | Who inspects | The QAI, minted by `gz wp inspect` | A stand-in independent reviewer through O7, the QAI from O8 (ruling 27). O2 was inspected eight times, O3 and O4 once each | "The normal crew" (doctrine); no inspector named |
> | Where it's recorded | Ledger (I) review events | The kit's build orders: dated prose on the kit page (ruling 165). Repair orders: the ledger | Not defined |
> | What Accepted reads | Derived from the event, never typed by hand (ruling 18) | The cells disagree with each other and with their own records | — |

The defect is booked as an insight (`gz insights remember`, type defect, 2026-11-30T09:2xZ, scope "RP-12 inspection method").

## source · the contractor-kit run's rulings on trials, tiers, red witness and final inspection

`docs/rnd/contractor-kit.md` · read in full 2026-11-30, the five decisions below.

Decision *a dock trial per job order; the sea trial is an increment of real work before exit*, the option taken:

> A each job order states its dock trial (its own witness, its alarms reconnected, run by the restorer, inspected, before return to service) and the doctrine's single sea trial is kept

Decision *the sea trial gates exit, in either of two approved forms*, the ruled text:

> The ship leaves the drydock only after a sea trial, done by the normal crew rather than the contractors, in one of two approved forms. Best: a fresh project on the released wheel running one work package end to end. Better: an increment of real work in gzkit itself, done through the restored structures while the hangar is still open.

Decision *three tiers of check*:

> **(V) craftsman verification**: the performer's own check, which covers the implementer's witnessed red and green and a module's built-in self-test; **second person**: an independent check by someone who neither did nor accompanied the work, which covers the pipeline's spec and quality reviewers; **(I) inspection**: by the QAI at the critical points, dispatched by the runtime. A lower tier never satisfies a higher mark.

Decision *C10: final inspection and acceptance, then closed*:

> **B** **final inspection and acceptance**, then *closed*: the inspector's final inspection checks the record complete and every tag cleared, the operator's acceptance is Gate 5 (recommended) [...] Operator: *"b"*.

Decision *a self-test is accepted only on a red witness, inspected at restoration*:

> **A** a red witness, the self-test shown failing against a broken input, checked by the QAI as an (I) inspection point at restoration; nothing owed during the work (recommended) [...] Operator: *"A"*.
>
> **Not yet accepted** becomes **accepted** on two things: the self-test passing, and its red witness inspected. [...] The check falls where the alarm comes back on. The work side owes nothing, as safe mode intends.

Why it bears: the earlier run set an inspection per control (the red witness, at restoration), per order (final inspection) and per system (dock trial, sea trial), each with its inspector. The inconsistency the challenge names arose after, in how RP-12 applied them: ruling 27 put a full-strength dock trial on each of RP-12's repair orders, ruling 165 recorded those orders on RP-12's page and not the ledger, and ruling 201 withdrew the per-order trial from O5 on.

## source · the JFMM on test and inspection per work package, and trials per availability

`docs/rnd/contractor-kit/sources/inventory-navy-jfmm-v5.md` (row *Test and Inspection section*, JFMM I-2.3.3.1.k) and `docs/rnd/contractor-kit/sources/navy-jfmm.md` (§ Secondary source, Vol. I ¶ 3.6.8.3.7 to 3.6.8.3.9) · read 2026-11-30. The second is a superseded edition on a secondary host, as its own header records; cited as secondary.

> Only tests that are required to recertify the system or component after the repair work is complete will be listed in the test and inspection section of the FWP. Repair process tests … will be considered part of in process work and will be contained within the procedure section.

> 3.6.8.3.7 Dock Trials. Dock Trials must, as a minimum, test those equipments/systems repaired or altered during the availability.

> 3.6.8.3.8 Fast Cruise. Fast Cruise may commence immediately upon completion of Dock Trials and shall consist of at least 24 hours of uninterrupted operations. [...] Prior to the ship commencing Fast Cruise, the Supervising Authority shall report to the ship, by message, that all mandatory work approved for accomplishment during the availability is completed.

> 3.6.8.3.9 Sea Trials. [...] Sea Trials are required only as necessary to test work completed during the availability but must include those mandatory requirements identified in Appendix W of this chapter. [...] All deficiencies resulting from Sea Trials will be satisfactorily resolved prior to the completion of the availability.

Why it bears: the texts put a test at each of the challenge's three levels, each with its own unit. The work package retests the system or component it repaired, to recertify it. The dock trial is held once per **availability**, the whole repair period, and covers every system repaired or altered during it. The sea trial then operates the ship. gzkit took the dock trial per job order (DFARS 252.217-7010(d)) and applied it per repair order of RP-12.

## source · 14 CFR § 91.407, operation after maintenance

`docs/rnd/contractor-kit/sources/faa-rii-return-to-service.md` Part B · read 2026-11-30.

> (b) No person may carry any person (other than crewmembers) in an aircraft that has been maintained, rebuilt, or altered in a manner that may have appreciably changed its flight characteristics or substantially affected its operation in flight until an appropriately rated pilot with at least a private pilot certificate flies the aircraft, makes an operational check of the maintenance performed or alteration made, and logs the flight in the aircraft records.
>
> (c) The aircraft does not have to be flown as required by paragraph (b) of this section if, prior to flight, ground tests, inspection, or both show conclusively that the maintenance, preventive maintenance, rebuilding, or alteration has not appreciably changed the flight characteristics or substantially affected the flight operation of the aircraft.

Why it bears: aviation separates the inspection of the work (return to service by an authorized person, § 91.407(a)) from the operational check of the whole aircraft in flight, and it scopes the whole-system check by what the maintenance could have affected, waiving it when ground tests or inspection show conclusively that nothing was affected.

## decision · the core model: three levels, each with its own unit and job, on the JFMM's shape

Ruled. Question put: what is each level's unit and job, the fix being one restored control, the order one repair or build order, and the system the whole drydock? Options put:

- **A.** The JFMM's shape. Fix: each restored control's red witness, an (I) point at restoration, as the contractor-kit run ruled. Order: the final inspection, an (I) check that the record is complete, every tag cleared, the surfaces restored and every fix point signed, with no trial at the order. System: once per drydock, a dock trial runs every control repaired or altered red then green, then the sea trial operates on real work. RP-12 ruling 27's per-order dock trial becomes one per drydock, and ruling 201's deferral becomes the method rather than an exception (recommended).
- **B.** A trial per order: ruling 27 restored as ruled and ruling 201 withdrawn, the system level the sea trial alone.
- **C.** Fix and system only, the order's final inspection a record check and no inspection of the work.

The operator, verbatim: *"I like "A," but why is this confused at all? it seems like prior rnd and work had settled this? I any case, I like "A."*

**Why it was confused, as answered.** The contractor-kit run settled each inspection as its own matrix row and never stated the three as one method. Its dock-trial decision cited DFARS 252.217-7010(d) alone, *"The job order will state whether dock and sea trials are required"*, and mapped the job order onto gzkit's order. The JFMM's ¶ 3.6.8.3.7, which holds the dock trial once per availability over *"those equipments/systems repaired or altered during the availability"*, was among that run's sources and was not quoted in the decision. RP-12 then put a trial on each of its repair orders (ruling 27), ruling 201 withdrew it from O5 on to meet the doctrine's no-long-checks rule, and ruling 18 extended the per-control red witness to RP-12's own refusals, which ruling 165 keeps on RP-12's page rather than on a ledger order. Each step was sound against what it read; with no single statement of the method, none of them could show the drift.

**commissions:** 4 — the contractor kit amended: ruling 27's dock trial moved to once per drydock, run over every control repaired or altered, ruling 201 restated as the method; the drydock doctrine's § Seaworthy and the contract's exit conditions carry the dock trial before the sea trial. Exact text is diamond 2.

## decision · a control's red witness is one red-green pair, recorded with receipts

Ruled. Question put: what counts as one control's red witness, the thing the QAI inspects at restoration and the drydock's dock trial reruns? The methods in use, from the challenge's inventory: O1 a live flight with the guard switched off; O2 and O4 mutation sweeps with red proofs; O3 both; the contractor-kit run's definition *"the self-test shown failing against a broken input"*. Options put:

- **A.** One red-green pair per control: its witness test, run with the control disabled or broken, fails (red); run with it restored, passes (green); each run recorded with a receipt the QAI reads. The same unit for a guard, a validator or a refusal. Mutation sweeps stay available as a stronger audit of test strength, not the red witness itself (recommended).
- **B.** A mutation sweep per control, every sampled mutant killed and survivors read.
- **C.** Each control declares its red method in its Mode Contract row.

The operator selected *"A: One red-green pair (Rec.)"*.

C was not taken because it reopens the per-order variation this run closes. The pair is the contractor-kit definition made concrete for a control that is not a self-test: the broken input is the control itself disabled or broken. The existing receipt route for a red run is `gz arb red` (`red_receipt_emitted`), which the three-tier decision counts as (V) evidence. The pair is what the QAI's (I) review reads; it does not make the craftsman's run an inspection.

**commissions:** 4 — the contractor kit's red-witness point (rulings 14, 18, 266) defined as this pair, and § Mode Contract's *Self-test* column read against it. Exact receipt shape is diamond 2.

## source · DFARS 252.217-7010(d)(1), who controls the trials

`docs/rnd/contractor-kit/sources/inventory-maritime.md` row *Trials run by the owner's crew, not the contractor* · read 2026-11-30.

> If dock and sea trials are required, the vessel shall be under the control of the vessel's commander and crew.

Why it bears: it puts both trials with the crew, where the contractor-kit run's dock-trial decision put the dock trial with the restorer (*"run by the restorer, inspected"*), and its sea-trial ruling with *"the normal crew rather than the contractors"*.

## decision · the crew runs the drydock's dock trial; the QAI inspects each pair

Ruled. Question put: who runs the drydock's single dock trial, every repaired or altered control's red-green pair rerun before the sea trial, with the QAI inspecting each pair? Options put:

- **A.** The crew, per DFARS (d)(1): the ordinary operator-facing session, not a kit dispatch, reruns every pair; the QAI inspects each pair as an (I) review, which is that control's acceptance event. Dock and sea trial both rest with the crew (recommended).
- **B.** The restorer, as the contractor-kit run ruled, the QAI inspecting each pair.
- **C.** The QAI alone, rerunning and judging each pair.

The operator selected *"A: The crew (Rec.)"*.

This amends the contractor-kit decision *a dock trial per job order*, whose option A read *"run by the restorer, inspected"*: the trial moves to the drydock (decision above) and to the crew. The restorer's own red-green run at restoration stays its (V) verification; the dock trial is the crew's proving run of the whole set. C was not taken because the inspector would perform what it inspects.

**commissions:** 4 — the drydock doctrine and the contractor kit name the crew as the dock trial's runner and the QAI's per-pair (I) review as each control's acceptance event.

## decision · the controls O1 and O3 inspected are accepted at the dock trial, as every control is

Not put as a question: it follows from the three rulings above, and it answers RP-12 O6 task 4's held question 2, which raised this run. A control's acceptance event is the QAI's (I) review of its red-green pair at the drydock's dock trial. The independent inspections of O1's flight (2026-11-05) and O3's dock trial (2026-11-19), like O2's and O4's, inspected each order's trial; they stand as evidence of those orders and their Gate 5s and are not any control's acceptance. The rows they cover stay *not yet* until the dock trial. The operator had leaned this way before the run opened, verbatim: *"I like waiting for sea trial"*; the run moved the place from the sea trial to the dock trial that precedes it.

**commissions:** 4 — § Mode Contract's Accepted cells reconciled to one reading, *not yet, until the drydock's dock trial*, the hook stamp's *"booked when O6's inspection record lands"* among them.

## decision · the dock trial is its own repair package, its order declaring every control in the trial

Ruled. Question put: where is each control's acceptance, the QAI's (I) review of its red-green pair at the dock trial, booked, given the kit's own controls sit on no ledger order (RP-12 ruling 165)? Options put:

- **A.** The dock trial opened as its own repair package on the ledger, one order whose freeze declares every control in the trial (RP-12 ruling 266's declared controls), each owing a red-witness point; `gz wp inspect` mints each QAI dispatch, the (I) review import books it, and the order's final inspection closes the trial. One route for every control, kit or repair (recommended).
- **B.** A new ledger event per pair, booked by a dock-trial verb outside work packages.
- **C.** Each acceptance recorded as dated prose on the kit page until RP-13's MEL lands.

The operator selected *"A: Dock trial as a package (Rec.)"*.

C was not taken because Accepted would be typed by hand, against RP-12 ruling 18 (*"derived from the same review event, never set by hand"*). B was not taken because it builds a second inspection route beside the one O6 built. Under A the dock trial uses the fix and order levels' own machinery: its order owes a red-witness point per declared control and closes on a final inspection and the operator's Gate 5.

**commissions:** 1 (propose only) — the dock-trial repair package and its order, initiated by the operator at the drydock's close. 4 — the contractor kit's task 4 builds the declared control and its red-witness point id (held at ruling 266) so the dock-trial order can carry them.

## source · the drydock's footprint, measured

`.gzkit/mx.json` `opened_at` and `git diff --name-only 82a1bd2c0 HEAD`, the last commit before 2026-10-20T00:00Z, run 2026-11-30; and `docs/rnd/contractor-kit/sources/census-code-controls.md` as the contractor-kit run recorded its counts.

> 2026-10-20T22:59:11.360881+00:00

> 755 files under `src/gzkit` changed; 21 under `.claude/hooks`, `.gzkit/hooks`, `.githooks` and `.pre-commit-config.yaml`.

> **Code: 421 controls.** By kind: 25 git-hook, 23 Claude/Codex, 74 `gz check` steps, 108 validators, 134 `@enforces` claims, 8 CI, 37 CLI refusals (sampled), 4 MX-internal, 8 chore scripts.

Why it bears: the size of *"every control repaired or altered during the availability"* (JFMM ¶ 3.6.8.3.7) for this drydock. The file count is an upper bound on what changed, not a count of controls altered; the census sampled CLI refusals (37 of 301 sites), so 421 is itself a floor.

## decision · the dock trial covers every control altered during the drydock, read from git

Ruled. Question put: what lists the controls the drydock's dock trial covers, each owing a red-green pair the QAI inspects? Options put:

- **A.** As JFMM ¶ 3.6.8.3.7 words it: every control repaired or altered during the drydock, read mechanically from git since 2026-10-20 against the census's control kinds, plus every Mode Contract row; declared on the dock-trial order's freeze for the operator to review. Complete and witness-driven, but large (recommended).
- **B.** What the record holds: the Mode Contract rows plus each repair order's restored controls (RP-12 ruling 266), missing controls changed by repair acts done outside work packages.
- **C.** B plus each repair package declaring at its close the controls it altered.

The operator selected *"A: Every altered control (Rec.)"*.

B was not taken because most of the drydock's repairs (RP-2, RP-9, RP-1, RP-7) ran as tasks under no repair order and would leave their controls untried. C was not taken because nothing catches an omitted declaration. The cost stands in the open: possibly hundreds of pairs and QAI reviews at the trial. The rule that reads a control from a changed file, and how the census's kinds become a machine-readable registry, are diamond 2.

**commissions:** 4 — the drydock doctrine's dock trial scoped to every control altered since the drydock opened. 5 — a mechanical enumerator of altered controls, from git against a control registry; the registry may be RP-13's MEL if it lands first.

## source · the sea trial as canon holds it, and exit condition 8

`docs/governance/harbor-pilotage-candidate-2026-10-15.md` § Exit conditions, items 8 and 10, and `docs/governance/safe-mode-doctrine.md` § Seaworthy · read 2026-11-30.

> If the operator likes the trial, the mx work is recorded and the hangar exits; if not, the ship goes back to the drydock.

Item 8, as the status board reads it from the contract: *"Every blocking discrepancy cleared; `gz check --full` green"*.

## decision · the operator judges the sea trial; its deficiencies are blocking lines

Not put as a question: canon answers it. The sea trial is judged by the operator (§ Seaworthy, item 10, quoted above), not by an (I) review: it is the crew operating the ship on real work, the whole-system level, and takes the green path. A deficiency it finds is booked as a line on the list of discrepancies graded *blocks return to service*, so exit condition 8 holds the exit until it is cleared, which is the JFMM's *"All deficiencies resulting from Sea Trials will be satisfactorily resolved prior to the completion of the availability"* (¶ 3.6.8.3.9) in gzkit's records. The order follows the JFMM's: the dock trial, then the sea trial.

**commissions:** 4 — the contract's exit conditions gain the dock trial before item 10's sea trial, and § Seaworthy names a sea-trial deficiency a blocking line.

## decision · every order of RP-12, O1 to O9, takes its final inspection at the dock trial

Ruled. Question put: do RP-12's own build orders, O1 to O9 (page orders, RP-12 ruling 165), owe the QAI's order-level final inspection? Options put:

- **A.** No: they build controls and restore nothing under a tag, so they owe none; their controls are inspected at the dock trial and each order keeps its Gate 5 on the page (recommended).
- **B.** O6 to O9 owe one from now, O1 to O5 standing.
- **C.** All nine owe one, O1 to O5 included.

The operator first asked, verbatim: *"C seems best, what is the issue? give me a big picture here please"*. Given the whole method as a table and C's reading, that each order's final inspection falls at the dock trial, where its controls' red-witness points are signed and the QAI exists; that for O1 to O5 it comes after their Gate 5 and so confirms rather than precedes; and that a finding becomes a blocking discrepancy line, never an undoing of the attestation, the operator ruled, verbatim: *"yes, book."*

The agent's first framing of C, *"reopens five closed orders"*, was withdrawn as overstated. **Correction, at the operator's word.** The question rested on a category the agent coined: *"build orders"*, taken from a passing phrase in RP-12 ruling 165 (*"O1 to O9 are this page's build orders, not ledger orders"*). RP-12 ruling 25 rules them **repair orders** (*"RP-12 is cut into nine repair orders"*), recorded on RP-12's page rather than the ledger. Ruling 14 already puts a final inspection on every repair order, so canon answered this question and it should not have been put as a choice; the ruling taken agrees with canon. The operator, verbatim: *"are vibing ad hoc terminology here? ==> "build orders O1 to O9.""* Insight booked through `gz insights remember`, scope `gz-rnd:inspection-method`. A was the agent's recommendation and was not taken: it would have left the one exception in the method, orders whose Gate 5 rests on no final inspection, against RP-12 ruling 14 (*"The operator's Gate 5 on the order follows its final inspection"*).

**commissions:** 4 — the contractor kit: O6's task 5 and O7 to O9 close at Gate 5 with their final inspection held for the dock trial; O1 to O5's Gate 5 sections note the final inspection owed there. 1 (propose only) — the dock-trial package's order carries O1 to O9's final inspections beside the red-witness points.

## source · RP-12 ruling 14 on the package's close

`docs/governance/harbor-ro12-contractor-kit.md` § Rulings, ruling 14 · read 2026-11-30.

> The operator's Gate 5 on the order follows its final inspection. Return to service at the package's close reads every order's final inspection and Gate 5, and is no second inspection. No (I) point falls inside the work. This brings C10's package-level final inspection onto ruling 2's order.

Why it bears: it names the package level the method's table left out, and canon already rules what it does.

## source · the repair strata ruling

`docs/rnd/repair-work-organization.md`, decision *the repair strata: the repair package at RO level, the repair order at tranche level, the task at act level* · read 2026-11-30.

> **A** repair package is what RO-14 is today, the reason and scope; repair order is what a tranche is today, an ordered set of tasks toward that reason; task is what an act is today [...] Operator selected **"Package at RO level (Recommended)"**.

Why it bears: what each package once called a tranche is a repair order, not only RP-12's O1 to O9, so ruling 14's final inspection reaches them all, including those landed before the method existed.

## decision · one rule for prior work: each repair order lacking a final inspection takes it at the dock trial

Ruled. Question put: how does the method apply to repair packages and orders (tranches, under the strata ruling) that ran before it existed, RP-2, RP-3 and RP-9 closed on a zero witness, RP-14 tranche 1 and RP-15 tranche 6 landed without a final inspection? Options put:

- **A.** One rule, at the trial: every repair order of this drydock lacking a final inspection, tranches included, takes it at the dock trial, and each package's return to service reads them (ruling 14). A package closed before the kit keeps its closure; a finding becomes a blocking line, never an undoing. Work done as bare acts with no order is covered at the fix level only, through the dock trial's controls (recommended).
- **B.** Closed packages stand on their witnesses, only their controls tried at the dock trial.
- **C.** Every package re-closed at the dock trial, each closure re-attested.

The operator selected *"A: One rule, at the trial (Rec.)"*.

**Terms.** The question and its options above are kept as put. They used *tranche* and *bare acts*, which the strata ruling retired (*tranche* to repair order, *act* to task); the operator, verbatim: *"build order, tranche, etc. we need to stop using these informal terms."* Read them as repair orders, and as tasks done under no repair order. B was not taken because it keeps the exception the previous decision removed for RP-12. C was not taken because it asks for Gate 5s already given, on the same work. Which of each package's tasks ran under a repair order, and which under none, is read from each package's own record at the trial's freeze; that enumeration is diamond 2.

**commissions:** 1 (propose only) — the dock-trial package's order carries, beside the red-witness points, a final inspection for every repair order of the drydock that lacks one. 4 — the drydock doctrine states the method's reach over prior work.

## source · the contractor-kit run on model-oriented surfaces as controls

`docs/rnd/contractor-kit.md`, decisions *the census covers every control in place, by kind; the refactor's priorities are ordered* and *non-Python controls declare in their own slot, against one shared schema* · read in full 2026-11-30.

> **Controls are sorted by kind, because each kind has its own development strategy:** **code**: a port and the contract at the place of call; **skills**: the contract carried through prompts and skill routing; **rules and other model-oriented control surfaces**: conditional logic in the surface's text.

> Markdown surfaces (skills, rules, personas, agent definitions, chores, templates) carry an MEL block in frontmatter, validated against the model, and their self-test reference may name an existing check such as `gz-skill-review`. [...] Operator: *"A"*.

## decision · model-oriented surfaces are controls in the dock trial; their pair is their self-test on a broken copy

Not ruled as a question: canon answers it. A question was put whether the dock trial covers the model-oriented surfaces or only the code controls, recommending code only; the operator stopped it and asked, verbatim: *"I see A, but model-oriented surfaces (skills, rules, personas, agent definitions) are very much a part of how things work; when do they get addressed?"* The two decisions above, read only then, settle it: they are controls, sorted by kind, and each declares an MEL entry whose self-test may name a check such as `gz-skill-review`. The question was framed before canon's side was read, against this skill's rule to read both sides first; the recommendation contradicted canon and is withdrawn.

So the dock trial's scope (*"every control altered during the drydock"*) includes every altered skill, rule, persona, agent definition, chore and template. Their red-green pair is the fix-level decision applied as written: the surface's declared self-test fails on a broken copy of the surface and passes on the surface as restored. Where they are addressed otherwise: RP-1 and RP-7 cut them to a witnessed budget; RP-12 O8 lands the four personas and the term witness; RP-13 gives each its MEL entry and self-test. The dock trial therefore cannot run a model surface's pair until RP-13 has given it a self-test, which the trial's place, at the drydock's close after every repair package, already allows.

**commissions:** 4 — the drydock doctrine's dock trial names the model-oriented surfaces in its scope and its dependence on RP-13's self-tests.

---

## decision · the review, walked with the operator in session

The operator asked, verbatim: *"build order, tranche, etc. we need to stop using these informal terms. review the rnd outcomes with me here."* The record and `review.md` were swept to the ruled terms first (insight booked), then the outcomes put one at a time.

- **The method over four units** (control, repair order, repair package, drydock), as tabled in `review.md` § The model. Operator: *"yes"*.
- **The dock-trial repair package.** The operator asked, verbatim: *"what alternative do we have? "The cost: possibly hundreds of pairs and QAI reviews. The package also can't open until RP-13 has given the skills, rules and personas their self-tests.""* Put: where the cost sits (the pairs are near mechanical, `gz arb red --commit` already reverting a commit's production hunks one at a time and running its tests; the cost is the QAI reviews, all at the end; only the model-oriented surfaces wait on RP-13). Options put: **A** as ruled, automated, the QAI reviews batched in parallel; **B** (I) only at critical controls (JFMM I-5.4.3), the rest accepted on the crew's receipted pair, against the contractor-kit ruling that a control is accepted only on an inspected red witness; **C** staged by package: each repair package's controls get their pairs and QAI reviews at its return to service, and the drydock's dock trial reruns every pair mechanically as the system proof, the QAI inspecting only what changed after its package was accepted (recommended); **D** the model-oriented surfaces accepted at RP-13's close, outside the dock trial. Operator: *"C"*.

- **Row 2, and the terms.** Put: no GHI, every defect repaired under row 4, the contract's *tranche* residue possibly its own GHI. The operator asked, verbatim: *"what other informalisms lurk?"* Answered from the record: the retirements and _Avoid_ entries in the R&D records (*tranche* and *act*, the strata ruling; *punch list*, matrix row B8; *work order*, retired 2026-10-16 and used again as a level term from 2026-11-03, `safe-mode-doctrine.md` lines 43, 52 and 90 disagreeing; *class of failure*, the conceptual-model run, still in `AGENTS.md` DO IT RIGHT #1; *repairer* and *restorer*; *closeout review*; *availability*, not taken) with raw counts of where each lingers, the safe-mode hook's own prompt text among them (*"every act is one commit"*, *"goes on the punch list"*, `.claude/hooks/mx-awareness.py`), and the agent's own uses this session (*availability*, *restorer*, *the kit*, *page orders*). The cause named: retirements live in R&D records, no glossary or witness enforces them, RP-12 O8's term witness (ruling 21, refusal 12) covers RP-12's personas and skill only, and the glossary's home waits on a DDD-discipline run. Put: one GHI for the residue sweep, widening O8's term witness to all of canon, or a follow-on run to settle the glossary's home first. Operator: *"all three"*.

- **Row 4, the amendments** (RP-12's page; RP-12 O8's term witness widened; the doctrine's § Seaworthy; the contract's exit conditions), as listed in `review.md`. Operator: *"yes"*. Read as the review's acceptance of the row's content; each part's execution still waits on the go at sign-off.

- **Row 5, the build route.** Put: the pair runner (on `gz arb red --commit`) and the declared control with its point id to RP-12 O6 task 4; the enumerator of altered controls to RP-13, whose MEL is its registry. Operator: *"yes"*.

- **Rows 3, 6 and 7.** Put: no chore; no action on mutation sweeps or on re-doing O1 to O4's trial inspections; two follow-on runs, the glossary's home and inspection at civil rule. Operator: *"yes"*.

## decision · a control is accepted by its repair package's return to service; the dock trial reruns every pair as the system proof

Ruled in the review (above, option C). This amends three decisions of this run. *The controls O1 and O3 inspected are accepted at the dock trial*: they are accepted at RP-12's return to service. *The dock trial is its own repair package*: its order declares every control altered during the drydock and reruns each pair mechanically, and the QAI inspects only the pairs of controls changed after their package was accepted, the controls of repair packages that returned to service before the method existed (RP-2, RP-3, RP-9), and the final inspections still lacking. *Model-oriented surfaces are controls in the dock trial*: each waits on RP-13 only for its own self-test; a code control waits on nothing.

The agent's reading, recorded and not ruled: RP-12 ruling 14 and the contractor-kit decision *a self-test is accepted only on a red witness, inspected at restoration* already put each restored control's red-witness point on its repair order, signed before that order's final inspection. Option C, as put, names the package's return to service as the latest such a point is signed, for a repair order that closed without one. It moves no point earlier than ruling 14 puts it.

**commissions:** 4 — RP-12's page and the drydock doctrine carry the staging: red-witness points signed by each repair package's return to service; the dock trial a mechanical rerun with the QAI on the remainder. 1 (propose only) — the dock-trial package narrowed as above. 5 — the pair runner built on `gz arb red --commit`'s hunk reversion.

## Disposition map

| # | Disposition | State | What | Reason |
|---|---|---|---|---|
| 1 | catalog, packages, orders and decision records | commissioned | The dock-trial repair package, one order: its freeze declares every control altered during the drydock, code and model-oriented, each pair rerun mechanically, the QAI inspecting only the pairs of controls changed after their package was accepted and those of RP-2, RP-3 and RP-9 (every other control accepted by its own package's return to service, decision *a control is accepted by its repair package's return to service*); it carries a final inspection for every repair order lacking one, RP-12's O1 to O9 and every other package's repair orders; it closes on its own final inspection and the operator's Gate 5. Proposed only. | Decisions *the dock trial is its own repair package*, *covers every control altered*, *every order of RP-12*, *one rule for prior work*. The operator initiates it at the drydock's close, after every repair package, RP-13 included. Admission question for a decision record: the method is reversible by amendment, so it is no decision record; it lands as row 4's amendments. |
| 2 | GHI / direct fix | commissioned | GHI #1421, filed 2026-11-30 through `ghi-author`: the residue of retired and untaken terms across live canon (*tranche*, *act*, *punch list*, *work order* and the doctrine's contradiction on it, *class of failure*, *repairer*, *restorer*, *closeout review*, *availability*), the safe-mode hook's prompt text first, each use read in context so dated records and quotations keep their words. | The review's terms walk, operator: *"all three"*. The inspection defects themselves (the dock trial put at the order, the Accepted cells, ruling 165's *"build orders"*) sit on RP-12's page and are repaired under row 4; their class is booked as a defect insight (2026-11-30). |
| 3 | chore | not pursued | — | The method runs once per drydock, at its close; nothing recurs on a cadence. Revisit when the self-test freshness chore the contractor-kit run recorded (decision *suitable for function*) is admitted, which would re-run pairs between drydocks. **Amended 2026-11-30** (operator, by selection: *"Amend now (Rec.)"*): the self-test chore was already admitted (RP-13 ruling 9); it re-runs self-tests, not red-green pairs, so the method still runs once per drydock and this row's disposition stands. |
| 4 | control surface, rule, doc, skill, hook | commissioned | (a) RP-12's page (`docs/governance/harbor-ro12-contractor-kit.md`): ruling 27's per-order dock trial replaced by one dock trial per drydock, run by the crew, each pair inspected by the QAI; ruling 201 restated as the method; the red-witness point (rulings 14, 18, 266) defined as the red-green pair; O6 task 4's held question 2 answered, the O1 and O3 rows waiting for the dock trial; O6's task 5 and O7 to O9 closing at Gate 5 with their final inspection held for the dock trial, and O1 to O5's Gate 5 sections noting it; § Mode Contract's Accepted cells reconciled to *not yet, until the drydock's dock trial*; ruling 165's *"build orders"* corrected by a dated note to repair orders recorded on the page (ruling 25). (e) RP-12 O8's term witness (ruling 21, refusal 12) widened from RP-12's personas and skill to all of canon, put as a ruling at O8's opening. (d) The strata ruling's terms carried through canon: the contract still says *tranche* 124 times and RP-12's page 5 times (counted 2026-11-30), residue of the strata ruling's own row-4 commission. (b) `docs/governance/safe-mode-doctrine.md` § Seaworthy: the dock trial before the sea trial, its scope (every control altered, code and model-oriented), its runner, its dependence on RP-13's self-tests, a sea-trial deficiency a blocking line, and the method's reach over prior work. (c) The contract's exit conditions: the dock trial added before item 10. | Every ruled decision commissions part of it. Exact text is diamond 2; each part on the operator's go on this row. |
| 5 | one-shot refactoring | commissioned | A mechanical enumerator of the controls altered during the drydock, read from git against a control registry (RP-13's MEL if it lands first); the pair runner, built on `gz arb red --commit`'s hunk reversion, and its receipt shape; the declared control and its point id that RP-12 O6 task 4 builds (held at ruling 266). | Decisions *covers every control altered* and *one red-green pair*. Route selected in review (operator: *"yes"*): the pair runner and the declared control with its point id to RP-12 O6 task 4; the enumerator to RP-13, whose MEL is its registry. |
| 6 | no action | commissioned | Mutation sweeps are not part of the method: O2's and O4's sweeps stand as evidence of their orders, and a sweep stays an optional audit of a test's strength. The earlier independent inspections of O1 to O4's trials are not re-done; they stand as evidence of those orders' Gate 5s. | Decisions *one red-green pair* and *the controls O1 and O3 inspected are accepted at the dock trial*. |
| 7 | further research | commissioned | Follow-on run: **the glossary's home**, the DDD-discipline run the gz-rnd skill already names, settling where a ruled term and its rejected synonyms live so a witness can read them; opened by the terms walk (*"all three"*). Follow-on run: **inspection at civil rule** — how a control built or changed outside a drydock, by a feature package under ordinary ceremony, reaches *accepted*, when no dock trial will follow. | Opened by this run's scope: the method is the drydock's, and the red-witness rule was ruled for restoration. The operator opens it. |

## Close

**Challenge restated.** The drydock had an inspection at each level, each ruled on its own, and no one method joining them, so *accepted* meant something different from row to row. The run answers with one method over four units: a **control** is accepted only on the QAI's (I) review of one red-green pair, at restoration and at the latest by its repair package's return to service; an **order** closes on the QAI's final inspection, then the operator's Gate 5; a **package** returns to service on a read of its orders' final inspections and Gate 5s (ruling 14); the **drydock** ends with one dock trial, run by the crew over every control altered during it, code and model-oriented, booked as its own repair package and rerunning every pair as the system proof, the QAI inspecting only the remainder, then the sea trial the operator judges. Work done before the method takes what it lacks at the dock trial.

**Frontier.** Empty. The open items left are diamond 2: the enumerator's rule, the receipt shape, the declared control's point id, and each amendment's text.

**Review.** Written at `docs/rnd/inspection-method/review.md` and walked with the operator in session, outcome by outcome, at the operator's request (*"review the rnd outcomes with me here"*); each outcome's answer is recorded in the decision *the review, walked with the operator in session*.

**Sign-off.** *"fund"* — **fund**, 2026-11-30. Row 2 has its go (GHI #1421, filed on the operator's *"all three"*). Rows 1, 4, 5 and 7 have their go, by selection, 2026-11-30: *"Row 4: amendments (Rec.), Row 5: build route (Rec.), Row 1: dock-trial package, Row 7: follow-on runs"*. Row 1's go confirms the proposal; the operator still initiates the package at the drydock's close.

## What this record does not license

No ruling on RP-12's page, no change to § Mode Contract's Accepted cells, no amendment of the doctrine or the contract, no build of RP-12 O6 task 4's points or pair runner, no dock-trial package and no follow-on run is started by this record. Row 2 is carried out (GHI #1421); rows 1, 4, 5 and 7 have their go and are carried out by their own commits, each citing this record.
