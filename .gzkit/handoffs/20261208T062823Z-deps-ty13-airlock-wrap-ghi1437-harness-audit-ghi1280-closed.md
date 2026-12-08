---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-08T06:28:23Z'
agent: claude-code
session_id: 042fd2b6-3795-4287-8c94-f0e053ef3b43
continues_from: .gzkit/handoffs/20261208T003420Z-rp0002-task2-slices-1-2-landed-slice3-next.md
---

## The Picture

### Tactical

Now: the session landed five operator-directed tasks off the advised path: the dependency upgrade with ty 1.3.0's strict datetime repair, the Windows CI test fix, GHI #1437 filed and corrected, a harness audit of gzkit's Claude Code extensions against Opus 5.5, and its finding 1 fixed so GHI #1280 closed under independent review. Changed: CI is green on Windows again; AGENTS.md no longer tells agents a hook strips imports. Next: the predecessor's advised RP-0002 task 2 slice 3, still unruled, beside GHI #1437's CliRunner width pin.

### Operational

Out of service since 2026-10-20 at the drydock level (48 days); 113 blocking of 119 open contract lines, unchanged this session, since none of its work rode a repair order. Finding 5's order stands: the identifier kinds (RP-0002, two of task 2's three slices landed), then every unit minted, then RP-14's baseline. At risk: the CI job full-strength-report fails unexamined; the dependency pass waits on the exit re-run for its full sweep; two guard canaries still await review; the 2026-11-08 hook and orientation proposals still wait on rulings.

### Strategic

Did not move: 1.0 is gzkit governing agent work through ruled records rather than prose, as 20261207T230853Z-rp0002-opened-identifier-module-landed-task2-next.md states. This session's harness audit adds a recalibration input: the hooks and subagent caps gzkit wraps around Claude Code were tuned for earlier models and are re-measured only through the paired-run instrument the subagent-folding record commissioned.

## Current State Summary

