---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-23T08:44:45Z'
agent: claude-code
continues_from: .gzkit/handoffs/20261223T083859Z-ro0004-opened-fifth-requirement-and-contract-rewrite-drafted.md
---

## The Picture

### Tactical

The operator has approved RO-0004's fifth requirement and its 54-path change order. Neither is applied yet: the next session writes the requirement, notes it on #1455, applies the change order, reports both ids, and stops.

### Operational

RP-0005 stays the front, since its withdraw verb is what lets the Operator Addendum's new outcome replace OUT-0001. Approval no longer stands in the way. Next in the way is how many independent reviews an order needs, which RO-0004 meets before its freeze; that is the first of the contract rewrite's nine open decisions and is put to the operator on its own.

### Strategic

The aim is unchanged: replace the ADR-to-OBPI process with one that works end to end, and leave the drydock on sound evidence. The existing contract stays in force while its rewrite is under review. The register stands at 46 blocking lines of 119 open.

## Current State Summary

This session wrote only this handoff. On the operator's instruction, the catalog and RP-0005's footprint were left as they were.

- **Approved, not applied:** `catalog-resume-refuses-altered` with criteria 6 to 8, criterion 8 clarified, and the 54-path change order, both drafted in `77bef74a3`.
- **RO-0004-catalog-verbs-after-entry:** opened, no baseline, no holds. Four requirements are recorded, REQ-0019 to REQ-0022. No REQ-0023 exists.
- **RP-0005-work-packages:** initiated, carrying GHI #1455, with 20 declared paths.
- **Contract rewrite:** `b1dbac9a0` is a review draft, not in force. All nine decisions are open. The binding contract is unchanged since `3eebd327a`.

Nothing is frozen, reviewed or implemented.

## Important Context

**Where the drafts are.** `docs/governance/ro-0004-fifth-requirement-draft-2026-12-23.md` holds the requirement, its eight criteria and every path. `docs/governance/harbor-contract-rewrite-draft-2026-12-23.md` holds the proposed contract and the nine decisions. The first still calls itself an unapproved draft and carries criterion 8 without the clarification; the operator's words in § Decisions Made govern.

**Criterion 8 as clarified.** Suggested wording for the recorded requirement, the agent's phrasing of the operator's clarification:

- State: an edit or a withdrawal that is booked and whose store write then failed.
- Outcome: `gz validate --catalog` names it. The same verb's `--resume` never books again. If the stored value is the one expected before the booking, it writes the booked form. If the booked form is already stored, it reports completion and writes nothing. If any other value is stored, it refuses, names the record and the fields, and overwrites nothing.
- Evidence: a unit test on a temporary catalog and ledger, in `tests/commands/test_catalog_edit.py`.

The other seven criteria and the statement are approved as drafted.

**The change order.** Use the draft's change and superseded texts, with one `--module` for each of the 54 paths. All 54 were checked on disk this session and exist. The paths for files that do not exist yet stay pending: three manpages, the verbs' module, `test_catalog_edit.py`, `test_catalog_reopen.py` and `test_catalog_withdraw.py`. A second change order adds them once they exist and needs the operator's words then.

**Independent review, the conflict to bring first.** The 2026-12-20 ruling closes each order by one independent review and retires the per-task reviewer. The runtime asks for a nine-criteria review before the freeze, three reviews of the proof (specification, quality and adversarial) and a final inspection. The draft recommends A: keep the nine-criteria review, then one independent reviewer covers the rest in a single pass at the end; the runtime may need a change to accept that, which would come back to the operator. B: the runtime's reviews stand as built and the ruling is amended.

**A8, the eleven existing repair requirements.** All match their first commits. What each held before its first commit is unresolved for all eleven, and none has a creation row on the ledger. Any that cannot be substantiated goes to the operator.

**Task trailer.** The runtime counts a commit as RP-0005's work only when the trailer starts `TASK-rp-0005-work-packages-`.

