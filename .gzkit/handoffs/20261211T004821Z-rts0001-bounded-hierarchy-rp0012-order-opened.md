---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-11T00:48:21Z'
agent: claude-code
continues_from: .gzkit/handoffs/20261210T103926Z-act4-rts-record-landed-rts0001-bound-act5-next.md
---

## The Picture

### Tactical

Now: RP-0012 is initiated and carries GHI #1441 (no close path for landed work) and #1442 (gz wp change ignores the held-package baseline); REQ-0001-landed-work-close is written; no order is open and no code is written. Next, on the operator's ruling: fix #1442 so the approved footprint change order records, then open, review, freeze and run the order for #1441.

### Operational

Under the bound ruled today, RTS-0001's sixteen repair packages hold about 95 orders, 34 done by a reading of their records, none yet an order record; 109 of 115 open contract lines block. The work now moves onto the hierarchy one package at a time: orders as records, problem reports as GHIs, closes through Gate 5. RP-0003 is the pilot, waiting on the landed-work close RP-0012's first order builds. No new prose lines or page sub-units from today.

### Strategic

1.0 is gzkit governing agent work through ruled records rather than prose; the campaign stands at 7 of 30 items, parked behind the drydock since 2026-10-20. The drydock's contract grew fourfold because its records lived in prose; this session bounded the exit and started using the order level, so progress is counted in closed orders against a fixed bound and the drydock can converge.

## Current State Summary

The operator redirected the session from the prior handoff's advised steps (never ruled on; no gz handoff decide was booked) to the session's real problem: the drydock has grown instead of converging, and the agent kept inventing ordering layers (acts, sub-acts, walk labels in live text) over the hierarchy the operator ruled. This session: (1) recorded the course-correction as an improvement insight; (2) rewrote the drydock board in plain terms against the bound (RTS-0001's sixteen repair packages, 34 of 95 orders done by a reading of each package's record, 109 of 115 open lines blocking); (3) described the ruled hierarchy from requirements-model § 13.1 and measured how it has not been used: data/catalog/orders.json holds 0 orders, no FIX store exists, 15 of 16 packages carry no GHI, closes were written on pages, construction sits in repair packages; (4) proposed moving the work onto the hierarchy, operator said start; (5) rehearsed one RP-0003 order's lifecycle in a throwaway worktree and found the tools offer no close for already-landed work; operator chose B, a landed-work close path, built as an RP-0012 repair order; (6) filed GHI #1441, initiated RP-0012 (the first package ever initiated), shrank its row from the held-package issue baseline, attached #1441, wrote REQ-0001-landed-work-close; (7) the footprint change order the operator approved was refused by a defect in gz wp change, filed as GHI #1442 and attached to RP-0012. No order is opened yet and no code is written.

## Important Context

The hierarchy (requirements-model § 13.1): epic RTS / FP; story RP / WP; order RO / WO, closing through Gate 5; action TASK, one commit. A repair order binds repair requirements (canon: FIX; the tools: repair REQ via gz wp req new), each answering one GHI the package carries. Speak only in these terms: no acts, tranches, sub-acts or walk labels in live reasoning (operator ruling 2026-12-07 against ad hoc labels; operator course-correction 2026-12-10). The drydock board artifact (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) is re-read from the record and republished at every resume, before anything else. A repair order's full lifecycle is: package initiated, GHI attached, repair REQ, gz wp order new (operator words), freeze (REQ baseline, risk note, a reviewer's receipt from someone who did not write the REQ, checking BABOK's nine criteria), commence, implementation by a booked Implementer dispatch under the order, acceptance (init, prove with a mutation spec, independent review through an ARB receipt, human review), a QAI final inspection, accept, close through Gate 5 on the operator's words. Accept refuses any changed file outside the package's sealed footprint; changed files are those in commits whose trailer is Task: TASK-rp-0012-contractor-kit-... plus the uncommitted tree; tests/ and docs/ count. The landed-work close (B) still owes an answer: whether an order closed on landed commits owes the dock-trial final inspection (inspection-method ruling, option A).

## Decisions Made

