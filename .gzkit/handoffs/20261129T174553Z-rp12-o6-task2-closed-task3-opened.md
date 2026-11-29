---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-11-29T17:45:53Z'
agent: claude-code
session_id: 341fea15-3840-485a-93a8-02ab4ba31580
continues_from: .gzkit/handoffs/20261129T122940Z-rp12-o6-task1-closed-task2-opened.md
---

## The Picture

### Tactical

RP-12 O6, inspection, is at task 3. Task 2, the (I) points and readiness, closed today on your word ("Task 2 complete (Rec.)"): gz wp inspect mints the one QAI dispatch against an owed point and prints the brief whole; an inspection takes its own stage and signs its point alone; a hanging point gates commencement, every owed point readiness and the repair package's close, a frozen order's acceptance admitting inspections alone, carried and stopped orders' points kept inspectable (rulings 245 to 250). Task 3, the findings and the buy-back, opened on ruling 251: a buy-back's findings are the inspector's discrepancy lines. Next: task 3's second question, the inspector's deficiency stop.

### Operational

39 days out of service; 3 of 16 repair orders closed, 2 of 13 exit conditions met; the contract reads 17 blocking and 70 open lines, unchanged this session. RP-12 is the critical path: O1 to O5 closed, O6 at task 3 of 5, O7 to O9 to go. CI is green on 09d32b337; the 12:30 failure on 70b9a6551 (two unit tests task 1 left) was repaired in 7de556158. The scheduled Dependency currency job is still red and GHI #1420 stands open, both waiting to be offered. The mx-session lease is at 886 of 1440 minutes.

### Strategic

Did not move this session; 20261128T115327Z-position-built-1367-closed-rp12-o5-next.md last described it. The road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock; the drydock's exit is the strategic act.

## Current State Summary

Resumed on the operator's proceed (booked under 341fea15). CI on the prior sync commit 70b9a6551 had failed on two unit tests task 1 missed (acceptance_recorded check_tier/dispatch_id nullable in the schema; gz wp dispatch --role help over 80 chars): fixed in 7de556158, CI green since. Task 2's questions ruled: 245 (the verb is gz wp inspect, its point one kind-tagged id), 246 (the brief is the point's events and its check), 247 (an (I) review takes its own stage, inspection), 248 (a frozen repair order's acceptance admits its inspections alone). Built in cef00690b; spec and quality reviews found three and ten points, repaired in 87dc9d20c; ruling 249 (a carried tag's clearing inspected on its paused order, the package's close waiting on every point) built in 19dbd3655; re-reviews found the close deadlocked by a stopped order, ruling 250 (a stopped order's points inspectable in any state) built in 412320d21; task 2 closed (f73ae15dd). Task 3 opened: ruling 251 booked (09d32b337). Full unit tier 14782 tests OK at 412320d21. Last action: this handoff, then git-sync.

## Important Context

Drydock open; every act one commit with its Task: trailer, TASK-rp12-o6-task3-findings-buyback now. Shift turnover read this session: gz wp tag show --all printed 'No tag has been issued.', gz wp runs 'No work package is in flight.', gz obpi lock list shows the mx-session lock held by MX session 57346836 at 886 of 1440 minutes; the buy-back record is not built (task 3), so the contract's list of discrepancies stands in. No gz check ran (rulings 201, 202); instead the touched modules, then the whole unit tier with uv run unittest-parallel -t . -s tests --buffer, ty over src and tests, gz lint, gz cli audit and the structural validators ran green before each build commit. Run the whole unit tier before a build commit: the touched-module run missed two tests in task 1, which CI caught. Each new gate was killed on its mutant with a scratch mutation script (red runs observed by withholding the logic, ruling 202). The tag fixtures sign hanging points through tests/mx/inspected.py before commencing; the producer probe signs through _seat_inspected. The gz-wp skill body is at 299 of 300 lines: compress before adding. Reviewers at about 12 tool calls report when scoped to named functions with a read cap and asked for the report first. The editor's LSP diagnostics run stale; trust the ty CLI. The board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) draws its Position panel from the picture dataset: rewrite it from the verified picture at every resume.

## Decisions Made

