# gz wp req accept-start

Clear the unverified mark on a repair requirement's start, on the operator's words.

## Usage

```bash
gz wp req accept-start <REQ-id> --attestor <human> --operator-text <words> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `<REQ-id>` | The repair requirement, by its id or its short form `REQ-nnnn`. Required |
| `--attestor` | The human who accepts the start, never an agent: `g0` for the operator. Required |
| `--operator-text` | The operator's words, verbatim. Required |
| `--json` | Output the booked event as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

A start `gz wp req record-start --unverified` booked is one the history cannot prove. The
operator reads it and accepts it (`REQ-0024-catalog-edit-on-record`); the verb books
`repair_req_start_accepted` with the attestor and the words. It clears the mark and changes no
content, so the requirement is then edited as any other, and one altered by hand since its
start still fails `gz validate --catalog`.

The acceptance is the operator's act: a call stamped as a subagent's is refused, and
`--attestor` is never defaulted.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The acceptance was booked |
| 1 | The store holds no such repair requirement, or a catalog store is missing |
| 2 | Usage error |
| 3 | A mark is missing or blank, the call is a subagent's, or the start is not marked unverified; nothing was booked |

## Examples

```console
$ uv run gz wp req accept-start REQ-0005 --attestor g0
The acceptance of an unverified start is the operator's act: it carries
--attestor and the operator's words verbatim in --operator-text, both non-blank
(RP-12 rulings 32 and 225). Nothing was booked; re-run `uv run gz wp req
accept-start <REQ-id> --attestor <human> --operator-text "<words>"`.
$ uv run gz wp req accept-start REQ-0005 --attestor g0 --operator-text "It reads as I wrote it."
Accepted REQ-0005-import's start; its unverified mark is cleared.
```

## See also

[`gz wp req record-start`](wp-req-record-start.md), [`gz catalog edit`](catalog-edit.md),
[`gz validate --catalog`](validate.md)
