---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-22T09:32:14Z'
agent: claude-code
session_id: 4266e91d-e9a7-4545-a802-706a9056b7b7
continues_from: .gzkit/handoffs/20261222T085133Z-rp14-ruled-rp5-first-work-order-next.md
---

## The Picture

### Tactical

A work package can now hold a work order, and the order's freeze binds catalog REQs at their current edit count. Proven in scratch and committed as 049192bea. Nothing was admitted, opened or frozen in this repository. Next is the operator's call: the live catalog admissions, or more of RP-5 first.

### Operational

RP-5 has started; its first piece is in. The order holds: RP-5, RP-12's repair path, RP-4, RP-14's routing, RP-6's charter half, RP-11's close, RP-0's exit acts, the stock-take, then the proof. 46 contract lines block and 119 are open, none cleared today by this work. At risk: a live freeze fences its outcome's paths before a work order can be dispatched on. The MX lease lapses about 2026-12-23T01:01Z.

### Strategic

Unchanged since 20261222T081551Z-larger-picture-booked-rp5-next.md: the full replacement taxonomy in place at the exit, proven by one real piece of new work and one real repair. The work package's two states are now ruled, which settles how the package and the order divide the work.

## Current State Summary

Session `4266e91d-e9a7-4545-a802-706a9056b7b7`, after `20261222T085133Z-rp14-ruled-rp5-first-work-order-next.md`.

Landed, `049192bea` (RP-5):
- `gz wp order new` opens a `WO-` order in an initiated work package. The store check holds each order prefix to its package kind.
- `gz wp order freeze` on it binds catalog REQs of the one outcome the package declares, each at the catalog count (the field is still named `revision`; W28 calls it `edits`), and in one open order at a time across packages.
- The freeze seals the outcome `modules`. Without that, the freeze would have fenced every write in the tree (RP-12 ruling 147).
- A package holding an order refuses its own `gz wp freeze`.
- A work order dispatch, block and unblock are still refused, with a refusal that says they are not built.
- Manpages, runbook, the gz-wp skill and its mirrors, and requirements model § 13.4 agree with it.

Verified: tests written first and seen failing (15 failures, on the old refusal); 1010 focused tests passing across the `wp`, order, catalog, fence and import-boundary modules; lint, types, format, strict docs build, module size, CLI audit and nine validator scopes passing. The scratch run used the real verbs from `gz init` through admission to the freeze. Not run: the full unit tier, Behave, `gz check`. No independent review was run.

In flight: nothing live. No capability, outcome, REQ, package or order was written to this repository catalog.

## Important Context

- `gz wp order commence` already works on a frozen work order: a scratch probe moved it to `commenced`. It is the generic order code, with no test of its own for a work order. Dispatch then refuses, so do not commence a live one until dispatch is built.
- A live freeze has a cost now: it fences the outcome paths against writes until the order commences, and the run that would do the work is not built. Admitting records has no such cost.
- The five-state form of a work package still runs on a package that holds no order. Ruling A retires it; removing it is left in RP-5.
- A work package still names one `outcome`, not a list (W20), and the `Order` record still holds no REQ list while opened (W21).
- The freeze does not check that the outcome `modules` exist on disk; admission does the catalog check of them.
- In a fresh store the first new package is numbered `0002`, since `WP-01` is a held legacy number.
- The ruling is recorded in this handoff, the ledger and requirements model § 13.4. The contract § Rulings of 2026-12-22 does not carry it, and no contract line was touched.

## Decisions Made

- [operator-ruled] RP-5, the states a work package keeps (verbatim: "A. The work package has two states, `initiated` and `closed`. It stays `initiated` while its orders progress. Freeze and Gate 5 happen at the order. Package close is my separate act.").
- [operator-ruled] The scope of this turn (verbatim: "Leave live admission, package close, dispatch, and task execution for later.").
- [agent-chose] The work order freeze seals the outcome `modules`, because an empty seal fences the whole tree.
- [agent-chose] A package holding an order refuses its own freeze, to hold ruling A without removing the older form today.
- [agent-chose] The docs, skill and requirements model lines the change made false went in the same commit.

## Immediate Next Steps

1. Ask the operator which comes first: the live catalog admissions, or the work order run (dispatch, block, unblock, acceptance, Gate 5). Recommended: the admissions, stopping before a live freeze until the run is built.
2. If admissions: put the capability first (the Addendum fits family `SES`), then the outcome, then its REQs, each one decision on the operator word, with the nine-criteria review before any freeze.
3. If the run: extend `gz wp dispatch`, `block` and `unblock` to a work order in `src/gzkit/work_package_run.py`, tests first, and give commencement its own work-order test.
4. After either, continue RP-5: remove the five-state form, several outcomes per package, the REQ list on an opened order, the package close as the operator separate act, the task record, proof reaching the catalog, and the remaining catalog verbs.

## Pending Work / Open Loops

- Commits are local; nothing was pushed this session.
- Whether ruling A also goes into the contract § Rulings of 2026-12-22 is the operator call.
- The MX lease renewal is on the operator word through gz-mx.
- The order of the rest, the stock-take list and carried items stand as the predecessor gives them.
- `docs/governance/work-structure-draft.md` stays untracked, awaiting the operator; its line 148 names a verb that does not exist yet, which `gz validate --cli-alignment` reports as an advisory.
- The type checker editor feed reports unreachable code in `_check_answer`, `src/gzkit/work_package_run.py`, near line 1550. It predates this work and the project type check passes; not changed.

## Verification Checklist

- `git log --oneline -3` shows `049192bea` and the commit carrying this handoff.
- `uv run -m unittest tests.commands.test_wp_order tests.governance.test_catalog_orders tests.test_order_run` passes.
- `uv run gz validate --catalog` passes, with the store still holding no outcome.
- `uv run gz wp runs` reports nothing in flight.
- `git status --short` lists only `docs/governance/work-structure-draft.md`.

## Evidence / Artifacts

- `src/gzkit/order_ledger.py`, `src/gzkit/work_package_ledger.py`, `src/gzkit/work_package_run.py`
- `src/gzkit/governance/trust_audits/catalog.py`, `src/gzkit/commands/wp_order.py`
- `tests/commands/test_wp_order.py`, `tests/governance/test_catalog_orders.py`, `tests/test_order_run.py`
- `docs/governance/ieee/requirements-model.md`, `docs/user/manpages/wp-order-freeze.md`, `docs/user/manpages/wp-order-new.md`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-22T09:32:14+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3285 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
