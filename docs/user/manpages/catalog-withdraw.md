# gz catalog withdraw

Withdraw an outcome that was never released, for good, on the operator's words.

## Usage

```bash
gz catalog withdraw <OUT-id> --attestor <human> --operator-text <words> [OPTIONS]
gz catalog withdraw <OUT-id> --resume [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `<OUT-id>` | The admitted outcome's `OUT-` id or its short form `OUT-nnnn`. Required |
| `--attestor` | The human who withdraws it, never an agent: `g0` for the operator. Required without `--resume` |
| `--operator-text` | The operator's words, verbatim. Required without `--resume` |
| `--resume` | Write the `retired` field of a booked withdrawal whose store write failed; takes no other flag |
| `--json` | Output the booked event as JSON; with `--resume`, the outcome and the fields written |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

An outcome that will not be delivered leaves by one act of the operator, with its history whole
(`REQ-0027-catalog-withdraw-undelivered`; the ruling of 2026-10-31,
`docs/governance/RP-0005-work-packages.md`).

- **What it books.** One `outcome_transitioned` event into the terminal state `withdrawn`,
  holding the operator's words (`operator_text`) and the attestor. Then it sets the outcome's
  `retired` in `data/catalog/outcomes.json`. The checks, the booking and the write share the
  ledger's one lock.
- **From which state.** Any an outcome never released stands in, `blocked` and `deferred`
  included. One released at any time is refused, even after a
  [`gz catalog reopen`](catalog-reopen.md): retiring shipped behavior is a new outcome.
- **Open work.** Refused while an open package names the outcome, naming the package and each of
  its orders still open. A package is open from its initiation to its close, so one never
  initiated holds nothing, and cannot be initiated afterwards.
- **A separate act.** No order's or package's close withdraws an outcome, a `terminate` included.
- **Afterwards.** The outcome and its requirements stay in the catalog, locked for good. An
  edit, a move, a reopening, an approval, a requirement added or moved in, a new package naming
  the outcome and the initiation of one are each refused. Its code is never minted again. What is
  still wanted is a new outcome, admitted with [`gz catalog admit`](catalog-admit.md).
- **A corrected withdrawal.** One that `gz ledger correct` marks `void` never happened; a
  `discharged` one did, and still stands.
- **`--resume`** (`REQ-0023-catalog-resume-refuses-altered`). When the store write fails after
  the booking, `gz validate --catalog` names the outcome and this flag, and other catalog writes
  are refused until it is finished. It books the write's finish and the save's own rows
  ([`gz catalog admit`](catalog-admit.md)). It writes `retired` when that is all the
  record lacks, reports completion when the record is as booked, and refuses a record in any
  other form, naming the fields that differ.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The withdrawal was booked and written, or the resume wrote or found the field |
| 1 | A required flag is missing or a resume carries another flag, the catalog holds no such outcome, or a catalog store is missing; nothing was booked |
| 2 | Usage error |
| 3 | The outcome was released, is withdrawn already or was never admitted, an open package names it, the words or attestor are empty, the catalog already breaks its rules, the resume found another form or no withdrawal, or the store write failed after the booking |

## Examples

Observed in a scratch project whose package `WP-0002-build` delivers `OUT-0001-intake`, before
and after the order and then the package closed:

```console
$ uv run gz catalog withdraw OUT-0001 --attestor g0 --operator-text "We will not build it."
Outcome OUT-0001-intake is named by open work: package WP-0002-build, its open
orders WO-0001-build. It is withdrawn once every package naming it is closed.
REQ-0027 rules the withdrawal. Nothing was booked; correct what is named and
re-run `uv run gz catalog withdraw <OUT-id> --attestor <human> --operator-text
"<words>"`.
$ uv run gz catalog withdraw OUT-0001 --attestor g0 --operator-text "We will not build it."
Withdrew OUT-0001-intake from queued; it is retired, and it and its requirements
are locked for good.
$ uv run gz wp new --kind work --slug again --outcome OUT-0001
Outcome OUT-0001-intake is withdrawn, so no package delivers it (REQ-0027). What
is still wanted is a new outcome, admitted with `uv run gz catalog admit`.
```

## See also

[`gz catalog reopen`](catalog-reopen.md), [`gz catalog transition`](catalog-transition.md),
[`gz catalog admit`](catalog-admit.md), [`gz wp initiate`](wp-initiate.md)
