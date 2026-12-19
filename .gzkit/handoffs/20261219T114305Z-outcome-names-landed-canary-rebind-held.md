---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-19T11:43:05Z'
agent: claude-code
session_id: 8749aed0-ec81-48ad-8f19-b84f539d3b63
continues_from: .gzkit/handoffs/20261217T105234Z-canaries-off-exit-reviewed-asr-ruled.md
---

## The Picture

### Tactical

Now: step 1's second outcome identity task, naming an outcome by its OUT- id, landed as 8aba472f8 and is pushed with this sync, but without its independent review. The session stopped on the two canaries that commit rebound (requirements-catalog-edges, requirements-catalog-bdd): I wrote their new bindings by hand and left reviewed_by g0 beside bindings you never reviewed. You asked twice whether I was vibe coding; I undid my one attempted correction on your A and stopped. Next: you say what read as vibe coding, I record it in your words, and we settle the two canaries; then the independent review of 8aba472f8.

### Operational

Steps 1 to 8 stand. Step 1: codes and capabilities landed earlier; the outcome record (eae20deb5, its review fix af9b21516) and the OUT- id names (8aba472f8) are now landed; the ledger side (the 13.6 lifecycle and outcome_specification_approved), the catalog REQ with its ASR mark and decided_by, and gz catalog admit and gz catalog capability remain. Since the last handoff the exit review ran package by package (RP-0007 regraded, RP-0010 carried into civil rule, RP-0012, RP-0013, RP-0015 ruled) and hexagon findings were put on two new blocking lines. The contract reads 88 blocking and 115 open lines. In the way: an unreviewed task commit, twenty canaries with no review at their current binding, three skills newly past review age and untracked, and the expired MX lease.

### Strategic

Unchanged since 20261217T105234Z-canaries-off-exit-reviewed-asr-ruled.md: the replacement ALM framework (catalog, work, repair, release) replaces ADR plus OBPI, retiring the OBPI system is the point, and ADRs return to recording the decisions architecturally significant requirements force. This session adds a caution, not a change of direction: speed taken by writing governed records by hand costs more stops than it saves.

## Current State Summary

Landed and pushed with this sync:
- 4841e65d8: ten hexagon findings in TestWorkPackages (tests/governance/test_catalog.py) become a blocking line.
- 7e2b3afd8: the 185 hexagon findings no line carried become one blocking line (796 in all).
- 8aba472f8: an outcome is named by its OUT- id in a REQ's member_of, a work package's outcome, depends_on, outcome_transitioned and the approval event; gz wp new --outcome takes the id or its short form OUT-nnnn and refuses the code; gz wp show prints the code beside the id; schemas, ledger schema, probe, nine gz wp manpages, runbook, gz-wp skill (0.43.0) and the requirements model followed. Checks then: 941 affected tests passed, gz lint and ty clean, full-strength catalog, qc-binding, waiver-ratchet and identifier-kinds validators exit 0, mkdocs strict exit 0, gz check failing only on the skill audit.
Not done: the independent review of 8aba472f8. Held: the canary correction. data/guard_canaries.json is exactly as 8aba472f8 left it; the edit clearing reviewed_by was undone on the operator's A.

## Important Context

- The canary path, read in full (src/gzkit/guard_canary.py, src/gzkit/commands/canary.py, the registry _doc, docs/user/manpages/canary-review.md, both runbooks, docs/governance/tests-rationale.md, the canary tests): no verb writes binding_sha256. gz canary review books guard_canary_reviewed at the current binding and projects reviewed_by; it refuses a stale binding with exit 3. A rebind is therefore a hand-written hash, and the recovery text orders it after the operator's re-review: re-review the canary, then rebind it.
- The live-registry test still fails a stale binding during the drydock (contract lines 326 to 327), so the rebind must ride the commit that changes the guard.
- Precedents differ: 171a872df rebound still unreviewed and 31f2a1568 booked the review later; db075c404 rebound and dropped reviewed_by; fa49a3d71 rebound and booked the review in the same commit.
- While the drydock holds the alarms off, session start lists no canary awaiting review, so unreviewed() is the only place they show: twenty claims read today, the two above among them.
- Never write 'tranche' or 'act'; say 'repair order'. One question at a time, two or three options, one recommendation. After a ruling, do exactly what it names; raise any wider finding as its own question.

