<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# The contractor kit, the repair packages and the pool

An agent's report of 2027-01-01, as written, apart from file paths on the machine.

## Lost or half-carried decisions

"Spec" means `docs/governance/specifications/`. "Nothing" means I searched the spec for the subject and found no mention.

**How to read the answers.**
- *Operator's words* are quoted.
- *Operator's choice* means they picked an option an agent had drafted.
- I searched the rulings file for most items. Where no later ruling turned up, I say "not replaced, as far as I found".

**The three that matter most:** the operator's own doctrine is never mentioned (1), the limits on the coordinator are missing (2), and an audit the operator ordered was never built or tracked (3).

---

### Ranked list

#### 1. The operator's command doctrine is missing. LOST, high confidence
- **Date and words:**
  - Ratified 2026-06-10.
  - 2026-10-08: *"I am in search of binding/bounding doctrine for gzkit to hold me and agents to account"* (`docs/rnd/renewing-vows.md:2679`).
  - 2026-10-10: *"ratify Part 0"* and *"it stands, add the seventh"*.
- **Where:** `docs/governance/GovZero/command-doctrine.md`, seven lines of command and ten articles. I reached it through `ADR-pool.command-doctrine-internalization`.
- **Spec says:** nothing. Neither "command-doctrine" nor "constitution" appears in the spec or `AGENTS.override.md`. `coverage.md:80` gives the charter as the quality policy.
- **What is lost, by article:**

| Article | What it decided | In the spec |
|---|---|---|
| 6 | The operator's capacity to review sets how big a run may be. It is a set number, changed only on purpose | Nothing |
| 5 | The approval record names the model that did the work. Swaps follow a policy agreed beforehand | Partly. `model` is on the dispatch (`control.md:186`) and `fallback` on the review (`control.md:233`). Gate 5 has neither, and there is no swap policy |
| 10 | Every check traces to an article, or is retired when it stops earning its place | Nothing on the control list entry (`control.md:604-628`) |
| 4 | Work outside the scope is reported before any gate | Mostly carried by `matches_record` (`control.md:256`) |
| 9 | The operator keeps their own skills with planned unaided work | Nothing |
| Line 7 | The last release governs the building of gzkit. New rules are product until released | Nothing. See pool list |

- **Also:** the operator is both commander and captain (*"i am commander and shape intent, i am not crew, but i am captain, you are crew"*). `control.md:643` lists `captain` as a separate position and never says it is the operator.
- **Replaced?** No. It was amended as late as 2026-12-29. The contract touches one sentence of it.
- **Belongs in:** `standing-rules.md`, `control.md` (Gate 5, control list, position), `work.md` (order).

#### 2. What the coordinator may not do. PARTLY, high confidence
- **Date:** 2026-10-26, operator's choice: *"Book A as stated"*. Earlier words: *"inspectors shouldn't decide other than for compliance"*.
- **Where:** `docs/rnd/contractor-kit.md:1696-1726`.
- **Decided:** the coordinator may not:
  - issue a change to scope
  - direct, override or filter the inspector
  - send the surveillant, or dismiss a surveillance hold without a recorded answer
  - approve return to service
- **Spec says:** only that it *"performs no work, and signs no inspection"* (`moves-and-roles.md:12`). `control.md:178` says every dispatch is approved by the coordinator. That conflicts with the ruling for two roles: `gz` sends the inspector, and the operator alone sends the surveillant.
- **Replaced?** Not as far as I found. The code already refuses a coordinator-sent inspector.
- **Why it matters:** the coordinator is the session being watched.
- **Belongs in:** `moves-and-roles.md` Roles; `control.md` Dispatch and Position.

#### 3. The audit for vibe-coded processes. LOST, high confidence
- **Date and words:** 2026-10-25: *"We had better get a "vibe coded" and underbaked bullshit chore soon - to find the other places where my kindness and understanding were translated by the agent into weakness and an opportunity to vibe code instead of behave in discipline"*.
- **Where:** `contractor-kit.md:103`. Its shape was the operator's choice on 2026-10-27 (`:3140`): a list of known signs, each from a real case. One sign is a control with no named purpose. Another is work handed back as options.
- **Spec says:** nothing. It is not among the chores, and I found no contract line and no GitHub issue. It survives as an insight record.
- **Replaced?** No. It is the tool for the very problem you are chasing.
- **Belongs in:** the chore registry and a contract line.

#### 4. The rest of the repair crew. PARTLY, medium-high confidence
- **Dates:**
  - 2026-11-03: *"yes, two pipelines on one runtime"*.
  - 2026-11-04: RP-12 rulings 22 to 24, each *"A"*. Ruling 23 went against the agent's advice.
