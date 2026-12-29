# gz wp close

Close an accepted work package through Gate 5, or a repair package once its orders have closed.

## Usage

```bash
gz wp close <WP-id> [--decision <decision>] --attestor <id> [--operator-text <words>] --residual-risk <text> --evidence <text> [--account <id>]... [--open-departure <id>]... [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `WP-id` | The work package's id. Required |
| `--decision` | `proceed`, `redirect`, `pause` or `terminate`. Required for a work package; refused for a repair package, whose Gate 5 is its orders' |
| `--attestor` | The Gate 5 attestor. Required and never defaulted: closing is the operator's own act |
| `--operator-text` | The operator's words, verbatim. Required, non-blank, for a repair package; refused for a work package, whose close is unchanged until RP-0014 |
| `--residual-risk` | The residual risk. Required |
| `--account` | An alteration accounted as its configuration change. Repeatable; every alteration must be accounted |
| `--open-departure` | A departure from specification still open at close. Repeatable |
| `--evidence` | What justifies the close. Required |
| `--json` | Output as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

`close` moves an accepted work package to `closed` through Gate 5 (R2),
recording the decision, the attestor and the residual risk. A repair package moves
only `initiated` to `closed`, its orders carrying the run. Gate 5
sits at each of its orders, [`gz wp order close`](wp-order-close.md), so the
package's close is refused until at least one order is closed and while any is
not, and while a tag any of its orders hung is not cleared: a closed order holds one when its acceptance carried
the tag on an open due-by line and its Gate 5 paused it, or when it was accepted
before the hung-tag refusal landed, and its clear is the recovery. It is refused too while any (I) point an order owes carries no accepted inspection with no finding: each tag's hanging and clearing, a cleared control tag's red witness and each control its freeze declared; a carried tag's clearing and red witness are inspected on its paused order with [`gz wp inspect`](wp-inspect.md). The package returns to service on a read of its orders' final inspections, so the close is refused too while any order that was frozen has no final, `<order-id>/final`, signed after its last tag hung or cleared; a paused order's final is inspected on the pause once its carried tags clear. It is refused too while any inspector's line an order booked stands open, cleared by the deficiency's buy-back or, with none standing, by the operator through [`gz wp discrepancy clear`](wp-discrepancy-clear.md). The close carries no `--decision`
of its own, and records each order's decision as the ledger holds it in
`order_decisions` and each repair REQ a `proceed` holds in `held_reqs`, both printed after the move; it keeps the attestor, the residual risk, the
alterations and the departures. The repair package's close is the
operator's act: it takes the operator's words verbatim in `--operator-text`, refused
blank, and records them stripped on the event. It is not a Gate 5, so the
words are `--operator-text` and never `--attestation-text`, which stays Gate 5's at
the order. A work package's close is unchanged until RP-0014 moves construction
onto the order, and refuses `--operator-text` rather than dropping it.
Return to service is `gz mx exit`. Closing is the operator's act, so a
call the dispatch stamp marks as a subagent's is refused. Every alteration is
accounted as its configuration change, and each departure still open is named. The event also records the package's lane, which the writer
derives and the caller never supplies: the stored lane of a
repair package, or `heavy` for a work package whose outcome is user-facing.
Lane-specific gate enforcement at close is RP-0012's. A delivery close also moves
its outcome; that coupling arrives with the outcome verbs.

The verbs are RP-0005; the operator named them on 2026-10-28.

## Examples

Observed in a scratch project seeded with one family, capability `SES1`, outcome `OUT-0011-session-resume` (code `SES1.1`) and
`REQ-0001-import` at revision 2:

```console
$ uv run gz wp close WP-0002-resume --decision proceed --attestor g0 --residual-risk none \
    --account ALT-1 --evidence closeout
WP-0002-resume: accepted -> closed
```

A repair package, observed through the CLI on the unit tests' commenced-order
fixture (`tests/commands/test_wp_run.py`), `RP-0001-stamp` initiated with no
alterations and `RO-0001-import` still commenced:

```console
$ uv run gz wp close RP-0001-stamp --attestor g0 --operator-text "close the stamp repair" --residual-risk none --evidence closeout
Repair package RP-0001-stamp closes once every order is closed; RO-0001-import
still stands open. Close each through Gate 5 with `uv run gz wp order close
<order-id>` first.
```

Captured in-process from the acceptance wiring fixture
(`tests/commands/test_wp_order_acceptance.py`), `RO-0001-import` stopped by a
`terminate` exit, accepted with `TAG-0001-stamp` hung and carried on the open
`due-by-event` line `DSC-0001-carry`, and closed through Gate 5 as a `pause`
([`gz wp order close`](wp-order-close.md)), the tag still hung (line breaks
added). It was captured before RP-0012 gave the close `--operator-text`; the
hung-tag refusal is read before the words, so the command refuses the same with them:

```console
$ uv run gz wp close RP-0001-stamp --attestor g0 --residual-risk none --evidence closeout
Repair package RP-0001-stamp closes only once every tag its orders hung is
cleared; TAG-0001-stamp (RO-0001-import) still hangs. A closed order holds one when its acceptance carried the tag on an
open due-by line and its Gate 5 paused it: the paused order clears it. The coordinator authorizes the clearance (`uv run gz wp tag authorize
<TAG-id>`), books a Restoration dispatch on the order (`uv run gz wp dispatch
RP-0001-stamp --order <order-id> --role Restoration --model <tier>`), its subagent
runs `uv run gz wp tag clear <TAG-id> --dispatch D-<id> --position-found
<position>`, and the carrying line is cleared citing that tag. The package stays
open until then.
```

In the run fixture, once `RO-0001-import` is stopped by a `terminate` exit, accepted
and closed through Gate 5 ([`gz wp order close`](wp-order-close.md)):

```console
$ uv run gz wp close RP-0001-stamp --decision proceed --attestor g0 --operator-text "close the stamp repair" --residual-risk none --evidence closeout
Repair package RP-0001-stamp books no Gate 5 decision of its own: Gate 5 sits at
each order, `uv run gz wp order close`. Close it
without --decision.
$ uv run gz wp close RP-0001-stamp --attestor g0 --residual-risk none --evidence closeout
Repair package RP-0001-stamp's close is the operator's act: it carries --attestor
and the operator's words verbatim in --operator-text, both non-blank. Close it again with both.
$ uv run gz wp close RP-0001-stamp --attestor g0 --operator-text "close the stamp repair" --residual-risk none --evidence closeout
RP-0001-stamp: initiated -> closed
  orders: RO-0001-import terminate
  holds: none
```

The close it booked, read from the fixture's ledger:

```json
{"schema":"gzkit.ledger.v1","event":"work_package_transitioned","id":"RP-0001-stamp","ts":"2026-11-29T07:12:26.895067+00:00","lane":"lite","modules":[],"evidence":"closeout","operator_text":"close the stamp repair","from_state":"initiated","approved_alterations":[],"configuration_changes":[],"residual_risk":"none","open_departures":[],"to_state":"closed","held_reqs":[],"order_decisions":{"RO-0001-import":"terminate"},"work_package":"RP-0001-stamp","attestor":"g0","baseline":[]}
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The move was booked |
| 1 | The work package is not in `data/catalog/work_packages.json` |
| 2 | Usage error |
| 3 | A subagent's call, or the lifecycle or the move's own rules refuse it, a repair package's open order, decision, hung tag or missing words, or a work package's words, among them; nothing was written |

## See also

[`gz wp new`](wp-new.md), [`gz wp show`](wp-show.md), [`gz wp order close`](wp-order-close.md),
[`gz validate --catalog`](validate.md)
