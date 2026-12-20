# gz wp new

Write a new work-package record to `data/catalog/work_packages.json`, with the next id in the one series.

## Usage

```bash
gz wp new --kind {work,repair} --slug <slug> [--outcome <OUT-id>] [--issue <n>]... [--lane {lite,heavy}] [--number <n>] [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `--kind` | `work` (names an outcome) or `repair` (names GitHub issues). Required |
| `--slug` | Lowercase words joined by hyphens; the id becomes `RP-/WP-nnnn-<slug>`. Required |
| `--outcome` | The outcome a work package delivers, by its `OUT-` id or its short form `OUT-nnnn`; the record stores the full id. Its code (`SES1.4`) is a label and is refused |
| `--issue` | A GitHub issue a repair package carries. Repeatable |
| `--lane` | `lite` or `heavy`; stored on a repair package only, since a work package derives its lane from its outcome |
| `--number` | A held drydock package's number, 0 to 15, the numbers the requirements model § 13.3 holds; repair only. Refused when a stored record or any ledger row already names it |
| `--module` | A path in a repair package's footprint: a file, a glob, or a directory ending `/`. Repeatable. It takes the check Allowed Paths take: it must exist and not be a vendor mirror, a directory ends `/`, and a module must start from a literal path, so a glob in its first segment is refused. `gz wp freeze` refuses a repair package with none. A work package reads its outcome's and takes none |
| `--initial-conditions`, `--procedure`, `--test-and-inspection`, `--system-restoration` | The formal work package's four sections. Each defaults to `NA` |
| `--alteration` | A planned remodel as `ID:reconnected\|replaced\|retired:description`. Repeatable |
| `--json` | Output as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

The store is edited only through `gz` verbs (RO-5 ruling 3, `docs/governance/harbor-ro5-work-packages.md`). `new`
mints the id in its kind's own sequence, `WP-nnnn-<slug>` for a work package
and `RP-nnnn-<slug>` for a repair package, numbered past every package of that
kind the store holds or any ledger row names, a voided row included, so an id is never
reused even when the store has lost its record (requirements model § 13.2; GHI #1351). Until
the minting re-identifies the drydock's packages, the first repair package is
`RP-0016` and the first work package `WP-0002`, above every number § 13.3
holds (contract § Rulings of 2026-12-07). A package minted now has no old name:
the drydock's `RP-n` and `RO-n`, and `WP-01` and `WP-0001` for `RP-0009`, are
derived from the package's number by the identifier module and resolve in every
`gz wp` verb, so the record stores none (requirements model § 13.3; GHI #1302). The record is checked against the rules `gz validate --catalog` reads
before it is written: a work package names an outcome the catalog holds, by its
`OUT-` id, and no issue or lane; a repair package names at least one issue, stores its lane and
names no outcome; an issue belongs to one package. A record the rules refuse
exits 3 and nothing is written. No lifecycle state is stored: `gz wp initiate`
books the first move in the ledger.

`--number` writes one of the drydock's packages at the number § 13.3 holds, `RP-0000` to
`RP-0015`, never minted by the sequence (§ 13.2's amended note; the minting's act 3, contract
§ Rulings of 2026-12-09). It is refused for a work package, for a number outside 0 to 15, and
for a number a stored record or any ledger row already names, `WP-01-astral-toolchain` holding
9. A held package listed in `data/held_package_issue_baseline.json` may name no issue until the
minting converts its findings into GHIs; any other repair package names at least one.

A repair package's issues are labeled `repair` and commented with the package
id on GitHub once the record passes its checks and before it is written (ruling
7, RO-5 tranche 3), so a failed `gh` call exits 2 and writes nothing. A work
package reaches no GitHub.

The verbs are drydock RO-5 tranche 2; the operator named them on 2026-10-28.

## Examples

Observed in a scratch project seeded with one family, capability `SES1`, outcome `OUT-0011-session-resume` (code `SES1.1`) and
`REQ-0001-import` at revision 2, with a stub `gh` on `PATH` so no real issue was touched:

```console
$ uv run gz wp new --kind repair --slug astral --issue 1183 --lane lite
Wrote RP-0016-astral (repair).
```

A held package, listed in `data/held_package_issue_baseline.json`, then a number § 13.3
does not hold:

```console
$ uv run gz wp new --kind repair --slug drydock --number 0 --lane heavy
Wrote RP-0000-drydock (repair).
$ uv run gz wp new --kind repair --slug later --number 16 --issue 7 --lane lite
16 is not a number the requirements model § 13.3 holds; `--number` takes 0 to
15, the drydock's packages, and any other repair package takes the next number
of its sequence (omit --number).
```

A work package names its outcome by its `OUT-` id or short form; the code is a label, never a
name a record points by (contract § Rulings of 2026-12-17 and 2026-12-18). The confirmation
shows the resolved outcome, its code beside its id; `--json` prints the record as stored
(contract § Rulings of 2026-12-20):

```console
$ uv run gz wp new --kind work --slug resume --outcome SES1.1
--outcome SES1.1 names no outcome data/catalog/outcomes.json holds. Name it by
its OUT- id or its short form, OUT-nnnn; its code is a label.
$ uv run gz wp new --kind work --slug resume --outcome OUT-0011 --alteration "ALT-1:replaced:Rekey the matrix"
Wrote WP-0002-resume (work), delivering OUT-0011-session-resume (SES1.1).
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
