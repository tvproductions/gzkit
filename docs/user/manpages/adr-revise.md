# gz adr revise

Write a classic ADR's next edition, from its newest, for an editorial change.

## Usage

```bash
gz adr revise <decision> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `<decision>` | The decision's `ADR-nnnn-<slug>` id or its short form `ADR-nnnn`. Required |
| `--json` | Output the decision id, the new edition and its path as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

An editorial amendment keeps the choice and counts a new edition; a materially different
choice is a new ADR with its own approval, written with [`gz adr new`](adr-new.md) (the
settled design in `docs/governance/harbor-classic-adr-change-order.md`, State and revision).

`gz adr revise` copies the newest edition to `docs/design/decisions/ADR-nnnn-<next>-<slug>.md`,
setting `revision` to the new edition's number and `revision_date` to today. The other
frontmatter fields are copied as they stand, so `approved_revision` still names the edition
actually approved. Nothing is booked on the ledger: the new edition is Current only once the
operator approves it with [`gz adr approve`](adr-approve.md), after it is edited and
committed.

A Retired decision takes no new edition.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The next edition was written |
| 1 | No decision of that id is on disk, or the project is not initialized; nothing was written |
| 2 | Usage error |
| 3 | The decision is Retired; nothing was written |

## Examples

Observed in a scratch copy of this repository, after `ADR-0001-ledger-first`'s first
edition was approved (see [`gz adr approve`](adr-approve.md)):

```console
$ uv run gz adr revise ADR-0001
Wrote ADR-0001-002, an editorial edition of ADR-0001-ledger-first:
docs/design/decisions/ADR-0001-002-ledger-first.md. A materially different
choice is a new ADR, not an edition (the classic ADR rulings of 2026-11-08).
$ uv run gz adr revise ADR-0009
'ADR-0009' names no ADR under docs/design/decisions/. Name a decision by its
ADR-nnnn-<slug> id or ADR-nnnn short form; `uv run gz adr new` writes a new one.
```

After `ADR-0001` was retired (see [`gz adr retire`](adr-retire.md)):

```console
$ uv run gz adr revise ADR-0001
ADR-0001-ledger-first is Retired, so it takes no new edition. A different choice
is a new ADR: `uv run gz adr new --title "<title>" --slug <slug>`.
```

With `--json`, on `ADR-0002-ledger-and-mirror`:

```console
$ uv run gz adr revise ADR-0002 --json
{
  "decision": "ADR-0002-ledger-and-mirror",
  "edition": "ADR-0002-002",
  "path": "docs/design/decisions/ADR-0002-002-ledger-and-mirror.md"
}
```

## See also

[`gz adr new`](adr-new.md), [`gz adr approve`](adr-approve.md), [`gz adr show`](adr-show.md)
