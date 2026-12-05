# CHORE-LOG: dependency-currency

## 2026-05-10T15:36:21-05:00
- Status: PASS
- Chore: dependency-currency
- Title: Dependency Currency (Tooling Stack Drift Scan)
- Lane: lite
- Version: 1.0.0
- Criteria Results:
  - [PASS] `uv run gz lint` => rc=0 (0.90s) -- exit 0 == 0
  - [PASS] `uv run gz typecheck` => rc=0 (0.50s) -- exit 0 == 0

```text
[uv run gz lint] stdout:
Running linters...
All checks passed!

ADR path contract check passed.
No Path(__file__).parents[N] violations found.
Lint passed.
[uv run gz typecheck] stdout:
Running type checker...
All checks passed!

Type check passed.
```
## 2026-06-29T21:53:42-05:00
- Status: PASS
- Chore: dependency-currency
- Title: Dependency Currency (Tooling Stack Drift Scan)
- Lane: lite
- Version: 1.0.0
- Criteria Results:
  - [PASS] `uv run gz lint` => rc=0 (0.60s) -- exit 0 == 0
  - [PASS] `uv run gz typecheck` => rc=0 (0.32s) -- exit 0 == 0

```text
[uv run gz lint] stdout:
Running linters...
All checks passed!

ADR path contract check passed.
No Path(__file__).parents[N] violations found.
Lint passed.
[uv run gz typecheck] stdout:
Running type checker...
All checks passed!

Type check passed.
```
## 2026-07-07T06:14:59-05:00
- Status: PASS
- Chore: dependency-currency
- Title: Dependency Currency (Tooling Stack Drift Scan)
- Lane: lite
- Version: 1.0.0
- Criteria Results:
  - [PASS] `uv run gz lint` => rc=0 (0.61s) -- exit 0 == 0
  - [PASS] `uv run gz typecheck` => rc=0 (0.35s) -- exit 0 == 0

```text
[uv run gz lint] stdout:
Running linters...
All checks passed!

ADR path contract check passed.
No Path(__file__).parents[N] violations found.
Lint passed.
[uv run gz typecheck] stdout:
Running type checker...
All checks passed!

Type check passed.
```
## 2026-07-31T19:07:59-05:00
- Status: PASS
- Chore: dependency-currency
- Title: Dependency Currency (Tooling Stack Drift Scan)
- Lane: lite
- Version: 1.0.0
- Criteria Results:
  - [PASS] `uv run gz lint` => rc=0 (0.65s) -- exit 0 == 0
  - [PASS] `uv run gz typecheck` => rc=0 (0.39s) -- exit 0 == 0

```text
[uv run gz lint] stdout:
Running linters...
All checks passed!

ADR path contract check passed.
No Path(__file__).parents[N] violations found.
Lint passed.
[uv run gz typecheck] stdout:
Running type checker...
All checks passed!

Type check passed.
```
## 2026-10-10T05:51:55-05:00
- Status: PASS
- Chore: dependency-currency
- Title: Dependency Currency (Tooling Stack Drift Scan)
- Lane: lite
- Version: 1.1.0
- Criteria Results:
  - [PASS] `uv run gz lint` => rc=0 (0.91s) -- exit 0 == 0
  - [PASS] `uv run gz typecheck` => rc=0 (1.01s) -- exit 0 == 0

```text
[uv run gz lint] stdout:
Running linters...
All checks passed!

ADR path contract check passed.
No Path(__file__).parents[N] violations found.
Lint passed.
[uv run gz typecheck] stdout:
Running type checker...
All checks passed!

Type check passed.
```
## 2026-11-25T20:30:13-06:00
- Status: PASS
- Chore: dependency-currency
- Title: Dependency Currency (Daily Check and Upgrade)
- Lane: lite
- Version: 2.1.2
- Criteria Results:
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --scan-record` => rc=0 (0.12s) -- exit 0 == 0
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --currency` => rc=0 (9.17s) -- exit 0 == 0
  - [PASS] `uv lock --check` => rc=0 (0.01s) -- exit 0 == 0
  - [PASS] `uv run gz validate --astral-discipline` => rc=0 (1.52s) -- exit 0 == 0
  - [PASS] `uv run gz lint` => rc=0 (1.13s) -- exit 0 == 0
  - [PASS] `uv run gz typecheck` => rc=0 (0.92s) -- exit 0 == 0

