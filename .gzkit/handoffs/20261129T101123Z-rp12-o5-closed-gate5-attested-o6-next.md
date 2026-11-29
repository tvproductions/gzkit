---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-11-29T10:11:23Z'
agent: claude-code
session_id: 2d06031e-1329-4c6a-a50b-5510c2571d25
continues_from: .gzkit/handoffs/20261129T081631Z-rp12-o5-task4-closed-tautology-hexagon-lines.md
---

## The Picture

### Tactical

RP-12 O5, stop work and the hold, closed today on your Gate 5 ("Proceed: O5 attested"). Its last task, the close, ran one independent inspection by reading; you settled its five findings with rulings 230 to 235, all built and reviewed, and a defect found on the way is GHI #1420. Next: open O6, the buy-back and the (I) reviews.

### Operational

39 days out of service; 3 of 16 repair orders closed, 2 of 13 exit conditions met; the contract reads 17 blocking and 70 open lines, unchanged this session. RP-12 is the critical path with O1 to O5 closed and O6 to O9 to go. The scheduled Dependency currency job is still red and waits on its chore. The mx-session lease has about 17 hours left.

### Strategic

Did not move this session; `20261128T115327Z-position-built-1367-closed-rp12-o5-next.md` last described it. The road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock; the drydock's exit is the strategic act.

## Current State Summary

RP-12 O5, stop work and the hold, is closed: O5's Gate 5 attested 2026-11-29 (f355251f5, operator: "Proceed: O5 attested"), recorded in the contractor kit under ruling 165 in O1 to O4's form. Task 5, the close, opened on ruling 229 (5e859cbfb): one independent inspection by reading, sound with findings. Rulings 230 to 235 settled them (de13e644f, 0654bd8c5) and every repair is built: 230 a stop's hold refuses a production write at every level (e78ca2cc6), 231 a path surface reaches the orders working inside it (17b2e03ae), 232 with 235 a stop's evidence names its stop by --stop and its booking is printed (665e8bb51), 233 ruling 219 amended and pinned by a test (7a8971ac8), 234 an unknown resolver refused (644dddf20), two stale texts fixed (0a1c16f76). The repairs' spec review passed; the quality review's gaps were repaired (ff2d24bb8) or recorded as an (O) limitation (382442594); both re-reviews passed once their test gaps were repaired (3d4927428, 0afe8e96e); the Mode Contract rows were brought to the shipped behaviour (4ba21c4d2, 36e281393). The --json booking defect found in flight is GHI #1420 (bceb124ba notes it on ruling 235). The status board was refreshed through the session. Last action: this handoff, then gz git-sync, pushing the session's commits.

## Important Context

Drydock (safe mode) open; every act one commit with its Task: trailer (TASK-rp12-o5-task5-close this session). Shift turnover, read this session: gz wp tag show --all printed 'No tag has been issued.', gz wp runs printed 'No work package is in flight.', and gz obpi lock list shows only the mx-session lock, held by MX session 57346836 (elapsed about 432 of 1440 minutes at 10:20Z, renewed the previous session); the buy-back record is not built (witness floor row 5), so the contract's list of discrepancies stands in for findings awaiting buy-back. No gz check ran (rulings 201 and 202); each repair's touched test modules, ty over src and tests, gz lint and gz validate --surfaces ran green (402 tests at the last run). Implementer subagents stop at a 25-turn limit and the reviewer types at 15, often without a report: brief them narrowly, ask for the report first on resume, and check the tree yourself. Implementers ran ty over src only once, so a test-file override slipped to the pre-commit ty hook; brief them to type-check tests too. The LSP view in the editor goes stale after edits; trust the ty CLI. Two session-exit bookmarks from another session (7e2f9593, 09:49Z and 09:54Z) appeared mid-session and are folded here, mechanical with nothing to carry; this session's own start-of-day bookmark rode in 5e859cbfb. The status board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) is current as of 10:20Z; the operator asked whether it was being kept updated, recorded as insight status-board-currency: republish it in the same turn as any act that moves a fact it shows.

## Decisions Made

