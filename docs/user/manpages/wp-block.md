# gz wp block

Book a stop: a work package, or one of its orders, awaits the one who resolves it.

## Usage

```bash
gz wp block <WP-id> --trigger <trigger> [--order <order-id> | --dispatch <D-id>] --reason <text> --next-action <text> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `WP-id` | The work package's id. Required |
| `--trigger` | The stop's trigger, one of the closed list below. Required |
| `--reason` | Why the package cannot proceed. Required |
| `--next-action` | The decision the resolver owes. Required |
| `--order` | The order held alone, `RO-/WO-nnnn-<slug>`, one of the package's, opened and neither accepted nor closed. The coordinator's call names it; a performer's never does |
| `--dispatch` | The live performer stopping its own order, the dispatch this call is stamped with, `D-<16 hex>`. A performer's call names it; the coordinator's never does |
| `--json` | Output as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

A stop is the block extended (RP-12 rulings 12 and 206,
`docs/governance/harbor-ro12-contractor-kit.md`). It carries one trigger from a
closed list of nine, and the runtime writes its reach and resolver from the trigger,
never from the caller (ruling 207, after ruling 11 and the contractor-kit record's C4):

| Trigger | Holds | Resolved by | Booked by |
|---|---|---|---|
| `unclear-procedure` | the order | the coordinator | a performer or the coordinator |
| `rework` | the order | the coordinator | a performer or the coordinator |
| `out-of-specification` | the order | the operator | a performer or the coordinator |
| `destructive` (a deletion, history-rewrite or force-push) | the order | the operator | a performer or the coordinator |
| `scope-change` | the package | the operator | a performer or the coordinator |
| `operator-decision` (the fix-cycle bound escalated) | the order, or the package with no order | the operator | the coordinator |
| `tag-discrepancy` | the tag's surface | the coordinator | the tag clear that finds it out of position |
| `surveillance-hold` | the surface | the coordinator | refused until O8 builds the surveillant |
| `inspector-deficiency` | the order | the inspector | booked by the import of a refuted (I) review alone, from its bound QAI dispatch, and refused here from every caller (RP-12 ruling 252); it admits its order's rework, the performer's dispatch, its entries and the writes inside the sealed footprint |

The coordinator's unstamped call names `--order`, which every trigger but
`operator-decision` requires. A performer's call, stamped as a live `Implementer`,
`SingleDriver` or `Restoration` dispatch, names that dispatch with `--dispatch`, and
the stop lands on the dispatch's own order, read from its record (rulings 1 and 207).
A subagent's call stamped with no dispatch is refused, and so is every trigger but
`operator-decision` naming no order: a delivery package takes that trigger alone
until RP-14 moves construction onto the order (ruling 209). The event records the
trigger, the reach, the resolver, the surface a surface stop holds and the dispatch
whose stamped call found it, a performer's or the tag clear's `Restoration`
dispatch; the event refuses a reach or resolver its trigger does not route. A stop
on a performer's order counts that order's refutations. A block booked before
ruling 206 carries none of them and reads as `operator-decision`.

A stop holds what its reach names (ruling 11), and one holding read serves dispatch,
the lifecycle moves, the tag verbs, the maintenance record's entries and both arms
of the production-write fence (RP-12 O5 task 2):

- An order stop holds its order alone.
- A package stop holds the package and every order in it, since a repair package's
  run is its orders' (ruling 44): a `scope-change` booked on its order holds the
  package through its reach (ruling 209).
- A surface stop holds every live order with a tag issued on its surface, tags compared
  on the registry's name, and, on a `path:` surface, every live order whose package's
  sealed footprint covers the path; a `validator:`, `check:` or `hook:` surface
  reaches by its tags alone until RP-13's MEL maps controls to code (ruling 210). It
  holds orders, not a package's own moves. A live order is one not closed, or one
  Gate 5 paused while a tag its acceptance carried still hangs, since that order still
  clears the tag (ruling 211).

A stop still stands on one run, its order or its package, and only `gz wp unblock`
on that run answers it (ruling 59): an order a stop reaches from another run has no
block of its own to unblock, and its refusal names the unblock that answers the hold.
`gz wp unblock` takes one answer the stop's trigger allows, from the stop's resolver,
with the evidence the answer cites (RP-12 ruling 13; [`gz wp unblock`](wp-unblock.md)).
Rework and a tag discrepancy are answered twice: the resolver's `remedy-authorized`
clears nothing and admits that remedy's acts alone, then `rework-done` or
`tag-corrected` on the evidence booked since lifts the stop (rulings 215 and 218).
Every refusal a held act reads names the stop's resolver and its next answer. The text
output prints the stop's booking, the `--stop` a change order or a departure names to
answer this stop alone (RP-12 rulings 232 and 235), and `--json`'s `ts` is the same
booking, the row the ledger committed (GHI #1420, ruling 278).

The verb books one `work_package_blocked` event. The runtime writes the facts into
it from the ledger: each subject's fix cycles, the bound, the subjects newly at the
bound, the subjects a hold left open, the exits the package has used, and any baseline REQ already reopened in
any package. An escalation may carry the agent's recommendation, and these
facts sit beside it. A blocked package takes no dispatch until `gz wp unblock`
records the answer that clears its stop.
An accepted package or order takes no block (RP-12 ruling 69): its final
inspection is done, so it closes through Gate 5's own outcomes, not an exit.

With `--order` the block stands on that order (RP-12 ruling 59,
`docs/governance/harbor-ro12-contractor-kit.md`), and its reach says what else it
holds, as above. Its facts are the order's own:
the subjects of its frozen baseline, and the exits its own unblocks took. The
event's `id` is the order's, and it names the order in `order`. While the order is
blocked its dispatches and its lifecycle moves are refused, and only
`gz wp unblock --order` answers it, a rework remedy admitting the order's own
performer dispatches, entries and footprint writes (ruling 218) unless the order took
a stopping exit (ruling 219); under an order stop the package's other orders
are still dispatched and moved, and under a package or surface stop those it
reaches are held too. A repair package's run is its orders' (ruling 44), so its block names
the order, and one that does not is refused with exit 3.

While a package is blocked, the production-write fence applies across the whole tree, because a package names no paths (GHI #1206). The pre-commit guard refuses a commit that adds or changes a file under `src/`, and it is on in the hangar and in safe mode. The write hook refuses an edit tool's write there, and is advisory in those two modes. Deletions and `tests/**` stay open. A package stopped by an exit holds the same fence. A subject at the fix-cycle bound does not, because the last admitted cycle must still land, and neither does a hold, which stops only the held subjects; `gz wp dispatch` still refuses both. The state is read from the ledger, and a ledger that cannot be read fences the tree; where the row the holding read cannot parse is a tag-out log row, or the acceptance row that books an order's carried tags, the refusal carries that read's own words, naming the `gz ledger correct` void that recovers it (RP-12 ruling 212).

An order holds the same fence (ruling 58): one commenced or accepted that is
held, accepted, or stopped by an exit on it fences the whole tree, and the
refusal names the order and its recovery. Where the stop holding it stands on another
run, a surface stop on another order or a scope change on a sibling, the refusal names
that stop and the unblock on its own run, the only unblock that lifts it; an order held
by its own stop and another's is told of both. An order closed, or not yet commenced,
does not fence, even blocked. So while one order's block stands, the package's other
orders gain only their steps that write no production code.

## Examples

Observed in the unit tier's scratch projects (`tests/commands/test_wp_run.py` and
`tests/commands/test_wp_order_run.py` fixtures). `WP-0001-loop` is a delivery package
with `REQ-0007-resume@2` at the bound:

```console
$ uv run gz wp block WP-0001-loop --trigger operator-decision --reason "REQ refuted again" --next-action "rule on the exit"
Blocked WP-0001-loop on the operator: rule on the exit
  trigger: operator-decision, holding the package
  stop booked at: 2026-11-29T09:37:44.438302+00:00
  fix cycles (bound 2): REQ-0007-resume@2: 2
  refutations: REQ-0007-resume@2: 0
  at the bound: REQ-0007-resume@2
  held: none
  exits used: none
  reopened: none
```

`RP-0001-stamp` is a repair package initiated, with `RO-0001-import` commenced on
`REQ-0001-import@1`:

```console
$ uv run gz wp block RP-0001-stamp --order RO-0001-import --trigger operator-decision --reason "The review refuted REQ-1." --next-action "rule on REQ-0001-import"
Blocked order RO-0001-import of RP-0001-stamp on the operator: rule on REQ-0001-import
  trigger: operator-decision, holding the order
  stop booked at: 2026-11-29T09:37:44.438302+00:00
  fix cycles (bound 2): REQ-0001-import@1: 0
  refutations: REQ-0001-import@1: 0
  at the bound: none
  held: none
  exits used: none
  reopened: none
$ uv run gz wp dispatch RP-0001-stamp --order RO-0001-import --role Implementer --model sonnet --req REQ-0001-import
Order RO-0001-import is blocked on the operator; it takes no dispatch until `uv
run gz wp unblock RP-0001-stamp --order RO-0001-import --answer operator-ruling
--attestor g0 --operator-text <words>` records its resolution (RP-12 rulings 13
and 59).
$ uv run gz wp block RP-0001-stamp --trigger operator-decision --reason R --next-action N
RP-0001-stamp is a repair package; its run is its orders' (RP-12 ruling 44). Name
the order: `uv run gz wp block RP-0001-stamp --order <order-id> ...`.
```

A stop the coordinator resolves, and the refusals of a trigger the verb does not book:

```console
$ uv run gz wp block RP-0001-stamp --order RO-0001-import --trigger unclear-procedure --reason "Step 3 names a hook the tree no longer has." --next-action "amend the procedure"
Blocked order RO-0001-import of RP-0001-stamp on the coordinator: amend the
procedure
  trigger: unclear-procedure, holding the order
  stop booked at: 2026-11-29T09:37:44.438302+00:00
  fix cycles (bound 2): REQ-0001-import@1: 0
  refutations: REQ-0001-import@1: 0
  at the bound: none
  held: none
  exits used: none
  reopened: none
$ uv run gz wp block RP-0001-stamp --order RO-0001-import --trigger tag-discrepancy --reason R --next-action N
A tag discrepancy is booked by the tag clear that finds the tag out of position,
and the clear books no other stop (RP-12 rulings 137 and 207).
$ uv run gz wp block RP-0001-stamp --order RO-0001-import --trigger surveillance-hold --reason R --next-action N
The surveillance-hold stop is booked by a position not yet built: O8 builds the
surveillant's position (RP-12 ruling 24). Until then the coordinator books what
it found under another trigger, or reports it in the handback (RP-12 ruling
207).
$ uv run gz wp block RP-0001-stamp --trigger rework --reason R --next-action N
The rework stop holds what it arose on, so it names its order: book it again
with --order <order-id> (RP-12 rulings 11, 207 and 209).
```

A stop reaching across orders, observed in `tests/test_stop_hold.py`'s fixture:
`RO-0001-import`'s tag on `path:src/stamp.py` was found out of position, and
`RO-0003-other` belongs to `RP-0003-other`, whose sealed footprint is `src/`. Its
dispatch names the stop and the unblock on the stop's own order, its next answer:

```console
$ uv run gz wp dispatch RP-0003-other --order RO-0003-other --role Implementer --model opus --req REQ-0003-other
Order RO-0003-other is held by the tag-discrepancy stop on order RO-0001-import of
RP-0001-stamp, which holds path:src/stamp.py across every order that touches it,
and a held run's acts are held, its dispatches among them (RP-12 rulings 11 and
210). Act again once `uv run gz wp unblock RP-0001-stamp --order RO-0001-import
--answer remedy-authorized` records its resolution.
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The block was booked |
| 1 | The work package is not in the store |
| 2 | Usage error |
| 3 | The stop is refused: a subagent's call stamped with no dispatch; a trigger no position yet books, or a tag discrepancy outside the tag clear; a stop other than `operator-decision` naming no order; the coordinator's call naming `--dispatch`; a performer's call naming another dispatch or typing `--order`, its trigger not a performer's, or its dispatch not a live `Implementer`, `SingleDriver` or `Restoration` dispatch on one of the package's orders; the package or order not live or accepted (RP-12 ruling 69), already blocked, the order not one of the package's, a repair package's stop naming no order, or a field empty |

## See also

[`gz wp dispatch`](wp-dispatch.md), [`gz wp unblock`](wp-unblock.md)
