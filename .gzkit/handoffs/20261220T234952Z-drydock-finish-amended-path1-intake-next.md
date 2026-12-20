---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-20T23:49:52Z'
agent: claude-code
session_id: f3bf64c6-c413-4095-9ade-7d66e25147b4
continues_from:
- .gzkit/handoffs/20261220T111240Z-capability-writer-landed-admit-next.md
- .gzkit/handoffs/20261220T111412Z-session-exit-bookmark.md
---

## The Picture

### Tactical

The drydock-finish amendment is applied and pushed (`7bc60cc94`, `7d0816da0`). Nothing is being built. Next is Path 1, intake, which opens with the operator naming the § 13.6 specification-approval event; the MX lease has expired and needs the operator's word to renew before any path work.

### Operational

The finish is now one ordered plan in the contract's § Rulings of 2026-12-20, "Finishing the drydock": five paths, each one repair order closed by one independent review (1 intake, 2 identity, 3 work path and task, 4 repair path, 5 release path); then the hexagon-test baseline raise (6136 to 6936, 801 named findings); then the exit criteria (seven canary findings, the unit-tier failures at HEAD, the work-structure draft landed or withdrawn, eight skills past review age); then GHI #1271 so `gz mx exit` re-runs `gz check --full` holding the marker `exiting`; then the sea trial (its form the operator's), the exit and the handback. 45 lines still block return to service: 28 path criteria, 17 exit criteria; 44 others were regraded due by a named event, each with a holder.

### Strategic

The replacement ALM framework lands in gzkit so ordinary work runs on it: catalog intake (family, capability, outcome, REQ), work packages and orders, the repair path (repair packages, repair orders, FIXes), tasks, and the release package, with the feature package above. Then the normal guards return, the drydock hands back, and the new system carries ordinary work. In the operator's wider frame, gzkit is the comprehensive realization of GovZero, beside GZLite, GZFactory, GZ-Atlas (the strategic map) and GZ-Research (the evidence); gzkit's native handoff and contract are where the work and the operator's approved decisions are recorded.

## Current State Summary

This session (`f3bf64c6-c413-4095-9ade-7d66e25147b4`) resumed from `20261220T111240Z-capability-writer-landed-admit-next.md`, stepped back to the big picture at the operator's direction, and drafted, then applied, one amendment that finishes the drydock.

- `7bc60cc94` docs(drydock) (RP-0, Task: TASK-rp0-drydock-finish-amendment): the contract amended. 44 blocking lines regraded due by a named event, each naming its holder and event; § Division of labor to five paths with one independent review each (per-task reviewer retired); Mandate items 1, 6 and 9 and Exit items 5, 8, 9, 10, 12 and 13 amended; a new § Rulings of 2026-12-20 entry, "Finishing the drydock", with the operator's words verbatim. `safe-mode-doctrine.md` § Standing exit measures, both copies of the contract template (dock trial struck) and `SPEC-operator-addendum.md` (booked as the sea trial's new work) amended to match. The commit hook booked `mx_contract_amended`. The pre-staged session-exit bookmark `20261220T111412Z-session-exit-bookmark.md` rode along in this commit unintentionally; this handoff folds it.
- `7d0816da0` chore(ledger): the two `handoff_resume_decided` rulings, the approval and six insights.
- Both pushed through `gz git-sync --apply --no-auto-add`; `origin/main` level with local afterward.
- The predecessor handoff, hand-edited in the working tree with the operator's real name, was restored to its committed text on the operator's word; the direction it carried is on the ledger and in the amendment.
- Not applied yet: the hexagon baseline raise (booked as step 2, after the paths).

## Important Context

