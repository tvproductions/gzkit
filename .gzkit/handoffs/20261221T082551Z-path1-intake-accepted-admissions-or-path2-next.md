---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-21T08:25:51Z'
agent: claude-code
session_id: f3bf64c6-c413-4095-9ade-7d66e25147b4
continues_from: .gzkit/handoffs/20261220T234952Z-drydock-finish-amended-path1-intake-next.md
---

## The Picture

### Tactical

Path 1, intake, is built, reviewed and accepted, and everything is pushed (`origin/main` at `a5c6cae60`). gzkit now admits an outcome (`gz catalog admit`), adds a REQ to it (`gz catalog req`), moves it into designing or a side state (`gz catalog transition`) and books the operator's specification approval (`gz catalog approve`), each ledger-first with a `--resume` that restores exactly what was booked. Nothing is being built now. Next, on the operator's word: the first real admissions of RP-11's own outcomes and REQs for the four verbs, so Path 1's 25 tests can name them with `@covers`; or Path 2, identity, opened with its naming questions.

### Operational

The finish order of the contract's § Rulings of 2026-12-20, "Finishing the drydock", is unchanged: five paths, each one repair order closed by one independent review (1 intake, done; 2 identity; 3 work path and task; 4 repair path; 5 release path); then the hexagon-test baseline raise; then the exit criteria (seven canary findings, the unit-tier failures at HEAD, the work-structure draft landed or withdrawn, eight skills past review age); then GHI #1271 so `gz mx exit` re-runs `gz check --full`; then the sea trial (its form the operator's), the exit and the handback. Path 1's acceptance cleared three lines and added two (the 25 visible `@covers` findings, and the hand-written replacement case carried into Path 3), so 44 lines now block return to service.

### Strategic

Did not move this session; `20261220T234952Z-drydock-finish-amended-path1-intake-next.md` last described it. The replacement ALM framework lands in gzkit so ordinary work runs on it: catalog intake (family, capability, outcome, REQ), work packages and orders, the repair path, tasks and the release package, with the feature package above; then the guards return, the drydock hands back, and the new system carries ordinary work.

## Current State Summary

This session (`f3bf64c6-c413-4095-9ade-7d66e25147b4`) resumed from `20261220T234952Z-drydock-finish-amended-path1-intake-next.md`, renewed the MX lease, and opened, built, reviewed and accepted Path 1, intake.

- `91ab375ee` chore(ledger): the lease renewal (`mx_session_lease_renewed` at 2026-12-20T23:52:47Z, 1440 minutes) and a reporting-correction insight.
- `663c25126` the outcome lifecycle of § 13.6 on the ledger: `outcome_transitioned` with a nullable `from_state` (null to queued is the intake, carrying the outcome record and its authorized REQ ids), `catalog_req_admitted`, `outcome_specification_approved`; `Ledger.book_checked_act`.
- `b202666ac` `gz catalog admit` and `--resume`; `3f572b3ea` `gz catalog req` and `--resume`; `de9684aa6` `gz catalog transition`; `fa654e0a8` `gz catalog approve` and `--resume`. Each verb with its manpage, runbook entries, doc-coverage row, behave scenario and the `gz-catalog` skill at 0.5.0.
- The path-level review (one independent reviewer) found a blocking defect: an admitted outcome edited later read as divergent and froze the catalog. Fixed in `17e817fb6`: an admission is finished once every id it authorized stands in the store, and divergence counts only while it is unfinished. Its other findings fixed there too (fsync before the swap, short-form resume, resume reading breaches instead of message text). The re-review's nit B fixed in `27c4ff382` (a resume names its admission by full id or `PREFIX-nnnn`, never a bare prefix); nit A became the Path 3 carried line.
- `c295d0ef3` Path 1 accepted on the contract: the intake-edge, legend and capability-record lines of RP-11 cleared with their evidence; two lines added; § Rulings of 2026-12-21, "Path 1 accepted"; RP-11's page accepted. The commit hook booked `mx_contract_amended`.
- `a5c6cae60` chore(ledger): two insights, five control-surface syncs and that amendment. All pushed through `gz git-sync --apply --no-auto-add`; `origin/main` level with local.
- Test status, as the operator had it recorded: the full unit tier ran once, before the repairs, with 13 failures; 11 already failed at HEAD, and the two of Path 1's (`tests.cli.test_attestor_default`, `tests.governance.test_ledger_reader_parity`) passed on targeted reruns after `17e817fb6`. The full tier has not been rerun since the repairs.

## Important Context

