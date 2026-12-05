---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-05T07:30:34Z'
agent: claude-code
session_id: 62d91302-704c-4a5c-b03d-bf852ed445c5
continues_from: .gzkit/handoffs/20261205T044354Z-rp12-o7-tasks1-2-closed-task3-ruled-build-next.md
---

## The Picture

### Tactical

O7 tasks 1 to 3 are closed: the turnover's views, its composition into every hangar handoff with resume's review, and now the documents-gate replay that fails a hangar handoff omitting a hung tag, with gz handoff archive --handoff as its recovery. Next: renew the lease, read CI, then task 4's coupled surfaces.

### Operational

RP-12 is the critical path: O7 tasks 4 and 5 (the coupled surfaces, the close and Gate 5), then the glossary's-home R&D run, O8 with GHI #1421, O9, the final inspections, the dock trial, the civil-rule R&D run and the sea trial. 45 days out of service, 17 of 70 open contract discrepancy lines blocking. Full-strength hexagon_tests 575 on ruling 104's line. Tautological debt 182, a drain due by mid-December. CI wall time is #1426.

### Strategic

No change since 20261203T043821Z: the road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock. O7 makes a hangar relief a governed shift turnover whose omissions the gate now refuses; the QAI persona lands at O8, and O6's QAI final inspection is owed by RP-12's return to service (ruling 267).

## Current State Summary

Resumed 20261205T044354Z (operator: proceed with these steps). O7 task 3, the documents-gate replay, built and closed on its reviews' re-reviews: the handoff-documents audit replays the ledger to each hangar handoff at its frontmatter and file-name instants (gzkit.mx.turnover TurnoverReplay, gzkit.quality _replay_corpus), each failure kind reported apart, a ledger it cannot read refused once; gz handoff archive gains --handoff PATH, a chained handoff movable since a continues_from link resolves into archive/, a kept one exiting 3. Rulings 289 to 293 booked. CI on 01ec99878 passed ubuntu and coverage-floor; its full-strength report read 581 hexagon_tests, the 12 new ones O7 task 2's tests in tests/test_handoff_cli.py: labels added (05bdb90a6), the six @covers findings joined ruling 104's line (4aec3ef18), the count now 575. Pushed; CI on the new head was queued at writing.

## Important Context

Two option framings this session rested on a capability not checked first (gz handoff archive moved by age alone); an improvement insight records it: run a verb's --help before naming it in an option. The live corpus: 235 hangar handoffs replayed, passing, about 0.4s added to the gate. Task 4 is the coupled surfaces: the gz-session-handoff skill's Shift turnover paragraph still says nothing refuses a turnover omitting a tag and that the buy-back record is not built, and its CLI list lacks gz handoff archive --handoff and --turnover-note; the validate manpage, witness-floor row 7 in the kit, and O7's Mode Contract rows (the views, the composition, the replay, the archive --handoff). The mx-session lease was at 1432 of 1440 minutes at writing: the operator renews it with gz mx renew --attestor g0.

## Decisions Made

- [operator-ruled] Proceed on the 20261205T044354Z handoff (verbatim: "proceed with these steps").
- [operator-ruled] Ruling 290: the replay places each handoff at its frontmatter and file-name instants and judges it at each (by selection: "A: Both, judged at each (Rec.)").
- [operator-ruled] Ruling 291: a refused hangar handoff is restored from its composing commit or archived alone (by selection: "A: Add --handoff to archive (Rec.)"), after the agent corrected a first framing.
- [operator-ruled] Ruling 292: a chain link resolves into archive/, so --handoff moves a chained handoff (by selection: "A: Resolve into archive/ (Rec.)").
- [operator-ruled] Ruling 293: a void of an unplaceable row applies at every instant (by selection: "A: At every instant (Rec.)").
- [operator-ruled] O7 task 3 closed, pushed, stop (by selection: "Complete, push, stop here").
- [agent-chose] Narrowed the replay's rows to tags, sessions and corrections, read once per audit.
- [agent-chose] A named handoff a guard keeps raises PolicyBreachError, so --json stdout stays one payload.

## Immediate Next Steps

1. Put the mx-session lease renewal to the operator (gz mx renew --attestor g0); it was at 1432 of 1440 minutes.
2. Read CI on the pushed head: every required job, and full-strength-report against 575 hexagon_tests.
3. Open O7 task 4, the coupled surfaces: the gz-session-handoff skill's Shift turnover and CLI list, the validate manpage, witness-floor row 7 and O7's Mode Contract rows; then its reviews and close.
4. Then task 5, the close, its inspection form put at its opening, and O7's Gate 5.
5. Keep the tautological debt under its ceiling: 182 outstanding against a ceiling falling to 182 about mid-December.

## Pending Work / Open Loops

GHI #1425 and #1426 open and unselected. Carried from O7: _stops' caught error types not shown complete by reading; _last_moves beside package_order_moves; an unreadable view also costs the exit bookmark inside the hangar; the guard refuses a turnover heading quoted in a code block; an archived handoff's own archive/<name> link dangles; the age-based archive keeps its chain guard. Insights: the constitutional_invariant schema's classification property, the append_many duplicate-object edge, and the two option-framing slips. GHI #1424 and the macOS EPERM witness race stay open. Thirteen guard canary reviews and the worktree prune are still unoffered.

## Verification Checklist

gh run list --branch main --limit 1 (the run on the synced head). uv run python -m unittest tests.test_turnover tests.governance.test_handoff_archive tests.governance.test_handoff_audit_summary (OK). uv run python -c 'from pathlib import Path; from gzkit.quality import run_handoff_document_audit; print(run_handoff_document_audit(Path(".")).stdout)' (235 hangar handoffs replayed). GZKIT_MX_FULL_STRENGTH=1 uv run gz validate --hexagon-tests (575). uv run gz obpi lock list.

## Evidence / Artifacts

The replay and archive: `src/gzkit/mx/turnover.py`, `src/gzkit/quality.py`, `src/gzkit/handoff_archive.py`, `src/gzkit/commands/handoff_archive.py`, `src/gzkit/handoff_api.py`. Tests: `tests/test_turnover.py`, `tests/governance/test_handoff_archive.py`, `tests/governance/test_handoff_audit_summary.py`. Manpage: `docs/user/manpages/handoff-archive.md`. Rulings 289 to 293: `docs/governance/harbor-ro12-contractor-kit.md`. Ruling 104's line: `docs/governance/harbor-pilotage-candidate-2026-10-15.md`.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-05T07:30:34+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

2887 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
