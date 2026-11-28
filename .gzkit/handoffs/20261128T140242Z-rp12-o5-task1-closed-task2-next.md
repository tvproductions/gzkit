---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-11-28T14:02:42Z'
agent: claude-code
session_id: 23340992-7585-4f96-a01b-7963c5400e3d
continues_from: .gzkit/handoffs/20261128T115327Z-position-built-1367-closed-rp12-o5-next.md
---

## The Picture

### Tactical

This session reviewed the board with you, cut RP-12 O5's tasks, and closed task 1, the stop record. Task 2, the hold's reach, is open with its one question ruled; its build is next.

- The board: refreshed and reviewed; it read right to you ("looks good").
- O5's cut: approved, five tasks (`f1397160d`).
- Task 1: rulings 206 to 209, built, independently reviewed, repaired, re-reviewed, and its last two test nits fixed at your word. A block is now a stop on one of nine triggers, its reach and resolver read from the trigger, booked by whoever finds it; `gz wp block` takes `--trigger` and `--dispatch`. Closed: "Task 1 complete (Rec.)".
- Task 2: ruling 210 settles which orders a surface stop holds (tags plus footprint).

Next: build task 2, one holding read across dispatch, the lifecycle moves, the tag verbs, the entries and both fence arms.

### Operational

The drydock has been out of service since 2026-10-20 (38 days). Of its 16 repair orders, 3 are closed (RP-2, RP-3, RP-9), and 2 of its 13 exit conditions are met; neither count moved this session.

- RP-12, the contractor kit, is still the critical path. O1 to O4 closed through Gate 5 by 2026-11-22. O5 is under way: task 1 closed, task 2 open, tasks 3 to 5 follow (the typed resolution, your acts on your verbatim words, the close under ruling 201), then O5's Gate 5. O6 to O9 follow O5.
- RP-14's later tranches and RP-13's retrofit still wait on the kit.
- 16 of the 69 open lines on the contract's list of discrepancies block return to service; the ledger's list holds none, since RP-12 O9 carries them in.
- Every commit this session names a repair order: 12 of 12 since the last handoff.

### Strategic

Did not move this session; `20261128T115327Z-position-built-1367-closed-rp12-o5-next.md` last described it. The road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock until civil rule; the drydock's exit, written in the contract's § Exit, is the strategic act, and O5 is part of its critical path.

## Current State Summary

The session resumed from `20261128T115327Z-position-built-1367-closed-rp12-o5-next.md` (Fresh), refreshed and reviewed the board, and worked RP-12 O5.

