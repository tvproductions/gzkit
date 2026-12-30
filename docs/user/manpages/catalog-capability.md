# gz catalog capability

Write one capability to the requirements catalog, its code the family's next.

## Usage

```bash
gz catalog capability --family <FAM> --name <name> --scope <sentence> [OPTIONS]
```

## Options

| Flag | Description |
|------|-------------|
| `--family` | The family's three-letter code, one the legend in `data/catalog/families.json` holds. Required |
| `--name` | The capability's name. Required |
| `--scope` | The capability's scope, one sentence. Required |
| `--json` | Output the capability record as JSON |
| `--quiet`, `-q` | Suppress non-error output |
| `--verbose`, `-v` | Enable verbose output |
| `--debug` | Enable debug mode with full tracebacks |

## Description

A capability is a named grouping of outcomes with a scope; it never carries work
(requirements model § The records). It lives in `data/catalog/capabilities.json`,
its record `code`, `family`, `name`, `scope` and `retired` (the contract's § Rulings
of 2026-12-17). The verb writes it on the operator's word, taking a name and a
scope, so a mistyped code at admission cannot create one: the entry verb refuses an
outcome under a capability that has no record (`docs/governance/RP-0011-intake.md`). A capability is created when its first
real outcome needs it.

- The code is never typed. It is the family's code and one past the highest number
  any of the family's capabilities holds, a retired one included, so a code is never
  reused: `SES1` for a family that holds none (requirements model § 13.2).
- The capability names its family in its `family` field, held to the legend.
- The record is checked against the rules `gz validate --catalog` reads on
  capabilities before the file is touched, so a refusal writes nothing. A store that
  breaks those rules before the call refuses every write and points to
  `uv run gz validate --catalog`.
- The save books `catalog_file_saving` before the file is written and `catalog_file_saved` after
  it, as every save of the six catalog files `gz` writes does (REQ-0035;
  [`gz catalog admit`](catalog-admit.md)). A record that reads otherwise later was changed
  outside `gz`; the `catalog-fingerprints` chore names it.

Nothing edits a capability once written; retiring one is RP-0005's verbs, unbuilt.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | The capability was written |
| 1 | The family is not one the legend holds, or a catalog store is missing; nothing was written |
| 2 | Usage error |
| 3 | A rule refused the record, or the store already breaks its rules; nothing was written |

## Examples

Observed in a scratch copy of this repository, its catalog holding the eleven
families and no capability:

```console
$ uv run gz catalog capability --family SES --name "session resume" --scope "Resuming a session from its handoff."
Wrote capability SES1 (session resume) in family SES.
$ uv run gz catalog capability --family SES --name "operator direction" --scope "The operator's direction carried to the next session."
Wrote capability SES2 (operator direction) in family SES.
$ uv run gz catalog capability --family XYZ --name "n" --scope "s."
--family 'XYZ' is not a family data/catalog/families.json holds (AIR, ATT, CTL,
DEC, GAT, LED, MNT, PKG, QUA, RQW, SES). A capability names its family in a
field, held to the legend. Re-run with one of the legend's
codes.
$ uv run gz catalog capability --family SES --name "" --scope "s."
--name: String should have at least 1 character. The capability record is ruled
in the contract's § Rulings of 2026-12-17. Nothing was written; correct the call
and re-run `uv run gz catalog capability --family <FAM> --name "<name>" --scope
"<one sentence>"`.
$ uv run gz catalog capability --family GAT --name "gate five" --scope "The human attestation gate." --json
{"code":"GAT1","family":"GAT","name":"gate five","scope":"The human attestation gate.","retired":false}
```

## See also

[`gz validate --catalog`](validate.md), [`gz wp new`](wp-new.md)