- **Where:** `docs/governance/RP-0012-contractor-kit.md:521,542` and the O8 row at `:556`.
- **Decided:** a repair pipeline with its own skill; four persona files, each built around the failure it resists; a surveillant sent only on the operator's exact words, who may ask for a stop on three triggers.
- **Spec says:**
  - The roles and the stop exist (`moves-and-roles.md:9-18`, `control.md:106`).
  - Nothing on a repair pipeline, the persona files, the three triggers or the failure each position resists.
- **Tracking:** contract lines cover only the positions record (3116) and the glossary (3121). I found no line or issue for the other parts.
- **Replaced?** I found no ruling that drops them. The 2026-12-20 plan says *"Nothing is dropped"*. The 2026-12-29 pipeline ruling covers work orders.
- **Belongs in:** `moves-and-roles.md`, `control.md` Position, and a contract line.

#### 5. How big a piece of work may be. LOST from the spec, high confidence
- **Date:** 2026-10-25, recorded as settled by the order's own row, not by a fresh answer. Landed 2026-10-28.
- **Where:** `RP-0005-work-packages.md:34`; `docs/governance/GovZero/obpi-decomposition-matrix.md` (*"Status: Active"*, canon).
- **Decided:** five measures size an outcome. Each task tells one story and has at most five groups of test cases. Anything that writes to the ledger is kept apart.
- **Spec says:** a task is one commit. Nothing limits an outcome, an order or a task.
- **Replaced?** No. It pairs with Article 6: that limits by what the operator can review, this by difficulty.
- **Belongs in:** `work.md` Order and Task; `what-must-be-true.md` Outcome.

#### 6. Every chore run goes on the ledger. PARTLY, high confidence
- **Date:** 2026-10-07, operator's choice: *"Runs yes, findings no"*.
- **Where:** `docs/rnd/renewing-vows.md:2271`; `ADR-pool.maintenance-record-entry`; repeated in the command doctrine.
- **Spec says:** a chore run is kept in `proofs/CHORE-LOG.md` (`work.md:244`, `README.md:131`). No note says this is not what was ruled.
- **Tracking:** contract line 3015 carries it as a gap due later.
- **Replaced?** No.
- **Belongs in:** `work.md` Chore run, marked ruled, not built. It should also name what made the run due.

#### 7. What "lane" means, and how it sits beside the consequence scale. PARTLY, high confidence
- **Dates:**
  - 2026-09-23: *"The distinction is whether the external contract is changed by the OBPI"*.
  - 2026-10-07, operator's choice: the consequence scale is a **second axis beside lane**, and lane keeps its meaning.
  - 2026-10-25 (RP-5 ruling 4): a work package takes its lane from its outcome. Only a repair package stores one.
- **Where:** `.gzkit/handoffs/rulings.jsonl:1033,1420`; `RP-0005-work-packages.md:25`.
- **Spec says:** lane is *"how heavily it is checked"* (`work.md:94`). That is what the consequence scale is now for (`where-we-are.md:87`). The work package has no word on lane.
- **Risk:** this is a second loss from the same 2026-09-22 work. Two scales would answer one question.
- **Belongs in:** `work.md`, settled together with the integrity levels.

#### 8. When to release, not just what number. PARTLY, high confidence
- **Dates:** 2026-10-16, operator's choice of a release skill with *"mechanisms, rubrics, thresholds for when we have enough pipeline pressure to recommend a release"*. 2026-10-25: *"let the gz pressure tool work with ghis for patch"*.
- **Where:** `RP-0004-release.md:26-27`.
- **Spec says:** the version floor is carried (`release.md:36`). Nothing on recommending that it is time to release.
- **Tracking:** GitHub issue #1248 is open.
- **Belongs in:** `release.md`, and as a `measure`.

#### 9. The PRD is approved. PARTLY, high confidence
- **Date and words:** 2026-10-25: *"B, it should have never stayed in draft for that long. Also, PRDs are always next-version targets: PRD-1.0, PRD-2.0, etc."*
- **Where:** `RP-0006-canon-retirement.md:29`.
- **Spec says:** approval by edition is *"ruled and not built"* (`what-must-be-true.md:33`). It does not say this PRD was already approved, or that a PRD names the next major version.
- **Today:** the PRD file still reads `status: Draft`. No open contract line says so.
- **Belongs in:** `what-must-be-true.md` PRD, and a contract line.

#### 10. When more than one agent may work. PARTLY, medium confidence
- **Date and words:** 2026-10-25: *"there is no point in spawing multiple workers if the work can't be subdivided"* and *"don't do multiples for the sake of it"*. 2026-09-27: *"local worktrees are fine"*.
- **Where:** `contractor-kit.md:766-776`.
- **Decided:** two at once only on separate surfaces. Overlapping orders run one after another. One session lands the work.
- **Spec says:** one open tag for each surface (`control.md:125`). Nothing on running orders together.
- **Belongs in:** `moves-and-roles.md`.

