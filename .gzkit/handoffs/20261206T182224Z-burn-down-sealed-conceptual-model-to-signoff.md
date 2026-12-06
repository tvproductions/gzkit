---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-06T18:22:24Z'
agent: claude-code
session_id: 258a6f40-325f-410c-ac66-72d143ebfc47
continues_from: .gzkit/handoffs/20261206T120726Z-techniques-run-funded-o8-next.md
---

## The Picture

### Tactical

We are at the conceptual-model R&D run's sign-off. The run is closed mechanically and its review account is written; the operator has not yet said they have read it. After sign-off, the taxonomy walk resumes at T31.

### Operational

Finding 5 governs the order: the conceptual-model run's sign-off, then the walk's T31 to T36 and T39, then W35's amendment, then the identifier kinds, then minting every unit, then RP-14's baseline. 73 of 79 contract lines block return to service. No repair work runs before the minting, per W31. The scope is sealed by the contract's test of 2026-12-06.

### Strategic

The road to 1.0 still waits behind the drydock (campaign at 7 of 30 items). What changed: the drydock now has a fixed, countable exit and a seal against new scope, and decisions are to become ledger events, Movement D's box, which ends the stopgap stores that let work drift.

## Current State Summary

This session turned the drydock from open-ended to a sealed burn-down, then resumed and closed the conceptual-model R&D run up to its sign-off.

- Burn-down: five read-only inspections measured RP-0 to RP-15 against the contract's § Exit. Only RP-9 is closed through Gate 5 on the ledger; RP-4, RP-6, RP-11 and RP-13 have landed nothing; RP-7 has landed none of its seven stages. The full-strength-report job reads 578 errors (576 hexagon-test findings, 503 of them in RP-12's own tests).
- Contract amended (§ Repair orders): a finding blocks return to service only if it makes an exit condition, or a planned order's own witness, read false; no R&D run, change order or widening ruling until exit except to repair a blocking finding. The exit stands in full, items 1 to 13.
- Eight untracked findings were graded blocking and written as lines. The 53 non-blocking lines were regraded: 47 to blocking, 6 transfer at the handback. The position reads 73 blocking of 79 open.
- The six never-placed R&D rows were filed as GHIs #1429 to #1434.
- The MX lease was renewed. The dependency-currency breach was fixed: gz-mutation-witness moved to 0.6.0 (af890e9e2).
- Finding 5's order of work was ruled: conceptual-model R&D, then the taxonomy walk, then W35's amendment, then the identifier kinds, then minting.
- The conceptual-model R&D resumed and reached its close: frontier empty, challenge restated, all seven disposition rows decided, review written at docs/rnd/conceptual-model/review.md. Sign-off (kill or fund) is not yet put.

## Important Context

