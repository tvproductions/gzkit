---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-16T08:26:02Z'
agent: claude-code
session_id: 55ebf235-3efd-4086-98c2-988fee16b1c2
continues_from: .gzkit/handoffs/20261216T064112Z-ro0002-redirected-ro0003-opened-exit-recut-b.md
---

## The Picture

### Tactical

Now: steps 0 and the #1454 repair are landed and pushed; step 1 of the order of work, the catalog outcome and catalog REQ with the verb that admits them, waits on one question put to the operator and not yet answered: which vehicle step 1 runs in (A, a repair order under RP-0011 with stand-in repair REQs; B, direct drydock tasks recorded as a named bootstrap exception, recommended; C, build steps 1 and 2 then a work order after the fact). Next: re-put that question, then build step 1 in the vehicle ruled.

### Operational

The drydock keeps all thirteen exit items with the replacement worked first (operator "b", contract § Rulings of 2026-12-16), in the approved order: 0 the five corrections into § 13 (done, a6f0da041), 1 catalog outcome and REQ, 2 work package and work order, 3 task record, 4 FIX (RO-0003 waits for it), 5 Release Package, 6 feature package, 7 RP-14, 8 the rest of § Exit. 109 of 115 contract lines still block. The MX lease was renewed about 10:39Z on 2026-12-15 and runs out about 10:39Z on 2026-12-16.

### Strategic

The new requirements, work, repair and release system is to replace the current one, and the drydock now works toward that first; steps 1 to 6 are item 10's sea trial, the goal's test of done. The operator's five corrections from the outside review are canon in requirements model § 13.6, recorded as the operator's directive. Step 1 faces a bootstrap: canon (§ 13.1, W80) runs drydock construction as work orders binding catalog REQs, which are exactly what steps 1 and 2 build.

## Current State Summary

Resumed after 20261216T064112Z. On the operator's word, read the outside review's answer on the taxonomy record: the operator's ruling GO subject to five corrections. Measured why the drydock continues (56 days out; 109 of 115 lines blocking; only RP-0012 ever initiated, none closed; no order closed proceed; the catalog empty of outcomes and catalog REQs) and put A, B or C; the operator chose B, all thirteen items kept with the replacement first, and approved the order of work, recorded at d5f38c6b3. Step 0: drafted § 13.6 with amended notes across the requirements model and the contract's § How work moves and RP-5 row, keeping the SES1.4 code beside the new OUT- record id; the --identifier-kinds scope holds § 13.2 and the identifier module equal, so the OUT kind was added test-first (a6f0da041). The first QAI inspection made gz validate --catalog fail at full strength; filed GHI #1454, fixed it test-first (6fe01edd2), took two independent quality-reviewer rounds (both CONFIRMED) and their follow-ups (ccb25f84c, 9d3bea50d), recorded the red witnesses (9db80c4a9), posted the review and closed #1454 as fixed. Pushed to origin at 9db80c4a9. Measured step 1 against RP-11's specification and § 13.6: none of its three tranches has landed. Put the vehicle question; the operator asked for this handoff instead of answering.

## Important Context

Step 1's scope, measured 2026-12-16: the eleven families are one letter (X, H, C, M, P, D, R, G, A, L, Q) against the ruled three letters (AIR, SES, CTL, MNT, PKG, DEC, RQW, GAT, ATT, LED, QUA); OUTCOME_CODE_PATTERN is ^[A-Z][1-9][0-9]*(\.[1-9][0-9]*)*$ against ^[A-Z]{3}[1-9][0-9]*\.[1-9][0-9]*$; no Capability model or capabilities.json; Outcome lacks source, modules, the OUT- id and the specification approval; no gz catalog verb; catalog_ledger.py derives queued but writes no outcome_transitioned. RP-11's specification (docs/governance/harbor-ro11-intake.md) names three tranches and says the contractor stops on every structural question, new verb and event names among them; § 13.6 adds a specification-approval event whose name is not yet ruled. --identifier-kinds compares § 13.2's table with gzkit.core.domain.identifiers row by row: canon and code move together. The arb red --commit witness grades a commit only against its own tests. Committed files do not name the outside review service; its answers enter only as the operator's directive. Review draft 1, docs/governance/work-structure-draft.md, stays untracked; its 12 one-home-terms findings are its own and appear only while it sits in the tree.

