---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-22T08:51:33Z'
agent: claude-code
session_id: 78f6615c-940a-4d8b-800e-9c741e31ee3e
continues_from: .gzkit/handoffs/20261222T081551Z-larger-picture-booked-rp5-next.md
---

## The Picture

### Tactical

RP-14 is ruled and its stale line reworded; nothing was built. RP-5 is not started. The next move is one work order that binds and freezes one catalog REQ, then a stop. It first needs a small code change, one RP-5 ruling, and catalog records that do not exist yet.

### Operational

The order holds: RP-5, RP-12's repair path, RP-4, RP-14's routing, RP-6's charter half, RP-11's close, RP-0's exit acts, the stock-take, then the proof. 46 contract lines block and 119 are open. In the way: the catalog holds no outcome or catalog REQ, and each admission is the operator's. The MX lease lapses about 2026-12-23T01:01Z.

### Strategic

Unchanged since 20261222T081551Z-larger-picture-booked-rp5-next.md: the full replacement taxonomy in place at the exit, proven by one real piece of new work and one real repair. RP-14's ruling fixes when the old system leaves: no new OBPI work from the exit, and gz obpi removed before 1.0 closes.

## Current State Summary

Session `78f6615c-940a-4d8b-800e-9c741e31ee3e`, after `20261222T081551Z-larger-picture-booked-rp5-next.md`. No source or test changed.

Landed:
- `2b4ed6bea` the larger-picture note, gzkit's charter among its rulings, booked in the predecessor handoff, with three exit bookmarks folded in.
- `3eebd327a` RP-14 ruled in three parts in the contract (§ Rulings of 2026-12-22), and RP-14's no-pipeline line of 2026-10-31 reworded to the real gap.
- The commit carrying this handoff also carries the `mx_contract_amended` ledger row that `3eebd327a` triggered.

In flight: nothing. No package, order, dispatch or task was opened, and no agent is running.

Where RP-5 stands: NOT STARTED. `gz wp` was read as it stands, and the build order was proposed; the operator has not yet said to start.
- A work package can be created, initiated, frozen, commenced, dispatched on, blocked, proved, reviewed, accepted and closed at Gate 5, in the older shape: one outcome, the REQ baseline and Gate 5 on the package. None of the store's 16 packages is a work package.
- A repair order has the newer shape, Gate 5 at the order. Three were opened: `RO-0001` closed as terminate, `RO-0002` as redirect, `RO-0003` stands opened. None closed as proceed.
- New work lacks: work orders; a package close that is the operator's separate act; more than one outcome on a package; a task naming its order and REQ; REQ proof, `verified` and derived `validated` reaching the catalog; a footprint read from the outcomes' `modules`. Routing in `AGENTS.md` and the pipeline skill is RP-14's.

Tests run: `test_wp`, `test_wp_run`, `test_wp_acceptance` and `test_wp_order` under `tests/commands/`, 181 passing, unchanged code; `gz validate --documents` and the commit hooks. Not run: the full unit tier (last run before RP-11's repairs, so today's failure count is unknown), Behave, the docs build, `gz check`.

## Important Context

- The next move cannot run on today's code. A work order is refused at the store check (`order_breaches`, `src/gzkit/governance/trust_audits/catalog.py`), at the order's freeze, which takes only repair REQs (`_check_entry`, `src/gzkit/order_ledger.py`), and at dispatch (`_package_order`, `src/gzkit/work_package_run.py`). `gz wp order new` also expects the package to stay `initiated`. The smallest code change that admits a work order comes first, reusing the repair order's steps.
- It cannot run on today's catalog either: it holds 0 capabilities, 0 outcomes, 0 catalog REQs (11 repair REQs, which a work order may not bind) and 0 work packages. So no eligible REQ exists.
- An eligible REQ is a catalog REQ, held at its current count, a member of an outcome its package declares, not superseded, bound by no other open order, and passed by an independent nine-criteria review (requirements model § 13; W20, W21).
- RP-14: no further ruling is needed to open a work order, on this session's reading. RP-12 ruling 44 kept orders out of work packages until RP-14 moved construction onto the order; the three-part ruling and the reworded line call for exactly that.
- RP-5 has one ruling still open: which of the five states a work package keeps once its work sits on orders (requirements model § 13, States: "still RP-5's to rule"). Section 13.6 settles only that the package holds no REQ baseline and closes by the operator's separate act.
- Canon also has the order's record list the REQs it binds while opened (W21), where the `Order` model holds no such list (RP-12 ruling 46). W21 is the later ruling and is on RP-5's list.
- The Operator Addendum is the one outcome this drydock may admit (contract § Mandate item 9) and is booked as the proof's new work. Its draft specification is `docs/design/briefs/SPEC-operator-addendum.md`.
- An attempted trial of `gz task start` on the live ledger was blocked and did not run. Probe verbs that write in a scratch project, never here.
- The MX lease runs to about 2026-12-23T01:01Z; renewal is on the operator's word through gz-mx.

