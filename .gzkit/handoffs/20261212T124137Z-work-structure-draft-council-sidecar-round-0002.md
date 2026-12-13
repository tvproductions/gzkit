---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-12T12:41:37Z'
agent: claude-code
session_id: 662cd43d-7848-4c1f-af6c-11dc7d67d889
continues_from: .gzkit/handoffs/20261212T090606Z-council-skill-kept-synced-manpage-anchor-fix.md
---

## The Picture

### Tactical

Now: the design council has moved out of gzkit into its own repository, tvproductions/gzkit-council. The operator made the drydock's new work structure the top priority, and review draft 1 of its full articulation is written, uncommitted, at docs/governance/work-structure-draft.md. It covers records, relationships, lifecycles, organization, how work moves, the old-to-new transformation, the gaps against what is built today, the prior ADR/OBPI pipelines, and 21 open questions. A snapshot went to the council and is under deliberation in round 0002. Next: review the draft with the operator part by part, starting with Part 1, until both agree it is right, and fold in the council's answer when the operator brings it back.

### Operational

Did not move since 20261212T085903Z: 109 of 115 open contract lines block, the exit is not yet re-cut to the one goal, and RO-0002 is held. The goal table was re-read and confirmed this session. The exit re-cut and RO-0002's disposition stay parked behind the work-structure review, by the operator's priority.

### Strategic

