<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# Rulings, August to October 2026

An agent's report of 2027-01-01, as written, apart from file paths on the machine.

## Lost decisions, 2026-08-22 to 2026-10-31

I read all 1,912 rows in order, the whole specification and RM § 13. I found 13 decisions that are lost or only partly carried, and 9 I am unsure about.

- **SP** is `docs/governance/specifications/`. **RM** is the requirements model. **RJ** is `.gzkit/handoffs/rulings.jsonl`.
- *By selection* means the quoted words are an agent's option text that the operator picked.
- Rows stamped 2026-08-22T14:03:29Z were loaded in bulk. Those words were given earlier, mostly late July to August.

### Ranked findings

#### 1. An outside reviewer from another vendor checks new work before Gate 5. LOST
- **Words:** *"yes, absolutely yes"*. The limit, same source: *"not presently. obpis are feature implementation - new intended behavior. ghi direct fix is repair and correction... So, the 4b gate is QC for new feature work."* On 2026-08-29: *"we are supporting claude and codex - that's it"*. That row adds, in an agent's summary, that Codex is used for adversarial review.
- **Recorded:** RJ 2026-08-22T14:03:29Z, `20260822T132232Z-ghi-852…` (given about 2026-08-17); RJ 2026-08-29T18:48:01Z, `20260829T184757Z-copilot-drop…`.
- **Decided:** every piece of new feature work gets this review, with no exception. Repairs do not.
- **Specification:** it records how independent a reviewer was (SP control.md:218) but sets no minimum. SP moves-and-roles.md:35 asks only for "reviewer". Line 92 lists what is unsettled for normal service and leaves this out.
- **Replaced?** Only for drydock. On 2026-12-23 he chose one consolidated reviewer *"for the remaining drydock paths"*. I found nothing that ends it for normal service. Confidence: high.
- **Belongs in:** moves-and-roles.md, *Review the work* and *Normal service*.

#### 2. A new check, or the removal of one, comes to the operator. LOST
- **Words, 2026-10-03:** *"Adopt as written (Recommended)"* (by selection). The adopted text is in `docs/governance/build-to-1.0-campaign-2026-09-20.md`, § 2026-10-03, items 1 and 2. A fix that adds a check, step, hook or role must first say what it protects, what defect it answers and what false refusals it will cost. *"The operator rules."* Also, *"each removal is the operator's ruling"*.
- **His own words, 2026-10-04:** *"I am unwilling to give up ANY of gzkit's behaviors, I'd rather optimize the sessions and readjudicate the parts, one-by-one"*.
- **Recorded:** RJ 2026-10-03T06:17:17Z, `20261003T061711Z-amendment-ratified…`; RJ 2026-10-04T07:47:16Z, `20261004T074708Z-switch-off-reversed…`.
- **Specification:** an inspector may accept a control at its default setting (SP control.md:611, moves-and-roles.md:84). A control "ends when retired" (control.md:612), with nobody named to approve it. Nothing says who may add one.
- **Replaced?** Partly at most. On 2026-10-31 he ruled who approves a control's *setting*, not whether it should exist. On 2026-12-22 he adopted a stronger form: state its purpose in his words *"before adding it, or do not add it"*. That is also missing from the specification. Drydock bans new safeguards, but only for now. Confidence: high.
- **Belongs in:** the control list entry, and two rows in moves-and-roles.md.

#### 3. No agent writes the evidence the operator judges. LOST
- **Words, 2026-09-02:** *'this is bad: "I'll rebuild the 4a packet from verified output only, and present it with the Codex verdict."'* The row's summary is the agent's: no agent authors the packet; `gz` generates it from things an agent cannot write.
- **Recorded:** RJ 2026-09-02T20:18:50Z, `20260902T201847Z…`, repeated in `20260902T222242Z…`.
- **Specification:** control.md:424 and 433 list what he is shown at Gate 5. They do not say who writes it, or that results are pulled from receipts. `AGENTS.override.md` has the agent write the page.
- **Replaced?** I found no replacement. It survives only in the old OBPI pipeline skill. Confidence: high that it is missing. The plain-words page and generated evidence can coexist.
- **Belongs in:** the Gate 5 decision, field `shown`.