- [operator-ruled] Proceed on the resumed handoff's advised steps (verbatim: "A: Proceed (Rec.)").
- [operator-ruled] Ruling 229, O5 is inspected once, by reading, before its Gate 5 (verbatim: "A: Once, by reading (Rec.)").
- [operator-ruled] Ruling 230, a stop's hold refuses a production write at write time at every level (verbatim: "A: Pin it, as 146 (Rec.)").
- [operator-ruled] Ruling 231, a path surface stop reaches the orders working inside it (verbatim: "A: Reach inside (Rec.)").
- [operator-ruled] Ruling 232, a stop's evidence names the stop it answers (verbatim: "A: Bind to the stop (Rec.)").
- [operator-ruled] Ruling 233, a stopping exit outranks the rework remedy alone, amending ruling 219 (verbatim: "A: Code; amend 219 (Rec.)").
- [operator-ruled] Ruling 234, a resolver's mark is read for the operator and the coordinator alone (verbatim: "A: Fail closed now (Rec.)").
- [operator-ruled] Ruling 235, a stop's booking is printed wherever the stop is read (verbatim: "A: Print it everywhere (Rec.)").
- [operator-ruled] The --json booking defect is filed as a GHI, now #1420 (verbatim: "A: File a GHI (Rec.)").
- [operator-ruled] O5's Gate 5 (verbatim: "Proceed: O5 attested").
- [operator-ruled] Write a fresh handoff and git-sync after O5's close (verbatim: "A: Handoff & git-sync (Rec.)").
- [agent-chose] No trigger-fit check at change time and the fix-cycle bound's departure exit left outside ruling 232, since the ruling names neither; the missing fit recorded as an (O) limitation of the typed-resolution row.
- [agent-chose] The quality reviews' findings repaired directly in task 5 rather than put as rulings, following tasks 1 to 4, each repair red-proved and re-reviewed; a glob with no literal prefix such as **/*.py read as reaching every directory surface, leaning toward holding, recorded on the hold's-reach row.

## Immediate Next Steps

1. Present the computed position and this picture, re-read the board's facts from the record and CI, republish them, and review the board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) with the operator.
2. Read CI on the pushed head (gh run list --branch main --limit 3); full-strength-report stays red by design.
3. Open RP-12 O6, the buy-back and the (I) reviews, with its task cut put to the operator, then its opening questions one at a time.
4. Offer the dependency-currency chore for the red scheduled Dependency currency job (ty 0.0.113 against the 0.0.112 pin, the stale scan record) as its own act.
5. Offer GHI #1420 (a printed event's ts is not the ledger's) as a direct fix on its own GHI.

## Pending Work / Open Loops

GHI #1420: Ledger.append returns nothing, so every --json output of a booked event prints a ts the ledger does not hold; no --json output carries a stop's booking until it is fixed. The scheduled Dependency currency job fails (ty 0.0.113 behind the pin, scan record stale since 2026-11-26). The O5 Mode Contract rows keep not yet until O6 builds their red-witness (I) review (ruling 18), and their (O) limitations stand: among them --stop reads no trigger fit and matches a booking across the package's runs, and a glob footprint with no literal prefix holds every directory surface. Two task 4 re-review nits stand as left. Insight tests-stdout-ledger-rows: tests.test_stop_record prints two ledger rows to stdout. The quality re-review's minor note: the same-tick test drives the change_order rung only. O5's hexagon-test findings stay on RP-12's line, waiting on admitted REQs. No arb red receipts were produced for task 5's tests (drydock, ruling 202).

## Verification Checklist

uv run gz handoff resume; git fetch && git rev-list --left-right --count origin/main...HEAD (expect 0 0 after the sync); gh run list --branch main --limit 3; uv run gz obpi lock list; uv run gz wp tag show --all; uv run gz wp runs; uv run -m unittest tests.test_stop_hold tests.test_stop_resolution tests.test_stop_record tests.commands.test_wp_fence tests.test_pipeline_stage_fence tests.commands.test_wp tests.test_order_run tests.commands.test_wp_run tests.commands.test_wp_runs (expect OK, 402 tests); uv run ty check src tests.

## Evidence / Artifacts

`docs/governance/harbor-ro12-contractor-kit.md` (rulings 229 to 235, ruling 219's amendment note, O5's Gate 5 section, the Mode Contract rows The hold's reach and The typed resolution); `src/gzkit/pipeline_stage_fence.py`; `src/gzkit/hooks/scripts/routing.py`; `src/gzkit/work_package_ledger.py`; `src/gzkit/work_package_run.py`; `src/gzkit/events.py`; `src/gzkit/schemas/ledger.json`; `src/gzkit/cli/parser_wp.py`; `src/gzkit/commands/wp.py`; `.gzkit/skills/gz-wp/SKILL.md`; `docs/user/manpages/wp-change.md`; `docs/user/manpages/wp-unblock.md`; `docs/user/manpages/wp-block.md`; `docs/user/manpages/wp-runs.md`; `tests/commands/test_wp_fence.py`; `tests/test_stop_hold.py`; `tests/test_stop_resolution.py`; `tests/test_stop_record.py`; commits 5e859cbfb, de13e644f, e78ca2cc6, 17b2e03ae, 644dddf20, 0a1c16f76, 0654bd8c5, 665e8bb51, bceb124ba, 7a8971ac8, 4ba21c4d2, 382442594, ff2d24bb8, 36e281393, 3d4927428, 0afe8e96e, f355251f5; GHI #1420.

## Settled Rulings

2728 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