- Correction to both predecessor handoffs: they said canon does not name the § 13.6 specification-approval event. The operator ruled it `outcome_specification_approved` on 2026-12-17 (recorded as a defect insight). Search `gz handoff rulings --search` and the contract's rulings before calling anything unruled.
- Path 1's write discipline, which Paths 3 to 5 should follow: the ledger is booked first, carrying what was authorized; the stores are then written record by record (`src/gzkit/models/catalog_store.py`: stage, fsync, swap in, commit the directory entry), never by restoring whole files; `--resume` restores exactly what was booked, never mints and never books; every catalog writer, `gz wp req` included, refuses new work while a write is unfinished (`refuse_unfinished`). An approval is booked before the `specification` field, and `gz catalog approve --resume` writes the field from the newest approval.
- Lifecycle as built: `gz catalog transition` books designing and the side states (blocked, deferred) with returns to any origin; specified is booked only by approval, which needs at least one REQ; verified waits for Path 3; validated is derived and never booked; released comes with Path 5; withdrawn with Path 3.
- The 25 `@covers` findings stay out of every baseline, the raise's 801 included; they clear only when RP-11's REQs for the four verbs are admitted and the tests name them. Admitting them is an operator act: an admission is the operator's word recorded, never the agent's choice.
- A new CLI verb owes its doc-coverage row, manpage, index entry, both runbooks, docstring, wielding skill and behave scenario, and `gz cli audit` checks it. The doc-coverage scanner finds `_register_*` helpers by their parameter name.
- Keep from the predecessor: read the contract's § Purpose and § The general arrangement and the requirements model § 12 and § 13 before advising on drydock or exit matters; recommendation first; one question at a time; each path's naming questions in one sitting; no canaries or mutants during the paths; quote a commit hash only from git output read in the same turn.
- MX lease renewed 2026-12-20T23:52:47Z for 1440 minutes, so it lapses about 2026-12-21T23:52Z; renewal needs the operator's word through the gz-mx skill.
- `gz git-sync --apply --no-auto-add` commits whatever is staged: check `git diff --cached --name-only` first.

## Decisions Made

- [operator-ruled] Renew the expired MX lease (verbatim: "yes, renew").
- [operator-ruled] Prepare Path 1's naming questions (verbatim: "yes").
- [operator-ruled] The approval verb named and the four Path 1 questions drafted together (verbatim: "gz catalog approve is a reasonable working name. Put all four open questions in the Path 1 draft together. For each, show what’s already ruled, what you propose, and what actually needs my decision. Show how one outcome moves from admission through design and approval, including what happens if a write fails. If the drydock amendment is still pending, bring it back for approval before starting implementation.").
- [operator-ruled] The four Path 1 questions ruled and the failure handling sent back (verbatim: "Defer verified to Path 3. Use null → queued for first admission only. I’m okay with an outcome entering queued with no REQs, provided specification approval requires at least one. I approve catalog_req_admitted as the event for adding a REQ. Before building, revise the failure handling for admission and approval. Show the smallest way to detect and recover a partial write without losing unrelated edits, duplicating records, or booking an event twice. Keep the rest of Path 1 intact and bring back just that revision.").
- [operator-ruled] Path 1 started with the admission-recovery rule (verbatim: "Start Path 1. The approval recovery is approved as drafted. For admission, make recovery preserve the originally authorized outcome and REQ set. If it can’t establish what that set was, stop and report the incomplete admission. Never finalize it as a zero-REQ admission by default. Keep the fix inside Path 1 and bring it back with the path-level review.").
- [operator-ruled] Path 1 accepted and its carried items recorded (verbatim: "Accept Path 1. Clear the intake, legend, and capability-record lines on the evidence you’ve reported. Carry the hand-written replacement case into Path 3 with a specific verification criterion. Keep the 23 @covers findings visible until the relevant REQs are admitted. Record that the two Path 1 failures passed on targeted reruns and that the full tier hasn’t been rerun since the repairs.").
- [operator-ruled] The ledger and insight rows committed and the commits pushed (verbatim: "yes").
- [operator-ruled] This superseding handoff written, committed and pushed (verbatim: "yes").
- [agent-chose] Recovery by record-level writes with the ledger booked first, after the operator rejected the first draft's whole-file `git restore` (recorded as an improvement insight).
- [agent-chose] The authorized set carried in the intake event and in each `catalog_req_admitted`, so `--resume` restores exactly it, and refuses when the set cannot be established.
- [agent-chose] The `@covers` line records 25, not the 23 the operator was told: the review's repairs added two admit tests. The operator's quote stays verbatim and the line explains the difference.
- [agent-chose] The re-review's nit A (a hand-written replacement reads as finished) not fixed inside Path 1, because reading content after an admission finishes needs Path 3's booked edits; carried as a Path 3 line on the operator's ruling.

## Immediate Next Steps

