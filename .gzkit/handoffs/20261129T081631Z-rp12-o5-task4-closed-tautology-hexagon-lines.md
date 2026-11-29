---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-11-29T08:16:31Z'
agent: claude-code
session_id: 4e2864b7-ebde-4d36-ad43-48e0d255d8af
continues_from: .gzkit/handoffs/20261129T011321Z-rp12-o5-task3-closed-board-refreshed.md
---

## The Picture

### Tactical

RP-12 O5 task 4, the operator's acts, is closed and green: your five acts take --attestor and your words, a lift ends any stop, gz mx exit is return to service, and no gz verb takes an abbreviated flag. After the close the full-strength report's two red validators were dealt with: the five tautological tests repaired, and every hexagon-test finding carried on a contract line. Next: task 5, the close, opening with whether ruling 27's independent inspection still runs.

### Operational

39 days out of service; 3 of 16 repair orders closed, 2 of 13 exit conditions met; RP-12 the critical path with O5 tasks 1 to 4 closed and task 5 (the close and O5's Gate 5) to go. The contract now reads 17 blocking and 70 open lines, one more of each from today's new RP-7 line. The scheduled Dependency currency job is red three days running and waits on its chore. The mx-session lease was renewed this session.

### Strategic

Did not move this session; `20261128T115327Z-position-built-1367-closed-rp12-o5-next.md` last described it. The road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock; the drydock's exit is the strategic act.

## Current State Summary

RP-12 O5 task 4, the operator's acts, is closed on its spec and quality reviews and re-reviews and pushed (a46735ac5, close recorded 7ee7d0dbc); CI green on 7ee7d0dbc (ubuntu, windows, coverage-floor). Before it, the Windows-only CI failure in task 3's git reader test was fixed (92cd24ab9). Task 4's opening took rulings 221 to 226 (d25fedf42), its build ruling 227 and its spec review ruling 228; the ruling-223 line that named the rejected gz wp lift was marked (4e9a92a13). After the close, the report-only full-strength-report job showed two demoted validators red: the five tautological-test drift sites were repaired in place (2a4ac4744); task 4 and O5 tasks 1 to 3 had left their hexagon-test findings off RP-12's line, now amended (0a5265e1f); six stale renamed baseline entries were removed and the 69 untracked findings from direct GHI fixes carried on a new RP-7 line (f33c73b95); the recurring miss is an insight (74f192f12). Last action: this handoff, then gz git-sync.

## Important Context

Drydock (safe mode) open; every act one commit with its Task: trailer (TASK-rp12-o5-task4-operators-acts this session; TASK-fix-tautological-drift-sites for the test repair). Shift turnover, read this session: gz wp tag show --all printed 'No tag has been issued.', gz wp runs printed 'No work package is in flight.', and gz obpi lock list shows only the mx-session lock, held by MX session 57346836, renewed this session on the operator's word (lease 24h from about 03:50Z); the buy-back record is not built (witness floor row 5), so the contract's list of discrepancies stands in for findings awaiting buy-back. The task 4 build ran in a general-purpose agent; the spec-reviewer type stopped at its 15-turn limit once and was resumed for its report. The hangar demotes cli-alignment, hexagon-tests and the tautological audit, so a task's findings land green: read GZKIT_MX_FULL_STRENGTH=1 uv run gz validate --hexagon-tests (and the tautological audit) before putting a task's close to the operator. CI's full-strength-report job is report-only (operator 2026-10-26, 'report only, decide within #1273') and stays red by design while lines block return to service. A new pushed commit cancels CI on the previous one. The scheduled Dependency currency job has failed three days running (scan record last changed 2026-11-26; ty 0.0.113 out against the 0.0.112 pin): the dependency-currency chore's work, not yet taken up. The status board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) was refreshed at 01:30Z; since then the passage log's last entry moved to 2026-11-29 and the contract reads 17 blocking and 70 open lines.

## Decisions Made

- [operator-ruled] Fix the Windows CI failure before task 4 (verbatim: "A").
- [operator-ruled] Ruling 221, every rung the ladder reserves for the operator takes the operator's words (verbatim: "A: All five (Rec.)").
- [operator-ruled] Ruling 222, the operator may lift any stop without a resolution (verbatim: "A: Any stop (Rec.)").
- [operator-ruled] Ruling 223, the lift is gz wp unblock --lift (verbatim: "A: unblock --lift (Rec.)").
- [operator-ruled] Ruling 224, return to service is gz mx exit (verbatim: "A: gz mx exit is it (Rec.)").
- [operator-ruled] Ruling 225, the operator's words are --operator-text beside --attestor (verbatim: "A: --operator-text (Rec.)").
- [operator-ruled] Ruling 226, pen and ink is marked with the open MX session's id (verbatim: "A: MX session id (Rec.)").
- [operator-ruled] Build task 4 on rulings 221 to 226 (verbatim: "A: Build it (Rec.)").
- [operator-ruled] Renew the mx-session lease (verbatim: "A: Renew now (Rec.)").
- [operator-ruled] Ruling 227, the agent runs gz mx exit on the operator's words (verbatim: "A: Agent runs, your words (Rec.)").
- [operator-ruled] Ruling 228, no gz verb takes an abbreviated flag (verbatim: "A: CLI-wide, in task 4 (Rec.)").
- [operator-ruled] Task 4 closed (verbatim: "Task 4 complete (Rec.)").
- [operator-ruled] The five tautological-test drift sites are fixed in this session (verbatim: "A: I fix them here (Rec.)").
- [operator-ruled] Six renamed hexagon baseline entries removed, the renamed tests carried as new findings (verbatim: "A: Remove, carry new (Rec.)").
- [operator-ruled] The 69 untracked hexagon-test findings get a new discrepancy line (verbatim: "A: New discrepancy line (Rec.)").
- [operator-ruled] Write a fresh handoff and git-sync (verbatim: "do fresh handoff & git sync").
- [agent-chose] The tautological tests read through the production readers that own their surfaces (gzkit.rules.load_rule, gz skill audit's frontmatter reader), following 80926468e, rather than moving the reads into helpers or deleting tests that cover attested REQs.
- [agent-chose] The new untracked-findings line sits under RP-7 beside the hexagon-test gate's own line.

## Immediate Next Steps

1. Present the computed position and this picture, re-read the board's facts from the record (passage log last entry 2026-11-29, 17 blocking and 70 open contract lines, CI), republish them, and review the board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) with the operator.
2. Read CI on the pushed head (gh run list --branch main --limit 3); f33c73b95 was in progress at writing, and full-strength-report stays red by design.
3. Open RP-12 O5 task 5, the close, putting its held opening question to the operator: whether ruling 27's independent inspection still runs, ruling 201 having withdrawn the full-strength run and gz check.
4. Run task 5 on the operator's ruling, then put O5's Gate 5 to the operator.
5. Offer the dependency-currency chore for the three-day red scheduled job (ty 0.0.113, the stale scan record) as its own act.

## Pending Work / Open Loops

The scheduled Dependency currency job fails (scan record stale since 2026-11-26; ty 0.0.113 behind the pin). Two quality re-review nits on task 4 left as they stand: the unblock writer reads the standing stop twice, and _check_mark passes a stamped argument on a path the early refusal now answers. Task 4's (O) limitations are on the Mode Contract row The operator's acts (the attestor never compared to g0, Codex unstamped, a stamped answer on an unknown package refused for the package first, the stored names ruling and operator kept, a lift at the bound booking no exit). The hexagon-test findings on RP-12's line and the new RP-7 line wait on admitted REQs for @covers; their labels and fakes can be repaired at any act. Standalone argparse scripts outside the gz tree still allow abbreviation (outside ruling 228's scope). Insight drydock-hexagon-test-line names the structural fix: compare the full-strength hexagon count with the lines at each task's close.

## Verification Checklist

uv run gz handoff resume; git fetch && git rev-list --left-right --count origin/main...HEAD; gh run list --branch main --limit 3; uv run gz obpi lock list; uv run gz wp tag show --all; uv run gz wp runs; GZKIT_MX_FULL_STRENGTH=1 uv run gz validate --tautological-test-audit (expect exit 0); GZKIT_MX_FULL_STRENGTH=1 uv run gz validate --hexagon-tests (expect the 511 findings the two lines carry); uv run gz wp unblock WP-01-x --order ORD-01-y --answer operator-ruling --attestor g0 --operator g0 (expect exit 2, unrecognized arguments).

## Evidence / Artifacts

`docs/governance/harbor-ro12-contractor-kit.md` (rulings 221 to 228, the task cut's task 4 close, witness floor row 14, Mode Contract row The operator's acts); `docs/governance/harbor-pilotage-candidate-2026-10-15.md` (RP-12 hexagon-test line amendment, the new RP-7 line, the 2026-11-29 passage-log row); `src/gzkit/attestor.py`; `src/gzkit/cli/parser.py`; `src/gzkit/work_package_run.py`; `src/gzkit/work_package_ledger.py`; `src/gzkit/commands/mx_cmd.py`; `tests/test_stop_resolution.py`; `tests/test_cli_parser.py`; `tests/test_plan_command.py`; `tests/governance/test_advances_decorator.py`; `tests/governance/test_skill_self_close_drift.py`; `data/hexagon_test_baseline.json`; commits 92cd24ab9, d25fedf42, 4e9a92a13, a46735ac5, 7ee7d0dbc, 2a4ac4744, 0a5265e1f, f33c73b95, 74f192f12.

## Settled Rulings

2717 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
