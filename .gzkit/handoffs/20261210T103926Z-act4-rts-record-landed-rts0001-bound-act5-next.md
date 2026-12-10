---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-10T10:39:26Z'
agent: claude-code
session_id: 232450af-85f1-40ea-8a33-790eed6e87e7
continues_from: .gzkit/handoffs/20261210T084628Z-act3d-minted-ten-disagreements-disposed-act4-next.md
---

## The Picture

### Tactical

Act 4 of the minting is landed: the return to service package is a record (data/catalog/return_to_service.json, RTS-nnnn-<slug>), gz mx enter requires --rts and the close names the package (#1303's fix, 9de21d364), and RTS-0001-harbor-pilotage is minted with the contract as its specification, carrying RP-0000 to RP-0015, and bound to the session open since 2026-10-20 (operator, verbatim "bind it"). Next, on the operator's go: act 5's opening, the read-only inventory table.

### Operational

Out of service since 2026-10-20 at the drydock level, 109 blocking of 115 open contract lines by gz handoff resume's count, unchanged this session: W32's line stays open only for the work packages W80 and W91 bring in, carried when act 5 mints them. The minting's acts 1 to 4 are done; act 5 (every unit minted from an inventory table) and act 6 (RP-14's baseline, RP-0002's tests) remain. #1303 has its fix commit and awaits an independent reviewer before it closes.

### Strategic

The aim did not move: 1.0 is gzkit governing agent work through ruled records rather than prose, as 20261207T230853Z-rp0002-opened-identifier-module-landed-task2-next.md states. This session added one such record: why the vessel is out of service, and what returns it, is now RTS-0001 on the catalog and ledger rather than prose in --reason, and the banner names it every turn.

## Current State Summary

Resumed 20261210T084628Z on the operator's proceed (booked with gz handoff decide) and renewed the MX lease. Act 4's design was put in five decisions, each answered A, recorded in the contract's § Rulings of 2026-12-10 (2712eb2a2); a sixth (the level and the package's specification) was put while landing task 4 and answered A. Landed under RP-0, one commit per task: task 1, the RTS record, model, schema, seed and gz validate --catalog checks (b336dd032); task 2, the rts fields on mx_session_opened and mx_session_closed, mx_session_bound, and the gzkit.mx.rts reader (0a1502e34, 487d99fd5); task 3, gz mx rts new, carry and bind with the seven CLI obligations, the gz-mx skill, a behave feature and the producer probe (d4f007af5, 8d87131f1); task 4, gz mx enter --rts, the marker's rts, both banners naming it, the close naming it, every caller and fixture, docs, rule mx-mode 1.19.0 and scorecard row 62m (9de21d364, 25016efdc); task 5, RTS-0001-harbor-pilotage minted and bound (9083a2cc4). gz arb red --commit ran per code commit; each survivor was driven by a follow-up test or named as prose, an equivalent mutant, or a test module outside the commit. The operator course-corrected the agent for running the full unit tier per task; recorded as an improvement insight.

## Important Context

- Every gz mx enter now needs --rts naming a store record; the drydock reads its contract from an incident's package and the hangar needs a check level's (ruling 6). Tests enter through tests/mx/held.py enter_with_rts, which seats a matching package.
- gz mx rts bind is the operator's act and carries --operator-text as well as --attestor (RP-12 rulings 32 and 225); decision 4 had named the attestor alone, and the contract records the addition.
- In the drydock a task verifies with gz check, its touched tests and its red witness only; the full unit tier, behave and the canaries belong to the exit's full-strength re-run (operator course-correction, 2026-12-10).
- Four unit tests fail on the tree before act 4 too: test_check_scope_parity's counts (120 against 121), test_help_text_completeness on --one-home-terms over 80 characters, test_hooks_guards' clean-cwd case, and the five stale guard canaries the predecessor already carried. The first three are untracked.
- gz arb red --commit misgrades a line with no bytecode (a name inside a multi-line import), filed as #1440; a hunk driven only by a test module outside the commit reads survived by design.

## Decisions Made

