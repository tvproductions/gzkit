# gz wp inspect

Mint the one QAI dispatch the runtime books, against an (I) point a repair order
owes, and print the inspector's brief for the coordinator to relay unaltered.

## Usage

```bash
gz wp inspect <WP-id> --order <order-id> --point <point> --model <tier> [--pair-receipt <path>] [--root <dir>] [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `WP-id` | The repair package's id, `RP-/WP-nnnn-<slug>`. Required |
| `--order` | The order that owes the point, `RO-/WO-nnnn-<slug>`, one of the package's. Required |
| `--point` | The (I) point: `<TAG-id>/hang`, a tag's hanging; `<TAG-id>/clear`, its clearing; `<TAG-id>/red`, a control tag's red witness; `<order-id>/red/<kind>:<name>`, a declared control's; or `<order-id>/final`, the order's final inspection. Required |
| `--model` | The model tier the inspector runs on. Required |
| `--pair-receipt` | A red-witness point's pair receipt, written by [`gz arb pair`](arb-pair.md); required for a red point, refused for any other, and refused when its stated verdict is not the one its runs derive or the red and green receipts it names disagree with it |
| `--root` | The project root the dispatch is for, an existing directory. Defaults to this project's root |
| `--json` | Output as JSON: `dispatch_id`, `point`, `order`, `work_package`, `intended_root` and the `brief` |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

The coordinator dispatches no inspector (`docs/governance/harbor-ro12-contractor-kit.md`,
A5 and refusal 3), so `gz wp dispatch --role QAI` is refused and this verb is the only
path a QAI dispatch is booked by (RP-12 rulings 236 and 237). Every repair order owes an
(I) point at each tag it hung and each tag it cleared, read from the tag-out log's events
(rulings 14 and 242), and a red-witness point at each tag it cleared on a `validator`,
`check` or `hook` surface and at each control its freeze declares (rulings 266 and 268).
Every owed point but a red witness holds the order's readiness (ruling 243; operator
ruling 2026-12-29). A red-witness point is inspected
on its control's red-green pair, taken with `--pair-receipt` from [`gz arb pair`](arb-pair.md)
and quoted in the brief (rulings 267, 270, 272 and 274); a skill's or rule's red point is
refused whatever receipt is passed, its pair being its declared self-test's receipt, which
RP-13 builds, so its point waits. The order's final inspection,
`<order-id>/final`, is owed once the order was frozen and every other point it owes, a
red witness excepted, is signed; it is inspected once the order is accepted, reads the order's whole record, and
gates every Gate 5 decision but a pause (rulings 14, 271 and 273). A paused order's final
is inspected on the pause once no tag its acceptance carried still hangs, and its repair
package's close waits on it (ruling 267). A final counts only once it follows the order's
last tag hung or cleared; a tag-out row after it makes a new final owed (ruling 281).

The verb books one `work_package_dispatched` event, role `QAI`, its subject the point
(ruling 245). It refuses, booking nothing, with exit 3:

- a package that is not a repair package, or an order not one of its orders;
- a package not initiated, a hanging point on an order not frozen, or a clearing or
  red-witness point on an order not commenced, a carried tag's clearing and red witness
  admitted on the order Gate 5 paused for it, and every point of an order a stopping exit
  stopped admitted in any state until its package closes (rulings 14, 187, 243, 249, 250
  and 266);
- an order held by a stop (rulings 13 and 59);
- a point the order does not owe, or an id in none of the point forms;
- a red-witness point without its pair receipt, with one for another point, or with one not
  paired, and a pair receipt on a point that is no red witness (ruling 274);
- the final point, before the order was frozen or while another point it owes, a red witness
  excepted, is unsigned,
  on an order neither accepted nor paused, or while a tag its acceptance carried still hangs
  (rulings 187, 267, 271 and 273);
- a point an accepted inspection with no finding already signs; a final counts as signed
  only after the order's last tag hung or cleared, so a later one leaves it open to a new
  QAI dispatch (ruling 281);
- a point holding a QAI dispatch that is live and bound to no review. A voided or ended
  dispatch, or one spent on a refuted inspection, leaves the point open to a new one
  (ruling 241).

The brief is composed by the runtime and printed whole, unwrapped (ruling 246). It holds
the dispatch line, the point, its order and package, the point's tag-out events quoted as
the ledger booked them, the one check the point owes, and the return contract: one review
envelope of stage `inspection` naming no obligation and no proof, carrying the order's
current acceptance input digest. Nothing in it is the coordinator's; the QAI persona joins
it at O8. A relayed prompt could still be edited, so this stops mistakes and shortcuts,
not forgery (ruling 1's limit).

The inspector's review is imported with `gz wp acceptance <order-id> review --receipt
<path>` once the order's acceptance is initialized, on a frozen order too: a frozen repair
order's acceptance admits `init`, an inspection's review and `status` alone (ruling 248).
The import binds the review to the dispatch its receipt names, sets its check tier
`inspection` and books the point on the row; a review naming its own point, or of another
stage under a QAI dispatch, is refused (rulings 244 and 247). An accepted inspection with
no finding signs the point. A refuted inspection's import books each finding as an
inspector's line graded *blocks return to service* and one `inspector-deficiency` stop on
the order from the bound QAI dispatch, the stop admitting the order's rework (rulings 251,
252 and 256). The buy-back is the accepted re-inspection of the point the refuted review
left unsigned: the deficiency admits its QAI dispatch on a point holding an open
inspector's line, and holds every other point; its brief adds the point's open lines, the
entries citing each, notes in one sentence any lines open at other points (ruling 260), and the review's `buy_back` field, each item carrying the line, the entries citing it and the inspector's `root_cause` and `corrective_action` of the rework, never blank (ruling 262), and a refuted re-inspection's
`stop` field, `unclear-procedure` or `scope-change`, offered only while the deficiency stands unescalated, a second stop being refused (rulings 254, 255, 257 and 258). The import of an accepted re-inspection checks its `buy_back` as the unblock does, the point's open lines, none left out and none of another point, each with exactly the entries citing it, and refuses it whole on a mismatch, writing nothing, so the point stays unsigned and its QAI dispatch takes the corrected review (rulings 254 and 255). With no inspector's deficiency standing, after the operator's lift or on an order that takes no block, the brief lists the point's open lines as the operator's to clear and asks for no `buy_back` or `stop`, saying what a refuted return books, a new deficiency where the order takes a block and the lines alone where it takes none, and an accepted re-inspection carrying a `buy_back` is refused whole the same way (ruling 265). The
import of a refuted re-inspection carrying `stop`, refused when its point holds no open inspector's line (rulings 257 and 258), books its findings' lines and escalates
the standing deficiency to the operator, whose pen-and-ink change or change order, on
their words, hands it back for the buy-back (ruling 258). On an order that takes no block, paused carrying a tag or accepted or closed before its package closes, a refuted inspection's import books its lines alone and no stop, and the operator clears each with `gz wp discrepancy clear` on their words (ruling 263), its find block standing or not (ruling 264). The coordinator then answers the
stop with `gz wp unblock --answer buy-back --review <review-id>` (ruling 253). `gz wp order commence` refuses while any hanging point is
unsigned, and readiness, so `gz wp order accept`, while any owed point is (ruling 243), a red witness excepted: a check that breaks or undoes code to see a test fail is a chore and holds nothing (operator ruling 2026-12-29); a repair package's `gz wp close` refuses while any of its orders owes an unsigned point (ruling 249).

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The QAI dispatch is booked and its brief printed |
| 1 | User or configuration error: `--root` empty, or not an existing directory; a `--pair-receipt` that cannot be read as a pair receipt, or that the red and green receipts it names contradict, refused before anything is booked (ruling 274) |
| 2 | Usage error: a required flag is missing |
| 3 | Policy breach: the inspection is refused and nothing is booked, a readable pair receipt for another point or not paired among its refusals |

## Examples

Observed in the fixture project of `tests/commands/test_wp_inspect.py`, at its temporary
root `/private/var/folders/7y/cvcpqqnj2_52yy4wl780kmqc0000gn/T/tmpmdvu86bh`, holding `RP-0001-stamp` initiated and `RO-0001-import` frozen with
`TAG-0001-stamp-hook` hung:

```console
$ uv run gz wp inspect RP-0001-stamp --order RO-0001-import --point TAG-0001-stamp-hook/hang --model sonnet
Minted QAI dispatch D-ba582a847549052b on point TAG-0001-stamp-hook/hang of order
RO-0001-import, for
/private/var/folders/7y/cvcpqqnj2_52yy4wl780kmqc0000gn/T/tmpmdvu86bh.
Relay this brief to the inspector unaltered:
GZKIT-DISPATCH: D-ba582a847549052b

