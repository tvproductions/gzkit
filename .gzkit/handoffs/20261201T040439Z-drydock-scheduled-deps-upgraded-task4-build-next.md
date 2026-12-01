---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-01T04:04:39Z'
agent: claude-code
session_id: b0ee68c5-a16e-4beb-b8cb-946222009188
continues_from: .gzkit/handoffs/20261130T105441Z-rp12-o6-task4-inspection-method-funded-ruling-glossary-schedule-next.md
---

## The Picture

### Tactical

Every piece of work booked last session now has a place in the drydock. Canon already placed most of it (RP-12 rulings 266 and 267, RP-13 ruling 12, inspection-method rows 1 and 4); the operator placed the rest today, one item at a time. Two commits landed: the inspection-method record's row 3 amended (ff8076436) and the dependency upgrade (ce43af104: coverage 7.18.0, ty 0.0.115, gz check --full passed, 14885 tests OK). The status board was rewritten from the verified picture. Next: RP-12 O6 task 4's build, which canon already defines: the red-witness and final-inspection points on the order record, the pair runner on gz arb red --commit's hunk reversion, and the declared control with its point id.

### Operational

Out of service 41 days; 17 of 70 open discrepancy lines block return to service, unchanged. RP-12 stays the critical path: O6 task 4 (build), then task 5 with GHI #1420 folded in, O6's close and Gate 5; then O7; then the glossary's-home R&D run; then O8, which carries GHI #1421 and decides whether its term witness widens to all of canon; then O9. O1 to O9 each owe a final inspection by RP-12's return to service. At the drydock's close: the dock-trial repair package, then the inspection-at-civil-rule R&D run, then the sea trial. The scheduled dependency-currency job should read green from the next nightly run.

### Strategic

Did not move since handoff 20261130T105441Z: the road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock, whose exit needs the dock trial and then the sea trial. What changed is that the lexicon question now has a place: the glossary's-home R&D run sits before RP-12 O8, so O8's term witness and the GHI #1421 sweep read a ruled glossary, and the definition of the word ruling is settled there.

## Current State Summary

Resumed 20261130T105441Z on the operator's "do those steps" (booked with gz handoff decide). Verified at resume: origin/main 0 ahead 0 behind; CI green on d41b9a211 (no CI run recorded for 41caba05b, the handoff-only sync); mx-session lock active; no tags issued, no work package in flight; GHIs #1420 and #1421 open; rulings 266 and 267 and the contract's Rulings of 2026-11-30 present. Step 1: the status board's picture, facts and orders datasets were rewritten from the verified record and re-uploaded (the page was not open, so its check did not run). Step 2 and 3: the schedule was put item by item; canon placed items (a) to (f), the operator placed GHI #1421, the two follow-on R&D runs, the row 3 amendment and GHI #1420. Step 4: the dependency-currency chore was run through gz-deps-upgrade (ce43af104) and GHI #1420 was placed in O6 task 5.

## Important Context

Drydock open; slow alarms off, yet the deps upgrade ran gz check --full and the ARB unittest step by the precedent of cb59fe751. Task trailers: task 4's work keeps TASK-rp12-o6-task4-final-inspection-red-witness; the deps commit used TASK-deps-ty-0-0-115 as cb59fe751 did. ty 0.0.115 ships three default-off rules not yet strict (missing-type-argument 63, unsound-assignment 67, unsound-return 262 findings), tracked by GHI #1332; they were not turned on. pre-commit autoupdate again proposed the gitleaks v8.30.1 to v8.30.0 downgrade; it was refused. The status board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) datasets picture, facts and orders now point at blobs uploaded 2026-11-30 23:58 UTC. Terms: use only the ruled strata terms; coin no replacement for the word ruling before the glossary's-home run. The placements below are recorded only in this handoff; GHIs #1420 and #1421 carry no comment about their placement yet.

## Decisions Made

