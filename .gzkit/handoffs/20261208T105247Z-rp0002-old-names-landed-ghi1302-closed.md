---
mode: CREATE
adr_id: null
branch: main
timestamp: '2026-12-08T10:52:47Z'
agent: claude-code
session_id: f94bbe23-8c05-4495-976b-0b069379c003
continues_from: .gzkit/handoffs/20261208T095636Z-rp0002-tasks3-4-landed-findings1-2-cleared.md
---

## The Picture

### Tactical

Now: RP-0002's old-names task landed in four commits (7837955e1, 0da3f1ac7, 49fdd6f48, 85d7840aa), its contract line cleared, and GHI #1302 closed on the third independent review's CONFIRMED. Every gz wp verb and field takes a package or order by its id, short form or old name and books the stored id; the alias field and flag are gone. Next, on the operator's go: RP-0002's term half of the one-home witness, red first.

### Operational

Out of service since 2026-10-20 at the drydock level (48 days); 110 blocking of 116 open contract lines, down from 111 of 117 at this session's start, the old-names line cleared. Finding 5's order stands: the identifier kinds (RP-0002: the term half of the one-home witness and the minting remain), then every unit minted, then RP-14's baseline. At risk: the module's domain tests and the new tests stand as advisory hexagon findings until RP-0002's FIXes are minted; two guard canaries still await review.

### Strategic

Did not move beyond the operational line: 1.0 is gzkit governing agent work through ruled records rather than prose, as 20261207T230853Z-rp0002-opened-identifier-module-landed-task2-next.md states. This session made a record's identity independent of how it was once spelled: an old name is a derived alias of the record's number, read in one place, never a second stored fact.

## Current State Summary

RP-0002's old-names task landed and its contract line cleared; GHI #1302 closed on an independent review's CONFIRMED.

- 7837955e1: the identifier module's package_short, package_aliases and legacy_order_key read RP-n and RO-n (unpadded, 0 to 15) to RP-nnnn, WP-01, WP-0001 and the held WP-01-astral-toolchain to RP-0009, and ORD-<NN>[-<slug>] to its order. Catalog.package_named, order_named and stored_ids find the record, and every gz wp verb books the stored id. WorkPackage.aliases and gz wp new --alias retired; the store rewritten once through work_package_store.write; the GitHub mark and the number audit read the module. A help-text witness refuses a retired form offered as input.
- 0da3f1ac7: review finding F1 and its class. --superseded-by, --supplement and --point resolve through stored_ids too.
- 49fdd6f48: review finding F2. gz wp acceptance reads a package's or order's name to its stored id at entry; an OBPI id never reaches the catalog.
- 85d7840aa: a regression of the repair, caught by the third review. A broken store again exits 3 as blocked.
- The spec-reviewer ran three passes: NOT CONFIRMED (F1), NOT CONFIRMED (F2), CONFIRMED. The close comment on #1302 carries the class-of-failure table.
- Gates at 85d7840aa: gz check exit 0, gz test OK (15363, 7 skipped), gz lint and ty clean. Behave work_packages.feature (26), gz cli audit and mkdocs --strict passed at 7837955e1. Everything pushed.

## Important Context

- Old names are derived from the number in src/gzkit/core/domain/identifiers.py, never stored. A package minted now (RP-0016 up, WP-0002 up) has none. A padded RO- (RO-0009) is a repair order's short form and never a package name (W30).
- The store still holds WP-01-astral-toolchain. RETIRED_WORK_PACKAGE_IDS in the identifier module is the one home of its successor id; HELD_LEGACY_PACKAGE_IDS in models/catalog.py derives from it. Re-identifying the record (and rewording its retired terms) is RP-0005's line, with the minting.
- Catalog.stored_ids is the one place a gz wp call's record names are read: work_package and supplement as packages, order and superseded_by as orders, a point's order prefix. A name no record answers passes through for the writer's own refusal.
- obpi_acceptance._stored_run_id loads the catalog only when the identifier module reads the name as a package's or order's, inside the handler's error path; an OBPI id stays keyed as typed (OBPI-0.35.0-15).
- The spec-reviewer subagent hit its 15-turn limit twice; a narrow, named-file brief finished in four turns.

## Decisions Made

