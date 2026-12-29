---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-29T23:01:58Z'
agent: claude-code
continues_from: .gzkit/handoffs/20261229T095026Z-testing-table-locked-ro0004-awaits-gate5.md
---

## The Picture

### Tactical

Step 2 of eight is built, reviewed and inspected. Gate 5 is the next act, then the fingerprint order.

### Operational

Eight steps, then exit work, the sea trial, acceptance preparation, the operator's approval and the exit. 43 contract lines and 4 ledger lines block. The operator wants to be out within a week of 2026-12-29.

### Strategic

gzkit moves from preventing agent mistakes to correcting them afterwards with deterministic tools: a catalog of what must be true, work that only references it, and chores that find and repair drift. The operator calls the clean record structure the most satisfying outcome of the drydock.

## Current State Summary

RO-0004 closed at Gate 5. The short contract replaced the long one. The old labels left the code, tests, help pages and skills. RO-0005-save-finish (step 2) is built, reviewed in three rounds, accepted and inspected, and waits for the operator's Gate 5. The full suite was not run, by the testing table; the touched tests, lint, types and document checks pass.

## Important Context

The drydock page AGENTS.override.md governs; the contract in force is short and lists every blocking line by step. The maintenance lease runs a week, to 2027-01-05. Old names in records are read in docs/governance/old-names.md. Codex runs the independent reviews through gz arb step, on an archive copy of the source. A commit names the package its work belongs to: drydock pages and rules are RP-0000.

## Decisions Made

- [operator-ruled] The short contract is in force and the long one is history (verbatim: "Switch to the short.").
- [operator-ruled] The drydock stays open until the operator approves the handback, and the full set of checks runs at the end (verbatim: "The dry dock stays open until I approve the handback. Full stop.").
- [operator-ruled] Fixing what turning the lights on reveals is a condition of the exit (verbatim: "We might even just say fixing all kinds of crap as a condition of turning the lights back on.").
- [operator-ruled] The maintenance lease is a week (verbatim: "change the maintenance lease for like a week").
- [operator-ruled] Records of events never change and working artifacts do (verbatim: "Logged receipts and things of that nature we don't change.").
- [operator-ruled] One decoder explains old names (verbatim: "just one little decoder message available for an agent is probably more than sufficient").
- [operator-ruled] Each of the four records has its own command (verbatim: "The 4 command table is exactly correct.").
- [operator-ruled] Saves record when they finish (verbatim: "I don't see why we wouldn't record when a save finishes.").
- [operator-ruled] Catalog files are fingerprinted, a change outside gz is traced to its maker and handed back for repair (verbatim: "Fingerprinting plus blame is the name of the game.").
- [operator-ruled] Correct afterwards and never stop the work midway (verbatim: "We state what we want, we let you play the song, then we correct the shit later on. We'll fix it in the mix.").
- [operator-ruled] Three review rounds, then a fresh agent, then the operator (verbatim: "I love the 3 and then bring in an agent and then bring in me.").
- [agent-chose] Acceptance preparation sits before the operator's approval of the handback, so the consequences are seen first; the operator was told and has not objected.

## Immediate Next Steps

1. Put the plain page for RO-0005 to the operator and ask for Gate 5 in their own words. Never write them.
2. On Gate 5, close RO-0005 as proceed, clear contract line 3059, and settle DSC-0017 and DSC-0020, which it answers.
3. Open step 2b, fingerprint and blame, as a small order in RP-0005: requirements, one nine-criteria review, then build.
4. Finish line 3025: old labels in the package pages, leaving dated entries and quoted words. The catalog's work items change only through gz.
5. Then step 3, the four commands.

## Pending Work / Open Loops

Seven decisions stay open in the contract, less the two ruled: 4 to 8, each with a recommended answer, asked one at a time. Lines 3077 and 3079 need a ruling. To review with the operator, in plain words: the audit of the operator's xplane-fdau project against the catalog and why they value it; capabilities and the id codes; each new structured record; the PRD's needs, 35 of 36 with no requirement; whether behavior no user sees also needs behave tests; a manifest per package, set aside.

## Verification Checklist

Run gz wp order show RO-0005-save-finish (accepted), gz wp acceptance RO-0005-save-finish status (ready), gz handoff resume for the position, and gz validate --catalog.

## Evidence / Artifacts

- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`
- `docs/governance/harbor-pilotage-history-2026-12-29.md`
- `docs/governance/old-names.md`
- `AGENTS.override.md`
- `src/gzkit/catalog_ledger.py`
- `tests/commands/test_catalog_finish.py`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-29T23:01:58+00:00 ; an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- `RO-0005-save-finish` (RP-0005-work-packages) accepted

## Settled Rulings

3370 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
