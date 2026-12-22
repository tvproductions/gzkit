# gz adr retire

Book the operator's retirement of a classic ADR with its reason and, if any, its replacement.

## Usage

```bash
gz adr retire <decision> --reason <why> --attestor <you> --operator-text <words> [--replaced-by <decision>] [OPTIONS]
gz adr retire <decision> --resume [--json]
```

## Options

| Flag | Description |
|------|-------------|
| `<decision>` | The decision's `ADR-nnnn-<slug>` id or its short form `ADR-nnnn`. Required |
| `--reason` | Why the decision no longer applies. Required to retire |
| `--replaced-by` | The decision that replaces it, by id or short form, if any; it must be on disk and not Retired |
| `--attestor` | The human who retires it, never an agent: `g0` for the operator. Required to retire |
| `--operator-text` | The operator's words, verbatim. Required to retire |
| `--resume` | Write the retirement's frontmatter from the ledger; takes no other flag |
| `--json` | Output the booked event, or the state written, as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

A classic ADR is Current or Retired; retirement records its date, its reason and its
replacement (the settled design in `docs/governance/harbor-classic-adr-change-order.md`,
State and revision; requirements model § 13.1).

- **The ledger is the record.** Inside the ledger's one lock `adr_retired` is booked with
  the reason, the replacing decision's full id (or none), the attestor and the operator's
  words. Then the frontmatter is written from the ledger: every edition reads
  `state: Retired`, the approved edition keeps its approval fields, and the newest edition
  takes `retired_date`, `retired_reason` and `replaced_by` (`null` when nothing replaces it).
- **Refusals.** A decision already Retired is not retired again, and a Retired decision
  replaces nothing. A decision never approved may be retired.
- **`--resume`.** If the frontmatter write fails after the booking, the verb names
  `--resume`, which writes the frontmatter from the ledger, booking nothing.
- **After retirement.** The decision takes no new edition and no approval; a different
  choice is a new ADR, written with [`gz adr new`](adr-new.md).

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The retirement was booked, or the resume wrote the frontmatter |
| 1 | A required flag is missing, a resume carries another flag, or no such decision or replacement is on disk; nothing was booked |
| 2 | Usage error |
| 3 | The decision is already Retired, the replacement is Retired, the reason, attestor or words are empty, or the frontmatter write failed after the booking |

## Examples

Observed in a scratch copy of this repository, with `ADR-0001-ledger-first`'s edition 002
approved (see [`gz adr approve`](adr-approve.md)) and `ADR-0002-ledger-and-mirror` written
and committed:

```console
$ uv run gz adr retire ADR-0001 --reason "Superseded by the ledger-and-mirror decision." --attestor g0
`gz adr retire` needs --operator-text; nothing was booked. Re-run with them.
$ uv run gz adr retire ADR-0001 --reason "Superseded by the ledger-and-mirror decision." --replaced-by ADR-0002 --attestor g0 --operator-text "Retire ADR-0001; ADR-0002 replaces it."
Retired ADR-0001-ledger-first, replaced by ADR-0002-ledger-and-mirror.
$ uv run gz adr retire ADR-0001 --reason "Again." --attestor g0 --operator-text "Again."
ADR-0001-ledger-first is already Retired. Nothing was booked.
$ uv run gz adr retire ADR-0001 --resume
Wrote ADR-0001-ledger-first's frontmatter from the ledger: Retired. Nothing was
booked.
$ uv run gz adr retire ADR-0001 --resume --reason x
--resume takes no other flag; re-run with the decision alone.
```

The newest edition's frontmatter after the retirement:

```yaml
---
id: ADR-0001-ledger-first
title: Ledger first
revision: 2
state: Retired
decision_date: 2026-12-22
revision_date: 2026-12-22
approved_by: g0
approved_revision: 2
approval_ref: adr_edition_approved@2026-12-22T07:33:35.119282+00:00
retired_date: 2026-12-22
retired_reason: Superseded by the ledger-and-mirror decision.
replaced_by: ADR-0002-ledger-and-mirror
---
```

A proposed decision, never approved, retired with `--json`; a replacement not on disk is
refused:

```console
$ uv run gz adr retire ADR-0003 --reason "Drafted in error." --attestor g0 --operator-text "Retire the draft." --json
{
  "attestor": "g0",
  "event": "adr_retired",
  "id": "ADR-0003-ledger-first",
  "operator_text": "Retire the draft.",
  "reason": "Drafted in error.",
  "schema": "gzkit.ledger.v1",
  "ts": "2026-12-22T07:34:01.885351+00:00"
}
$ uv run gz adr retire ADR-0003 --reason "x" --replaced-by ADR-0009 --attestor g0 --operator-text "x"
'ADR-0009' names no ADR under docs/design/decisions/. Name a decision by its
ADR-nnnn-<slug> id or ADR-nnnn short form; `uv run gz adr new` writes a new one.
```

## See also

[`gz adr new`](adr-new.md), [`gz adr approve`](adr-approve.md), [`gz adr show`](adr-show.md)
