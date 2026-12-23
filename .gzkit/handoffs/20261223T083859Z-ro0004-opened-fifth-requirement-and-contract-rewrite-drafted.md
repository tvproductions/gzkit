---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-23T08:38:59Z'
agent: claude-code
continues_from: .gzkit/handoffs/20261223T071050Z-rp0005-initiated-drafts-await-approval.md
---

## The Picture

### Tactical

RO-0004 is open and unfrozen. Its fifth requirement and 54-path change order are drafted and wait for the operator's answer. The contract rewrite is drafted and waits for nine decisions.

### Operational

RP-0005 stays the front, since its withdraw verb is what lets the Operator Addendum's new outcome replace OUT-0001. In the way: approval of the change order, then the question of how many independent reviews an order needs, then the freeze. The contract rewrite runs beside it and does not hold it up.

### Strategic

The aim is unchanged: replace the ADR-to-OBPI process with one that works end to end, and leave the drydock on sound evidence. What changed is that the whole agreement can now be read in one sitting, with the conflicts between its rulings named. The register stands at 46 blocking lines of 119 open.

## Current State Summary

RO-0004-catalog-verbs-after-entry is opened in RP-0005-work-packages on the operator's approval, carrying GHI #1455 and four repair requirements, REQ-0019 to REQ-0022 (`d7269924f`). Two drafts wait for the operator, neither applied:

- RO-0004's fifth requirement, `catalog-resume-refuses-altered`, and the revised change order of 54 paths (`77bef74a3`).
- The drydock contract rewritten from top to bottom, with nine decisions for the operator (`b1dbac9a0`).

The last question put is unanswered: whether to approve the fifth requirement with the agent's three added criteria (6, 7 and 8), write it to the catalog, note it on #1455 and apply the 54-path change order, stopping before the independent review and the freeze. The operator's reply, "fresh handoff & git sync", asked for this handoff and the sync and is not that approval.

Nothing is frozen, reviewed or implemented. The binding contract is unchanged since `3eebd327a`.

## Important Context

**Where the drafts are.** `docs/governance/ro-0004-fifth-requirement-draft-2026-12-23.md` holds the requirement, its eight criteria and every path. `docs/governance/harbor-contract-rewrite-draft-2026-12-23.md` holds the proposed contract, the nine decisions, the readings made, and where every open line and old section goes. Read them there; this handoff does not repeat them.

**Contract rewrite, what was read.** All current sections, the rulings of 2026-10-17 to 2026-12-22 and the whole register. The superseded sections and the passage log were not re-read. A script matched all 119 open lines, 46 blocking and 73 not, with grades unchanged. The tools read the contract's path and four headings: What is suspended, Exit, List of discrepancies, Passage log.

**The nine decisions, in the draft's order:** independent review; blocking lines waiting on deferred minting (3007, 3023); the exit command; the sea trial; the 30 tests naming no requirement (3081, 3082); the catalog at handback; lines without a full grade, holder or event (3147, 3158, 3159, 3064, 3075); exit work with no line; where the history lives. The first meets RO-0004 at its freeze.

**The change order's limits.** A path must exist to be declared, so the three manpages, the verbs' module and three new test files need a second change order once they exist. The `.claude` and `.agents` skill copies follow their source; `src/gzkit/skills/` copies do not and are declared.

**A8, the eleven existing repair requirements.** All match their first commits. What each held before its first commit is unresolved for all eleven, and none has a creation row on the ledger. Any that cannot be substantiated goes to the operator.

**Task trailer.** The runtime counts a commit as RP-0005's work only when the trailer starts `TASK-rp-0005-work-packages-`. `d7269924f` used another form and is not counted; the agent proposed leaving it, since the operator had verified it by its id.

**Proposed reference edits to RO-0004, shown to the operator in chat and not ruled.** Each replaces the old slice name with `RO-0004-catalog-verbs-after-entry`:

- the contract, lines 479, 482 and 3048;
- `docs/governance/harbor-contractor-brief.md` lines 13 (whose "step 4" should also read step 5) and 17 (dropping "the delivery close");
- `docs/governance/harbor-ro5-work-packages.md` lines 94 and 102;
- `docs/governance/harbor-ro13-mode-contract.md` line 41;
- `docs/governance/harbor-ro14-obpi-forward-migration.md` lines 165 and 170;
- `docs/user/manpages/wp-req-new.md` line 59.

