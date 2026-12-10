# gz mx rts new

Write a new return to service package with the next `RTS-nnnn-<slug>`.

## Usage

<!-- gz-validate-skip: command-shape -->
```bash
gz mx rts new --slug SLUG --why WHY (--contract PATH | --check {C,D}) [--carry PACKAGE] [--json]
```

## Arguments

| Argument | Description |
|----------|-------------|
| `--slug SLUG` | Lowercase words joined by hyphens; the last part of the id (required) |
| `--why WHY` | Why the vessel is out of service, one non-empty sentence (required) |
| `--contract PATH` | An incident's specification: its contract, a project-relative path to a readable file |
| `--check {C,D}` | A scheduled check's specification: its level, C or D |
| `--carry PACKAGE` | A `WP-` or `RP-` package the record carries from the start (repeatable) |
| `--json` | Print the record as JSON |

Exactly one of `--contract` and `--check` is required.

## Runtime Behavior

- Writes one record to `data/catalog/return_to_service.json`: the id, the why, the
  specification and the carried packages. The record holds no state: its opening,
  binding and close live only in the ledger (contract § Rulings of 2026-12-10, act 4
  decisions 1 and 2; W32).
- The id is the next number of the `RTS-` sequence, past every record the store holds
  and every RTS id the ledger's history names, so a number is never reused (GHI #1351).
- Only the two check levels that take the vessel out of service are specifications; A and
  B are line work under no flag (`docs/governance/safe-mode-doctrine.md` § The four check
  levels).
- Refuses, exit 3, writing nothing: a slug that is not lowercase words joined by hyphens;
  a contract that is no readable file inside the project; a carried package the package
  store does not hold, or one carried twice; and a package another return to service
  package that has not closed carries (decision 3).
- `--contract` and `--check` together, or neither, is a usage error, exit 2.

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Record written |
| 1 | The project is not initialized |
| 2 | Usage error: no specification, or both |
| 3 | Policy breach: a rule above refuses the record; nothing is written |

## Examples

<!-- gz-validate-skip: command-shape -->
```bash
# The drydock's package, its contract the specification
gz mx rts new --slug harbor-pilotage --why "The guards cannot govern their own repair." \
  --contract docs/governance/harbor-contract.md --carry RP-0001-mx-hardening

# A scheduled C check
gz mx rts new --slug c-check --why "The scheduled C check." --check C --json
```

Observed in a scratch project holding two repair packages:

```console
$ uv run gz mx rts new --slug harbor-pilotage --why "The guards cannot govern their own repair." --contract docs/governance/harbor-contract.md --carry RP-0001-mx-hardening
Wrote RTS-0001-harbor-pilotage, carrying 1.
$ uv run gz mx rts new --slug c-check --why "The scheduled C check." --check C --json
{"id":"RTS-0002-c-check","why":"The scheduled C check.","specification":{"check":"C"},"packages":[]}
```

## Related

- [`gz mx rts carry`](mx-rts-carry.md) — add packages to the carried set
- [`gz mx rts bind`](mx-rts-bind.md) — bind the open session to its package
- [`gz mx`](mx.md) — MX mode command group overview
