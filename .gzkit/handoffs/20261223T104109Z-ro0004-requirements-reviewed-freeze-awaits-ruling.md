---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-23T10:41:09Z'
agent: claude-code
session_id: 13049df2-85ad-4390-9161-b801049fc479
continues_from: .gzkit/handoffs/20261223T084445Z-ro0004-fifth-requirement-and-change-order-approved.md
---

## The Picture

### Tactical

RO-0004 is one decision from its freeze. Its five requirements passed independent review and are in the catalog, and the freeze is drafted and rehearsed. The operator has not yet ruled on booking it. Next is that ruling; the risk is treating the draft as approved.

### Operational

RP-0005 is still the front, because its withdraw verb is what lets the Operator Addendum's new outcome replace OUT-0001. The review conflict that stood in the way is ruled and built: a drydock order closes on one complete independent review. After the freeze come commencement, the build, the closing review, the inspections and Gate 5. Eight skills past review age keep the full check red and block return to service.

### Strategic

The aim is unchanged: replace the ADR-to-OBPI process with one that works end to end, and leave the drydock on sound evidence. This session showed the requirements review earning its place, catching ten defects before anything was frozen. Line 3043 now also requires that a work package stop freezing requirements itself, which ties the exit to the ruled model. The contract rewrite stays a draft.

## Current State Summary

RO-0004 has five reviewed requirements in the catalog and a rehearsed freeze draft. It is still opened, with no baseline. Nothing is frozen, commenced or implemented.

- **Requirements:** REQ-0023 was written and noted on #1455, then the nine-criteria review failed REQ-0019 to REQ-0022 on wording. REQ-0024 to REQ-0027 supersede them (`41c6d6523`). All five passed the third review, receipt `arb-step-specreview-e5655cff03fc4d62bdffbdae177f24a4`, and the stored text matches what it read.
- **RP-0005-work-packages:** initiated, 74 declared paths after the 54-path change order.
- **Closing-review rule:** built and pushed (`b591dedc3`). While the drydock session bound to RTS-0001 is open, an order in a package it carries closes on one complete `adversarial` receipt. Every other order keeps three reviews.
- **Freeze:** drafted in `docs/governance/ro-0004-freeze-draft-2026-12-23.md` (`7608ad224`) and put to the operator, who asked for this handoff instead of answering. It is not approved.

## Important Context

**The freeze is two acts, in order.** First a change order adding two documents to RP-0005's footprint, then the freeze. The change order repairs an agent error: the requirement drafts were committed under a trailer starting `TASK-rp-0005-work-packages-`, which makes their files the package's work, and acceptance would refuse them. The freeze draft holds the exact change text, risk note, baseline, declared control and evidence. Both acts ran cleanly on a throwaway clone.

**Trailers.** Commit only RP-0005's own footprint work under `TASK-rp-0005-work-packages-`. Drafts, handoffs and contract edits take another, such as `TASK-rp5-` or `TASK-rp0-`.

**What the freeze commits the build to.** `validator:catalog` is declared, so a red-witness inspection is owed on one commit in which every production hunk is caught by that commit's own tests. The whole replay in `gz validate --catalog` therefore lands in one commit, though the order's procedure spreads it over two steps. The order's purpose and procedure still name REQ-0019 to REQ-0022; the frozen baseline governs.

**The fence.** From the freeze until the order commences, a write to any `src/` file in the footprint is refused, for any purpose.

**The closing reviewer** runs under `gz arb step --max-output-chars -1`, since the default keeps 8,000 characters and a five-requirement review is longer. Its dispatch line goes in the reviewer's command, and its `coverage` names every requirement.

**`gz check` is red** on one step, the skill audit: eight skills past their review age, held by contract line 3200. The push log's `gz check (pre-push gate) Passed` does not mean the full check ran; it does not run while the drydock is open.

**Requirements reviews** start a second Claude session, whose exit leaves a bookmark in `.gzkit/handoffs/`. Commit it with the next change.

## Decisions Made

