# gz wp order freeze

Freeze an opened order's REQ baseline, seal its package's footprint,
approve the package's alterations due at this freeze and declare the controls the
order restores untagged.

## Usage

```bash
gz wp order freeze <order-id> --baseline REQ-nnnn-<slug>@<rev> --risk-note <text> --review-receipt <id> [--approve-alteration <id>]... [--declare <kind>:<name>]... --evidence <text> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `order-id` | The order to freeze, `RO-/WO-nnnn-<slug>`. Required |
| `--baseline` | A REQ and the revision frozen, `REQ-nnnn-<slug>@<rev>` (repeatable). At least one is required |
| `--risk-note` | The short risk note. Required |
| `--review-receipt` | The reviewer's nine-criteria receipt. Required |
| `--approve-alteration` | An alteration of the package this freeze approves (repeatable). Exactly the planned alterations no earlier order's freeze approved |
| `--declare` | A control the order restores without tagging it, `<kind>:<name>` (repeatable). `<kind>` is `validator`, `check`, `hook`, `skill` or `rule`; each owes a red-witness point |
| `--evidence` | What justifies the freeze. Required |
| `--json` | Output the booked event as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

Books the order's `order_transitioned` to `frozen`
(`docs/governance/harbor-ro12-contractor-kit.md`, RP-12 O2 task 3). The order
moves one step at a time, `opened` then `frozen`, `commenced` and `accepted`;
`closed` is Gate 5 at the order, [`gz wp order close`](wp-order-close.md).

- The freeze carries the risk note, the reviewer's receipt and the baseline. Each
  baseline entry is a REQ at the revision the catalog holds, its edit count: a
  repair order's is a repair REQ held on its own package (RP-12 rulings 2 and 45), a
  work order's a catalog REQ of the outcome its work package declares (requirements
  model § 13.1, W20 and W21). The baseline holds at least one:
  an order frozen on nothing could take no dispatch and reach no acceptance
  (ruling 61).
- A REQ sits in one live order's frozen baseline at a time. A REQ another
  order's freeze holds is refused until that order is stopped or closed (ruling
  53); an accepted order holds it until its Gate 5, so no second order freezes it
  while the first awaits the operator (ruling 82).
- A REQ a proceed holds (ruling 78) is delivered at that revision, so it is never
  frozen again there (ruling 81); new work on it is a REQ that supersedes it,
  written with [`gz wp req new`](wp-req-new.md) (rulings 50 and 83). Only an edit made
  with [`gz catalog edit`](catalog-edit.md) before anything binds the REQ raises its
  revision, so no edit makes a delivered REQ freezable again (REQ-0025).
- Each REQ of the baseline, and the outcome a catalog REQ is in, is read under the ledger's
  write lock against its last booked form (`REQ-0024-catalog-edit-on-record`). The freeze is
  refused, naming the record and each field that differs, when the store holds another form: a
  hand edit, or an edit booked whose store write failed. It is refused too when the record has
  no start on the ledger. Take the step the refusal names: restore the content, finish
  an unwritten edit with `gz catalog edit <id> --resume`, write an approved `specification`
  with `gz catalog approve <OUT-id> --resume`, or book the start. Then run
  `gz validate --catalog`, then freeze again. A start marked unverified that matches the store
  does not refuse.
- The freeze binds each REQ of the baseline (`REQ-0025-catalog-lock-on-binding`). From then on
  no field of it can be edited, nor the `statement`, `modules` or `user_facing` of the outcome
  it is in, and closing the order by any decision unlocks nothing. A repair REQ stays locked,
  and a change to it is a REQ that supersedes it.
<!-- gz-validate-skip: command-shape -->
- Only `gz catalog reopen` unlocks a bound catalog REQ or those outcome fields, once no order
  or package still open holds them (REQ-0025).
- A REQ another REQ in the store supersedes is retired whole (ruling 31), so it is
  never frozen, alone or beside the REQ that supersedes it (ruling 85). The
  refusal names every REQ to freeze instead: each head of its chains, which
  nothing supersedes, since a split gives one REQ two successors (rulings 53 and
  87). An order frozen on a REQ before a later REQ superseded it runs on to its
  Gate 5.
- Until the order commences, its frozen footprint is fenced: a production write
  (`src/`) to a footprint path is refused by the write hook, even with the MX
  hangar open, and by the commit guard, while a write outside it passes; an order
  frozen on an empty seal holds the whole tree (rulings 116, 145 to 147).
- The freeze seals the package's footprint, which a repair package declares and a
  work package reads from its outcome's `modules`: the event records the paths, and from then on `gz wp show` and the acceptance fence read the
  latest order freeze plus the change orders after it, never the store, and a
  change order may no longer drop a path (ruling 56). A repair package must declare a
  footprint that holds, as a package's own freeze requires (RO-14 ruling 24). A
  path the package's own work moved or deleted still holds, as at `gz wp change`,
  so a later order seals it again; once sealed, a missing path the package never
  touched is restored, or a corrected one added with `--module`. A store that
  dropped a sealed path, which only a hand edit can do, is refused at the freeze
  until the path is restored there, so a sealed footprint only grows (ruling 71).
- The freeze approves the package's alterations: exactly those it plans that no
  earlier order's freeze of the package approved, since a repair package never
  freezes itself (ruling 63). Its close still accounts every alteration as a
  configuration change (ruling 62). An alteration planned after the last order's
  freeze waits for another order's freeze.
- The freeze may declare a control the order restores without tagging it, and
  each declared control owes a red-witness (I) point, as each validator, check or
  hook tag the order clears does (RP-12 ruling 266). A control is written
  `<kind>:<name>` and resolved as a tag's surface is: `validator:` a `gz validate`
  scope in its flag's spelling, `check:` a `gz check` step lower-cased with its
  spaces hyphenated, `hook:` a registered hook, booked under its registry's own
  name (`hook:settings:<script>` or `hook:pre-commit:<id>`), `skill:` a canonical
  skill under `.gzkit/skills/`, and `rule:` a canonical rule under `.gzkit/rules/`
  (rulings 112, 123, 268 and 269). Its point is
  `<order-id>/red/<kind>:<name>` (ruling 268). A kind outside the five, a name the
  point grammar does not admit (it starts with a letter or digit and holds only
  letters, digits, `.`, `_`, `:` and `-`), a name no registry holds, or a control
  declared twice is refused.
- The order's package must be initiated and not closed (rulings 2 and 44). A work
  package stays `initiated` while its orders freeze, and one that holds an order
  refuses its own `gz wp freeze` (operator, RP-5, 2026-12-22).

A refusal names what failed, why, and the call to re-run, and writes nothing.

## Examples

Observed on the unit tests' order fixture (`tests/commands/test_wp_order.py`):
repair package `RP-0001-stamp` (initiated, footprint `src/stamp.py`, no
alterations), its repair requirement `REQ-0001-import` at revision 1 and the opened order
`RO-0001-import`:

```console
$ uv run gz wp order freeze RO-0001-import --baseline REQ-0001-import --risk-note 'Touches the hook.' --review-receipt review-01 --evidence 'nine-criteria review'
--baseline 'REQ-0001-import' is not REQ-nnnn-<slug>@<revision>. Nothing was written; correct the
call and re-run `uv run gz wp order freeze <order-id> --baseline
REQ-nnnn-<slug>@<revision> --risk-note <text> --review-receipt <id>
[--approve-alteration <id>] [--declare <kind>:<name>] --evidence <text>`.
$ uv run gz wp order freeze RO-0001-import --baseline REQ-0001-import@2 --risk-note 'Touches the hook.' --review-receipt review-01 --evidence 'nine-criteria review'
REQ-0001-import at revision 2 is not a REQ the catalog holds. Nothing was written; correct
the call and re-run `uv run gz wp order freeze <order-id> --baseline
REQ-nnnn-<slug>@<revision> --risk-note <text> --review-receipt <id>
[--approve-alteration <id>] [--declare <kind>:<name>] --evidence <text>`.
$ uv run gz wp order freeze RO-0001-import --baseline REQ-0001-import@1 --risk-note 'Touches the hook.' --review-receipt review-01 --evidence 'nine-criteria review'
RO-0001-import: opened -> frozen
```

A second order in the package, opened as `RO-0002-matcher`, cannot freeze the
REQ `RO-0001-import` holds, nor freeze on nothing:

```console
$ uv run gz wp order freeze RO-0002-matcher --baseline REQ-0001-import@1 --risk-note 'Touches the matcher.' --review-receipt review-02 --evidence 'nine-criteria review'
REQ-0001-import is in the frozen baseline of live order RO-0001-import; a REQ sits
in one live order's baseline at a time, until that order is stopped or closed
(RP-12 ruling 53); an accepted order holds it until its Gate 5 (ruling 82).
Freeze without it, or split it with a REQ that supersedes it. Nothing was
written; correct the call and re-run `uv run gz wp order freeze <order-id>
--baseline REQ-nnnn-<slug>@<revision> --risk-note <text> --review-receipt <id>
[--approve-alteration <id>] [--declare <kind>:<name>] --evidence <text>`.
$ uv run gz wp order freeze RO-0002-matcher --risk-note 'Touches the matcher.' --review-receipt review-02 --evidence E
Order RO-0002-matcher freezes at least one repair REQ held on RP-0001-stamp; an
order frozen on nothing takes no dispatch and reaches no acceptance (RP-12
ruling 61). Write one with `uv run gz wp req new`, then freeze on it. Nothing
was written; correct the call and re-run `uv run gz wp order freeze <order-id>
--baseline REQ-nnnn-<slug>@<revision> --risk-note <text> --review-receipt <id>
[--approve-alteration <id>] [--declare <kind>:<name>] --evidence <text>`.
```

With `RP-0001-stamp`'s footprint emptied, an order in a repair package that
declares no footprint cannot seal one:

```console
$ uv run gz wp order freeze RO-0001-import --baseline REQ-0001-import@1 --risk-note None. --review-receipt review-01 --evidence 'nine-criteria review'
Repair package RP-0001-stamp declares no footprint. A repair package carries a
valid footprint, as a brief carries Allowed Paths (RO-14 ruling 24). Add one
with `uv run gz wp change RP-0001-stamp --rung change_order --attestor g0
--operator-text <words> --change <text> --superseded <text> --work-stopped
--module <path>`, then freeze again. An order's freeze seals it (RP-12 ruling
56). Nothing was written; correct the call and re-run `uv run gz wp order freeze
<order-id> --baseline REQ-nnnn-<slug>@<revision> --risk-note <text> --review-receipt <id>
[--approve-alteration <id>] [--declare <kind>:<name>] --evidence <text>`.
```

With `REQ-0001-import` split, `REQ-0002-matcher` and `REQ-0003-other` each written with `--supersedes REQ-0001-import`,
the order never freezes the REQ they replaced, and the refusal names both:

```console
$ uv run gz wp order freeze RO-0001-import --baseline REQ-0001-import@1 --risk-note 'Touches the hook.' --review-receipt review-01 --evidence 'nine-criteria review'
REQ-0001-import is superseded by REQ-0002-matcher and REQ-0003-other, so it is retired whole (RP-12 ruling 31)
and no order freezes it (ruling 85). Freeze REQ-0002-matcher or REQ-0003-other instead (ruling 87).
Nothing was written; correct the call and re-run `uv run gz wp order freeze
<order-id> --baseline REQ-nnnn-<slug>@<revision> --risk-note <text> --review-receipt <id>
[--approve-alteration <id>] [--declare <kind>:<name>] --evidence <text>`.
```

Once the footprint is sealed, a change order cannot drop a path:

```console
$ uv run gz wp change RP-0001-stamp --rung change_order --attestor g0 --operator-text "narrow it" --change "Narrow it." --superseded src/stamp.py --work-stopped --drop-module src/stamp.py
RP-0001-stamp's footprint is sealed by an order's freeze (RP-12 ruling 56), and a
sealed footprint only grows, so a dropped path cannot hide what was allowed. Add
what is missing with `--module`.
```

A package that plans an alteration, here `ALT-1` of `RP-0001-stamp`, has it
approved at the first order's freeze:

```console
$ uv run gz wp order freeze RO-0001-import --baseline REQ-0001-import@1 --risk-note 'Touches the hook.' --review-receipt review-01 --evidence E
Order RO-0001-import's freeze approves each alteration of RP-0001-stamp that no
earlier order's freeze approved: ['ALT-1'] are due, [] were approved (RP-12
ruling 63). Nothing was written; correct the call and re-run `uv run gz wp order
freeze <order-id> --baseline REQ-nnnn-<slug>@<revision> --risk-note <text>
--review-receipt <id> [--approve-alteration <id>] [--declare <kind>:<name>]
--evidence <text>`.
$ uv run gz wp order freeze RO-0001-import --baseline REQ-0001-import@1 --risk-note 'Touches the hook.' --review-receipt review-01 --approve-alteration ALT-1 --evidence E
RO-0001-import: opened -> frozen
```

The freeze declares the controls the order restores untagged. A name no registry
holds and a kind outside the five are refused:

```console
$ uv run gz wp order freeze RO-0001-import --baseline REQ-0001-import@1 --risk-note 'Touches the hook.' --review-receipt review-01 --declare rule:no-such-rule --evidence 'nine-criteria review'
--declare 'rule:no-such-rule' names no rule the project holds; a declared
control resolves against the registry that holds its kind, as a tag's surface
does (RP-12 rulings 112, 123 and 268). Nothing was written; correct the call and
re-run `uv run gz wp order freeze <order-id> --baseline REQ-nnnn-<slug>@<revision>
--risk-note <text> --review-receipt <id> [--approve-alteration <id>] [--declare
<kind>:<name>] --evidence <text>`.
$ uv run gz wp order freeze RO-0001-import --baseline REQ-0001-import@1 --risk-note 'Touches the hook.' --review-receipt review-01 --declare path:src/stamp.py --evidence 'nine-criteria review'
--declare 'path:src/stamp.py' is not <kind>:<name>, <kind> one of validator,
check, hook, skill, rule (RP-12 rulings 268 and 269). Nothing was written;
correct the call and re-run `uv run gz wp order freeze <order-id> --baseline
REQ-nnnn-<slug>@<revision> --risk-note <text> --review-receipt <id>
[--approve-alteration <id>] [--declare <kind>:<name>] --evidence <text>`.
$ uv run gz wp order freeze RO-0001-import --baseline REQ-0001-import@1 --risk-note 'Touches the hook.' --review-receipt review-01 --declare validator:hexagon-tests --evidence 'nine-criteria review'
RO-0001-import: opened -> frozen
```

The freeze it booked, read from the fixture's ledger:

```json
{"schema":"gzkit.ledger.v1","event":"order_transitioned","id":"RO-0001-import","ts":"2026-12-01T22:58:25.175421+00:00","review_receipt":"review-01","to_state":"frozen","approved_alterations":[],"risk_note":"Touches the hook.","from_state":"opened","evidence":"nine-criteria review","work_package":"RP-0001-stamp","carried":[],"modules":["src/stamp.py"],"declared_controls":[{"control":"validator:hexagon-tests","kind":"validator","surface_name":"hexagon_tests"}],"baseline":[{"req":"REQ-0001-import","revision":1}],"order":"RO-0001-import"}
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Frozen |
| 1 | The order, or its work package, is not in the store |
| 2 | Usage error |
| 3 | The freeze is refused: a booked order has lost its record, an empty baseline or a baseline entry, the lifecycle, the order's block, the package's state or footprint, a store that dropped a sealed path, a REQ another live order holds or a proceed holds, a superseded REQ, a REQ or its outcome in another form than its last booked one or with no start on the ledger, approvals other than the alterations due, or a declared control of no ruled kind, unresolved or declared twice; nothing written |

## See also

[`gz wp order commence`](wp-order-commence.md), [`gz wp order new`](wp-order-new.md),
[`gz wp order show`](wp-order-show.md), [`gz wp req new`](wp-req-new.md),
[`gz wp change`](wp-change.md)
