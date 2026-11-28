---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-11-28T15:12:06Z'
agent: claude-code
session_id: d89dcb62-3946-4865-bebf-c64b3630806b
continues_from: .gzkit/handoffs/20261128T140242Z-rp12-o5-task1-closed-task2-next.md
---

## The Picture

### Tactical

This session built, reviewed and closed RP-12 O5 task 2, the hold's reach. Task 3, the typed resolution, is next, opening on its held question.

- Task 2: one holding read for every act; a surface stop holds the live orders that touch its surface, a package stop its package and orders, and every refusal names the unblock on the stop's own run. Rulings 211 and 212 booked at its reviews. Closed: "Task 2 complete".
- A fence self-lock met mid-build was recovered at the operator's word and recorded as an insight.

Next: put task 3's question to the operator, how an inspector's deficiency resolves before O6's buy-back.

### Operational

The drydock has been out of service since 2026-10-20 (38 days). Of its 16 repair orders, 3 are closed (RP-2, RP-3, RP-9), and 2 of its 13 exit conditions are met; neither count moved this session.

- RP-12, the contractor kit, is still the critical path: O1 to O4 closed through Gate 5; O5 has tasks 1 and 2 closed, tasks 3 to 5 to go, then its Gate 5; O6 to O9 follow.
- RP-14's later tranches and RP-13's retrofit still wait on the kit.
- 16 of the 69 open lines on the contract's list of discrepancies block return to service; the ledger's list holds none.

### Strategic

Did not move this session; `20261128T115327Z-position-built-1367-closed-rp12-o5-next.md` last described it. The road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock; the drydock's exit is the strategic act, and O5 is on its critical path.

## Current State Summary

This session resumed handoff `20261128T140242Z-rp12-o5-task1-closed-task2-next.md` (ruling booked: "yes, build task 2"), refreshed the status board's position facts, and built, reviewed and closed RP-12 O5 task 2, the hold's reach.

- One holding read, `gzkit.work_package_ledger.holds` (with `is_held`, `standing_stop`, `hold_refusal` and the `Hold` model), replaced `is_blocked` and `is_order_blocked` for dispatch, the package and order lifecycle moves, the tag hang, clearance and clear, the maintenance record's entries, `gz wp runs`, `gz wp unblock --json` and both arms of the production-write fence.
- An order stop holds its order; a package stop, a scope change booked on its order among them, holds the package and every order in it; a surface stop holds every live order with a tag on its surface and, on a `path:` surface, every live order whose package's sealed footprint covers the path (rulings 210 and 211). The tag clear's out-of-position stop now holds its surface across orders, ending ruling 137's limit.
- Independent spec and quality reviews, their repairs, two re-review rounds; rulings 211 and 212 booked at the reviews. Every finding repaired or recorded as an (O) limitation of the kit's Mode Contract row "The hold's reach".
- Closed by the operator: "Task 2 complete" (`9cb48dd50`).

## Important Context

- The fence imports the holding read. Removing a symbol `gzkit.work_package_fence` or its imports read, in one edit, makes the write hook's fence check raise and hold every production write (rulings 148 and 157), and the half-edited file can then not be repaired through Edit. Add the new read, move the callers, remove the old one last (insight scope `rp12-o5-fence-self-lock`).
- A stop still stands on one run, its order or its package, and only `gz wp unblock` on that run lifts it (ruling 59). An order a stop reaches from another run has no block of its own: its unblock is refused, and every refusal, the fence's included, names the unblock on the stop's own run.
- `_is_live` in `work_package_ledger` imports `gzkit.order_ledger` inside the call (cycle avoidance, `# noqa: PLC0415`), since `order_ledger` imports `hold_refusal` from it.
- Until task 3, `gz wp unblock` reads no resolver, and one unblock on a run lifts whatever stop stands there.
- Drydock rules hold: no `gz check` per act (ruling 202), no failing-test-first owed (ruling 201); task 2's repair tests were nonetheless run red against the prior build in a scratch worktree.
- Shift turnover (MX session `57346836-b4d2-414f-b5b1-04898f13456f`, the holder of every tag): `uv run gz wp tag show --all` reads no tag issued; `uv run gz wp runs` reads no package in flight; `uv run gz obpi lock list` reads the `mx-session` lock alone. The buy-back record is not built, so findings awaiting buy-back were read from the lock list and the contract's list of discrepancies (16 blocking, 69 open, unchanged).
- Workflow fronts: the drydock's critical path is RP-12; the campaign stays parked behind it.

