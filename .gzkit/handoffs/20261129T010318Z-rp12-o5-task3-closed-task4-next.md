---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-11-29T01:03:18Z'
agent: claude-code
session_id: 38004786-74f2-43ba-a155-b6c3ff1e082f
continues_from:
- .gzkit/handoffs/20261128T151206Z-rp12-o5-task2-closed-task3-next.md
- .gzkit/handoffs/20261128T151433Z-session-exit-bookmark.md
---

## The Picture

### Tactical

This session opened, built, reviewed and closed RP-12 O5 task 3, the typed resolution.

- `gz wp unblock` takes one answer from a closed list of ten fitted to the stop's trigger, the resolver's mark and evidence the record resolves; remedy authorized and escalate clear nothing. Rulings 213 to 220 booked.
- Closed: "Task 3 complete (Rec.)".

Next: open task 4, your acts on --attestor g0 and your verbatim words.

### Operational

The drydock has been out of service since 2026-10-20 (39 days). Of its 16 repair orders, 3 are closed (RP-2, RP-3, RP-9), and 2 of its 13 exit conditions are met; neither count moved this session.

- RP-12, the contractor kit, is still the critical path: O1 to O4 closed through Gate 5; O5 has tasks 1 to 3 closed, tasks 4 and 5 to go, then its Gate 5; O6 to O9 follow.
- 16 of the 69 open lines on the contract's list of discrepancies block return to service; the ledger's list holds none.

### Strategic

Did not move this session; `20261128T115327Z-position-built-1367-closed-rp12-o5-next.md` last described it. The road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock; the drydock's exit is the strategic act, and O5 is on its critical path.

## Current State Summary

RP-12 O5 task 3, the typed resolution, is closed (operator: "Task 3 complete (Rec.)"). The session resumed from the task-2 handoff, booked the proceed, refreshed the status board, put task 3's held question and four opening points to the operator (rulings 213 to 217), raised ruling 218 at the build and rulings 219 and 220 at the review, built the typed answer list on `gz wp unblock` (df342605d), repaired the independent spec and quality reviews (6eac2020c, skill fix 22780389d), passed both re-reviews, repaired their nits (5b080559a) and recorded the close on the RP-12 page (4e29ef4df). The prior session's exit bookmark (20261128T151433Z) is folded in here: it carried no open loop beyond the task-2 handoff's.

## Important Context

Drydock (safe mode) is open; every act is one commit with its Task: trailer (TASK-rp12-o5-task3-typed-resolution this session). Shift turnover, read this session: `gz wp tag show --all` printed "No tag has been issued.", `gz wp runs` printed "No work package is in flight.", and `gz obpi lock list` shows only the mx-session lock held by MX session 57346836; the buy-back record is not built (witness floor row 5), so the contract's list of discrepancies stands in for findings awaiting buy-back, unchanged this session. The implementer agent type stops at 25 turns and the reviewer types at 15: task 3's build ran in a general-purpose agent after the implementer stopped three times without writing, and the reviewers needed a resume with a tighter budget. The typed resolution lives in existing modules (events.py STOP_ANSWERS, EVIDENCE; work_package_run.py record_work_package_unblock with the CommitReader port; work_package_ledger.py Hold, remedies_rework; mx/git_commits.py GitCommitReader), since the hexagon checker refuses a new loose module. An operator's answer still carries --ruling and --operator; task 4 replaces them with --attestor g0 and the verbatim words (ruling 32).

## Decisions Made

