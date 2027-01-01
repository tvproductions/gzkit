<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# The other research runs

An agent's report of 2027-01-01, as written, apart from file paths on the machine.

I read all 9 specification pages and all 11 R&D records from first line to last. I found **15 losses: 7 lost outright and 8 partly carried**. "Lost" means absent from both the specification and the drydock contract. I changed nothing in the repository.

Short names: **RV** = docs/rnd/renewing-vows.md, **RWO** = docs/rnd/repair-work-organization.md, **CO** = docs/rnd/check-outcome-reporting.md, **DDD** = docs/rnd/ddd-discipline.md. "Spec" = docs/governance/specifications/. "RM" = docs/governance/ieee/requirements-model.md. "Contract" = the short harbor pilotage page. "History" = docs/governance/harbor-pilotage-history-2026-12-29.md.

"By selection" means the operator picked an option the agent wrote.

## Most important to the operator's control

**1. The five gates. LOST.**
- **Ruled 2026-09-22:** *"do not abandon the five gates without a discussion with me."*
- **Where:** docs/governance/ieee/OPEN-QUESTIONS.md:133; repeated at RV:507-508. A page of 2026-12-13 says it still stands (requirements-work-release-taxonomy-2026-12-13.md:524).
- **Spec:** covers Gate 5 only. Gates 1 to 4 appear nowhere in it, in the contract or on the drydock page. AGENTS.md:129 ties them to lanes and OBPI work, which step 8 switches off, and nothing says what becomes of them for a work order.
- **Replaced?** I found no ruling. Confidence high.
- **Belongs in:** moves-and-roles.md, the order step by step. It needs the discussion the operator asked for.

**2. A check that did not run must never read as passed. LOST, though ruled to block the return to service.**
- **Ruled 2026-11-22:** *"This is very worrying"*; *"why would we introduce safe mode exceptions? that is going to get out of control and lost very quickly."* By selection: *"One class, one contract"*, *"Grounds at its own level"*, *"Blocks RTS; RP-13"*.
- **Where:** CO:6-11, 178-221, 248-267, 365.
- **Decided:** every check reports passed or failed, or else *not run*, *switched to advisory* or *could not see*. One that could not see counts as a failure at that check's own level. This holds in every mode.
- **Spec:** says nothing. A chore run is only `PASS` or `FAIL` (work.md:255). The control list entry has no such field (control.md:615-626). Trials do have `blocked`, and proofs have `UNKNOWN`.
- **What happened:** no line in the contract or the history, and nothing in RP-0013. Issues #1341, #1342, #1343 and #919 are all open. #1341 records a third misreading on 2026-12-15, when a switched-off check printed "Passed".
- **Why it matters now:** the exit rests on `gz check --full` being green. Confidence high.
- **Belongs in:** the receipt, chore run and control list entry; and as a contract line, if the operator still wants it to block.

**3. The constitution. PARTLY: in force, but the specification never names it.**
- **Ruled 2026-10-08 to 10-10:** *"i am commander and shape intent, i am not crew, but i am captain, you are crew"*; *"it stands, add the seventh"*; *"ratify Part 0"*.
- **Where:** RV:3221-3237, 4087-4113, 4444-4462. It lives in docs/governance/GovZero/command-doctrine.md, and AGENTS.md:235 names it as the constitution.
- **Three things are missing or wrong in the spec:**
  - **Operator and captain are listed as two positions** (control.md:643), with captain having "no move of their own" (control.md:651). The ruling says one person is both. RM:726 has the same list, and work-structure-draft.md:369 wrongly says captain is "defined nowhere". *Commander* is missing.
  - **"Every obligation has a position, and every position leaves a record"** is absent. It was ruled as the cure for lapsed duties.
  - **The size of one run is capped by what one sign-off can honestly cover** (Article 6). An order has no size limit (work.md:133-156).
- **Replaced?** No. Confidence high.
- **Belongs in:** README.md, moves-and-roles.md § Roles, and the position and order records.

**4. gzkit is built with a released gzkit. LOST from the specification and contract.**
- **Ruled 2026-10-10:** *"C"*; the day before, *"this is intriguing: build gzkit with gzkit, but with a released gzkit"*.
- **Where:** RV:4052-4085. Also line 7 of the constitution and the campaign plan (line 695).
- **Decided:** a changed rule or check governs the work only once released. New doctrine is proven on another project first.
- **Spec:** nothing. standing-rules.md:7-19 is silent, and nothing says how this applies after the drydock. It exists only as an unstarted pool ADR (`ADR-pool.release-governed-construction`).
- **Replaced?** None found. Confidence high.
- **Belongs in:** standing-rules.md § What is under control, and release.md.

