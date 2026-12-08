# gz wp tag clear

Clear a hung tag whose clearance is authorized, as the Restoration dispatch's stamped call: book the clear with the position found, or block the order when it is found out of position.

## Usage

```bash
gz wp tag clear <TAG-id> --dispatch <D-id> --position-found <position> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `TAG-id` | The hung tag to clear, `TAG-nnnn-<slug>`. Required |
| `--dispatch` | The live `Restoration` dispatch clearing it, `D-<id>`, the one this call is stamped with. Required |
| `--position-found` | The position the surface was found in: `off`, `advisory`, `recording` or `on`. Required |
| `--json` | Output the booked event as JSON: `tag_cleared`, or `work_package_blocked` when found out of position |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

The tag-out log is ledger events, its open tags a derived view (RP-12 ruling 4).
The coordinator issues a tag (`gz wp tag issue`), the Repair dispatch hangs it
(`gz wp tag hang`), the coordinator authorizes its clearance (`gz wp tag
authorize`), and the Restoration dispatch clears it, recording the position it
found the surface in (ruling 6). `docs/governance/harbor-ro12-contractor-kit.md`
§ Rulings holds the rulings cited here.

- The clear is the stamped call of the dispatch `--dispatch` names: the call must
  carry that dispatch's stamp, so the main session and any other subagent are
  refused (rulings 6 and 133). The dispatch is a live `Restoration` dispatch
  booked on the tag's order with `gz wp dispatch --role Restoration`; one that
  has ended or been voided is refused (rulings 1, 42, 115 and 132).
- The one who hung a tag never clears it (refusal 1, rulings 6, 109 and 139): a
  clear is refused when the clearing dispatch is the hanging one, or when a
  subagent that claimed the hanging dispatch also claimed the clearing one, read
  from the `dispatch_claimed` rows the stamp hook books.
- The tag is hung, its clearance authorized and not already cleared (ruling 6).
  The order is commenced and not held (rulings 59, 132, 135 and 210), or paused at
  Gate 5 with the tag among those its acceptance carried (ruling 187). The open MX
  session is recorded as the holder; with none open the clear is refused.
- `--position-found` takes one of a closed set: the three positions a tag is
  hung in, or `on`, a surface found back in service (ruling 140). Found in the
  position the tag was hung in, the verb books one `tag_cleared` event naming
  both dispatches and the clearance's mark, and the tag reads closed, freeing its
  surface for a new issue (ruling 129).
- Found in any other position, `on` among them, it books no clear. It books one
  `work_package_blocked` on the tag's order instead, its reason and the decision
  owed written from the tag, its surface and both positions, prints the block and
  exits 3 with the tag still hung (ruling 137); on an order Gate 5 paused with
  the tag carried, the paused order takes that block too (ruling 188). The order's
  acts are held, its clears among them. The block is a `tag-discrepancy` stop, the
  coordinator's to resolve, which holds the tag's surface across every order that
  touches it (ruling 210): each live order with a tag issued on the surface and, on a
  `path:` surface, each live order whose package's sealed footprint covers the path
  (a paused order still clearing a carried tag among them, ruling 211). The
  coordinator's `gz wp unblock --order --answer remedy-authorized` on the tag's own
  order admits a `Restoration` dispatch on an order tagged on the surface and the
  clear of a tag on it, reusing the clearance already authorized, and nothing else;
  the clear found in position is then the evidence `--answer tag-corrected --tag`
  cites to lift the stop (RP-12 rulings 215 and 218).
- Found out of position again under that remedy, the clear is refused, exit 3,
  and books nothing: the tag stays hung, and the refusal names the find, the
  positions hung and found, and the standing stop and its remedy, which still
  hold the surface, one stop standing per run (RP-12 rulings 59 and 220).
- Limit: the checks read the ledger before the append takes the ledger's lock, so
  two clears of one tag run at the same moment could both book. No refusal holds
  them apart yet.

A refusal names what failed, why and what to do, and books nothing.

## Examples

Observed 2026-11-18 in a scratch project set up as `tests/commands/test_wp_tag.py`
sets one up: `TAG-0001-stamp-hook` issued on `RO-0001-import` for
`validator:hexagon-tests` in position `off`, the order frozen, the tag hung by its
`Repair` dispatch, the order commenced, the hanging dispatch voided, the
clearance authorized, and `Restoration` dispatch `D-e11ff2aa6a9dbeb7` booked on
the order. Its MX marker was opened by the test helper.

From the main session, unstamped, exit 3 (its wording re-captured 2026-11-20):

```console
$ uv run gz wp tag clear TAG-0001-stamp-hook --dispatch D-e11ff2aa6a9dbeb7 --position-found off
This call is not stamped with a dispatch id, and a clear is the stamped call of
the Restoration dispatch it names, D-e11ff2aa6a9dbeb7 (RP-12 rulings 6 and 133).
Run the clear from D-e11ff2aa6a9dbeb7's own subagent, its prompt carrying the
dispatch line.
```

Observed 2026-11-28 through the CLI on the same fixture
(`tests/commands/test_wp_tag.py`), its `Restoration` dispatch `D-d0f8cc1af71f1440`.
From the dispatch's stamped call, the surface found back `on`, exit 3 with the order
blocked and the tag still hung:

```console
$ uv run gz wp tag clear TAG-0001-stamp-hook --dispatch D-d0f8cc1af71f1440 --position-found on
Blocked order RO-0001-import on the coordinator: Tag TAG-0001-stamp-hook was hung
with validator:hexagon-tests off, and its clear found it on: out of position, so
restoration stops and the discrepancy goes to the Authorizing Officer (RP-12
ruling 137, TUM 1.8.5.b(2)). The tag stays hung.
Tag TAG-0001-stamp-hook was found on, out of position, so it is not cleared: order
RO-0001-import is blocked on the coordinator and the tag stays hung (RP-12
rulings 137 and 207). The decision owed: Rule on how validator:hexagon-tests
came to be on, not off, and what restores it; then authorize the remedy on
RO-0001-import (`uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer
remedy-authorized`), have a Restoration dispatch clear TAG-0001-stamp-hook in
position, and clear the stop on that clear (`uv run gz wp unblock RP-0001-stamp
--order RO-0001-import --answer tag-corrected --tag TAG-0001-stamp-hook`) (RP-12
ruling 215).
```

Again while the order is blocked and no remedy is authorized, exit 3 (its
dispatch `D-c3327ebb1b64a04d` in that run):

```console
$ uv run gz wp tag clear TAG-0001-stamp-hook --dispatch D-c3327ebb1b64a04d --position-found off
Order RO-0001-import is blocked on the coordinator, and a blocked order's acts
are held, its clears among them (RP-12 rulings 59 and 137). Run the clear again
once `uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer
remedy-authorized` records its resolution.
```

The coordinator authorizes the remedy from the main session; the operator's words
are not its answer:

```console
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --operator-text "set it off" --attestor g0
The tag-discrepancy stop is answered from the closed list: remedy-authorized
(RP-12 ruling 13). Name the answer: `uv run gz wp unblock RP-0001-stamp --order
RO-0001-import --answer remedy-authorized`.
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer remedy-authorized
Answered order RO-0001-import of RP-0001-stamp: remedy-authorized; the
tag-discrepancy stop still stands, its next answer tag-corrected.
```

Under the remedy, the surface found `on` again from the stamped call, exit 3: the
clear is refused, nothing is booked, and the standing stop and its remedy still hold
the surface (ruling 220; observed 2026-11-28 on the same fixture, its dispatch
`D-59614b72e4b0d970` in that run):

```console
$ uv run gz wp tag clear TAG-0001-stamp-hook --dispatch D-59614b72e4b0d970 --position-found on
Tag TAG-0001-stamp-hook was hung off on validator:hexagon-tests, and this clear
found it on: out of position again, under the remedy already authorized. The
surface is still held by the tag-discrepancy stop on order RO-0001-import of
RP-0001-stamp, which holds validator:hexagon-tests across every order that touches
it, its remedy authorized at 2026-11-29T00:27:07.807774+00:00, so the clear is
refused, the tag stays hung and nothing is booked, one stop standing per run
(RP-12 rulings 59, 215 and 220). Restore validator:hexagon-tests to off, clear
TAG-0001-stamp-hook in position from the Restoration dispatch, then `uv run gz wp
unblock RP-0001-stamp --order RO-0001-import --answer tag-corrected --tag <TAG-id>`
clears the stop.
```

From the stamped call, the surface found `off` as it was hung, exit 0, and the
coordinator clears the stop on that clear:

```console
$ uv run gz wp tag clear TAG-0001-stamp-hook --dispatch D-d0f8cc1af71f1440 --position-found off
Cleared TAG-0001-stamp-hook by D-d0f8cc1af71f1440, found off.
$ uv run gz wp unblock RP-0001-stamp --order RO-0001-import --answer tag-corrected --tag TAG-0001-stamp-hook
Unblocked order RO-0001-import of RP-0001-stamp: tag-corrected.
```

The same tag again, exit 3:

```console
$ uv run gz wp tag clear TAG-0001-stamp-hook --dispatch D-e11ff2aa6a9dbeb7 --position-found off --json
Tag TAG-0001-stamp-hook is already cleared, by dispatch D-e11ff2aa6a9dbeb7; a tag
is cleared once (RP-12 ruling 6). `uv run gz wp tag show --all` reads it.
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Cleared: the tag reads closed |
| 1 | The project is not initialized |
| 2 | Usage error: the tag id, `--dispatch` or `--position-found` missing, a position outside the set, or an unknown flag |
| 3 | Found out of position: the order's block booked, the tag still hung. Or refused, nothing booked: found out of position again under the tag remedy (ruling 220), no MX session open or a marker present but not on (its repair named), the call not stamped with the named dispatch, the tag not hung, not authorized or already cleared, the dispatch not a live `Restoration` on the tag's order, the subagent that hung it, or the order not commenced, or blocked |

## See also

[`gz wp tag authorize`](wp-tag-authorize.md), [`gz wp tag show`](wp-tag-show.md),
[`gz wp dispatch`](wp-dispatch.md), [`gz wp unblock`](wp-unblock.md)