## Decisions Made

- [operator-ruled] Build task 2 on the resumed handoff (verbatim: "yes, build task 2").
- [operator-ruled] Revert the uncommitted edit that locked the fence and rebuild add-new, migrate, remove-old (verbatim: "yes").
- [operator-ruled] Ruling 211, a live order is one not closed or one Gate 5 paused while a carried tag still hangs (verbatim: "A").
- [operator-ruled] Ruling 212, an unparsable row the holding read reads holds the tree and the fence names the read's own void (verbatim: "A").
- [operator-ruled] Task 2 closed (verbatim: "Task 2 complete").
- [operator-ruled] Write a handoff and sync before task 3's question (verbatim: "Handoff + sync (Rec.)").
- [agent-chose] The holding read lives in `gzkit.work_package_ledger`, which already reads tags and the sealed footprint and which the order modules import, so no new loose module meets the hexagon checker.
- [agent-chose] A surface stop holds orders and not a package's own moves; an order held from another run may still take a stop of its own, the second-block refusal reading only the run's own stop.
- [agent-chose] An exact-spelling surface match (quality finding F4) left for O8, since only a surveillance hold reaches it and those are refused until O8; recorded as an (O) limitation.

## Immediate Next Steps

1. Present the computed position and this picture, re-read the board's facts from the record, republish them, and review the board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) with the operator.
2. Open RP-12 O5 task 3, the typed resolution (ruling 13, row 10), with its held question put to the operator: how an inspector's deficiency resolves before O6's buy-back.
3. Build task 3 on the operator's rulings: `gz wp unblock` taking one answer fitted to the trigger, the resolver's mark and ledger-resolved evidence, refused from anyone but the named resolver; escalate clearing nothing and handing the stop to the operator. It ends the Mode Contract limitation that one unblock lifts whatever stop stands on a run.
4. Close task 3 on an independent spec and quality review and re-review, then put its close to the operator.
5. Read CI on the pushed head (`gh run list --branch main --limit 3`).

## Pending Work / Open Loops

- RP-12 O5 tasks 3 to 5 (the typed resolution, the operator's acts, the close under ruling 201), then O5's Gate 5; O6 to O9 follow.
- O8 owns the surface-spelling limit: a surveillance hold's surface compared on its own spelling when no tag is written that way.
- The status board's position facts were refreshed at session start; the commit counts have moved since and are re-read at the next resume.
- The live-performer check repeated by three writers stays insight scope `rp12-o5-live-performer-check`, from task 1.

## Verification Checklist

- `uv run gz handoff resume` for the computed position.
- `git log --oneline 255b4d4cf..HEAD` lists task 2's commits, `fd4dfd243` to `9cb48dd50`.
- `uv run -m unittest tests.test_stop_hold tests.test_order_run tests.test_tag_out tests.test_entries tests.commands.test_wp_fence` passes.
- `uv run gz lint` and `uv run ty check src` pass.
- `gh run list --branch main --limit 3` reads CI on the pushed head.

## Evidence / Artifacts

- `src/gzkit/work_package_ledger.py` (the holding read), `src/gzkit/work_package_fence.py`, `src/gzkit/work_package_run.py`, `src/gzkit/order_ledger.py`, `src/gzkit/mx/tag_out.py`, `src/gzkit/mx/entries.py`, `src/gzkit/commands/wp.py`.
- `tests/test_stop_hold.py` (new), `tests/test_order_run.py`, `tests/test_tag_out.py`.
- `docs/governance/harbor-ro12-contractor-kit.md` (rulings 211 and 212, the Mode Contract row "The hold's reach", O5's task cut status), `docs/user/manpages/wp-block.md` and the hold's other manpages.
- Commits `fd4dfd243`, `670df8814`, `343795c55`, `3068a7994`, `2f657e547`, `05f4d0834`, `0615c34e8`, `9cb48dd50`.
- Insight scope `rp12-o5-fence-self-lock` in `.gzkit/insights/agent-insights.jsonl`.

## Settled Rulings

2690 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
