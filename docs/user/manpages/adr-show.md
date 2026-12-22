# gz adr show

Show a classic ADR: its state as the ledger holds it, its editions, and the ASRs it decides.

## Usage

```bash
gz adr show <decision> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `<decision>` | The decision's `ADR-nnnn-<slug>` id or its short form `ADR-nnnn`. Required |
| `--json` | Output the decision, state, approved edition, editions, ASRs and retirement as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

`gz adr show` reads a decision without writing anything:

- **State** is read from the ledger alone: `Retired` once `adr_retired` is booked, `Current`
  once an `adr_edition_approved` is booked, otherwise `proposed`. The edition's frontmatter
  is a mirror and is not consulted for state. The approved edition named is the newest
  approval.
- **Editions** are the decision's files under `docs/design/decisions/`, oldest first.
- **Decides** lists the architecturally significant requirements (ASRs): the catalog REQs
  in `data/catalog/reqs.json` marked `significant` whose `decided_by` names the decision by
  its full id or short form. A REQ is marked so through
  [`gz catalog req`](catalog-req.md)'s `--significant` and `--decided-by`.
- **Retired** gives the retirement's reason, and in JSON its replacement.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The decision was shown |
| 1 | No decision of that id is on disk, or the project is not initialized |
| 2 | Usage error |

## Examples

Observed in a scratch copy of this repository. Just after [`gz adr new`](adr-new.md):

```console
$ uv run gz adr show ADR-0001
ADR-0001-ledger-first: Ledger first
  state: proposed
  editions: ADR-0001-001
  decides: no ASR names it in decided_by
$ uv run gz adr show ADR-0009
'ADR-0009' names no ADR under docs/design/decisions/. Name a decision by its
ADR-nnnn-<slug> id or ADR-nnnn short form; `uv run gz adr new` writes a new one.
```

After its first edition was approved and a significant REQ named it, admitted with
`uv run gz catalog req --outcome OUT-0001 --slug ledger-is-the-record ... --significant --decided-by ADR-0001-ledger-first`:

```console
$ uv run gz adr show ADR-0001
ADR-0001-ledger-first: Ledger first
  state: Current (edition ADR-0001-001 approved)
  editions: ADR-0001-001
  decides: REQ-0012-ledger-is-the-record
```

After edition 002 was approved and the decision retired (see
[`gz adr retire`](adr-retire.md)):

```console
$ uv run gz adr show ADR-0001
ADR-0001-ledger-first: Ledger first
  state: Retired (edition ADR-0001-002 approved)
  editions: ADR-0001-001, ADR-0001-002
  decides: REQ-0012-ledger-is-the-record
  retired: Superseded by the ledger-and-mirror decision.
$ uv run gz adr show ADR-0001 --json
{
  "approved_edition": "ADR-0001-002",
  "asrs": [
    "REQ-0012-ledger-is-the-record"
  ],
  "decision": "ADR-0001-ledger-first",
  "editions": [
    {
      "edition": "ADR-0001-001",
      "path": "docs/design/decisions/ADR-0001-001-ledger-first.md"
    },
    {
      "edition": "ADR-0001-002",
      "path": "docs/design/decisions/ADR-0001-002-ledger-first.md"
    }
  ],
  "retired": {
    "reason": "Superseded by the ledger-and-mirror decision.",
    "replaced_by": "ADR-0002-ledger-and-mirror"
  },
  "state": "Retired",
  "title": "Ledger first"
}
```

## See also

[`gz adr new`](adr-new.md), [`gz adr approve`](adr-approve.md),
[`gz adr retire`](adr-retire.md), [`gz catalog req`](catalog-req.md)