- [operator-ruled] Resume of 20261208T095636Z-rp0002-tasks3-4-landed-findings1-2-cleared.md, step 2 (verbatim: "go ahead with step 2").
- [operator-ruled] Old names resolve now against the held record, its re-identification staying RP-0005's (verbatim, by selection: "A: Resolve now, rename later (Recommended)").
- [operator-ruled] A package's old names are derived from its number; WorkPackage.aliases and gz wp new --alias retire (verbatim, by selection: "A: Derive, retire field (Recommended)").
- [operator-ruled] The retired key leaves the store through work_package_store.write in the retiring commit (verbatim, by selection: "A: Rewrite via the store writer (Recommended)").
- [operator-ruled] Push, then have a reviewer subagent confirm #1302 for closure (verbatim, by selection: "Push, then review #1302 (Recommended)").
- [operator-ruled] Review finding F2: gz wp acceptance resolves package and order names only, OBPI ids keyed as typed (verbatim, by selection: "A: Resolve packages/orders only (Recommended)").
- [operator-ruled] Write a fresh handoff and git-sync (verbatim: "fresh handoff and git sync").
- [agent-chose] Fixed review finding F1 as a class (--superseded-by, --supplement, --point) under #1302, as ghi-close directs for an omitted member of the same failure mechanism.
- [agent-chose] Fixed the third review's non-blocking note (a broken store escaping acceptance's blocked path) as a regression of the repair, red-first, before closing.
- [agent-chose] Kept the package number audit on package_short so the held id and a record minted at RP-0009 collide, replacing the retired alias-family check.

## Immediate Next Steps

1. Present this handoff and book the operator's ruling with gz handoff decide.
2. RP-0002's next piece, on the operator's go: the term half of the one-home witness, red first, refusing a units-of-work term or identifier grammar defined anywhere but the requirements model § 13. The minting remains after it.
3. GHI #1437, on the operator's go: pin both shared consoles' width in CliRunner during invoke, yielding to hostile_console, and move the ten COLUMNS-patching tests onto the runner.
4. The operator reviews the two canaries owed: identifier-kinds and requirements-catalog-orders (gz canary review).
5. Put to the operator: the harness audit's open findings and § 13.2's work package kind against the store's closed set; and the canon point that the shared grammar admits number 0 (RP-0000 needs it) while § 13.2 starts every sequence at 0001.

## Pending Work / Open Loops

- RP-0002's identifier line stays open: the one-home witness's term half, the minting, and the module's tests naming RP-0002's FIXes.
- At the minting (§ 13.3): help prose citing drydock packages ("RP-12 ruling 44") is rewritten, and gz wp order new --alias O<n> retires with Order.aliases; both are recorded on the cleared old-names line.
- RP-0005's line: WP-01-astral-toolchain re-identified as RP-0009-astral-toolchain, its retired terms reworded.
- The new tests of this session's hexagon-region code stand as advisory hexagon findings until a REQ or FIX exists to name.
- The scheduled Dependency currency CI job failure and the full-strength-report CI job remain unexamined from the predecessors.

## Verification Checklist

- uv run gz handoff resume (position: 110 blocking, 116 open contract lines)
- gh issue view 1302 --json state (CLOSED)
- uv run gz wp show RO-9 --json (record.id WP-01-astral-toolchain)
- uv run -m unittest tests.core.domain.test_identifiers tests.test_package_order_record_ids tests.commands.test_wp tests.commands.test_wp_order tests.commands.test_wp_order_acceptance tests.cli.test_retired_id_forms_in_help
- uv run gz check
- git rev-list --left-right --count origin/main...HEAD (0 0)

## Evidence / Artifacts

- `src/gzkit/core/domain/identifiers.py`
- `src/gzkit/models/catalog.py`
- `src/gzkit/commands/wp.py`
- `src/gzkit/commands/wp_order.py`
- `src/gzkit/commands/obpi_acceptance.py`
- `src/gzkit/work_package_github.py`
- `src/gzkit/governance/trust_audits/catalog.py`
- `src/gzkit/schemas/catalog_work_packages.json`
- `data/catalog/work_packages.json`
- `tests/cli/test_retired_id_forms_in_help.py`
- `tests/commands/test_wp_order_acceptance.py`
- `docs/governance/harbor-pilotage-candidate-2026-10-15.md`
- `docs/user/manpages/wp-show.md`
- `.gzkit/skills/gz-wp/SKILL.md`

## Shift Turnover

Composed from the ledger as it stood at 2026-12-08T10:52:47+00:00 (RP-12 rulings 19 and 285); an entry is never removed by hand.

Tags hung and not cleared:
- none

Findings awaiting buy-back:
- none

Orders from commencement to close:
- none

## Settled Rulings

3028 rulings booked and carried forward. The corpus lives in `.gzkit/handoffs/rulings.jsonl` — read it with `gz handoff rulings`.

Do NOT re-open these. A ruling booked once keeps arriving; it is carried by reference from the append-only store, not by copying the whole corpus into every successor document (GHI #838).