You are the inspector (QAI) the runtime dispatched on order RO-0001-import of repair package RP-0001-stamp, for the project at /private/var/folders/7y/cvcpqqnj2_52yy4wl780kmqc0000gn/T/tmpmdvu86bh.
Your subject is one (I) point: TAG-0001-stamp-hook/hang, a tag's hanging (RP-12 rulings 14, 236).

The point's events, as the ledger booked them:
tag_issued: {"check_level": "C", "event": "tag_issued", "hazard": "The scope reads a half-built map.", "id": "TAG-0001-stamp-hook", "mx_session_id": "test-session", "order": "RO-0001-import", "position": "off", "removal_procedure": "Run the scope; it passes.", "schema": "gzkit.ledger.v1", "source": "order-work", "surface": "validator:hexagon-tests", "surface_kind": "validator", "surface_name": "hexagon_tests", "tag_class": "Danger", "tag_id": "TAG-0001-stamp-hook", "ts": "2026-11-29T15:39:44.390485+00:00", "work_package": "RP-0001-stamp"}
tag_hung: {"check_level": "C", "dispatch_id": "D-3ab340ea2b687eb0", "event": "tag_hung", "hazard": "The scope reads a half-built map.", "id": "TAG-0001-stamp-hook", "issued_by_session": "test-session", "mx_session_id": "test-session", "order": "RO-0001-import", "position": "off", "removal_procedure": "Run the scope; it passes.", "schema": "gzkit.ledger.v1", "source": "order-work", "surface": "validator:hexagon-tests", "surface_kind": "validator", "surface_name": "hexagon_tests", "tag_class": "Danger", "tag_id": "TAG-0001-stamp-hook", "ts": "2026-11-29T15:39:44.411958+00:00", "work_package": "RP-0001-stamp"}

