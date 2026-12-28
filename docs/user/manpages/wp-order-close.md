# gz wp order close

Close an order through Gate 5 at the order, on the operator's own words.

## Usage

```bash
gz wp order close <order-id> --decision <proceed|redirect|pause|terminate> --attestor g0 --attestation-text <words> --evidence <text> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `order-id` | The order, `RO-/WO-nnnn-<slug>`. Required |
| `--decision` | The Gate 5 decision: `proceed`, `redirect`, `pause` or `terminate`. Required |
| `--attestor` | Who attests, `g0`. Required |
| `--attestation-text` | The operator's verbatim Gate 5 words. Required |
| `--evidence` | What justifies the close. Required |
| `--residual-risk` | The residual risk; a `proceed` carries it, and only a `proceed` |
| `--superseded-by` | The order that supersedes this one, `RO-/WO-nnnn-<slug>`; a `redirect` carries it, and only a `redirect` |
| `--revisit-condition` | When the order is revisited; a `pause` carries it, and only a `pause` |
| `--landed` | A landed commit's full id, for a `proceed` from `opened` on landed work. Repeatable |
| `--req` | A repair REQ the landed commits satisfy, `REQ-nnnn-<slug>@<revision>`; a landed close names at least one. Repeatable |
| `--json` | Output the booked event as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

Books the order's `order_transitioned` to `closed`: Gate 5 at the order
(`docs/governance/harbor-ro12-contractor-kit.md`, RP-12 rulings 30 and 73 to 77).
The event carries the decision, the attestor, the operator's verbatim words and the
evidence, and the one field the decision names (ruling 73):

- `proceed` carries `--residual-risk`: the order is delivered, and each repair REQ
  its freeze froze holds at that revision, which
  [`gz wp order show`](wp-order-show.md) and the repair package's close name
  (rulings 30 and 78). A catalog REQ's proofs counting toward its outcome's
  `validated` lands with RP-14, when orders sit on work packages. An order a
  stopping exit excused at acceptance delivered nothing, so its `proceed` is
  refused unless its acceptance read ready when it was accepted: the readiness
  [`gz wp order accept`](wp-order-accept.md) booked on the `accepted` move, never
  one earned afterwards. The order writer itself holds this, and an accepted move
  that booked no readiness reads not ready (rulings 80 and 84). A `proceed` is
  refused, too, when a REQ its freeze froze already holds at that revision
  through another order's `proceed`, which a stopped order's REQ refrozen by a
  later order can reach: no REQ holds twice (ruling 82).
- `redirect` carries `--superseded-by`, an order of the same package already opened
  with [`gz wp order new`](wp-order-new.md) and not yet frozen (ruling 75). Rework
  freezes this order's REQ again in that order; a remodel freezes a new REQ carrying
  `supersedes`. The REQ's fix-cycle count follows it (ruling 72).
- `pause` carries `--revisit-condition`: the order is deferred until it holds.
- `terminate` carries nothing more: the order is withdrawn, never delivered, and its
  REQs return to the package unbound.

A decision refuses another decision's field. The order closes from `accepted`,
after its final inspection, or from `opened` as a `terminate` alone: an order never
frozen holds no REQ (ruling 74), save by the landed close below. A frozen or commenced order is accepted first; a
run stopped by a `reopen` or `terminate` exit reaches `accepted` excused of its
proof through [`gz wp order accept`](wp-order-accept.md). A closed order moves no
further and holds the production-write fence no longer (ruling 58). Its Gate 5
ends its hold on its baseline: until then an accepted order still holds it (rulings
53 and 82). After a `redirect`, `pause` or `terminate` a later order may freeze
its REQs again; after a `proceed` they hold at the revision it froze, so a later
order does not freeze them there, and new work on them is a REQ that supersedes
them (rulings 78, 81 and 83).

Gate 5 is the operator's act, so a call the dispatch stamp marks as a subagent's
is refused (ruling 77). A booked order that lost its record refuses the close
(ruling 70), an order held by a stop, its own or one whose reach covers it, does not move
(rulings 59 and 210), and the
repair package must be initiated and not closed (rulings 2 and 44).

A tag the order's acceptance carried (rulings 171 and 184, [`gz wp order
accept`](wp-order-accept.md)) holds Gate 5 to a `pause` while it hangs: every
other decision is refused, naming each carried tag and its line, since the surface
is still isolated (ruling 171, on ruling 30's pause). An accepted order cannot
clear the tag, so a carry always closes as a `pause`. The paused order then clears
it: its tag clearance, a `Restoration` dispatch on it and the subagent's clear are
admitted for the tags its acceptance carried, and no others (ruling 187, [`gz wp
tag authorize`](wp-tag-authorize.md), [`gz wp tag clear`](wp-tag-clear.md)). The
repair package's close stays refused over the tag until that clear (refusal 6,
[`gz wp close`](wp-close.md)).

The order closes on its final inspection: every decision but a `pause` is refused until
an accepted (I) review with no finding signs `<order-id>/final`, owed once every other point
the order owes is signed and minted with [`gz wp inspect`](wp-inspect.md) once the order is
accepted (rulings 14, 271 and 273). A `pause` closes without it, since a carried tag may
still hang, and an order never frozen owes none.

An opened order that was never frozen also closes as a `proceed` on work that landed
before it existed (REQ-0010-landed-close-on-final-point, GHI #1441): `--landed`
names each commit by its full id and `--req` each repair REQ the commits satisfy, at
its revision. The close event records exactly those commits and REQs, and those REQs
then hold in the package at those revisions as a `proceed`'s frozen baseline does
(REQ-0006-landed-close-credit-two): the package's close records them among its held
REQs, and no later order freezes or closes on them there. It waits on the
order's own final point, `<order-id>/final`, minted on the opened order with those
commits and REQs and signed by an accepted inspection with no finding; the close names
exactly what the point read, or is refused naming the point. Each commit is one
`git merge-base --is-ancestor` admits as an ancestor of the repository's `main`,
committed before the order was opened, named once, and named by no other order's
landed close. Each REQ is a repair REQ held on the order's package, at its current
revision, not superseded, not already held through a `proceed`, and in no other live
order's frozen baseline. A landed close proceeds from `opened` only: `--landed` with
another decision, or on a frozen, commenced or accepted order, is refused. An order
whose landed final point is recorded is never frozen, and still closes as a
`terminate`. A git that cannot be read refuses the close.

A landed close reads each REQ it names under the ledger's write lock against its last booked
form (`REQ-0024-catalog-edit-on-record`). It is refused, naming the REQ and each field that
differs, when the store holds another form: a hand edit, or an edit booked whose store write
failed. It is refused too when the REQ has no start on the ledger, naming `gz wp req
record-start`. Take the step the refusal names, run `gz validate --catalog`, then close again.
A start marked unverified that matches the store does not refuse.

A landed close binds each REQ it names (`REQ-0025-catalog-lock-on-binding`): from then on no
field of it can be edited. Each is a repair REQ, so it stays locked, and a change to it is a REQ
that supersedes it. What an order's own freeze bound stays locked after the close, whatever the
decision.

A refusal names what failed, why, and the call to re-run, and books nothing.

## Examples

Observed in a scratch project holding repair package `RP-0001-stamp` (initiated),
with `RO-0001-import` frozen on `REQ-0001-import@1` and commenced, and `RO-0002-spare` opened by
mistake:

```console
$ uv run gz wp order close RO-0001-import --decision proceed --attestor g0 --attestation-text 'the import holds' --residual-risk none --evidence 'gate 5'
Order RO-0001-import cannot move from commenced to 'closed'; the lifecycle
allows accepted from here. An order closes from accepted, or from opened as a
terminate (RP-12 ruling 74) or as a proceed on landed commits
(REQ-0010-landed-close-on-final-point). Nothing was written; correct the call
and re-run `uv run gz wp order close <order-id> --decision
<proceed|redirect|pause|terminate> --attestor g0 --attestation-text <words>
--evidence <text> [--residual-risk <text> | --superseded-by <order-id> |
--revisit-condition <text>] [--landed <sha> --req REQ-nnnn-<slug>@<revision>]`.
$ uv run gz wp order close RO-0002-spare --decision proceed --attestor g0 --attestation-text 'keep it' --residual-risk none --evidence 'gate 5'
Order RO-0002-spare was never frozen and holds no REQ, so it closes only as
terminate, or as proceed on landed commits with --landed and --req once its own
final point is signed for them; a frozen order closes once it is accepted (RP-12
ruling 74; REQ-0010-landed-close-on-final-point). Nothing was written; correct
the call and re-run `uv run gz wp order close <order-id> --decision
<proceed|redirect|pause|terminate> --attestor g0 --attestation-text <words>
--evidence <text> [--residual-risk <text> | --superseded-by <order-id> |
--revisit-condition <text>] [--landed <sha> --req REQ-nnnn-<slug>@<revision>]`.
$ uv run gz wp order close RO-0002-spare --decision terminate --attestor g0 --attestation-text 'withdraw the spare order' --evidence 'opened by mistake'
RO-0002-spare: opened -> closed
```

Once `RO-0001-import` was stopped by a `terminate` exit and accepted, a `proceed`,
then the same `terminate` from a subagent's call and from the main session:

```console
$ uv run gz wp order close RO-0001-import --decision proceed --attestor g0 --attestation-text 'it holds' --residual-risk none --evidence 'gate 5'
RO-0001-import took a stopping exit and its acceptance did not read ready, so it
delivered nothing to proceed with, and a proceed would hold its REQs (RP-12
rulings 78, 80 and 84). Close it as `redirect`, `pause` or `terminate`. Nothing
was written; correct the call and re-run `uv run gz wp order close <order-id>
--decision <proceed|redirect|pause|terminate> --attestor g0 --attestation-text
<words> --evidence <text> [--residual-risk <text> | --superseded-by <order-id> |
--revisit-condition <text>] [--landed <sha> --req REQ-nnnn-<slug>@<revision>]`.
$ uv run gz wp order close RO-0001-import --decision terminate --attestor g0 --attestation-text 'stop it' --evidence 'gate 5'
Gate 5 is refused from a subagent's call: it is the operator's act, recorded on
the operator's own words (RP-12 ruling 77, AGENTS.md § Attestation). Run it from
the main session.
$ uv run gz wp order close RO-0001-import --decision terminate --attestor g0 --attestation-text 'the stop stands' --evidence 'gate 5'
RO-0001-import: accepted -> closed
```

The acceptance that booked it not ready, and the close, read from the scratch
ledger:

```json
{"schema":"gzkit.ledger.v1","event":"order_transitioned","id":"RO-0001-import","ts":"2026-11-08T10:00:25.218015+00:00","work_package":"RP-0001-stamp","from_state":"commenced","baseline":[],"to_state":"accepted","modules":[],"order":"RO-0001-import","acceptance_ready":false,"approved_alterations":[],"evidence":"stopped"}
{"schema":"gzkit.ledger.v1","event":"order_transitioned","id":"RO-0001-import","ts":"2026-11-08T10:00:25.236618+00:00","work_package":"RP-0001-stamp","from_state":"accepted","decision":"terminate","baseline":[],"to_state":"closed","attestor":"g0","modules":[],"order":"RO-0001-import","approved_alterations":[],"attestation_text":"the stop stands","evidence":"gate 5"}
```

Captured in-process from the acceptance wiring fixture
(`tests/commands/test_wp_order_acceptance.py`), `RO-0001-import` stopped by a
`terminate` exit and accepted with `TAG-0001-stamp` hung and carried on the open
`due-by-event` line `DSC-0001-carry` ([`gz wp order accept`](wp-order-accept.md)),
the tag still hung (line breaks added to the refusal):

```console
$ uv run gz wp order close RO-0001-import --decision terminate --attestor g0 --attestation-text ruled --evidence e
Order RO-0001-import's acceptance carried tag(s) that still hang: TAG-0001-stamp
(carried by DSC-0001-carry). While a carried tag hangs, Gate 5 takes a pause
alone, since the surface is still isolated (RP-12 ruling 171, on ruling 30's
pause). Close it as `pause` with --revisit-condition; the paused order's
Restoration dispatch then clears the tag (ruling 187). Nothing was written;
correct the call and re-run `uv run gz wp order close <order-id> --decision
<proceed|redirect|pause|terminate> --attestor g0 --attestation-text <words>
--evidence <text> [--residual-risk <text> | --superseded-by <order-id> |
--revisit-condition <text>] [--landed <sha> --req REQ-nnnn-<slug>@<revision>]`.
$ uv run gz wp order close RO-0001-import --decision pause --revisit-condition "O9's carry" --attestor g0 --attestation-text ruled --evidence e
RO-0001-import: accepted -> closed
```

On the unit tests' accepted order (`tests/commands/test_wp_order_acceptance.py`), a
`proceed` before the final inspection, then the final point minted:

```console
$ uv run gz wp order close RO-0001-import --decision proceed --attestor g0 --attestation-text 'the import holds' --residual-risk none --evidence 'gate 5'
Order RO-0001-import closes on its final inspection, and RO-0001-import/final
carries no accepted inspection with no finding after the order's last tag hung
or cleared (RP-12 rulings 14, 271, 273 and 281). Once every other point the
order owes is signed, mint its QAI dispatch with `uv run gz wp inspect
RP-0001-stamp --order RO-0001-import --point RO-0001-import/final --model
<tier>`, relay its brief, and import the review with `uv run gz wp acceptance
RO-0001-import review --receipt <path>`; a pause alone closes without it.
Nothing was written; correct the call and re-run `uv run gz wp order close
<order-id> --decision <proceed|redirect|pause|terminate> --attestor g0
--attestation-text <words> --evidence <text> [--residual-risk <text> |
--superseded-by <order-id> | --revisit-condition <text>] [--landed <sha> --req
REQ-nnnn-<slug>@<revision>]`.
$ uv run gz wp inspect RP-0001-stamp --order RO-0001-import --point RO-0001-import/final --model sonnet
Minted QAI dispatch D-cd4ff454814c09f4 on point RO-0001-import/final of order
RO-0001-import, for
/private/var/folders/7y/cvcpqqnj2_52yy4wl780kmqc0000gn/T/tmpsmyx8oz1.
Relay this brief to the inspector unaltered:
```

Captured in-process from the landed-close fixture
(`tests/test_order_ledger_landed.py`), `RO-0001-import` opened in a repository whose
`main` holds commit `24199fcc…` and whose branch `side` holds `ec9f8cab…`, both
committed before the opening: the close before the final point, the point then minted
for `24199fcc…` against `REQ-0001-stamp@1` and signed, a commit off `main`, and the
close:

```console
$ uv run gz wp order close RO-0001-import --decision proceed --attestor g0 --attestation-text 'the landed work holds' --residual-risk none --evidence 'gate 5' --landed 24199fcca57f556f5c697acc60e69e1c73be67ec --req REQ-0001-stamp@1
Order RO-0001-import's landed close waits on its own final point,
RO-0001-import/final, which is absent: an accepted inspection with no finding
must read exactly the commits against exactly the REQs the close names
(REQ-0010-landed-close-on-final-point). Mint it with `uv run gz wp inspect
RP-0001-stamp --order RO-0001-import --point RO-0001-import/final --landed <sha>
--req REQ-nnnn-<slug>@<revision> --model <tier>`, relay its brief, and import
the review with `uv run gz wp acceptance RO-0001-import review --receipt
<path>`. Nothing was written; correct the call and re-run `uv run gz wp order
close <order-id> --decision <proceed|redirect|pause|terminate> --attestor g0
--attestation-text <words> --evidence <text> [--residual-risk <text> |
--superseded-by <order-id> | --revisit-condition <text>] [--landed <sha> --req
REQ-nnnn-<slug>@<revision>]`.
$ uv run gz wp order close RO-0001-import --decision proceed --attestor g0 --attestation-text 'the landed work holds' --residual-risk none --evidence 'gate 5' --landed ec9f8cab98cccdfc36a0061e2134ce30a3fdc76e --req REQ-0001-stamp@1
--landed ec9f8cab98cccdfc36a0061e2134ce30a3fdc76e is not an ancestor of main
(`git merge-base --is-ancestor`), so it has not landed
(REQ-0010-landed-close-on-final-point). Nothing was written; correct the call
and re-run `uv run gz wp order close <order-id> --decision
<proceed|redirect|pause|terminate> --attestor g0 --attestation-text <words>
--evidence <text> [--residual-risk <text> | --superseded-by <order-id> |
--revisit-condition <text>] [--landed <sha> --req REQ-nnnn-<slug>@<revision>]`.
$ uv run gz wp order close RO-0001-import --decision proceed --attestor g0 --attestation-text 'the landed work holds' --residual-risk none --evidence 'gate 5' --landed 24199fcca57f556f5c697acc60e69e1c73be67ec --req REQ-0001-stamp@1
RO-0001-import: opened -> closed
```

The close, read from the fixture's ledger (keys as the writer books them):

```json
{"order":"RO-0001-import","work_package":"RP-0001-stamp","from_state":"opened","to_state":"closed","decision":"proceed","attestor":"g0","attestation_text":"the landed work holds","residual_risk":"none","evidence":"gate 5","landed_commits":["24199fcca57f556f5c697acc60e69e1c73be67ec"],"landed_reqs":[{"req":"REQ-0001-stamp","revision":1}],"baseline":[],"modules":[],"approved_alterations":[],"declared_controls":[],"carried":[]}
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Closed |
| 1 | The order is not in the store |
| 2 | Usage error |
| 3 | The close is refused: a subagent's call, a booked order that lost its record, the lifecycle, the order's block, the package's state, a proceed on an order that delivered nothing or on a REQ another proceed holds, missing words or decision, a decision's field missing or another's given, a redirect's successor, any decision but pause while a carried tag hangs, or any decision but pause before the final point is signed; a landed close off `proceed` or `opened`, its final point absent, unsigned or signed for other commits or REQs, a commit off `main`, committed at or after the opening, given twice or named by another landed close, no `--req` or a REQ another package holds, not current, superseded, held or in another live baseline, a REQ in another form than its last booked one or with no start on the ledger, or a git that cannot be read; nothing booked |

## See also

[`gz wp order accept`](wp-order-accept.md), [`gz wp order new`](wp-order-new.md),
[`gz wp order show`](wp-order-show.md), [`gz wp close`](wp-close.md)
