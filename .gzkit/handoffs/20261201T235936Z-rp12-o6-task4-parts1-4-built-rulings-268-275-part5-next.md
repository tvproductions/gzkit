---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-01T23:59:36Z'
agent: claude-code
session_id: b0ee68c5-a16e-4beb-b8cb-946222009188
continues_from: .gzkit/handoffs/20261201T042304Z-drydock-scheduled-synced-task4-build-next.md
---

## The Picture

### Tactical

RP-12 O6 task 4's build is four parts in of six. The operator ruled the build's held details one at a time as rulings 268 to 275, each booked on RP-12's page. Part 1 (b9ba17e79): the freeze declares untagged controls with --declare <kind>:<name> and the point grammar takes red and final. Part 2 (1f6ca5173): cleared validator, check or hook tags and declared controls owe red-witness points, which gate acceptance. Part 3 (97274e1cd): <ORD-id>/final gates every Gate 5 but a pause. Part 4 (439a398b9): gz arb pair runs a code control's red-green pair, and gz wp inspect --pair-receipt takes its receipt. The full suite passed after each part, 14922 tests OK at the end. Next: part 5, the Mode Contract Accepted check under ruling 275.

### Operational

Out of service 41 days; 17 of 70 open discrepancy lines block return to service, unchanged. RP-12 is the critical path: O6 at task 4, parts 5 (the Accepted check) and 6 (docs, most of which landed with parts 1 to 4) left, then task 4's spec and quality reviews, then task 5 with GHI #1420, O6's close and Gate 5. The schedule booked last session stands: O7; the glossary's-home R&D run; O8 with GHI #1421; O9; O1 to O9's final inspections; at the drydock's close the dock-trial package, the civil-rule R&D run, the sea trial. The mx-session lease was renewed this session for 24 hours.

### Strategic

Did not move since handoff 20261130T105441Z: the road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock, whose exit needs the dock trial and then the sea trial. What moved is that the inspection method now has working machinery: red points, the final point and the pair runner, which the dock trial will rerun over every control altered in the drydock.

## Current State Summary

Resumed 20261201T042304Z on the operator's "yes" (booked). Renewed the mx-session lease through gz-mx. Put task 4's build to the operator; the held details and design choices were ruled one at a time and booked as RP-12 rulings 268 to 275 (25eab8f17, b0924df9d, f9d030030, 00fad14e3, 7d2131b60). Built and committed parts 1 to 4 (b9ba17e79, 1f6ca5173, 97274e1cd, 439a398b9), each with its manpages re-captured on real output, the gz-wp skill (0.39.3) and gz-arb skill (1.5.0) updated and synced, and the full unit suite run after each part (14922 tests OK at the end). 10467e2a5 repaired ruling 272's unlanded verb with a command-shape skip, removed when gz arb pair landed. Running gz arb pair on part 2's own commit read undriven: eight hunks survive reversion against its own tests; recorded as a defect insight (2026-12-01T23:42:40Z). 10 commits were unpushed before this handoff's git-sync.

## Important Context

Drydock open; task 4's commits carry Task: TASK-rp12-o6-task4-final-inspection-red-witness. RP-12's own orders are not on the ledger (ruling 165), so the kit's controls have no red point yet; ruling 275 has each Mode Contract row name its red point on the dock-trial order once opened, every Accepted cell reading not yet until then. Fixtures that close an order sign its final point through tests/mx/inspected.py sign_final, as they sign hanging points for commencement. A red point is inspected while commenced; the final once accepted; a stopped order's points in any state (ruling 250). gz arb pair checks only that the point is a red point; the QAI checks that the commit restores that control. A skill's or rule's red point waits on RP-13's self-test receipt (ruling 270). The red_witness module gained run_tests_on_tree so the pair's green run shares the red witness's test-run bound; new module-level policy constants are refused by the config fence and private cross-package imports by the import-boundary ratchet. The gz-wp skill body sits at its 300-line ceiling; compress before adding. Coin no replacement for the word ruling before the glossary's-home run.

## Decisions Made

