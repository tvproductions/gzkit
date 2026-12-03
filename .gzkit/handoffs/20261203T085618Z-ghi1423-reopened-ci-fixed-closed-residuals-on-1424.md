---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-03T08:56:18Z'
agent: claude-code
session_id: 4ad850fb-9b13-433c-8b6c-74902f5b47f4
continues_from: .gzkit/handoffs/20261203T073937Z-insights-review-ghi1423-closed-destructive-guard-live.md
---

## The Picture

### Tactical

A correction, not progress on the critical path. Resuming, the session found CI red on the three pushes behind GHI #1423's close. On the operator's yes it reopened the issue and fixed the cause in one commit, 2e0def676: two modules moved into gzkit.hooks, a public script builder, HOME and CDPATH allowlisted, and Windows tilde and drive handling. It then spent four more commits on review-found bash edge cases until the operator stopped it. #1423 is closed with honest gaps: CI on 13657321b was still running at close, and there is no arb red receipt. Next: read that CI run, then RP-12 O6 task 5 with GHI #1420.

### Operational

Unchanged by this session: 43 days out of service, 17 of 70 open discrepancy lines blocking, and RP-12 still the critical path (O6 task 5, O6's close and Gate 5, O7, the glossary's-home R&D run, O8 with GHI #1421, O9, the final inspections, then the dock trial, the civil-rule R&D run and the sea trial), as 20261203T043821Z described. What moved: the drydock's blind spot is now on record. Local gz check demotes hexagon_dependencies and skips tests/policy and Windows, so only full-strength CI witnesses those, and a close must read it. The tautological-debt drain is still due before 2026-12-09.

### Strategic

No change to the strategic picture since 20261203T043821Z: the road to 1.0 is the campaign plan, 7 of 30 items done, parked behind the drydock. The destructive-command gate stays an interlock that is on at every safe-mode level. Its method question is on #1424: simulate bash, or refuse whatever it cannot read.

## Current State Summary

Resumed from 20261203T073937Z and verified its claims. CI was red on 150145908, 857cdf3ce and 4adedf270, so the handoff's claim that GHI #1423 was closed as fixed was STALE. On the operator's ruling, #1423 was reopened with an amended closure contract. 2e0def676 fixed the CI causes: the env-var allowlist (HOME, CDPATH), hexagon placement (gate and claims moved to gzkit.hooks), the private-import ratchet (destructive_command_gate_script made public), and Windows tilde and drive-letter reading. A spec-reviewer then ran five rounds. Round 1 found that the gate crashed with exit 1, so admitted, on ~- and ~user, which 677dba5f8 fixed with a closed tilde table and a refusal of any command the gate cannot finish reading. Rounds 2 to 4 found assigned-PWD leaks, fixed in c9522fef0, b5fe71f32 and 13657321b; the last was found by running a round-4 claim in real bash. Round 5 found three more residuals. The operator stopped the loop and ruled close; #1423 is closed and the residuals are on #1424. Two insights were recorded: the drydock CI blind spot and the operator's course-correction.

## Important Context

At the drydock level the per-change gz check cannot see what broke CI here: the MX marker demotes hexagon_dependencies to advisory, Test (changed) does not select tests/policy, and Windows runs only in CI. Before closing a GHI, read full-strength CI on the fix commit. gz arb red still aborts on this Mac with Could not confirm test process shutdown: Operation not permitted, the witness library's Darwin EPERM race; no receipt was produced for any of the five commits, and the retries were stopped on the operator's word. Each push cancelled the previous commit's CI run, so only run 47070586577 on 13657321b can show the final state. The gate's state tracking now has two unknown sentinels: _UNKNOWN for a forgotten value and _PINNED for a readonly PWD or OLDPWD, which no cd clears. git worktree list still shows about 215 prunable witness trees, and the stopped arb red loop may have added more.

## Decisions Made

- [operator-ruled] Fix the red CI under a reopened #1423 before anything else in the handoff (verbatim: "yes").
- [operator-ruled] Stop the background CI watch, witness runs and review loop, and close #1423 with the remaining bash edge cases tracked (verbatim: "yes, stop them and close it").
- [agent-chose] Moved the gate modules into the already-unmapped gzkit.hooks package rather than amend the hexagon map or its shrink-only baseline, since growth inside a held package adds no finding (hexagonal-architecture.md, Verify) and every module added since the map took effect did the same.
- [agent-chose] Homed the round-5 residuals on the existing #1424, the gate's residual tracker, with a proposal to over-approximate the whole family, rather than file a new issue.

## Immediate Next Steps

1. Read CI run 47070586577 on 13657321b (gh run view 47070586577). If any job is red, reopen #1423 [settled], since the close did not claim green.
2. Open RP-12 O6 task 5, the close, with GHI #1420, then O6's close and its Gate 5.
3. Drain another tautological-test batch before 2026-12-09, when the ceiling falls to 185 (uv run python .gzkit/chores/decommission-tautological-tests/check_debt_target.py; 186 outstanding against 189 today).
4. Offer the operator the thirteen pending guard canary reviews (uv run gz canary review).
5. Rule on whether to run git worktree prune for the witness residue.

## Pending Work / Open Loops

#1424 is open with its earlier residuals plus round 5's three: an assignment overwriting a readonly PWD, aliases, and a variable as the command word. It proposes refusing any command the gate would have to simulate. The macOS EPERM race in the witness library is still open upstream, so no gz arb red receipt exists for 2e0def676 through 13657321b. ghi-close has two insight-proposed changes that nothing has applied: read CI before closing while an MX marker is open, and ask the operator before repairing review findings outside a reopening's original cause. The re-run of gz arb pair on 439a398b9 and the part-4 exit-2 question are carried from earlier handoffs, untouched. Shift turnover reviewed: gz wp tag show --all reports no tag issued, gz wp runs reports no work package in flight, and gz obpi lock list shows only the mx-session lock, active.

## Verification Checklist

gh run view 47070586577 (expects every job success). gh issue view 1423 --json state (expects CLOSED). gh issue view 1424 --json state (expects OPEN). uv run python -m unittest tests.hooks.test_destructive_command_gate tests.policy.test_env_usage tests.policy.test_import_boundaries (expects OK, 3 skipped off Windows). printf the payload {"tool_name":"Bash","tool_input":{"command":"rm -rf ~-"},"cwd":"/tmp"} into uv run python .claude/hooks/destructive-command-gate.py (expects exit 2). uv run gz check (expects exit 0).

## Evidence / Artifacts

Gate: `src/gzkit/hooks/destructive_command_gate.py`, `src/gzkit/hooks/destructive_command_claims.py`, `.claude/hooks/destructive-command-gate.py`, `src/gzkit/hooks/scripts/quality.py`, `src/gzkit/hooks/claude.py`, `src/gzkit/hooks/codex.py`, `src/gzkit/enforcement.py`, `data/guard_canaries.json`. Tests: `tests/hooks/test_destructive_command_gate.py`, `tests/policy/test_env_usage.py`. Insights: `.gzkit/insights/agent-insights.jsonl`. Commits: 2e0def676, 677dba5f8, c9522fef0, b5fe71f32, 13657321b, all under GHI #1423.

## Settled Rulings

2852 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
