# CHORE: Pythonic Refactoring

**Lane:** Lite
**Slug:** `pythonic-refactoring`

> **Version 1.2.0 (2026-12-02):** ty 1.0.0, its first stable release. The ty
> section names where the rules live instead of a stale count, adds ty's own
> `--fix` as a repair step, and makes this chore the place GHI #1332's strictness
> items are adopted, one by one. Operator, 2026-12-02: *"update any chores
> impacted by this 1.0 ty release. MAXX astral alignment. MAXX."*

---

## Overview

Enforce Pythonic idioms and type safety across the codebase using ruff (idioms/style) + ty (type correctness).

| Tool | Focus | What It Catches |
|------|-------|-----------------|
| **ruff** | Idioms & Style | Comprehensions, pathlib, early returns, simplification |
| **ty** | Type Correctness | Type mismatches, None-safety, protocol violations |

## Policy and Guardrails

- **Lane:** Lite — internal style, no external contract changes
- **Tools:** ruff + ty (both must pass)
- **No behavioral changes** — tests must pass after any refactoring

## Pythonic Rules Enforced

### ruff Rules (Style + Idioms)

| Code | Name | What It Enforces |
|------|------|------------------|
| `UP` | pyupgrade | Modern syntax (f-strings, type unions, match) |
| `SIM` | flake8-simplify | Cleaner patterns, ternaries, early returns |
| `C4` | flake8-comprehensions | List/dict/set comprehensions over loops |
| `PIE` | flake8-pie | Misc Pythonic patterns |
| `PTH` | flake8-use-pathlib | `pathlib` over `os.path` |
| `FURB` | refurb | Modern Python 3.10+ idioms |
| `RET` | flake8-return | Guard clauses, early returns |
| `TC` | flake8-type-checking | TYPE_CHECKING imports for perf |

### ty Rules (Type Safety)

`uv run ty explain rule` lists every rule ty ships with its default level; this
chore does not restate the list. ty runs every rule at its default level, and
`pyproject.toml` `[tool.ty.rules]` raises each rule ty ships off (`Default level:
ignore`) that the tree passes to `error`. `[tool.ty.terminal]
error-on-warning` makes a warning fail the check. Rules this chore leans on:

- `possibly-missing-attribute` — None-safety
- `invalid-assignment` — type mismatches
- `unused-ignore-comment` — a stale `# ty: ignore` or `# type: ignore` comment
- `not-callable` — a call on a value that cannot be called

**Not yet adopted.** The strictness ty ships off that the tree does not pass yet,
rules and `[tool.ty.analysis]` options both, is tracked by GHI #1332 with each
item's findings. ty's versioning policy lets a minor release report new errors,
so `gz-deps-upgrade` step 9a measures each release's new strictness and adds
what the tree cannot pass to that issue.

## Workflow

### 1. Baseline — observe

```bash
uv run ruff check . > .gzkit/chores/pythonic-refactoring/proofs/ruff-baseline.txt
uv run ty check . > .gzkit/chores/pythonic-refactoring/proofs/ty-baseline.txt
```

### 2. Plan — propose

Prioritize fixes by:

1. **Auto-fixable** — `uv run gz lint --fix` applies Ruff's safe fixes; then `uv run gz lint --ratchet` lowers `data/ruff_baseline.json`. `uv run ty check . --fix` applies ty's own fixes; review its diff like any other repair
2. **High-value** — `PTH` (pathlib), `RET` (early returns) improve readability
3. **Type safety** — ty's `possibly-missing-attribute` prevents runtime errors
4. **Adopt one strictness item** — take one rule or option from GHI #1332, turn it on, repair its findings by root cause, and keep it on once `uv run ty check .` passes; record the item and its count in the run log and on the issue

### 3. Implement — repair

Apply Pythonic idioms. Most common patterns:

```python
# SIM105: Use contextlib.suppress() instead of try/except/pass
with contextlib.suppress(SomeError):
    do_something()

# PTH123: Use Path.open() instead of open()
data = path.read_text()

# RET505: Remove unnecessary else after return
if condition:
    return x
return y
```

### 4. Validate — observe

```bash
uv run gz lint
uv run ty check .
uv run gz test
```

## Quick Fix Commands

```bash
uv run gz lint --fix
uv run gz lint --ratchet
uv run ty check . --fix
```

> Do NOT use `--unsafe-fixes` — TC003 moves imports into TYPE_CHECKING blocks, breaking Pydantic models.
>
> Do NOT have ty write `ty: ignore` comments onto its findings: that is a suppression, not a repair (`.gzkit/rules/chores.md` § Suppression is not a repair). ty's diagnostic baseline (`--update-baseline`) is preview and not adopted here.

## Acceptance Criteria

Criteria live in `acceptance.json`, which `gz chores run` executes; render them with `uv run gz chores plan pythonic-refactoring`. This section explains them and does not restate them (GHI #1002).

## Evidence Commands

```bash
uv run ruff check . > .gzkit/chores/pythonic-refactoring/proofs/ruff-report.txt
uv run ty check . > .gzkit/chores/pythonic-refactoring/proofs/ty-report.txt
```

## Run Log

| Run Date | ruff Before | ruff After | ty Before | ty After | Notes |
|----------|-------------|------------|-----------|----------|-------|
| _YYYY-MM-DD_ | _X_ | _Y_ | _A_ | _B_ | _modules improved_ |

---

**End of CHORE: Pythonic Refactoring**
