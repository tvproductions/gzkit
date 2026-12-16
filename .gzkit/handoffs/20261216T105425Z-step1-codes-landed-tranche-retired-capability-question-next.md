---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-16T10:54:25Z'
agent: claude-code
session_id: cca85291-d21f-4905-9cdc-e24557c9b9ca
continues_from: .gzkit/handoffs/20261216T082602Z-replacement-first-step0-landed-step1-vehicle-open.md
---

## The Picture

### Tactical

Now: step 1's first task, the three-letter catalog codes, is landed, independently reviewed (CONFIRMED, two minor findings fixed) and pushed at d12de8ce5; the retired word tranche is corrected out of everything this session wrote; the MX lease is renewed to about 10:39Z on 2026-12-17. Next: measure step 1's capability records task against RP-11 rulings 5 to 7, its revision of 2026-12-07 and requirements model § 13.6, then put its first structural question to the operator, the capability record's shape and data/catalog/capabilities.json.

### Operational

Step 1 of the order of work (contract § Rulings of 2026-12-16) runs as the named bootstrap exception the operator ruled 'b': direct drydock tasks, test-first, one commit per task with an independent reviewer for each task, every structural question a stop; it names step 1 only, and step 2's vehicle is put when step 1 lands. Of RP-11's three specified slices the codes are done; the capability records with the outcome's source, modules, OUT- id and specification approval, then gz catalog admit and gz catalog capability with the queued writer, remain. Steps 2 to 8 are unchanged; RO-0003 still waits for the FIX (step 4). 109 of 115 contract lines still block.

### Strategic

Unchanged since 20261216T082602Z: the new requirements, work, repair and release system is to replace the current one, and the drydock works toward that first; steps 1 to 6 are item 10's sea trial. One addition: the catalog's legend and codes now have the ruled three-letter shape, the first built piece of the outcome identity step 1 needs.

## Current State Summary

Resumed 20261216T082602Z (Fresh) and reported the design council inquiries: of the four council issues labelled for gzkit, the taxonomy review was answered (GO with five corrections, already folded into § 13.6); the strategic-disposition submission of 2026-12-16, governance outside gzkit and the genesis concerns have no council reply. The operator ruled step 1's vehicle 'b', booked with gz handoff decide and recorded in the contract (017347f01). Built step 1's first task test-first: family codes three letters and outcome codes SES1.4 in the model, schemas, audit lookup, legend, gz init seed, every fixture and negative control and the ledger producer probe (3187f91b8); the nine gz wp manpage examples re-observed in a scratch project seeded with SES1.1 on the operator's 'A', three of them found drifted earlier; a live-tree test failing since RP-0012 narrowed to its real guard; three renamed held hexagon tests labelled, their covers entries carried under the operator's 'A' as waiver-identity authorizations. An independent quality reviewer CONFIRMED the task; its two minor findings were fixed (0cf171046). The operator corrected the use of the retired word tranche; on 'a' the unpushed commits were rebuilt with corrected messages and the contract and baseline reasons reworded, RP-11's dated section kept with a forward note (9b5eebb09). Lease renewed on 'renew it' (d12de8ce5); pushed on 'yes'. The two session-exit bookmarks of 08:27Z and 08:28Z are folded here.

## Important Context

Retired terms: requirements model § 13.4 retires tranche (a repair or work order), task card and act or step (a task); read § 13.4 before writing live text, since no witness refuses a retired term yet (RP-0 owns the sub-id witness). Dated rulings and dated specification sections keep their words (W5); correct them by a forward note. The waiver ratchet treats a renamed baseline entry as a new identity; carrying one needs an authorization record in data/waiver_identity_baseline.json with the operator's verbatim ruling, never an agent's own. The catalog store holds eleven repair REQs and no outcome or catalog REQ; the narrowed live-tree test fails the moment one is admitted, so admission must update it. The work package manpage examples are now one consistent scratch run (RP-0016-astral, RP-0000-drydock, WP-0002-resume); re-observe them with the same driver approach when the verbs change. The .venv entry scripts had pointed at the checkout's former path; uv sync --reinstall repaired them. Review draft 1, docs/governance/work-structure-draft.md, stays untracked; commit by path, never git add -A.