- [operator-ruled] Proceed with the resumed handoff's steps (verbatim: "yes").
- [operator-ruled] A declared control is named by its surface, its point <ORD-id>/red/<kind>:<name> (by selection: "By surface (Rec.)"), RP-12 ruling 268.
- [operator-ruled] A declared control is of five kinds, validator, check, hook, skill, rule (by selection: "Five kinds (Rec.)"), ruling 269.
- [operator-ruled] Task 4's pair runner covers code controls; skill and rule points wait on RP-13 (by selection: "Code now, model later (Rec.)"), ruling 270.
- [operator-ruled] The final inspection is <ORD-id>/final and gates the order's close (by selection: "<ORD-id>/final, gates close (Rec.)"), ruling 271.
- [operator-ruled] Start the build on the six-part cut (by selection: "Start the build (Rec.)").
- [operator-ruled] The pair runs under gz arb pair (by selection: "gz arb pair (Rec.)"), ruling 272.
- [operator-ruled] The final point gates every Gate 5 decision but a pause, on a frozen order (by selection: "All but pause (Rec.)"), ruling 273.
- [operator-ruled] A pair is two receipted runs and one pair receipt (by selection: "Two runs, one pair (Rec.)"), ruling 274.
- [operator-ruled] Each Mode Contract row names its red point and a check derives Accepted (by selection: "Point column + check (Rec.)"), ruling 275.
- [operator-ruled] Write a handoff and git-sync before part 5 (by selection: "Handoff + git-sync (Rec.)").
- [agent-chose] Red points are owed points and gate acceptance, inspected while commenced: ruling 14 ("an order read ready only with an (I) review at every fixed point") and ruling 243 already rule it, so it was not put as a question.
- [agent-chose] The part 2 undriven finding was carried to task 4's reviews as an insight, not repaired inside part 4.

## Immediate Next Steps

1. Present the computed position and the picture, and review the status board with the operator.
2. Build task 4's part 5 under ruling 275: a point column in RP-12's Mode Contract table and a validator scope that derives each Accepted cell from the named red point's signed review on the ledger, refusing a disagreeing cell, reachable from gz check, with its manpage and runbook coupling.
3. Close part 6: confirm every doc surface parts 1 to 5 touched names the red and final points and gz arb pair, then run task 4's spec and quality reviews, carrying the part 2 undriven insight and a gz arb pair run over parts 1 to 4's commits.
4. Read CI on this handoff's sync (gh run list --branch main --limit 5) and the next nightly dependency-currency run.
5. Offer to record each GHI placement on its issue (#1420 to O6 task 5, #1421 to O8), each as its own act.

## Pending Work / Open Loops

Task 4: part 5 (ruling 275's Accepted check), part 6 (docs confirm), the spec and quality reviews, and the part 2 undriven hunks (insight 2026-12-01T23:42:40Z). Then O6 task 5 with GHI #1420, O6's close and Gate 5; O7; the glossary's-home R&D run, owing the word ruling its glossary-level definition; O8 with GHI #1421 and its term-witness widening decision; O9; O1 to O9's final inspections by RP-12's return to service; RP-13 ruling 12's F4 enumerator within RP-13; at the drydock's close the dock-trial repair package, the inspection-at-civil-rule R&D run, the sea trial. Carried: GHI #1332, the default-off ty rules (392 findings at 0.0.115); two functions over the lizard block band (insight 2026-11-29T22:02Z); c49fdfa58 closed task 3 without its own independent review; the mkdocs INFO about governance/arb-middleware.md's anchor, untracked; nine guard canaries await review; 38 chores overdue.

## Verification Checklist

uv run gz handoff resume; git log --oneline 66edefbe2..HEAD; git rev-list --left-right --count origin/main...HEAD; grep -n '^27[0-5]\. ' docs/governance/harbor-ro12-contractor-kit.md; uv run gz arb pair --help; uv run gz wp inspect --help; uv run gz wp order freeze --help; uv run python -m unittest tests.test_inspection tests.test_order_ledger tests.test_pair_reporter tests.commands.test_wp_order; uv run gz obpi lock list; gh run list --branch main --limit 5.

## Evidence / Artifacts

Rulings 268 to 275 in `docs/governance/harbor-ro12-contractor-kit.md`; the pair runner `src/gzkit/arb/pair_reporter.py` and its schema `data/schemas/arb_pair_receipt.schema.json`; the points `src/gzkit/mx/inspection_points.py` and the inspection writer `src/gzkit/mx/inspection.py`; the close gate in `src/gzkit/order_ledger.py`; the manpages `docs/user/manpages/arb-pair.md`, `docs/user/manpages/wp-order-freeze.md`, `docs/user/manpages/wp-inspect.md` and `docs/user/manpages/wp-order-close.md`; the tests `tests/test_pair_reporter.py` and `tests/test_inspection.py`; the fixture helper `tests/mx/inspected.py`; the insight in `.gzkit/insights/agent-insights.jsonl`.

## Settled Rulings

2815 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
