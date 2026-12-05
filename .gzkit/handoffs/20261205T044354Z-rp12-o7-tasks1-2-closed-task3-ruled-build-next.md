---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-05T04:43:54Z'
agent: claude-code
session_id: 62d91302-704c-4a5c-b03d-bf852ed445c5
continues_from: .gzkit/handoffs/20261204T073808Z-rp12-o6-gate5-attested-ghi1420-closed-o7-next.md
---

## The Picture

### Tactical

O7 tasks 1 and 2 are closed: the shift turnover's three views read as the ledger stood at an instant, composed into every hangar handoff (this one is the first to carry it), and reviewed at resume against the views read now. Task 3, the documents-gate replay, is opened and ruled (no cutover); its build is next, then its reviews and close.

### Operational

RP-12 is the critical path: O7 tasks 3 to 5 (the replay, the coupled surfaces, the close and Gate 5), then the glossary's-home R&D run, O8 with GHI #1421, O9, the final inspections, the dock trial, the civil-rule R&D run and the sea trial. 45 days out of service, 17 of 70 open contract discrepancy lines blocking. Tautological debt 182 against a ceiling falling about two-thirds of an op a day; another drain is due by mid-December. CI wall time is tracked as #1426.

### Strategic

No change since 20261203T043821Z: the road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock. O7 makes a session relief inside the hangar a governed shift turnover; the QAI persona that signs inspections lands at O8, and O6's QAI final inspection is owed by RP-12's return to service (ruling 267).

## Current State Summary

Resumed 20261204T073808Z (CI on de73e24ac green, lease renewed by the operator). Tautological drain: four ops in tests/governance/test_invariants.py through gzkit.schemas.load_schema, debt 182 against ceiling 188 (f2245e59a). RP-12 O7 opened: task cut approved (1dd06e14e). Task 1, the three turnover views as of an instant (gzkit.mx.turnover, read_turnover and ledger_at), closed on its reviews' re-reviews with rulings 283 to 286. Task 2, Shift Turnover composed into every hangar handoff (create_handoff, gz handoff create --turnover-note) and resume's handed-over-vs-now review, closed on its reviews' re-reviews with rulings 287 and 288. Task 3, the documents-gate replay, opened with ruling 289 (no cutover); its build has not started. All pushed before this handoff; this handoff is the first to carry a composed Shift Turnover.

## Important Context

Task 3 builds the replay inside the handoff-documents gate (gzkit.quality run_handoff_document_audit): for each hangar handoff, one written while an MX session was open per the ledger's mx_session_opened and mx_session_closed rows at its timestamp, read_turnover(ledger, ts).tags must all appear in the handoff's turnover, read with handoff_api._turnover_body and mx.turnover.parse_turnover; a missing turnover names no tag (ruling 289). No tag was ever issued, so no existing handoff can fail; the refusal must be shown red then green with a seated tag. The turnover heading pattern is handoff_api._TURNOVER_HEADING_RE, one pattern for guard, count and reader: reuse it, never _section_body, which the reviews showed a forged heading can fool. Reviewers are read-only subagents capped at 15 turns: brief them narrowly and ask for the report early. gz arb red grades a commit's hunks with that commit's own tests; a test-only commit cannot be graded, so kill a survivor by mutating it in place under a fresh PYTHONPYCACHEPREFIX and restoring. Task 4 must fix the gz-session-handoff skill's Shift turnover paragraph, which still says nothing refuses a turnover omitting a tag and that the buy-back record is not built.

## Decisions Made

- [operator-ruled] Small tautological drain first, then open O7 (verbatim: "small drain first, then open O7").
- [operator-ruled] O7's task cut approved (by selection: "A: Approve, start task 1 (Rec.)").
- [operator-ruled] Ruling 283: the turnover's orders are every commenced or accepted order with its stops (by selection: "A: Commenced to closed (Rec.)").
- [operator-ruled] Ruling 284: the findings awaiting buy-back are the open inspector's lines alone (by selection: "A: Inspector's lines only (Rec.)").
- [operator-ruled] Ruling 285: the views read the ledger as it stood at the instant (by selection: "A: Ledger as it stood at T (Rec.)").
- [operator-ruled] Ruling 286 amends 285: an unparseable row a void names is dropped, an unparseable correction is inert (by selection: "A: Amend 285 (Rec.)").
- [operator-ruled] O7 task 1 closed (by selection: "Task 1 complete (Rec.)").
- [operator-ruled] Ruling 287: every hangar handoff carries the turnover, a checkpoint included (by selection: "A: Every mode carries it (Rec.)").
- [operator-ruled] Ruling 288: resume renders the turnover handed over vs now (by selection: "A: Handed over vs now (Rec.)").
- [operator-ruled] O7 task 2 closed (by selection: "Task 2 complete (Rec.)").
- [operator-ruled] Ruling 289: the replay judges every hangar handoff by one rule, no cutover (by selection: "A: No cutover (Rec.)").
- [operator-ruled] Write a fresh handoff and git-sync (by selection: "Handoff + git sync (Rec.)").
- [agent-chose] Put the turnover's views, rendering, parsing and review in gzkit.mx.turnover and kept the CLI adapter to rendering.
- [agent-chose] A view unreadable at resume is reported on the review, never raised; ruling 19's refusal governs the write.

## Immediate Next Steps

1. Read CI on the pushed head: every required job, and full-strength-report against 569 hexagon_tests.
2. Build O7 task 3: the replay in the handoff-documents gate, the refusal shown red then green with a seated hung tag, then independent spec and quality reviews.
3. Put task 3's close to the operator, then open task 4, the coupled surfaces: the gz-session-handoff skill's Shift turnover, the handoff and validate manpages, witness-floor row 7 and O7's Mode Contract rows.
4. Then task 5, the close, its inspection form put at its opening, and O7's Gate 5.
5. Keep the tautological debt under its declining ceiling: 182 outstanding, the ceiling reaching 182 about mid-December.

## Pending Work / Open Loops

GHI #1425 (ledger walker admits unknown nested keys) and GHI #1426 (CI wall time) are open and unselected. Insights recorded this session: the constitutional_invariant schema carries a classification property its model lacks, and an append_many duplicate-object edge. Carried from O7 tasks 1 and 2: _stops' caught error types not shown complete by reading; _last_moves beside package_order_moves; inside the hangar an unreadable view also costs the exit bookmark, reported not raised; the guard refuses a turnover heading quoted in a code block. GHI #1424 and the macOS EPERM witness race stay open. Thirteen guard canary reviews and the worktree prune (prunable worktrees and gzkit-red bases) are still unoffered. Shift turnover: no tag issued, no work package in flight, only the mx-session lock, renewed this session.

## Verification Checklist

gh run list --branch main --limit 1 (the run on the synced head). uv run python -m unittest tests.test_turnover tests.test_handoff_cli (OK). uv run gz handoff resume shows the shift turnover review. uv run python .gzkit/chores/decommission-tautological-tests/check_debt_target.py (182 under the day's ceiling). uv run gz obpi lock list (mx-session).

## Evidence / Artifacts

The turnover module and its tests: `src/gzkit/mx/turnover.py`, `tests/test_turnover.py`. The composition and review: `src/gzkit/handoff_api.py`, `src/gzkit/commands/handoff.py`. Manpages: `docs/user/manpages/handoff-create.md`, `docs/user/manpages/handoff-resume.md`. Rulings 283 to 289 and O7's task cut: `docs/governance/harbor-ro12-contractor-kit.md`. The drain: `tests/governance/test_invariants.py`, `data/tautological_test_baseline.json`.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-05T04:43:54+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

2881 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