1. Put to the operator, recommendation first, the first real admissions of RP-11's outcomes and REQs for the four catalog verbs, drafted for the operator to rule on, so Path 1's 25 tests can name their REQs with `@covers`. Stop until ruled; admit nothing without the operator's words.
2. Before the lease lapses (about 2026-12-21T23:52Z), put its renewal to the operator through the gz-mx skill if work continues past it.
3. Open Path 2, identity (the one identifier module, `RP-0002`), by putting its naming questions to the operator in one sitting. Stop until ruled.
4. Build Path 2 as bounded tasks, each one commit with its `Task:` trailer, lint and the fast static checks, and close it with one independent review clearing its path criteria on evidence.
5. Rerun the full unit tier (`uv run gz test`) at a convenient point and record the result against the 11 failures at HEAD, so the contract's test-status record can be brought current.

## Pending Work / Open Loops

- Path 1's two carried lines: the 25 `@covers` findings (cleared by the REQ admissions and `@covers`), and the hand-written replacement case (cleared in Path 3 by reading every stored outcome and REQ against its last booked form, with the two tests the contract line names).
- The finish after the paths, in order: the hexagon baseline raise; the exit criteria; GHI #1271; the sea trial; `gz mx exit` on the operator's words; the handback.
- Exit criteria to clear: the seven canary findings (GHI #1448, GHI #1446, the surviving `requirements-catalog-orders` mutant, the inconclusive `identifier-kinds`); the 11 unit-tier failures at HEAD (check-scope parity 120 vs 121, the work-structure draft's cli-alignment and one-home-terms failures, doc-code citations, the guard canaries, the id-seam compose site, the § 13.2 kinds tuple, the `--one-home-terms` help line at 83 characters, `test_hooks_guards` main); the work-structure draft (`docs/governance/work-structure-draft.md`, untracked; its `gz catalog edit` is now the only catalog cli-alignment report), landed in requirements model § 13 or withdrawn; eight skills past review age, each by a real `gz-skill-review`.
- `gz validate --id-seam` shows one advisory site, `_qc_negative_controls.py::_nc_outcome::compose`; Path 2's work.
- Resolved this session: `gz-catalog/SKILL.md` added to `data/distribution_baseline_manifest.json`; the cli-alignment report for the unbuilt catalog entry verb cleared when the verbs landed.
- Review leftovers still carried from the capability writer: concurrent capability minting has no lock; the post-stage breach check is untested; `src/gzkit/work_package_store.py` writes non-atomically; nits F5 to F9 and N1 to N3.
- The dependency upgrade, still parked as `stash@{0}`.
- 40 chores overdue (announces, never gates).

## Verification Checklist

- `git rev-list --left-right --count origin/main...HEAD` reads `0 0` after this handoff is pushed.
- `git log --oneline -3` shows this handoff's commit above `a5c6cae60` and `c295d0ef3`.
- `uv run gz handoff resume` reports 44 blocking contract lines.
- `grep -n "Path 1 accepted" docs/governance/harbor-pilotage-candidate-2026-10-15.md` finds the 2026-12-21 ruling entry.
- `uv run gz validate --catalog` and `uv run gz cli audit` pass.
- `uv run gz validate --hexagon-tests` names the 25 findings in the four `tests/commands/test_catalog_*.py` files, none of them baselined.
- `uv run -m unittest tests.commands.test_catalog_admit tests.commands.test_catalog_req tests.commands.test_catalog_transition tests.commands.test_catalog_approve tests.test_catalog_admission_ledger` passes.
- `uv run -m behave features/catalog.feature` passes its 7 scenarios.

## Evidence / Artifacts

- `docs/governance/harbor-pilotage-candidate-2026-10-15.md` (§ Rulings of 2026-12-21; § List of discrepancies)
- `docs/governance/harbor-ro11-intake.md` (§ Path 1, accepted 2026-12-21)
- `docs/governance/ieee/requirements-model.md` (§ The store writers; the § 13.6 landed note)
- `src/gzkit/events.py`, `src/gzkit/ledger.py`, `src/gzkit/catalog_ledger.py`
- `src/gzkit/models/catalog_store.py`
- `src/gzkit/commands/catalog_intake.py`, `src/gzkit/commands/catalog_req.py`, `src/gzkit/commands/catalog_lifecycle.py`
- `src/gzkit/governance/trust_audits/catalog.py`
- `src/gzkit/schemas/ledger.json`
- `docs/user/manpages/catalog-admit.md`, `docs/user/manpages/catalog-req.md`, `docs/user/manpages/catalog-transition.md`, `docs/user/manpages/catalog-approve.md`
- `features/catalog.feature`
- `.gzkit/skills/gz-catalog/SKILL.md`
- `tests/commands/test_catalog_admit.py`, `tests/commands/test_catalog_req.py`, `tests/commands/test_catalog_transition.py`, `tests/commands/test_catalog_approve.py`, `tests/test_catalog_admission_ledger.py`
- `.gzkit/ledger.jsonl`, `.gzkit/insights/agent-insights.jsonl`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-21T08:25:51+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3241 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