## Decisions Made

- [operator-ruled] RP-14 in three parts: before the proof, new work enters by work package, which has what it needs to run to completion; at the exit, new OBPI work is refused; after the exit, before the 1.0 Release Package closes, live callers are migrated and `gz obpi` is removed; exit item 12's move to civil rule stands (verbatim, in the chat session and relayed: "a").
- [operator-ruled] Four corrections to the big-picture account accepted as restated: maintenance is wider than repair; Gate 5, the package's close and release attestation are three acts; the catalog admits today and its later verbs are RP-5's; work is "built, with the tests each task wrote", and today's failure count is unknown until the full unit tier runs (relayed from the chat session).
- [operator-ruled] RP-14's no-pipeline line reworded to "New work cannot run at the order", leaving a lock out of the gap (verbatim: "yes, use that wording and commit the ruling").
- [operator-ruled] The session ends at a handoff and sync, and the next move is left for the next session (verbatim: "open one work order, bind and freeze one eligible catalog REQ, then stop. Flag any RP-14 ruling or catalog record still needed. Leave execution for the next session.").
- [agent-chose] Proposed RP-5's build order, work order first, since the task and the package close depend on it. Not yet ruled.

## Immediate Next Steps

1. The next move, on the operator's word: open one work order, bind and freeze one eligible catalog REQ, then stop. Settle steps 2 to 4 first; none is done.
2. Put RP-5's open ruling to the operator with a concrete example: which states a work package keeps once its work sits on orders. The repair package's `initiated` to `closed` is the shape already built.
3. Make the smallest code change that lets a work package hold a work order whose freeze binds catalog REQs, with its tests, as one commit.
4. Get the catalog records on the operator's word, one decision at a time: a capability (the Addendum fits family `SES`); the outcome, admitted with `gz catalog admit`; at least one REQ, passed by the nine-criteria review; the specification's approval, if the operator wants the outcome `specified` before a freeze, which canon does not state outright; then a work package declaring that outcome, initiated on the operator's words.
5. After the stop, continue RP-5: several outcomes per package, the package's separate close, the task record, proof reaching the catalog, the remaining catalog verbs, and the footprint from `modules`.

## Pending Work / Open Loops

- Whether the next move freezes a live REQ, the Addendum's being the only candidate, or stops at a tested one is the operator's to say: a live freeze needs step 4's admissions first.
- The order of the rest is unchanged: RP-12's repair path, RP-4, RP-14's routing and refusal, RP-6's charter half, RP-11's close, RP-0's exit acts, the stock-take, then the proof and the exit.
- The stock-take list and carried items stand as `20261222T074945Z-classic-adr-landed-rp5-next.md` § Pending Work gives them.
- `docs/governance/work-structure-draft.md` stays untracked, a review draft awaiting the operator.
- Where the charter's wording lives beyond the predecessor handoff and the rulings store is still the operator's to rule.

## Verification Checklist

- `git rev-list --left-right --count origin/main...HEAD` reads `0 0` after the sync.
- `uv run gz handoff resume` names this file and reports 46 blocking and 119 open contract lines.
- `uv run gz wp runs` shows what is in flight.
- `uv run gz validate --catalog` reads the stores.
- `git status --short` lists only `docs/governance/work-structure-draft.md`.

## Evidence / Artifacts

- `docs/governance/harbor-pilotage-candidate-2026-10-15.md` (§ Rulings of 2026-12-22; § List of discrepancies, RP-0005 and RP-0014)
- `docs/governance/ieee/requirements-model.md` (§ 13, States and What an order binds; § 13.6)
- `docs/design/briefs/SPEC-operator-addendum.md`
- `src/gzkit/order_ledger.py`, `src/gzkit/work_package_ledger.py`, `src/gzkit/work_package_run.py`
- `src/gzkit/governance/trust_audits/catalog.py`, `src/gzkit/models/catalog.py`
- `data/catalog/orders.json`, `data/catalog/work_packages.json`, `data/catalog/reqs.json`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-22T08:51:33+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3283 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
