---
mode: CHECKPOINT
adr_id: null
branch: main
timestamp: '2026-12-29T09:50:26Z'
agent: claude-code
continues_from: .gzkit/handoffs/20261229T004128Z-ro0004-review-closed-gate5-page-next.md
---

## Current State Summary

RO-0004 is accepted and an independent inspector signed its final inspection with no finding. It waits only on the operator's own words at Gate 5, which have not been given. An unsigned red-green pair no longer holds an order (588da01e2). The operator locked how testing works; the table is in AGENTS.override.md § How testing works.

## Important Context

Any change under src, tests, data, scripts, the canonical rules or the workflows puts RO-0004's four proofs out of date, so none is made before it closes. The CI workflow runs the full suite on most pushes to main; nobody waits for it. The eight known failures keep it red.

## Decisions Made

- [operator-ruled] How testing works is locked, in drydock and in normal service: while working, the one test for what you are changing (seconds); on a push, lint plus tests for the code that changed (a minute or two); on a schedule, the full suite, failures becoming a to-do list (nobody waits); before a release, the full suite, and it must pass (once). Verbatim: "That 4-row table, that's it. That's the answer. Lock it, book it, make it etched in stone." It replaces the earlier ruling that the full suite stays at the gate.
- [operator-ruled] The GitHub workflow may stay as long as nobody waits for it (verbatim: "I don't mind the GitHub workflow as long as we don't sit around and wait for it. That's downstream. We can pick that up later.").
- [operator-ruled] A check that breaks or undoes code to see if a test fails is a chore and never blocks an order or Gate 5, in drydock and in normal service, reversing RP-12 rulings 267 and 274 (verbatim: "these should always be chores and not hold up normal design/develop flows - why is a test a feature? this is BROKEN logic.").
- [operator-ruled] The old instruction files do not all return at the exit (verbatim: "I am already SOLD, we'll reconstruct/readd these as needed.").
- [operator-ruled] The recommendations on RO-0004's open findings are accepted (verbatim: "The recommendations are fine").

## Immediate Next Steps

1. Ask the operator for Gate 5 on RO-0004 in their own words. Never write them.
2. Once it closes, bring the operator the smallest change that fits the proof rules to the testing table: a plain smoke check counts as proof, and a proof goes out of date only when something it depends on changes.
3. Put the review and inspection steps to the operator as a separate choice.
4. Then put the save-recording design problem to the operator, before the follow-up order is planned.

## Pending Work / Open Loops

- The skills and rules that still prescribe the full suite are to be fitted to the table after RO-0004 closes; AGENTS.override.md wins until then.
- Whether the CI workflow moves to a weekly schedule is left for later by the operator.
- The maintenance lease ends 2026-12-29 11:54 UTC and renews only on the operator's word.

## Verification Checklist

- uv run gz wp acceptance RO-0004-catalog-verbs-after-entry status reads ready, with no blocker.
- Do not run the full suite.

## Evidence / Artifacts

- `AGENTS.override.md`
- `docs/governance/harbor-contract-rewrite-draft-2026-12-23.md`
- `docs/governance/ro-0004-replacement-requirements-draft-2026-12-23.md`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-29T09:50:26+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0004-catalog-verbs-after-entry` (RP-0005-work-packages) accepted

## Settled Rulings

3359 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
