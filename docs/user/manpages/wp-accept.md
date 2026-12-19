# gz wp accept

Record a commenced work package's own final inspection (C10), not a repair order's QAI point.

## Usage

```bash
gz wp accept <WP-id> --evidence <text> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `WP-id` | The work package's id. Required |
| `--evidence` | What justifies the move, such as the final inspection. Required |
| `--json` | Output as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

Moves a commenced work package to `accepted` (C10 of the contractor-kit
record: final inspection with no tag still hung). RO-12's refusals read this state.
This final inspection is the work package's own: the accept itself, by C10. It is
not a repair order's final inspection, the QAI's (I) point `<order-id>/final`, which is
minted only after the order's acceptance and gates its Gate 5 (RP-12 rulings 271 and 273).
A repair package moves only `initiated` to `closed`; its acceptance is refused with
exit 3 and names [`gz wp order accept`](wp-order-accept.md), which holds the
package's changes to its footprint and crosses the airlock outward (RP-12 rulings
44, 60 and 65).

The verbs are drydock RO-5 tranche 2; the operator named them on 2026-10-28.

While a package is accepted and not yet closed, the production-write fence applies across the whole tree, so land the package's production code before accepting it (GHI #1206). See [`gz wp block`](wp-block.md) for what the fence refuses.

The verb refuses until `gz wp acceptance` reads ready: current proof on every obligation, with accepted spec, quality and adversarial reviews and no open finding, and a single-driver package's adversarial review alone. It also refuses past the round limit. A package stopped by a `reopen` or `terminate` exit is excused, and unless its acceptance reads ready it closes as `redirect`, `pause` or `terminate`.

Once acceptance reads ready, the verb holds what the package changed against its footprint (GHI #1185, RO-14 act 6): the commits whose `Task:` trailer starts with the lowercased package id, such as `TASK-wp-02-resume-#1185`, and anything uncommitted. A file outside the footprint exits 3 and names the file, as `gz obpi complete` does for a brief. gzkit's own records and the work-package, order and requirement stores never count (RP-12 ruling 66), and a generated mirror of a file inside the footprint follows that file. An uncommitted file that is not the package's work is committed under its own trailer or reverted. A file already committed under the package's trailer stays in its history, and a revert does not remove it, so the operator adds it with a change order (`gz wp change --rung change_order --module <path>`), the path as listed even if the file has moved away. The footprint is the one the ledger froze plus what change orders added, so editing the store moves nothing. A work package has no declared footprint until the outcome's `modules` land, and is reported and not refused. A package stopped by an exit is excused here too.

A move that passes crosses the airlock: it books one `airlock_out` and prints the verdict: `clean`, `surface`, `undeclared`, or `unobserved` when git could not show the changes. The event carries `observed_commits`, `observed_files` and `changed_files`, as a completion receipt seals its changed files, so an exit that read nothing can be told from one that read something and found nothing.

## Examples

Observed in a scratch project seeded with one family, capability `SES1`, outcome `OUT-0011-session-resume` (code `SES1.1`) and
`REQ-0001-import` at revision 2, its acceptance made ready with the acceptance suite's synthetic proof and
three approving reviews (`tests/commands/test_wp_acceptance.py`):

```console
$ uv run gz wp accept WP-0002-resume --evidence final-inspection
WP-0002-resume: commenced -> accepted
  airlock out: undeclared
```

On a repair package, in a scratch project at `/private/tmp/gz-act5` holding
`RP-0001-stamp` initiated:

```console
$ uv run gz wp accept RP-0001-stamp --evidence E
Repair package RP-0001-stamp moves only initiated -> closed; its orders carry the
run's states (RP-12 ruling 44). Run `uv run gz wp order accept <order-id>` on the
order instead.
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
