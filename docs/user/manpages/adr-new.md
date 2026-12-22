# gz adr new

Write a proposed classic ADR's first edition from the template, taking the next number.

## Usage

```bash
gz adr new --title <title> --slug <slug> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `--title` | The decision's title. Required |
| `--slug` | The decision's slug: lowercase words joined by hyphens, opening with a letter, frozen at minting. Required |
| `--json` | Output the decision id, edition and path as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

A classic ADR records one architecture decision: its scope, context, alternatives, decision
and rationale, and consequences (requirements model § 13.1; the settled design in
`docs/governance/harbor-classic-adr-change-order.md`). It is the catalog's peer, not a
feature, work or release container.

`gz adr new` takes the next decision number, one past the highest on disk, and writes the
decision `ADR-nnnn-<slug>` as its first edition, `docs/design/decisions/ADR-nnnn-001-<slug>.md`,
from the classic template. The edition is `proposed`: drafting is preparation, not authority.
Its frontmatter carries `id`, `title`, `revision: 1`, `state: proposed`, `revision_date` and
null approval fields. Nothing is booked on the ledger.

Fill in the sections, commit the file, and put the edition to the operator, whose approval
through [`gz adr approve`](adr-approve.md) alone makes the decision Current.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The first edition was written |
| 1 | The title is empty or the slug is not a slug, or the project is not initialized; nothing was written |
| 2 | Usage error |

## Examples

Observed in a scratch copy of this repository with no decision on disk:

```console
$ uv run gz adr new --title "Ledger first" --slug Bad_Slug
--slug 'Bad_Slug' is not a slug: lowercase words joined by hyphens, opening with
a letter (requirements model § 13.2). Nothing was written; re-run `uv run gz adr
new --title "<title>" --slug <slug>`.
$ uv run gz adr new --title "Ledger first" --slug ledger-first
Wrote ADR-0001-ledger-first, proposed, edition 001:
docs/design/decisions/ADR-0001-001-ledger-first.md. Fill in its sections, commit
it, and put it to the operator: `uv run gz adr approve ADR-0001 --edition 001`.
```

With two decisions already on disk:

```console
$ uv run gz adr new --title "Ledger first" --slug ledger-first --json
{
  "decision": "ADR-0003-ledger-first",
  "edition": "ADR-0003-001",
  "path": "docs/design/decisions/ADR-0003-001-ledger-first.md"
}
```

## See also

[`gz adr revise`](adr-revise.md), [`gz adr approve`](adr-approve.md),
[`gz adr retire`](adr-retire.md), [`gz adr show`](adr-show.md)
