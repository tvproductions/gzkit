---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-03T10:28:11Z'
agent: claude-code
session_id: 31a624aa-71e7-4879-8c13-204f3b65f7d5
continues_from: .gzkit/handoffs/20261203T085618Z-ghi1423-reopened-ci-fixed-closed-residuals-on-1424.md
---

## The Picture

### Tactical

RP-12 O6 task 5, the close, is built and reviewed but not closed. On the operator's word it opened (ruling 277: one inspection by reading), landed GHI #1420's fix (ruling 278), and the reader, finishing under ruling 279, read O6 not sound: 1 blocking, 4 major, 13 minor findings. Ruling 280 had every one fixed in task 5; 281 and 282 settled findings 4 and 13. The independent spec and quality reviews of those repairs found one blocking deadlock in the ruling-281 repair and a second window, both fixed in 796929fc2, plus minors C and D, fixed. Spec review: meet spec with findings. Next: read CI on 6566304d0, close GHI #1420 on the reader's confirmation, then put O6's Gate 5 to the operator.

### Operational

43 days out of service; 17 of 70 open contract discrepancy lines blocking. RP-12 stays the critical path: O6's Gate 5, then O7, the glossary's-home R&D run, O8 with GHI #1421, O9, the final inspections, the dock trial, the civil-rule R&D run and the sea trial. What moved: O6's repair package close now reads every frozen order's final and every open inspector's line, so return to service rests on them as rulings 14, 263 and 267 say. Ruling 104's line now carries O6's hexagon-test findings (300 no @covers, 181 no labels, 15 in-package patches in RP-12's files). The tautological-debt drain is still due before 2026-12-09 (186 against 189).

### Strategic

No change since 20261203T043821Z: the road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock. O6 brings inspection into the contractor kit; the QAI persona that signs those inspections lands at O8, and O6's own QAI final inspection is owed by RP-12's return to service (ruling 267).

## Current State Summary

Resumed 20261203T085618Z; operator ruled proceed (booked). CI run 47070586577 on 13657321b passed every required job; full-strength-report, report-only, went 570 to 568 errors, so GHI #1423 stayed closed. O6 task 5 opened (ruling 277, 444b19405). GHI #1420 fixed (ruling 278, d3a9f2138): append and append_many return the committed rows and write the stamp back, Ledger.book for frozen typed events, every typed producer switched; the write-back left unstated (51a83bed6) after the reader found reuse could keep a stale stamp. The reader's 19 findings were fixed one commit each (f4ce65b84 to de05e16de), rulings 279 to 282 booked between. Ruling 104's line amended (f5d3cabac). The spec and quality reviews then found the ruling-281 deadlock and the carried-tag window (796929fc2), three refusal recoveries (38fe426ac), the timeout recovery (84415ec84) and the recorded-example note (6566304d0). Full unit tier: 15148 tests OK (skipped 7). Pushed to 6566304d0; its CI was in progress at writing.

## Important Context

Every check here ran locally with the alarms off; only full-strength CI witnesses hexagon_dependencies, tests/policy and Windows, so read run 47085906200 before claiming green. CI on 0d2ca2739 passed every required job; full-strength-report went 566 to 567 hexagon findings there, the one new being the --json booking test, and the local full-strength read is now 569, all on ruling 104's line. Reviewers are read-only subagents capped at 15 turns: brief them to hand back per group, or a turn limit costs the report. The review scope rules also run at replay (_reduce_reviews), so an accepted-with-findings inspection row booked before 79f8bdb04 would now read as a replay error; the live ledger holds no inspection review rows. gz arb pair records a timed-out green run as exit 1, and its recovery names both causes rather than adding a schema field. The worktree residue (215 prunable) is untouched.

## Decisions Made

- [operator-ruled] Proceed on the resumed handoff, waiting for the CI run first (verbatim: "proceed, wait for the CI run").
- [operator-ruled] Open RP-12 O6 task 5 (verbatim: "start task 5 now").
- [operator-ruled] Ruling 277: O6 is inspected once, by reading, before its Gate 5 (by selection: "A: Once, by reading (Rec.)").
- [operator-ruled] Ruling 278: GHI #1420's method, the rows returned and the stamp written back, Ledger.book for typed events (by selection: "A: Return + write back (Rec.)").
- [operator-ruled] Ruling 279: the same reader finishes the reading (by selection: "A: Same reader, again (Rec.)").
- [operator-ruled] Ruling 280: every finding but 4 and 13 fixed in task 5, then independent spec and quality review (by selection: "A: Fix all now (Rec.)").
- [operator-ruled] Ruling 281: an order's final counts only after its last tag-out row (by selection: "A: Final must be the last (Rec.)").
- [operator-ruled] Ruling 282: open inspector's lines hold the package close and the drydock exit, not the order (by selection: "A: Package and exit only (Rec.)").
- [agent-chose] Kept record_review's return and had the review verb read the standing stop back for stop_booked_at, rather than change a function 50 callers use.
- [agent-chose] Wrote the declared_controls schema in the ledger walker's own dialect (min_length, no additionalProperties, which the walker never reads), the extra-key case left to the typed reader.
- [agent-chose] Kept the recorded manpage examples as observed and noted what changed, rather than rewrite their inputs.

