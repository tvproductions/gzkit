# gz wp unblock

Record a stop's resolution: one answer from the closed list its trigger allows, the
resolver's mark and the evidence the answer cites (RP-12 ruling 13). The answer that
clears the stop lifts the block on the work package, or on the order. `--lift` records
the operator's lift of any stop without a resolution (rulings 222 and 223).

## Usage

```bash
gz wp unblock <WP-id> [--order <order-id>] [--answer <answer>] [--attestor <who> --operator-text <words>] [--commit <sha>] [--entry <ENT-id>]... [--tag <TAG-id>]... [--departure <id>] [--review <review-id>] [--exit <exit>] [--req <REQ>] [OPTIONS]
gz wp unblock <WP-id> [--order <order-id>] --lift --attestor <who> --operator-text <words>
```

## Options

| Flag | Description |
|------|-------------|
| `WP-id` | The work package's id. Required |
| `--answer` | The answer, one of the ten below that the stop's trigger allows. Defaults to `operator-ruling` on the operator's decision owed alone |
| `--lift` | The operator's lift of the stop, without a resolution. Takes `--attestor` and `--operator-text` alone; refused beside `--answer`, an exit or any evidence flag |
| `--operator-text` | The operator's words, verbatim. Required with `--attestor` on an answer whose resolver is the operator and on the lift; refused on the coordinator's |
| `--attestor` | Who ruled, the operator, never defaulted. Required with `--operator-text` on the operator's answers and on the lift |
| `--commit` | `pen-and-ink`: the commit that amends the procedure, any form git resolves; the full id is recorded |
| `--entry` | `rework-done`: a maintenance record entry booked on the stopped order since the remedy was authorized. Repeatable |
| `--tag` | `tag-corrected`: a tag issued on the stopped surface with a tag-out event since the remedy was authorized. Repeatable |
| `--departure` | `accepted-departure`: a waiver of the package recorded through `gz wp change --rung departure --stop <booking>`, naming this stop by its booking (RP-12 ruling 232) |
| `--review` | `buy-back`: the accepted (I) review that buys back, the re-inspection of the point the refuted review left unsigned, by its id (RP-12 rulings 253 and 254) |
| `--exit` | `reopen`, `departure`, `hold` or `terminate`. The operator's ruling on the operator's decision owed alone; required at the bound |
| `--req` | The REQ a `reopen` or `departure` exit names, from the frozen baseline |
| `--order` | The order, `RO-/WO-nnnn-<slug>`, one of the package's; its stop alone is answered |
| `--json` | Output as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

The verb books one `work_package_unblocked` event, the resolver's answer on the stop
standing on the run it names: its order, or with none its package (RP-12 ruling 59).
The stop's trigger (`gz wp block --trigger`) fixes the answers it takes and its
resolver, and the answer fixes the evidence it cites:

| Trigger | Answers, in order | Resolver | Evidence |
|---------|-------------------|----------|----------|
| `unclear-procedure` | `pen-and-ink` or `escalate`; once escalated, `pen-and-ink` or `change-order` | coordinator; the operator once escalated | `--commit`; a change order naming the stop (`gz wp change --stop`) |
| `rework` | `remedy-authorized`, then `rework-done` | coordinator | none, then `--entry` |
| `tag-discrepancy` | `remedy-authorized`, then `tag-corrected` | coordinator | none, then `--tag` |
| `surveillance-hold` | `surveillance-resolved`, refused until O8 | coordinator | built at O8 |
| `out-of-specification` | `change-order` or `accepted-departure` | operator | a change order naming the stop (`gz wp change --stop`), or `--departure` |
| `destructive` | `operator-ruling` | operator | none |
| `scope-change` | `change-order` | operator | a change order naming the stop (`gz wp change --stop`) |
| `inspector-deficiency` | `buy-back`; once a re-inspection's `stop` escalates it, `pen-and-ink` for an unclear procedure or `change-order` for a change of scope, which hands it back for the `buy-back` | inspector; the operator once escalated | the import of a refuted (I) review (RP-12 rulings 252 and 258) |
| `operator-decision` | `operator-ruling` | operator | none; an exit at the bound |

The resolver is the stop's own, read from its trigger, never typed (rulings 12, 13
and 207). The operator's answers carry `--operator-text` and `--attestor`, both
non-blank, and a call stamped as a subagent's is refused on a stop the operator
resolves before the answer's other refusals (rulings 17, 32 and 225).
The coordinator's carry neither: their mark is the id of the MX session that
`.gzkit/mx.json` holds open, read from the marker, and they are refused with no
session open and on a call stamped as a subagent's (ruling 214). The event stores
the operator's words and who ruled under `ruling` and `operator`, the names rows
booked before RP-12 O5 task 4 carry. A block booked
before RP-12 ruling 206 reads as the operator's decision owed, so it takes the
operator's ruling with no `--answer`.

