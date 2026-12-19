# gz wp show

Show a work package's record, its lifecycle state and its ledger history.

## Usage

```bash
gz wp show <WP-id> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `WP-id` | The work package's id. Required |
| `--json` | Output as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

Reads the record from the store and its lifecycle, change, issue-close, dispatch,
block and unblock events from the ledger, in ledger order. Every `gz wp` verb names
a package by its id, its short form (`RP-0016`) or an old name: `RP-n` or `RO-n` for
a drydock package, and `WP-01`, `WP-0001` or `WP-01-astral-toolchain` for
`RP-0009-astral-toolchain`, the id the minting re-identified it from; its ledger rows,
written under that id, are read as its own. An order
is named by its id, its short form or a retired `ORD-<NN>-<slug>` id. The ledger
always books the stored id (requirements model § 13.3; GHI #1302).
The state is the last move's target; a package with no move is `not initiated`.
`delivers` names a work package's outcome by its `OUT-` id, its code beside it as a label, and
a repair package's issues (contract § Rulings of 2026-12-17).
The lane is held once (ruling 4): a repair package's stored lane, or for a
work package `heavy` exactly when its outcome is user-facing (requirements
model decision 10; RO-5 tranche 4). A run in flight, from `commenced` until
`closed`, also shows the position `gz wp runs` reports. `footprint` is what the airlock holds the package against, read from the ledger once frozen, or `undeclared`; `--json` carries it as `footprint`. `--json` prints the record,
the state, the lane, the position, which is null with no run in flight, and every
event.

The verbs are drydock RO-5 tranche 2; the operator named them on 2026-10-28.

## Examples

Observed in a scratch project seeded with one family, capability `SES1`, outcome `OUT-0011-session-resume` (code `SES1.1`) and
`REQ-0001-import` at revision 2, after the examples of [`gz wp change`](wp-change.md) and
[`gz wp close`](wp-close.md):

```console
$ uv run gz wp show RP-0016-astral
RP-0016-astral (repair), state: initiated
  delivers: #1183, #1184  lane: lite
  footprint: undeclared
  2026-12-19T08:54:00.000282+00:00  work_package_transitioned  initiated
  2026-12-19T08:54:00.002669+00:00  work_package_changed  pen_and_ink
  2026-12-19T08:54:00.004491+00:00  work_package_changed  departure
$ uv run gz wp show WP-0002-resume
WP-0002-resume (work), state: closed
  delivers: OUT-0011-session-resume (SES1.1)  lane: lite
  footprint: undeclared
  2026-12-19T08:53:59.996734+00:00  work_package_transitioned  initiated
  2026-12-19T08:53:59.997692+00:00  work_package_transitioned  frozen
  2026-12-19T08:53:59.998506+00:00  work_package_transitioned  commenced
  2026-12-19T08:54:00.023599+00:00  work_package_transitioned  accepted
  2026-12-19T08:54:00.043275+00:00  work_package_transitioned  closed
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Shown |
| 1 | The work package is not in the store |
| 2 | Usage error |

## See also

[`gz wp new`](wp-new.md), [`gz wp runs`](wp-runs.md),
[`gz validate --catalog`](validate.md)
