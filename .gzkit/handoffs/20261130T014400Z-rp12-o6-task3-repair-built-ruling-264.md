---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-11-30T01:44:00Z'
agent: claude-code
session_id: 2b0e6262-c4ea-40b5-b65b-0c49add7bf9a
continues_from: .gzkit/handoffs/20261129T193923Z-rp12-o6-task3-built-reviewed-repair-ruled.md
---

## The Picture

### Tactical

RP-12 O6, inspection, task 3 (the findings and the buy-back) is repaired but not closed. The six slices are built: one ledger write per act, one open-lines reader, refusal tests that pin what was written; ruling 258 (a typed stop escalates the deficiency in place, the operator's answer hands it back); 259 (the frozen order's Repair dispatch books the rework); 260 (a buy-back is per point); 261 and 263 (the operator clears an inspector's line once no deficiency stands); 262 (root cause and corrective action per line). The re-run spec and quality reviews returned CONCERNS, nothing blocking; their findings are fixed (8eeb26005, 42e6216ba), and your ruling 264 is built (f7bc7bd1e). Next: one confirming review of those three fixes, then task 3's close put to you.

### Operational

40 days out of service; 3 of 16 repair orders closed and 2 of 13 exit conditions met; the contract reads 17 blocking and 70 open lines, unchanged. RP-12 is the critical path: O1 to O5 closed, O6 at task 3 of 5 (repaired, awaiting close), O7 to O9 to go. CI green on 8798e3ab5; the rest pushed with this handoff. The mx-session lease is at 1364 of 1440 minutes: renewal through the gz-mx skill is yours, and expiry only books and announces. The scheduled Dependency currency job is still red and GHI #1420 stands open, both still to offer.

### Strategic

Did not move; 20261128T115327Z-position-built-1367-closed-rp12-o5-next.md last described it. The road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock; the drydock's exit is the strategic act.

## Current State Summary

This session repaired RP-12 O6 task 3 in fourteen commits (5042bda6a to f7bc7bd1e). Slice a fixed the first quality review's defects 2 to 10: Ledger.append_many books an act's rows in one write; open_inspector_lines in gzkit.mx.record_rows is the one reader; bought_back resolves once; refusal tests pin message and nothing-written; the unblock split under the lizard bands. Slices b to f built rulings 258 to 263 (escalate in place and hand back; Repair entries on a frozen order; per-point buy-back with stop_stands; the operator's clear of an inspector's line with --attestor and --operator-text; root cause and corrective action on each BuyBack item). The re-run spec review (CONCERNS: an accepted re-inspection signed its point before its buy_back was checked, a dead end) and quality review (CONCERNS: a fault-injection test that never fired, BuyBackRead restating BuyBack) were fixed in 8eeb26005 and 42e6216ba; ruling 264 was put, booked (504df0d35) and built (f7bc7bd1e). Whole unit tier 14871 OK (skipped 4) at f7bc7bd1e, ty, gz lint, mkdocs --strict and gz validate --surfaces --cli-alignment --ledger clean. Task 3 is not closed.

## Important Context

Drydock open; every act one commit with its Task: trailer, TASK-rp12-o6-task3-findings-buyback. Shift turnover read this session: gz wp tag show --all printed 'No tag has been issued.', gz wp runs 'No work package is in flight.', gz obpi lock list shows the mx-session lock held by MX session 57346836 at 1364 of 1440 minutes. No gz check ran (rulings 201, 202); each commit ran the whole unit tier with uv run unittest-parallel -t . -s tests --buffer, ty over src and tests and gz lint first. Implementers at 25 turns finish a slice only when it is one ruling or one finding group; four stopped at the limit and were resumed with a finish-and-report message, and one died on an API error and was resumed from disk. The gz-wp skill body sits at its 300-line ceiling (skill_contract); every slice compressed to seat its note, and the Red Flags section was removed (its two bullets restated a rationalization row and the scope paragraph). The editor's LSP diagnostics run stale; trust the ty CLI. The board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) draws its Position panel from the picture dataset: rewrite it from the verified picture at every resume.

## Decisions Made

- [operator-ruled] Proceed on the resumed handoff's advised steps (verbatim: "proceed on those steps").
- [operator-ruled] Git-sync the repair's first eight commits, then build slice f (verbatim: "Git-sync, then slice f (Recommended)").
- [operator-ruled] Ruling 264, on a paused order under a carried-tag find block the import books its lines alone (verbatim: "A: Lines alone (Rec.)").
- [operator-ruled] Write the handoff and git-sync now; the confirming review and task 3's close go to the next session (verbatim: "Handoff and git-sync (Rec.)").
- [agent-chose] Slice a was split into three dispatches (a1 to a3), and slice b into two, after the last session's single dispatch ran out of turns.
- [agent-chose] Ruling 258's escalation reuses ruling 216's escalate unblock row with a typed inspector_stop field, and the hand-back and per-point buy-back are typed booleans (handed_back, stop_stands) that unblock_clears reads row-locally; no event type and no closed-set member was added.
- [agent-chose] A second typed stop is refused while the deficiency stands escalated already, so the operator answers the first.
- [agent-chose] The operator's clear of an inspector's line refuses an entry, tag or GHI beside the words, and the words are refused on any other line.
- [agent-chose] faee20af1's message wrongly said the operator's answer cleared the escalated stop; 5b9482652 corrects the record, and a defect insight was booked.

## Immediate Next Steps

1. Present the computed position and this picture, rewrite the board's picture dataset from the verified picture, and review the board with the operator.
2. Read CI on the pushed head (gh run list --branch main --limit 3); full-strength-report stays red by design.
3. Offer the mx-session lease renewal through the gz-mx skill; it was at 1364 of 1440 minutes when this handoff was written.
4. Dispatch one confirming reviewer, spec and quality together, scoped to 8eeb26005, 42e6216ba and f7bc7bd1e against the two reviews' findings and ruling 264; fix what it finds.
5. Put task 3's close to the operator, then offer the dependency-currency chore and GHI #1420, each as its own act.

## Pending Work / Open Loops

Task 3's confirming review and close; then O6 tasks 4 and 5, then O7 to O9. Two functions from earlier RP-12 work sit over the lizard block band (gzkit.mx.discrepancies._performer_order, gzkit.work_package_run._performer_stop_order), booked as an insight 2026-11-29T22:02Z. The scheduled Dependency currency job is still red and GHI #1420 stands open, neither offered this session. Nine guard canaries await operator review; 38 chores are overdue.

## Verification Checklist

uv run gz handoff resume; git log --oneline da4861068..HEAD (14 commits this session); uv run unittest-parallel -t . -s tests --buffer (14871 OK at f7bc7bd1e); uv run ty check src tests; uv run gz lint; uv run mkdocs build --strict; gh run list --branch main --limit 3; uv run gz obpi lock list; uv run gz wp tag show --all; uv run gz wp runs.

## Evidence / Artifacts

Rulings 258 to 264 in `docs/governance/harbor-ro12-contractor-kit.md`, its Mode Contract row The findings and the buy-back at line 469; the build in `src/gzkit/ledger.py`, `src/gzkit/acceptance_store.py`, `src/gzkit/acceptance.py`, `src/gzkit/work_package_run.py`, `src/gzkit/work_package_ledger.py`, `src/gzkit/events.py`, `src/gzkit/mx/entries.py`, `src/gzkit/mx/discrepancies.py`, `src/gzkit/mx/inspection.py`, `src/gzkit/mx/record_rows.py`, `src/gzkit/commands/wp_discrepancy.py`, `src/gzkit/schemas/ledger.json`; tests in `tests/test_inspector_findings.py` and `tests/test_ledger_transaction_boundary.py`; manpages `docs/user/manpages/wp-unblock.md`, `docs/user/manpages/wp-inspect.md`, `docs/user/manpages/wp-entry-book.md`, `docs/user/manpages/wp-discrepancy-clear.md`; the skill `.gzkit/skills/gz-wp/SKILL.md`; insights in `.gzkit/insights/agent-insights.jsonl`.

## Settled Rulings

2769 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
