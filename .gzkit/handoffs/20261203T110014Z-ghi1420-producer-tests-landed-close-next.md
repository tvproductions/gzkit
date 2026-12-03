---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-03T11:00:14Z'
agent: claude-code
session_id: 7f1ca5ea-e720-4bba-8ba5-da25935142bd
continues_from: .gzkit/handoffs/20261203T102811Z-rp12-o6-task5-repairs-reviewed-gate5-next.md
---

## The Picture

### Tactical

GHI #1420 is fixed, independently confirmed and now covered by tests, but not yet closed. CI on 6566304d0 passed every required job (run 47085906200). Closing #1420 under ghi-close, gz arb red graded d3a9f2138 undriven: its core ledger hunks killed, but 19 producer switches to Ledger.book survived, and nine tests compared a writer's return to its row with ts dropped, the defect written into the assertion. On the operator's A, 913a526a8 restored those comparisons, added tests/booked_ts.py and one claim/end test; each of the 21 producer sites, reverted alone under its own bytecode cache, failed its wired test. Next: post the close on #1420, read CI on the pushed head, then put O6's Gate 5.

### Operational

No change in shape since 20261203T102811Z: 43 days out of service, 17 of 70 open contract discrepancy lines blocking; RP-12 is the critical path, O6's Gate 5 next, then O7, the glossary's-home R&D run, O8 with GHI #1421, O9, the final inspections, the dock trial, the civil-rule R&D run and the sea trial. Full-strength hexagon_tests stays at 569, nothing added. The tautological-debt drain is still due before 2026-12-09. New at risk: CI wall time. A green run takes about 21 minutes, the Windows job's gz check --cross-platform step alone 19m25s, and the operator called it ridiculous; no GHI is filed yet.

### Strategic

No change since 20261203T043821Z: the road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock. O6 brings inspection into the contractor kit; the QAI persona that signs those inspections lands at O8, and O6's own QAI final inspection is owed by RP-12's return to service (ruling 267).

## Current State Summary

Resumed 20261203T102811Z; the operator ruled proceed, booked with gz handoff decide. CI run 47085906200 on 6566304d0 passed every required job; full-strength-report, report-only, read 571 errors, 569 hexagon_tests and 2 sensitivity-floor-violation. Step 2, closing GHI #1420 under ghi-close: the O6 reader's final verdict was 'GHI #1420: confirmed' while it had not re-read 51a83bed6; the task-5 spec reviewer then read 51a83bed6 and returned 'Finding 7: MET'. gz arb red: 51a83bed6 driven, d3a9f2138 undriven (19 producer hunks survived). The operator chose A, tests before the close: 913a526a8 landed them. Full unit tier 15149 tests OK (skipped 7). #1420 is still OPEN; no close comment posted.

## Important Context