- [operator-ruled] The exit's bound is RTS-0001 as it stands, its sixteen repair packages; nothing new joins without a ruling (verbatim: "yes, RTS-0001 as it stands is the bound").
- [operator-ruled] The hierarchy as described from requirements-model § 13.1 is right; propose moving the work onto it (verbatim: "yes, propose how to move the work onto it").
- [operator-ruled] Start the proposal: no new prose lines or page sub-units from today, and the RP-0003 pilot (verbatim: "start it").
- [operator-ruled] Landed work closes by one plain path, option B: --landed commits on gz wp order close, proceed from opened only (verbatim: "B").
- [operator-ruled] Build B as an RP-0012 repair order rather than a direct GHI fix (verbatim: "probably the RP-0012 order").
- [operator-ruled] Add src/gzkit/cli/parser_wp_order.py, docs/user/manpages/wp-order-close.md, tests/test_order_ledger_landed.py and data/held_package_issue_baseline.json to RP-0012's footprint; write a handoff and git sync (verbatim: "yes, and place this into a fresh handoff and git sync").
- [agent-chose] Counted each package's orders from its record's procedure text, revisions counted as orders so they stay inside the bound; the counts are a reading until orders are records.
- [agent-chose] Rehearsed the order lifecycle in a throwaway detached worktree before writing anything to the real ledger; the worktree is removed.
- [agent-chose] One repair REQ with five criteria for #1441 rather than five REQs; the freeze reviewer may split it if it fails the singular criterion.
- [agent-chose] Filed the gz wp change defect as GHI #1442 and attached it to RP-0012 rather than fixing it in flight, since the operator asked for no inline coding.

## Immediate Next Steps

1. Re-read the drydock board's facts from the record, republish it, and review it with the operator.
2. Fix GHI #1442 (gz wp change stages the store without the held-package baseline, src/gzkit/commands/wp.py:624 and :652), on the operator's ruling of its route, then record the footprint change order with the words already given.
3. Open the order for REQ-0001-landed-work-close with gz wp order new RP-0012-contractor-kit on the operator's words.
4. Have a reviewer who did not write REQ-0001-landed-work-close check it against BABOK's nine criteria, then freeze and commence the order.
5. Book the Implementer dispatch under the order and run its acceptance to the operator's Gate 5; then close RP-0003's four landed units with the new path as the pilot.

## Pending Work / Open Loops

- GHI #1442 blocks the footprint change order; its route (a direct fix under the GHI, or an order of its own in RP-0012) is the operator's to rule.
- The dock-trial final inspection for orders closed on landed commits is unresolved (GHI #1441, known uncertainties).
- The prior handoff's steps not taken: GHI #1303's independent review and close; whether to file the three untracked pre-existing test failures as GHIs.
- Construction sitting in repair packages (RP-0004, RP-0011, RP-0012's kit, RP-0013's foundation) moves to work packages only after intake exists; the operator rules on that later.
- RP-0010 is parked inside the bound with no orders; RP-0008's first three orders are placed after the exit. Both are flagged on the board for a ruling.
- The 115 open contract lines become GHIs on their packages, or are struck by ruling, package by package (proposal move 4).

## Verification Checklist

- uv run gz handoff resume
- uv run gz validate --catalog
- uv run gz wp show RP-0012-contractor-kit
- gh issue view 1441 --json state,title and gh issue view 1442 --json state,title
- python3 -c "import json;print(len(json.load(open('data/catalog/orders.json'))['orders']))" reads 0 until the order opens
- git rev-list --left-right --count origin/main...HEAD

## Evidence / Artifacts

- `data/catalog/work_packages.json` (RP-0012 carries #1441 and #1442)
- `data/catalog/reqs.json` (REQ-0001-landed-work-close)
- `data/held_package_issue_baseline.json` (RP-0012's row removed)
- `.gzkit/insights/agent-insights.jsonl` (the operator's course-correction, 2026-12-10T10:49:39Z)
- `.gzkit/ledger.jsonl` (RP-0012 initiated)
- `docs/governance/ieee/requirements-model.md` (§ 13.1, the hierarchy)
- `src/gzkit/order_ledger.py` (the close check the order changes)
- `src/gzkit/commands/wp.py` (GHI #1442's two sites)

## Shift Turnover

Composed from the ledger as it stood at 2026-12-11T00:48:21+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3079 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