```text
[uv run python .gzkit/chores/dependency-currency/check_currency.py --scan-record] stdout:
scan record fresh: .gzkit/chores/dependency-currency/proofs/drift-report.md (period 1d)
[uv run python .gzkit/chores/dependency-currency/check_currency.py --currency] stdout:
every inventoried dependency is current or held by an open GHI
[uv lock --check] stderr:
Resolved 75 packages in 3ms
[uv run gz validate --astral-discipline] stdout:
Validated: astral_discipline

✓ All validations passed (1 scopes).
[uv run gz lint] stdout:
Running linters...
Ruff: no finding outside data/ruff_baseline.json (7191 held).
ADR path contract check passed.
No Path(__file__).parents[N] violations found.
Lint passed.
[uv run gz typecheck] stdout:
Running type checker...
All checks passed!

Type check passed.
```
## 2026-12-01T23:34:36-06:00
- Status: PASS
- Chore: dependency-currency
- Title: Dependency Currency (Daily Check and Upgrade)
- Lane: lite
- Version: 2.1.3
- Criteria Results:
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --scan-record` => rc=0 (0.16s) -- exit 0 == 0
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --currency` => rc=0 (8.54s) -- exit 0 == 0
  - [PASS] `uv lock --check` => rc=0 (0.01s) -- exit 0 == 0
  - [PASS] `uv run gz validate --astral-discipline` => rc=0 (1.95s) -- exit 0 == 0
  - [PASS] `uv run gz lint` => rc=0 (1.32s) -- exit 0 == 0
  - [PASS] `uv run gz typecheck` => rc=0 (0.57s) -- exit 0 == 0

```text
[uv run python .gzkit/chores/dependency-currency/check_currency.py --scan-record] stdout:
scan record fresh: .gzkit/chores/dependency-currency/proofs/drift-report.md (period 1d)
[uv run python .gzkit/chores/dependency-currency/check_currency.py --currency] stdout:
every inventoried dependency is current or held by an open GHI
[uv lock --check] stderr:
Resolved 75 packages in 2ms
[uv run gz validate --astral-discipline] stdout:
Validated: astral_discipline

✓ All validations passed (1 scopes).
[uv run gz lint] stdout:
Running linters...
Ruff: no finding outside data/ruff_baseline.json (7172 held).
ADR path contract check passed.
No Path(__file__).parents[N] violations found.
Lint passed.
[uv run gz typecheck] stdout:
Running type checker...
All checks passed!

Type check passed.
```
## 2026-12-02T00:28:16-06:00
- Status: FAIL
- Chore: dependency-currency
- Title: Dependency Currency (Daily Check and Upgrade)
- Lane: lite
- Version: 2.2.0
- Criteria Results:
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --scan-record` => rc=0 (0.15s) -- exit 0 == 0
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --currency` => rc=0 (8.51s) -- exit 0 == 0
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --ty-options` => rc=0 (2.14s) -- exit 0 == 0
  - [PASS] `uv lock --check` => rc=0 (0.01s) -- exit 0 == 0
  - [PASS] `uv run gz validate --astral-discipline` => rc=0 (1.64s) -- exit 0 == 0
  - [FAIL] `uv run gz lint` => rc=1 (1.19s) -- exit 1 != 0

```text
[uv run python .gzkit/chores/dependency-currency/check_currency.py --scan-record] stdout:
scan record fresh: .gzkit/chores/dependency-currency/proofs/drift-report.md (period 1d)
[uv run python .gzkit/chores/dependency-currency/check_currency.py --currency] stdout:
every inventoried dependency is current or held by an open GHI
[uv run python .gzkit/chores/dependency-currency/check_currency.py --ty-options] stdout:
data/ty_strictness.json classifies every analysis option ty 1.0.0 ships
[uv lock --check] stderr:
Resolved 75 packages in 2ms
[uv run gz validate --astral-discipline] stdout:
Validated: astral_discipline

