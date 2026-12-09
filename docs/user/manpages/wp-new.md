# gz wp new

Write a new work-package record to `data/catalog/work_packages.json`, with the next id in the one series.

## Usage

```bash
gz wp new --kind {delivery,repair} --slug <slug> [--outcome <code>] [--issue <n>]... [--lane {lite,heavy}] [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `--kind` | `delivery` (names an outcome) or `repair` (names GitHub issues). Required |
| `--slug` | Lowercase words joined by hyphens; the id becomes `RP-/WP-nnnn-<slug>`. Required |
| `--outcome` | The outcome code a delivery package delivers |
| `--issue` | A GitHub issue a repair package carries. Repeatable |
| `--lane` | `lite` or `heavy`; stored on a repair package only, since a delivery package derives its lane from its outcome |
| `--module` | A path in a repair package's footprint: a file, a glob, or a directory ending `/`. Repeatable. It takes the check Allowed Paths take: it must exist and not be a vendor mirror, a directory ends `/`, and a module must start from a literal path, so a glob in its first segment is refused. `gz wp freeze` refuses a repair package with none. A delivery package reads its outcome's and takes none |
| `--initial-conditions`, `--procedure`, `--test-and-inspection`, `--system-restoration` | The formal work package's four sections. Each defaults to `NA` |
| `--alteration` | A planned remodel as `ID:reconnected\|replaced\|retired:description`. Repeatable |
| `--json` | Output as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

The store is edited only through `gz` verbs (RO-5 ruling 3, `docs/governance/harbor-ro5-work-packages.md`). `new`
mints the id in its kind's own sequence, `WP-nnnn-<slug>` for a delivery package
and `RP-nnnn-<slug>` for a repair package, numbered past every package of that
kind the store holds or any ledger row names, a voided row included, so an id is never
reused even when the store has lost its record (requirements model § 13.2; GHI #1351). Until
the minting re-identifies the drydock's packages, the first repair package is
`RP-0016` and the first delivery package `WP-0002`, above every number § 13.3
holds (contract § Rulings of 2026-12-07). A package minted now has no old name:
the drydock's `RP-n` and `RO-n`, and `WP-01` and `WP-0001` for `RP-0009`, are
derived from the package's number by the identifier module and resolve in every
`gz wp` verb, so the record stores none (requirements model § 13.3; GHI #1302). The record is checked against the rules `gz validate --catalog` reads
before it is written: a delivery package names an outcome the catalog holds and
no issue or lane; a repair package names at least one issue, stores its lane and
names no outcome; an issue belongs to one package. A record the rules refuse
exits 3 and nothing is written. No lifecycle state is stored: `gz wp initiate`
books the first move in the ledger.

A repair package's issues are labeled `repair` and commented with the package
id on GitHub once the record passes its checks and before it is written (ruling
7, RO-5 tranche 3), so a failed `gh` call exits 2 and writes nothing. A delivery
package reaches no GitHub.

The verbs are drydock RO-5 tranche 2; the operator named them on 2026-10-28.

## Examples

Observed in a scratch project seeded with one family, outcome `H1` and `REQ-0001-import`
at revision 2, with a stub `gh` on `PATH` so no real issue was touched:

```console
$ uv run gz wp new --kind repair --slug astral --issue 1183 --lane lite
Wrote RP-0016-astral (repair).
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The record was written |
| 2 | Usage error, or a `gh` call failed; nothing was written |
| 3 | The record breaks a store rule; nothing was written |

## See also

[`gz wp new`](wp-new.md), [`gz wp show`](wp-show.md),
[`gz validate --catalog`](validate.md)
