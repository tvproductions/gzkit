# gz wp acceptance

Execute proof, record independent reviews and derive readiness on a work package
or an order.

## Usage

```bash
gz wp acceptance (<WP-id> | <order-id>) {init,prove,review,human-review,status} [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `WP-id` or `order-id` | The work package's or the order's id. Required |
| `action` | `init`, `prove`, `review`, `human-review` or `status`. Required |
| `--author` | The implementing session's identity (`init`) |
| `--spec` | JSON naming a requirement, its receipt and tests (`prove`), in place of `--req` and `--receipt` |
| `--receipt` | The ARB run id of the test run (`prove`) or of the review (`review`) |
| `--stage` | `stage2` or `stage4`, default `stage4` (`status`) |
| `--req` | The requirement to prove (`prove`). Narrow `status` to these obligations, at `stage2` only. Repeatable |
| `--attestor` | Who ruled (`human-review`) |
| `--ruling` | The operator's verbatim ruling (`human-review`) |
| `--json` | Output as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

This is the acceptance runtime of [`gz obpi acceptance`](obpi-acceptance.md), run on a package from commencement. The verbs, records and readiness are the same. Only the source of the obligations differs.

A work package's obligations are its frozen REQs at their frozen revisions, less any a `departure` exit moved out. A repair package runs no acceptance of its own: its run is its orders' (RP-12 ruling 44), a carried issue is never an obligation (ruling 64), and the verb on a repair package exits 3 and names the order's. An order's are its own frozen REQs at their frozen revisions, less any a `departure` exit on the order moved out, and its records are kept under the order's id, so it runs from the order's commencement while its package stays initiated (RP-12 ruling 60). A frozen repair order's acceptance admits `init`, the import of an `inspection`-stage review and `status` alone, so a tag's hanging point is inspected before the work; a proof, a second-person review or a human review on it exits 3 (ruling 248). On a repair package's order, `status` reads ready only once every (I) point the order owes, each tag's hanging and clearing, a cleared control tag's red witness and each control its freeze declared, carries an accepted inspection with no finding, each unsigned point named as a blocker with its [`gz wp inspect`](wp-inspect.md) call (rulings 14, 15 and 243). An inspection's review is signed by a QAI dispatch alone, takes the `inspection` stage, names no obligation, proof or point of its own and closes no finding; its point is its dispatch's subject (rulings 244 and 247). An accepted inspection carries no finding, refused at its import (ruling 254); a refuted one books each finding as an inspector's line and the order's `inspector-deficiency` stop. Any inspection's import that leaves that stop standing carries `stop_booked_at` in its output, the stop's booking that `gz wp change --stop` names (rulings 232, 235 and 251). [`gz wp order accept`](wp-order-accept.md) refuses until the order's `status` reads ready. A catalog REQ has no `@covers` scan, so its proof names its tests directly and they must kill every named mutant.

[`gz wp accept`](wp-accept.md) refuses until `status` reads ready. Appending objective quality evidence with `gz wp evidence` makes no review stale; any other edit to the record does.

A package gets three adversarial rounds with a mapped finding: the first and two follow-ups (GHI #1028). An order gets its own three, and past them `gz wp dispatch --order`, `gz wp order accept` and `human-review` on the order refuse until `gz wp block --order` and the operator's ruling on the order. A review is recorded past the limit, so no finding is lost. Past the limit, `gz wp dispatch`, `gz wp accept` and `human-review` refuse until [`gz wp block`](wp-block.md), which reports the refutations per subject, and the operator's ruling through `gz wp unblock`. That ruling restarts the round count, and a coordinator's answer to a stop, which carries no operator words, restarts nothing (RP-12 ruling 214); the fix-cycle bound still holds any repair, and `--exit terminate` is open on any block. A departed REQ leaves the package's acceptance with its proofs and findings, which stay on the ledger.

An order in a package `RTS-0001-harbor-pilotage` carries, while that drydock's session is open, closes on one independent review (operator, 2026-12-23): one accepted `adversarial` receipt that approves the current proof of every requirement the order binds, its `coverage` holding for each what it examined for `specification`, `quality` and `adversarial`. `status --json` marks such an order `closing_review`, and the reviewer's brief asks for the three parts. The import refuses an approval with a requirement uncovered, and one on a receipt cut in storage, so run the reviewer under `gz arb step --max-output-chars -1`. Approvals are never added up across receipts: a partial receipt, or an older one with no `coverage`, stays on the record and neither closes the order nor holds a later complete one. A finding still blocks until it is closed. The operator's ruling, `human-review`, closes such an order too, once one independent review has covered every requirement, whatever its verdict: it accepts what a review found and never stands in for one (operator, 2026-12-28). `gz wp order accept` reads `stage4`; no verb reads an order's `stage2`, which `status --stage stage2` reports only when asked. The review before the freeze, every (I) inspection and Gate 5 are unchanged, and every other order keeps its three reviews.

## Examples

Observed in a scratch project at `/private/tmp/gz-act5` holding `WP-0002-loop`, a
work package commenced on `REQ-0007-resume@1`:

```console
$ uv run gz wp acceptance WP-0002-loop init --author implementing-session
{
  "author_id": "implementing-session",
  "obligations": [
    {
      "id": "REQ-0007-resume",
      "kind": "BEHAVIOR",
      "statement": "A resumed session names its predecessor.",
      "authority": "data/catalog/work_packages.json#WP-0002-loop",
```

On an order, `RO-0001-import` commenced on `REQ-0008-stamp@1` in repair package
`RP-0001-stamp`, the obligation is the order's frozen REQ, and the package itself
runs no acceptance:

```console
$ uv run gz wp acceptance RO-0001-import init --author implementing-session
{
  "author_id": "implementing-session",
  "obligations": [
    {
      "id": "REQ-0008-stamp",
      "kind": "BEHAVIOR",
      "statement": "The stamp imports again.",
      "authority": "data/catalog/orders.json#RO-0001-import",
$ uv run gz wp acceptance RP-0001-stamp init --author implementing-session
Acceptance blocked: RP-0001-stamp is a repair package; acceptance runs on each of its orders, `uv run gz wp acceptance <order-id>` (RP-12 rulings 44, 60 and 64). GHI #985 and T1/T2/T3 require current, executed proof and receipt-bound independent closure. Use `gz wp acceptance RP-0001-stamp status` to inspect the retained obligations; repair or record the named evidence through the existing pipeline.
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The action succeeded |
| 1 | `review` or `human-review` named an id with no brief |
| 2 | Usage error |
| 3 | Acceptance is blocked; the message names what to repair |

## See also

- [`gz wp accept`](wp-accept.md)
- [`gz wp order accept`](wp-order-accept.md)
- [`gz wp block`](wp-block.md)
- [`gz obpi acceptance`](obpi-acceptance.md)
