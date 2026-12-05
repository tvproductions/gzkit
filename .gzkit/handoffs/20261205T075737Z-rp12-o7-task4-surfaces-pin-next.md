---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-05T07:57:37Z'
agent: claude-code
session_id: 62d91302-704c-4a5c-b03d-bf852ed445c5
continues_from: .gzkit/handoffs/20261205T073034Z-rp12-o7-task3-closed-task4-next.md
---

## The Picture

### Tactical

O7 task 4 is half done: the constitution clause, the skill, the runbooks and witness-floor row 7 are landed; ruling 295's pin of the replay and O7's Mode Contract rows remain, then task 4's reviews. CI's red on 5cfcd72f6 is fixed; a hexagon-test rise to 626 from task 2's import is the first repair next session.

### Operational

RP-12 is the critical path: O7 task 4 (the pin, the Mode Contract rows, reviews), task 5 and O7's Gate 5, then the glossary's-home R&D run, O8 with GHI #1421, O9, the final inspections, the dock trial and the sea trial. 45 days out of service, 17 of 70 contract lines blocking. Full-strength hexagon_tests 626, 51 above the recorded line. Tautological debt 182; dependency-currency's scan is stale.

### Strategic

No change since 20261203T043821Z: the road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock. O7 makes a hangar relief a governed shift turnover, refused by gz check when it omits a tag, and the constitution now says the record is validated while the briefing gates no work.

## Current State Summary

Resumed 20261205T073034Z (operator: renew. proceed with those steps); the lease renewed for 24h (it had just expired, booked once). O7 task 4 opened: ruling 294 landed W49's constitution clause 'the record is validated; the briefing gates no work' in command-doctrine.md (75260b49a); the gz-session-handoff skill 7.11.0, both runbooks and witness-floor row 7 updated (20b44423b); ruling 295 pins the replay fatal in the hangar in its own gz check step, its build deferred to next session by the operator. CI on 5cfcd72f6 failed coverage-floor on three cli-alignment tests: ruling 291's record quoted the declined gz handoff recompose verb; fixed with the command-shape skip (21642dcdc), the three modules passing locally. New defect found: full-strength hexagon_tests is 626, not 575.

## Important Context

The hexagon rise is O7 task 2's: handoff_api imports gzkit.mx.turnover, whose chain reaches a mapped hexagon region, so tests/governance/test_handoff_archive.py became held (51 findings, its pre-existing tests included); an insight records it. Ruling 295's pin needs a new gz check step (for example 'Handoff turnover replay') at CRITICAL level calling the replay alone, split out of run_handoff_document_audit, with its full enforcement floor: the QC binding in src/gzkit/qc_binding.py, a negative control builder and entrypoint in src/gzkit/governance/trust_audits/_qc_negative_controls.py and _qc_nc_entrypoints.py, its population and exemption declarations, data/check_step_concurrency.json, and a guard canary in data/guard_canaries.json that the operator reviews (gz canary review); the grandfather files take no new entry by their rules. The scheduled dependency-currency check fails: its scan record is 3 days past its 1-day period.

## Decisions Made

- [operator-ruled] Renew the lease and proceed on 20261205T073034Z (verbatim: "renew. proceed with those steps").
- [operator-ruled] Ruling 294: W49's constitution clause lands in O7 task 4 (by selection: "A: Land it in task 4 (Rec.)").
- [operator-ruled] Ruling 295: the replay is pinned by level, fatal inside the hangar, in its own gz check step (by selection: "A: Pin it, fatal in hangar (Rec.)").
- [operator-ruled] Commit task 4's finished surfaces, hand off, build the pin next session (by selection: "A: Commit, hand off, pin next (Rec.)").
- [agent-chose] Kept ruling 291's record verbatim and marked its line with the command-shape skip rather than rewording the declined option.

## Immediate Next Steps

1. Read CI on the pushed head: coverage-floor must pass now; read full-strength-report's hexagon count.
2. Repair the hexagon rise (575 to 626): find the import in gzkit.mx.turnover's chain that reaches a mapped region and inject or move it, or put the held tests to the operator for ruling 104's line.
3. Build ruling 295's pin: a CRITICAL gz check step for the replay alone, with its QC binding, negative control, population and exemption declarations, concurrency entry and a guard canary for the operator's review.
4. Write O7's Mode Contract rows (the composition, the replay at on/on), then task 4's independent spec and quality reviews and close; then task 5 and O7's Gate 5.
5. Run the dependency-currency chore (its scan record is past its period) and keep the tautological debt under its ceiling (182).

## Pending Work / Open Loops

GHI #1425 and #1426 open. Carried from O7: _stops' caught error types not shown complete; _last_moves beside package_order_moves; the exit bookmark lost to an unreadable view inside the hangar; a turnover heading quoted in a code block refused; an archived handoff's own archive/<name> link dangles; the age-based archive keeps its chain guard. Insights: the hexagon rise, the constitutional_invariant classification drift, the append_many duplicate-object edge, two option-framing slips. GHI #1424, the macOS EPERM witness race, thirteen canary reviews and the worktree prune stay open.

## Verification Checklist

gh run list --branch main --limit 1 --event push (coverage-floor green). uv run python -m unittest tests.governance.test_behave_cli_alignment tests.governance.test_cli_alignment_scope tests.governance.test_promoted_advisory_audits (OK). GZKIT_MX_FULL_STRENGTH=1 uv run gz validate --hexagon-tests (626 today). uv run gz skill audit (passes).

## Evidence / Artifacts

The constitution clause: `docs/governance/GovZero/command-doctrine.md`. The skill: `.gzkit/skills/gz-session-handoff/SKILL.md`. Runbooks: `docs/user/runbook.md`, `docs/governance/governance_runbook.md`. Rulings 294 and 295, row 7 and ruling 291's skip: `docs/governance/harbor-ro12-contractor-kit.md`. W49's landing: `docs/governance/drydock-taxonomy.md`.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-05T07:57:37+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

2891 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