#### 4. The operator has duties too, and doctrine binds him until he changes it on the record. PARTLY
- **Words, 2026-10-09:** *"i have obligations in gzkit that require my input and attestation, but i am also a prime decider as well"*; *"i am commander and shape intent, i am not crew, but i am captain, you are crew"*; *"i must also abide by and encourage doctrine and policy adherence. however, i can override and change policy too."* **On 2026-10-08:** *"I am in search of binding/bounding doctrine for gzkit to hold me and agents to account."*
- **Recorded:** RJ 2026-10-09T09:41:18Z, `20261009T094116Z-renewing-vows…`; RJ 2026-10-08T09:13:31Z, `20261008T091331Z…`.
- **Carried in:** `docs/governance/GovZero/command-doctrine.md`, § Statement of command. He ratified it, and its status line calls it the constitution.
- **Specification:** no page cites that doctrine. moves-and-roles.md:11 lists his powers and no duty. control.md:643 lists `operator` and `captain` as separate positions, though he ruled they are one person, and leaves out commander.
- **Also missing:** line 7 of the same statement. The orders that bind gzkit's construction are the last release's, and doctrine is proven on another project first. I found that one in the campaign and the doctrine, **not in the rulings file**, so the rulings file is itself incomplete.
- **Replaced?** No. Confidence: high.
- **Belongs in:** moves-and-roles.md § Roles, and the position record.

#### 5. A limit on how big one piece of work may be. LOST
- **Words, 2026-10-13:** *"ratify the bounds and ceilings, land it"*. **On 2026-10-03:** *"if it is going to take 1m tokens for ach obpi, then they might be too broadly scoped. we get into endless loops"*.
- **Recorded:** RJ 2026-10-13T09:46:44Z, `20261013T094641Z-brief-size-bound…`; RJ 2026-10-03T11:35:59Z, `20261003T113554Z…`.
- **Decided:** five size limits, among them 10 requirements and 29 paths (`src/gzkit/brief_size_bounds.json`).
- **Specification:** nothing. The order record (work.md, § Order) has no size limit. The check covers OBPI briefs only, and the OBPI is being retired.
- **Replaced?** I found no later ruling on size. Confidence: high that it is missing. The numbers may not fit orders.
- **Belongs in:** the order, checked before the freeze.

#### 6. The rework limit follows a requirement from package to package. PARTLY
- **Words, 2026-10-31:** *"A"* and *"a"*, each to agent text: the changed-requirement exit works once per requirement; the count follows the requirement across packages; at the limit there is no further repair cycle.
- **Recorded:** RJ 2026-10-31T11:40:30Z, `20261031T114023Z-ro14-specified…`. Detail is in `docs/governance/RP-0014-obpi-forward-migration.md`.
- **Specification:** control.md:97 says "when the rework limit is reached". It never says what the limit is, what counts, or that a new package does not reset it.
- **Replaced?** No. It was extended in November and renamed from *fix cycle*. The drydock three-round rule limits reviews, which is separate. Confidence: high.
- **Belongs in:** the stop record.