The check this point owes: Check that the surface validator:hexagon-tests is isolated in the position the tag declares, off, guarding against the hazard it names: The scope reads a half-built map.

Read only; make no edit. Return exactly one review object:
{"schema": "gzkit.acceptance.review.v1", "stage": "inspection", "input_digest": "3fd66eeda0e952dd815808f7043dea98bda510c85bc474d046aa90976f7a116e", "obligation_ids": [], "proof_ids": [], "reviewer_id": "<your reviewer id>", "verdict": "accepted", "findings": []}
A verdict of "accepted" with no finding signs the point. A verdict of "refuted" leaves it unsigned, each finding written {"id", "kind": "counterexample", "description"}, naming no obligation. Your findings reach the operator unedited.
```

A point the order does not owe yet, and the commencement the unsigned hanging point holds:

```console
$ uv run gz wp inspect RP-0001-stamp --order RO-0001-import --point TAG-0001-stamp-hook/clear --model sonnet
Order RO-0001-import owes no point TAG-0001-stamp-hook/clear: it owes one at each
tag it hung and each it cleared, and a red witness at each validator, check or
hook tag it cleared and each control its freeze declared (RP-12 rulings 14, 242,
266 and 268). Owed: TAG-0001-stamp-hook/hang.
$ uv run gz wp order commence RO-0001-import --evidence E
Order RO-0001-import has hung tag(s) no inspector has checked:
TAG-0001-stamp-hook/hang. It commences only once each tag hanging carries an
accepted (I) review with no finding, so no work runs on an isolation unchecked
(RP-12 rulings 14 and 243). Mint each point's QAI dispatch with `uv run gz wp
inspect RP-0001-stamp --order RO-0001-import --point <TAG-id>/hang --model <tier>`,
relay its brief, and import the review with `uv run gz wp acceptance
RO-0001-import review --receipt <path>`, then commence. Nothing was written;
correct the call and re-run `uv run gz wp order commence <order-id> --evidence
<text> [--no-isolation <why>]`.
```

## See also

- [`gz wp dispatch`](wp-dispatch.md), which refuses `--role QAI`
- [`gz wp acceptance`](wp-acceptance.md), which imports the inspector's review
- [`gz wp order commence`](wp-order-commence.md), held by an unsigned hanging point
- [`gz wp tag hang`](wp-tag-hang.md) and [`gz wp tag clear`](wp-tag-clear.md), whose events owe the points
