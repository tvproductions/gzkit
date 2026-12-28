# gz wp req record-start

Book an existing repair requirement's start from the commit that holds it.

## Usage

```bash
gz wp req record-start <REQ-id> --commit <sha> [--unverified] [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `<REQ-id>` | The repair requirement, by its id or its short form `REQ-nnnn`. Required |
| `--commit` | A commit whose `data/catalog/reqs.json` holds the requirement's earliest form. Required |
| `--unverified` | Mark a start the history cannot substantiate |
| `--json` | Output the booked event as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

Every stored record is read against the form it started in, as changed since by the catalog's
own verbs (`REQ-0024-catalog-edit-on-record`). `gz wp req new` books a repair requirement's
start as it writes it; this verb books the start of one written before starts were booked, and
`gz validate --catalog` fails the requirement until it has one.

- The record is read from `--commit` and never from the store, so a hand edit made since is
  found rather than adopted. The store is not written.
- The commit must hold the requirement in its earliest committed form; one holding another
  form is refused, naming the first commit to hold it. A shallow clone, which cannot show the
  first, is refused.
- `--unverified` marks a start the operator has been shown and its history cannot prove. The
  `catalog-start` advisory of `gz validate --catalog` names it on every run without failing, no
  edit of it is taken, and a hand edit to it still fails. `gz wp req accept-start` clears it.
- A requirement starts once.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The start was booked |
| 1 | The store holds no such repair requirement, or a catalog store is missing |
| 2 | Usage error |
| 3 | The commit is unknown, holds no such record or another form of it, the clone is shallow, or the requirement has a start already; nothing was booked |

## Examples

Observed in a scratch project whose requirement was committed and then changed:

```console
$ uv run gz wp req record-start REQ-0005 --commit 99c4ceb1608b
Commit 99c4ceb1608b holds REQ-0005-import in another form than ce4d3be770be, the
first to hold it. A start is the requirement's earliest committed form (REQ-0024
criterion 14). Nothing was booked; correct the call and re-run `uv run gz wp req
record-start <REQ-id> --commit <sha> [--unverified]`.
$ uv run gz wp req record-start REQ-0005 --commit ce4d3be770be --unverified
Booked REQ-0005-import's start from ce4d3be770be, marked unverified.
```

## See also

[`gz wp req accept-start`](wp-req-accept-start.md), [`gz wp req new`](wp-req-new.md),
[`gz validate --catalog`](validate.md)