✓ All validations passed (1 scopes).
[uv run gz lint] stdout:
Running linters...
src/gzkit/governance/trust_audits/astral_discipline.py: DOC201 1 found, 0 held
  src/gzkit/governance/trust_audits/astral_discipline.py:665:5 DOC201 `return` is not documented in docstring
src/gzkit/governance/trust_audits/ty_strictness.py: I001 1 found, 0 held
  src/gzkit/governance/trust_audits/ty_strictness.py:31:1 I001 Import block is un-sorted or un-formatted
src/gzkit/governance/trust_audits/ty_strictness.py: TC003 2 found, 0 held
  src/gzkit/governance/trust_audits/ty_strictness.py:37:29 TC003 Move standard library import `collections.abc.Callable` into a type-checking block
  src/gzkit/governance/trust_audits/ty_strictness.py:38:21 TC003 Move standard library import `pathlib.Path` into a type-checking block
gzkit runs every Ruff rule, and holds the findings the tree carried when the selection widened in data/ruff_baseline.json, a shrink-only baseline (docs/governance/harbor-ro9-astral-toolchain.md § Ruled for tranche 4): fix the new findings, then re-run `uv run gz lint`
ADR path contract check passed.
No Path(__file__).parents[N] violations found.
Lint failed.
```
## 2026-12-02T00:28:32-06:00
- Status: FAIL
- Chore: dependency-currency
- Title: Dependency Currency (Daily Check and Upgrade)
- Lane: lite
- Version: 2.2.0
- Criteria Results:
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --scan-record` => rc=0 (0.13s) -- exit 0 == 0
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --currency` => rc=0 (8.09s) -- exit 0 == 0
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --ty-options` => rc=0 (2.47s) -- exit 0 == 0
  - [PASS] `uv lock --check` => rc=0 (0.01s) -- exit 0 == 0
  - [PASS] `uv run gz validate --astral-discipline` => rc=0 (1.66s) -- exit 0 == 0
  - [FAIL] `uv run gz lint` => rc=1 (1.08s) -- exit 1 != 0

```text
[uv run python .gzkit/chores/dependency-currency/check_currency.py --scan-record] stdout:
scan record fresh: .gzkit/chores/dependency-currency/proofs/drift-report.md (period 1d)
[uv run python .gzkit/chores/dependency-currency/check_currency.py --currency] stdout:
every inventoried dependency is current or held by an open GHI
[uv run python .gzkit/chores/dependency-currency/check_currency.py --ty-options] stdout:
data/ty_strictness.json classifies every analysis option ty 1.0.0 ships
[uv lock --check] stderr:
Resolved 75 packages in 3ms
[uv run gz validate --astral-discipline] stdout:
Validated: astral_discipline

✓ All validations passed (1 scopes).
[uv run gz lint] stdout:
Running linters...
src/gzkit/governance/trust_audits/astral_discipline.py: DOC201 1 found, 0 held
  src/gzkit/governance/trust_audits/astral_discipline.py:665:5 DOC201 `return` is not documented in docstring
src/gzkit/governance/trust_audits/ty_strictness.py: I001 1 found, 0 held
  src/gzkit/governance/trust_audits/ty_strictness.py:31:1 I001 Import block is un-sorted or un-formatted
src/gzkit/governance/trust_audits/ty_strictness.py: TC003 2 found, 0 held
  src/gzkit/governance/trust_audits/ty_strictness.py:37:29 TC003 Move standard library import `collections.abc.Callable` into a type-checking block
  src/gzkit/governance/trust_audits/ty_strictness.py:38:21 TC003 Move standard library import `pathlib.Path` into a type-checking block
gzkit runs every Ruff rule, and holds the findings the tree carried when the selection widened in data/ruff_baseline.json, a shrink-only baseline (docs/governance/harbor-ro9-astral-toolchain.md § Ruled for tranche 4): fix the new findings, then re-run `uv run gz lint`
ADR path contract check passed.
No Path(__file__).parents[N] violations found.
Lint failed.
```
## 2026-12-02T00:30:20-06:00
- Status: PASS
- Chore: dependency-currency
- Title: Dependency Currency (Daily Check and Upgrade)
- Lane: lite
- Version: 2.2.0
- Criteria Results:
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --scan-record` => rc=0 (0.14s) -- exit 0 == 0
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --currency` => rc=0 (8.48s) -- exit 0 == 0
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --ty-options` => rc=0 (2.27s) -- exit 0 == 0
  - [PASS] `uv lock --check` => rc=0 (0.01s) -- exit 0 == 0
  - [PASS] `uv run gz validate --astral-discipline` => rc=0 (1.66s) -- exit 0 == 0
  - [PASS] `uv run gz lint` => rc=0 (1.08s) -- exit 0 == 0
  - [PASS] `uv run gz typecheck` => rc=0 (0.54s) -- exit 0 == 0

```text
[uv run python .gzkit/chores/dependency-currency/check_currency.py --scan-record] stdout:
scan record fresh: .gzkit/chores/dependency-currency/proofs/drift-report.md (period 1d)
[uv run python .gzkit/chores/dependency-currency/check_currency.py --currency] stdout:
every inventoried dependency is current or held by an open GHI
[uv run python .gzkit/chores/dependency-currency/check_currency.py --ty-options] stdout:
data/ty_strictness.json classifies every analysis option ty 1.0.0 ships
[uv lock --check] stderr:
Resolved 75 packages in 3ms
[uv run gz validate --astral-discipline] stdout:
Validated: astral_discipline

