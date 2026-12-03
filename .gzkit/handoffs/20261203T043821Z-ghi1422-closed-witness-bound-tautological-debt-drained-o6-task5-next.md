---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-03T04:38:21Z'
agent: claude-code
session_id: 80b49e4a-065c-4f0c-bee4-87a4c75fb1f3
continues_from: .gzkit/handoffs/20261202T105940Z-rp12-o6-task4-closed-ghi1422-fix-landed-review-not-confirmed-ruling-next.md
---

## The Picture

### Tactical

GHI #1422 is closed as fixed. The repair met the issue's contract as written: a witness run never starts a nested witness of the repository or tree it is already witnessing, including a red tree that is a worktree of the live repository, while a test's own temporary repository still runs; two deep is refused whatever the target. It covers every runner, the --req current-tree run included, through one context manager that refuses before it marks. Four commits (4ba9a2968, 927f25b5d, 7dd7c07c0, 938b512a4) went through two reviews that did not confirm and every later spec and quality review passed. Separately, tautological-test debt was drained from 190 to 186, under the ceiling, and the MX lease was renewed. Next: RP-12 O6 task 5, the close, with GHI #1420.

### Operational

43 days out of service; 17 of 70 open discrepancy lines block return to service, unchanged. RP-12 stays the critical path: O6 is at task 5 of 5 (the close, with GHI #1420), then O6's close and Gate 5, O7, the glossary's-home R&D run, O8 with GHI #1421, O9 and the final inspections; at the drydock's close the dock trial, the civil-rule R&D run, the sea trial. The witness bound the dock trial's red-green reruns depend on now holds (GHI #1422 closed). Tautological debt at 186 breaches again on 2026-12-09, when the ceiling falls to 185, so another drain batch is due by then.

### Strategic

No change to the strategic picture since 20261202T105940Z: the road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock. What moved: the last piece of the dock trial's footing, witnesses that are safe to nest, is in place, so the inspection machinery the dock trial reads can rerun red-green pairs without recursing.

## Current State Summary

Resumed 20261202T105940Z; the operator ruled A on GHI #1422 (booked with gz handoff decide). Repair 4ba9a2968: the marker names what each witness above a run witnesses (tree, repository by git common dir, the trees its tests run in) and refuses a witness of any of them; acceptance_execution came inside; fidelity re-raises the refusal; the nesting tests moved to tests/test_witness_nesting.py with the fixture shared from tests/commit_repo_fixtures.py, so hexagon-test findings fell 571 to 566. Its first review did not confirm (the --req current-tree baseline ran unrefused); 927f25b5d fixed it. Spec and quality reviews passed with two should-fixes on the per-process exemption f03e3af96 had added; on the operator's b, 7dd7c07c0 removed it, folded the refusal into witnessing, restored the marker exactly and compared identities as paths. Confirming reviews passed; on the operator's A, 938b512a4 stated that witnesses in one process nest and opening them concurrently on threads is unsupported. Pushed; #1422 closed with a cause-to-test table and its receipts. On the operator's do: lease renewed (gz mx renew --attestor g0), tautological debt 190 to 186 (773cecf23, four schema reads through gzkit.schemas.load_schema, chore run passing, gz check --full passing), the insight booked. Full unit tier 15,018 OK.

## Important Context

Drydock open; every act one commit with its Task: trailer; #1422's work used TASK-witness-nesting-bound-#1422, the debt batch TASK-chore-decommission-tautological-tests. The witness bound now: gzkit.red_witness.witnessing(project_root, *trees) refuses through refuse_nested_witness, then pushes one entry onto the JSON marker GZKIT_WITNESS_TREES and restores the prior value byte for byte on exit; there is no per-process exemption, so a witness this process opened counts like an ancestor's. Within one process witnesses must nest (LIFO); concurrent witnesses on threads of one process are unsupported (gz check runs the canary sweep as a subprocess, quality.py:2563). Shift turnover read this session: gz wp tag show --all printed 'No tag has been issued.', gz wp runs 'No work package is in flight.', the mx-session lock renewed this session for 24 hours. Demoted under the hangar and unchanged by this session: the sensitivity guard (OBPI-0.39.0-01 brief omits sensitivity:) and hexagon_tests (566 findings, carried by contract lines). Eleven guard canaries await operator review.

## Decisions Made

- [operator-ruled] Meet GHI #1422's closure contract as written: refuse a witness of a repository or tree already witnessed above, keep the depth bound as a backstop, move test_guard_canaries' live self-sweeps onto a temporary copy, bring acceptance_execution inside (verbatim: "A").
- [operator-ruled] Dispatch spec and quality reviews of the GHI #1422 repair (verbatim: "dispatch the reviews").
- [operator-ruled] Remove the per-process witness exemption, so a witness this process opened counts like an ancestor's (verbatim: "b").
- [operator-ruled] Dispatch confirming reviews of GHI #1422 repair round 3 (verbatim: "dispatch the reviews").
- [operator-ruled] State rather than enforce that witnesses in one process nest and concurrent ones on threads are unsupported, then push and close GHI #1422 (verbatim: "A").
- [operator-ruled] Renew the MX lease, act on the tautological debt breach, and commit the insight and ledger lines (verbatim: "do").
- [operator-ruled] Write a fresh handoff and git-sync (verbatim: "create fresh handoff and git sync").
- [agent-chose] Moved the nesting tests out of test_commit_witness, which imports gzkit.cli and was held as a hexagon test, rather than add findings to a discrepancy line.
- [agent-chose] Drained the debt by the chore rather than writing a discrepancy line, and converted only ops with a production reader (load_schema); tests whose only reader is the file itself were left, since moving a read into a helper would only hide it from the scanner.

## Immediate Next Steps

1. Open RP-12 O6 task 5, the close, with GHI #1420, then O6's close and its Gate 5.
2. Re-run uv run gz arb pair --commit 439a398b9 on its red point now that GHI #1422 [settled]'s bound holds, and report whether the recursion was the whole cause of part 4's two exit-2 runs.
3. Read CI on the pushes from 4ba9a2968 on (gh run list --branch main --limit 6).
4. Drain another tautological-test batch before 2026-12-09, when the ceiling falls to 185 (uv run python .gzkit/chores/decommission-tautological-tests/check_debt_target.py).
5. Offer the eleven guard canary reviews to the operator (uv run gz canary review).

## Pending Work / Open Loops

O6 task 5 with GHI #1420, O6's close and Gate 5, then O7, the glossary's-home R&D run, O8 with GHI #1421, O9 and the final inspections. GHI #1422 [settled]'s recorded uncertainty: whether the recursion alone caused part 4's two exit-2 pair runs (next step 2); the provider's process-group stop is that project's own work. Tautological debt 186, next breach 2026-12-09; the insight scope tautological-debt records the breach and its route. GHI #1332 tracks seven ty strictness items. Eleven canaries await operator review. The gz-deps-upgrade scan-record insight and the gz chores run trailing-whitespace insight remain open.

## Verification Checklist

uv run gz handoff resume; git rev-list --left-right --count origin/main...HEAD; gh issue view 1422 --json state,stateReason; uv run -m unittest tests.test_witness_nesting tests.governance.test_guard_canaries tests.test_acceptance_execution tests.governance.test_fidelity_committed_state; GZKIT_WITNESS_TREES=garbage uv run -m unittest tests.test_witness_nesting; uv run python .gzkit/chores/decommission-tautological-tests/check_debt_target.py (expect 186 at or under the ceiling); uv run gz obpi lock list; uv run gz wp tag show --all; uv run gz wp runs; gh run list --branch main --limit 6.

## Evidence / Artifacts

GHI #1422: `src/gzkit/red_witness.py`, `src/gzkit/red_witness_errors.py`, `src/gzkit/guard_canary.py`, `src/gzkit/acceptance_execution.py`, `src/gzkit/fidelity.py`, `tests/test_witness_nesting.py`, `tests/commit_repo_fixtures.py`, `tests/witness_marker.py`, `tests/test_commit_witness.py`, `tests/governance/test_guard_canaries.py`, `tests/test_acceptance_execution.py`, `tests/governance/test_fidelity_committed_state.py`, `docs/user/manpages/arb-red.md`, `docs/user/manpages/arb-pair.md`, `artifacts/receipts/arb-red-commit-4ba9a2968378-aa64051aba4c440cb618e85989d0d213.json`, `artifacts/receipts/arb-red-commit-927f25b5d0a8-571cc6e850214bb18de7b945c9d5ee29.json`, `artifacts/receipts/arb-red-commit-7dd7c07c0984-64397c192d1840da9fe2eef7680896c9.json`, `artifacts/receipts/arb-red-commit-938b512a450d-36d1df24782e46798ad0ea98bfb36b42.json`. Tautological debt: `tests/complexity/test_citation.py`, `tests/governance/test_invariant_coherence.py`, `data/tautological_test_baseline.json`, `.gzkit/chores/decommission-tautological-tests/proofs/CHORE-LOG.md`, `.gzkit/insights/agent-insights.jsonl`.

## Settled Rulings

2844 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