Two answers clear nothing (rulings 215 and 216). `escalate`, the coordinator's, is
given once on an unclear procedure and hands the stop to the operator, who then
answers with the pen-and-ink change or a change order on their words; the
coordinator no longer answers it. `remedy-authorized` is given once on rework or a
tag discrepancy and admits that remedy's acts alone (ruling 218): under rework, a
performer's dispatch on the stopped order, its entries, and production writes inside
the order's sealed footprint, by the write hook and the commit guard both; under a tag
discrepancy, a `Restoration` dispatch on an order tagged on the stopped surface and
the clear of a tag on that surface, which reuses the clearance already authorized.
Every other act stays held, the coordinator's clearance, the order's lifecycle moves
and every other order's acts among them. An order that took a `reopen` or
`terminate` exit takes no further repair, so a rework remedy authorized on it admits
none of these: its dispatch, its entries and its writes stay held, and the fence
holds its tree (ruling 219). A clear that finds the tag out of position again under
the remedy is refused and books nothing; the standing stop and its remedy still hold
the surface (ruling 220). `rework-done` or `tag-corrected` then clears the stop on
the evidence booked since the authorization.

Every answer's evidence is resolved by the ledger, and a pen-and-ink change's commit
by git (ruling 217): it must exist, be an ancestor of `HEAD`, be committed after the
stop was booked, and touch a file outside `src/`, a procedure and not product code;
a merge commit's paths are those it brings to its first parent. A git that cannot
read the repository (not a repository, dubious ownership, a corrupt object) refuses
the answer with git's own cause, never as a commit that does not exist (ruling 193).
Git dates a commit to the second, so a commit made in the second the stop was booked
reads as not after it. A change order is read from the package's `work_package_changed`
rows since the stop, never typed. Evidence flags an answer does not cite are refused.

The exits belong to the operator's ruling on the operator's decision owed, the
fix-cycle bound escalated (RO-14 ruling 12); every other answer refuses `--exit` and
`--req`. There, a block with no subject newly at the bound clears on the ruling
alone, and an exit is refused unless a held subject is open to one. A block with one
names one exit, and no exit opens a further repair cycle:

| Exit | Meaning |
|------|---------|
| `reopen` | The REQ at the bound changes through a reopening, which takes a new package. Usable once per requirement, across packages. The package takes no further repair. The exit reports an act on record since the block and performs none (REQ-0026): for a catalog REQ, a [`gz catalog reopen`](catalog-reopen.md) naming it; for a repair REQ, which has no outcome to reopen, a REQ written with [`gz wp req new --supersedes`](wp-req-new.md) that supersedes it, once the store holds it in its last booked form. One started before the block counts where its store write had failed and `--resume` finished it since: the block records which were unwritten. Without one the exit is refused, naming the verb. The new work is a REQ that supersedes this one (RP-12 rulings 83 and 89): [`gz catalog edit`](catalog-edit.md) only clarifies a REQ, and the revision it raises gives no clean count of fix cycles (REQ-0024) |
| `departure` | A bounded claim on the REQ at the bound, a waiver recorded through `gz wp change --rung departure` since the block. The package carries on; the REQ takes no further repair |
| `hold` | The block clears; the subjects at the bound take no further repair, other subjects continue, and a held subject stays open to a later exit |
| `terminate` | The package takes no further repair and closes through Gate 5: a work package by `gz wp close --decision terminate`; with `--order`, the order stops and closes by `gz wp order close --decision terminate`, its repair package closing with no decision of its own once its orders have (RP-12 ruling 76) |

With `--order` the answer is the order's stop's (RP-12 ruling 59), read against the
order's last block, and an exit there settles the order's subjects: a `reopen` or
`terminate` stops the order, not its package, whose other orders carry on. A repair
package's run is its orders' (ruling 44), so its unblock names the order, and one
that does not is refused with exit 3. The text output names the answer and, when the
answer cleared nothing, the stop still standing and its next answer. `--json` reports
the event and `blocked` for the run answered: true while its own stop still stands
or another stop's reach covers it (RP-12 ruling 210). `gz wp show` and `gz wp runs`
read a lift's row as `lifted`, never as a resolution (ruling 222).

An order Gate 5 paused with a carried tag still hung takes one block, the
tag discrepancy an out-of-position find books on its clear (RP-12 ruling 188). It
takes no exit, and any exit is refused with exit 3: a stop on a closed order stops
nothing (ruling 199). Its remedy lets a `Restoration` dispatch clear the tag in
position, and the clear is the tag correction's evidence.

After a `reopen` exit the REQ stays at its limit, and one that supersedes it starts clean.
A requirement that reaches the bound again after a reopening has only `departure`,
`hold` and `terminate`.

