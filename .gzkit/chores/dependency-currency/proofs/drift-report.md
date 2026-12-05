# Dependency drift report — 2026-12-05

Scan at 2026-12-05T08:47:18Z (`dependency-currency` 2.2.0). Before:
`check_currency.py --scan-record` exit 3, the record last written 2026-12-02 and
past its one-day period, and `--currency` exit 3, 16 pins behind with no hold.
After the upgrade: `--currency` exit 0.

| Surface | Current | Latest | Delta | Notes |
|---------|---------|--------|-------|-------|
| uv binary | 0.13.13 | 0.13.13 | none | `uv self update`: already latest |
| uv tools | current | current | none | `uv tool upgrade --all`: nothing to upgrade |
| `.python-version` | 3.14.10 | 3.14.10 | none | newest 3.14 download |
| gz-mutation-witness | 0.3.1 | 0.5.0 | minor | floor raised to `>=0.5.0`; its consumers' tests (`tests.test_acceptance_execution`, `tests.commands.test_wp_acceptance`, `tests.governance.test_guard_canaries`, `tests.test_commit_witness`) pass, 185 OK |
| ty (dev) | 1.0.0 | 1.2.0 | minor | floor raised to `>=1.2.0`; `uv run ty check .` passes; `--ty-options` and `gz validate --astral-discipline` pass |
| uv_build (`[build-system]` floor) | >=0.13.12 | 0.13.13 | patch | floor raised to >=0.13.13, bound `<0.14` kept |
| filelock, idna, python-discovery, virtualenv | locked | latest | patch/minor | moved by `uv lock --upgrade`, transitive |
| hook astral-sh/uv-pre-commit | 0.13.12 | 0.13.13 | patch | |
| hook pre-commit/pre-commit-hooks | v6.0.0 | v6.0.0 | none | |
| hook gitleaks/gitleaks | v8.30.1 | v8.30.1 | none | |
| action astral-sh/setup-uv | v10.4.1 | v10.4.2 | patch | SHA pin moved to the v10.4.2 commit (36300bab3); 14 pins |
| lizard | 1.26.1 (2026-11-16) | 1.26.1 | none | current; parser support: `gz validate --complexity-ceiling` refuses nothing as unmeasured |
| cohesion | 1.2.0 (2024-12-09) | 1.2.0 | none | **stale**: newest release older than a year. Not abandoned: the repository is not archived (`gh api repos/mschwager/cohesion`: archived=false) and no maintainer notice was found |

Strictness (`gz-deps-upgrade` step 9a), measured with ty 1.2.0: the three rules
`data/ty_strictness.json` holds off still report findings (missing-type-argument
69, unsound-assignment 71, unsound-return 267), as do the two analysis options
(`strict-generic-narrowing` 84, `strict-equality-semantics` 9, each measured with
`uv run ty check . -c "analysis.<option>=true"`). They stay off, tracked by GHI
#1332 (open). ty 1.2.0 ships no rule or option the strictness record does not
classify.

Holds: none.
