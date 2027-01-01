---
mode: CREATE
adr_id: null
branch: main
timestamp: '2027-01-01T12:52:15Z'
agent: claude-code
continues_from: .gzkit/handoffs/20261230T073140Z-ro0007-round-two-repaired-last-review-next.md
---

## The Picture

### Tactical

We are specifying every record in the taxonomy, aligned to the standards. The draft exists and is uncommitted. RO-0008 waits on one answer: whether the operator sends it back to work for three Git faults. Two new steps, sending an order back and choosing a repair's fix first, are built and wait on the same answer to be committed.

### Operational

Eight steps, then exit work, the sea trial and the handback. 42 contract lines and 4 ledger lines block. Step 2 is done; step 2b is RO-0008. Steps 4 to 7 now have specifications to build from. The risk is a large uncommitted tree, held by RO-0008's state, and orders that stall because nothing said what done meant; the new rulings answer the second.

### Strategic

gzkit replaces the ADR and OBPI process with requirements, packages and orders that an operator can read and decide on. The operator found that much of what they ruled was never built and that records were named but not specified. The specifications are the answer: say what each record holds, mark what is ruled, built or only proposed, and count a ruling done only when it works.

## Current State Summary

The operator asked for specifications of the entire taxonomy, aligned to the standards. They are drafted in docs/governance/specifications (33 records, 293 fields, a page of moves and roles, and a JSON schema) and are uncommitted, as is docs/governance/record-contents.md, the comparison they came from. Nothing in them is approved.

All 28 standards texts and gzkit's own taxonomy pages were read line by line by 20 readers; a script confirmed every line was opened.

RO-0008 is accepted, inspected and not closed. After its acceptance three faults were found in its code: tracing breaks on Git 2.44, rebases fail on Git 2.28, and some older Git versions download. The fixes are written and uncommitted.

Two missing steps were built on the operator's direction and are uncommitted: Gate 5's fifth choice, continue, which sends an accepted order back to work; and a repair order that will not freeze until the operator has chosen its fix. 2,449 related tests pass on this Mac, with lint, types and the complexity ceiling clean. Neither has run on Windows or Linux, nor been reviewed.

Committed and pushed this session: the repair order specification draft, through 8932da391. Everything else named here is in the working tree only.

## Important Context

- The fence refuses any commit of production code while RO-0008 is accepted. In drydock it lets code be written. Only the operator's own words close RO-0008 or send it back.
- The uncommitted tree mixes three pieces of work that commit separately: RO-0008's Git fixes (trust_audits/catalog.py, hooks/commit_ledger.py, init.md, CHORE.md, test_catalog_fingerprint.py); the two new steps (order_ledger.py, events.py, ledger.json, wp_order.py, parser_wp_order.py, inspection_points.py, ledger_producer_probe.py, their tests, manpages, runbook and the gz-wp skill with its mirrors); and the specifications.
- The repository is public. IEEE 730-2026 and 1012-2024 carry a notice barring use of IEEE standards material for artificial intelligence systems without consent. Neither is used in the drafts. The operator was asked whether to keep them out and has not answered, so the specifications and the comparison table were held back from commit. Older committed pages already cite both.
- The October 2026 job order ruling was for what is now the repair package, not the order. The operator was told the opposite first and then corrected.
- A proof goes stale when the requirement changes, not when the code does.
- The specifications are generated from one source, artifacts/taxonomy-2027-01-01/generator, so edit that and regenerate; moves-and-roles.md is written by hand there too.
- An independent checker of the specifications against the rulings and the code was still running when this was written. If artifacts/taxonomy-2027-01-01/checker-report.md is absent, run that check again.
- Explain to the operator in plain words, one question at a time. They have called out vibe coding repeatedly this session: check before claiming, and never propose a new order because one stalled.

## Decisions Made