**5. Parts built with their own servicing in mind. MOSTLY LOST.**
- **Ruled 2026-11-03:** *"the parts we build are going to need their own mx awareness moving forward"*; *"B, its own R&D run"*; *"By tracking what systems are touched by each construction or repair, we can test for only planned direct effects."*; *"each level means more disassembly and disconnection"*.
- **Where:** RWO:359-367, 449-458, 559-576, 598.
- **Decided:** a separate R&D run, and for each check level a standard list of what gets switched off.
- **Spec:** the control list entry covers self-tests and bypass. Nothing holds the per-level lists, and no order or requirement names the subsystems it touches.
- **What happened:** the run was ruled to open after RP-12 and before RP-13. No record of it exists and no contract line holds it. Confidence high.
- **Belongs in:** the return to service package's `specification`, the control list entry, and the order.

**6. Limits already set on the integrity levels. PARTLY, and needed before the pending ruling.**
- **Ruled 2026-10-07, by selection:** *"Second axis, propose only"*; *"Integrity level"*.
- **Where:** RV:2207-2262.
- **Decided:**
  - Levels sit beside the lane and do not replace it.
  - They are not a severity scale.
  - The proposal's working shape: each part of gzkit gets a score, and work touching it may be checked harder but never less.
- **An earlier limit, 2026-09-22:** letting work below some threshold skip the operator was *"rejected... Do not re-propose it"* (OPEN-QUESTIONS.md:106).
- **Spec:** only "waiting for the operator" (where-we-are.md:76, 87). None of these limits is stated. `ADR-pool.integrity-level-axis` also omits the no-delegation limit.
- **Caution:** where-we-are.md:87 reopens rulings against severity. It should say whether these limits are reopened too. Confidence high.

## Next in importance