- [operator-ruled] Proceed on the resumed handoff's advised steps (verbatim: "yes, proceed").
- [operator-ruled] Ruling 245, the minting verb is gz wp inspect, its point one kind-tagged id (verbatim: "A: gz wp inspect (Rec.)").
- [operator-ruled] Ruling 246, the composed brief is the point's events and its check (verbatim: "A: Events + check (Rec.)").
- [operator-ruled] Ruling 247, an (I) review takes its own stage and signs its point alone (verbatim: "A: Own stage (Rec.)").
- [operator-ruled] Ruling 248, a frozen repair order's acceptance admits its inspections alone (verbatim: "A: Inspections only (Rec.)").
- [operator-ruled] Ruling 249, a carried tag's clearing is inspected on its paused order and the package's close waits on every point (verbatim: "A: On paused order (Rec.)").
- [operator-ruled] Ruling 250, a stopped order's points stay inspectable until its package closes (verbatim: "A: Inspect any time (Rec.)").
- [operator-ruled] O6 task 2 closed (verbatim: "Task 2 complete (Rec.)").
- [operator-ruled] Ruling 251, a buy-back's findings are the inspector's discrepancy lines (verbatim: "A: Discrepancy lines (Rec.)").
- [operator-ruled] Write a handoff and git-sync before task 3's remaining questions (verbatim: "Handoff & git-sync (Rec.)").
- [agent-chose] The CI defects of task 1 were fixed as a direct in-flight repair under task 1's trailer: null admitted to the check_tier enum, since jsonschema refuses a null outside it, and the --role help shortened, the role list living in the manpage.
- [agent-chose] A leaf gzkit.mx.inspection_points holds the owed and signed points so the order ledger, the package ledger and the acceptance store read them without a cycle; the writer is gzkit.mx.inspection, the handler gzkit.commands.wp_inspect.
- [agent-chose] The brief prints through a new OutputFormatter.emit_verbatim, unwrapped, since a wrap at the terminal's width split JSON values in the relayed brief.
- [agent-chose] The gz-wp skill body was compressed to 299 lines: two Red Flags restating its rationalization table, the round-limit restatement, and the void and order-Gate-5 paragraphs tightened.
- [agent-chose] Left as they stand, with reasons in the commit messages: --quiet still prints the brief (observed), the probe seats the import's row (its catalog in memory), the brief's root is the dispatch's booked root, _judgment repeats replay's checks without refusing any receipt replay accepts.

## Immediate Next Steps

1. Present the computed position and this picture, rewrite the board's picture dataset from the verified picture, and review the board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) with the operator.
2. Read CI on the pushed head (gh run list --branch main --limit 3); full-strength-report stays red by design.
3. Put O6 task 3's second question: how an inspector's deficiency is raised as a stop, ruling 207's refusal lifted, and what the import of a refuted inspection books (ruling 251's lines, the stop or both).
4. Put task 3's remaining questions one at a time (the inspector's resolver mark of ruling 234; the buy-back's refusals of ruling 16), then build task 3 and run its spec and quality reviews.
5. Offer the dependency-currency chore for the red scheduled job, and GHI #1420 as a direct fix, each as its own act.

## Pending Work / Open Loops

O6 tasks 3 to 5 remain, with their held questions: task 4, how a restored control is identified and whether rows O1 and O3 had inspected are booked accepted now; task 5, the close's inspection form. Task 2's (O) limitations stand on its Mode Contract row The (I) points, the minting verb and the gates: the red-witness and final-inspection points are declared and owed by no record until task 4; an inspection's findings open nothing until task 3's buy-back; a subagent's stamped call can mint a QAI dispatch as it can book any dispatch; a relayed brief could be edited (ruling 1's limit). Task 1's (O) limitations stand on its row. GHI #1420 open. The scheduled Dependency currency job red (ty 0.0.113 against the 0.0.112 pin, the scan record stale). The gz-wp skill body at 299 of 300 lines. Ledger reads per gz wp inspect and per readiness check are many (quality review finding 9), a cost recorded and not repaired.

## Verification Checklist

uv run gz handoff resume; git fetch && git rev-list --left-right --count origin/main...HEAD (expect 0 0); gh run list --branch main --limit 3; uv run gz obpi lock list; uv run gz wp tag show --all; uv run gz wp runs; uv run -m unittest tests.test_inspection tests.commands.test_wp_inspect tests.commands.test_wp_order_acceptance tests.test_tag_out tests.test_work_package_ledger (expect OK); uv run unittest-parallel -t . -s tests --buffer (expect 14782 OK); uv run ty check src tests; uv run gz lint; uv run gz cli audit.

## Evidence / Artifacts

`docs/governance/harbor-ro12-contractor-kit.md` (rulings 245 to 251, witness-floor rows 3 and 11, the Mode Contract row The (I) points, the minting verb and the gates); `src/gzkit/mx/inspection_points.py`; `src/gzkit/mx/inspection.py`; `src/gzkit/commands/wp_inspect.py`; `src/gzkit/acceptance_store.py`; `src/gzkit/acceptance.py`; `src/gzkit/acceptance_package.py`; `src/gzkit/acceptance_errors.py`; `src/gzkit/order_ledger.py`; `src/gzkit/work_package_ledger.py`; `src/gzkit/events.py`; `src/gzkit/schemas/ledger.json`; `src/gzkit/cli/formatters.py`; `src/gzkit/cli/parser_wp.py`; `src/gzkit/ledger_producer_probe.py`; `docs/user/manpages/wp-inspect.md`; `.gzkit/skills/gz-wp/SKILL.md`; `tests/test_inspection.py`; `tests/commands/test_wp_inspect.py`; `tests/mx/inspected.py`; commits 7de556158, 4cab581f1, 01b47477f, 220e7d848, 6e0a587d3, cef00690b, 87dc9d20c, 1e9b45003, 19dbd3655, 2db82fdd6, 412320d21, f73ae15dd, 09d32b337.

## Settled Rulings

2751 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
