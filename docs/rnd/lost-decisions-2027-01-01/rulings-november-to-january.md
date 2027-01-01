<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Rulings, November 2026 to January 2027

An agent's report of 2027-01-01, as written, apart from file paths on the machine.

## Decisions since 2026-11-01 that look lost or only partly carried

**Read at commit `268147876`. Nothing was changed.** I read all 1,477 rulings from 2026-11-01T06:28Z to 2027-01-01T15:37Z in order. I also read every specification page, the requirements model (RM) from line 340 to 840 (all of § 13, most of § 12), `AGENTS.override.md` and the contract.

**Short names used below**
- *Spec* means `docs/governance/specifications/`.
- *Contract* means `docs/governance/harbor-pilotage-candidate-2026-10-15.md`.
- *History* means the long contract, `harbor-pilotage-history-2026-12-29.md`.
- *Source* is a handoff file name in `.gzkit/handoffs/`.
- "No replacement" means I found no later ruling that reverses it.

**Pattern.** Two things explain most of the losses:
- **The larger-picture note of 2026-12-22.** He confirmed every section of it. It exists only in one handoff and the rulings file. That handoff itself warned that the charter's words had no other home.
- **Work ordered into the drydock with no line to build it.** Contract lines wait for a thing to "land", but no line builds that thing.

### Most important: his control of the project

**1. A check that did not run must never read as passed. LOST from the spec.**
- **Date and words:** 2026-11-22, *"1. fund; 2. approve"*. The rule was agent option text he selected: *"One class, one contract (Rec.)"*.
- **Recorded:** ts 2026-11-22T20:56:48Z, source `20261122T205648Z-drydock-taxonomy-draft-findings`. Detail is in `docs/rnd/check-outcome-reporting.md`.
- **Decided:** every check says passed, failed, not run, switched to advisory, or not observed. This applies everywhere: screen, JSON, receipt and ledger.
- **Spec now:** a receipt holds only `exit_status` (control.md:450). A chore run holds only PASS or FAIL (work.md:255). A control list entry says nothing about it (control.md:615-626). The contract has no line for it.
- **Replaced?** No. GitHub issue #1341 is open, and RP-0013's page does not mention it. Confidence high.
- **Belongs in:** receipt, chore run, final inspection, and the Gate 5 page's "what the operator is shown".

**2. All decisions go on the ledger, old ones included. PARTLY carried, and nothing builds it.**
- **Words, 2026-12-06:** *"yes, these should have been going to the ledger"*. On the old ones: *"b seems most prudent if the ledger is a source of truth. this is so in the spirit of event sourcing."* On later work citing the record, which points at its decision: *"A"*.
- **Words, 2026-12-07:** *"A"*, to bringing the package that builds it into this drydock.
- **Recorded:** ts 2026-12-06T18:22:24Z, source `20261206T182224Z-burn-down-sealed…`; and ts 2026-12-07T22:05:45Z, source `20261207T220545Z-w14-fold-landed…`.
- **Spec now:** control.md:484 specifies the new event. It never says the old rulings are to be carried over. It asks for more only on "each new ruling".
- **Contract now:** it never names the package, and none exists in the catalog. History line 3025 is still "due" when this lands.
- **Replaced?** No. The related cleanup line was downgraded on 2026-12-20, but I found no ruling that drops the package. Confidence high.
- **Belongs in:** control.md § Ruling, plus a contract line.

**3. Guard against four failures. LOST, apart from pieces.**
- **Words, 2026-12-22:** *"a - max, all, comprehensive... move forward"*, then *"yes"* to the booked note. The details are note text he adopted.
- **Recorded:** ts 2026-12-22T08:15:51Z, source `20261222T081551Z-larger-picture-booked-rp5-next`.
- **Decided:**
  - At each repair package's close, say what the whole system now is, how this piece fits, and what became heavier.
  - Before adding a mechanism, state its purpose in his words, or do not add it.
  - Put each question so he can explain, challenge, redirect or stop it.
  - Report what ran and at what strength.
