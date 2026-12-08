---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-08T09:56:36Z'
agent: claude-code
session_id: f94bbe23-8c05-4495-976b-0b069379c003
continues_from: .gzkit/handoffs/20261208T082452Z-rp0002-task2-slice3-landed-catalog-req-form.md
---

## The Picture

### Tactical

Now: RP-0002 tasks 3 and 4 landed and both their contract lines cleared. Task 3 (5576f1678): the id-seam scanner reads a kind after a regex escape such as \b and every requirements model § 13.2 kind, and the 18 grammar copies it then found moved onto seam bodies. Task 4 (022d8f4a7, 51b822fd9): readers take an id's parent from stored fields first through the seam's new ancestor_of; spelling survives only as ten named, counted calls to spelled_parent or spelled_chain. Next, on the operator's go: RP-0002's next task, old names resolving as aliases (RP-n, RO-n, WP-01, ORD-; GHI #1302).

### Operational

Out of service since 2026-10-20 at the drydock level (48 days); 111 blocking of 117 open contract lines, down from 113 of 119 at this session's start, findings 1 and 2 cleared. Finding 5's order stands: the identifier kinds (RP-0002: tasks 1 to 4 landed; old names resolving, the one-home witness's term half and the minting remain), then every unit minted, then RP-14's baseline. At risk: the module's domain tests and this session's new tests stand as advisory hexagon findings until RP-0002's FIXes are minted; two guard canaries still await review.

### Strategic

Did not move beyond the operational line: 1.0 is gzkit governing agent work through ruled records rather than prose, as 20261207T230853Z-rp0002-opened-identifier-module-landed-task2-next.md states. This session moved identity from spelling to the record: a parent is now read from the ledger, the brief or the catalog first, and where spelling still decides it is named and counted.

## Current State Summary

Resumed 20261208T082452Z-rp0002-task2-slice3-landed-catalog-req-form.md (operator: 'go ahead as described', booked). Task 3 landed as 5576f1678: the scanner's blind spot reproduced red-first, the scan widened to every § 13.2 kind with a hook template read as Python, 18 sites moved onto seam bodies (three bodies added), finding 1 cleared. On 'go to task 4', a subagent inventoried 31 spelling-derived parent sites; the operator ruled the shape A (stored-first, one counted fallback). Landed as 022d8f4a7: ancestor_of, ancestor_id, ledger_identity_context and project_identity_context in the seam; 24 readers moved; ten spelling sites baselined in gz validate --id-seam, each authorized in waiver_identity_baseline.json. The operator then ruled the four borderline membership scans into scope (A); landed as 51b822fd9 with finding 2 cleared. Every commit: gz check exit 0, gz test OK (15337, 7 skipped). Session closes with a git-sync.

## Important Context

- ancestor_of(identifier, kind, context, canonical=True) climbs stored-first per hop: a task's task_started obpi_id, a REQ's owning brief, an OBPI's recorded parent. An ambiguous id names the ancestor its candidates share and is refused when they disagree; an id or a hop the ledger never recorded climbs by spelling, marked; canonical=False returns the ancestor as recorded (gz task status matches events by the exact stored obpi_id).
- Spelling outside the seam is only spelled_parent or spelled_chain called by name; id_seam's scanner counts each call as a 'spelling' site against data/id_seam_baseline.json (10 rows; registry baseline_count 10). A new call fails until authorized under a ruling in data/waiver_identity_baseline.json.
- tasks.in_scope_task_id builds its context from tolerant raw rows (_ledger_rows, _started_task_context), never Ledger.read_all, because a commit hook calls it.
- Completion hands its stored resolved_parent ADR to write_completion_exchange; the exchange writer derives one only when no caller does.
- The completion hook (stdlib-only) reads the brief's parent: frontmatter first, its rendered fallback named spelled_parent so the witness counts it.
- Rollup keys (traceability.req_rollup_keys) are the short forms of the stored owner and its ADR, so gz covers keeps its output form.

## Decisions Made

- [operator-ruled] Resume of 20261208T082452Z-rp0002-task2-slice3-landed-catalog-req-form.md, RP-0002 task 3 next (verbatim: "go ahead as described").
- [operator-ruled] Go on to RP-0002 task 4 (verbatim: "go to task 4").
- [operator-ruled] Finding 2's repair shape: stored-first through ancestor_of, the 24 readers moved, the per-hop helpers and parent properties out of production code, every marked-fallback call outside the seam held by the id-seam baseline (verbatim, by selection: "A: Stored-first, one fallback (Recommended)").
- [operator-ruled] The four membership scans are finding 2's: moved, the uncalled collector deleted, the line cleared (verbatim, by selection: "A: Move them, then clear (Recommended)").
- [operator-ruled] Write a fresh handoff and git-sync (verbatim: "fresh handoff and git sync").
- [agent-chose] Built the 24 readers' context once per command through obpi_dispatch_channel.project_identity_context rather than a new module, keeping the resolver off the gz --help path and the hexagon map unchanged.
- [agent-chose] Kept _resolve_obpi_id's GHI #653 phantom-brief disambiguation as the step after a spelled fallback rather than folding it into the seam.
- [agent-chose] Recorded absence in obpi_lock's degenerate exchange instead of the ADR-unknown stand-in the validator refuses (GHI #709 class), fixed in flight.
- [agent-chose] Read in_scope_task_id's context from tolerant raw rows after the suite showed the strict reader raising on fixture ledgers.

## Immediate Next Steps

1. Present this handoff and book the operator's ruling with gz handoff decide.
2. RP-0002's next task, on the operator's go: old names resolving as aliases through the identifier module (RP-n and RO-n to their RP-nnnn package, WP-01 and WP-0001 to RP-0009-astral-toolchain, ORD- ids to their WO-/RO- order, REQ-nnnn short forms) and no help text offering a retired form (GHI #1302), red-first.
3. GHI #1437, on the operator's go: pin both shared consoles' width in CliRunner during invoke, yielding to hostile_console, and move the ten COLUMNS-patching tests onto the runner.
4. The operator reviews the two canaries owed: identifier-kinds and requirements-catalog-orders (gz canary review).
5. Put to the operator: the harness audit's open findings and § 13.2's work package kind work against the store's closed set delivery; and the canon point that the shared grammar admits number 0 (RP-0000 needs it) while § 13.2 starts every sequence at 0001.

## Pending Work / Open Loops

- RP-0002's identifier line stays open: old names resolving, the one-home witness's term half, minting, and the module's tests naming RP-0002's FIXes.
- The new tests of slices 3, task 3 and task 4 stand as advisory hexagon findings until a REQ or FIX exists to name.
- gz task now writes the canonical ADR into task events; older events carry the bare spelled form, which readers already tolerate.
- The scheduled Dependency currency CI job failure and the full-strength-report CI job remain unexamined from the predecessors.

## Verification Checklist

- uv run gz handoff resume prints 'Contract discrepancy lines: 111 blocking, 117 open'.
- git log --oneline shows 51b822fd9, 022d8f4a7 and 5576f1678 above 84a76857b.
- uv run gz validate --id-seam passes with data/id_seam_baseline.json at 10 rows.
- uv run -m unittest tests.test_id_resolver tests.governance.test_id_seam_audit passes.
- uv run gz test passes.

## Evidence / Artifacts

- `src/gzkit/core/id_resolver.py`
- `src/gzkit/governance/trust_audits/id_seam.py`
- `src/gzkit/obpi_dispatch_channel.py`
- `src/gzkit/traceability.py`
- `src/gzkit/tasks.py`
- `src/gzkit/commands/task.py`
- `data/id_seam_baseline.json`
- `data/waiver_identity_baseline.json`
- `tests/test_id_resolver.py`
- `tests/governance/test_id_seam_audit.py`
- `docs/governance/harbor-ro2-identity-seam.md` (§ The identifier module's design, task 4)
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md` (§ Rulings of 2026-12-08; findings 1 and 2 cleared)
- Commits 5576f1678, 022d8f4a7 and 51b822fd9.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-08T09:56:36+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3022 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