Resumed 20261208T003420Z-rp0002-task2-slices-1-2-landed-slice3-next.md and presented it; the operator gave no ruling on its advised steps and turned to other work, so none was booked and RP-0002 task 2 slice 3 did not move. Five operator-directed tasks landed and were pushed: e4530c0d5 the dependency upgrade (ty 1.2.0 to 1.3.0, gz-mindload 0.1.0 to 0.1.1, pyinstaller-hooks-contrib; ty 1.3.0's tz-generic datetime repaired at 16 sites by root cause); c93d09562 the Windows CI failure in tests/commands/test_wp_airlock.py (phrase assertions on Rich-wrapped output; CI on c93d09562 green on Windows and Ubuntu); GHI #1437 filed for the suite-wide class, then corrected by comment after the operator called the first report janky (fbf2fbbb0 records that insight); a harness audit against Claude Opus 5.5 (report only, no edits); its finding 1 fixed through the corpus as a627d8aab and 02b55d5df, and GHI #1280 closed fixed after an independent spec-reviewer confirmed it.

## Important Context

- The auto-mode rules deny git commands carrying hooksPath overrides, so the claude-api harness-audit guide's git-history step cannot run here; its provenance comes from comments and the repo's records.
- ty 1.3.0 types datetime as generic over tzinfo: a raw datetime.fromisoformat result is datetime[tzinfo] | datetime[None] and refuses comparison. Parse ledger-style timestamps through gzkit.ledger_corrections.parse_ledger_ts (aware, naive read as UTC); in tests compare .astimezone(UTC) instants.
- Rich fixes the shared console width at import when COLUMNS is set, and subtracts a column on a legacy Windows console; GHI #1437 holds the fix (pin the width in tests/commands/common.py CliRunner, yielding to hostile_console).
- gz content land refuses a removed block without a retention map whose extracted_by and mapped_by differ; the extraction was done by a spec-reviewer subagent, the mapping by the main session.
- A 2026-11-08 audit of hooks, orientation and skills (.gzkit/chores/instructions-files-diet/proofs/audit-hooks-orientation-skills-2026-11-08.md) and its recommendation proof still wait on operator rulings (D1 delete prefer-lsp, D2 retire preference hooks, D3 trim orientation, D4 shorten banner, D5 user-invoked skills).
- The subagent roles are frozen by the 2026-10-27 subagent-folding ruling until the paired-run instrument exists (docs/rnd/subagent-folding.md, row 1).

## Decisions Made

- [operator-ruled] Run the dependency upgrade inside the drydock, without gz check --full or the ARB unittest receipt (verbatim: "just update the deps").
- [operator-ruled] Push the dependency commit (verbatim: "yes").
- [operator-ruled] Investigate the Windows test_wp_airlock CI failure (verbatim: "look into the Windows test_wp_airlock failure now").
- [operator-ruled] Push the wrap fix and file the suite-wide class through ghi-author (verbatim: "yes").
- [operator-ruled] The first GHI #1437 report was unacceptable (verbatim: "this is particularly janky"); settle the --full question, restate the issue, and record the correction (verbatim: "do those three now").
- [operator-ruled] Push the insight commit (verbatim: "yes").
- [operator-ruled] Fix harness-audit finding 1 through the corpus (verbatim: "fix finding 1 through gz-content-remember").
- [operator-ruled] Push and have a reviewer subagent confirm GHI #1280 for closure (verbatim: "yes to both").
- [operator-ruled] Write a fresh handoff and git-sync (verbatim: "fresh handoff and git sync").
- [agent-chose] Repaired ty 1.3.0's datetime findings through parse_ledger_ts rather than holding ty back; exempted the sealed 2026-10-04 evidence script in its existing ty override instead of editing it.
- [agent-chose] Fixed test_wp_airlock with one whitespace-collapsing helper across the whole file, not only the failing assertion.
- [agent-chose] Corrected GHI #1437 with a comment because the gh-cli rule allows no issue edit.
- [agent-chose] Kept the behavior-rules.md lifted sentence quoted inside a dated correction, since that section preserves lifted prose verbatim.

## Immediate Next Steps

1. Present this handoff and book the operator's ruling with gz handoff decide.
2. RP-0002 task 2 slice 3, on the operator's go: the catalog REQ moves from REQ-<n> to ReqRecordId's REQ-nnnn-<slug>, red-first, one commit (carried unchanged from the predecessor).
3. GHI #1437, on the operator's go: pin both shared consoles' width in CliRunner during invoke, yielding to hostile_console, and move the ten COLUMNS-patching tests onto the runner.
4. Put the harness audit's open findings to the operator: prefer-lsp (the 2026-11-08 proposal D1), the advisory hooks whose output may never reach the model (reproduce first), the triage chat-silence guard on Opus 5.5, the orientation's repeated ledger writes.
5. The operator reviews the two canaries owed: identifier-kinds and requirements-catalog-orders (gz canary review).

## Pending Work / Open Loops

- The CI job full-strength-report fails (617 errors) without failing the run; never examined.
- The dependency pass skipped gz check --full and the ARB unittest receipt under the drydock ruling; both belong to the exit re-run.
- The scheduled Dependency currency CI job failed on gz-mindload 0.1.0 behind 0.1.1; e4530c0d5 raised the floor, so its next run should pass; confirm it.
- RP-0002's identifier line stays open: slice 3, tasks 3 to 6 and minting.
- The harness audit's findings 2 to 6 have no tracker yet beyond this handoff and the 2026-11-08 proofs.
- .gzkit/renditions/AGENTS.md/codex.md, retired under GHI #1399 [settled], still holds the old imports wording; nothing loads it.
- The landed retention map's C2 reason cites post-edit-ruff.py lines 7-8 where the sentence is on line 8.
- The MX lease renewed 2026-12-07 20:28 UTC for 24h; renew on the operator's word if work runs past it.

## Verification Checklist

- uv run gz handoff resume prints 'Contract discrepancy lines: 113 blocking, 119 open'.
- git log --oneline -6 shows 02b55d5df, a627d8aab, fbf2fbbb0, c93d09562 and e4530c0d5.
- gh issue view 1280 --json state reads CLOSED; gh issue view 1437 --json state reads OPEN.
- grep -n 'When adding imports' AGENTS.md shows the line without the hook clause.
- uv run gz validate --rendition-freshness --invariant-coherence --bullet-retention exits 0.
- gh run list --branch main --workflow CI --limit 2 shows the latest run green on check (windows-latest) and check (ubuntu-latest).

## Evidence / Artifacts

- `pyproject.toml` and `uv.lock` (e4530c0d5)
- `src/gzkit/ledger_corrections.py` (parse_ledger_ts, the timestamp contract the ty repair routes through)
- `tests/commands/test_wp_airlock.py` (c93d09562)
- `.gzkit/corpus/AGENTS.md.jsonl` and `.gzkit/renditions/AGENTS.md/root.retention.json` (a627d8aab)
- `AGENTS.md`
- `docs/governance/advisory-rules-audit.md` (row 8, a627d8aab)
- `docs/governance/behavior-rules.md` (02b55d5df)
- `.gzkit/insights/agent-insights.jsonl` (fbf2fbbb0)
- GHI #1437 and its correction comment; GHI #1280's review comment and close comment.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-08T06:28:23+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3015 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