## Decisions Made

- [operator-ruled] Step 1 runs as direct drydock tasks recorded as a named bootstrap exception (verbatim: "b").
- [operator-ruled] Re-observe all nine gz wp manpage examples in tranche 1's commit, as put (verbatim: "A").
- [operator-ruled] Authorize the three carried hexagon-baseline covers identities (verbatim: "A").
- [operator-ruled] Correct every unpushed use of the retired word tranche, rewriting the commit messages and trailer, the review per task (verbatim: "a").
- [operator-ruled] Renew the MX lease (verbatim: "renew it").
- [operator-ruled] Push the five commits (verbatim: "yes").
- [operator-ruled] Write a handoff and git sync (verbatim: "write handoff & git sync").
- [agent-chose] Narrowed the live-tree test to no outcome and no catalog REQ, since RP-0012's repair REQs made its whole-store assertion false since d4316d580.
- [agent-chose] Kept RP-11's dated § Tranches heading and added a forward note instead of renaming it, by W5, and told the operator it differed from the option as put.
- [agent-chose] Repaired the stale .venv with uv sync --reinstall; the lockfile did not change.

## Immediate Next Steps

1. Measure step 1's capability records task against docs/governance/harbor-ro11-intake.md rulings 5 to 7 and its revision of 2026-12-07 (a parent field on each catalog record, W3) and requirements model § 13.6, then put the first structural question to the operator: the capability record's fields and data/catalog/capabilities.json.
2. Build the task the operator rules, test-first, one commit with its trailer, then dispatch an independent reviewer for it.
3. Then the outcome's source, modules, OUT- id and specification approval; put the specification-approval event's name to the operator before writing it.
4. Then gz catalog admit and gz catalog capability with the queued writer in src/gzkit/catalog_ledger.py, and the narrowed live-tree test updated with the first admission.
5. When step 1 lands, put step 2's vehicle to the operator.

## Pending Work / Open Loops

Steps 1 (two tasks left) to 8 of the order of work; RO-0003-landed-close-under-lock waits for the FIX. Seven TestWorkPackages hexagon findings from 1bc9fefee fail at gz mx exit (insight of 2026-12-16). RP-11's three verbs and the specification-approval event are unbuilt. The council's replies to the strategic-disposition submission, governance outside gzkit and the genesis concerns are outstanding; read them only when the operator asks. 109 of 115 contract lines block; 40 chores overdue and 15 canaries unreviewed gate nothing.

## Verification Checklist

uv run gz handoff resume prints this position. git rev-list --left-right --count origin/main...HEAD prints 0 0. uv run gz obpi lock list shows mx-session ACTIVE until about 10:39Z on 2026-12-17. GZKIT_MX_FULL_STRENGTH=1 uv run gz validate --catalog --identifier-kinds --waiver-ratchet passes. uv run -m unittest tests.governance.test_catalog passes. git status --short shows only docs/governance/work-structure-draft.md untracked.

## Evidence / Artifacts

- `src/gzkit/models/catalog.py`, `src/gzkit/governance/trust_audits/catalog.py` and `data/catalog/families.json`, the three-letter codes.
- `src/gzkit/catalog_seed.json` and `src/gzkit/schemas/catalog_families.json`, the seed and schemas.
- `tests/governance/test_catalog.py`, the code tests and the narrowed live-tree test.
- `data/hexagon_test_baseline.json` and `data/waiver_identity_baseline.json`, the carried identities and their authorizations.
- `docs/user/manpages/wp-show.md`, one of the nine re-observed examples.
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`, § Rulings of 2026-12-16, step 1's vehicle.
- `docs/governance/harbor-ro11-intake.md`, the forward note on the retired term.
- `.gzkit/insights/agent-insights.jsonl`, the three insights of 2026-12-16.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-16T10:54:25+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3178 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
