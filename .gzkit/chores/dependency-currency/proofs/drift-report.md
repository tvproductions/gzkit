# Dependency drift report — 2026-12-02

Scan at 2026-12-02T05:26:04Z (`dependency-currency` 2.1.3). Before:
`check_currency.py --currency` exit 3, 15 pins behind; the scheduled job had been
red since 2026-11-30 because this record was last written 2026-11-26 (the
2026-11-30 upgrade, ce43af104, moved the lock and floors but did not write it).
After the upgrade: exit 0.

| Surface | Current | Latest | Delta | Notes |
|---------|---------|--------|-------|-------|
| uv binary | 0.13.12 | 0.13.12 | none | `uv self update`: already latest |
| `.python-version` | 3.14.10 | 3.14.10 | none | newest stable 3.14 download |
| ty (dev) | 0.0.115 | 1.0.0 | **major** | [1.0.0 notes](https://github.com/astral-sh/ty/releases/tag/1.0.0): first stable release; changes since 0.0.115 are three bug fixes plus LSP, speed and memory work. Floor raised to `>=1.0.0`; `gz typecheck` passes |
| mkdocs / mkdocs-material (`==`) | 1.6.1 / 9.8.2 | 1.6.1 / 9.8.2 | none | |
| uv_build (`[build-system]` floor) | >=0.13.10 | 0.13.12 | patch | floor raised to >=0.13.12, bound `<0.14` kept |
| hook astral-sh/uv-pre-commit | 0.13.10 | 0.13.12 | patch | |
| hook gitleaks/gitleaks | v8.30.1 | v8.30.1 | none | `pre-commit autoupdate` again proposed v8.30.0, a downgrade; kept v8.30.1 |
| action astral-sh/setup-uv | v10.4.0 | v10.4.1 | patch | SHA pin moved to the v10.4.1 commit (2a39bcff7); 14 pins |
| lizard | 1.26.1 (2026-11-16) | 1.26.1 | none | current; parser support: `gz validate --complexity-ceiling` refuses nothing as unmeasured |
| cohesion | 1.2.0 (2024-12-09) | 1.2.0 | none | **stale**: newest release older than a year. Not abandoned: the repository is not archived and no maintainer notice was found (`gh api repos/mschwager/cohesion`: archived=false) |

Every other `uv tree --locked --outdated --depth 1` entry was already current;
`uv lock --upgrade` moved only ty.

Strictness (`gz-deps-upgrade` step 9a): ty 1.0 ships three rules off that the tree
does not yet pass (missing-type-argument, unsound-assignment, unsound-return),
tracked by GHI #1332, and two strictness options this configuration does not set,
`strict-generic-narrowing` (82 findings) and `strict-equality-semantics` (9
findings) under `[tool.ty.analysis]`, measured with `uv run ty check`. Both
options are named in release notes since 0.0.109, so earlier passes missed them
too; they stay off until repaired by root cause.

Holds: none.
