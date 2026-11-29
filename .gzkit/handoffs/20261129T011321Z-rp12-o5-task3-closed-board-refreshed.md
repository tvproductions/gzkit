---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-11-29T01:13:21Z'
agent: claude-code
session_id: 38004786-74f2-43ba-a155-b6c3ff1e082f
continues_from: .gzkit/handoffs/20261129T010318Z-rp12-o5-task3-closed-task4-next.md
---

## The Picture

### Tactical

Task 3 of RP-12 O5, the typed resolution, is closed and pushed; since its handoff the status board was refreshed and its commit counts corrected.

Next: open task 4, your acts on --attestor g0 and your verbatim words, with its opening questions one at a time.

### Operational

Did not move since `20261129T010318Z-rp12-o5-task3-closed-task4-next.md`, which last described it: 39 days out of service, 3 of 16 repair orders closed, 2 of 13 exit conditions met, RP-12 the critical path with O5 tasks 1 to 3 closed and tasks 4 and 5 to go. The mx-session lease is past half its TTL.

### Strategic

Did not move this session; `20261128T115327Z-position-built-1367-closed-rp12-o5-next.md` last described it. The road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock; the drydock's exit is the strategic act.

## Current State Summary

RP-12 O5 task 3, the typed resolution, is closed and pushed; this handoff supersedes 20261129T010318Z at the operator's word and adds what moved after it. After that handoff was synced (883926a91, main level with origin), the status board was refreshed from the record: RP-12's row now reads tasks 1 to 3 closed, the unit-test measure is 14,646 passing from a full `gz test` run in this session, and the commit counts were corrected to 433 since 2026-11-22 (99 naming a repair order), the earlier 374 and 380 having used a bare git date that git reads at the current time of day. The orientation script booked one obpi_lock_ttl_warning for the mx-session lease (796 of 1440 minutes), committed here.

## Important Context

Drydock (safe mode) is open; every act is one commit with its Task: trailer. Shift turnover, read this session: no tag issued (`gz wp tag show --all`), no work package in flight (`gz wp runs`), and only the mx-session lock held by MX session 57346836, whose lease is past half its TTL; renew it with `gz mx renew` through the gz-mx skill when the operator says. The buy-back record is not built (witness floor row 5), so the contract's list of discrepancies stands in for findings awaiting buy-back, unchanged. Count commits on the board with an explicit time (`--since=2026-11-22T00:00:00Z`), never a bare date. Task 4 replaces the operator's --ruling and --operator on an unblock with --attestor g0 and the verbatim words (ruling 32).

## Decisions Made

- [operator-ruled] Write a fresh handoff and git-sync (verbatim: "fresh handoff and git sync").
- [agent-chose] Corrected the board's commit counts to an explicit-midnight window and said so on the fact's source, rather than carrying the bare-date counts forward.

## Immediate Next Steps

1. Present the computed position and this picture, re-read the board's facts from the record, republish them, and review the board (https://claude.ai/artifact/7qER9po2RYys2iQdsFwkHJ) with the operator.
2. Open RP-12 O5 task 4, the operator's acts (ruling 32, witness floor row 14), putting its opening questions to the operator one at a time: the change order, the attachment, a hold lifted without a resolution, return to service and the repair package's close, each on --attestor g0 and the verbatim words, refused on a stamped call.
3. Build task 4 on the operator's rulings, including the lift without a resolution that a rework stop on a stopped order waits on (ruling 219's limitation) and the operator's answer refused on a stamped call.
4. Close task 4 on an independent spec and quality review and re-review, then put its close to the operator.
5. Read CI on the pushed head (`gh run list --branch main --limit 3`); 883926a91 was in progress at writing.

## Pending Work / Open Loops

- The mx-session lease is past half its TTL (obpi_lock_ttl_warning, 796 of 1440 minutes); renewal is the operator's, through the gz-mx skill.
- Task 5, O5's close: whether ruling 27's independent inspection still runs, then O5's Gate 5.
- (O) limitations of the Mode Contract row The typed resolution: same-second commits refused; at-bound subjects clear with no exit off the operator's decision; a git without diff-tree --diff-merges reads as unreadable; escalate cites no prior answer.
- Insight scope docs-anchor-slugs: em-dash heading anchors across docs/ against mkdocs' slugify.
- 38 chores overdue and 9 guard canaries awaiting operator review, unchanged.

## Verification Checklist

- `uv run gz handoff resume` prints the position and this picture.
- `git rev-list --left-right --count origin/main...HEAD` reads 0 0 after the sync.
- `gh run list --branch main --limit 3` reads CI on the pushed head.
- `uv run gz obpi lock list` shows the mx-session lease's elapsed time.

## Evidence / Artifacts

- `.gzkit/handoffs/20261129T010318Z-rp12-o5-task3-closed-task4-next.md` (the predecessor, with task 3's full account)
- `docs/governance/harbor-ro12-contractor-kit.md` (rulings 213 to 220 and the task 3 close)
- `.gzkit/ledger.jsonl` (the obpi_lock_ttl_warning row)

## Settled Rulings

2701 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
