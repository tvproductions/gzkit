# gz mx rts carry

Add work or repair packages to a return to service package's carried set, add-only.

## Usage

<!-- gz-validate-skip: command-shape -->
```bash
gz mx rts carry RTS PACKAGE [PACKAGE ...] [--json]
```

## Arguments

| Argument | Description |
|----------|-------------|
| `RTS` | The return to service package, its id or its short form, `RTS-0001` |
| `PACKAGE` | A `WP-` or `RP-` package id to carry (one or more) |
| `--json` | Print the record as JSON |

## Runtime Behavior

- Appends the packages to the record's carried set in
  `data/catalog/return_to_service.json`; nothing is ever removed (contract § Rulings of
  2026-12-10, act 4 decision 3).
- A package rides one return to service package at a time: one another package carries is
  refused until that package has closed, its close read from the ledger (decision 5).
- Refuses, exit 3, writing nothing: a package the package store does not hold, a package
  already carried, a package another return to service package not closed carries, and a
  return to service package that has closed.
- An RTS the store does not hold exits 1.

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Packages added |
| 1 | The project is not initialized, or the RTS is unknown |
| 2 | Usage error |
| 3 | Policy breach: a rule above refuses the carry; nothing is written |

## Examples

<!-- gz-validate-skip: command-shape -->
```bash
gz mx rts carry RTS-0001 RP-0002-identity-seam
```

Observed in a scratch project holding two repair packages, `RP-0009` not among them:

```console
$ uv run gz mx rts carry RTS-0001 RP-0002-identity-seam
RTS-0001-harbor-pilotage carries RP-0001-mx-hardening, RP-0002-identity-seam.
$ uv run gz mx rts carry RTS-0001 RP-0009-gone
RTS-0001-harbor-pilotage carries RP-0009-gone, which
data/catalog/work_packages.json does not hold; a carried package is a package
the store holds (W32; contract § Rulings of 2026-12-10, act 4 decision 2,
docs/governance/harbor-pilotage-candidate-2026-10-15.md). Nothing was written;
correct the call and re-run `uv run gz mx rts carry <RTS-id> <package-id> ...`.
```

## Related

- [`gz mx rts new`](mx-rts-new.md) — write a return to service package
- [`gz mx`](mx.md) — MX mode command group overview