- [operator-ruled] Resume of 20261210T084628Z (verbatim: "proceed").
- [operator-ruled] Act 4 decision 1: the RTS record lives in its own catalog file, data/catalog/return_to_service.json (verbatim: "A").
- [operator-ruled] Act 4 decision 2: four fields, id, why, a contract or check C/D specification, and the carried packages (verbatim: "A").
- [operator-ruled] Act 4 decision 3: gz mx rts new and gz mx rts carry under the mx group (verbatim: "A").
- [operator-ruled] Act 4 decision 4: gz mx enter requires --rts, and the open session is bound once by gz mx rts bind and mx_session_bound (verbatim: "A").
- [operator-ruled] Act 4 decision 5: mx_session_closed carries rts and is the RTS's closing event until W48 (verbatim: "A").
- [operator-ruled] Land act 4 on the five-task plan (verbatim: "proceed").
- [operator-ruled] Act 4 ruling 6: --level kept and the package must agree, the drydock under an incident's contract package, the hangar under a check level's (verbatim: "A").
- [operator-ruled] Mint RTS-0001 and bind it on the operator's words (verbatim: "mint it; bind words: \"bind it\"").
- [operator-ruled] Write a handoff and git-sync (verbatim: "handoff + git sync").
- [agent-chose] Swapped tasks 2 and 3 so the ledger fields and the bound event landed before the verbs that read them; typed events forbid unknown fields.
- [agent-chose] Moved the binding into gzkit.mx.rts.record_binding so the producer probe could verify it in a disposable project, and removed the never-fired disclosure for mx_session_bound.
- [agent-chose] Left W32's contract line open: its clearing condition includes the work packages W80 and W91 bring in, which act 5 mints.

## Immediate Next Steps

1. Present this handoff and book the operator's ruling with gz handoff decide.
2. Run an independent reviewer on #1303's fix (9de21d364, 25016efdc) and close it through ghi-close only on its confirmation.
3. Act 5's opening: a read-only inventory table of every package's tranches and O-numbers, with ruling 267's dock-trial package, ruling 301's order, each past close without a ledger Gate 5 (RP-2, RP-3, RP-12 O1 to O7) and RP-14's tranche 1 owing its first.
4. When act 5 mints the work packages W80 and W91 bring in, carry them into RTS-0001 with gz mx rts carry and clear W32's line.
5. Put to the operator whether to file the three untracked pre-existing test failures as GHIs.

## Pending Work / Open Loops

- #1303 is resolved by 9de21d364 and awaits an independent review on the issue before it closes.
- #1440, the red witness grading a no-bytecode line only by its readers, is filed and unselected.
- Untracked: test_check_scope_parity's registry_scopes count, the --one-home-terms help line over 80 characters, test_hooks_guards' clean-cwd case.
- RP-0002's and RP-0008's records still owe their witness amendment as the first change order at initiation.
- #1304 retires --level; ruling 6 keeps it until then.
- Carried: two stale entries in data/hexagon_test_baseline.json; the one-home-terms, identifier-kinds and requirements-catalog-orders canaries await gz canary review; GHI #1437; RP-12's glossary line.

## Verification Checklist

- uv run gz handoff resume (position: 109 blocking, 115 open contract lines)
- uv run gz validate --catalog (the store holds RTS-0001-harbor-pilotage)
- python3 -c "import json;print(json.load(open('.gzkit/mx.json'))['rts'])" (RTS-0001-harbor-pilotage)
- uv run -m unittest tests.commands.test_mx_rts tests.commands.test_mx_enter tests.mx.test_rts_ledger
- git rev-list --left-right --count origin/main...HEAD (0 0 after the sync)

## Evidence / Artifacts

- `data/catalog/return_to_service.json`
- `src/gzkit/mx/rts.py`
- `src/gzkit/mx/rts_store.py`
- `src/gzkit/commands/mx_rts.py`
- `src/gzkit/commands/mx_cmd.py`
- `tests/commands/test_mx_rts.py`
- `tests/mx/test_rts_ledger.py`
- `tests/governance/test_catalog_return_to_service.py`
- `docs/user/manpages/mx-rts-new.md`
- `docs/user/manpages/mx-rts-bind.md`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-10T10:39:26+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3073 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
