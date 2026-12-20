---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-20T11:12:40Z'
agent: claude-code
session_id: 8749aed0-ec81-48ad-8f19-b84f539d3b63
continues_from:
- .gzkit/handoffs/20261220T101533Z-catalog-capability-built-review-pending.md
- .gzkit/handoffs/20261220T102442Z-session-exit-bookmark.md
---

## The Picture

### Tactical

The capability writer and the tag-out fixture fix are landed and pushed; the dependency upgrade is parked in a stash. Next is gz catalog admit, which opens with the operator naming the § 13.6 specification-approval event.

### Operational

Step 1 (catalog outcome and REQ with the verb that admits them) is four prerequisites in: the outcome record and names, the REQ's significance, and now the capability writer (3fa51c02f). Remaining: gz catalog admit with the queued writer and the § 13.6 approval event, then the Operator Addendum outcome admitted on the operator's word and its work package (Mandate item 9). In the way: eight skills past review age fail every gz check; for the exit, the five capability tests' line, the draft's four test failures, 18 unreviewed canaries and GHI #1448.

### Strategic

Unchanged since 20261219T114305Z-outcome-names-landed-canary-rebind-held.md: the replacement ALM framework (catalog, work, repair, release) replaces ADR plus OBPI, and ADRs return to recording the decisions architecturally significant requirements force, carried on the catalog REQ by significant and decided_by.

## Current State Summary

Three commits landed and were pushed to origin/main this session; `main` is level with `origin/main`.

- `f78cbdf9e` fix(catalog) (RP-0): the tag-out and order-ledger fixtures named their work-kind package's outcome by the retired code `SES1.1`; both now use `OUT-0011-ses1-1`, the id `8aba472f8` gave it. 148 errors in 20 modules (1,052 tests) went to zero; `tests.test_tag_out` runs 85 OK.
- `ee7cbf421` chore (gz git-sync): the session-exit bookmark `20261220T102442Z-session-exit-bookmark.md`, which was staged; git-sync committed it although its dry-run plan listed no commit.
- `3fa51c02f` feat(catalog) (RP-11, Task: TASK-rp11-catalog-capability): `gz catalog capability`, RP-11's capability writer, 29 files, after an independent review (nothing blocking; three should-fix findings and two nits repaired in-session). It carries the contract's ruling B on the five held tests, their line under RP-0011, and the skill-review line widened to eight skills.

The dependency upgrade the session began with is NOT landed: it is held as `stash@{0}` with a patch and its test comparison under `artifacts/deps-upgrade-20261220/`.

Uncommitted, by design: `.gzkit/ledger.jsonl` and `.gzkit/insights/agent-insights.jsonl` (unsynced rows), and the untracked `docs/governance/work-structure-draft.md`, which is never staged.

## Important Context

- `gz check` (per-change) fails on Skill audit alone: eight skills are past the 90-day review age (`gz-chores`, `gz-context`, `gz-manage`, `gz-quality`, `gz-workflow`, last reviewed 2026-09-18; `gz-big-picture`, `gz-health-audit`, `gz-project`, 2026-09-19). The drydock demotes nothing there, so every `gz check` fails until each gets a real `gz-skill-review`; moving dates would game the audit. It is on the contract's blocking line under § Every open package.
- At the drydock level the pre-push `gz check` alarm does not run (`gzkit.mx.alarms`); pushes are gated by the pre-commit hooks and a whole-tree `gz lint`. Demoted validators (one-home-terms, cli-alignment, hexagon-tests) print `[MX advisory]` to stderr and exit 0; `gz mx exit` re-runs them at full strength.
- The full unit tier reads 11 failures and no errors on the committed toolchain: 4 from the untracked draft (`gz catalog admit` and `gz catalog edit` named but unregistered; 12 work-structure terms defined outside requirements model § 13) and 7 that also fail at HEAD (guard canaries, `--one-home-terms` help at 83 chars, `test_hooks_guards` main on a clean cwd, doc-code citations, check-scope parity 120 vs 121, the § 13.2 kinds tuple, id-seam). CI does not see the draft's 4.
- The hexagon-test baseline's shrink-only ceiling (`data/waiver_ratchet_registry.json`, 6136) holds 6135 findings and no stale entry: there is room for one new held test, so a task adding held tests carries them on a contract line, not in the baseline, unless the operator raises the ceiling.
- `git commit -- <paths>` with untracked task files needs them `git add`ed first; pre-commit stashes unstaged tracked changes but leaves untracked files, so ty can fail on an untracked module importing an unstaged symbol (seen and worked around with a named stash for the fixture commit).
- `gz git-sync --apply --no-auto-add` commits whatever is staged even when the dry-run plan lists no commit: check `git diff --cached --name-only` before syncing.
- Evidence under `artifacts/` is gitignored and local to this machine.
- The operator twice corrected scope creep this session: work the bounded move with one gate run; propose further probes as their own turn rather than running them.

## Decisions Made

