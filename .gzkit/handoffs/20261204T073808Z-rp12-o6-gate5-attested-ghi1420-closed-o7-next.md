---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-04T07:38:08Z'
agent: claude-code
session_id: 62d91302-704c-4a5c-b03d-bf852ed445c5
continues_from: .gzkit/handoffs/20261203T110014Z-ghi1420-producer-tests-landed-close-next.md
---

## The Picture

### Tactical

O6 is closed. This session closed GHI #1420 on an independent reviewer's confirmation and a per-site red run that left 0 of 21 producer sites surviving. It completed finding 14's missed help-text repair, named a delivery package's final inspection apart from a repair order's (finding E), recorded O6's Gate 5 on the operator's 'Proceed: O6 attested', and filed #1425 and #1426. Next: read CI on the pushed head, put the lease renewal to the operator, then open O7.

### Operational

RP-12 is the critical path, and O6 is now behind it: O7, the composed shift turnover (ruling 19), is next, then the glossary's-home R&D run, O8 with GHI #1421, O9, the final inspections, the dock trial, the civil-rule R&D run and the sea trial. 44 days out of service, 17 of 70 open contract discrepancy lines blocking. Full-strength hexagon_tests holds at 569. At risk: the tautological-test drain due before 2026-12-09, the mx-session lease nearing its TTL, and CI wall time, now tracked as #1426.

### Strategic

No change since 20261203T043821Z: the road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock. O6 brought inspection into the contractor kit; the QAI persona that signs inspections lands at O8, and O6's own QAI final inspection is owed by RP-12's return to service (ruling 267).

## Current State Summary

Resumed 20261203T110014Z; the operator ruled proceed (booked with gz handoff decide, session 62d91302). CI run 47091745114 on 9897e66bd passed every required job; full-strength-report, report-only, still reads 569 hexagon_tests. GHI #1420 closed: a fresh spec-reviewer subagent confirmed the closure contract (A1, A2, A3, E1, E2 MET; verdict posted on the issue), and a per-site red run in a detached worktree reverted each of the 21 producer sites alone under a fresh PYTHONPYCACHEPREFIX, survived 0 of 21, each failing by assertion. Finding 14's repair was completed on gz wp order accept's help (b44f9e344). Spec finding E named apart (79c891241): a delivery package's final inspection (C10, the accept) and a repair order's QAI point. O6's Gate 5 recorded under ruling 165 (b24b043f5), task 5 closed. GHI #1425 (ledger walker admits unknown nested keys) and GHI #1426 (CI wall time, investigation) filed through ghi-author. Three commits unpushed at writing; this handoff precedes the git-sync.

## Important Context

O6 is closed; its QAI final inspection stays owed by RP-12's return to service (ruling 267), and its verification gaps are carried there: the declared_controls schema tests, how commencement, readiness, Gate 5 and the package close surface InspectionPointError, the finding 6/11 and 17 test bodies, and the unreviewed help and docs commits b44f9e344 and 79c891241. All 28 Mode Contract rows read not yet, and data/dock_trial_order.json is null (ruling 276). Spec-reviewer subagents stop at 15 turns: brief them with a narrow scope and ask for the report early, or the turn limit costs the verdict. gz arb red cannot grade a test-only commit; the per-site red witness was a scratchpad script, cited in #1420's close as observed output, not a receipt. The Windows CI gate's wall time is its unit tier (Test 942.63s of 942.64s wall); Ubuntu's 726s wall is bound by something else (#1426). gz mx renew takes an operator attestor and never an agent. The first ruling on finding E rested on a premise the agent framed wrongly and was re-put; the lesson is an improvement insight.

## Decisions Made

- [operator-ruled] Proceed on the 20261203T110014Z handoff (verbatim: "proceed"), booked with gz handoff decide.
- [operator-ruled] Spec finding E: name a delivery package's final inspection apart from a repair order's (by selection: "B: Name them apart (Rec.)"), replacing an earlier "A: Reword now (Rec.)" given on a premise the agent corrected.
- [operator-ruled] O6's Gate 5 attested, task 5 closed (by selection: "Proceed: O6 attested").
- [operator-ruled] File the ledger walker's nested extra-key gap as a GHI (by selection: "A: File a GHI (Rec.)"), filed as #1425.
- [operator-ruled] File CI wall time as a GHI (by selection: "A: File it (Rec.)"), filed as #1426.
- [operator-ruled] Write a fresh handoff and git-sync (by selection: "Handoff + git sync (Rec.)").
- [agent-chose] Dispatched a fresh spec-reviewer against #1420's closure contract, because both reviews on record predated 913a526a8.
- [agent-chose] Re-derived the per-producer red witness at the close in a detached worktree, because the prior session's script was gone.
- [agent-chose] Completed finding 14's repair on the order-accept parser help directly under ruling 280, as its own commit.

## Immediate Next Steps

1. Read CI on the pushed head: every required job, and full-strength-report against 569 hexagon_tests.
2. Put the mx-session lease renewal to the operator, who runs gz mx renew --attestor g0; the lock was past 50% TTL at this session's start.
3. Open RP-12 O7, the composed shift turnover (ruling 19), through its own questions one at a time, per the campaign's sequencing.
4. Drain a tautological-test batch before 2026-12-09.
5. Offer the open loops in Pending Work one at a time: GHI #1425 and #1426, the thirteen guard canary reviews and the worktree prune.

## Pending Work / Open Loops

GHI #1425 (ledger walker admits unknown keys in nested objects) and GHI #1426 (CI wall time investigation) are open, eligible and unselected. GHI #1424 and the macOS EPERM witness race stay open from earlier handoffs. O6's verification gaps are carried to RP-12's return-to-service final inspection. The tautological-test drain is due before 2026-12-09. Thirteen guard canary reviews and the worktree prune (215 prunable, plus gzkit-red bases) are still unoffered. The CI-duration family (#1171 [settled], #1253 [settled], #1165 [settled], #1191 [settled], #1426) has no tracking locus in the campaign or scorecard; that is the operator's to route. Shift turnover: at resume gz wp tag show --all read 'No tag has been issued', gz wp runs read 'No work package is in flight', and gz obpi lock list showed only the mx-session lock.

## Verification Checklist

gh run list --branch main --limit 1 (the run on the synced head). gh issue view 1420 --json state (CLOSED). gh issue view 1425 and 1426 (OPEN). git log --oneline -5 shows b24b043f5, 79c891241 and b44f9e344. uv run gz wp accept --help and uv run gz wp order accept --help show the new wording. uv run gz cli audit (passed, 192/192). uv run gz skill audit (passed). uv run gz obpi lock list (the mx-session lock and its TTL).

## Evidence / Artifacts

Commits b44f9e344, 79c891241 and b24b043f5. O6's Gate 5: `docs/governance/harbor-ro12-contractor-kit.md` § O6's Gate 5. Help and docs: `src/gzkit/cli/parser_wp_order.py`, `src/gzkit/cli/parser_wp.py`, `.gzkit/skills/gz-wp/SKILL.md`, `docs/user/manpages/wp-accept.md`, `docs/user/manpages/index.md`. #1420's receipts: `artifacts/receipts/arb-red-commit-d3a9f213887a-6ca061ecfa0147928cf6a3673bf6bb1f.json`, `artifacts/receipts/arb-red-commit-51a83bed6d78-faab0b7bd7624b5f87ec1a4b634343a8.json`. Insights: `.gzkit/insights/agent-insights.jsonl` (the append_many duplicate-object discovery and the finding-E framing improvement). CI run 47091745114 on 9897e66bd.

## Settled Rulings

2870 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