✓ All validations passed (1 scopes).
[uv run gz lint] stdout:
Running linters...
Ruff: no finding outside data/ruff_baseline.json (7172 held).
ADR path contract check passed.
No Path(__file__).parents[N] violations found.
Lint passed.
[uv run gz typecheck] stdout:
Running type checker...
All checks passed!

Type check passed.
```
## 2026-12-05T02:54:30-06:00
- Status: PASS
- Chore: dependency-currency
- Title: Dependency Currency (Daily Check and Upgrade)
- Lane: lite
- Version: 2.2.0
- Criteria Results:
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --scan-record` => rc=0 (0.18s) -- exit 0 == 0
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --currency` => rc=0 (8.42s) -- exit 0 == 0
  - [PASS] `uv run python .gzkit/chores/dependency-currency/check_currency.py --ty-options` => rc=0 (2.19s) -- exit 0 == 0
  - [PASS] `uv lock --check` => rc=0 (0.01s) -- exit 0 == 0
  - [PASS] `uv run gz validate --astral-discipline` => rc=0 (2.35s) -- exit 0 == 0
  - [PASS] `uv run gz lint` => rc=0 (1.50s) -- exit 0 == 0
  - [PASS] `uv run gz typecheck` => rc=0 (0.70s) -- exit 0 == 0

```text
[uv run python .gzkit/chores/dependency-currency/check_currency.py --scan-record] stdout:
scan record fresh: .gzkit/chores/dependency-currency/proofs/drift-report.md (period 1d)
[uv run python .gzkit/chores/dependency-currency/check_currency.py --currency] stdout:
every inventoried dependency is current or held by an open GHI
[uv run python .gzkit/chores/dependency-currency/check_currency.py --ty-options] stdout:
data/ty_strictness.json classifies every analysis option ty 1.2.0 ships
[uv lock --check] stderr:
Resolved 75 packages in 3ms
[uv run gz validate --astral-discipline] stdout:
Validated: astral_discipline

✓ All validations passed (1 scopes).
[uv run gz lint] stdout:
Running linters...
Ruff: no finding outside data/ruff_baseline.json (7169 held).
ADR path contract check passed.
No Path(__file__).parents[N] violations found.
Lint passed.
[uv run gz typecheck] stdout:
Running type checker...
All checks passed!

Type check passed.
```
