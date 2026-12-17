---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-17T10:52:34Z'
agent: claude-code
session_id: 8749aed0-ec81-48ad-8f19-b84f539d3b63
continues_from: .gzkit/handoffs/20261217T092350Z-capability-records-landed-outcome-identity-ruled.md
---

## The Picture

### Tactical

Now: the canaries are off for the drydock and pushed; the exit is reviewed and narrowed to drop only context budgets, recorded at b77b651e0; ASRs are ruled into step 1's REQ. Next: apply RP-0007's regrade, review which other packages must close, then build the outcome record.

### Operational

The order of work stands, steps 1 to 8, step 1 half done (codes and capabilities landed; the outcome identity ruled, unbuilt; the REQ with its ASR mark and the admission verbs next). The exit now keeps items 2 to 10 and step 7; item 1 leaves. Fewer stops: the session settles canon-answered questions and batches the operator's. 109 of 115 contract lines block until RP-0007's regrade is applied.

### Strategic

The goal is sharper: the replacement ALM framework (catalog, work, repair, release) replaces ADR plus OBPI, and retiring the OBPI system is the point, not an afterthought. ADRs return to their proper purpose, recording architecture decisions that architecturally significant requirements force. The drydock ran long because the repair process was built and debated before the product; the levers now favour the product.

## Current State Summary

After the 09:23Z handoff the operator renewed the MX lease (to about 09:27Z on 2026-12-18) and ruled two changes, both landed and pushed or committed. First, the guard canaries are off while the drydock holds the alarms off (1dcb81172, ce0943b90, pushed): the kill sweep runs no mutant through gzkit.guard_canary.sweep_step_main, the live-registry binding test waits on a missing canary alone, and session start lists no pending review; they return once the marker leaves the drydock level, the sweep's first run being the first full gz check since gz mx exit re-runs only the change scope (GHI #1271). Second, asked why the drydock has run so long, the operator chose fewer stops and a narrower exit, then reviewed the exit one item at a time: only item 1 (context budgets) leaves; items 2, 5 (scoped to steps 1 to 6), 6 (plan only), 7 (already met, RP-0009 closed 2026-10-29), step 7 (the OBPI system's retirement) and item 9's ADR inventory stay; ASRs are catalog REQs marked significant naming their deciding ADR in a field, built with step 1's REQ. All recorded in the contract's § Rulings of 2026-12-17 at b77b651e0, pushed by this handoff's sync. Nothing of the outcome identity build has started.

## Important Context

