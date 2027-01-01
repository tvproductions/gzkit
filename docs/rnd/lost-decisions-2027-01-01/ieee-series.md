<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# The IEEE series, four records and the conceptual model

An agent's report of 2027-01-01, as written, apart from file paths on the machine.

**Omissions audit: 13 lost or partly carried decisions, ranked**

The known case, the consequence scale of 2026-09-22, is left out, except where another loss touches it.

Short names, all under docs/:
- SPEC = governance/specifications/
- RM = governance/ieee/requirements-model.md
- OQ = governance/ieee/OPEN-QUESTIONS.md
- CM = rnd/conceptual-model.md
- FR = rnd/four-records.md
- TAX = governance/ieee/requirements-work-release-taxonomy-2026-12-13.md
- Contract = governance/harbor-pilotage-candidate-2026-10-15.md
- History = governance/harbor-pilotage-history-2026-12-29.md

"Operator" means they said it or picked it. "Agent" means an agent wrote it.

## Lost: matters most

**1. Every past decision goes onto the ledger, and every other copy becomes a view of it. PARTLY CARRIED.**
- **Date and words:** 2026-12-06, *"yes, these should have been going to the ledger"*. On old decisions the operator overrode the agent's "no backfill": *"b seems most prudent if the ledger is a source of truth. this is so in the spirit of event sourcing."* On 2026-12-07 (*"A"*) they brought that work into the drydock.
- **Recorded:** CM:1085-1128; RM:622-625; History:1483-1492.
- **Decided:**
  - Old decisions are booked too, each naming its source and date, and whether the words are the operator's or a summary.
  - Handoffs, package pages, R&D records and insights only show the ledger's copy.
  - A replacement that points at nothing is refused (agent's design, funded by the operator).
- **The specification:** control.md:484 names the new event and says over 3,000 rulings read as equally in force. It never says the old ones are to be carried over, that other copies become views, or that an orphan is refused. `question`, `options` and `outstanding` are owed only on new rulings.
- **Replaced?** No replacement found. On 2026-12-20 the related line (History:3025) stopped blocking the return to service and became due when this work lands. The short Contract dropped that wording: its line 3025 now speaks only of "old labels". No package, order or contract line holds the work.
- **Confidence:** high. This is the mechanism that would stop decisions being lost.
- **Belongs in:** control.md § Ruling, and a line on the Contract.

**2. Keep what worked in the old system unless the operator retires it. LOST.**
- **Date and words:** 2026-10-30, *"this is a loosening/renaming of the old systems, not abandonment or greenfield"*. Also: *"The OBPI, was NOT failing, at all actually, but placing them in ADRS, and pegging a release to that ADR was."*
- **Recorded:** FR:274-279, which says it "binds … every downstream disposition"; FR:31; History:251.
- **Decided:** a working part of the old process carries over by default. Dropping one needs the operator's word.
- **The specification:** nothing. where-we-are.md:55 says only that the three are being pulled apart. The short Contract dropped the sentence.
- **Replaced?** No. It has a partial echo in "fields are dropped from use, not from tidiness" (where-we-are.md, 2027-01-01), which covers only what the standards suggested.
- **Confidence:** high.
- **Belongs in:** README.md, as a rule for reading the whole specification.

**3. What Gates 1 to 4 become. NEVER SETTLED, AND SILENTLY GONE.**
- **Date and words:** 2026-09-22, *"do not abandon the five gates without a discussion with me."*
- **Related:** *"I still strongly believe in keeping TDD, BDD, DDD as strong grounding influences on this project"* (OQ:392); *"DDD is foundational to gzkit, as are TDD, and BDD"* (rulings store, 2026-09-17).
- **Recorded:** OQ:133; FINDINGS.md:515.
- **The specification:** no mention of Gates 1 to 4, or of TDD, BDD or DDD. Neither AGENTS.override.md nor the Contract names Gates 1 to 4.
- **Already flagged:** TAX:519-525 listed this first among the questions canon leaves open. I found no answer in the rulings.
- **Replaced?** Only Gate 5, which was redefined at the order (2026-11-23). The testing table of 2026-12-29 changes when tests run. It does not mention the gates. The charter still defines Gate 1 as an ADR for "all work", against the new rule that not every outcome needs one.
- **Confidence:** high that it is missing.
- **Belongs in:** moves-and-roles.md, after the discussion the operator asked for.

**4. Evidence must survive, and nothing is thrown away until its facts have a home. PARTLY CARRIED, and a proposed rule cuts against it.**
- **Three decisions:**
  - 2026-09-22: evidence that cannot be retrieved is not evidence, so losing receipts scores at the top of the scale (consequence-bands.md:133-137; the file's wording of the ruling).
  - 2026-09-22: no handoff is compacted until its durable facts have a home (OQ:117-127).
  - 2026-08-22: *"i don't want purges until guaranteed summaries for action-taking remedies are in place"* (rulings store).
- **The specification:** README.md:62 (proposed) keeps receipts for life, but control.md:440 keeps them in `artifacts/receipts/`, which Git ignores. It never says they exist on one machine. Handoffs are not on the keep list, and "other working output may go".
- **Already happening:** of 2,465 receipts the ledger cites, 1,269 are gone from this machine and from Git (`DSC-0027`, booked today).
- **Replaced?** No.
- **Confidence:** high.
- **Belongs in:** README.md "How long it is kept", and control.md § Receipt.

**5. What one GitHub issue is, and how it may close. PARTLY CARRIED.**
- **Date and words:** 2026-11-25, all operator selections: *"A: Declared intent of record"*, *"Two concepts (Recommended)"*, *"Per source change (Recommended)"*, *"yes, A — record it and move on"*.
- **Recorded:** CM:288-299, 534-548, 676-724.
- **Decided:**
  - An issue is a failure to meet something the operator approved.
  - One issue is one failure mechanism, and its fix reaches every place that mechanism touches.
  - It closes as fixed, duplicate, superseded, withdrawn or won't-fix.
- **The specification:** control.md:9-40 has only `expected`, with no field for the approved intent that was broken. Nothing says one mechanism per issue. An issue ends only when "every fix answering it holds" (line 17), so a duplicate or a won't-fix has no way to close.
- **Elsewhere:** the `ghi-close` skill still has the five endings.
- **Replaced?** No.
- **Confidence:** high.
- **Belongs in:** control.md § GitHub issue.

**6. The test of whether all this worked. LOST.**
- **Date and words:** 2026-09-23, *"okay, let's do that then"*.
- **Recorded:** OQ:269-298; governance/ieee/README.md:203-294, 333-344.
- **Decided:**
  - A remedy must keep behavior, authority and evidence across several changes in a row.
  - An agent that did not design it must be able to rebuild what was decided and shipped from the records alone.
  - *"Additional rules, artifacts, and checks are not themselves evidence of improvement."*
  - An agent never leads the evaluation of its own design.
- **The specification:** nothing. The sea trial runs one piece of new work and one repair, once.
- **Replaced?** No ruling found.
- **Confidence:** high that it is absent; medium on whether the operator still wants it in this form.
- **Belongs in:** the sea trial (Contract decision 4 is still open), and standing-rules.md.

## Lost: matters, narrower

**7. Work is sized to what one agent can handle. LOST.**
- **Words:** 2026-09-25, *"the whole point of one-brief-per-item is that the agent could only handle one serious foray into the system."*
- **Recorded:** OQ:455; RM:42, a task is "sized to an agent's context".
- **The specification:** work.md:187-209 says only "one commit". Nothing sizes an order.
- **Replaced?** No. Confidence high.
- **Belongs in:** work.md, § Task and § Order.

**8. When an outcome counts as verified. PARTLY CARRIED.** All are rulings of 2026-10-18 and 2026-12-16.
- **A user-facing behavior needs two proofs:** a passing scenario and a unit test (RM:295-305). Timing was confirmed on 2026-12-22. The catalog check has the rule, but moves-and-roles.md:59 says only "every requirement proved". `.gzkit/rules/tests.md` still says "a tagged scenario **or** an `@covers` unit test"; that text is for the old form.
- **A quality requirement is proved for each thing it applies to,** and the owner accepts the combined result (RM:268-271). SPEC has `applies_to`, but control.md:318-327 gives a proof no target.
- **Review findings must be settled first** (RM:176-177). Not in the specification.
- **The operator confirms that the requirements cover the deliverable** (RM:807). what-must-be-true.md:130 leaves that out "on purpose", as the reviewer's finding. I found no ruling that moved it from the operator.
- **Confidence:** high on the first two, medium on the last two.

**9. An order may not bind a requirement outside its package's declared outcomes. PARTLY CARRIED.**
- **Words:** 2026-11-22, *"B, a declared outcomes list at initiation"*. An order binding outside it is refused, and widening it is a revision.
- **Recorded:** RM:485-487; governance/drydock-taxonomy.md:720-728.
- **The specification:** work.md:46 says "the outcomes it may work on", with no refusal.
- **Possible conflict:** since 2027-01-01 an order can stand alone or move between packages. Nobody has said what then controls its reach.
- **Confidence:** high. **Belongs in:** moves-and-roles.md.

**10. A release can carry a feature package, whole or in part. PARTLY CARRIED.**
- **Words:** 2026-10-30, *"sometimes I put prepared meals into the cart (the feature package/bundle (mADR), sometimes I put in raw ingrediens"*.
- **Recorded:** FR:22-34, 92-95; still in the Contract's drawing (line 136).
- **The specification:** release.md:18-34 lists outcomes, packages, repairs and orders, but no feature package. The moment when the operator attests its value is not tied to a release either. That tie was later loosened to "its own named act" (2026-11-23).
- **Confidence:** medium-high. **Belongs in:** release.md § Release package.

**11. The product requirements document is approved. RULED, NOT DONE.**
- **Words:** 2026-10-25 (date of the handoff that booked it), *"B, it should have never stayed in draft for that long"*.
- **Today:** the file still reads `status: Draft`. what-must-be-true.md:33 says approval is "ruled and not built" and does not mention this approval.
- **Also missing:** a change to the document must list the requirements it touches (RM:352, 2026-10-18). Its other half, reporting needs with no requirement, is built.
- **Misleading:** coverage.md marks this area "met", while the Contract says 35 of 36 needs have no requirement.
- **Confidence:** high.

**12. Security-sensitive repairs are spotted from the files changed. RULED, SHOWN AS PROPOSED.**
- **Words:** 2026-11-25, *"A: Read it from the diff"* (CM:575-590).
- **The specification:** standing-rules.md:83 marks the rule for orders *proposed*.
- **Confidence:** high for direct fixes, medium for orders.

**13. The project glossary. PARTLY CARRIED.**
- **Decided:** one glossary in `data/glossary.json`, shown at the root as `GLOSSARY.md` (operator selections; CM:866-869). The word *ruling* gets a definition there.
- **The specification:** README.md:60 says the glossary is "met once, by the requirements model". Neither file exists. Contract line 3121 waits for the file to land, but no line builds it.
- **Confidence:** high.

## Open questions (OPEN-QUESTIONS.md)

**Answered, and the answer not used:**
- **Q-01:** demoting an ADR should archive its briefs, not delete them. `gz adr demote` still deletes them (src/gzkit/commands/adr_demote.py:508, and its manpage).
- **Q-02:** repair the product document's metadata and links. Not done; see 11.
- **Q-03:** move defect-shaped pool entries to GitHub issues. Issue #1435 converts the whole pool and has no route to an issue.
- **Q-05:** build a check that only the operator starts work. Freezes and Gate 5 refuse a subagent. I found no such refusal documented for opening a package or an order, nor anything that tells the operator from the main session.
- **Q-06:** see 4.
- **Q-07:** see 3.
- **Q-15:** see 6.

**Never answered, and the specification now leans on it:**
- What Gates 1 to 4 become.
- Whether the scenario tests duplicate the unit tests (`D-08`).
- The consequence scale's three scores with no finding behind them. They need settling before the levels are used.

**Used:** Q-08 (in code, still a blocking line), Q-10, Q-16 to Q-19.

## Count

These are my estimates, not a tally. Of about 125 decisions:
- about 75 carried
- about 20 replaced
- about 8 out of scope, being about the investigation itself
- about 22 lost or partly carried, merged into the 13 above

**Unsure:**
- The rule that a check spanning several families belongs to the gates family (RM:329).
- The test for working in service or out of service. The specification omits it, but `.gzkit/rules/mx-mode.md` has it.
- `last_reviewed` moving only on a real review (2026-11-25). The rule file still says the opposite. It is outside the work records.
- An agent's point, never ruled: on one branch, a patch also ships unfinished code. The release record does not mention it.

**Not read:**
- The FAA PDF, the two measuring scripts and `records.schema.json`.
- In full: the Contract's long history, the package pages, the other R&D records and `.gzkit/rules/`. I searched those only for the points above.
- I searched the rulings store; I did not read it through.

I changed nothing in the repository. One commit, 268147876 (the consequence scale), landed while I was reading. It touched only where-we-are.md and the ledger.