- Board: three figures refreshed (debt hours, commits, CI); you ruled it "looks good". Refreshed again at this handoff.
- O5's task cut approved and booked on the RP-12 page (`f1397160d`).
- Task 1, the stop record: rulings 206 (nine triggers), 207 (the finder books), 208 (stop request with O8) at its opening; built in `84311623d`; independent spec and quality reviews; ruling 209 (every stop but the operator's decision names its order) at the review; repairs `2c3406228` (a performer's stop counted the package's refutations, fixed; the event refuses an unrouted stop); re-reviews; `aa8b3d557` and `e385754a1` closing the rest; closed `67f1fe20d`.
- Task 2 opened; ruling 210 booked (`0828c4717`).
- Full unit tier 14,534 OK; gz lint and ty pass.

## Important Context

- Task 2's build: `is_blocked` (gzkit.work_package_ledger) and `is_order_blocked` (gzkit.order_ledger) read the last block or unblock kind alone; their callers are dispatch (`work_package_run.record_work_package_dispatch`), `_check_blockable`, the fence (`work_package_fence._read_fence`, `_read_order_fence`), the tag verbs (`mx/tag_out.py`), the entries and `order_ledger` (line ~789), and `commands/wp.py`. Ruling 210: a surface stop holds every live order with a tag issued on the surface and, for `path:`, every live order whose package's sealed footprint (`sealed_footprint`) covers the path. A scope change holds the package (ruling 11). The stop rows carry `reach` and `surface` now; `stop_trigger` reads an old row as `operator-decision`.
- Ruling 137's limit ends with task 2: the tag clear's stop must hold its surface across orders.
- O5 owes no full-strength dock trial and no `gz check` (ruling 201); task 5 opens with whether ruling 27's independent inspection still runs.
- Ask questions with every fact inside the dialog: the dialog hides the message before it (insight scope `rp12-o5-question-dialog`).
- Close every review finding before putting a task's close to you, nits included (insight scope `rp12-o5-review-nits`).
- `gz-wp` is at its 300-line body ceiling: compress before any growth.
- The parser keeps `STOP_TRIGGERS` off the help path; a test holds it to `gzkit.events.StopTrigger` in order.

## Decisions Made

- [operator-ruled] Refresh the board and review it (verbatim: "yes, refresh the board and review it with me").
- [operator-ruled] The board reads right (verbatim: "looks good").
- [operator-ruled] O5's task cut approved, task 1 started (verbatim: "Approve, start task 1 (Rec.)").
- [operator-ruled] Ruling 206, the trigger list is ruling 11's eight plus the operator's decision owed (verbatim: "A: Eight + one (Rec.)").
- [operator-ruled] Ruling 207, the finder books the stop (verbatim: "A: Finder books it (Rec.)").
- [operator-ruled] Ruling 208, the stop request field lands with O8 (verbatim: "A: With O8 (Rec.)").
- [operator-ruled] Ruling 209, every stop but the operator's decision names its order (verbatim: "A: Order required (Rec.)").
- [operator-ruled] Task 1 not closed until the test nits are fixed (verbatim: "fix the two test nits too").
- [operator-ruled] Task 1 closed (verbatim: "Task 1 complete (Rec.)").
- [operator-ruled] Ruling 210, a surface stop's orders are read from tags and footprint (verbatim: "A: Tags + footprint (Rec.)").
- [operator-ruled] Write a handoff and sync before task 2's build (verbatim: "Handoff + sync (Rec.)").
- [agent-chose] `--trigger` is required on `gz wp block`, no default, so no block is classified silently.
- [agent-chose] The block's output keeps its first line and adds a `trigger:` line, since the formatter wraps long lines.
- [agent-chose] The live-performer check its three writers repeat is recorded as an insight, not refactored inside task 1.

## Immediate Next Steps

1. Present the computed position and this picture, re-read the board's facts from the record, republish them, and review the board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) with the operator.
2. On the operator's go, build RP-12 O5 task 2 under ruling 210: one holding read in place of `is_blocked` and `is_order_blocked`, read by dispatch, the lifecycle moves, the tag verbs, the entries and both fence arms; the tag clear's stop holding its surface across orders (ending ruling 137's limit); a scope change holding the package. Update `docs/user/manpages/wp-block.md`'s interim paragraph and the kit's Mode Contract rows.
3. Close task 2 on an independent spec and quality review and re-review, every finding closed, then put its close to the operator.
4. Open task 3 (the typed resolution, ruling 13, row 10) with its held question: how an inspector's deficiency resolves before O6's buy-back.
5. Read CI on the pushed head (`gh run list --branch main --limit 3`).

## Pending Work / Open Loops

- O5 tasks 3 to 5 and O5's Gate 5; task 5 opens with whether ruling 27's independent inspection still runs (ruling 201).
- The live-performer check repeated in `work_package_run._performer_stop_order`, `mx.discrepancies._performer_order` and `mx.entries` (insight scope `rp12-o5-live-performer-check`).
- `gz wp unblock` still records the operator's ruling and reads no resolver (task 3).
- Carried from the predecessor: 9 guard canaries await review; SPEC-session-handoff-picture pieces 3 and 4 unbuilt; the size-limit fence's unread surfaces await a ruling; #1365 blocked on OBPI-0.35.0-20; #1418 needs a renormalization ruling; the open queue waits for civil rule unless an issue blocks return to service.
- Shift turnover: no tag hung (`gz wp tag show --all`: none issued), no work package in flight (`gz wp runs`: none), no ledger discrepancy line open; the contract's prose list holds 69 open, 16 blocking.

## Verification Checklist

- `uv run gz handoff resume`: the position leads, then this picture.
- `uv run -m unittest tests.test_stop_record tests.test_tag_out`: OK (35 stop tests).
- `uv run unittest-parallel -t . -s tests --buffer`: 14,534 OK.
- `uv run gz lint` and `uv run ty check src tests`: pass.
- `gh run list --branch main --limit 3`: CI on the pushed head.
- `uv run gz wp tag show --all` and `uv run gz wp runs` for the turnover.

## Evidence / Artifacts

- `docs/governance/harbor-ro12-contractor-kit.md`
- `src/gzkit/events.py`
- `src/gzkit/work_package_run.py`
- `src/gzkit/commands/wp.py`
- `src/gzkit/cli/parser_wp.py`
- `src/gzkit/mx/tag_out.py`
- `src/gzkit/schemas/ledger.json`
- `tests/test_stop_record.py`
- `docs/user/manpages/wp-block.md`
- `.gzkit/skills/gz-wp/SKILL.md`

## Settled Rulings

2684 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
