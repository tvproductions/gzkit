# gz catalog reopen

Return an outcome to `designing` on the operator's words, unlocking the bound requirements named.

## Usage

```bash
gz catalog reopen <OUT-id> --req <REQ-id> ... --reason <why> --attestor <human> --operator-text <words> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `<OUT-id>` | The admitted outcome's `OUT-` id or its short form `OUT-nnnn`. Required |
| `--req` | A bound requirement of the outcome to change, by its `REQ-` id or short form. Required; repeatable |
| `--reason` | Why the requirements change. Required |
| `--attestor` | The human who reopens it, never an agent: `g0` for the operator. Required |
| `--operator-text` | The operator's words, verbatim. Required |
| `--json` | Output the booked event as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

What an order's freeze, a work package's own freeze or a landed close binds is locked
([`gz catalog edit`](catalog-edit.md)), and only a reopening opens it
(`REQ-0026-catalog-reopen-named`; RP-5 ruling 6 of 2026-10-31,
`docs/governance/harbor-ro5-work-packages.md`).

- **What it books.** One `outcome_transitioned` event into `designing`, holding the
  requirements named (`reopened`), why (`reason`), the operator's words (`operator_text`) and
  the attestor; its `evidence` names what binds each requirement. The state is read and the
  event booked inside the ledger's one lock. No catalog file is written, and nothing on record
  of an earlier approval, close or release changes.
- **From which state.** Any but `withdrawn`, which [`gz catalog withdraw`](catalog-withdraw.md) books for
  good: `released` and `designing` included.
- **What unlocks.** Each requirement named, and the outcome's own `statement`, `modules` and
  `user_facing`. A bound requirement not named stays locked. Make each change with
  `gz catalog edit`.
- **Work still open.** A requirement stays locked while an order or package not yet closed
  holds it in its frozen baseline, and the outcome's own fields while one holds any member.
- **Until when.** The next freeze or landed close that binds a requirement of the outcome locks
  that requirement and the outcome's fields again.
- **The approval.** The outcome owes a new one, taken by
  [`gz catalog approve`](catalog-approve.md) even when the specification, its commit and the
  requirement set are unchanged.
- **The `reopen` exit.** At the fix-cycle limit,
  [`gz wp unblock --exit reopen`](wp-unblock.md) on a catalog requirement is accepted only once
  a reopening booked since the block names it. The requirement stays at its limit; one that
  supersedes it starts clean.
- **A repair requirement** has no outcome to reopen: a change to it is a requirement that
  supersedes it, [`gz wp req new --supersedes`](wp-req-new.md).

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The reopening was booked |
| 1 | The catalog holds no such outcome or requirement, or a catalog store is missing; nothing was booked |
| 2 | A required flag is missing, or another usage error |
| 3 | The outcome is withdrawn or was never admitted, a requirement named is not its own or nothing binds it, or the reason, words or attestor are empty; nothing was booked |

## Examples

Observed in a scratch project whose order `WO-0001-build` bound `REQ-0001-first` and closed:

```console
$ uv run gz catalog reopen OUT-0001 --req REQ-0001 --reason "Its evidence names the wrong test." --attestor g0 --operator-text "Reopen the first one."
Reopened OUT-0001-intake from queued to designing, naming REQ-0001-first.
$ uv run gz catalog reopen OUT-0001 --req REQ-0002 --reason "Its evidence names the wrong test." --attestor g0 --operator-text "And the second."
Nothing binds REQ-0002-second, so it is not locked: edit it with `gz catalog
edit`. REQ-0026 rules the reopening. Nothing was booked; `uv run gz catalog
reopen <OUT-id> --req <REQ-id> --reason "<why>" --attestor <human>
--operator-text "<words>"` takes a requirement of that outcome which something
binds.
```

## See also

[`gz catalog edit`](catalog-edit.md), [`gz catalog approve`](catalog-approve.md),
[`gz catalog transition`](catalog-transition.md), [`gz wp unblock`](wp-unblock.md)