- [operator-ruled] Independent review, contract decision 1, for the remaining drydock paths (verbatim: "Choose A. Keep the nine-criteria requirements review before freeze. At the end, have one independent reviewer cover specification, quality, and adversarial evidence in one consolidated review.").
- [operator-ruled] What a closing receipt must be (verbatim: "For closing readiness, require one current, independent receipt that covers and approves all bound requirements against their current proof. Keep earlier receipts and findings in the record.").
- [operator-ruled] The closing-review repair landed with the skill audit red, for that push alone (verbatim: "I accept `gz check` remaining red for this push on the eight existing `SKA-LAST-REVIEWED-STALE` failures.").
- [operator-ruled] Line 3200 stays open (verbatim: "Keep line 3200 open. Each skill needs a real review before return to service.").
- [operator-ruled] A repair requirement whose start cannot be proven is booked from its earliest committed content, marked unverified, and named by the check without failing (verbatim: "a", to decision 1 of the replacements draft).
- [operator-ruled] The lock counts a work package's own freeze as a temporary measure, and line 3043 clears only once `gz wp freeze` no longer freezes requirements for a work package (verbatim: "yes, approve it with the line 3043 addition").
- [operator-ruled] The four replacement requirements written to the catalog as reviewed, the agent's listed additions included, and noted on #1455 (verbatim: "yes").
- [operator-ruled] This handoff (verbatim: "create fresh handoff and git sync").
- [agent-chose] Replaced the four requirements under RP-12 ruling 48, a corrected requirement written beside the unfrozen one, each carrying `--supersedes`.
- [agent-chose] Left the reviewed text unchanged for the third review's minor notes and carried them to the risk note and the closing reviewer's brief, since any change would need another review.
- [agent-chose] Proposed `validator:catalog` as the one declared control. The two skills are left out because their inspection waits on a self-test RP-13 has not built.

## Immediate Next Steps

1. Put the open question to the operator again: approve booking both acts in `docs/governance/ro-0004-freeze-draft-2026-12-23.md`, the change order adding two documents to RP-0005-work-packages, then the freeze of RO-0004-catalog-verbs-after-entry as drafted.
2. On approval only, book the change order with `gz wp change` and then the freeze with `gz wp order freeze`, passing the operator's words verbatim and every value as the draft gives it. Check with `gz wp order show RO-0004`, commit, push, and stop.
3. Before commencement, put to the operator whether any safeguard is isolated during the work, a tag or a stated `--no-isolation`. Commencing is the operator's separate decision.
4. As a separate matter, put decision 2 of the contract rewrite to the operator, the blocking lines that wait on deferred work, one decision at a time.

## Pending Work / Open Loops

- Not authorized: the footprint change order, the freeze, commencement and implementation of RO-0004.
- Seven files do not exist yet and need their own change order once they do: three manpages, the verbs' module, and the edit, reopen and withdraw test modules.
- The build must test a stored record with no start on the ledger; the first requirement's statement covers it and no criterion plants it.
- Names still needed from the operator at the start of the build: the resume of `gz wp req new`, the act that books existing starts, and the act that clears an unverified mark.
- What the first eleven repair requirements held before their first commits is unresolved. No start has been established for any of the twenty.
- Contract rewrite: eight of nine decisions open. It stays a draft, and the existing contract is in force.
- Line 3200: eight skills owe a real review through gz-skill-review.
- Work orders keep three reviews unless their package is carried by RTS-0001; Path 3 meets this when it builds their run.
- The MX lease is expired; renewing it is the operator's decision, through gz-mx.

## Verification Checklist

- `uv run gz wp order show RO-0004` reads opened, baseline none.
- `uv run gz wp show RP-0005-work-packages` reads initiated, with 74 declared paths.
- `uv run gz validate --catalog` passes, and `data/catalog/reqs.json` holds REQ-0024 to REQ-0027 at revision 1.
- `git log -1 --format=%h -- docs/governance/ro-0004-freeze-draft-2026-12-23.md` names `7608ad224`.
- Run this session: the related acceptance, order, catalog and policy tests, the strict docs build, and `gz check`, which failed on the skill audit alone. Not run: Behave and the full unit suite.

## Evidence / Artifacts

- `docs/governance/ro-0004-freeze-draft-2026-12-23.md`
- `docs/governance/ro-0004-replacement-requirements-draft-2026-12-23.md`
- `docs/governance/harbor-contract-rewrite-draft-2026-12-23.md`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`
- `src/gzkit/mx/closing_review.py`
- `tests/commands/test_wp_closing_review.py`
- `data/catalog/reqs.json`, `data/catalog/orders.json`, `data/catalog/work_packages.json`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-23T10:41:09+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3330 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