- **Spec now:** a package's `account` lists orders, departures and risk (work.md:62, 96). It says nothing on the whole system or added weight. No page has the "his words, or don't add it" rule.
- **Partly elsewhere:** `AGENTS.override.md`:12-20 covers how to ask, and a five-point page per order.
- **Replaced?** No. Confidence high.
- **Belongs in:** the package `account`, moves-and-roles (package close), standing-rules.

**4. Work is complete only when he has operated it. LOST.**
- **Recorded:** the same 2026-12-22 note, giving his answers of 2026-12-16. The row holds the note's wording, not a quote: *"work is complete when fulfilled, operated by the human and attested"*.
- **Spec now:** trials may be run by "any agent but the builder, or the operator" (moves-and-roles.md:34). At Gate 5 he is *shown* a command (control.md:433). Nothing asks him to use it.
- **Replaced?** Possibly softened by the 2027-01-01 trial ruling, which does not mention it. Confidence medium-high. Worth asking him.
- **Belongs in:** Trial, and the Gate 5 decision.

**5. Only he ends a turn, and five questions come before a package's final check. LOST.**
- **Words:** *"claude runs the turn, we plan the turn."* Said 2026-12-17, adopted 2026-12-22 (same note).
- **The five questions:** what changed in the structure, what was reused, what complexity was added, what is deliberately incomplete, and what should make him reconsider.
- **Spec now:** nothing. The five-point page in `AGENTS.override.md`:14-20 is different. It omits reuse, added complexity and "reconsider".
- **Replaced?** Perhaps partly by that later page. Confidence medium-high.
- **Belongs in:** moves-and-roles, and the page shown at Gate 5.

**6. What his added direction on a handoff means. PARTLY, and the catalog says the opposite.**
- **Words, 2026-12-22:** *"yes, each entry adds, all stand, nothing is refused"*.
- **Words, 2026-12-23:** *"On resume, read them as direction I've already given."* Also: *"Keep normal handoff creation available when an addition still needs an account."*
- **Recorded:** sources `20261222T100839Z…`, `20261222T105232Z…`, `20261223T014838Z-addendum-design-basis-approved…`. These state that they replace the 2026-12-19 rulings.
- **Now:** `OUT-0001` in `data/catalog/outcomes.json` still says "as advisory, and asks the operator to confirm it". The design page `docs/design/briefs/SPEC-operator-addendum.md`:46-47 and 70-71 says the same. No replacement outcome exists.
- **Spec now:** README.md:92 leaves handoffs out altogether. The contract names the Addendum but not these rules.
- **Risk:** the contract proposes the Addendum as the sea trial's new work (line 215, still open), so the trial could build the reversed version. Confidence high.
- **Belongs in:** the replacement outcome and its specification.

### Important: direction and scope

**7. The goal has two parts: structure, then migration. PARTLY.**
- **Words:** *"that's a two-part: structure/system and migration to it."* (2026-12-18, booked in the 2026-12-22 note.) After that, he decides what remains.
- **Now:** where-we-are.md:79 ends at "return to service". The contract (line 182) lists some later conversions, but not as half the goal, and not his decision at the end.
- **Replaced?** No. Confidence medium-high.
- **Belongs in:** where-we-are.md.

**8. gzkit's charter and its place. LOST.**
- **Words adopted 2026-12-22:** *"GZKit is the comprehensive realization of GovZero ALM, responsible for administering the development covenant…"*. Also, 2026-12-16: *"It is the GovZero Software Engineering Ontology that facilitates an GovZero ALM."* (same note).
- **It names seven duties:** catalog, work, repair, release, governance, assurance and continuity. Nothing is to be split out of gzkit now.
- **Now:** where-we-are.md:9 has a different one-line purpose. coverage.md:80 counts "the charter" as met, but `docs/governance/GovZero/charter.md` is the older gate charter and lacks this text.
- **Replaced?** No. Confidence high.
- **Belongs in:** where-we-are.md, the product requirements document, or the charter.

