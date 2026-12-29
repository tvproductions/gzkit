# gz wp order accept

Accept a commenced order once its own acceptance reads ready.

## Usage

```bash
gz wp order accept <order-id> --evidence <text> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `order-id` | The order, `RO-/WO-nnnn-<slug>`. Required |
| `--evidence` | What justifies the move. Required. Not the final inspection, `<order-id>/final`, which is minted once the order is accepted and gates its Gate 5 (rulings 271 and 273) |
| `--json` | Output the booked event as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

Books the order's `order_transitioned` from `commenced` to `accepted`
(`docs/governance/harbor-ro12-contractor-kit.md`, RP-12 ruling 60), after four
gates. Each is read on every order, and a refusal names every blocker it found,
a file outside the footprint and a hung tag beside the others (ruling 88):

1. The order's own acceptance reads ready. [`gz wp acceptance <order-id>`](wp-acceptance.md)
   runs the acceptance runtime on the order: its obligations are its frozen REQs at
   their frozen revisions, less any a `departure` exit on the order moved out, and
   its proofs and reviews are kept under the order's id, so each order carries its
   own evidence into its own Gate 5. The order's three adversarial rounds with a
   mapped finding hold here as they hold a package (GHI #1028); past them the
   refusal names `gz wp block <WP-id> --order <order-id> --trigger operator-decision`.
2. Every file the repair package changed lies in its footprint, as the order's
   freeze sealed it (ruling 56). The order and requirement stores, which `gz wp
   order new` and `gz wp req new` write, never count, as the work-package store
   and the ledger do not (ruling 66).
3. Every tag the order hung is cleared or carried (refusal 6, rulings 129, 142
   and 171): a tag hung and not cleared would leave its surface isolated past
   acceptance unrecorded, so the refusal names each such tag and both recoveries.
   The clear is [`gz wp tag authorize`](wp-tag-authorize.md), a `Restoration`
   dispatch and its subagent's [`gz wp tag clear`](wp-tag-clear.md). The carry is
   one open line on the order, graded `due-by-event`, recorded by the
   coordinator's unstamped [`gz wp discrepancy record`](wp-discrepancy-record.md)
   and citing the tag with `--tag`; a performer's line, a blocking line and a
   cleared line carry nothing. Two such lines on one tag refuse it, each named,
   until all but one is cleared (ruling 186). The accepted move books each carry
   as `carried`, the tag with its line, and the verb prints it (ruling 184); the
   order's Gate 5 then takes a pause alone while a carried tag hangs (ruling 171,
   [`gz wp order close`](wp-order-close.md)), the paused order clears the tag
   through its `Restoration` dispatch (ruling 187), and the line is cleared only
   by that tag's clear (ruling 185, [`gz wp discrepancy
   clear`](wp-discrepancy-clear.md)). The rule holds whatever the order's stop.
4. Every (I) point the order owes carries an accepted inspection with no finding
   (rulings 14, 15 and 243): each tag's hanging and clearing. A red witness, of a
   cleared control tag or of a control the freeze declared, holds nothing: a check
   that breaks or undoes code to see a test fail is a chore (operator ruling
   2026-12-29). Each other unsigned point is a blocker naming the [`gz wp inspect`](wp-inspect.md) call that mints its QAI
   dispatch. The final inspection is not among them: it is minted once the order
   is accepted, and it gates the order's Gate 5 (rulings 271 and 273).

A move that passes crosses the airlock outward on the repair package's slice: it
books one `airlock_out` and prints the verdict, as [`gz wp accept`](wp-accept.md)
does for a package (ruling 65). A stopped order crosses too, and its verdict
names any file outside the footprint.

An order stopped by a `reopen` or `terminate` exit is excused the first two
gates, as a stopped package is, and Gate 5 at the order is how it closes; a hung
tag holds it as it holds any order (ruling 142). Its readiness is
still read in full, the acceptance, the round limit and the footprint, and every
accepted move books whether it read ready as `acceptance_ready`. Gate 5 reads
that booked fact: a stopped order that read ready here may still close as
`proceed`, and one that did not never does, whatever it earns afterwards (rulings
80 and 84). The order writer refuses an accepted move that books no readiness,
and one that books an order no exit stopped as not ready (ruling 86); this verb
never supplies either. The writer holds no project root, so it cannot read
readiness itself: a stopped order booked ready is trusted from this verb, which
reads it in full. The lifecycle moves one step at a time, an order held by a
stop, its own or one whose reach covers it, does not move (rulings 59 and 210), and its repair package must be initiated
and not closed (rulings 2 and 44).

An accepted order holds the production-write fence until it closes (ruling 58),
and keeps its frozen REQs from every other order's freeze until its Gate 5
(ruling 82).
Its close is Gate 5 at the order, [`gz wp order close`](wp-order-close.md).

A refusal names what failed, why, and the call to re-run, and books nothing.

## Examples

These runs predate rulings 271 and 273, so their `--evidence final-inspection` is a
recorded argument, not a model: acceptance's evidence is what justifies the move, and the
order's final inspection comes after it, at Gate 5.

Observed in a scratch project at `/private/tmp/gz-act5` holding `RP-0001-stamp`
initiated. `RO-0001-import` is commenced with no acceptance; `RO-0002-matcher` was
stopped by a `terminate` exit:

```console
$ uv run gz wp order accept RO-0001-import --evidence final-inspection
Acceptance blocked: No durable acceptance contract/proof history. Required proof
and independent closure must remain bound to canon (GHI #985; T1/T2/T3). Run `gz
wp acceptance RO-0001-import status --stage stage4` and repair the named
obligation through the existing pipeline.
$ uv run gz wp order accept RO-0002-matcher --evidence "terminated; no delivery"
RO-0002-matcher: commenced -> accepted
  airlock out: clean
```

Captured in-process from the acceptance wiring fixture
(`tests/commands/test_wp_order_acceptance.py`), `RO-0001-import` stopped by a
`terminate` exit with `TAG-0001-stamp` hung on it and not cleared, then with an
open `due-by-event` line, `DSC-0001-carry`, citing the tag (line breaks added to
the refusal):

```console
$ uv run gz wp order accept RO-0001-import --evidence final-inspection
Order RO-0001-import has tag(s) hung, not cleared and not carried: TAG-0001-stamp.
It is accepted only once every tag it hung is cleared or carried, so no surface
is left isolated past acceptance unrecorded (refusal 6; RP-12 rulings 129, 142
and 171). To clear one, the coordinator authorizes the clearance (`uv run gz wp
tag authorize TAG-0001-stamp`), books a Restoration dispatch (`uv run gz wp
dispatch RP-0001-stamp --order RO-0001-import --role Restoration --model <tier>`),
and its subagent runs `uv run gz wp tag clear TAG-0001-stamp --dispatch D-<id>
--position-found <position>`. To carry one, the coordinator records a line
graded due by a named event that cites it (`uv run gz wp discrepancy record
--order RO-0001-import --tag TAG-0001-stamp --grade due-by-event --due-by "<event>"
--source left-broken --slug <slug> --description "<what>"`); its Gate 5 then
takes a pause alone, and the paused order's Restoration dispatch clears the tag
(ruling 187). Then accept.
$ uv run gz wp order accept RO-0001-import --evidence final-inspection
RO-0001-import: commenced -> accepted
  carried: TAG-0001-stamp on DSC-0001-carry (Gate 5: pause alone)
  airlock out: unobserved
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Accepted |
| 1 | The order, or its work package, is not in the store |
| 2 | Usage error |
| 3 | The move is refused: a booked order has lost its record, the lifecycle refuses it, the order is blocked on the operator, the package is not initiated or is closed, acceptance does not read ready, the round limit is used, a file lies outside the footprint, a tag the order hung is neither cleared nor carried, or two open lines carry one tag; nothing booked |

## See also

[`gz wp acceptance`](wp-acceptance.md), [`gz wp order commence`](wp-order-commence.md),
[`gz wp order close`](wp-order-close.md), [`gz wp order show`](wp-order-show.md),
[`gz wp tag clear`](wp-tag-clear.md), [`gz wp accept`](wp-accept.md)