The new work structure is why the drydock exists. The old ADR/OBPI system grew from a casual beginning in 2025 and broke, so the new design must be locked down tight, compared with the prior design, and keep what worked (skills, hooks, the pipeline's staged review). gzkit is not being abandoned. The council is outside gzkit and works through the owner, so gzkit records no decision origin. Harness scope and the 1.0 campaign's park at 7 of 30 are unchanged.

## Current State Summary

- Resumed the anchor handoff. The operator ruled proceed, and that ruling is booked with gz handoff decide. I wrongly jumped to its step 4, the operator corrected that (an insight is recorded), and step 1, the goal table, was then confirmed.
- Ran council round 0001 with fresh seats and compared the answers. The operator then ruled the council out of gzkit. Commits da8888904, e4c5facb8, 3505b245e and 7dd708bac removed the gz-council skill, its mirrors, its manpage, its nav and index rows, and docs/rnd/design-council; all are pushed, so origin/main matched local at 7dd708bac.
- Set up the sidecar repository /Users/jeff/Documents/Code/gzkit-council (private): charter, skill, rationale, round template, round 0001 seen through, and an inbox.
- Wrote review draft 1 of the work-structure articulation, plus Part 8a on the pipelines, and drafted the round 0002 question. Copied both into the council inbox and pushed them (council d3e0bc2).
- Observed since then, by another council session: round 0002 opened as rounds/0002-way-forward (2c38552), the seats answered, a comparison was written, iteration 2 was opened (06aff04), and a fact-check apparatus was added (9fb2791, 4c08388). One file there is untracked and not mine: rounds/0002-way-forward/factcheck-brief-2.md. I have not read the seats' answers.
- Late in the session I ran bare python3 to read .gzkit/mx.json. The operator corrected that, and the insight is recorded: all Python runs through uv.

## Important Context

- docs/governance/work-structure-draft.md is UNTRACKED on purpose and exists only on this machine. It stays out of git until the operator and the agent agree it is right; then it lands in docs/governance/ieee/requirements-model.md § 13 (the one home, W14) and the draft is deleted. A git sync with git add -A would sweep it in, so exclude it, or ask the operator first.
- The council inbox copy is a snapshot of draft 1. Revisions happen here in gzkit. The operator carries outcomes back, and gzkit cites no council round or decision origin.
- In the council repo, author as g0 with the noreply email. A council session refuses to start on a dirty tree, and that repo currently has one untracked file from another session; leave it alone.
- The draft's findings that need the operator, all in Part 9: no catalog REQ, FIX or new-form task exists yet; the validator refuses work orders inside work packages; the work package has no pipeline; and a stale-text repair table lists contradictions (patch release against Release Package, DSC- survival, circular review for line repair orders, two meanings of story, captain undefined, dispatcher dropped, the canon range W1-W95 against W1-W86).
- Run every Python command through uv run, one-liners included.
- The predecessor said the MX lease runs to about 08:55Z on 2026-12-13. That is unverified, and gz mx renew exists if needed.

## Decisions Made

- [operator-ruled] Proceed on the anchor handoff (verbatim: "do it now, move forward now").
- [operator-ruled] Present the handoff's steps in order rather than jump ahead (verbatim: "no, go back to the handoff list").
- [operator-ruled] The goal table still reads right (verbatim: "yes, it still reads right, open the council to help me tackle this").
- [operator-ruled] Move the council into its own repository, read gzkit only via the gh CLI at committed work, and keep all council notes and artifacts there (verbatim: "do it, and force the council to look at the repo, via gh cli, as their sole means of arbitration. Then, all of the notes, artifacts, etc. can live there. We transfer the skill there too. We do (A), set it up now.").
- [operator-ruled] Move everything council-related out of gzkit (verbatim: "yes, this is smart - move all of this out of gzkit and into the sidecar").
- [operator-ruled] gzkit tracks no council provenance (verbatim: "we don't worry about where decisions come from here, the board works through the CEO.").
- [operator-ruled] The drydock's work and design structure is the top priority (verbatim: "the drydock's work/design structure is a MAJOR ITEM right now, I care about that the most.").
- [operator-ruled] Add the pipeline comparison to the articulation and draft the council question (verbatim: "yes, add the pipeline part and draft the council question.").
- [operator-ruled] Carry the articulation and the question over to the council (verbatim: "No, moving it over is fine.").
- [operator-ruled] Run all Python through uv (verbatim: "RUN ALL PYTHON VIA UV").
- [agent-chose] Kept the draft out of git until it is locked, so that no half-agreed design reads as canon.

## Immediate Next Steps

1. Ask the operator whether to begin the review of docs/governance/work-structure-draft.md now, at Part 1 (the frame), or to wait for the council's round 0002 answer.
2. Review the draft part by part with the operator, settling each Part 9 open question as the review reaches it, one question at a time. Revise the draft in place.
3. When the operator brings back the council's outcome, fold it into the draft on the operator's words, without citing the council.
4. Once both agree the draft is right, land it in docs/governance/ieee/requirements-model.md § 13, repair the stale texts listed in Part 9, delete the draft, and commit under one task trailer.
5. Only then return to the parked steps: the exit re-cut (A, B or C; the agent recommended B), RO-0002's disposition, and the order of work for the heart rows.

## Pending Work / Open Loops

- The 21 open questions in Part 9 of the draft, including item 21: is the pipeline's unit the order or the package, and what replaces the plan audit.
- The operator may name an ADR package that worked well under the old pipeline, as context for the comparison.
- Round 0001's yardstick choice (its option A) is folded into round 0002.
- The exit re-cut, RO-0002's disposition (human review question 2, the __main__-guard finding, final inspection, Gate 5) and the heart-row order remain parked.
- 40 chores are overdue and 15 guard canaries await review; both are announced and neither gates.

## Verification Checklist

- git status --short shows docs/governance/work-structure-draft.md untracked, plus this session's .gzkit records if not yet synced.
- git rev-list --left-right --count origin/main...HEAD shows 0 0 for the committed work.
- git -C ../gzkit-council log --oneline -5 shows round 0002's state.
- uv run gz handoff rulings --search council lists this session's council rulings.

## Evidence / Artifacts

- The review draft docs/governance/work-structure-draft.md: on this machine only, deliberately not committed.
- `docs/governance/ieee/requirements-model.md`: the canon home, § 12 and § 13.
- `.gzkit/insights/agent-insights.jsonl`: three course-correction insights from this session.
- Commits on origin/main: da8888904, e4c5facb8, 3505b245e, 7dd708bac.
- Council repo commits: fd48b4a, 91902aa, ad006ea, 9d08ad4, d3e0bc2 (mine); 2c38552 through 4c08388 (another session, round 0002).

## Shift Turnover

Composed from the ledger as it stood at 2026-12-12T12:41:37+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0002-landed-work-close` (RP-0012-contractor-kit) commenced

## Settled Rulings

3131 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