**9. One project glossary. LOST, and the spec says otherwise.**
- **Words:** 2026-11-30, *"even with "ruling," it needs glossary-level definition so use is defined and consistent"*. 2026-12-06, *"A stands"* (one glossary) and *"yes, do, fund, go"*. The details were options he selected.
- **Recorded:** source `20261206T090116Z-ddd-run-funded…`.
- **Decided:** `data/glossary.json`, written only through a `gz` command, shown as `GLOSSARY.md`. It lists rejected and retired words. Adopting projects get it read-only beside their own.
- **Spec now:** README.md:60 says a glossary is "met once, by the requirements model". There is no glossary record among the 50. Neither file exists. Contract line 374 waits for it to land, and no line builds it.
- **Replaced?** Only the check on it was put off (2026-12-18). Confidence high.
- **Belongs in:** a record in control.md, and a contract line.

**10. The contractor kit's last parts. PARTLY.**
- **Words:** 2026-11-03, *"yes, two pipelines on one runtime"*, for new work and repair. 2026-11-04, *"A"*, to a repair pipeline and to the surveillant (the watching role) having its own persona.
- **Recorded:** sources `20261103T105425Z…`, `20261104T092849Z…`.
- **Now:** contract step 6 builds a pipeline for work orders only. No repair pipeline skill or surveillant persona exists. The spec refuses one stop answer "until the surveillant's position is built" (control.md:114), and no contract line builds it.
- **Replaced?** Not found. Confidence medium: "Repairs run the same way" may be meant to cover the pipeline.
- **Belongs in:** moves-and-roles, and the contract.

**11. Design for service. LOST from the spec.**
- **Words, 2026-11-03:** *"B, its own R&D run - we are building an integrated system and the requirements of integration are part of the spec that constrains design and integration."* Then *"A"*: open it after RP-12 and before RP-13.
- **Recorded:** sources `20261103T093319Z…`, `20261103T105425Z…`.
- **Decided:** parts are built with their own tests, alarms and off-switches. Each job names the subsystems it touches.
- **Spec now:** nothing. `standard-disconnect` is a tag source (control.md:135), but the lists wait on this run (`safe-mode-doctrine.md`:40). The contract does not list the run.
- **Replaced?** The sealed scope probably delays it. It does not cancel it. Confidence medium-high.
- **Belongs in:** the outcome specification, and the contract's normal-service list.

**12. House style, and the architecture check at the freeze. LOST.**
- **Words, 2026-11-08:** *"Read it: fund"*. The detail is mostly options he selected.
- **Recorded:** source `20261108T213120Z-house-style-hex-spec-next`.
- **Decided:** one list of his style rules, and a rule joins only by his ruling. The architecture map is approved as a decision, computed when work enters, and enforced at the freeze.
- **Spec now:** the freeze needs goal, scope, trials, stops and review, with no architecture check (moves-and-roles.md:30). No house-style page exists. `RP-0015-project-structure.md`:77 says the map's approval is waiting.
- **Replaced?** Not found. Confidence medium.
- **Belongs in:** the freeze move, the architecture description, standing-rules.

### Smaller, but decided

**13. Canaries only on settled code. PARTLY.** 2026-12-22: *"I want canaries/mutants ONLY on stable codes with settled/mature contracts."* (source `20261222T005928Z…`). Contract line 60 makes them chores and drops the "settled code only" limit. His wish to set the cadence himself was later answered by the testing table. Confidence high. Belongs in the chore record.

**14. Claude Code first, others later. LOST.** 2026-12-22: *"we are better off just perfecting gzkit under Claude Code and THEN backporting support for others."* (same source). No page in force says it. what-must-be-true.md:219 notes only that the agents' tools are unlisted. Confidence high. Belongs in where-we-are.md and external boundaries.