- Read the canon before advising on drydock or exit matters: the contract's § Purpose and § The general arrangement, and `docs/governance/ieee/requirements-model.md` § 12 and § 13 (the taxonomy's one home, with the § 13.6 corrections of 2026-12-16). The operator corrected a session that advised without reading them.
- The operator does not need to leave the drydock fast; the aim is to get the planned repairs done on a rational path that skips nothing and adds no friction. Per task during the paths: one commit with its `Task:` trailer, lint and the fast static checks, and the floor; no per-task reviewer, no `gz check`, no failing test first. Do not add canaries or mutants: no control landed from here on owes a canary by the exit.
- Each path's naming questions go to the operator in one sitting before the path starts.
- Present a recommendation first with its reasons, then alternatives if the operator is unsure; never multiple choice followed by a recommendation. Size the framing to the work. One question at a time.
- The Operator Addendum is a small, optional closing part of a handoff; it is booked as the sea trial's new work, open to revision. The sea trial may be a working session in which operator and agent decide together that everything works; its form is revisited at the end of the repairs.
- The Workshop play-by-email pattern is now limited to handoff review (operator-supplied context).
- The hexagon baseline raise has no code refusing a ceiling raise; its integrity rests on the 801 authorization records and the ruling. After the raise, a repaired held test removes its baseline entry in the same commit. The 801 findings are re-read from `uv run gz validate --hexagon-tests` at raise time; the session's annex lived only in its scratchpad.
- The seven canary findings that fail the first full check: three stale bindings (`requirements-catalog-work-packages`, `-orders`, `-repair-reqs`, GHI #1448); two claims without canaries (`one-home-terms`, `one-home-terms-baselined`, GHI #1446); the `requirements-catalog-orders` mutant survives; `identifier-kinds` is inconclusive because the sweep copies only `src` and `tests` (`src/gzkit/guard_canary.py`, `_COPIED`) while its test reads `docs/`. Five have no hold mechanism; all seven are fixed, not held.
- `gz mx exit` today runs plain `uv run gz check`, the change scope, which skips Behave, Preflight, the full unit tier, the docs build, the canary sweep and the supply-chain audit (`src/gzkit/check_step_scopes.json`); GHI #1271's repair is what makes the exit run `--full`.
- Drydock alarms: no pre-push `gz check`; pushes are gated by pre-commit and a whole-tree `gz lint`. `gz check` per-change still fails on the Skill audit (eight skills past review age).
- `gz git-sync --apply --no-auto-add` commits whatever is staged: check `git diff --cached --name-only` first.

## Decisions Made

- [operator-ruled] Stay focused on the planned repair packages rather than rushing the exit (verbatim: "By the way, I don't know if I necessarily want to leave the dry dock. I just want to get the work done. I want to stay as focused as possible in using the plan repair packages to get out.").
- [operator-ruled] Recommendation first, alternatives after (verbatim: "don't you think it's more important to just tell me what you recommend and why? And then say, if you're not sure about that, here's some other ways to go.").
- [operator-ruled] The sea trial's form is open and revisited at the end of the repairs (verbatim: "The C trial could just be a session where you and I work with things and make a decision together that everything seems to be okay.").
- [operator-ruled] Rationalize the finish without weakening it (verbatim: "Not to shortcut it, not to weaken it, just to rationalize about it.").
- [operator-ruled] Draft the finish as one decision (verbatim: "Keep the five paths as the remaining build work, with one independent review per path.").
- [operator-ruled] The amendment applied (verbatim: "Yes, apply the amendment to the contract").
- [operator-ruled] The predecessor handoff restored and both commits pushed (verbatim: "yes, restore the handoff and push both commits").
- [operator-ruled] This superseding handoff written and committed with the lease-expiry ledger row (verbatim: "yes").
- [agent-chose] The 89 blocking lines placed as 28 path criteria, 17 exit criteria and 44 regraded due by a named event, each with a holder; nothing dropped.
- [agent-chose] The canary conflict resolved by fixing the seven findings a green full check reads, and carrying only debt no gate reads (18 unreviewed bindings, the canary `catalog_edges:decision_findings` owes, the dock-trial records).
- [agent-chose] The ruling entry names RP-11's entry verb rather than spelling the unbuilt command, so the amendment adds no cli-alignment finding.

## Immediate Next Steps

1. Put to the operator, recommendation first, the renewal of the expired MX lease through the gz-mx skill (`uv run gz mx renew --attestor g0`, on the operator's word). Stop until ruled.
2. Open Path 1, intake, by putting its naming questions to the operator in one sitting, first the name of the § 13.6 specification-approval event, which canon does not name. Stop until ruled.
3. Build Path 1 as bounded tasks: RP-11's entry verb with the queued writer, the specification-approval event and the outcome lifecycle; each task one commit with its `Task:` trailer, lint and the fast static checks.
4. Close Path 1's repair order with one independent review, clearing its path criteria (the intake edge, the legend, the capability record) on evidence.
5. Then Path 2, identity (the one identifier module), opening the same way with its naming questions.

## Pending Work / Open Loops

- The finish after the paths, in order: the hexagon baseline raise; the exit criteria; GHI #1271; the sea trial; `gz mx exit` on the operator's words; the handback.
- Exit criteria to clear: the seven canary findings (GHI #1448, GHI #1446, the surviving mutant, the inconclusive `identifier-kinds`); the unit-tier failures at HEAD (`--one-home-terms` help at 83 chars, `test_hooks_guards` main on a clean cwd, doc-code citations, check-scope parity 120 vs 121, the § 13.2 kinds tuple, id-seam, the guard canaries); the work-structure draft's 4 failures (land it in requirements model § 13 or withdraw it); eight skills past review age (`gz-chores`, `gz-context`, `gz-manage`, `gz-quality`, `gz-workflow`, `gz-big-picture`, `gz-health-audit`, `gz-project`), each by a real `gz-skill-review`.
- Defect recorded as an insight this session: `src/gzkit/skills/gz-catalog/SKILL.md` is missing from `data/distribution_baseline_manifest.json` (since `3fa51c02f`); a warning now, it would refuse at the full-strength exit. A one-line fix before the exit.
- One pre-existing cli-alignment report: the unbuilt catalog entry verb named in `docs/governance/harbor-ro11-intake.md` and an older contract line; it clears when Path 1 lands the verb.
- `gz validate --id-seam` shows one advisory site, `_qc_negative_controls.py::_nc_outcome::compose`; Path 2's work.
- The dependency upgrade, still parked as `stash@{0}` with its patch and comparison under `artifacts/deps-upgrade-20261220/` (local); its lizard and ruff decisions are unchanged from the predecessor.
- Review leftovers carried: concurrent capability minting has no lock; the post-stage breach check is untested; `src/gzkit/work_package_store.py` writes non-atomically; nits F5 to F9 and N1 to N3.
- Carried into ordinary repair by the amendment: 18 canary bindings never reviewed, the canary `catalog_edges:decision_findings` owes, the dock-trial records.

## Verification Checklist

- `git status -sb` shows `main` level with `origin/main` after this handoff's commit is pushed.
- `git log --oneline -3` shows this handoff's commit above `7d0816da0` and `7bc60cc94`.
- `uv run gz handoff resume` reports 45 blocking contract lines.
- `grep -n "Finishing the drydock" docs/governance/harbor-pilotage-candidate-2026-10-15.md` finds the ruling entry.
- `uv run gz validate --waiver-ratchet` exits 0 with the ceiling still 6136 (the raise is not applied).
- `git stash list` shows the held deps-upgrade stash.
- The orientation's MX hangar section shows whether the lease has been renewed.

## Evidence / Artifacts

- `docs/governance/harbor-pilotage-candidate-2026-10-15.md` (§ Rulings of 2026-12-20, "Finishing the drydock"; § List of discrepancies; § Division of labor; § Mandate; § Exit)
- `docs/governance/safe-mode-doctrine.md`
- `.gzkit/templates/safe_mode_contract.md`, `src/gzkit/templates/safe_mode_contract.md`
- `docs/design/briefs/SPEC-operator-addendum.md`
- `docs/governance/ieee/requirements-model.md`
- `.gzkit/handoffs/20261220T111412Z-session-exit-bookmark.md` (folded here)
- `.gzkit/ledger.jsonl`, `.gzkit/insights/agent-insights.jsonl`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-20T23:49:52+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3233 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