Where the reviewers' words live: the prior session's transcript, 31a624aa-71e7-4879-8c13-204f3b65f7d5.jsonl under the Claude projects folder, lines 1356 (reader's final report, 'GHI #1420: confirmed', '51a83bed6, which I did not re-read') and 3526 (spec reviewer, 'Finding 7: MET', citing test_a_written_back_stamp_is_not_a_stated_ts). gz arb red --commit cannot grade 913a526a8, a test-only commit; its red witness is a scratchpad script that reverted each producer alone and ran its module with a fresh PYTHONPYCACHEPREFIX, so cite it as observed output, not a receipt. The first run without a per-mutant cache misattributed failures (GHI #963's stale .pyc), so only the second run counts. record_work_package_block is driven by tests.commands.test_wp_run's --json test, not tests.test_stop_record. Import-move hunks in d3a9f2138 (catalog_ledger lines 20 and 32-34) and ledger.py:634 carry no behavior a test can drive; name them as declaration rows in the close.

## Decisions Made

- [operator-ruled] Proceed on the 20261203T102811Z handoff, waiting for its CI run (verbatim: "proceed, wait for the CI run"), booked with gz handoff decide.
- [operator-ruled] Close GHI #1420 without waiting for CI to finish (verbatim: "yes", to 'go ahead with step 2 now, while CI finishes?').
- [operator-ruled] Cover d3a9f2138's undriven producers with tests before closing GHI #1420 (by selection: "A").
- [operator-ruled] Write a fresh handoff and git-sync (verbatim: "fresh handoff & git sync").
- [agent-chose] Restored the nine ts-dropping comparisons to whole-row equality rather than adding parallel ts assertions beside them.
- [agent-chose] Put the committed-ts assertion in existing tests whose subject is the writer's row, adding one new test only for claim and end, so full-strength hexagon_tests stayed at 569.

## Immediate Next Steps

1. Close GHI #1420 through ghi-close: disposition fixed, resolved by d3a9f2138, 51a83bed6 and 913a526a8; the cause-to-test table of all 21 producer sites; receipts arb-red-commit-d3a9f213887a-6ca061ecfa0147928cf6a3673bf6bb1f and arb-red-commit-51a83bed6d78-faab0b7bd7624b5f87ec1a4b634343a8; Review: the O6 reader (confirmed) and the task-5 spec reviewer (Finding 7: MET).
2. Read CI on the pushed head: every required job, and full-strength-report against 569 hexagon_tests.
3. Close O6 task 5 and put O6's Gate 5 to the operator, recorded as O5's was under ruling 165, its evidence the reading, the repairs, both reviews, their verification gaps and #1420's close.
4. Ask the operator the two open questions one at a time: whether the gz-wp skill's delivery-package step still reads accept at final inspection (spec finding E), and whether to file the ledger walker's nested extra-key gap as a GHI through ghi-author.
5. Offer to file CI wall time as a GHI through ghi-author: the Windows job's gz check --cross-platform step at 19m25s, about 21 minutes a run.

## Pending Work / Open Loops

Spec finding E (minor) awaits the operator: .gzkit/skills/gz-wp/SKILL.md step 5 says a delivery package is accepted at final inspection; ruling 76 leaves delivery packages unchanged until RP-14. The ledger walker reads no additionalProperties on any nested object, untracked until the operator rules. CI wall time is untracked until the operator rules on a GHI. The reviews left unread: the declared_controls schema tests, how commencement, readiness, Gate 5 and the package close surface InspectionPointError, the finding 6/11 and 17 test bodies; carry them into Gate 5's evidence. The tautological-test drain is due before 2026-12-09. GHI #1424 and the macOS EPERM witness race stay open from earlier handoffs. Thirteen guard canary reviews and the worktree prune are still unoffered. Shift turnover: at resume gz wp tag show --all read 'No tag has been issued', gz wp runs read 'No work package is in flight', and gz obpi lock list showed only the mx-session lock.

## Verification Checklist

gh issue view 1420 --json state (OPEN until step 1). gh run list --branch main --limit 1 (the run on the synced head). uv run python -m unittest tests.test_catalog_ledger tests.test_discrepancies tests.test_entries tests.test_inspection tests.test_work_package_run tests.test_stop_resolution tests.test_tag_out tests.test_work_package_ledger tests.test_order_ledger tests.commands.test_wp_tag tests.commands.test_wp_discrepancy tests.commands.test_wp_entry tests.commands.test_wp_order_acceptance (OK). uv run gz test (15149 tests OK, 7 skipped, at 913a526a8). GZKIT_MX_FULL_STRENGTH=1 uv run gz validate --hexagon-tests (569 errors).

## Evidence / Artifacts

Tests commit 913a526a8: `tests/booked_ts.py`, `tests/test_tag_out.py`, `tests/test_work_package_ledger.py`, `tests/test_order_ledger.py`, `tests/test_catalog_ledger.py`, `tests/test_discrepancies.py`, `tests/test_entries.py`, `tests/test_inspection.py`, `tests/test_work_package_run.py`, `tests/test_stop_resolution.py`, `tests/commands/test_wp_tag.py`, `tests/commands/test_wp_discrepancy.py`, `tests/commands/test_wp_entry.py`, `tests/commands/test_wp_order_acceptance.py`. Receipts: `artifacts/receipts/arb-red-commit-d3a9f213887a-6ca061ecfa0147928cf6a3673bf6bb1f.json`, `artifacts/receipts/arb-red-commit-51a83bed6d78-faab0b7bd7624b5f87ec1a4b634343a8.json`. The fix: `src/gzkit/ledger.py`. CI run 47085906200 on 6566304d0.

## Settled Rulings

2864 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
