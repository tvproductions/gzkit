---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-12T09:06:06Z'
agent: claude-code
session_id: 48e8adde-114d-44f2-ab21-a2bd369c66b8
continues_from: .gzkit/handoffs/20261212T085903Z-through-line-holds-opencode-parked-stop-for-fresh-day.md
---

## The Picture

### Tactical

Now: after the operator stopped for the day, the session tidied what the last sync swept in: the stray patch is gone, the gz-council skill is kept, synced and documented, and a broken docs anchor is fixed. Next: on a later day, re-read the goal table with fresh eyes, then the exit re-cut and RO-0002's disposition.

### Operational

Did not move since 20261212T085903Z: 109 of 115 open contract lines block; the exit is not yet re-cut to the one goal; RO-0002 is held; the lease runs to about 08:55Z on 2026-12-13. The design council now has a skill for its round mechanics.

### Strategic

Did not move since 20261212T085903Z, which describes it: the new work structures answer gzkit's founding drift problem, harness scope is Claude and Codex with OpenCode parked, and 1.0's campaign stays parked at 7 of 30.

## Current State Summary

Continues 20261212T085903Z in the same session. After that handoff, its git sync (09c18e963) also committed three files another actor created mid-session: .gzkit/skills/gz-council (SKILL.md and agents/openai.yaml) and a root gz-council-skill.patch duplicating them. On the operator's rulings: the patch was removed (0b5ba948f); the skill was kept and its control surfaces synced through gz-agent-sync, adding the Claude and Codex mirrors, the wheel copy and its canonical hash (8fd0130a7); its missing manpage was written with nav and index entries (b675e9079); and a broken anchor the docs build reported in docs/governance/arb-middleware.md was fixed (13a3c3afe). Each is one commit with its Task trailer, pushed with the pre-push gz lint and gz check passing. No catalog, contract or RP-0012 work was done; the drydock's sequence is unchanged from 20261212T085903Z.

## Important Context

The gz-council skill came from outside this session; who wrote it is not recorded (another session, Codex or the operator). It is operator-invoked only and writes only under docs/rnd/design-council/. Lesson from the stray commit: gz git-sync --apply stages everything with git add -A, so read git status before syncing and use --no-auto-add when the tree may hold another actor's files. The anchor fix: the docs site slugifies an em-dash heading with a single hyphen (attestation-worked-example), GitHub with a double one; the arb-middleware link is a site link, so it now uses the site's slug. Double-hyphen anchors elsewhere (example output in docs/user/manpages/validate.md, the dated context-audit record, a plain-text pointer in the gz-arb skill) are not site links and were left as they are. The goal-table confirmation still waits for a day after 2026-12-12; the goal table itself is in 20261212T083615Z Important Context.

## Decisions Made

- [operator-ruled] Keep the gz-council skill and remove the root patch file (verbatim: "keep the skill, remove the patch file").
- [operator-ruled] Sync the control surfaces for the gz-council skill and commit them (verbatim: "yes, run the sync and commit it").
- [operator-ruled] Write the gz-council manpage directly rather than file a GHI for it (verbatim: "just create it").
- [operator-ruled] Fix the broken attestation worked-example anchor in arb-middleware.md (verbatim: "yes, fix the anchor link").
- [operator-ruled] Write a fresh handoff and git sync (verbatim: "write a fresh handoff and git sync").
- [agent-chose] Read "just create it" as creating the manpage, not the GHI, and said so before acting.
- [agent-chose] Wrote the charter path in the manpage as plain text, since the built site excludes docs/rnd/design-council/README.md and a link would go nowhere.

## Immediate Next Steps

1. On a day after 2026-12-12, present the goal table from 20261212T083615Z Important Context to the operator and ask whether it still reads right; book any change on their words.
2. Only once the goal holds: put to the operator whether the drydock's exit is re-cut to the goal's test of done, and what becomes of the blocking contract lines that do not serve it.
3. Put RO-0002's disposition to the operator: finish it (human review question 2, the __main__-guard finding, final inspection, Gate 5) or set it aside, judged against the goal.
4. With the operator, design the order of work for the two heart rows first (catalog admission of an outcome and its REQs; the task as a record bound to its REQ or FIX), then the outer containers.

## Pending Work / Open Loops

- RO-0002-landed-work-close stays commenced and on hold: human review question 2 unanswered; the __main__-guard quality finding in tests/test_order_ledger_landed.py undisposed.
- The MX session lease runs 24 hours from about 08:55Z on 2026-12-12; renew on the operator's word if work continues past it.
- Design council round 0001 stays open; the gz-council skill now runs its mechanics; Opus writes no seat answer.
- GHI #1450 and GHI #1451 stay attached to RP-0012 without orders.
- Carried: GHIs #1443 to #1448 (five pre-existing full-suite failures); GHI #1449 (nested reviewer sessions write repo handoffs); 115 open contract lines, 109 blocking; AGENTS.md still describes only the old ADR/OBPI world.
- The orientation hook text runs over its 4000-byte budget (4977 B at session start, data/instructions_files_budget.json injected_hook_text); no tracking GHI was found this session.
- The skill audit still carries 19 non-blocking warnings (oversized skill bodies, aging last_reviewed dates), none for gz-council.

## Verification Checklist

- uv run gz handoff resume prints the position and this handoff's steps.
- uv run gz obpi lock list shows mx-session ACTIVE with time left on its lease.
- uv run gz skill audit reports nothing for gz-council and 0 blocking issues.
- uv run mkdocs build --strict reports no missing anchors.
- git rev-list --left-right --count origin/main...HEAD reads 0 0 after the sync.

## Evidence / Artifacts

- `.gzkit/skills/gz-council/SKILL.md`: the kept skill, canonical.
- `.claude/skills/gz-council/SKILL.md`: its Claude mirror from the sync.
- `.agents/skills/gz-council/SKILL.md`: its Codex mirror from the sync.
- `docs/user/skills/gz-council.md`: the new manpage.
- `docs/governance/arb-middleware.md`: the fixed anchor link.
- `.gzkit/handoffs/20261212T083615Z-drydock-goal-work-structures-table.md`: the goal table to confirm next.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-12T09:06:06+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0002-landed-work-close` (RP-0012-contractor-kit) commenced

## Settled Rulings

3121 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