Lever A binds from 2026-12-17: the session settles what canon or the code already answers and batches the operator's real decisions per task; one independent review per task stays. The operator asks to review scope questions one at a time (verbatim: "one at a time, review these with me one at a tie"). The contract's 2026-12-17 section says RP-0007's lines graded blocks-return-to-service are regraded due by civil rule's first context cut; that edit to § List of discrepancies is NOT yet made. CI has been red since before 2026-12-16 on six unit tests: four tracked (GHI #1444, #1445, #1447, #1448), two untracked (the doc-code-citations repo test and the one-home-terms vocabulary test). The canary sweep no longer costs CI time while the drydock is open. gz mx exit's re-run is the change scope (GHI #1271), so canaries and the full unit tier first return in the first full gz check after the exit. The canary binding check still reports GHI #1448's three stale catalog bindings, which only the operator's re-review rebinds.

## Decisions Made

- [operator-ruled] Renew the MX lease (verbatim: "renew lease").
- [operator-ruled] Turn the guard canaries off for the drydock, all three parts: the sweep, the canary owed by the exit, the review list (verbatim: "disable canaries during dry dock - they grind", then "A").
- [operator-ruled] Push the canary commits and ledger line (verbatim: "yes").
- [operator-ruled] Shorten the drydock with fewer stops and a narrower exit (verbatim: "C").
- [operator-ruled] Review the narrowed exit item by item instead of taking the draft (verbatim: "no, we need to review some of those - they are connected to the main work").
- [operator-ruled] Move context budgets out of the drydock (verbatim: "move context budgets out of the drydock").
- [operator-ruled] Keep the identity resolver inside the drydock (verbatim: "keep the identity resolver inside the drydock").
- [operator-ruled] Keep contradicted canon inside, scoped to steps 1 to 6 (verbatim: "keep contradicted canon inside, scoped to steps 1 to 6. yes we need to retire contradicted canon, it is part of the work.").
- [operator-ruled] Keep the in-flight work plan inside the drydock (verbatim: "keep the in-flight work plan inside the drydock").
- [operator-ruled] Keep the Astral toolchain inside and close it (verbatim: "keep it and close it immediately - it is silly to just keep it lingering."); RP-0009 was already closed.
- [operator-ruled] Keep the OBPI system's retirement inside the drydock (verbatim: "yes, it is VITAL to retire that conflicting system, it is the whole point of focusing on the replacement ALM framework").
- [operator-ruled] Keep the ADR reconciliation list inside and use ADRs and ASRs properly (verbatim: "keep the ADR reconciliation list inside the drydock. Permit gzkit proper use of ASRs and ADRs.").
- [operator-ruled] ASRs as catalog REQs marked significant, naming the deciding ADR in a field, built with step 1's REQ (verbatim: "you said it would be easy because we are doing thid work anyway").
- [operator-ruled] Write a fresh handoff and sync (verbatim: "fresh handoff and git sync").
- [agent-chose] Moved the canary switch out of sweep_main into a wrapper so the guard-canary-sweep canary's binding held, after review.
- [agent-chose] Recorded only item 1 as leaving the exit and left the other packages' closing requirement as an open question rather than deciding it.

## Immediate Next Steps

1. Regrade RP-0007's blocks-return-to-service lines in the contract's § List of discrepancies to due by civil rule's first context cut, RP-0007 their holder, as the 2026-12-17 section already states; one commit.
2. Review with the operator, one at a time, which repair packages carrying none of the kept exit items must still close before exit (RP-0010, RP-0013, RP-0015 among them).
3. Build the outcome identity task's first part, test-first: the outcome record's OUT- id, source {door, record}, modules and specification path; one commit with Task: TASK-rp11-outcome-identity, then an independent review.
4. Then naming outcomes by OUT- id, then the ledger side (lifecycle per § 13.6, outcome_specification_approved), then the catalog REQ with its ASR mark and decided_by field, then gz catalog admit and gz catalog capability.

## Pending Work / Open Loops

- RP-0007's blocking-line regrade is recorded as ruled but not yet applied to § List of discrepancies.
- Which non-kept repair packages must close before exit is unreviewed.
- GHI #1448: three stale catalog canaries await the operator's re-review; GHI #1446: the one-home-terms claims have no canary, unbooked as a discrepancy line because no open order owns them.
- Two CI failures have no GHI: the doc-code-citations repo test and the one-home-terms vocabulary test; file them through ghi-author if the operator wants.
- The requirements-catalog-parentage canary is unreviewed; the review list is silent while the drydock holds canaries off.
- docs/governance/work-structure-draft.md stays untracked.

## Verification Checklist

uv run gz handoff resume prints this position. git rev-list --left-right --count origin/main...HEAD prints 0 0 after this handoff's sync. uv run python -c "import sys; sys.path[:0]=['src','.']; from gzkit.guard_canary import sweep_step_main; raise SystemExit(sweep_step_main())" prints the safe-mode off line and exits 0. uv run -m unittest tests.governance.test_guard_canaries tests.scripts.test_session_orientation runs 181 tests with one failure, GHI #1448's stale bindings. The contract's § Rulings of 2026-12-17 holds the exit review and the ASR ruling. GZKIT_MX_FULL_STRENGTH=1 uv run gz validate --astral-discipline passes.

## Evidence / Artifacts

- `src/gzkit/guard_canary.py`
- `scripts/session_orientation.py`
- `tests/governance/test_guard_canaries.py`
- `tests/scripts/test_session_orientation.py`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`
- `docs/user/manpages/check.md`
- `docs/governance/governance_runbook.md`
- `docs/user/runbook.md`
- `.gzkit/skills/gz-check/SKILL.md`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-17T10:52:34+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3204 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
