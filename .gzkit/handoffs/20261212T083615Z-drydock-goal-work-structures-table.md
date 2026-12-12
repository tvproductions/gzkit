---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-12T08:36:15Z'
agent: claude-code
session_id: 6122c40a-0dd0-4673-971a-bb9c0ccd9323
continues_from: .gzkit/handoffs/20261211T104941Z-ro0002-ready-human-review-q2-open.md
---

## The Picture

### Tactical

Now: the drydock's one goal is fixed on the operator's words: the whole work-structure ecosystem in place, end to end, REQ as value and TASK as doing at its heart, tested by one real piece of new work and one real repair each running through it. The old/new table with the GHI situated is in Important Context. RO-0002 is held. Next: confirm the table with the operator, then put the contract's re-cut to the goal and RO-0002's disposition for their rulings.

### Operational

53 days out of service; 109 of 115 open contract lines block. The record shows the drydock does not converge on its current path: blocking lines rose after the 2026-12-06 burn-down, and the exit is being performed through structures still being built. What is in the way of the goal: the heart rows are empty (no catalog outcome or REQ can be admitted; no task record exists on either side), and the outer containers (feature package, release package) are unbuilt. The repair side and the work package and order are built. Re-cutting the exit to the goal is the operator's ruling to make.

### Strategic

Moved: the operator re-anchored the drydock on why it was entered. In their words, gzkit keeps the human at index zero; the OBPI was not failing, pegging releases to ADRs was; REQ has design primacy, with TASK as doing; release, work and feature/requirements management are separate concerns that interoperate. The new work structures are a loosening and renaming of the old system, and having them in place is the drydock's greatest need. 1.0's campaign stays parked at 7 of 30 behind it.

## Current State Summary

Resumed from 20261211T104941Z, whose advised steps were RO-0002's human review question 2, the __main__-guard disposition, the final inspection and Gate 5. The operator did not proceed: they said gzkit "is more or less a sinking ship", that they "can no longer steer it", and that they "mainly wanted to adopt the new work structures" and have "lost any sense of what is happening". The operator ruled a hold ("yes, hold and build the map"), booked with gz handoff decide as hold on 20261211T104941Z. No code, catalog or ledger work was done under RP-0012 this session.

The session then worked one thing: re-establishing the operator's picture of the new work structures and fixing the drydock's goal.
(1) Three read-only subagent passes (drydock, new structures, history) fed an orientation page; the operator rejected it ("you do realize how hopeless that gzkit orientation map is, don't you?") because it reproduced the disorientation in the system's own vocabulary. Recorded as an improvement insight (2026-12-12T08:05:48Z, scope session-orientation).
(2) The operator asked "do you even know them? can you list them?"; the agent admitted its knowledge was second-hand and read canon first-hand: requirements-model.md sections 2 to 13, four-records.md, the PRD, command-doctrine.md, the contract's Authority and Purpose, the campaign's identity and reckoning, and the operator's purpose statements in rulings.jsonl and agent-insights.jsonl.
(3) The operator confirmed the structures ("yes, it is those structures"), rejected ending the drydock by ruling and returning to the old system ("i need the work structures to be in place - that is one of the nore valuable needed out comes"), and fixed the goal: the work structures in place, the whole taxonomy and ecosystem, with REQ and TASK at its heart.
(4) The goal statement and the old/new table (Important Context) were accepted ("the statement is fine, but make a table").

## Important Context

THE DRYDOCK'S ONE GOAL (operator-accepted 2026-12-12, "the statement is fine, but make a table"): the whole work-structure ecosystem works end to end as one system, with the REQ as value and the TASK as doing at its heart. New work: catalog (family, capability, outcome, REQ), feature package, work package, work order, task, release package. Defects: return to service package, repair package, repair order, FIX, task. Test of done: one real piece of new work and one real repair each run through every row of their column, start to finish.

The table, old and new, with the GHI situated (state read first-hand 2026-12-12):

| Level | Old: new work | New: new work | Old: repair | New: repair | Built today? |
|---|---|---|---|---|---|
| Why (epic) | the mADR's story, and the pool ADR | Feature package | the MX hangar / safe mode contract | Return to service package | Feature: no. Repair: yes |
| Grouping (story) | the mADR, as a bundle of OBPIs | Work package | nothing; GHIs worked one at a time | Repair package, carrying GHIs | Both built; a work package needs an outcome |
| Unit of work, Gate 5 (order) | OBPI | Work order | the GHI itself, as a direct fix | Repair order | Both built; work order never used, repair order used once |
| Requirement: value | REQs in the OBPI brief; the ADR checklist item as the outcome | Catalog REQ, under family, capability, outcome | what the GHI's body asked for | FIX, each answering exactly one GHI | Catalog: no outcomes, no REQs, no verb to admit either. Repair: the repair REQ stands in, FIX not built |
| Action: doing | TASK-semver-NN-NN-NN, inside the OBPI | Task | a TASK-slug-#ghi commit trailer | Task | Neither side: gz task is OBPI-bound; no TASK-nnnnnn record exists |
| Shipping | ADR semver plus gz closeout (minor) | Release package | patch release | Release package (patch) | No: an ID parser and a stale template only; RP-0004 not initiated |
| Decision | the ADR, doing five jobs | ADR, the decision only | none | none | Still the old form |

Where the GHI sits. Old: the GHI was both the defect report and the work order; a direct fix closed it. New: the GHI stays the defect report only. A repair package carries GHIs; each GHI is answered by one or more FIXes, each FIX answering exactly one GHI; each FIX lives in one repair order and is driven by its tasks; the GHI closes when every FIX answering it holds, its close comment citing each FIX and how its order closed. One repair discipline in every condition: on the line there is no return to service package, and a line repair order closes on the independent reviewer's confirmation, not Gate 5.

