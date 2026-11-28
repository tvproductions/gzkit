# gz wp unblock

Record the operator's ruling on a blocked work package, or a blocked order, and
clear the block.

## Usage

```bash
gz wp unblock <WP-id> [--order <ORD-id>] --ruling <text> --operator <who> [--exit <exit>] [--req <REQ>] [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `WP-id` | The work package's id. Required |
| `--ruling` | The operator's decision, verbatim. Required |
| `--operator` | Who ruled, never defaulted. Required |
| `--exit` | `reopen`, `departure`, `hold` or `terminate`. Required at the bound |
| `--req` | The REQ a `reopen` or `departure` names, from the frozen baseline |
| `--order` | The blocked order, `ORD-<NN>-<slug>`, one of the package's; its block alone is lifted |
| `--json` | Output as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

The verb books one `work_package_unblocked` event. A block with no subject newly at
the bound clears on the ruling alone, and an exit there is refused unless a held
subject is open to one. A block with
one names one exit, and no exit opens a further repair cycle:

| Exit | Meaning |
|------|---------|
| `reopen` | The REQ at the bound changes through a reopening, which takes a new package. Usable once per requirement, across packages. The package takes no further repair. The exit names the reopening and performs none: no verb raises a REQ's revision, so the new work is a REQ that supersedes it (RP-12 rulings 83 and 89) |
| `departure` | A bounded claim on the REQ at the bound, a waiver recorded through `gz wp change --rung departure` since the block. The package carries on; the REQ takes no further repair |
| `hold` | The block clears; the subjects at the bound take no further repair, other subjects continue, and a held subject stays open to a later exit |
| `terminate` | The package takes no further repair and closes through Gate 5: a delivery package by `gz wp close --decision terminate`; with `--order`, the order stops and closes by `gz wp order close --decision terminate`, its repair package closing with no decision of its own once its orders have (RP-12 ruling 76) |

With `--order` the ruling lifts that order's block alone (RP-12 ruling 59), read
against the order's last block, and an exit there settles the order's subjects: a
`reopen` or `terminate` stops the order, not its package, whose other orders carry
on. A repair package's run is its orders' (ruling 44), so its unblock names the
order, and one that does not is refused with exit 3. `--json` reports `blocked`
for the run unblocked: true while another stop still holds it, one standing on
another order whose reach covers it (RP-12 ruling 210).

An order Gate 5 paused with a carried tag still hung takes one block, the one an
out-of-position find books on its clear (RP-12 ruling 188). That block lifts with
no exit, and any exit is refused with exit 3: a stop on a closed order stops
nothing (ruling 199). The lift lets a `Restoration` dispatch clear the tag in
position.

The exit names the act and does not perform it. A requirement that reaches the
bound again after a reopening has only `departure`, `hold` and `terminate`.

## Examples

Observed in a scratch project at `/private/tmp/gz-act5` holding `WP-02-loop`, a
delivery package, blocked with `REQ-7@1` at the bound:

```console
$ uv run gz wp unblock WP-02-loop --ruling "again" --operator g0
REQ-7@1 at the bound; name an exit: reopen, departure, hold, terminate.
$ uv run gz wp unblock WP-02-loop --ruling "hold it" --operator g0 --exit hold
Unblocked WP-02-loop by exit hold.
$ uv run gz wp dispatch WP-02-loop --role Implementer --model sonnet --req REQ-7
REQ-7@1 has used the bound of 2 fix cycles; no further repair cycle runs. Block
and take an exit: reopen, departure, hold, terminate.
```

On an order, in the same project holding `ORD-01-import` of `WP-01-stamp`
blocked:

```console
$ uv run gz wp unblock WP-01-stamp --ruling "go on" --operator g0
WP-01-stamp is a repair package; its run is its orders' (RP-12 ruling 44). Name
the order: `uv run gz wp unblock WP-01-stamp --order <ORD-id> ...`.
$ uv run gz wp unblock WP-01-stamp --order ORD-01-import --ruling "go on" --operator g0
Unblocked order ORD-01-import of WP-01-stamp.
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The ruling was booked and the block cleared |
| 1 | The work package is not in the store |
| 2 | Usage error |
| 3 | The unblock is refused, the package or order not blocked, the order not one of the package's, and a repair package's unblock with no order, and an exit on a paused order's find block, included; nothing was booked |

## See also

[`gz wp block`](wp-block.md), [`gz wp dispatch`](wp-dispatch.md),
[`gz wp change`](wp-change.md), [`gz wp close`](wp-close.md)