The operator may lift any standing stop without a resolution, whatever its trigger
or its named resolver, the commander's override (RP-12 rulings 222 and 223):
`--lift` on `--attestor` and the operator's words verbatim in `--operator-text`,
failing closed when either is blank and refused on a call stamped as a subagent's
before the unblock's other refusals, a run with no stop among them.
It carries no answer, exit or evidence, and is refused beside `--answer`, `--exit`,
`--req` or any evidence flag. The event carries the lift mark, `lift: true`, in
place of an answer, so a reader tells a stop lifted from a stop resolved. The lift
ends the stop it stands on, an escalated or remedied one among them, and a rework
stop on an order a stopping exit stopped, which no answer can clear (ruling 219).
The lift lifts the stop alone: an order a `reopen` or `terminate` exit stopped still
takes no further repair. The marker is never read for a lift.

## Examples

Observed through the CLI on the unit tests' commenced-order fixture
(`tests/commands/test_wp_order_run.py`), `RO-0001-import` of the repair package
`RP-0001-stamp`, with an MX session `mx-20261128-demo` open and an `Implementer`
dispatched on the order. A rework stop is authorized, then cleared on the entry the
performer booked from its stamped call:

```console
$ uv run gz wp block RP-0001-stamp --order RO-0001-import --trigger rework --reason "The import regressed." --next-action "Authorize the rework."
Blocked order RO-0001-import of RP-0001-stamp on the coordinator: Authorize the
rework.
  trigger: rework, holding the order
  ...
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --operator-text "go on" --attestor g0
The rework stop is answered from the closed list: remedy-authorized (RP-12
ruling 13). Name the answer: `uv run gz wp unblock RP-0001-stamp --order
RO-0001-import --answer remedy-authorized`.
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer remedy-authorized
Answered order RO-0001-import of RP-0001-stamp: remedy-authorized; the rework stop
still stands, its next answer rework-done.
$ uv run gz wp entry book --dispatch D-1d0c92660d943f39 --slug stamp-import --description "The import is restored." --before fails --after passes --witness "uv run -m unittest tests.test_stamp"
Booked ENT-0001-stamp-import on RO-0001-import by D-1d0c92660d943f39.
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer rework-done --entry ENT-0001-stamp-import
Unblocked order RO-0001-import of RP-0001-stamp: rework-done.
```

In the same fixture made a git repository, its first commit made before the stop and
each amendment committed a minute ahead (`GIT_COMMITTER_DATE`), an unclear procedure
takes the commit that amends it. A second unclear procedure is escalated, and the
operator's words then answer it:

```console
$ uv run gz wp block RP-0001-stamp --order RO-0001-import --trigger unclear-procedure --reason "Step 3 names no witness." --next-action "Amend the procedure."
Blocked order RO-0001-import of RP-0001-stamp on the coordinator: Amend the
procedure.
  trigger: unclear-procedure, holding the order
  ...
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer pen-and-ink --commit d0e0fa312
Commit d0e0fa312ef2525cb08b532e3c3554e3e79c0410 was committed at
2026-11-28T18:26:04-06:00, not after the stop was booked at
2026-11-29T00:26:04.275778+00:00, so it cannot be the amendment the stop asked
for (RP-12 ruling 217). Commit the amendment, then cite it.
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer pen-and-ink --commit 7f16989c8
Unblocked order RO-0001-import of RP-0001-stamp: pen-and-ink.
$ uv run gz wp block RP-0001-stamp --order RO-0001-import --trigger unclear-procedure --reason "Step 4 contradicts step 2." --next-action "Rule on the order of steps."
Blocked order RO-0001-import of RP-0001-stamp on the coordinator: Rule on the order
of steps.
  trigger: unclear-procedure, holding the order
  ...
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer escalate
Answered order RO-0001-import of RP-0001-stamp: escalate; the unclear-procedure
stop still stands, its next answer pen-and-ink, change-order.
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer pen-and-ink --commit 55b72e3d5
The pen-and-ink answer on the unclear-procedure stop is the operator's act: it
carries --attestor and the operator's words verbatim in --operator-text, both
non-blank (RP-12 rulings 32 and 225). It is escalated, so the coordinator no
longer answers it (RP-12 ruling 216). Run `uv run gz wp unblock RP-0001-stamp
--order RO-0001-import --answer pen-and-ink --commit <sha> --attestor g0
--operator-text <words>` or `uv run gz wp unblock RP-0001-stamp --order
RO-0001-import --answer change-order --attestor g0 --operator-text <words>`.
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer pen-and-ink --commit 55b72e3d5 --operator-text "step 4 follows step 2" --attestor g0
Unblocked order RO-0001-import of RP-0001-stamp: pen-and-ink.
```

The operator's decision owed takes the operator's ruling with no `--answer`:

```console
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --operator-text "go on" --attestor g0
Unblocked order RO-0001-import of RP-0001-stamp: operator-ruling.
```

