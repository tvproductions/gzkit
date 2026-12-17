---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-17T09:23:50Z'
agent: claude-code
session_id: 8749aed0-ec81-48ad-8f19-b84f539d3b63
continues_from:
- .gzkit/handoffs/20261216T105425Z-step1-codes-landed-tranche-retired-capability-question-next.md
- .gzkit/handoffs/20261216T105531Z-session-exit-bookmark.md
---

## The Picture

### Tactical

Now: the capability records task is landed, reviewed twice and pushed, its negative control included; the outcome identity task is measured and every structural question ruled, recorded at 322b26736, nothing built. Next: renew the lease, then build that task's first part, the outcome record's OUT- id, source, modules and specification, test-first, one commit and an independent review.

### Operational

Step 1 of the order of work still runs as the named bootstrap exception. Of RP-11's work the codes and the capability records are done; the outcome's identity, source, modules and specification approval are ruled and split into three tasks (the record, naming by OUT- id, the ledger side); gz catalog admit and gz catalog capability follow, their names put first. Steps 2 to 8 are unchanged; RO-0003 still waits for the FIX (step 4). The contract lines stand at 109 blocking of 115 open.

### Strategic

Unchanged since 20261216T082602Z: the new requirements, work, repair and release system is to replace the current one, the drydock working toward that first, steps 1 to 6 being item 10's sea trial. Added today: the catalog has all three of its levels as records, each naming its parent by field, and the outcome's stable OUT- identity and approved specification are ruled.

## Current State Summary

