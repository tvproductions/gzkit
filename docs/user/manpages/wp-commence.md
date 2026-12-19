# gz wp commence

Record that work has commenced on a frozen work package.

## Usage

```bash
gz wp commence <WP-id> --evidence <text> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `WP-id` | The work package's id. Required |
| `--evidence` | What justifies the move. Required |
| `--json` | Output as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

Moves a frozen work package to `commenced` (C1 of the contractor-kit record:
once every surface the package works has its tag hung). A repair package moves
only `initiated` to `closed`; its commencement is refused with exit 3 and names
[`gz wp order commence`](wp-order-commence.md), which crosses the airlock on the
package's slice (RP-12 rulings 44 and 65). The tag-out log is RO-12's;
until it lands, `--evidence` names what was checked. A move that skips a step
exits 3.

Commencing crosses the airlock: it books one `airlock_in` for the package and
prints what it read (GHI #1185). The airlock reports and refuses nothing here.

The verbs are drydock RO-5 tranche 2; the operator named them on 2026-10-28.

## Examples

Observed in a scratch project seeded with one family, capability `SES1`, outcome `OUT-0011-session-resume` (code `SES1.1`) and
`REQ-0001-import` at revision 2:

```console
$ uv run gz wp commence WP-0002-resume --evidence tags-hung
WP-0002-resume: frozen -> commenced
  airlock in: proceed

$ uv run gz wp commence RP-0016-astral --evidence early
Repair package RP-0016-astral moves only initiated -> closed; its orders carry
the run's states (RP-12 ruling 44). Run `uv run gz wp order commence <order-id>`
on the order instead.
```

On a repair package, in a scratch project at `/private/tmp/gz-act5` holding
`RP-0001-stamp` initiated:

```console
$ uv run gz wp commence RP-0001-stamp --evidence E
Repair package RP-0001-stamp moves only initiated -> closed; its orders carry the
run's states (RP-12 ruling 44). Run `uv run gz wp order commence <order-id>` on
the order instead.
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The move was booked |
| 1 | The work package is not in `data/catalog/work_packages.json` |
| 2 | Usage error |
| 3 | The lifecycle or the move's own rules refuse it; nothing was written |

## See also

[`gz wp new`](wp-new.md), [`gz wp show`](wp-show.md),
[`gz validate --catalog`](validate.md)
