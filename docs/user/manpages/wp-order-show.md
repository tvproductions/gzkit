# gz wp order show

Show an order's record, the kind of the package it sits in, and its state, baseline and holds.

## Usage

```bash
gz wp order show <order-id> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `order-id` | The order's id, `RO-/WO-nnnn-<slug>`. Required |
| `--json` | Output as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

Reads the order's record from `data/catalog/orders.json` and the kind of its
package from `data/catalog/work_packages.json`: an order's kind is its
package's, never a field of its own (RP-12 ruling 43).

The order's lifecycle lives only in the ledger (ruling 44), as
`order_transitioned`, so its state and its frozen baseline are read from there:
`opened` from `gz wp order new` (ruling 52), then `frozen` and `commenced` from
[`gz wp order freeze`](wp-order-freeze.md) and
[`gz wp order commence`](wp-order-commence.md). Before a freeze the baseline is
empty. `holds` names each repair REQ the order holds, at the revision its freeze
froze it, once it is closed as `proceed` through
[`gz wp order close`](wp-order-close.md), and is empty otherwise (ruling 78).
`--json` prints the record, the kind, the state, the baseline and the holds.

## Examples

Observed in a scratch project holding repair package `RP-0001-stamp`, after
`gz wp order new` wrote `RO-0001-import` and it was frozen on `REQ-0001-import` and
commenced:

```console
$ uv run gz wp order show RO-0001-import
RO-0001-import in RP-0001-stamp (repair)
  state: commenced
  baseline: REQ-0001-import@1
  holds: none
  aliases: O2
  purpose: Restore the stamp generator's public import.
  procedure: NA
$ uv run gz wp order show RO-0001-import --json
{
  "baseline": {
    "REQ-0001-import": 1
  },
  "holds": {},
  "kind": "repair",
  "record": {
    "aliases": [
      "O2"
    ],
    "id": "RO-0001-import",
    "procedure": "NA",
    "purpose": "Restore the stamp generator's public import.",
    "work_package": "RP-0001-stamp"
  },
  "state": "commenced"
}
$ uv run gz wp order show RO-0009-ghost
Order 'RO-0009-ghost' is not in data/catalog/orders.json. Write one with `uv run
gz wp order new <WP-id> --slug <slug> --purpose <text> --operator-text <words>`.
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Shown |
| 1 | The order, or its package, is not in the store |
| 2 | Usage error |

## See also

[`gz wp order new`](wp-order-new.md), [`gz wp order close`](wp-order-close.md),
[`gz wp show`](wp-show.md)