- [operator-ruled] Proceed with the resumed handoff's advised steps (verbatim: "proceed with advised steps").
- [operator-ruled] Ruling 213, an inspector's deficiency is given the buy-back now and refused it until O6 (verbatim: "A: Seat, refuse until O6 (Rec.)").
- [operator-ruled] Ruling 214, the coordinator's mark is the open MX session's id (verbatim: "A: MX session id (Rec.)").
- [operator-ruled] Ruling 215, a held remedy is authorized, then the stop is cleared on its evidence (verbatim: "C: Authorize, then clear (Rec.)").
- [operator-ruled] Ruling 216, an escalated stop takes the pen-and-ink change or a change order on the operator's words (verbatim: "A: Pen-and-ink or change order (Rec.)").
- [operator-ruled] Ruling 217, a pen-and-ink commit is resolved by git (verbatim: "A: Git resolves it (Rec.)").
- [operator-ruled] Ruling 218, a rework remedy admits its order's dispatch, entries and footprint writes (verbatim: "A: Footprint writes too (Rec.)").
- [operator-ruled] Ruling 219, a stopping exit outranks a rework remedy (verbatim: "A: Stopping exit outranks (Rec.)").
- [operator-ruled] Ruling 220, a repeat out-of-position find under a tag remedy refuses the clear and names the find (verbatim: "A: Refuse the clear, name it (Rec.)").
- [operator-ruled] Task 3 closed (verbatim: "Task 3 complete (Rec.)").
- [operator-ruled] Write a handoff and sync before task 4's question (verbatim: "Handoff + sync (Rec.)").
- [agent-chose] A tag remedy admits the Restoration dispatch and the clear, not the coordinator's clearance, which the clear reuses; seated in ruling 218's text.
- [agent-chose] Escalate records no prior answer, since an unclear procedure takes none before it; recorded as an (O) limitation.
- [agent-chose] Both git readers carry git's first stderr line, the mx-exit output contract's form, and --end-of-options left rev-parse for want of a witness.
- [agent-chose] The dead em-dash anchor in docs/governance/arb-middleware.md was recorded as insight scope docs-anchor-slugs rather than patched, since the double-hyphen form is used across docs.

## Immediate Next Steps

1. Present the computed position and this picture, re-read the board's facts from the record, republish them, and review the board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) with the operator.
2. Open RP-12 O5 task 4, the operator's acts (ruling 32, witness floor row 14), putting its opening questions to the operator one at a time: the change order, the attachment, a hold lifted without a resolution, return to service and the repair package's close, each on --attestor g0 and the verbatim words, refused on a stamped call.
3. Build task 4 on the operator's rulings, including the lift without a resolution that a rework stop on a stopped order waits on (ruling 219's limitation) and the operator's answer refused on a stamped call.
4. Close task 4 on an independent spec and quality review and re-review, then put its close to the operator.
5. Read CI on the pushed head (`gh run list --branch main --limit 3`).

## Pending Work / Open Loops

- Task 5, O5's close: whether ruling 27's independent inspection still runs (held for its opening), then O5's Gate 5.
- (O) limitations of the Mode Contract row The typed resolution: same-second commits refused; at-bound subjects clear with no exit off the operator's decision; a git without diff-tree --diff-merges reads as unreadable; escalate cites no prior answer.
- Insight scope docs-anchor-slugs: the em-dash heading anchors across docs/ against mkdocs' slugify.
- 38 chores overdue and 9 guard canaries awaiting operator review, unchanged this session.

## Verification Checklist

- `uv run gz handoff resume` prints the position and this picture.
- `uv run -m unittest tests.test_stop_resolution tests.test_stop_record tests.test_stop_hold tests.test_tag_out tests.test_order_run tests.test_entries tests.commands.test_wp_run tests.commands.test_wp_fence tests.mx.test_mx_log` passes.
- `git log --oneline -10` shows 4e29ef4df on top; `gh run list --branch main --limit 3` reads CI on it.
- `uv run gz wp tag show --all` and `uv run gz wp runs` for the shift turnover.

## Evidence / Artifacts

- `docs/governance/harbor-ro12-contractor-kit.md` (rulings 213 to 220, the task 3 close, the Mode Contract row The typed resolution)
- `tests/test_stop_resolution.py`
- `src/gzkit/work_package_run.py`
- `src/gzkit/work_package_ledger.py`
- `src/gzkit/events.py`
- `src/gzkit/mx/git_commits.py`
- `docs/user/manpages/wp-unblock.md`
- `docs/user/manpages/wp-tag-clear.md`

## Settled Rulings

2701 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
