# gz catalog transition

Move an admitted outcome into `designing` or a side state, on the operator's words.

## Usage

```bash
gz catalog transition <OUT-id> --to <state> --operator-text <words> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `<OUT-id>` | The admitted outcome's `OUT-` id or its short form `OUT-nnnn`. Required |
| `--to` | The state to move into: `designing`, `blocked` or `deferred`, or, leaving a side state, its origin (`queued`, `designing`, `specified` or `verified`). Required |
| `--operator-text` | The operator's words, verbatim, booked as the move's evidence. Required |
| `--json` | Output the booked event as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

An outcome's lifecycle is `queued → designing → specified → verified → validated →
released`, with the side states `blocked` and `deferred` and the terminal `withdrawn`
(requirements model § 13.6 correction 4). It moves forward one step at a time; a side state
is entered from `queued` through `verified` and left only to the state it was entered from
(the operator's "Return-to-origin" selection of 2026-10-22). The state is read from the
ledger, never taken from the caller.

This verb books `designing`, `blocked`, `deferred` and the return to a side state's origin.
Every other state has its own writer, and asking for one here is refused, naming it:

| State | Booked by |
|---|---|
| `queued` | [`gz catalog admit`](catalog-admit.md) |
| `specified` | the specification approval, `gz catalog approve` |
| `verified` | the work path, Path 3 (operator, 2026-12-20) |
| `validated` | never: it is derived (§ 13.6 correction 2) |
| `released` | the release record, with the release path |
| `withdrawn` | the withdrawal, [`gz catalog withdraw`](catalog-withdraw.md) |

The outcome must have been admitted, its intake on the ledger. The verb writes no store file;
the read, the check and the booking share the ledger's lock.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The move was booked |
| 1 | The store holds no such outcome, or a catalog store is missing; nothing was booked |
| 2 | Usage error |
| 3 | The outcome was never admitted, the grammar refuses the move, or the words are empty; nothing was booked |

## Examples

Observed in a scratch copy of this repository, after the admissions shown in
[`gz catalog admit`](catalog-admit.md):

```console
$ uv run gz catalog transition OUT-0002 --to designing --operator-text "Write its specification."
Moved OUT-0002-catalog-approval from queued to designing.
$ uv run gz catalog transition OUT-0002 --to blocked --operator-text "Wait on the REQ review."
Moved OUT-0002-catalog-approval from designing to blocked.
$ uv run gz catalog transition OUT-0002 --to designing --operator-text "Resume the specification."
Moved OUT-0002-catalog-approval from blocked to designing.
$ uv run gz catalog transition OUT-0002 --to specified --operator-text "Approve it."
Outcome OUT-0002-catalog-approval does not move into specified here; it is
booked by the specification approval, `gz catalog approve` (§ 13.6 correction
2). The lifecycle is requirements model § 13.6 correction 4's. Nothing was
booked; re-run `uv run gz catalog transition <OUT-id> --to <state>
--operator-text "<words>"` with a move the grammar allows.
```

## See also

[`gz catalog admit`](catalog-admit.md), [`gz catalog req`](catalog-req.md),
[`gz catalog withdraw`](catalog-withdraw.md)