- [operator-ruled] Every Repair Order states its goal, scope, trials and stops before it is frozen, and the trials name the systems and versions the repair must work on (verbatim: "yes, require all four parts before the freeze").
- [operator-ruled] No order is accepted until its trials pass on its final code, on every system and version they name (verbatim: "yes, refuse acceptance until trials pass on the final code").
- [operator-ruled] The ruled and unbuilt records, and the two missing steps, are to be built: the operator chooses a repair's fix before work starts, and can send an order back (verbatim: "attend to these deficiencies now").
- [operator-ruled] The whole taxonomy gets specifications, aligned to the standards (verbatim: "i want specifications for the entire taxinomy and i want them standards aligned").
- [operator-ruled] Drydock does not stop the work (verbatim: "we are in dry dock - nothing blocks shit. get the work done").
- [operator-ruled] A stalled order is revised, not replaced (verbatim: "I do not want to open a new RO because the prior stalled out.").
- [operator-ruled] RO-0007 is closed and replaced by RO-0008 (verbatim: "yes, close ro-0007 to be replaced by ro-0008").
- [agent-chose] Sending an order back moves accepted to commenced, and leaves the final inspection after acceptance as the operator chose on 2026-12-01; the first proposal would have reversed that.
- [agent-chose] After a return, every requirement is proved again, one review is booked and a new final inspection is owed.
- [agent-chose] Nothing was written to the real ledger for RO-0008; sending it back was tried in a throwaway copy only.

## Immediate Next Steps

1. Ask the operator for the one decision everything waits on: send RO-0008 back to work as not done, for the three Git faults. Record it with gz wp order close, decision continue, in their own words. Never write those words.
2. Once it is back at work, commit the Git fixes under RP-0005 and the two new steps under RP-0012, as separate commits, and push.
3. Read the checker's report on the specifications, correct them, and put them to the operator with the licensing question, which decides whether they go into the public repository.
4. Take RO-0008 to its end: proofs on the final code, runs on Mac, Windows and Linux, one review of the fixes only, acceptance, a new final inspection, then the plain page and Gate 5.
5. Build the rest in the contract's order: the FIX record (step 4), the order's list with its four parts and trials (step 5), the work package's outcomes (step 6), the release records (step 7).

## Pending Work / Open Loops

- Licensing: may IEEE 730 and 1012 be used, and may the specifications be published. Unanswered.
- Rulings the specifications ask for: 94 proposed fields, who freezes an order, one home for trials, a trial that cannot be run, renaming the state accepted, a retention rule, and whether the review limits carry into normal service.
- Files committed under RP-0005's trailer outside its footprint will hold RO-0008's acceptance: docs/governance/repair-order-specification.md is one. The operator adds them.
- Landed closes in gz need Git 2.31 or newer. Not yet on the list of discrepancies.
- The two new steps are on no blocking line of the contract. Adding lines takes the operator's word.
- Still open from before: the old labels (line 3025), step 3's four commands, and contract decisions 4 to 8.

## Verification Checklist

- uv run gz wp order show RO-0008-fingerprints-nothing-lost reads accepted.
- git status shows the uncommitted tree; artifacts/taxonomy-2027-01-01/backup holds the same as a patch and a tar.
- uv run -m unittest tests.commands.test_wp_order_continue tests.test_order_approved_fix passes, 15 tests.
- artifacts/taxonomy-2027-01-01/scripts/runmods.sh runs the related modules in parallel in under a minute; its paths point at the old scratch folder and need changing.
- uv run gz validate --one-home-terms lists headings in the specifications that need a link to the requirements model section 13.

## Evidence / Artifacts

- docs/governance/specifications/README.md (in the working tree, not yet committed)
- docs/governance/specifications/records.schema.json (in the working tree, not yet committed)
- docs/governance/record-contents.md (in the working tree, not yet committed)
- `docs/governance/repair-order-specification.md`
- `src/gzkit/order_ledger.py`
- tests/commands/test_wp_order_continue.py (in the working tree, not yet committed)
- tests/test_order_approved_fix.py (in the working tree, not yet committed)
- `artifacts/taxonomy-2027-01-01/reading-notes/A.md`
- `artifacts/taxonomy-2027-01-01/backup/all-uncommitted.patch`

## Shift Turnover

Composed from the ledger as it stood at 2027-01-01T12:52:15+00:00 ; an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0008-fingerprints-nothing-lost` (RP-0005-work-packages) accepted

## Settled Rulings

3383 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
