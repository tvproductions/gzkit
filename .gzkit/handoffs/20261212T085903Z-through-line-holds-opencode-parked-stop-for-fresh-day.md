---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-12T08:59:03Z'
agent: claude-code
session_id: 48e8adde-114d-44f2-ab21-a2bd369c66b8
continues_from:
- .gzkit/handoffs/20261212T084226Z-founding-reading-through-line-council-round-0001.md
- .gzkit/handoffs/20261212T084435Z-session-exit-bookmark.md
---

## The Picture

### Tactical

Now: the session renewed the drydock's lease and settled two questions: the founding through-line holds, and OpenCode stays a parked future target while Claude and Codex are what gzkit supports. The operator stopped for the day. Next: on a later day, re-read the goal table with fresh eyes, then the exit re-cut and RO-0002's disposition.

### Operational

Did not move since 20261212T083615Z: 109 of 115 open contract lines block; the exit is not yet re-cut to the one goal; RO-0002 is held; the lease now runs 24 hours from about 08:55Z on 2026-12-12. The re-cut waits on the goal-table confirmation.

### Strategic

Confirmed: gzkit is cognitive infrastructure so a human and an agent do real work together without drifting from the human's intent; the release-pegged ADR was the founding drift and the new work structures are its answer, which the operator affirmed this session. The harness scope is settled as Claude and Codex, OpenCode parked. 1.0's campaign stays parked at 7 of 30.

## Current State Summary

Resumed from 20261212T084226Z (Fresh, 0 commits since it landed). Folded the mechanical exit bookmark 20261212T084435Z, which carried nothing beyond the session boundary. The MX session lease stood at 1435 of 1440 minutes; on the operator's word it was renewed through the gz-mx skill (gz mx renew --attestor g0, exit 0; lock mx-session ACTIVE at 0 of 1440 minutes). The operator ruled that the founding through-line holds, booked as handoff_resume_decided proceed on 20261212T084226Z. The OpenCode discrepancy was investigated first-hand and put to the operator, who ruled option B. The operator then chose to stop for the day so the goal table is re-read on a fresh day. No code, catalog, contract or doc edits were made this session; the only writes are ledger events through gz verbs and this handoff.

## Important Context

OPENCODE, the record as read 2026-12-12: the predecessor handoff said no ruling, AGENTS.md or data/vendor-manifest.json mentions OpenCode. That was true of those three surfaces only. OpenCode also appears as: ADR-pool.vendor-alignment-opencode (Pool, written 2026-03-15); a disabled vendor slot in .gzkit/manifest.json and src/gzkit/config.py (enabled false, surface_root .opencode, no sync output); docs/governance/rnd-discipline.md line 157 (written 2026-09-16, after the 2026-08-29 ruling), which cites opencode as 'a future target, keep' with the pool ADR as its durable record; that quote is not a booked ruling. The only record saying gzkit targets three harnesses now was the retired evaluation brief, deleted from the tree by 2a1938938, so nothing in the live tree needs correcting. Ruling B reconciles every record: Claude and Codex are what gzkit supports (2026-08-29 stands); OpenCode stays a parked future target held by its pool ADR and the disabled slot. THE GOAL TABLE: the drydock's one goal and its old/new table are carried in full in 20261212T083615Z Important Context; re-read it from there, not from memory. The goal-table confirmation was set for a fresh day so the operator reads it with fresh eyes; it was accepted at 08:36Z on 2026-12-12, so the next session on a later day meets that condition. The exit re-cut rests on the goal holding and partly reverses the 2026-12-06 no-shortcuts ruling, so it is the operator's call alone and comes after the confirmation.

## Decisions Made

- [operator-ruled] Renew the MX session lease before it lapsed (verbatim: "yes, renew the lease").
- [operator-ruled] The founding through-line holds: the new work structures answer the founding x.y.z drift problem (verbatim: "yes, the through-line holds").
- [operator-ruled] OpenCode: Claude and Codex are supported; OpenCode stays parked as a future target, held by ADR-pool.vendor-alignment-opencode and the disabled vendor slot; the retired brief's three-harness claim was the error (verbatim: "B").
- [operator-ruled] Stop for the day: write a handoff carrying the session's rulings and git sync; the goal-table confirmation opens the next session on a fresh day and the exit re-cut follows only once the goal holds (verbatim: "A").
- [agent-chose] Booked the through-line ruling with gz handoff decide as proceed on 20261212T084226Z, since the operator was working its advised steps.
- [agent-chose] Made no edit for the OpenCode ruling: the only record carrying the wrong claim is already deleted, and the ruling is recorded by this handoff.

## Immediate Next Steps

1. On a day after 2026-12-12, present the goal table from 20261212T083615Z Important Context to the operator and ask whether it still reads right; book any change on their words.
2. Only once the goal holds: put to the operator whether the drydock's exit is re-cut to the goal's test of done, and what becomes of the blocking contract lines that do not serve it.
3. Put RO-0002's disposition to the operator: finish it (human review question 2, the __main__-guard finding, final inspection, Gate 5) or set it aside, judged against the goal.
4. With the operator, design the order of work for the two heart rows first (catalog admission of an outcome and its REQs; the task as a record bound to its REQ or FIX), then the outer containers.

## Pending Work / Open Loops

- RO-0002-landed-work-close stays commenced and on hold: human review question 2 unanswered; the __main__-guard quality finding in tests/test_order_ledger_landed.py undisposed.
- The MX session lease was renewed at about 08:55Z on 2026-12-12 for 24 hours; renew again on the operator's word if work continues past it.
- Design council round 0001 stays open; Opus writes no seat answer.
- GHI #1450 and GHI #1451 stay attached to RP-0012 without orders.
- Carried: GHIs #1443 to #1448 (five pre-existing full-suite failures); GHI #1449 (nested reviewer sessions write repo handoffs); 115 open contract lines, 109 blocking; AGENTS.md still describes only the old ADR/OBPI world.
- The orientation hook text runs over its 4000-byte budget (4977 B at session start, data/instructions_files_budget.json injected_hook_text); it announces itself and is untracked by any GHI found this session.

## Verification Checklist

- uv run gz handoff resume prints the position and this handoff's steps.
- uv run gz obpi lock list shows mx-session ACTIVE with time left on its lease.
- uv run gz handoff rulings --search OpenCode returns the ruling B entry.
- git rev-list --left-right --count origin/main...HEAD reads 0 0 after the sync.

## Evidence / Artifacts

- `.gzkit/ledger.jsonl`: the mx lease renewal and the handoff_resume_decided event for 20261212T084226Z.
- `.gzkit/handoffs/20261212T083615Z-drydock-goal-work-structures-table.md`: the goal table to confirm next.
- `docs/design/adr/pool/ADR-pool.vendor-alignment-opencode.md`: OpenCode's parked record.
- `docs/governance/rnd-discipline.md`: line 157, the future-target precedent.
- `.gzkit/manifest.json`: the disabled opencode vendor slot.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-12T08:59:03+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0002-landed-work-close` (RP-0012-contractor-kit) commenced

## Settled Rulings

3116 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
