---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-01T04:23:04Z'
agent: claude-code
session_id: b0ee68c5-a16e-4beb-b8cb-946222009188
continues_from: .gzkit/handoffs/20261201T040439Z-drydock-scheduled-deps-upgraded-task4-build-next.md
---

## The Picture

### Tactical

This session placed every booked item in the drydock and landed two commits: the inspection-method record's row 3 amended (ff8076436) and the dependency upgrade (ce43af104: coverage 7.18.0, ty 0.0.115, gz check --full passed, 14885 tests OK). The predecessor handoff and both commits are pushed (031569ad4); CI on 031569ad4 was in progress at writing. Next: RP-12 O6 task 4's build, which canon already defines: the red-witness and final-inspection points on the order record, the pair runner on gz arb red --commit's hunk reversion, and the declared control with its point id (rulings 266 and 267).

### Operational

Did not move since handoff 20261201T040439Z, which set the order: O6 task 4 (build), task 5 with GHI #1420, O6's close and Gate 5; O7; the glossary's-home R&D run; O8 with GHI #1421; O9; O1 to O9's final inspections by RP-12's return to service; at the drydock's close the dock-trial package, the inspection-at-civil-rule R&D run, then the sea trial. Out of service 41 days; 17 of 70 open discrepancy lines block return to service.

### Strategic

Did not move since handoff 20261130T105441Z: the road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock, whose exit needs the dock trial and then the sea trial. The lexicon question has a place in the schedule: the glossary's-home R&D run before RP-12 O8.

## Current State Summary

Same session as handoff 20261201T040439Z, which recorded the schedule and the dependency upgrade. After it was written, git-sync pushed it with ff8076436 and ce43af104 (031569ad4; origin/main 0 ahead 0 behind). The operator then asked for a fresh handoff and another git-sync; this handoff refreshes the predecessor with the pushed state. CI at writing: Dependency Graph green on 031569ad4, CI in progress; d41b9a211 green.

## Important Context

Drydock open. Task 4's work keeps the trailer TASK-rp12-o6-task4-final-inspection-red-witness. The schedule placements are recorded as operator rulings in handoff 20261201T040439Z and carried forward from there; GHIs #1420 and #1421 carry no comment about their placement yet. ty 0.0.115's three default-off rules (392 findings) stay off, tracked by GHI #1332. The status board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) was rewritten this session; the page was not open, so its check has not run on the new data. Coin no replacement for the word ruling before the glossary's-home run.

## Decisions Made

- [operator-ruled] Write a fresh handoff and git-sync again (verbatim: "write fresh handoff and git sync").

## Immediate Next Steps

1. Present the computed position and the picture, and review the status board with the operator.
2. Read CI on 031569ad4 and on this handoff's sync, and the next nightly dependency-currency run (gh run list --branch main --limit 5).
3. Put RP-12 O6 task 4's build to the operator: the red-witness point and the final-inspection point on the order record, the pair runner on gz arb red --commit's hunk reversion with its receipts, and the declared control with its point id (rulings 266 and 267), opening with the build's held details (how the freeze names a declared control, and that control's point id).
4. Offer to record each GHI placement on its issue (#1420 to O6 task 5, #1421 to O8), each as its own act.

## Pending Work / Open Loops

Scheduled, in order: RP-12 O6 task 4's build; O6 task 5 with GHI #1420, O6's close and Gate 5; O7; the glossary's-home R&D run, owing the word ruling its glossary-level definition; O8 with GHI #1421 and its term-witness widening decision; O9; O1 to O9's final inspections by RP-12's return to service; RP-13 ruling 12's F4 enumerator within RP-13; at the drydock's close the dock-trial repair package, then the inspection-at-civil-rule R&D run, then the sea trial. Carried: GHI #1332, the default-off ty rules (392 findings at 0.0.115); two functions over the lizard block band (insight 2026-11-29T22:02Z); c49fdfa58 closed task 3 without its own independent review; the mkdocs INFO about governance/arb-middleware.md's anchor #attestation--worked-example, untracked; nine guard canaries await review; 38 chores overdue.

## Verification Checklist

uv run gz handoff resume; git log --oneline 41caba05b..HEAD; git rev-list --left-right --count origin/main...HEAD; gh run list --branch main --limit 5; uv run python .gzkit/chores/dependency-currency/check_currency.py --currency; uv run gz obpi lock list; uv run gz wp tag show --all; uv run gz wp runs; gh issue view 1420 --json state; gh issue view 1421 --json state.

## Evidence / Artifacts

The predecessor handoff `.gzkit/handoffs/20261201T040439Z-drydock-scheduled-deps-upgraded-task4-build-next.md` (the schedule rulings); the row 3 amendment in `docs/rnd/inspection-method.md` (ff8076436); the upgrade in `pyproject.toml` and `uv.lock` (ce43af104); the unittest receipt `artifacts/receipts/arb-step-unittest-5fec3b8df08747079814cf163aa708a4.json`; RP-12 rulings 266 and 267 in `docs/governance/harbor-ro12-contractor-kit.md`.

## Settled Rulings

2804 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