- The drydock contract is docs/governance/harbor-pilotage-candidate-2026-10-15.md. § Rulings of 2026-12-06 holds every ruling of this session. § Repair orders now carries the test of what blocks and the seal.
- Finding 5 (no repair unit is a record; W31 and W35 unexecuted) is worked first. It cannot start with minting: the minting verbs write WP-<NN> and ORD-<NN> (models/catalog.py:46, 49), the grammars W29 and W30 reversed, and no RTS- record exists (#1303).
- W35's amendment follows the taxonomy walk, which paused at W51 (2026-11-24) for the conceptual-model run. T31 to T36 and T39 remain unruled in docs/governance/drydock-taxonomy.md § 8.
- Contradictions between texts are put to the operator at each owning order's opening, not in bulk.
- Under the conceptual-model run, every decision is to become a typed ledger event (Movement D's box, campaign line 381, unbuilt). Until it lands, decisions keep going to the existing stores.
- The deps commit af890e9e2 says gz check --full passed. It did, but with one guard, Validate default scopes, demoted by the open hangar; that guard carries the 578 full-strength errors.
- Ask the operator one question at a time, and put the operator's own model before options (conceptual-model run decision; user CLAUDE.md).

## Decisions Made

- [operator-ruled] Freeze the drydock's scope and burn it down (verbatim: "A").
- [operator-ruled] Keep the whole exit; no floor exit (verbatim: "no, do the dry dock thoroughly, don't skimp"; then "we will review everything and finish everything planned for the drydock, no shortcuts").
- [operator-ruled] Only what was planned for the drydock stays in it; a line transfers only when its event falls after the drydock (verbatim: "OK, just what was planned for drydock - the issue is that if new things are found, what do we do? just go right back into drydock?").
- [operator-ruled] Write the blocking test and the seal into the contract (verbatim: "yes, write it into the contract").
- [operator-ruled] Grade findings 1 to 8 blocking, one at a time (verbatim, in order: "yes"; "yes, blocks"; "yes, blocks — full strength only"; "agree"; "yes, blocks — mint first"; "yes, blocks — seed it now"; "agree"; "yes, blocks").
- [operator-ruled] Additions after the freeze count as planned only where their ruling placed them in a drydock order; the rest become GHIs (verbatim: "C").
- [operator-ruled] Rule each contradiction between texts at its owning order's opening (verbatim: "B").
- [operator-ruled] Apply the regrade of the open lines as one set (verbatim: "yes").
- [operator-ruled] Renew the MX lease (verbatim: "renew mx lease").
- [operator-ruled] Work finding 5 in canon's order, the conceptual-model R&D first (verbatim: "a").
- [operator-ruled] Carry the drydock's construction in work packages; the return to service package carries both kinds (verbatim: "A").
- [operator-ruled] Decisions are recorded to track work (verbatim: "okay, it clear that recording the decisions helps track work.").
- [operator-ruled] Decisions come in two kinds (verbatim: "but they are different kinds: design and work selection/priority. i suppose rnd has this too?").
- [operator-ruled] Every decision is a typed ledger event (verbatim: "yes, these should have been going to the ledger").
- [operator-ruled] Carry every decision already recorded onto the ledger (verbatim: "b seems most prudent if the ledger is a source of truth. this is so in the spirit of event sourcing.").
- [operator-ruled] Later work cites the record, which points at its decision (verbatim: "A").
- [operator-ruled] The persona-to-position binding gets its own positions record, apart from the glossary (verbatim: "A").
- [operator-ruled] Write a fresh handoff and git sync (verbatim: "create fresh handoff and git sync").
- [agent-chose] Filed the six never-placed R&D rows as #1429 to #1434 through ghi-author, and cross-linked #1426.
- [agent-chose] Recorded T30's sub-ids, T37, W44, W46 to W50 and a FIX's source as settled or standing by composition of existing rulings; the one contradiction (W45 against ruling 301) was put to the operator.

## Immediate Next Steps

1. Present this handoff and book the operator's ruling with gz handoff decide.
2. Ask the operator whether they have read docs/rnd/conceptual-model/review.md. Once they say they have, put the run's sign-off: kill or fund.
3. On fund, resume the taxonomy walk at T31, one question at a time, through T36 and T39, recording each in docs/governance/drydock-taxonomy.md § 9.
4. Draft W35's contract amendment from the finished walk for the operator to ratify, with a revision on each owning package.
5. Then the identifier kinds (W34 under RP-2, #1302, #1303), minting every unit (finding 5), and RP-14's baseline seeded (finding 6).

## Pending Work / Open Loops

- 73 lines block return to service (gz handoff resume); 6 transfer at the handback.
- The conceptual-model run's rows 1, 4 and 5 each need the operator's go after sign-off.
- Row 7: whether W15's documentation R&D opens before exit is the operator's call, under the seal and ruling C.
- The decision event's name is unruled: Movement D says ruling_issued; the run says decision event.
- The MX lease was renewed 2026-12-06 for 24 hours; renew it again through gz-mx if work resumes after it lapses.
- RP-10 is parked while § Exit requires every order closed; that contradiction is put at RP-10's opening.
- The full-strength-report job reads 578 errors; they clear only through the owning orders' work.

## Verification Checklist

- uv run gz handoff resume: the position reads 73 blocking, 79 open.
- gh run list --limit 3: CI is success on the pushed head.
- uv run gz validate --documents: passes.
- git status --short: clean after the sync.
- Read docs/rnd/conceptual-model.md § Disposition map and § Close: seven rows decided and sign-off blank.

## Evidence / Artifacts

- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`
- `docs/rnd/conceptual-model.md`
- `docs/rnd/conceptual-model/review.md`
- `docs/governance/drydock-taxonomy.md`
- `pyproject.toml`
- `uv.lock`
- `artifacts/receipts/arb-step-unittest-0a635cfb3b0749e6a0c4bd5d6704e307.json`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-06T18:22:24+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

2949 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