#### 7. A chore run is a ledger event; a chore finding is not. And a chore files issues sparingly. PARTLY, and contradicted
- **Words, 2026-10-08:** *"Runs yes, findings no (Recommended)"* (by selection). **His own, 2026-09-13:** a chore *"is authorized to find, analyze, solve and fix"*, and files an issue *"sparringly and in consultation with the operator"*.
- **Recorded:** RJ 2026-10-08T09:13:31Z, `20261008T091331Z…`; RJ 2026-09-13T02:48:10Z, `20260913T024806Z…`.
- **Specification:** work.md:244 keeps a run in `proofs/CHORE-LOG.md` and never mentions the ledger. work.md:220 says "what it finds becomes a GitHub issue". The ledger holds no general chore-run event.
- **Replaced?** Not for the run. The contract's line 3015 parks the missing chore event for later. The second part may be softened by 2026-11-03 (a finding above the chore's level leaves as a problem report) and 2026-11-25 (an issue is the discrepancy's record). Confidence: high on the first, medium on the second.
- **Belongs in:** chore, and chore run.

#### 8. A ruling that changes a check must name every place it applies. LOST
- **Words, 2026-09-24:** *"C with the Movement D amendment"* (the operator's choice among offered shapes). The amendment: a ruling that *"stays, relaxes or retargets an existing enforcement names the sites it governs"*.
- **Recorded:** RJ 2026-09-24T08:35:41Z, `20260924T083541Z…`; text in the campaign, § 2026-09-24.
- **Why it matters:** one of his stays was missed in one place, and a test kept blocking for five weeks. It is the same failure he is complaining about now.
- **Specification:** the ruling has `decides`, one record id (control.md:480), and `outstanding` (482). Neither lists the places it governs.
- **Replaced?** No. Confidence: high.
- **Belongs in:** the ruling record.

#### 9. Changing the agents' standing instructions needs the operator's attestation. PARTLY
- **Words, mid-August:** *"a rerender of unhanged canon does not require my attestation. adding to cms entries would. removing items would."* **On 2026-08-29:** *"we are not to make direct edits, the cms / corpus system is the rule"*.
- **Recorded:** RJ 2026-08-22T14:03:29Z, `20260822T132232Z…`; RJ 2026-08-29T18:48:01Z, `20260829T184757Z…`.
- **Carried in:** `.gzkit/rules/agents-md-map-doctrine.md:37-47`, for AGENTS.md.
- **Specification:** standing-rules.md:18 says skills and rules are "edited under `.gzkit/`, then synced", with no approver. `AGENTS.md` is not in the table of things under control. The attestation has no record of its own.
- **Replaced?** Suspended in practice by the drydock page, not withdrawn. Confidence: medium-high.
- **Belongs in:** standing-rules.md, *What is under control*.

#### 10. A second opinion comes with the options, before the operator rules. PARTLY
- **Words, August:** *"when you offer analyzed and considered design options... I need a 2nd opinion in that exact moment"*; *"it is a 2nd opinion, not a usurped opinion"*. Goal: *"retain cross-family review for consequential decisions"*.
- **Later additions:** a read-only Codex check of the campaign plan at each amendment and monthly, on his go-ahead (2026-10-03, *"Adopt as written (Recommended)"*, by selection).
- **Recorded:** RJ 2026-08-22T14:03:29Z, `20260822T132232Z…`; RJ 2026-10-03T06:17:17Z, `20261003T061711Z…`.
- **Specification:** the ruling record (control.md:478-479) holds the question and options, with no place for a critic's view.
- **Replaced?** No, but delayed. ADR-0.36.0 is unbuilt and was kept as a decision record on 2026-10-30. The monthly check lives only in the campaign plan. Confidence: high that it is missing.
- **Belongs in:** the ruling record.

#### 11. gzkit should say when there is enough finished work to release. PARTLY
- **Words, 2026-10-16:** *"perhaps the release is 'Release Package.' And we build a skill that has some mechanisms, rubrics, thresholds for when we have enough pipeline pressure to recommend a release"*.
- **Recorded:** RJ 2026-10-16T08:07:10Z, `20261016T080705Z…`.
- **Carried in:** `docs/governance/RP-0004-release.md` rulings 4 and 5 (`gz release pressure`, #1248). I found no such command in the code.
- **Specification:** release.md:36 keeps the version floor and drops the recommendation. The contract's step 7 does not list it either.
- **Replaced?** No. Confidence: high.
- **Belongs in:** the release package, and step 7.

#### 12. Adopters do not modify gzkit's own files, and each project names its own attestor. PARTLY, and contradicted
- **Words, 2026-09-27:** *"an adopter is not encouraged to modify anything about gzkit, it is not a good idea. That keeps it simple."* **On 2026-09-26:** *"we need to put this in settings - both for here, for development, and downstream, for adopters"*. **On 2026-09-05,** about the user's global Codex home: *"such locations are global to an adopter's project, i think the right answer is no"*.
- **Recorded:** RJ 2026-09-27T19:45:34Z, `20260927T194532Z…`; RJ 2026-09-26T07:51:06Z, `20260926T075059Z…`; RJ 2026-09-05T10:56:31Z, `20260905T105626Z…`.
- **Specification:** standing-rules.md § Moving users says nothing on who owns the files. Four records fix the attestor as `g0` (control.md:423, 552, 600; what-must-be-true.md:127), though `.gzkit.json` already has `attestor_handle`.
- **Contradicted by:** `.gzkit/rules/skill-surface-sync.md:41`, which makes the adopter's copy the canonical source.
- **Replaced?** I found no later ruling. Confidence: high on the attestor, medium on the files.
- **Belongs in:** standing-rules.md, and those four fields.

#### 13. Two small missing fields. PARTLY
- **Where a defect came from.** 2026-10-03, *"Adopt, origin cites an id (Recommended)"* (by selection), RJ 2026-10-03T06:17:17Z. Meant to show whether gzkit's own fixes cause its defects. It is in the `ghi-author` skill, but not in the GitHub issue record (control.md:20-36).
- **Who has a stake.** 2026-10-26, his words include *"all end users of an adopting system"* and the *"control surfaces and rules designed to enforce system behavior"*. RJ 2026-10-26T08:31:17Z, `20261026T083114Z…`. what-must-be-true.md:304 lists neither.
- **Replaced?** No for either. Confidence: high.

### Unsure
1. **He opens packages, not each order** (2026-10-18, by selection; still at RM 346). SP has him open every order. Probably replaced by RP-12 ruling 52 (2026-11-07), but he may not have been told it reversed the earlier one.
2. **When the A to D checks come due** (2026-10-08: on a signal, never a calendar). 2026-11-03 says by date *"for now"*. SP says neither.
3. **Only one feature at a time** (August). In the campaign, not SP. Partly covered by *lowest open release first*.
4. **Dated documents are archives, live ones are undated** (2026-10-25). Kept in RP-0006. The contract in force has a dated filename.
5. **Expiries and conditions are announced on a board** (2026-10-18). Held in a pool entry only.
6. **Reviewers are read-only** (2026-09-02). moves-and-roles.md:15 does not say so.
7. **A control drops to *not accepted* when any fact about it stops being true** (2026-10-31). In RP-0013; control.md:626 says only "worked out".
8. **Big-picture reports are kept and logged** (2026-09-20). Not in SP, nor in its list of what it leaves out.
9. **A shrink-only baseline may not be raised to pass a check** (2026-09-07). Single cases are in the rules; I saw no general rule.

### Counts
These are estimates; I did not log each row. I checked about 100 distinct decisions. I report 13 items covering about 25 of them, and 9 are unsure. I judged the other 65 or so carried, replaced or out of scope:
- **Carried:** Gate 5 at the order, undo by a new event, tag-outs, the separate repair and restore roles, version rules, outcome sources, three catalog levels, freeze locks, departures, chore staleness, lint always on.
- **Replaced:** ADR amendments, ascending ADR order, batch initiation, the "clean adversary" bar, checks at every push, the engineering order, one-letter families.
- **Out of scope:** 1.0 dates, toolchain, hexagon, handoffs, airlock and R&D records. SP README line 92 leaves out the last three on purpose.

The remaining rows were task choices, commits, releases or single bugs.

### Not read
- **Later rulings:** I read rows from 2026-11-01 to 2026-12-06T12:07. After that I only searched by keyword, so a later replacement worded differently could be missed.
- **Background pages:** the campaign, RP pages, command doctrine, contract history and `.gzkit/rules/` were searched or read in part. I did not open `records.schema.json` or the handoffs behind each row.

### Possible clash with a parallel agent
