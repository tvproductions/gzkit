---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-08T00:34:20Z'
agent: claude-code
session_id: 379b6cf2-1987-4d64-8dcf-1ab8e2461b6b
continues_from: .gzkit/handoffs/20261207T230853Z-rp0002-opened-identifier-module-landed-task2-next.md
---

## The Picture

### Tactical

Now: RP-0002 task 2 has two of its three slices landed: 81b3dbdd1 moved the legacy bodies into the identifier module and put the tag, entry, discrepancy, dispatch and slug grammars on it (TAG-, ENT-, DSC- at four digits); db075c404 moved packages to WP-/RP- by kind and orders to RO-/WO-, ORD- retired, minted above the held numbers. Changed: two rulings at task 2's opening, four defects task 1 left fixed in flight, two canaries owing review. Next: slice 3, the catalog REQ to REQ-nnnn-<slug>, on the operator's go.

### Operational

Out of service since 2026-10-20 at the drydock level (48 days); 113 blocking of 119 open contract lines, unchanged this session because both rulings rode RP-0002's identifier line. Finding 5's order stands: W35's amendment (done), the identifier kinds (RP-0002, under way: task 1 and two of task 2's three slices landed; task 3's seam listing landed early), then every unit minted, then RP-14's baseline. At risk: the module's domain tests (now 20) stand without @covers until minting; two guard canaries await the operator's review; § 13.2's kind name work disagrees with the store's closed set delivery.

### Strategic

Did not move this session beyond the operational line: 1.0 is gzkit governing agent work through ruled records rather than prose, as 20261207T230853Z-rp0002-opened-identifier-module-landed-task2-next.md states. This session put the ledger's and the catalog's record ids under the one identifier rule, leaving the catalog REQ the last grammar outside it.

## Current State Summary

Resumed 20261207T230853Z-rp0002-opened-identifier-module-landed-task2-next.md (operator: "proceed", booked). Board current (113 of 119, unmoved since its 22:17 UTC refresh). Opened RP-0002 task 2 and found canon rules prefix renames, not only widths (§ 13.2 has no ORD kind; § 13.3 maps ORD to WO/RO; W29). Two rulings put and booked in the contract's § Rulings of 2026-12-07: what the stores mint before the minting (A) and the task in three slices (A). Slice 1 landed as 81b3dbdd1, slice 2 as db075c404, both with gz check exit 0 and the full unit suite green; slice 2 also behave 82 features, mkdocs strict and gz cli audit 192/192. A subagent repaired slice 2's test fixtures under tests/ only; its five out-of-scope findings were fixed here. Session closes with a git-sync.

## Important Context

- Each package kind is its own sequence: delivery WP- from 0002, repair RP- from 0016 (work_package_store.MINT_FLOORS); orders RO-/WO- by package kind, from 0001. WP-0001 is RP-0009's alias, never minted.
- WP-01-astral-toolchain is admitted only by load_catalog (validation context HELD_LEGACY_CONTEXT) and by the committed store schema (STORE_PACKAGE_ID_PATTERN); is_package_id lets the verbs address it. The ledger's package fields carry no pattern, so its 7 rows read unchanged.
- WorkPackage's kind check is a before-validator on the raw record: an after-validator re-runs on a nested instance without context and refuses the held id.
- core/models.py re-exports the legacy bodies; the 12 it does not use itself are named in its __all__. LEGACY_SLUG_BODY is the seam's slug; the module's SLUG_BODY is W17's letter-led one.
- The full unit suite catches what the per-change gz check does not (canary bindings, ruff base classes, scope counts, type-ignores): run uv run gz test before each slice's commit.
- Changing a guard function re-hashes its canary: re-bind, drop reviewed_by, prove the mutant in a scratch copy, disclose in the commit.
- Slice 3's readers: core/models (catalog REQ number reader), id_resolver, traceability, catalog_forward, acceptance_package, the REQ@revision baseline form and --req REQ-<n> flags; about 62 test files, 13 docs/user files.