Resumed 20261216T105425Z (Fresh) and booked the operator's proceed ("do next steps"). Step 1's capability records task is landed, reviewed twice and pushed (52f89bbcf, 27d751c80, 9244bf91e, 9557b8aaa, 0f85e2578): the capability record (code, family, name, scope, retired) in data/catalog/capabilities.json, landed empty; the outcome names its capability in a field and gz validate --catalog holds each record to its parent by field, never by code spelling (W3); the nine gz wp manpage examples re-observed with capability SES1 seeded, words unchanged; the ten new held hexagon tests carried under authorization; the requirements-catalog-parentage negative control and its canary, the canary killed on an isolated copy and awaiting the operator's review. Step 1's next task, the outcome's identity, source, modules and specification approval, is measured and all five structural questions ruled, recorded in the contract's § Rulings of 2026-12-17 at 322b26736 (not yet pushed at writing; this handoff's sync pushes it). Nothing of that task is built. The exit bookmark 20261216T105531Z is folded here.

## Important Context

Step 1 runs as the named bootstrap exception (contract § Rulings of 2026-12-16): direct drydock tasks, test-first, one commit per task with its Task trailer and an independent reviewer that never did the work, every structural question a stop, new verb and event names among them. The trailer for the outcome identity task is Task: TASK-rp11-outcome-identity. tests/governance/test_catalog.py is a held hexagon module and no REQ can be admitted yet, so any new test there is a new covers finding needing the operator's authorization to carry (precedent: ruling "a" of 2026-12-17); extending an existing test with a case adds no identity. When a change removes or renames a held test, read both kinds of hexagon finding at full strength, new and repaired, before claiming the baseline is unchanged (insight of 2026-12-17). gz validate --waiver-ratchet is solo-only: run it alone. The gz wp manpage examples are observed in-process by a driver that seeds the scratch catalog and stubs gh; the operator ruled re-observation whenever the seed changes. The ledger keys outcomes by OUT- id from the next task on; no outcome_transitioned event exists yet, so the switch is free. Canary binding check: five findings predate this session and are GHI #1448 and #1446.

## Decisions Made

- [operator-ruled] Resume and work the advised steps (verbatim: "do next steps").
- [operator-ruled] The capability record holds code, family, name, scope and retired (verbatim: "a").
- [operator-ruled] Carry the ten new held hexagon tests in data/hexagon_test_baseline.json, each authorized (verbatim: "a").
- [operator-ruled] Re-observe the nine gz wp manpage examples with capability SES1 seeded (verbatim: "a").
- [operator-ruled] A new outcome under a retired capability is refused; outcomes filed before its retirement stay valid, enforced by the entry verb (verbatim: "A").
- [operator-ruled] Add a negative control for the parent-field checks in this task, its own commit with an independent review (verbatim: "A").
- [operator-ruled] Push the five capability commits (verbatim: "push").
- [operator-ruled] The outcome's source is one object, door and record, door one of five (verbatim: "A").
- [operator-ruled] The deferred-finding door admits an outcome only when the finding's owning outcome does not exist yet (verbatim: "A").
- [operator-ruled] The specification is a path field under docs/design/outcomes/, null until specified (verbatim: "A").
- [operator-ruled] The approval event is outcome_specification_approved (verbatim: "A").
- [operator-ruled] Other records and events name an outcome by its OUT- id (verbatim: "A").
- [operator-ruled] Stop for today, write a handoff folding the bookmark, and sync (verbatim: "A").
- [agent-chose] Read the operator's "yes" to an either-or question as starting the measurement, which only read, and said so.
- [agent-chose] Removed two older repaired-but-held hexagon keys (test_mx_enter's safe-mode refusal, TestWorkPackages' alias test) with this task's two, as the validator's recovery directs.
- [agent-chose] Added the validate manpage's missing return_to_service.json row while editing its catalog table.
- [agent-chose] Split the outcome identity build into three tasks: the record; naming an outcome by OUT- id; the ledger side.

## Immediate Next Steps

1. Build task 1 of the outcome identity work, test-first: the outcome record's OUT- id, source as {door, record} with each door's record form, modules in the repair footprint's shape, and the nullable specification path checked to exist; gz validate --catalog refuses each breach; schemas, seed, fixtures and the negative controls follow; one commit with Task: TASK-rp11-outcome-identity, then an independent reviewer.
2. Before task 2, put one question to the operator: whether gz wp new --outcome keeps accepting a code during the switch to OUT- ids.
3. Task 2: a REQ's member_of and a work package's outcome name the OUT- id; the gz wp verbs, their tests and the nine manpage examples re-observed; one commit and its review.
4. Task 3: the lifecycle set to § 13.6's states (planned, in_progress, implemented and reviewed removed, withdrawn added), outcome_transitioned keyed by OUT- id, and the outcome_specification_approved event with its writer in src/gzkit/catalog_ledger.py; one commit and its review.
5. Then gz catalog admit and gz catalog capability with the queued writer, the retired-capability refusal and the deferred-finding door's condition at admission; put each verb's name to the operator first.

## Pending Work / Open Loops

- The requirements-catalog-parentage canary awaits the operator's review (gz canary review --claim requirements-catalog-parentage --attestor g0 --operator-text "<words>"), one of sixteen pending.
- GHI #1448 (three catalog canaries stale since the store kind rename) and GHI #1446 (one-home-terms claims with no canary) stand open; both fail the canary binding check at full strength.
- docs/governance/work-structure-draft.md stays untracked; it names gz catalog admit and gz catalog capability, which fail gz validate --cli-alignment at full strength while it sits in the tree.
- The seven TestWorkPackages hexagon findings from 1bc9fefee stand, booked as an insight on 2026-12-16.
- The MX lease ends about 10:40Z on 2026-12-17; the next session renews it (operator only).

## Verification Checklist

uv run gz handoff resume prints this position. git rev-list --left-right --count origin/main...HEAD prints 0 0 after this handoff's sync. GZKIT_MX_FULL_STRENGTH=1 uv run gz validate --catalog --identifier-kinds passes; run GZKIT_MX_FULL_STRENGTH=1 uv run gz validate --waiver-ratchet alone, since it refuses other scopes beside it. GZKIT_MX_FULL_STRENGTH=1 uv run gz validate --hexagon-tests reports 706 unique new findings and no repaired-but-held one. uv run -m unittest tests.governance.test_catalog passes. The contract's § Rulings of 2026-12-17 holds ten rulings.

## Evidence / Artifacts

- `data/catalog/capabilities.json`
- `src/gzkit/schemas/catalog_capabilities.json`
- `src/gzkit/models/catalog.py`
- `src/gzkit/governance/trust_audits/catalog.py`
- `src/gzkit/governance/trust_audits/_qc_negative_controls.py`
- `src/gzkit/governance/trust_audits/_qc_nc_entrypoints.py`
- `data/guard_canaries.json`
- `data/hexagon_test_baseline.json`
- `data/waiver_identity_baseline.json`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`
- `docs/user/manpages/validate.md`
- `docs/user/manpages/wp-show.md`
- `tests/governance/test_catalog.py`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-17T09:23:50+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3191 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