Canon sources for the table: docs/governance/ieee/requirements-model.md section 12 (the level table, ruled canon form) and section 13.1; the old-to-new mapping is the contract's ruling of 2026-10-30, "The four mapped to what gzkit had" (the ADR did five jobs and only the decision stays; the OBPI did one job, which survives intact as the work order, per the 2026-11-03 amendment).

What the reading found, for steering: the two rows the operator put at the center (REQ as value, TASK as doing; operator 2026-10-15, "I still believe REQ has design primacy") are the emptiest rows of the new structures. The drydock built the repair side and the middle container around them, not through them.

Orientation lesson (insight 2026-12-12T08:05:48Z): orient the operator from the agent's own first-hand read of canon, in plain words, leading with canon's table and the operator's own words; no counts, sub-ids or citation numbers; say plainly what has not been read.

## Decisions Made

- [operator-ruled] Hold the resumed handoff's advised steps (RO-0002 human review, final inspection, Gate 5) and build an orientation map first (verbatim: "yes, hold and build the map").
- [operator-ruled] The work structures must be in place; ending the drydock by ruling and returning to the old system is rejected (verbatim: "i need the work structures to be in place - that is one of the nore valuable needed out comes").
- [operator-ruled] Read canon first-hand rather than relying on subagent summaries (verbatim: "yes, read them yourself").
- [operator-ruled] The structures as listed from requirements-model.md section 12 are the right ones (verbatim: "yes, it is those structures").
- [operator-ruled] The work structures in place, end to end, is the drydock's greatest need at this stage (verbatim: "that is very close - at this stage, the is the greatest need/outcome from the dry dock").
- [operator-ruled] REQ and TASK matter, and so does the whole taxonomy and ecosystem around them (verbatim: "yes, they matter but that whole taxonomy/ecosystem matters too").
- [operator-ruled] The goal statement stands, rendered as a table (verbatim: "the statement is fine, but make a table").
- [operator-ruled] Write the old/new table with the GHI situated to a fresh handoff and git sync (verbatim: "write that table to a fresh h/o and git sync").
- [agent-chose] Published a private orientation page from three subagent passes; the operator rejected it as hopeless, so it is not a source for anything.
- [agent-chose] Recommended ending the drydock by ruling; withdrawn once the operator ruled the work structures must be in place.

## Immediate Next Steps

1. Present the goal table (Important Context) to the operator and confirm it still reads right on a fresh day; book any change on their words.
2. Put to the operator how the drydock's contract changes to serve the one goal: whether the exit is re-cut to the goal's test of done, and what becomes of the blocking lines that do not serve it. This partly reverses the 2026-12-06 no-shortcuts ruling, so it is the operator's call alone.
3. Put RO-0002's disposition to the operator, held since this session: finish it (human review question 2, the __main__-guard finding, final inspection, Gate 5) or set it aside, judged against the goal.
4. With the operator, design the order of work for the two heart rows first (catalog admission of an outcome and its REQs; the task as a record bound to its REQ or FIX), then the outer containers (feature package, release package).

## Pending Work / Open Loops

- RO-0002-landed-work-close stays commenced and acceptance-ready, on hold: human review question 2 unanswered; the quality finding that the __main__ guard in tests/test_order_ledger_landed.py precedes the race-test classes is undisposed.
- GHI #1450 and GHI #1451 stay attached to RP-0012 without orders.
- The orientation page published this session (claude.ai artifact "gzkit orientation map") was rejected by the operator; it is private and should not be shared or relied on.
- The MX session lock was at about 991 of 1440 minutes at 01:28Z on 2026-12-12; renew on the operator's word if work continues past its expiry.
- AGENTS.md still describes only the old ADR/OBPI world; the new structures are described only in the contract, the requirements model and the R&D records.
- Carried: GHIs #1443 to #1448 (five pre-existing full-suite failures); GHI #1449 (nested reviewer sessions write repo handoffs); 115 open contract lines, 109 blocking.

## Verification Checklist

- uv run gz handoff resume
- uv run gz wp acceptance RO-0002-landed-work-close status --json reads ready with no open finding (unchanged by this session)
- python3 -c "import json;print(len(json.load(open('data/catalog/outcomes.json'))['outcomes']))" reads 0, confirming the catalog has no outcomes
- uv run gz task --help shows the OBPI-bound task verbs, confirming no new-form task record
- git status -sb shows main level with origin/main after the sync

## Evidence / Artifacts

- `docs/governance/ieee/requirements-model.md` (section 12 level table; section 13.1 records; section 13.2 identifiers)
- `docs/rnd/four-records.md` (the four records and the operator's shopping-cart account)
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md` (Authority, Purpose; the 2026-10-30 old-to-new mapping)
- `docs/design/prd/PRD-GZKIT-1.0.0.md` (human at index zero)
- `docs/governance/GovZero/command-doctrine.md` (the constitution)
- `docs/governance/build-to-1.0-campaign-2026-09-20.md` (what gzkit is; the reckoning)
- `.gzkit/insights/agent-insights.jsonl` (the session-orientation improvement insight)
- `data/catalog/outcomes.json` and `data/catalog/reqs.json` (zero outcomes; ten repair REQs, zero catalog REQs)
- `.gzkit/templates/release_package.md` (stale release package template)

## Shift Turnover

Composed from the ledger as it stood at 2026-12-12T08:36:15+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0002-landed-work-close` (RP-0012-contractor-kit) commenced

## Settled Rulings

3108 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