## Decisions Made

- [operator-ruled] Resume of 20261207T230853Z-rp0002-opened-identifier-module-landed-task2-next.md (verbatim: "proceed").
- [operator-ruled] What the stores mint before the minting: § 13.2's forms, each kind's sequence above every number § 13.3 holds, RP- from 0016, WP- from 0002, WO- and RO- from 0001 (verbatim: "A").
- [operator-ruled] RP-0002's second task lands in three ordered slices, each green and committed: legacy bodies with the events grammars; packages and orders; the catalog REQ (verbatim: "A").
- [operator-ruled] Sync and write the handoff here, with slice 3 next (verbatim: "yes").
- [agent-chose] Carried out the prefix renames (ORD to RO/WO, repair WP to RP) inside task 2 as settled by canon (§ 13.2, § 13.3, W29), told the operator before editing.
- [agent-chose] Added identifiers.py to the id seam's SEAM_MODULES in slice 1, task 3's listing, because the moved bodies made the scanner fail.
- [agent-chose] Renamed the <ORD-id> usage token to <order-id> and the ORD-ID metavar to ORDER-ID; left <WP-id> standing.
- [agent-chose] Kept the store's kind closed set delivery and repair; § 13.2's work is left for a ruling.

## Immediate Next Steps

1. Present this handoff and book the operator's ruling with gz handoff decide.
2. RP-0002 task 2 slice 3, on the operator's go: the catalog REQ moves from REQ-<n> to ReqRecordId's REQ-nnnn-<slug> in models/catalog.py, core/models.py, core/id_resolver.py, traceability.py, catalog_forward.py and acceptance_package.py, with the REQ@revision baselines and --req flags, red-first, one commit.
3. The operator reviews the two canaries owed: identifier-kinds and requirements-catalog-orders (gz canary review).
4. RP-0002 task 3: finding 1's blind id-seam scanner repaired red-first and widened to the new kinds (the SEAM_MODULES half already landed).
5. Put to the operator: § 13.2's work package kind work against the store's closed set delivery.

## Pending Work / Open Loops

- RP-0002's identifier line stays open: slice 3, tasks 3 to 6 and minting remain.
- Two guard canaries await operator review (identifier-kinds new; requirements-catalog-orders re-bound), beside the 13 already pending.
- § 13.2 names the work package kind work; WorkPackage.kind holds delivery. A closed set changes only by ruling.
- The module's domain tests stand without @covers by ruling until RP-0002's FIXes are minted.
- The scheduled Dependency currency CI job failure (gz-mindload 0.1.0 behind 0.1.1) remains untracked from the predecessor.
- The MX lease renewed 2026-12-07 20:28 UTC for 24h; renew on the operator's word if work runs past it.

## Verification Checklist

- uv run gz handoff resume prints 'Contract discrepancy lines: 113 blocking, 119 open'.
- git log --oneline -3 shows db075c404 and 81b3dbdd1.
- uv run -m unittest tests.test_record_id_grammar_homes tests.test_package_order_record_ids tests.core.domain.test_identifiers passes.
- uv run gz validate --id-seam and uv run gz validate --identifier-kinds exit 0.
- uv run gz test passes.

## Evidence / Artifacts

- `src/gzkit/core/domain/identifiers.py`
- `src/gzkit/core/models.py`
- `src/gzkit/events.py`
- `src/gzkit/mx/series.py`
- `src/gzkit/models/catalog.py`
- `src/gzkit/work_package_store.py`
- `src/gzkit/order_store.py`
- `tests/test_record_id_grammar_homes.py`
- `tests/test_package_order_record_ids.py`
- `data/guard_canaries.json`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md` (§ Rulings of 2026-12-07: what the stores mint before the minting; the second task in three slices)
- Commits 81b3dbdd1 and db075c404.

## Shift Turnover

Composed from the ledger as it stood at 2026-12-08T00:34:20+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3007 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