#### 11. The pipeline's standing. PARTLY, medium confidence
- **Dates and words:**
  - 2026-10-25: *"I am VERY, VERY fond of, and protective of, the pipeline"*.
  - 2026-11-01: *"the objective is near-parity (if not full) for a wp and an obpi"*.
  - 2026-12-29: *"a very strong part of what gzkit did"*.
- **Where:** `contractor-kit.md:130`; `RP-0014-obpi-forward-migration.md:106`.
- **Carried:** contract step 6 (line 3093).
- **Spec says:** the word "pipeline" never appears. The old pipeline checked the plan before work, served each stage's instructions and ran through to the end. The spec has none of these. `work-structure-draft.md:536` noted that nothing replaces the plan check. That note is an agent's, not a ruling.
- **Belongs in:** `moves-and-roles.md`, "An order, step by step".

#### 12. Who is affected when something is switched off. PARTLY, medium confidence
- **Date and words:** 2026-10-26: *"the operator, plus all gzkit (or adopting system's) agents, control surfaces and rules designed to enforce system behavior, and, when applicable, all end users of an adopting system"* (typing slip removed).
- **Where:** `contractor-kit.md:1842`.
- **Spec says:** stakeholders are the operator, adopting projects and agents (`what-must-be-true.md:304`). A notice goes to *"whoever meets it"* (`control.md:623`). End users and the controls themselves are missing.
- **Belongs in:** both fields.

#### 13. Two smaller mode-contract rulings. PARTLY, medium confidence
- **Date:** 2026-10-31, each *"a"* (`RP-0013-mode-contract.md:27,30`).
- **Decided:** a control whose description stops being true drops to *not accepted*. A chore runs the controls' self-tests.
- **Spec says:** neither (`control.md:610-628`). The ban on routine breaking-code checks (2026-12-29) limits the chore but does not clearly end it.
- **Belongs in:** `control.md` Control list entry.

---

### Pool ideas the operator asked for in their own words
These are ideas, not decisions, except where noted.

| Idea | The operator's words | Spec |
|---|---|---|
| `operator-bulletin` | 2026-10-18: *"we lack a messaging/notification system, broadly, in gzkit… This would be a very useful system."* They then chose four design points and closed the design | Nothing |
| `release-governed-construction` | 2026-10-10: *"C"*. **The principle is decided**; how to do it is not | Nothing |
| `primary-source-corroboration` | *"Handoffs need to refer to transcripts… All of this is the 'Memento' problem."* | Nothing. Handoffs are left out (`README.md:92`) |
| `skill-efficacy-measurement` | 2026-08-17: *"do we have a chore that reviews the efficacy of skills?… see if a skill is still pulling its weight?"* | Nothing. Could be a `measure` |
| `pool-management` | 2026-09-29: *"a skill/process that allows us to review the pool for triage (selection for promotion)… don't lose this."* | Nothing on choosing among draft feature packages |
| `sortie-layer-crew-split` | 2026-10-05: *"a series of much smaller, and much more focused agents"* | Nothing. `.gzkit/rules/weaponeering.md` holds part, still tied to OBPIs |
| `closeout-defect-accounting-invariant` | 2026-05-22: closing *"must mechanically account for every gate-surfaced defect"* | Partly: *"every stop and discrepancy answered"* (`control.md:259`) |

`rulings-as-first-class-events` is carried by the ruling record.

---

### Count
Estimated, because I did not log each ruling one by one.
- **Covered:** about 270 entries: 96 in the contractor-kit record, 95 in the taxonomy (W1 to W95), and about 80 in the seven package pages.
- **Result:** 13 items above, drawn from roughly 20 to 25 entries. The rest, about 245, I judged carried, replaced or out of scope.
- **Where the carried ones sit:** mostly the requirements model § 12 and § 13, not the spec itself.
- **Main ones replaced:** the per-order dock trial, red-green inspection as a condition, lockout as a signal, the `DSC-` record, the package's own freeze, and the pool kept as intentions.

**Unsure about:**
- Keeping a dated copy of replaced text (2026-10-25). `AGENTS.override.md` says Git keeps it; contract line 3142 still holds it open.
- The limit on rework. It follows a requirement into later orders, so a new order does not reset it (RP-14 rulings 14 to 19). The `gz-wp` skill carries it. The spec names only "the rework limit" (`control.md:97`).
- The documents-consolidation chore. Several contract lines fall due at its first run, but no such chore exists.

### Not read
- **RP-0012:** I read its opening sections to line 63 and the closing revision. I read only the first 330 characters of each ruling. I did not read its dock-trial, Gate 5 or Mode Contract sections.
- **Pool ideas:** I read up to 520 characters of each Intent, not every Intent in full. I read seven files whole, plus `integrity-level-axis`, and extracts mentioning the operator from twenty more. A request phrased without "operator" could be missed.
- **Drydock history, `renewing-vows.md` and the campaign plan:** searched and read in part only.

Nothing in the repository was changed. I wrote scratch files outside it.