## Immediate Next Steps

1. Read CI run 47085906200 on 6566304d0: every required job, and the full-strength-report tally against 569 hexagon_tests findings.
2. Close GHI #1420: post the reader's confirmation (the O6 inspection reader, a subagent that did not do the fix) on the issue, then close it.
3. Close O6 task 5 and put O6's Gate 5 to the operator, recorded as O5's was under ruling 165, its evidence the reading, the repairs, both reviews and their verification gaps.
4. Ask the operator the two open questions one at a time: whether the gz-wp skill's delivery-package step still reads accept at final inspection (spec finding E), and whether to file the ledger walker's nested extra-key gap as a GHI through ghi-author.
5. Drain a tautological-test batch before 2026-12-09 (186 outstanding against the ceiling of 189 today, 185 then).

## Pending Work / Open Loops

Spec finding E (minor) awaits the operator: .gzkit/skills/gz-wp/SKILL.md step 5 says a delivery package is accepted at final inspection; ruling 76 leaves delivery packages unchanged until RP-14. The ledger walker reads no additionalProperties on any nested object, a repo-wide gap outside O6, untracked until the operator rules on a GHI. The reviews left unread: the declared_controls schema tests, how commencement, readiness, Gate 5 and the package close surface InspectionPointError, the finding 6/11 and 17 test bodies; carry them into Gate 5's evidence. GHI #1424 and the macOS EPERM witness race stay open from earlier handoffs. Thirteen guard canary reviews and the worktree prune are still unoffered. Shift turnover: no tag issued and no work package in flight (gz wp tag show --all, gz wp runs were not re-run this session); gz obpi lock list showed only the mx-session lock at resume.

## Verification Checklist

gh run view 47085906200 (every required job success). uv run gz test (15148 tests OK, 7 skipped, at 6566304d0). uv run python -m unittest tests.test_inspection tests.test_tag_out tests.test_inspector_findings tests.test_work_package_ledger tests.test_ledger_transaction_boundary tests.test_pair_reporter tests.commands.test_wp_inspect (OK). GZKIT_MX_FULL_STRENGTH=1 uv run gz validate --hexagon-tests (569 findings, all on ruling 104's line). gh issue view 1420 --json state (OPEN until step 2). uv run gz handoff rulings --search 281 (ruling present).

## Evidence / Artifacts

Rulings 277 to 282 and the rows: `docs/governance/harbor-ro12-contractor-kit.md`. Ruling 104's line: `docs/governance/harbor-pilotage-candidate-2026-10-15.md`. Ledger fix: `src/gzkit/ledger.py`, `tests/test_ledger_transaction_boundary.py`, `tests/commands/test_wp_run.py`. Inspection repairs: `src/gzkit/mx/inspection.py`, `src/gzkit/mx/inspection_points.py`, `src/gzkit/order_ledger.py`, `src/gzkit/work_package_ledger.py`, `src/gzkit/work_package_run.py`, `src/gzkit/acceptance.py`, `src/gzkit/acceptance_store.py`, `src/gzkit/commands/obpi_acceptance.py`, `src/gzkit/commands/arb.py`, `src/gzkit/schemas/ledger.json`. Tests: `tests/test_inspection.py`, `tests/test_tag_out.py`, `tests/test_inspector_findings.py`, `tests/test_work_package_ledger.py`, `tests/test_order_ledger_schema.py`, `tests/test_pair_reporter.py`, `tests/commands/test_wp_inspect.py`. Docs: `docs/user/manpages/wp-inspect.md`, `docs/user/manpages/wp-close.md`, `docs/user/manpages/wp-order-accept.md`, `docs/user/manpages/wp-acceptance.md`, `docs/user/manpages/arb-pair.md`, `docs/user/manpages/wp-block.md`, `.gzkit/skills/gz-wp/SKILL.md`. Commits 444b19405 to 6566304d0, every one under Task: TASK-rp12-o6-task5-close.

## Settled Rulings

2860 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