## Decisions Made

- [operator-ruled] Read the outside review's answer on the taxonomy record; its five corrections are the operator's own ruling.
- [operator-ruled] The drydock keeps all thirteen exit items and works the replacement first (verbatim: "b").
- [operator-ruled] The order of work, steps 0 to 8, with RO-0003 held until the FIX lands (verbatim: "approve").
- [operator-ruled] Write § 13.6 and its amendment notes as drafted, the SES1.4 code kept beside the OUT- id (verbatim: "yes, proceed").
- [operator-ruled] File a GHI for the forward rule's refusal of inspection events and fix it now (verbatim: "A").
- [operator-ruled] Push the six commits before step 1 (verbatim: "yes").
- [operator-ruled] Write a fresh handoff and git sync (verbatim: "fresh h/o and git sync").
- [agent-chose] Added the OUT kind to the identifier module in step 0's commit, since --identifier-kinds refuses canon moving alone; told the operator it went beyond the shown draft.
- [agent-chose] Acted on the reviewer's minor findings for #1454 before closing, as PRIME DIRECTIVE defects in flight, and sent the follow-up back for a second confirmation.

## Immediate Next Steps

1. Re-put the step 1 vehicle question to the operator: A, a repair order under RP-0011 with stand-in repair REQs, full lifecycle; B, direct drydock tasks, test-first, one commit per task, an independent review per tranche, recorded as a named bootstrap exception (recommended); C, build steps 1 and 2 first and put step 1 through a work order after the fact.
2. Renew the MX lease through the gz-mx skill on the operator's word; it runs out about 10:39Z on 2026-12-16.
3. Build step 1 in the vehicle ruled, RP-11's tranches in order: the three-letter codes, capability records with the outcome's source, modules, OUT- id and specification approval, then gz catalog admit and gz catalog capability with the queued writer. Put each structural question, new event names among them, to the operator first.
4. Then step 2, the work package and work order, through the vehicle step 1 provides.

## Pending Work / Open Loops

Steps 1 to 8 of the order of work. RO-0003-landed-close-under-lock waits, opened and holding nothing, until the FIX lands (step 4). Code and docs the five corrections still need, each its owning package's: the completion hook's self-close exception (RP-14, taxonomy item 35), the safe-mode doctrine's Release Package section (RP-6, item 16), the specification-approval and release_recorded events (steps 1 and 5). RP-0012 carries #1450 and #1451. GHI #1341 waits on RP-13, #1453 is for civil rule, #1449 still sweeps nested sessions' bookmarks into commits. 109 of 115 contract lines block. 40 chores overdue and 15 canaries unreviewed gate nothing.

## Verification Checklist

uv run gz handoff resume prints this position. uv run gz obpi lock list shows mx-session ACTIVE until about 10:39Z on 2026-12-16. GZKIT_MX_FULL_STRENGTH=1 uv run gz validate --catalog and --identifier-kinds pass. git rev-list --left-right --count origin/main...HEAD prints 0 0 after the sync. git status --short shows only docs/governance/work-structure-draft.md untracked.

## Evidence / Artifacts

- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`, § Rulings of 2026-12-16 and the amended § How work moves and RP-5 row.
- `docs/governance/ieee/requirements-model.md`, § 13.6 and its amendment notes.
- `src/gzkit/core/domain/identifiers.py` and `tests/core/domain/test_identifiers.py`, the OUT kind.
- `src/gzkit/governance/trust_audits/catalog_forward.py`, `src/gzkit/governance/trust_audits/catalog.py` and `tests/governance/test_catalog_forward_rule.py`, the #1454 fix.
- `docs/governance/harbor-ro11-intake.md`, step 1's specification.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-16T08:26:02+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3171 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