## Decisions Made

- [operator-ruled] The ten TestWorkPackages hexagon findings become one blocking line on the contract (verbatim: "A").
- [operator-ruled] After the operator's "vibe coding?", write only the ruled line and put the larger count as its own question (verbatim: "A").
- [operator-ruled] Read every hexagon finding against the contract's lines and bring back the gaps (verbatim: "A").
- [operator-ruled] The 185 findings no line carries become one blocking line (verbatim: "A").
- [operator-ruled] gz wp new --outcome accepts an outcome's OUT- id or its short form OUT-nnnn, never its code (verbatim: "A").
- [operator-ruled] The seven new held hexagon tests are carried in the baseline, each authorized (verbatim: "A").
- [operator-ruled] Before any canary correction, read the canary code, verbs and registry doctrine in full, report the governed rebind path, change nothing until the operator rules (verbatim: "A").
- [operator-ruled] Undo the uncommitted edit clearing reviewed_by and do nothing more on the canaries until the operator says what reads as vibe coding (verbatim: "A").
- [agent-chose] Recorded the operator's correction as an improvement insight at 2026-12-19T11:23:21Z before the read; its wording is mine and is to be replaced or superseded by the operator's own account once given.

## Immediate Next Steps

1. Ask the operator what read as vibe coding in the canary work, and record it with gz insights remember in their words, superseding the 2026-12-19T11:23:21Z insight if they say it is wrong.
2. Settle the two canaries requirements-catalog-edges and requirements-catalog-bdd as the operator rules, re-running their mutants and re-observing every fact before putting each one for review.
3. Run the independent review of 8aba472f8 that canon ruling C keeps for every task, and repair its findings in their own commit.
4. Put, one at a time, how to track: the three skills newly past review age (gz-big-picture, gz-health-audit, gz-project), the twenty canaries with no review at their current binding, and the absence of anything enforcing review before rebind.
5. Then step 1's ledger side: the requirements model 13.6 lifecycle and outcome_specification_approved with its writer.

## Pending Work / Open Loops

- The MX lease ran out; renewal is the operator's call through the gz-mx skill.
- GHI #1448: three stale catalog canaries (work-packages, orders, repair-reqs); the orders mutant also survives.
- GHI #1446 open.
- Two CI failures seen earlier and not yet tracked: doc-code-citations and the one-home-terms vocabulary check; confirm and track them.
- Unreviewed canaries named in earlier sessions: parentage, outcome-identity and outcome-sources.
- The stale skills' reviews are owed before exit; five already sit on a blocking line, three more are untracked.
- docs/governance/work-structure-draft.md stays untracked and is never swept in.

## Verification Checklist

- git rev-list --left-right --count origin/main...HEAD reads 0 0 after this sync.
- git diff 8aba472f8 -- data/guard_canaries.json is empty.
- uv run python -c "from pathlib import Path; from gzkit.guard_canary import unreviewed; print(unreviewed(Path('.')))" lists the canaries awaiting review.
- uv run -m unittest tests.governance.test_guard_canaries fails only on GHI #1448's stale canaries.
- uv run gz validate --hexagon-tests reports 796 findings, all carried.

## Evidence / Artifacts

- `docs/governance/harbor-pilotage-candidate-2026-10-15.md` (Rulings of 2026-12-18; the two hexagon lines)
- `data/guard_canaries.json`
- `src/gzkit/guard_canary.py`
- `src/gzkit/models/catalog.py`
- `src/gzkit/commands/wp.py`
- `data/hexagon_test_baseline.json`
- `data/waiver_identity_baseline.json`
- `.gzkit/insights/agent-insights.jsonl`
- Commits 4841e65d8, 7e2b3afd8, 8aba472f8

## Shift Turnover

Composed from the ledger as it stood at 2026-12-19T11:43:05+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3212 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
