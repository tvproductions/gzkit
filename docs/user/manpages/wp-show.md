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
The lane is held once (ruling 4): a repair package's stored lane, or for a
work package `heavy` exactly when its outcome is user-facing (requirements
model decision 10; RO-5 tranche 4). A run in flight, from `commenced` until
`closed`, also shows the position `gz wp runs` reports. `footprint` is what the airlock holds the package against, read from the ledger once frozen, or `undeclared`; `--json` carries it as `footprint`. `--json` prints the record,
the state, the lane, the position, which is null with no run in flight, and every
event.

The verbs are drydock RO-5 tranche 2; the operator named them on 2026-10-28.

## Examples

Observed in a scratch project seeded with one family, outcome `H1` and `REQ-0001-import`
at revision 2:

```console
$ uv run gz wp show RP-0016-astral
RP-0016-astral (repair), state: initiated
  delivers: #1183, #1184  lane: lite
  footprint: undeclared
  2026-10-28T07:42:15.383859+00:00  work_package_transitioned  initiated
  2026-10-28T07:42:15.633870+00:00  work_package_issue_closed  #1183
  2026-10-28T07:42:15.885162+00:00  work_package_issue_closed  #1184
$ uv run gz wp show WP-0002-resume
WP-0002-resume (delivery), state: closed
  delivers: H1  lane: lite
  footprint: undeclared
  2026-10-28T08:23:19.142735+00:00  work_package_transitioned  initiated
  2026-10-28T08:23:19.392955+00:00  work_package_transitioned  frozen
  2026-10-28T08:23:19.643329+00:00  work_package_transitioned  commenced
  2026-10-28T08:23:19.894378+00:00  work_package_transitioned  accepted
  2026-10-28T08:23:20.146768+00:00  work_package_transitioned  closed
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