- [operator-ruled] Work the resumed handoff's advised steps (verbatim: "do those steps").
- [operator-ruled] GHI #1421, the retired-term residue sweep, is carried by RP-12 O8 (by selection: "RP-12 O8 (Recommended)").
- [operator-ruled] The glossary's-home R&D run is scheduled after O7 and before O8 opens (by selection: "Before O8 opens (Rec.)").
- [operator-ruled] The inspection-at-civil-rule R&D run is scheduled after the dock-trial package and before the sea trial (by selection: "Before the sea trial (Rec.)").
- [operator-ruled] Amend row 3 of the inspection-method record now (by selection: "Amend now (Rec.)").
- [operator-ruled] Run the dependency-currency upgrade now, before task 4 (by selection: "Now, before task 4 (Rec.)").
- [operator-ruled] GHI #1420 is fixed in RP-12 O6 task 5 (by selection: "RP-12 O6 task 5 (Rec.)").
- [operator-ruled] Write a fresh handoff and git-sync (by selection: "Handoff + git-sync (Rec.)").
- [agent-chose] The ty rules ty 0.0.115 ships default-off stay off, their 392 findings left to GHI #1332, per gz-deps-upgrade's risk note (track the repair that outgrows the pass and land the upgrade).

## Immediate Next Steps

1. Present the computed position and the picture, and review the status board with the operator.
2. Put RP-12 O6 task 4's build to the operator: the red-witness point and the final-inspection point on the order record, the pair runner on gz arb red --commit's hunk reversion with its receipts, and the declared control with its point id (rulings 266 and 267), opening with the build's held details (how the freeze names a declared control, and that control's point id).
3. Read CI on this session's pushed head and the next nightly dependency-currency run (gh run list --branch main --limit 5).
4. Offer to record each GHI placement on its issue (#1420 to O6 task 5, #1421 to O8), each as its own act.

## Pending Work / Open Loops

Scheduled, in order: RP-12 O6 task 4's build; O6 task 5 with GHI #1420, O6's close and Gate 5; O7; the glossary's-home R&D run, owing the word ruling its glossary-level definition; O8 with GHI #1421 and its term-witness widening decision; O9; O1 to O9's final inspections by RP-12's return to service; RP-13 ruling 12's F4 enumerator within RP-13; at the drydock's close the dock-trial repair package, then the inspection-at-civil-rule R&D run, then the sea trial. Carried: GHI #1332, the default-off ty rules (392 findings at 0.0.115); two functions over the lizard block band (insight 2026-11-29T22:02Z); c49fdfa58 closed task 3 without its own independent review; the mkdocs INFO about governance/arb-middleware.md's anchor #attestation--worked-example, untracked; nine guard canaries await review; 38 chores overdue.

## Verification Checklist

uv run gz handoff resume; git log --oneline 41caba05b..HEAD; git rev-list --left-right --count origin/main...HEAD; uv run python .gzkit/chores/dependency-currency/check_currency.py --currency; gh run list --branch main --limit 5; uv run gz obpi lock list; uv run gz wp tag show --all; uv run gz wp runs; gh issue view 1420 --json state; gh issue view 1421 --json state; gh issue view 1332 --json state; grep -n 'Amended 2026-11-30' docs/rnd/inspection-method.md.

## Evidence / Artifacts

The row 3 amendment in `docs/rnd/inspection-method.md` (ff8076436); the upgrade in `pyproject.toml` and `uv.lock` (ce43af104); the unittest receipt `artifacts/receipts/arb-step-unittest-5fec3b8df08747079814cf163aa708a4.json`; RP-12 rulings 266 and 267 in `docs/governance/harbor-ro12-contractor-kit.md`; RP-13 ruling 12 in `docs/governance/harbor-ro13-mode-contract.md`; the currency criterion `.gzkit/chores/dependency-currency/check_currency.py`.

## Settled Rulings

2803 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
