# gz adr approve

Book the operator's approval of one committed edition of a classic ADR, making the decision Current.

## Usage

```bash
gz adr approve <decision> --edition <nnn> --attestor <you> --operator-text <words> [OPTIONS]
gz adr approve <decision> --resume [--json]
```

## Options

| Flag | Description |
|------|-------------|
| `<decision>` | The decision's `ADR-nnnn-<slug>` id or its short form `ADR-nnnn`. Required |
| `--edition` | The edition approved: its number, `001`, or its reference, `ADR-nnnn-001`. Required to approve |
| `--attestor` | The human who approves it, never an agent: `g0` for the operator. Required to approve |
| `--operator-text` | The operator's words, verbatim. Required to approve |
| `--resume` | Write the decision's frontmatter from the ledger; takes no other flag |
| `--json` | Output the booked event, or the state written, as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

An edition is made Current only by the operator's separate, explicit approval of that
identified edition (the settled design in `docs/governance/harbor-classic-adr-change-order.md`,
Approval; requirements model § 13.1). General approval of a design, plan, completion or
release does not count, and an OBPI's Gate 5 is not architectural approval.

- **What is approved.** The edition's file must be committed as it stands: tracked, with no
  change since its last commit. The approval books `adr_edition_approved` with the edition,
  its path, that commit, the SHA-256 of its body (the text after the frontmatter), the
  attestor and the operator's words.
- **The ledger is the record.** A decision's state is read from its `adr_edition_approved`
  and `adr_retired` events alone, never from its file. Inside the ledger's one lock the
  approval is booked first; then the frontmatter, its mirror, is written: every edition's
  `state` takes the decision's, and the approved edition takes `decision_date` (kept from an
  earlier approval if set), `approved_by`, `approved_revision` and `approval_ref`
  (`adr_edition_approved@<ts>`, the booked row's own `ts`). The write leaves the files
  changed; commit them.
- **A later edition.** Approving a later edition, written by [`gz adr revise`](adr-revise.md)
  and committed, makes it the approval in force; the newest approval wins.
- **`--resume`.** If the frontmatter write fails after the booking, the verb names
  `--resume`, which writes the frontmatter from the ledger, booking nothing and asking for
  no words.
- **Once.** An approval identical to the one in force, the same edition at the same commit
  with the same body, is refused: it would book nothing new.
- **Retired.** A Retired decision is never approved again; a different choice is a new ADR.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The approval was booked, or the resume wrote the frontmatter |
| 1 | A required flag is missing, a resume carries another flag, or no such decision or edition is on disk; nothing was booked |
| 2 | Usage error |
| 3 | The edition is not committed as it stands, the decision is Retired, the same approval is in force, the attestor or words are empty, or the frontmatter write failed after the booking |

## Examples

Observed in a scratch copy of this repository, after
[`gz adr new`](adr-new.md) wrote `ADR-0001-ledger-first`'s first edition:

```console
$ uv run gz adr approve ADR-0001 --edition 001 --attestor g0 --operator-text "I approve edition 001."
docs/design/decisions/ADR-0001-001-ledger-first.md is not committed as it
stands. The operator approves an identified, committed edition (the classic ADR
rulings of 2026-11-08, Approval): commit it, then re-run.
```

After the edition was committed:

```console
$ uv run gz adr approve ADR-0001 --edition 001
`gz adr approve` needs --attestor, --operator-text; nothing was booked. Re-run
with them.
$ uv run gz adr approve ADR-0001 --edition 001 --attestor g0 --operator-text "I approve edition 001."
Approved ADR-0001-001 of ADR-0001-ledger-first at 8dffe4f9d8e2: Current.
$ uv run gz adr approve ADR-0001 --resume
Wrote ADR-0001-ledger-first's frontmatter from the ledger: Current. Nothing was
booked.
$ uv run gz adr approve ADR-0001 --resume --edition 001
--resume takes no other flag; re-run with the decision alone.
```

The approved edition's frontmatter, written after the booking:

```yaml
---
id: ADR-0001-ledger-first
title: Ledger first
revision: 1
state: Current
decision_date: 2026-12-22
revision_date: 2026-12-22
approved_by: g0
approved_revision: 1
approval_ref: adr_edition_approved@2026-12-22T07:33:00.340158+00:00
---
```

After [`gz adr revise`](adr-revise.md) wrote edition 002 and it was committed:

```console
$ uv run gz adr approve ADR-0001 --edition 007 --attestor g0 --operator-text "x"
ADR-0001-ledger-first has no edition '007'; its editions: ADR-0001-001,
ADR-0001-002.
$ uv run gz adr approve ADR-0001 --edition 002 --attestor g0 --operator-text "I approve edition 002."
Approved ADR-0001-002 of ADR-0001-ledger-first at c3392f8f8a0a: Current.
```

After `ADR-0001` was retired (see [`gz adr retire`](adr-retire.md)) and the retirement's
frontmatter committed:

```console
$ uv run gz adr approve ADR-0001 --edition 002 --attestor g0 --operator-text "Approve it again."
ADR-0001-ledger-first is Retired; a retired decision is never approved again. A
different choice is a new ADR: `uv run gz adr new`. Nothing was booked.
```

With `--json`, on `ADR-0002-ledger-and-mirror`'s committed first edition:

```console
$ uv run gz adr approve ADR-0002 --edition 001 --attestor g0 --operator-text "I approve ADR-0002's first edition." --json
{
  "attestor": "g0",
  "body_sha256": "670a82c98365bf5525b21186acba333110bcca32956764e18896b82ecb8b0f31",
  "commit": "4d561c75874f78034c94175bc84c55658f33f670",
  "edition": "ADR-0002-001",
  "event": "adr_edition_approved",
  "id": "ADR-0002-ledger-and-mirror",
  "operator_text": "I approve ADR-0002's first edition.",
  "path": "docs/design/decisions/ADR-0002-001-ledger-and-mirror.md",
  "schema": "gzkit.ledger.v1",
  "ts": "2026-12-22T07:34:00.555550+00:00"
}
$ uv run gz adr approve ADR-0002 --resume --json
{
  "decision": "ADR-0002-ledger-and-mirror",
  "state": "Current"
}
```

## See also

[`gz adr new`](adr-new.md), [`gz adr revise`](adr-revise.md),
[`gz adr retire`](adr-retire.md), [`gz adr show`](adr-show.md)
