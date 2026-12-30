# gz catalog approve

Book the operator's approval of an outcome's specification, with its REQ set.

## Usage

```bash
gz catalog approve <OUT-id> --specification <path> --attestor <you> --operator-text <words> [OPTIONS]
gz catalog approve <OUT-id> --resume [--json]
```

## Options

| Flag | Description |
|------|-------------|
| `<OUT-id>` | The admitted outcome's `OUT-` id or its short form `OUT-nnnn`. Required |
| `--specification` | The outcome's specification, a committed Markdown file under `docs/design/outcomes/`. Required to approve |
| `--attestor` | The human who approves it, never an agent: `g0` for the operator. Required to approve |
| `--operator-text` | The operator's words, verbatim. Required to approve |
| `--resume` | Write the outcome's `specification` field from its newest approval; takes no other flag |
| `--json` | Output the booked events, or the field written, as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

Each outcome has a Markdown specification. The operator approves it and confirms its REQs
cover the deliverable; the ledger records the approved document's commit and the exact REQ
set, and the approval is renewed when the promised result or the REQ set changes
(requirements model § 13.6 correction 2). The event is `outcome_specification_approved`
(the contract's § Rulings of 2026-12-17, operator "A"); the verb's name is the operator's
working name of 2026-12-20.

- **What is approved.** The specification must be committed as it stands: tracked, with no
  change since its last commit, whose id the approval records. The REQ set is every catalog
  REQ the outcome holds, each named `REQ-id@revision`; an outcome with no REQ is refused,
  since approval requires at least one (operator, 2026-12-20).
- **First approval or renewal.** From `designing`, the approval and the move into
  `specified`, citing it, are booked in one write. From `specified` or `verified` the
  approval is a renewal, booked alone, the newest in force. An approval identical to the one
  in force, the same document commit and REQ set, is refused unless a renewal is due.
- **The ledger first.** Inside the ledger's one lock the approval is booked before the
  outcome's `specification` field is written, record by record, so the operator's words are
  never lost to a failed file write.
- **`--resume`.** If the field write fails, the verb names `--resume`; until it is finished,
  every writer of the catalog's outcome and REQ files refuses new work, and
  `gz validate --catalog` reports it. `--resume` writes the field from the newest approval,
  booking its finish, no act and the save's own rows ([`gz catalog admit`](catalog-admit.md)) and asking for no words; when
  the field already holds it and the finish is booked, it does nothing.
  An approval marked `discharged` by `gz ledger correct` still counts as the newest here, since
  it did write the field; a `void` one does not.
- **A stale approval.** A REQ added after the approval leaves the REQ set the approval
  named behind, and so does a [`gz catalog edit`](catalog-edit.md) to the outcome's statement
  or one that moves a REQ out of or into it, and a [`gz catalog reopen`](catalog-reopen.md)
  of the outcome (REQ-0026); `gz validate --catalog` advises renewing it, and
  the renewal is taken even at an unchanged document and commit. A raised `revision` is a
  clarification and makes no approval stale (REQ-0024).

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The approval was booked, or the resume wrote or found the field |
| 1 | A required flag is missing or a resume carries another flag, the store holds no such outcome, or a catalog store is missing; nothing was booked |
| 2 | Usage error |
| 3 | The specification is not committed as it stands, the outcome has no REQ, is not admitted or not in a state approvable, the words are empty, the same approval is in force, another write is unfinished, or the field write failed after the booking |

## Examples

Observed in a scratch copy of this repository, after the admissions shown in
[`gz catalog admit`](catalog-admit.md), the REQ shown in [`gz catalog req`](catalog-req.md)
and the moves shown in [`gz catalog transition`](catalog-transition.md), with the
specification committed:

```console
$ uv run gz catalog approve OUT-0001 --specification docs/design/outcomes/OUT-0002-catalog-approval.md --attestor g0 --operator-text "Approved."
Outcome OUT-0001-catalog-intake is queued; a specification is approved from
designing, and renewed from specified or verified. Nothing was booked; correct
the call and re-run `uv run gz catalog approve <OUT-id> --specification
docs/design/outcomes/<file>.md --attestor <you> --operator-text "<words>"`.
$ uv run gz catalog approve OUT-0002 --specification docs/design/outcomes/OUT-0002-catalog-approval.md --attestor g0 --operator-text "I approve the approval outcome's specification."
Approved OUT-0002-catalog-approval's specification at d9c84820a35a with 1 REQ(s)
and moved it into specified.
$ uv run gz catalog approve OUT-0002 --specification docs/design/outcomes/OUT-0002-catalog-approval.md --attestor g0 --operator-text "Again."
Outcome OUT-0002-catalog-approval is approved already at
d9c84820a35aa77b90207a21aa760674ed0c0bb1 with this REQ set. Nothing was booked;
correct the call and re-run `uv run gz catalog approve <OUT-id> --specification
docs/design/outcomes/<file>.md --attestor <you> --operator-text "<words>"`.
$ uv run gz catalog approve OUT-0002 --resume
OUT-0002-catalog-approval's specification field already holds its approval's
path.
```

## See also

[`gz catalog transition`](catalog-transition.md), [`gz catalog req`](catalog-req.md),
[`gz validate --catalog`](validate.md)