**7. One glossary, written only through a `gz` command. PARTLY.**
- **Ruled 2026-12-06:** *"A stands"*; *"if we are serious about DDD, the this glossary is needed"*; *"do all, ALL"*. Each word keeps its standing, its rejected names and its retired names.
- **Where:** DDD:367-609, 767-826.
- **What happened:** the operator then ruled it finished inside the drydock (*"C"*, History:1371-1377). The contract holds only a line that waits for `data/glossary.json` to land (contract:374). No line builds it, and the file does not exist.
- **Spec:** README.md:60 says RM meets this. RM § 13.5 does hold many retired words, but not the rest. Confidence high.
- **Same gap:** I found no contract line for the rest of that order (RP-0012's O8), including the check for retired words.

**8. The campaign plan, which says what comes next. LOST from the specification.**
- **Ruled 2026-10-09:** *"a campaign focuses these abilities for specified goals"*. By selection 2026-10-07: *"A waypoint before 1.0"*, meaning gzkit is first proven on someone else's project.
- **Where:** RV:2382-2422, 3431-3448.
- **Spec:** no record for it, and it is not in the "Not specified here" list (README.md:92). The contract passes it to normal service in two words (line 182). `pull_order` covers only the order of work inside one release. `data/active_campaign.json` still names the 2026-09-20 plan as governing.
- **Confidence:** high that it is absent. Its steps are tied to old ADRs and need restating.

**9. Chore runs on the ledger, and few issues from chores. CONTRADICTED.**
- **Ruled 2026-10-07, by selection:** *"Runs yes, findings no"* (RV:2264-2301). It is also in the constitution. The spec keeps runs in `CHORE-LOG.md` and does not mention the ruling (work.md:244).
- **Ruled 2026-09-12:** a chore *"doesn't always need to make a GHI and should do so sparringly and in consultation with the operator"* (chore-class-system.md:62; RV:585-587). The spec says "what it finds becomes a GitHub issue" (work.md:220).
- **Later ruling, 2026-11-03:** only a finding above the chore's own level must leave as an issue (RWO:369-373). Confidence high.

**10. gzkit's own files belong to gzkit. LOST from the specification; tracked in open issue #1148.**
- **Ruled 2026-09-27:** *"they may not modify ours. Even if they do, the next update will overwrite everything."*
- **Where:** docs/rnd/design-amendment.md:350-394.
- **Spec:** "`gz upgrade` does the files it can" (standing-rules.md:90). It never says user edits are replaced or that a user's own records are never touched.
- **Extra problem:** #1148 waits on a planned ADR-0.40.0 route. RM § 13.5 now makes an amendment a new requirement instead. Confidence high.

**11. How new agent roles and skills earn their place. LOST.**
- **Ruled 2026-10-27, by selection, then *"Fund."*:**
  - A new role must declare what it isolates.
  - A new skill must keep required steps apart from examples.
  - Existing roles stay until a side-by-side trial shows they are not needed.
- **Where:** docs/rnd/subagent-folding.md:185-202, 258-274, 356-373, 384-442, 463-483, 540-543.
- **Spec:** the position record has no such field (control.md:641-649). The pool ADR meant to carry it has no trace of it.
- **Confidence:** high that it is absent. The operator had not yet given the go on those rows.

**12. Did the chosen model do the job? PARTLY.**
- **Ruled 2026-10-05:** *"A (so model + effort)"*. **2026-10-10:** *"it stands"*, which gave the reviewer's side the duty to judge whether the means used performed.
- **Where:** RV:2044-2054, 4363-4387.
- **Spec:** the dispatch records the model but not the effort (control.md:186), and no record asks whether it performed. The rules page carries the effort table as advice only.
- **Belongs in:** the dispatch and the review. Confidence medium to high.

**13. Say what a thing was for before removing it. PARTLY.**
- **Ruled 2026-12-06:** *"b"*.
- **Where:** docs/rnd/eleven-techniques.md:319-341.
- **Decided:** a removal command asks where the thing came from, and which of three reasons applies: it was bad, became bad, or is no longer needed.
- **Spec:** a retirement holds `reason` and its risks, but only for things users rely on (release.md:76-87). Removing a check or rule has nothing similar. Issue #1432 covers only the habit. The command was to be listed at the handback (History:1377-1379), and the contract's list omits it. Confidence high.

**14. Try the work first to find an order's tasks. LOST.**
- **Ruled 2026-12-06:** *"A"* (eleven-techniques.md:427-444).
- **Decided:** before the freeze, make a rough attempt in a throwaway copy, note what breaks, undo it, then order the tasks from that.
- **Spec:** `procedure` and `approach` do not mention it. It was waiting on the repair skill in O8. Confidence high.

**15. What version a changed promise ships in. PARTLY.**
- **Ruled 2026-09-27:** an amendment *"should a mandatory patch release bump"*; *"we must adjust all downstream side effects as a part of the work"* (design-amendment.md:13-23, 206-214).
- **Spec:** any promise may be revised (standing-rules.md:27), but not which release carries it or that its side effects go with it. release.md:36 would make it at least a minor if it counts as an outcome. The contract carries the patch route (line 380).
- **Conflict to settle:** a later ruling of 2026-11-03 sends a remodel to a minor release. Confidence medium.

## Count and doubts

By my own hand count, **about 90** other decisions are carried, replaced or out of scope. Most of the repair levels, Gate 5 at the order, check levels and superseding requirements are carried. The dock trial was struck on 2026-12-20. The big-picture skill and the issue-triage changes are built. The fix-time search, seeded tests, speed and performance decisions are open issues #1430, #1431, #1433 and #1434.

**Unsure about:**
- **Contracts before tests:** the weaponeering rule is still in force but written for the OBPI. The testing table of 2026-12-29 may have replaced its failing-test step.
- **A reviewer from another vendor:** it was required in the old pipeline and ruled for amendments. The spec records how independent a reviewer was but requires no such reviewer.
- **A patch release on leaving the drydock:** the operator said *"perhap mandatory"*. I found no later answer.
- **Checks built outside a drydock:** research on how they get accepted was commissioned, and I found no record of it. Spec control.md:611 may answer it.
- **Big-picture reports:** they write to the ledger but are in neither the record list nor the left-out list. Minor.

## Not read

- `records.schema.json`.
- The review pages and source files beside the R&D records.
- The other R&D records: contractor-kit, conceptual-model, four-records, hexagonal-specification, house-style.
- The history, the RP pages, the campaign plan, the rules and the rulings store were searched or read in part. So "none found" means my searches found none.
- Of RM I read § 12, the start of § 13 and its word tables. Of the constitution I read all but Article 4's text and the closing table.
- I checked issue states on GitHub, but read only #1148's body and #1341's latest comment.