The operator lifts a rework stop without a resolution; a lift beside an answer is
refused:

```console
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --lift --answer rework-done --attestor g0 --operator-text "lift it"
The operator's lift of the rework stop carries the operator's words alone, never
--answer: a lift ends the stop without a resolution, so it takes no answer and
cites no evidence (RP-12 rulings 222 and 223). Run `uv run gz wp unblock
RP-0001-stamp --order RO-0001-import --lift --attestor g0 --operator-text <words>`.
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --lift --attestor g0 --operator-text "the rework is withdrawn; lift it"
Lifted the stop on order RO-0001-import of RP-0001-stamp, without a resolution.
```

On the unit tests' delivery-package fixture (`tests/commands/test_wp_run.py`),
`WP-0001-loop` blocked with `REQ-0007-resume@2` at the bound:

```console
$ uv run gz wp unblock WP-0001-loop --operator-text again --attestor g0
REQ-0007-resume@2 at the bound; name an exit: reopen, departure, hold, terminate.
$ uv run gz wp unblock WP-0001-loop --operator-text "hold it" --attestor g0 --exit hold
Unblocked WP-0001-loop: operator-ruling by exit hold.
$ uv run gz wp dispatch WP-0001-loop --role Implementer --model sonnet --req REQ-0007-resume
REQ-0007-resume@2 has used the bound of 2 fix cycles; no further repair cycle runs. Block
and take an exit: reopen, departure, hold, terminate.
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The answer was booked; a clearing answer lifted the stop |
| 1 | The work package is not in the store |
| 2 | Usage error, an `--answer` outside the ten included |
| 3 | The unblock is refused, nothing booked: the package or order not blocked, the order not one of the package's, a repair package's unblock with no order, an answer the trigger or the stop's state does not take, the surveillance resolution until O8, an escalated inspector's deficiency answered with anything but its trigger's one answer, the wrong resolver's mark or none, an operator's answer or a lift on a subagent's stamped call, a lift beside an answer, an exit or evidence, evidence the ledger or git does not resolve or an answer does not cite, an exit off the operator's decision owed or on a paused order's find block, and git unreadable |

## See also

[`gz wp block`](wp-block.md), [`gz wp dispatch`](wp-dispatch.md),
[`gz wp change`](wp-change.md), [`gz wp close`](wp-close.md),
[`gz wp entry book`](wp-entry-book.md), [`gz wp tag clear`](wp-tag-clear.md)

## The buy-back

An inspector's deficiency is booked by the import of a refuted (I) review, with one
line on the list of discrepancies per finding, each graded *blocks return to service*
(RP-12 rulings 251, 252 and 256). Its one answer is the buy-back, the coordinator's
unstamped call naming the accepted re-inspection of the point with `--review`; it takes
no `--operator-text` or `--attestor`, its mark is the review's bound QAI dispatch, read
from the ledger and never typed, and the open MX session is read for the clears it books
(ruling 253). A buy-back is per point: the review's `buy_back` field names each open
inspector's line of the point it re-inspects, that point's lines alone, and the entries
citing each (`gz wp entry book --discrepancy`). The unblock is refused for a review the
order does not book, a second-person review, a review bound to anything but a QAI
dispatch on the order, a refuted review, a line not open on the order, a review of a point
holding no open inspector's line, a line of another point, an open line of its point left
out, a line no entry cites ("no rework cited") and entries other than exactly those citing
the line (rulings 16, 255 and 260). On success it books the unblock carrying the review
and the dispatch, and one `discrepancy_cleared` per line, its evidence the review and
its root cause and corrective action those the line's `buy_back` item gives, the
inspector's judgment of the rework, booked as given (rulings 181 and 262). When
other points of the order still hold open inspector's lines, the unblock carries
`stop_stands` and the stop stands; the buy-back that clears the order's last open
inspector's line resolves it (ruling 260).

```bash
uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer buy-back --review 77844d1288af0cac6107eb42ca42f9af3c4c34ed19e667a59a17b6946c2bbc0a
```

A refuted re-inspection carrying a typed `stop` (ruling 257) escalates the standing
deficiency to the operator in place, carrying the stop's trigger and reason; one stop
stands on the order throughout (rulings 59 and 258). The escalated deficiency takes one
answer on the operator's words, refused on a subagent's stamped call: the pen-and-ink
change, citing its commit, for an unclear procedure, or a change order naming the stop
(`gz wp change --stop`) for a change of scope. That answer clears nothing: it hands the
stop back as the inspector's deficiency (`handed_back` on the unblock), its next answer
the buy-back again, and the order's inspector's lines stay open until the buy-back clears
them. A later re-inspection's `stop` may escalate it again.

```bash
uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer pen-and-ink --commit <sha> --attestor g0 --operator-text <words>
uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer change-order --attestor g0 --operator-text <words>
```
