---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-02T10:59:40Z'
agent: claude-code
session_id: 1bfa9292-85c1-4c07-a555-3eb317115424
continues_from: .gzkit/handoffs/20261202T082943Z-rp12-o6-task4-repair-round1-landed-part5-review-fail-dock-trial-ruling-next.md
---

## The Picture

### Tactical

RP-12 O6 task 4 is closed (af8ea168b): parts 5 and 6, five repair rounds and their confirming reviews, ruling 276 putting the dock-trial order's identity in data, the leftover notes recorded as (O) limitations on two Mode Contract rows. Two defects were routed: GHI #1422 (a test reaching a witness on the live tree recursed without bound) and gzkit's expectation of gz-mutation-witness's process-group stop, passed to that project's own tracker. #1422's fix landed (f03e3af96) and bounds nesting by depth, but its review did not confirm it: the issue's contract says a witness never re-witnesses the live repository. Next: the operator's ruling, A meet the contract as written or B amend it to the depth bound, then the repair.

### Operational

42 days out of service; 17 of 70 open discrepancy lines block return to service, unchanged. RP-12 stays the critical path: O6 is at task 5 of 5 (the close, with GHI #1420), then O6's close and Gate 5, O7, the glossary's-home R&D run, O8 with GHI #1421, O9 and O1 to O9's final inspections; at the drydock's close the dock trial, the civil-rule R&D run, the sea trial. GHI #1422 is off the critical path but guards every dock-trial rerun of red-green pairs, so its bound should hold before the dock trial.

### Strategic

The road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock. What moved: the inspection method's machinery is whole and reviewed (red points, the final point, the pair runner, the Mode Contract's derived Accepted column), and the dock-trial order it will be read on is named in data, so the dock trial has its instruments; making the witnesses that the dock trial reruns safe to nest (GHI #1422) is the last piece of that footing.

## Current State Summary

Resumed 20261202T082943Z on the operator's "b" (booked with gz handoff decide). Ruling 276 recorded and built (9656cc8bc): data/dock_trial_order.json names the dock-trial order, null until it opens, and gz validate --mode-contract-accepted refuses a point while it is null or on another order. Task 4 repair round 2 (b43403a4b table read as Markdown, 09c8ee802 pair receipt green run whole or not at all, be3534e52 the backslash test runs on Windows), reviews, round 3 (64e0a1994, 3b213c684), confirming reviews, round 4 (40e414ef3, 90e21c081), round 5 (57586ea5a); task 4 closed on the operator's "a" (af8ea168b). Status board refreshed 10:30 UTC. GHI #1422 filed; gzkit's expectation posted on the provider's own tracker; #1422's fix f03e3af96 landed, its red run bounded but undriven, its review NOT CONFIRMED and posted on the issue. Full unit tier 15,005 OK after the fix; gz validate 33 scopes pass. All pushed before this handoff except f03e3af96, which this handoff's sync pushes.

## Important Context

Drydock open; every act one commit with its Task: trailer; task 4's work used TASK-rp12-o6-task4-final-inspection-red-witness, #1422's TASK-witness-nesting-bound-#1422. The witness bound in f03e3af96: GZKIT_WITNESS_TREES carries one entry per witness above a run, set by base_tree_worktree and run_canaries through red_witness.witnessing; refuse_nested_witness refuses when two are inherited; only an ancestor's marker counts, so gz check's sibling threads are not nested. Known defects in it, all on #1422: test_a_test_reaching_the_witness_on_its_own_tree_is_bounded is not hermetic (fails one witness deep; reproduce with GZKIT_WITNESS_TREES=$PWD uv run -m unittest tests.test_commit_witness), acceptance_execution is outside the bound, fidelity swallows the refusal as RuntimeError, four __all__ entries survive the red run. That end-to-end test carries a NEST_FUSE so it cannot run away under a red run. The operator's 2026-11-22 ruling stands: gzkit does not manage gz-mutation-witness's backlog; gzkit's records cite no provider issue numbers. Shift turnover read this session: gz wp tag show --all printed 'No tag has been issued.', gz wp runs 'No work package is in flight.', the mx-session lock active (renewed 05:25 UTC, 24 hours). Eleven guard canaries await operator review, mode-contract-accepted among them at its new binding.

## Decisions Made

- [operator-ruled] The dock-trial order's identity is fixed in data, empty until that order opens, recorded as RP-12 ruling 276 (verbatim: "b").
- [operator-ruled] Build the rest of task 4's repair round 2 now (verbatim: "build the rest of round 2 now").
- [operator-ruled] Dispatch fresh spec and quality reviews of part 5 and round 2 (verbatim: "dispatch the reviews").
- [operator-ruled] Build repair round 3 for the reviews' should-fixes and notes, then confirming reviews (verbatim: "yes").
- [operator-ruled] Build repair round 4 for the confirming reviews' findings (verbatim: "build that as repair round 4").
- [operator-ruled] Dispatch confirming reviews of round 4 (verbatim: "dispatch the reviews").
- [operator-ruled] Round 5: the pair command driven end to end and the red-id guard (verbatim: "make that round 5").
- [operator-ruled] Close task 4, its notes recorded as (O) limitations on two Mode Contract rows (verbatim: "a").
- [operator-ruled] Rewrite the status board and read CI next (verbatim: "a").
- [operator-ruled] File the two defects through ghi-author (verbatim: "A").
- [operator-ruled] Pass gzkit's expectation to gz-mutation-witness in its own tracker (verbatim: "A").
- [operator-ruled] Fix GHI #1422 now as a direct fix (verbatim: "A").
- [operator-ruled] Write a fresh handoff and git-sync (verbatim: "create fresh handoff and git sync").
- [agent-chose] The provider message went as a comment on its open issue covering the stop rather than a new issue, by ghi-author's Step 0 rule; the operator had said open an issue.
- [agent-chose] #1422's bound was built by depth (refused two witnesses deep) so test_guard_canaries' self-sweeps keep working inside red runs; the review found this narrows the contract, now put to the operator.

## Immediate Next Steps

1. Put the pending ruling on GHI #1422: A, meet the contract as written (refuse a witness of a repository or tree already witnessed above, keep the depth bound as a backstop, move test_guard_canaries' live self-sweeps onto a temporary copy, bring acceptance_execution inside); B, amend the contract to the depth bound.
2. Build #1422's repair on that ruling, with the end-to-end test made hermetic (clear GZKIT_WITNESS_TREES first), acceptance_execution bounded, fidelity keeping the refusal's prose, a check for runners passing their own env=, and a decision on the four surviving __all__ entries; rerun uv run gz arb red --commit on the repair and get its review confirmed before closing.
3. Open RP-12 O6 task 5, the close, with GHI #1420, then O6's close and its Gate 5.
4. Read CI on the pushes after be3534e52 (gh run list --branch main --limit 6); full-strength-report fails as before and reports without failing the run.
5. Offer the eleven guard canary reviews to the operator (uv run gz canary review).

## Pending Work / Open Loops

GHI #1422 is resolved (f03e3af96) and open: review NOT CONFIRMED, operator ruling A or B pending, repair after it. O6 task 5 with GHI #1420, O6's close and Gate 5, then O7, the glossary's-home R&D run, O8 with GHI #1421, O9 and the final inspections. Task 4's (O) limitations stand on the Mode Contract rows The red-green pair and The Accepted column's check. GHI #1332 tracks seven ty strictness items. The provider's process-group stop expectation sits on its own tracker; once #1422's bound is confirmed, rerun uv run gz arb pair --commit 439a398b9 on its red point and report whether the recursion was the whole cause. Eleven canaries await operator review. The gz-deps-upgrade scan-record insight and the gz chores run trailing-whitespace insight remain open.

## Verification Checklist

uv run gz handoff resume; git rev-list --left-right --count origin/main...HEAD; gh issue view 1422 --json state,comments; uv run -m unittest tests.test_commit_witness.TestNestedWitnessIsRefused tests.governance.test_guard_canaries.TestACanaryRunIsNeverNested; GZKIT_WITNESS_TREES=$PWD uv run -m unittest tests.test_commit_witness (expect 1 failure until the repair); uv run unittest-parallel -t . -s tests --buffer (expect about 15005 OK); uv run gz validate --mode-contract-accepted; gh run list --branch main --limit 6; uv run gz wp tag show --all; uv run gz wp runs; uv run gz obpi lock list.

## Evidence / Artifacts

Ruling 276 and task 4: `data/dock_trial_order.json`, `src/gzkit/governance/trust_audits/mode_contract_accepted.py`, `tests/governance/test_audit_mode_contract_accepted.py`, `src/gzkit/governance/trust_audits/_qc_negative_controls.py`, `src/gzkit/arb/pair_reporter.py`, `tests/test_pair_reporter.py`, `data/schemas/arb_pair_receipt.schema.json`, `tests/commands/test_tag_surfaces.py`, `docs/governance/harbor-ro12-contractor-kit.md`, `docs/user/manpages/validate.md`, `docs/user/manpages/arb-pair.md`. GHI #1422: `src/gzkit/red_witness.py`, `src/gzkit/red_witness_errors.py`, `src/gzkit/guard_canary.py`, `tests/test_commit_witness.py`, `tests/governance/test_guard_canaries.py`, `docs/user/manpages/arb-red.md`, `artifacts/receipts/arb-red-commit-f03e3af96420-a2cd2bfa235f4a4da8bae5c9743b367a.json`.

## Settled Rulings

2838 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