**15. A review pass for each new AI model, as a chore. LOST.** 2026-12-22, *"yes, they're my words — book them and start identity"* (source `20261222T074945Z…`). The row is a summary. It was held for a "stock-take" that the short contract no longer mentions. I found no chore for it; `frontier-model-card-currency` is the nearest, and I did not read it. Confidence medium.

**16. Removing or reshaping code. PARTLY.** 2026-12-06 (source `20261206T120726Z…`), two rulings:
- *"b"*: a removal states what the thing was for. The retirement record covers only what users would miss (release.md:89-98). Issue #1432 is open.
- *"a"*: reshaping untested code first admits its requirements. The spec's *perfective* repair (what-must-be-true.md:249) does not say so.
- Confidence medium-high. Belongs in standing-rules and the repair requirement.

**17. Ending an order leaves its outcome in place. PARTLY.** 2026-12-23: *"Record explicitly that order termination leaves the outcome in place. Withdrawal is a separate operator act after the package closes."* (source `20261223T083859Z…`). The code enforces the package part. The spec states neither point (moves-and-roles.md:40, 64). RM § 11's Gate outcomes row still maps terminate to withdrawal. Confidence high.

**18. Two closing rules the spec omits.** Both were options he selected.
- 2026-12-03, *"A: Package and exit only (Rec.)"*: an inspector's open findings hold the package's close and the exit. moves-and-roles.md:71 asks only that every order be closed.
- 2026-11-20, *"A: Carry, pause only (Rec.)"*: an order with a tag still hung can only be paused. moves-and-roles.md:36 says only "cleared or carried". The code enforces this one.
- Sources `20261203T102811Z…`, `20261120T082949Z…`. Confidence high.

**19. One issue, one cause. PARTLY.** 2026-11-25, two options he selected: *"Two concepts (Recommended)"* and *"Per source change (Recommended)"* (source `20261125T095743Z…`). One issue covers one cause and everything it reaches. RM § 13.3 mentions it in passing. The issue record (control.md:9-40) does not. The `ghi-author` skill, line 339, still says "one class of failure". Confidence high.

### Unsure: please judge

- *"I do not want to open a new RO because the prior stalled out."* (2027-01-01). Revising and *continue* mostly answer it. But at the rework limit, `reopen` still ends the order (control.md:97, moves-and-roles.md:40).
- *"Do not remove me from design, structure, and code, when needed."* (2026-12-22). Choosing the fix or approach covers part. Access to the code is not mentioned.
- *"we need fewer rules and/or apply them selectively depending on gzkit's current "mode.""* (2026-12-22). The spec sets modes for controls, not for rules.
- A research run on how controls are accepted in normal service (2026-12-01, selected). The control list may already answer it.

### Count

These are distinct decisions I checked by name, not rows. They are my own working tally, so treat them as approximate.
- **Lost or partly carried:** 19 above, several of them merged.
- **Carried:** about 70.
- **Replaced by a later ruling:** about 14. Examples: the dock trial, acceptance by red-green pair, repair requirements sharing the `REQ-` numbers, the five-state work package, the separate `DSC-` record, and advisory addenda.
- **Unsure:** 4.
- **Out of scope:** the remaining rows, such as start, push, lease, handoff, single bugs, dependency upgrades and the prompt audit. I did not count these one by one.

### Not read

- Rulings before 2026-11-01, except through text searches.
- Most of the history page, RP-0012 and the other package pages, and the R&D records. I read only targeted parts.
- `.gzkit/rules/`: I searched all of it and read only part of `mx-mode.md`.
- `records.schema.json`, and RM outside lines 340-840.
- I checked code only for items 17 and 18, and ran no tests.
- Many rows say only *"A"*. For those I relied on the agent's summary of what "A" meant.
