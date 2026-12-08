# gz arb pair

Run a code control's red-green pair over one commit, for its red-witness (I) point.

---

## Usage

```bash
gz arb pair --commit <commit> --point <red point> [--json]
```

A control restored in the drydock is accepted only on the QAI's review of one red-green
pair (`docs/governance/harbor-ro12-contractor-kit.md`, RP-12 rulings 18, 267 and 274).
For a code control, a `validator`, `check` or `hook`, the pair is two runs over the
commit that restores it:

- **red**: [`gz arb red --commit`](arb-red.md)'s hunk reversion. Each production hunk
  the commit added, reverted alone, must fail the commit's own test modules. The run
  writes its `gzkit.arb.red_commit_receipt.v1` and books `red_commit_receipt_emitted`,
  as `gz arb red --commit` does.
- **green**: the commit's own test modules, run on the commit's own tree in a throwaway
  worktree. The run writes an ARB step receipt, step `pairgreen`, whose git context names
  the commit it tested.

The pair receipt, `gzkit.arb.pair_receipt.v1` (`data/schemas/arb_pair_receipt.schema.json`),
names the point, the commit, both receipts and the verdict: `paired` only when the red
run's verdict is `driven` (every hunk killed) and the green run exited 0. A commit that
touches no test module runs no green, and its pair is `unpaired`. A green run is recorded
whole or not at all: its receipt and its exit status together, or neither, and a pair
receipt carrying one without the other is refused by its reader and its schema.

[`gz wp inspect`](wp-inspect.md) takes the pair receipt with `--pair-receipt` for the
red point and quotes it in the QAI's brief, believing it only where its stated verdict is
the one its runs derive and the red and green receipts it names agree with it: the red
receipt a `gzkit.arb.red_commit_receipt.v1` of the pair's commit and verdict, the green
receipt a `pairgreen` step receipt that tested the pair's commit, ran the red run's test
modules and exited, as an integer, as the pair says. Each receipt id must have its run id's
shape, so it names a file under the receipts root, and the receipt's `schema`,
`timestamp_utc` and `git` keys are held as its JSON schema holds them. The verb does not check that the commit
restores the control the point names; the inspector does (ruling 274). A skill's or
rule's red point is refused: its pair is its declared self-test's receipt, which RP-13
builds (ruling 270).

---

## Options

| Option | Description |
|--------|-------------|
| `--commit` | The commit that restores the control. Required |
| `--point` | The red-witness point: `<TAG-id>/red` or `<order-id>/red/<kind>:<name>`. Required |
| `--json` | Print the pair receipt as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

---

## Examples

Observed in this repository on 2026-12-01 and 2026-12-02; the first refusal re-run and each unpaired refusal's recovery sentence added on 2026-12-03 (O6's inspection, finding 9), the runs' outcomes unchanged. A point that is no red witness is refused:

```console
$ uv run gz arb pair --commit HEAD --point TAG-0001-stamp-hook/hang
arb pair: --point 'TAG-0001-stamp-hook/hang' is no red-witness point; a pair is run for <TAG-id>/red or <order-id>/red/<kind>:<name> (RP-12 rulings 268 and 274). Run it for the red point `gz wp inspect` owes, e.g. `uv run gz arb pair --commit <sha> --point TAG-0001-stamp-hook/red`.
```

A skill's or rule's red point is refused before any run: its pair is its declared
self-test's receipt, which RP-13 builds (ruling 270):

```console
$ uv run gz arb pair --commit HEAD --point RO-0001-import/red/rule:mx-mode
arb pair: --point 'RO-0001-import/red/rule:mx-mode' is a rule's red witness, whose pair is its declared self-test's receipt, which RP-13 builds; `gz arb pair` runs a code control's pair alone (RP-12 ruling 270). Run it for a validator, check or hook point, e.g. `uv run gz arb pair --commit HEAD --point TAG-0001-stamp-hook/red`.
```

A commit that changes no production file has nothing to revert, so its pair is not
paired:

```console
$ uv run gz arb pair --commit 10467e2a5 --point RO-0001-import/red/validator:catalog
arb pair point=RO-0001-import/red/validator:catalog commit=10467e2a5f3a
verdict=unpaired receipt=arb-pair-10467e2a5f3a-a1cf4f5cb699448fa0fc9dec546a7c54
  red   no-production-hunks
arb-red-commit-10467e2a5f3a-c375910bea55453c99715660b7439e76
  green skipped      no test module to run
PAIR NOT PAIRED: RO-0001-import/red/validator:catalog on 10467e2a5f3a needs every hunk killed (red: no-production-hunks) and the commit's tests passing on its own tree (green: None), so no red-witness inspection can sign it (RP-12 rulings 267 and 274). The commit changes no production code, so it restores no control: pair the commit that restores it. Then re-run `uv run gz arb pair --commit <sha> --point RO-0001-import/red/validator:catalog`.
```

A commit whose tests pass on its own tree but leave hunks undriven is not paired either:
the green run passed and the red run found surviving hunks:

```console
$ uv run gz arb pair --commit 1f6ca5173 --point TAG-0001-stamp-hook/red
arb pair point=TAG-0001-stamp-hook/red commit=1f6ca51731ca verdict=unpaired
receipt=arb-pair-1f6ca51731ca-7c609e8e10b8425192e988d63ddc6fa5
  red   undriven
arb-red-commit-1f6ca51731ca-beb720b062754bbdb49422aa2b61f399
  green exit 0       arb-step-pairgreen-7981e0371d734c0ba7dc5a8c6fb1a86c
PAIR NOT PAIRED: TAG-0001-stamp-hook/red on 1f6ca51731ca needs every hunk killed (red: undriven) and the commit's tests passing on its own tree (green: 0), so no red-witness inspection can sign it (RP-12 rulings 267 and 274). A hunk is reverted with every test still passing: add an assertion that fails without it, in the commit's own tests. Then re-run `uv run gz arb pair --commit <sha> --point TAG-0001-stamp-hook/red`.
```

---

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The pair is paired |
| 1 | The pair is not paired, the point is no red-witness point, or it is a skill's or rule's (ruling 270) |
| 2 | A run cannot be made: the commit does not resolve, a worktree or test run fails to start, or a witness above this run already witnesses the repository, or two witnesses are above it, so the witness is refused before it builds a tree (GHI #1422; see `gz arb red`'s notes). The red half runs and is booked first, so a green run that cannot be made leaves the red receipt and its `red_commit_receipt_emitted` event standing and writes no pair receipt; run the verb again once the cause is cleared |

---

## See also

- [`gz arb red`](arb-red.md), whose commit mode is the red run
- [`gz wp inspect`](wp-inspect.md), which takes the pair receipt for a red-witness point
- [`gz wp order freeze`](wp-order-freeze.md), which declares controls restored untagged