Contract line 3033 needs the id and a correction. Proposed: "the catalog has no verb to edit, reopen or withdraw an outcome or edit a REQ after entry, and the order-freeze lock does not exist (W46, W58). Carried by `RO-0004-catalog-verbs-after-entry`. Moving an outcome landed as `gz catalog transition`; a package close moving its outcome was overtaken by RP-12 ruling 30 and requirements model § 13.6." Its authority sentence stays.

`data/catalog/work_packages.json` lines 226, 227 and 551 also use the old name. That file changes only through verbs and none edits this text, so they have no route yet.

## Decisions Made

- [operator-ruled] The package for RO-0004 approved (verbatim: "I approve the issue, the four repair requirements, and the proposed `catalog-verbs-after-entry` repair order, including the six additions. Record explicitly that order termination leaves the outcome in place. Withdrawal is a separate operator act after the package closes.").
- [operator-ruled] Evidence for the starting records and the withdrawal test (verbatim: "For A8, establish the eleven existing repair requirements’ starting records from verified history. Surface any record whose starting state you cannot substantiate. Keep D3’s ledger-fixture evidence distinct from evidence of a real package close through RP-14.").
- [operator-ruled] Unresolved history stays visible (verbatim: "Keep any unresolved pre-commit provenance explicit.").
- [operator-ruled] Contract line 3083 (verbatim: "Yes, line 3083 belongs in `RO-0004`. Draft `catalog-resume-refuses-altered` as the fifth repair requirement and include its six paths in the proposed change order.").
- [operator-ruled] The stop on that draft (verbatim: "Bring back the revised draft before writing the requirement or applying the change order. Keep the stop before freeze.").
- [operator-ruled] The contract rewrite (verbatim: "Pick up the December 22 renegotiation and bring me a draft of the whole current agreement, organized around purpose, authority, remaining work, and return to service. Preserve the historical record and show where every open discrepancy goes. Flag any conflict that needs my decision.").
- [operator-ruled] The two kept apart (verbatim: "Keep this draft separate from the RO-0004 footprint change so the rewrite doesn’t hold up the repair.").
- [agent-chose] Added criteria 6, 7 and 8 to the fifth requirement, marked as additions for the operator to accept or refuse.
- [agent-chose] Removed RP-0005's row from `data/held_package_issue_baseline.json`, which the attach of #1455 required.

## Immediate Next Steps

1. Ask the operator for the ruling on the RO-0004 draft: the fifth requirement with its three added criteria, the note on #1455 and the 54-path change order. Before repeating anything, check the ledger and the worktree.
2. On approval, write the requirement with `gz wp req new`, comment on #1455, and record the change order with `gz wp change` on the operator's words. Stop before the independent review and the freeze.
3. Put the contract draft's nine decisions one at a time, independent review first, because RO-0004's freeze meets it.
4. Bring the operator the RO-0004 reference edits listed in § Important Context.

## Pending Work / Open Loops

- Not authorized: the fifth requirement, the change order, the reference edits, any review, freeze or implementation, and landing the contract rewrite.
- Five register lines may be out of date and were not cleared: 3122, 3123, 3124, 3043 and 3151. Each needs its evidence read.
- The rulings store and CI, left open on 2026-12-22, have no draft text to work from.
- The MX lease is expired; renewing it is the operator's decision, through gz-mx.
- The Operator Addendum's replacement waits for the withdraw verb.

## Verification Checklist

- `uv run gz wp order show RO-0004` reads opened, with no baseline.
- `uv run gz wp show RP-0005-work-packages` reads initiated, carrying #1455, with 20 declared paths.
- `uv run gz validate --catalog` passes; no `REQ-0023` is in `data/catalog/reqs.json`.
- `git log -1 -- docs/governance/harbor-pilotage-candidate-2026-10-15.md` names `3eebd327a`.
- Run this session on the drafts: the one-home-terms, documents, CLI-alignment and catalog scopes and a strict docs build. Not run: the unit tests, `gz check`, Behave.

## Evidence / Artifacts

- `docs/governance/ro-0004-fifth-requirement-draft-2026-12-23.md`
- `docs/governance/harbor-contract-rewrite-draft-2026-12-23.md`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`
- `data/catalog/orders.json`, `data/catalog/reqs.json`, `data/catalog/work_packages.json`
- `data/held_package_issue_baseline.json`
- `.gzkit/insights/agent-insights.jsonl`, `.gzkit/ledger.jsonl`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-23T08:38:59+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3317 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