- [operator-ruled] Hold the dependency upgrade apart (verbatim: "Hold the upgrade as a separate change. Preserve the upgrade work and its test comparison. Leave the lizard pin and complexity-refusal contract as they were at HEAD for the taxonomy run.").
- [operator-ruled] The stale outcome fixture repaired (verbatim: "Yes. Fix the stale work-package outcome fixture under RP-0 in its own commit. Use the corresponding OUT- ID and verify that the 85 tag-out tests and the affected modules that import the fixture run again.").
- [operator-ruled] The capability files set aside for the fixture commit (verbatim: "Yes, stash the untracked capability files and commit the fixture").
- [operator-ruled] The five capability tests carried on the open list, superseding the earlier Option A once the ratchet had no room (verbatim: "B. Carry the five capability @covers findings on the drydock open list and keep the ratchet ceiling unchanged. Finish the independent review already underway and land the capability writer if it passes. Keep the dependency upgrade parked.").
- [operator-ruled] One gate run, then stop (verbatim: "Make the two documentation edits and run the gate once. If it passes, commit the capability writer and stop. If it fails, report the exact blocker and stop. Leave further probes and gz catalog admit for another turn.").
- [operator-ruled] Land the capability writer with the Skill audit named as the known blocker and the three newly stale skills added to the existing line (verbatim: "yes").
- [agent-chose] `OUT-0011-ses1-1` for the fixture, the id `8aba472f8` gave `SES1.1` in 72 test uses, and the same stale fixture in `tests/test_order_ledger.py` fixed in the same commit (the 148th error).
- [agent-chose] From the review, repaired: a store that is not JSON or breaks its model exits 3 with its recovery; a whitespace-only name or scope is refused as empty; the store is written beside itself and swapped in; the breach message gives its recovery once; the minting test seeds a gap and a higher code in another family. Not taken: moving the store writer out of the command module, since a new module is a new unmapped-module finding. The five existing tests were strengthened rather than new ones added, so the RP-0011 line stays at five.
- [agent-chose] The reviewer read the live tree read-only, given the change as a patch, with no worktree.

## Immediate Next Steps

1. Put to the operator the one ruling `gz catalog admit` opens with: the name of the § 13.6 specification-approval event, which canon does not name. Stop until it is ruled.
2. Build `gz catalog admit` (RP-11's entry verb, with the queued writer) as one bounded task: its tests, its manpage and skill, one gate run, one commit with its `Task:` trailer. Any held tests it adds go on a contract line, as ruling B set; raise further probes as their own question rather than running them.
3. Commit the unsynced `.gzkit/ledger.jsonl` and `.gzkit/insights/agent-insights.jsonl` rows in a `chore(ledger)` commit, then sync with `uv run gz git-sync --apply --no-auto-add` after checking the index.
4. After admission works, return to the operator to admit the Operator Addendum outcome (contract § Mandate item 9) before its work package starts.

## Pending Work / Open Loops

- The dependency upgrade, parked: `stash@{0}` plus `artifacts/deps-upgrade-20261220/deps-upgrade.patch` (Python 3.14.11, ty 1.5.0 with `non-exhaustive-match` on and `reference_checker.py` repaired, ruff 0.17.8 with seven selector renames, `mkdocs-material` 9.8.3, `uv_build` 0.14, `uv-pre-commit` 0.14.0, `attest-action` v0.0.8). Still owed on it: lizard 1.26.2 now measures inline bodies, failing 8 unmeasured-function tests (a complexity-refusal contract decision); ruff 0.17.8 broke the `blind-except` name map and RUF201's name-ignore (2 tests) and relabels a held C419 in a dated evidence script. It waits until the gate can be green, or the exit.
- The eight skills past review age block every `gz check` (the contract's line).
- The five `@covers` findings in `tests/commands/test_catalog_capability.py` (RP-0011's line), cleared when RP-11's REQs are admitted.
- The work-structure draft's 4 test failures block `gz mx exit`; they clear when the draft lands in requirements model § 13 and is removed.
- The 7 HEAD-baseline unit failures listed in Important Context, each still to be read against a contract line.
- RP-0011's line "no capability record exists" may be stale since `52f89bbcf` landed the capability record; read it against the code before clearing it.
- Review leftovers: two concurrent `gz catalog capability` calls can mint the same code (no lock); the post-stage breach check is untested; `src/gzkit/work_package_store.py` writes non-atomically like the capability store did.
- Carried from the predecessor: GHI #1448 (three catalog canaries stale), 18 canaries with no review at their binding, the deciding-ADR check's canary owed by the exit, review nits F5 to F9 and N1 to N3.
- Insights booked this session: `red_witness` leaves `gzkit-red-*` worktree registrations locked "initializing" (three from 2026-12-17 remain); the predecessor handoff claimed the task's files were staged when they were not; git-sync's dry run omits the commit of staged paths; two operator corrections on scope.

## Verification Checklist

- `git log --oneline -4 origin/main` shows `3fa51c02f`, `ee7cbf421`, `f78cbdf9e` above `9166c1918`, and `git status -sb` shows `main` level with `origin/main`.
- `git status --short` shows only `.gzkit/insights/agent-insights.jsonl`, `.gzkit/ledger.jsonl` and the untracked draft.
- `git stash list` shows the held deps-upgrade stash.
- `uv run -m unittest tests.commands.test_catalog_capability` runs 5 OK; `uv run -m unittest tests.test_tag_out` runs 85 OK.
- `uv run gz check` fails on Skill audit alone.
- `uv run gz validate --waiver-ratchet` exits 0, the ceiling unchanged at 6136.

## Evidence / Artifacts

- `src/gzkit/commands/catalog.py`, `src/gzkit/cli/parser_catalog.py`, `tests/commands/test_catalog_capability.py`, `features/catalog.feature`
- `docs/user/manpages/catalog-capability.md`, `.gzkit/skills/gz-catalog/SKILL.md`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md` (§ Rulings of 2026-12-20, RP-0011's line, the skill-review line)
- `tests/test_tag_out.py`, `tests/test_order_ledger.py`
- `artifacts/deps-upgrade-20261220/deps-upgrade.patch` and `artifacts/deps-upgrade-20261220/comparison` (local, gitignored)
- `artifacts/taxonomy-run-20261220`, `artifacts/fixture-fix-20261220`, `artifacts/capability-review-20261220` (local, gitignored)

## Shift Turnover

Composed from the ledger as it stood at 2026-12-20T11:12:40+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3225 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
