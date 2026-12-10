<!-- markdownlint-configure-file { "MD013": { "line_length": 9999 } } -->

# RP-7 specification — the rest of the context cut

> Named `RO-7` until 2026-11-03; `RP-7` replaces it in live text and `RO-7` stays its alias (contract § Rulings of 2026-11-03). The dated rulings below keep the name they were written with.


**2026-10-25. Status: specified; every open question ruled the same day.** Operator: **g0**. Repair order RO-7 of the [harbor pilotage drydock](harbor-pilotage-candidate-2026-10-15.md#repair-orders), serving the control plane. Every stage is measured by [RO-1's protocol](harbor-ro1-cut-measurement.md); each binding loss stops for the operator's ruling.

## Already ruled in the record

- The cut (operator, 2026-10-16): *"A (in safe mode - make backups!!! - help me test how much we can cut and remain effective…)"*; the backup is the tag `control-plane-baseline-2026-10-16`; canon is reset *"against the trimmed state"* through `gz content retire` and `land`.
- Exit numbers (GHIs #1250 and #1251, ruled A): at most 40 skills; descriptions at most 6,000 chars (met by RO-1 act (c)); every skill model-invoked or `disable-model-invocation: true`; bodies under ceiling; nested `AGENTS.md` at most 60 KB, agents 6 KB, personas a per-file cap (amended 2026-10-28 by change order: the personas total of 12 KB is retired, because each dispatch loads one persona file; the cap value is set by measurement under GHI #1295; contractor-kit decision *"each persona file is capped; the total is retired"*, row 4, operator: *"fund, yes to 2 and 4"*), hook text 4 KB per turn.
- The merge plan goes to the operator *"before the first deletion"*; a retired skill is deleted from every surface root in the same commit as its successor (#1250). *"most 'obpi' skills will change to work package skills"* (#1250, 2026-10-18).
- Rules: *"no binding clause is removed or reworded"* (#1246).
- Which skills become `disable-model-invocation` is the operator's choice (passage log, RO-1 act (c)).
- Cuts are chosen by cause; a clause kept as common cause cites records that pass `gz insights recurrence` (threshold 3).

## Settled by the record and the register order, not asked

- **Stage 1 is the rules narrative lift** (#1246), measured by RO-1 before the next stage begins.
- **Nested `AGENTS.md` is measured after the rules cut** (#1251: *"measure after those … before cutting rule bodies for it"*).
- **Rationalizations go to each skill's `references/`** (the row), lowering its grandfather ceiling in `skill_body_grandfather.json`.
- **The catalogue merge comes last,** after RO-5 (work-package skills replace OBPI skills) and RO-6 (which corrects four skills' meaning first); `gz-release` subsuming `gz-patch-release` (RO-4) counts as one merge.
- **AGENTS.md is cut only by the operator** retiring or re-tiering named corpus entries; no contractor cut.

## Current state (research of 2026-10-25)

73 skills, bodies 635,996 B; 11 bodies over 300 lines, each within its grandfather ceiling; descriptions 5,938 of 6,000 chars. Rules 150,889 B in 26 files against 60,000 B, 20 files over 4,000 chars. Agents 10,794 B against 6,000; personas 24,879 B against 12,000; nested `AGENTS.md` 210,505 B against 60,000; AGENTS.md 24,785 B against 25,000 (103 invariant entries). `CLAUDE.md` imports only the root `AGENTS.md`; no nested `CLAUDE.md` exists. No stage report exists yet.

## Rulings of 2026-10-25

1. **Nested `AGENTS.md` files are no longer generated** (operator, verbatim: *"A (also, let's at least see if both have rules files, those are more precise)"*). Documented reading (code.claude.com/docs/en/memory; the Codex AGENTS.md guide): Claude reads `AGENTS.md` only through the root `CLAUDE.md` import when a `CLAUDE.md` exists, and gets scoped rules from `.claude/rules` `paths:`; Codex reads only the chain from the project root to its starting directory, at startup. In normal use the 33 nested files (210,505 B) are read by neither. The generator stops writing them and `gz validate --instructions-files-budget` drops the surface; the lost case is scoped rule text for a Codex session started in a subdirectory. Codex has no path-scoped instruction facility (its `.rules` files are command-execution policy; skills load by description; the `AGENTS.md` chain is directory-scoped; the configuration reference has no conditional instructions).
2. **Codex gets the root `AGENTS.md` only; no injection hook** (operator, verbatim: *"I don't think a hook that constantly interrupts and churns is the way. Hooks should enforce important process/loop actions in main workflows. … For now, C is the best answer other than removing those 33 nested AGENTS.md throughout the filesystem."*). Path-scoped rule text stays Claude-only. Hooks enforce process and loop actions in main workflows; they do not inject context per edit.

3. **Demotions are one list, ruled once** (selection *"A"*): the contractor drafts which of the 73 skills become `disable-model-invocation: true`, with a reason each, and the operator rules the list as one batch before the skill stages begin.

## Stages (for the contractor)

Each stage is measured by RO-1's protocol before the next begins; the contractor stops on every structural question and on every binding loss.

1. **Rules** (#1246): narrative, dated history and worked examples lifted from `.gzkit/rules/*.md` to `rule-version-history.md` and rationale pages; no binding clause removed or reworded; each rule's version bumped and mirrors synced.
2. **Nested `AGENTS.md`** (ruling 1): the generator stops writing them, the 33 files are removed, and `gz validate --instructions-files-budget` drops the surface.
3. **Demotion list** (ruling 3): drafted and ruled as one batch.
4. **Skill bodies:** rationalizations and doctrine restatements to each skill's `references/`, lowering its grandfather ceiling; the four skills RO-6 corrects are cut after RO-6 lands.
5. **Agents and personas** to budget (#1251).
6. **Catalogue merge toward 40** (#1250): the merge plan to the operator before the first deletion, drafted after RO-5 so OBPI skills map to work-package skills; `gz-release` subsuming `gz-patch-release` (RO-4) counts as one merge.
7. **AGENTS.md:** only entries the operator names for retirement or re-tiering, through `gz content retire` and `land`.

## Restoration (RO-7's list-of-discrepancies lines)

Each stage adds a § List of discrepancies line for what it disconnects, reroutes or changes: at least the generator's nested-file tests and the budget validator's scope (stage 2), `skill_body_grandfather.json` and `gz skill audit` (stage 4), and every test or validator that names a merged or deleted skill (stage 6). RO-7 closes when those lines are cleared.

## Witness

`gz validate --instructions-files-budget`; the stage reports under `docs/evals/` (RO-1's protocol).

## Change order of 2026-11-08 — placement

Issued by the operator (*"place the entire endeavor into the existing and ongoing drydock"*), on the
principle *"chores and gates are strong, rules and memory files are weak"*. Every clause of the rules,
skills, auto memory, `AGENTS.md`, hooks and orientation is placed as a gate, a chore or a rule; the
placement doctrine is captured in canon; a placement-audit chore checks placement thereafter. For
rules it supersedes stage 1's *"no binding clause is removed or reworded"* (§ Already ruled, #1246): a
binding clause may leave a rule for a named gate or chore, never into nothing. Stage 7 and ruling 3
stand: `AGENTS.md` is cut only by the operator, and the demotion list is the operator's. The scope, the
work already landed, fourteen held rulings and twenty graded findings are in
[the change-order record](harbor-ro7-placement.md).

## Leads, after the drydock

- Prior art on Claude and Codex instruction parity (operator: *"we can't be alone here, this is not the first project to seek parity"*).
- A mature progressive-disclosure system (operator: *"if we had a mature progressive disclosure system, most of these rules would not be needed"*).

## Revision of 2026-12-07 (W35)

W35's contract amendment, ratified 2026-12-07 (operator, verbatim: *"yes, ratified"*; the contract's
[§ Rulings of 2026-12-07](harbor-pilotage-candidate-2026-10-15.md#rulings-of-2026-12-07); the dated record
[`drydock-w35-amendment.md`](drydock-w35-amendment.md) § C). A revision, W27's rung; its ledger event is
booked when this package is minted. The taxonomy's word rules apply to this page's live text (*level*,
the noun *run*, the noun *block*, *package* and *freeze* never bare; bare *order* the order level; W26,
W53 to W58, W81, W83). The dated rulings above keep their words; this section is their forward note.

Wording only: *change order* reads *revision* (W27); a stage's *act* reads *task* (W37).

## Evidence of 2026-12-10 — prescription on frontier models

Recorded as evidence for this package's cuts, not as a change to its scope (operator, verbatim
*"a"*; the contract's [§ Rulings of 2026-12-10](harbor-pilotage-candidate-2026-10-15.md#rulings-of-2026-12-10)).
Zeng et al., *Freehand: The Bitter Lesson Comes to Agent Harnesses*, arXiv:2612.02442v2
(2026-12-09), report that on frontier models a harness that prescribes no workflow beat the
first-party harnesses (Codex, Claude Code, Gemini CLI) in all 11 benchmark settings, by 5.1 points
on average at about 45% lower cost, and name prescriptive prompts, mandated workflow stages and
recurring runtime reminders as the main driver of both the score loss and the cost; on lower-tier
models the first-party harnesses win again. The study measures benchmark score, cost and time on
self-contained tasks, not governance, traceability or continuity across sessions, and keeps
permissions, sandboxing and budgets outside the model as boundaries.

Read for this package: a clause that tells the agent *how* to solve a task (a stage order, a ritual,
a reminder repeated each turn) carries a measured cost on a frontier model, which a cut chosen by
cause may weigh; a clause that bounds *what* the agent may do, or records what it did, is not what
the study tested. Whether gzkit's prescriptive layer should exist at all is a deferred finding for
civil rule, tracked as its own GitHub issue, and does not widen this package (the seal of
2026-12-06).
