---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-22T00:59:28Z'
agent: claude-code
session_id: f3bf64c6-c413-4095-9ade-7d66e25147b4
continues_from: .gzkit/handoffs/20261221T233800Z-opus-5-6-anchored-course-purpose-audit-next.md
---

## The Picture

### Tactical

Nothing was built. This session synced local `main` to `83aadd54e`, the chat session's hand-written handoff, and the operator confirmed its 13 operator-ruled entries as their own words; this handoff continues from it, so they are now booked in the rulings store. The MX lease lapsed about 2026-12-21T23:52Z. Next, on the operator's word: renew the lease, then the read-only purpose audit of every open line.

### Operational

The course is now the one `20261221T233800Z-opus-5-6-anchored-course-purpose-audit-next.md` sets out, with its rulings booked: the purpose audit (one read-only pass); the contract renegotiated in one sitting; the heavy checks moved to chores and CI renegotiated; the model-card chore for Opus 5.6; then the build in the order of work of 2026-12-16, called by repair package, with the path layer dropped. The contract itself still reads in paths (§ Rulings of 2026-12-20) until it is renegotiated. 44 lines block return to service.

### Strategic

The operator's exit test, now booked (verbatim): "if mx exit doesn't emerge with the full replacement ALM taxonomy in place and ready to go, then we've missed the purpose entirely." The drydock exists to land the taxonomy of requirements model § 13 so ordinary work runs on it; heavy checks belong on settled code at the operator's cadence.

## Current State Summary

This session (`f3bf64c6-c413-4095-9ade-7d66e25147b4`), asked for a handoff and a git sync after `6d9e518e2`, found `origin/main` one commit ahead.

- `83aadd54e` chore(handoff), from a Claude chat session (Fable 5.2): `20261221T233800Z-opus-5-6-anchored-course-purpose-audit-next.md`, continuing from `20261221T082551Z-path1-intake-accepted-admissions-or-path2-next.md`. It was written by hand, not by `gz handoff create`, so its 13 operator-ruled entries were not in the rulings store.
- `gz git-sync --apply --no-auto-add` fast-forwarded local `main` to `83aadd54e`; nothing was pushed by that step.
- The operator confirmed the 13 entries as their own words and asked that they be booked. This handoff continues from that document, and `gz handoff create` booked them on writing it.
- The commit's authorship defect is recorded as an insight (2026-12-22T00:58:59Z).
- No code, contract line or test changed. The full unit tier has still not been rerun since RP-11's repairs.

## Important Context

- Read `20261221T233800Z-opus-5-6-anchored-course-purpose-audit-next.md` in full before acting: its § Important Context carries the operator's doubt about the rulings store, the system-card leads for Opus 5.6 (leads only, for the `frontier-model-card-currency` chore to confirm), six proposed guards, and the operator's place in the work. The guards and the ordering are that session's proposals; only its operator-ruled entries are rulings.
- The contract still names five paths and keeps the canary findings among the exit criteria. Those stand as the record until the renegotiation, which the operator ruled is one of the first courses of action; do not amend line by line ahead of it.
- Canaries and mutants run only as chores, on settled code, at the operator's cadence. Add none, and route nothing through them.
- The previous handoff's next steps (`20261221T082551Z`) are superseded by the chat handoff's order; RP-11's admissions are now step 6.1, after the audit and the renegotiation.
- The operator stays in design, structure and code: put the meaning of terms, failure handling and each package's design to them.
- MX lease lapsed about 2026-12-21T23:52Z; renewal needs the operator's word through the gz-mx skill.
- `gz git-sync --apply --no-auto-add` commits whatever is staged: check `git diff --cached --name-only` first.

## Decisions Made

- [operator-ruled] A handoff written and the repository synced (verbatim: "handoff and git sync").
- [operator-ruled] The 13 operator-ruled entries of `20261221T233800Z-opus-5-6-anchored-course-purpose-audit-next.md` confirmed as the operator's words and booked (verbatim: "yes, they're my words — book them").
- [agent-chose] Fast-forwarded to the remote commit rather than writing a handoff that forked the chain around it.
- [agent-chose] Did not book `gz handoff decide` proceed on the chat handoff: the operator confirmed its words, not its advised steps.

## Immediate Next Steps

1. Put the renewal of the lapsed MX lease to the operator through the gz-mx skill (`uv run gz mx renew --attestor g0`, on the operator's word). Stop until ruled.
2. The purpose audit, read-only, one pass, as `20261221T233800Z-opus-5-6-anchored-course-purpose-audit-next.md` step 2 sets it out: one verdict per open line (SERVES, TRAVELS or STRAY) with its reason, the two lists, one table returned in the session, no file changed, and a second reader asked only where it disagrees.
3. The contract renegotiated in one sitting, drafted for the operator (that handoff's step 3), with the two questions about the rulings store.
4. One proposal for moving heavy checks to chores and renegotiating CI (its step 4); change nothing before the ruling.
5. The model-card chore for Opus 5.6 and Sonnet 5.6 (its step 5); then the build by repair package in the order of work of 2026-12-16 (its step 6).

## Pending Work / Open Loops

- The authorship defect of `83aadd54e` (author and committer `Claude <noreply@anthropic.com>`, no hooks run); recorded as an insight; a CI check of commit identity is one possible fix, for the operator to rule.
- Everything in the chat handoff's § Pending Work stands: modes, the canonical store and its mirrors, the rulings store's missing author field and the question of ledger events, the strategic map's campaign page, the writing log.
- Carried from `20261221T082551Z`: RP-11's two carried lines (the 25 `@covers` findings; the hand-written replacement case for the work-path package), the 11 unit-tier failures at HEAD, the work-structure draft (untracked), eight skills past review age, the capability writer's review leftovers, the parked `stash@{0}`, 40 overdue chores.

## Verification Checklist

- `git rev-list --left-right --count origin/main...HEAD` reads `0 0` after this handoff is pushed.
- `git log --oneline -3` shows this handoff's commit above `83aadd54e` and `6d9e518e2`.
- `uv run gz handoff rulings --search "OUT OF DRYDOCK"` returns the canaries-as-chores ruling.
- `uv run gz handoff resume` names this file and reports 44 blocking contract lines.
- The session orientation's MX hangar section shows whether the lease has been renewed.

## Evidence / Artifacts

- `.gzkit/handoffs/20261221T233800Z-opus-5-6-anchored-course-purpose-audit-next.md`
- `.gzkit/handoffs/20261221T082551Z-path1-intake-accepted-admissions-or-path2-next.md`
- `.gzkit/handoffs/rulings.jsonl`
- `.gzkit/insights/agent-insights.jsonl`, `.gzkit/ledger.jsonl`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-22T00:59:28+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3256 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
