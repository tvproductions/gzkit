# gz wp change

Record one change to a live work package on the change ladder, or an alteration or a departure from specification.

## Usage

```bash
gz wp change <WP-id> --rung <rung> [--attestor <who> --operator-text <words>] --change <text> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `WP-id` | The work package's id. Required |
| `--rung` | `pen_and_ink`, `change_order`, `attachment`, `supplement`, `alteration` or `departure`. Required |
| `--attestor` | The operator, never defaulted. Required with `--operator-text` on every rung but pen and ink; refused on pen and ink |
| `--operator-text` | The operator's words, verbatim. Required with `--attestor` on every rung but pen and ink; refused on pen and ink |
| `--change` | The change made (a new item's description). Required |
| `--superseded` | The superseded content, kept. Required for pen and ink and a change order |
| `--work-stopped` | Work stopped. Required on a change order, refused on any other rung |
| `--supplement` | The supplement's work package id (supplement only) |
| `--item` | The alteration or departure id the change records |
| `--stop` | The booking of the standing stop a change order or a departure answers, as `gz wp block` and `gz wp runs` print it. It answers that stop alone; refused on any other rung and when no standing stop on the package was booked at it (RP-12 ruling 232) |
| `--configuration-change` | A new alteration's configuration change: `reconnected`, `replaced` or `retired` |
| `--module` | A path this change order adds to a repair package's footprint. It must exist, or be a path the package changed and left behind, and not be a vendor mirror. Repeatable; refused on any other rung |
| `--drop-module` | A path this change order drops from the footprint. Repeatable; refused once the package is frozen, because a frozen footprint only grows |
| `--form`, `--duration`, `--clear-by`, `--req` | A new departure: `deviation` or `waiver`; `temporary` (with a clear-by condition) or `permanent`; the REQ it departs on |
| `--json` | Output as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

Books one `work_package_changed` event (the change ladder, `docs/governance/harbor-ro5-work-packages.md`
amendments 3 and 4). A package must be initiated and not closed. A departure or
alteration not yet in the record joins the store together with the event that
records it; when the change is refused, neither the record nor the ledger
changes. A departure's form, duration and clear-by condition on the event are
copied from the store. `--module` moves the footprint `gz wp accept` holds the
package against, on the same terms; scope is the operator's, so only a change
order takes it (GHI #1185).

A call stamped as a subagent's is refused before anything else, the store staged
or the marker read (RP-12 rulings 17, 221 and 226).

The rung decides who approves, never a typed value (RP-12 rulings 221 and 226).
Pen and ink is the coordinator's: its mark is the open MX session's id, read
from the marker, so it is refused with no session open, carrying the operator's
words, or on a call stamped as a subagent's, as the coordinator's `gz wp unblock`
answers are (ruling 214). The five other rungs, the change order, the
attachment, the supplement, the alteration and the departure, are the
operator's act: each takes `--attestor` and the operator's words verbatim in
`--operator-text`, fails closed when either is blank, is refused on a call
stamped as a subagent's, and records both on the event (rulings 32, 221 and
225). The event's `approver` is read from the rung; a row booked before
RP-12 O5 task 4 carries the approver alone and still reads.

The verbs are drydock RO-5 tranche 2; the operator named them on 2026-10-28.

## Examples

Observed in a scratch project seeded with one family, capability `SES1`, outcome `OUT-0011-session-resume` (code `SES1.1`) and
`REQ-0001-import` at revision 2, `RP-0016-astral` initiated. Pen and ink with no MX session open is
refused, and booked once one is (the open session supplied in-process, as
`tests/commands/test_wp.py` supplies it):

```console
$ uv run gz wp change RP-0016-astral --rung pen_and_ink --change "Resequence the cards" \
    --superseded "Cards 2, 1"
A pen_and_ink change is the coordinator's, and no MX session is open to carry
its mark (RP-12 rulings 3 and 226). Have the operator open one through the gz-mx
skill (`uv run gz mx enter`), then record the change again.

$ uv run gz wp change RP-0016-astral --rung pen_and_ink --change "Resequence the cards" \
    --superseded "Cards 2, 1"
RP-0016-astral: pen_and_ink recorded (coordinator).
```

A departure without the operator's words is refused, and the store is left as
it was; with them it is booked:

```console
$ uv run gz wp change RP-0016-astral --rung departure --change "No Windows runner" \
    --item DFS-1 --form waiver --duration temporary --clear-by "the runner lands"
A departure change is the operator's act: it carries --attestor and the
operator's words verbatim in --operator-text, both non-blank (RP-12 rulings 32
and 225). Record it with `uv run gz wp change RP-0016-astral --rung departure
--attestor g0 --operator-text <words> --change <text>`.

$ uv run gz wp change RP-0016-astral --rung departure --attestor g0 \
    --operator-text "waive it until the runner lands" --change "No Windows runner" \
    --item DFS-1 --form waiver --duration temporary --clear-by "the runner lands"
RP-0016-astral: departure recorded (operator).
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The change was booked |
| 1 | The work package is not in the store |
| 2 | Usage error |
| 3 | The rung, its approver's mark, a subagent's stamped call or the package state refuses it; nothing was written |

## See also

[`gz wp new`](wp-new.md), [`gz wp show`](wp-show.md),
[`gz validate --catalog`](validate.md)