**Reference edits to RO-0004, not ruled.** The predecessor handoff lists them in its § Important Context, with the proposed correction to contract line 3033. This approval does not cover them.

## Decisions Made

- [operator-ruled] The fifth requirement and the change order approved (verbatim: "I approve `catalog-resume-refuses-altered`, including criteria 6–8, and the 54-path change order in `77bef74a3`.").
- [operator-ruled] Criterion 8 clarified (verbatim: "Clarify criterion 8 in the recorded requirement: resume finishes the existing booking without booking again, and must refuse an unexpected stored value without overwriting it. If the booked value is already present, report completion without writing it again.").
- [operator-ruled] The work on resumption and its stop (verbatim: "On resumption, write the fifth requirement, note it on GitHub issue #1455, and apply the approved footprint change to `RP-0005-work-packages`. Return the requirement ID and change-order record. Keep the paths for files that do not exist yet pending. Stop before independent review, freeze, or implementation.").
- [operator-ruled] This session's limit (verbatim: "Leave the catalog and package footprint as they are for this session.").
- [operator-ruled] The contract rewrite stays a draft (verbatim: "Carry `b1dbac9a0` forward as the review draft. Keep the existing contract in force and preserve the discrepancy grades. The nine decisions remain open. Bring the independent-review conflict first because it is the next one RO-0004 will encounter. Keep that decision separate from the approved footprint change.").
- [agent-chose] Suggested wording for the clarified criterion 8, in § Important Context, so the operator's three cases are each testable.

## Immediate Next Steps

1. Check that the ledger, catalog and worktree still match § Current State Summary, then write the fifth requirement on RP-0005-work-packages with `gz wp req new`, slug `catalog-resume-refuses-altered`, kind BEHAVIOR, problem report 1455, with criterion 8 as clarified.
2. Comment on GHI #1455 that this fifth requirement is recorded and give its id.
3. Record the approved 54-path change order on RP-0005-work-packages with `gz wp change`, rung `change_order`, on the operator's approving words. Leave the paths of files that do not exist yet out.
4. Return the requirement id and the change-order record to the operator, then STOP: no independent review, no freeze, no implementation.
5. As a separate matter, put the independent-review conflict to the operator: the first of the contract draft's nine decisions, one at a time.

## Pending Work / Open Loops

- Not authorized: any review, freeze or implementation of RO-0004, the second change order for files not yet created, the RO-0004 reference edits, and landing the contract rewrite.
- The other eight contract decisions follow the first, one at a time.
- `data/catalog/work_packages.json` uses the old slice name at lines 226, 227 and 551; no verb edits that text.
- Five register lines may be out of date and were not cleared: 3122, 3123, 3124, 3043 and 3151. Each needs its evidence read.
- The rulings store and CI, left open on 2026-12-22, have no draft text to work from.
- The MX lease is expired; renewing it is the operator's decision, through gz-mx.
- The Operator Addendum's replacement waits for the withdraw verb.

## Verification Checklist

- `uv run gz wp order show RO-0004` reads opened, baseline none.
- `uv run gz wp show RP-0005-work-packages` reads initiated, delivering #1455, with 20 declared paths.
- `uv run gz validate --catalog` passes, and `data/catalog/reqs.json` holds no REQ-0023.
- `git log -1 -- docs/governance/harbor-pilotage-candidate-2026-10-15.md` names `3eebd327a`.
- All four were run this session and read as stated. Not run: the unit tests, `gz check`, Behave, the docs build.

## Evidence / Artifacts

- `docs/governance/ro-0004-fifth-requirement-draft-2026-12-23.md`
- `docs/governance/harbor-contract-rewrite-draft-2026-12-23.md`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`
- `.gzkit/handoffs/20261223T083859Z-ro0004-opened-fifth-requirement-and-contract-rewrite-drafted.md`
- `data/catalog/orders.json`, `data/catalog/reqs.json`, `data/catalog/work_packages.json`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-23T08:44:45+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3322 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
